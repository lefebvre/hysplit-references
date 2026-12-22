#!/usr/bin/env python3
"""Download the regional CONUS404 WRF subsets for the two DC3 holdouts."""
from datetime import datetime, timedelta
from pathlib import Path
import argparse
import csv
import hashlib
import re
import struct
import subprocess
from urllib.parse import quote

import numpy as np

BASE = "https://tds.gdex.ucar.edu/thredds/dodsC/files/d559000/wy2012"
CASES = {
    "alabama": (35.10, -86.35, datetime(2012,5,21,19), datetime(2012,5,21,23)),
    "colorado_june_6": (40.55, -103.6, datetime(2012,6,6,21), datetime(2012,6,7,2)),
}
STREAMS = {
    "3d": ("P","TK","U","V","W","QVAPOR","Z","REFL_10CM"),
    "2d": ("PSFC","PBLH","T2","U10","V10","PREC_ACC_NC"),
}

def source(stream, time):
    file = f"wrf{stream}_d01_{time:%Y-%m-%d_%H:%M:%S}.nc.dods"
    return f"{BASE}/{time:%Y%m}/{quote(file)}"

def fetch(url, dest):
    if dest.exists():
        return
    partial = dest.with_suffix(".part")
    subprocess.run(["curl", "-fgLsS", "--retry", "5", "--retry-delay", "8", "--max-time", "100",
                    "--max-filesize", "40000000", "-o", str(partial), url], check=True)
    unpack(partial)
    partial.replace(dest)

def unpack(file):
    """Read primitive DAP2 numeric arrays from these datasets, in DDS order."""
    header, sep, data = file.read_bytes().partition(b"\nData:\n")
    if not sep:
        raise ValueError(f"{file} is missing the DAP2 data marker")
    types = {"Float32":">f4","Float64":">f8"}
    at = 0
    output = {}
    for datatype, name, dims in re.findall(r"(Float32|Float64) (\w+)((?:\[[^\]]+\])+);", header.decode()):
        sizes = [int(d) for d in re.findall(r"= (\d+)\]", dims)]
        count = int(np.prod(sizes))
        if struct.unpack_from(">2I", data, at) != (count, count):
            raise ValueError(f"{file}: invalid DAP2 vector count for {name}")
        array = np.frombuffer(data, types[datatype], count=count, offset=at+8).reshape(sizes)
        at += 8 + array.nbytes
        output[name] = array.astype(array.dtype.newbyteorder("="))
    if not output or at != len(data):
        raise ValueError(f"{file}: unexpected DAP2 payload length")
    return output

def grid_bounds(latitude, longitude, geo):
    j, i = np.unravel_index(np.argmin((geo["XLAT"] - latitude)**2 +
                           (np.cos(np.radians(latitude))*(geo["XLONG"] - longitude))**2), geo["XLAT"].shape)
    return int(i)-40, int(i)+40, int(j)-40, int(j)+40

def constraint(field, bounds):
    i0, i1, j0, j1 = bounds
    vertical = ""
    if field in STREAMS["3d"]:
        vertical = f"[0:1:{50 if field in ('W','Z') else 49}]"
    return f"{field}[0:1:0]{vertical}[{j0}:1:{j1+(field=='V')}][{i0}:1:{i1+(field=='U')}]"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    metadata = directory / "geo.dods"
    geo_url = source("3d",datetime(2012,5,21,20)) + "?XLAT[0:1:1014][0:1:1366],XLONG[0:1:1014][0:1:1366],lev[0:1:49],ilev[0:1:50]"
    fetch(geo_url, metadata)
    geo = unpack(metadata)
    for case,(lat,lon,start,end) in CASES.items():
        work = directory / case
        work.mkdir(exist_ok=True)
        bounds = grid_bounds(lat, lon, geo)
        print(case, bounds, flush=True)
        tasks = []
        for step in range(int((end-start).total_seconds()/3600)+1):
            stamp=start+timedelta(hours=step)
            for stream, variables in STREAMS.items():
                url = source(stream,stamp) + "?" + ",".join(constraint(f,bounds) for f in variables)
                tasks.append((url,work/f"{stamp:%Y%m%d%H}_{stream}.dods"))
        for url, path in tasks:
            fetch(url, path)
        with (work/"conus404_sources.csv").open("w", newline="") as manifest:
            writer = csv.writer(manifest)
            writer.writerow(["filename","source_url","sha256_of_response"])
            for url,path in [(geo_url,metadata),*tasks]:
                writer.writerow([path.name,url,hashlib.sha256(path.read_bytes()).hexdigest()])

if __name__ == "__main__":
    main()
