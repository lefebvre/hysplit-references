#!/usr/bin/env python3
"""Convert hourly Stage IV data to HYSPLIT KWET=2 precipitation inputs."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta
import csv
import hashlib
from pathlib import Path
import struct
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from pygrib import open as open_grib
from pyproj import Proj


HERE = Path(__file__).resolve().parent
STEP = 0.04
OKLAHOMA_BOUNDS = (-106.0, 30.0, -89.0, 42.0)
HALF_HOUR = timedelta(minutes=30)
HOUR = timedelta(hours=1)
RAIN_CONFIG = "./\nST4\n.arl\nTPP1\n0.01666667\n"


def read_hour(path, end, target_lon, target_lat):
    with open_grib(str(path)) as grib:
        if grib.messages != 1:
            raise ValueError(f"{path}: expected one Stage IV precipitation message")
        msg = grib.message(1)
        if (msg.edition != 1 or msg.indicatorOfParameter != 61 or
                msg.gridType != "polar_stereographic" or msg.units != "kg m**-2" or
                msg.stepType != "accum" or (msg.startStep, msg.endStep) != (0, 1) or
                msg.validDate != end or msg.analDate != end - HOUR):
            raise ValueError(f"{path}: expected an hourly Stage IV accumulation ending at {end}")

        transform = Proj(msg.projparams)
        lat, lon = msg.latlons()
        x_sample, y_sample = transform(lon[:2, :2], lat[:2, :2])
        dx = x_sample[0, 1] - x_sample[0, 0]
        dy = y_sample[1, 0] - y_sample[0, 0]
        if not (np.isclose(abs(dx), msg.DxInMetres) and np.isclose(abs(dy), msg.DyInMetres)):
            raise ValueError(f"{path}: unsupported GRIB grid scanning geometry")
        x, y = transform(target_lon, target_lat)
        ix = np.rint((x - x_sample[0, 0]) / dx).astype(int)
        iy = np.rint((y - y_sample[0, 0]) / dy).astype(int)
        if ix.min() < 0 or ix.max() >= msg.Nx or iy.min() < 0 or iy.max() >= msg.Ny:
            raise ValueError(f"{path}: target grid extends beyond the GRIB domain")
        rain = msg.values[iy, ix]
        if np.ma.getmaskarray(rain).any() or not np.isfinite(rain).all() or (rain < 0).any():
            raise ValueError(f"{path}: target grid contains missing or invalid rainfall")
        # One kg/m² of liquid water is one millimetre. TPP1 stores metres.
        return np.asarray(rain * 0.001, dtype=np.float32)


def verify_records(path, snapshots):
    ny, nx = snapshots[0][1].shape
    record_length = nx * ny + 50
    worst = 0.0
    with path.open("rb") as stream:
        for timestamp, original in snapshots:
            index = stream.read(record_length)
            field = stream.read(record_length)
            stamp = (timestamp.year % 100, timestamp.month, timestamp.day, timestamp.hour)
            if (len(index) != record_length or len(field) != record_length or
                    index[14:18] != b"INDX" or field[14:18] != b"TPP1" or
                    tuple(int(index[i:i + 2]) for i in range(0, 8, 2)) != stamp or
                    index[57:59].decode().strip() != str(timestamp.minute)):
                raise ValueError(f"{path}: unexpected records at {timestamp}")
            exponent = int(field[18:22])
            precision = float(field[22:36])
            first = float(field[36:50])
            increments = np.frombuffer(field[50:], dtype=np.uint8).astype(np.float64).reshape(ny, nx)
            increments = np.ldexp(increments - 127.0, exponent - 7)
            decoded = np.cumsum(increments, axis=1)
            decoded += (first + np.r_[0.0, np.cumsum(increments[:-1, 0])])[:, None]
            # Match PRDATA's near-zero handling in HYSPLIT.
            decoded[:, 1:] = np.where(np.abs(decoded[:, 1:]) <= precision, 0.0, decoded[:, 1:])
            error = float(np.max(np.abs(decoded - original)))
            if error > precision + 1e-7 or np.any(decoded < 0) or np.any(decoded[original == 0] != 0):
                raise ValueError(f"{path}: packing changed the rainfall mask or exceeded its precision")
            worst = max(worst, error)
        if stream.read(1):
            raise ValueError(f"{path}: extra records after the expected times")
    return worst * 1000.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with Stage IV GRIBs and manifest.csv")
    parser.add_argument("output", type=Path, help="new directory for the daily ARL files and raindata.txt")
    parser.add_argument("--hysplit", required=True, type=Path, help="checkout with library/libhysplit.a built")
    parser.add_argument("--bounds", nargs=4, type=float, metavar=("WEST", "SOUTH", "EAST", "NORTH"),
                        default=OKLAHOMA_BOUNDS, help="output grid edges in degrees, aligned to 0.04 degree")
    args = parser.parse_args()

    west, south, east, north = args.bounds
    intervals = ((east-west)/STEP, (north-south)/STEP)
    if not all(np.isfinite(v) and v >= 1 and np.isclose(v, round(v)) for v in intervals):
        parser.error("bounds must enclose a positive number of 0.04-degree steps")
    nx, ny = (round(v)+1 for v in intervals)
    config = (north, east % 360, STEP, STEP, 0.0, 0.0, 0.0, 1.0, 1.0, south, west % 360, 0.0)
    target_lon, target_lat = np.meshgrid(west + STEP * np.arange(nx), south + STEP * np.arange(ny))
    daily = defaultdict(list)
    previous = None
    with (args.source / "manifest.csv").open(newline="") as manifest:
        for row in csv.DictReader(manifest):
            end = datetime.fromisoformat(row["interval_end_utc"].removesuffix("Z"))
            if previous is not None and end - previous != HOUR:
                raise ValueError("Stage IV manifest must have consecutive UTC hours")
            source = args.source / row["filename"]
            if hashlib.sha256(source.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"{source}: SHA-256 differs from the archive manifest")
            field = read_hour(source, end, target_lon, target_lat)
            # PRVALS initially expects 30-minute labels. Use the same rate for both halves.
            for timestamp in (end - HALF_HOUR, end):
                daily[timestamp.date()].append((timestamp, field))
            previous = end
    if not daily:
        raise ValueError("No Stage IV inputs found in manifest")

    library = args.hysplit.resolve() / "library"
    with TemporaryDirectory() as work:
        work = Path(work)
        packer = work / "pack_stage4"
        subprocess.run([
            "gfortran", f"-I{library / 'hysplit'}", str(HERE / "pack_stage4.f90"),
            str(library / "libhysplit.a"), "-o", str(packer),
        ], check=True)
        cfg = work / "STAGE4.CFG"
        cfg.write_text(" " * 20 + "ST4 \n" +
                       "".join(f"{number:24d}\n" for number in (1, 1)) +
                       "".join(f"{value:30.4f}\n" for value in config) +
                       "".join(f"{number:24d}\n" for number in (nx, ny, 1)) +
                       f"{1.0:26.4f}{1:3d} TPP1\n")
        for date, snapshots in daily.items():
            data = work / "fields.bin"
            with data.open("wb") as stream:
                for time, field in snapshots:
                    stream.write(struct.pack("=5i", time.year % 100, time.month, time.day, time.hour, time.minute))
                    stream.write(field.tobytes())
            name = f"ST4{date:%Y%m%d}.arl"
            dest = work / name
            subprocess.run([str(packer), str(cfg), str(data), str(dest)], check=True)
            worst = verify_records(dest, snapshots)
            print(f"{name}: {len(snapshots)} records at 30 min, maximum packing error {worst:.4f} mm/h")

        args.output.mkdir(parents=True, exist_ok=False)
        for arl in work.glob("ST4*.arl"):
            shutil.copyfile(arl, args.output / arl.name)
        (args.output / "raindata.txt").write_text(RAIN_CONFIG)
        (args.output / "SETUP.kwet2.CFG").write_text("&SETUP\n KWET = 2,\n/\n")


if __name__ == "__main__":
    main()
