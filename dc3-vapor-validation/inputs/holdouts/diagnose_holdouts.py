#!/usr/bin/env python3
"""Compute particle transport gates and deposition totals for the DC3 holdouts."""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import struct

import numpy as np
from scipy.spatial import cKDTree

from conus404 import CASES, grid_bounds, unpack

HERE = Path(__file__).resolve().parent
MODELS = ("wet-off","native-rain","stage4")
PARTICLE = np.dtype({"names":["mass","position"],"formats":[(">f4",(2,)),(">f4",(3,))],
                     "offsets":[4,20],"itemsize":76})

def read_record(stream):
    header = stream.read(4)
    if not header:
        return None
    size, = struct.unpack(">I",header)
    body = stream.read(size)
    if len(body)!=size or stream.read(4)!=header:
        raise ValueError("Incomplete Fortran sequential record")
    return body

def timestamp(values):
    year, month, day, hour, minute = values[:5]
    return datetime(2000+year,month,day,hour,minute)

def dumps(path):
    with path.open("rb") as stream:
        while header := read_record(stream):
            count, species, *time = struct.unpack(">7i",header)
            if species != 2 or count < 0:
                raise ValueError(f"Unexpected particle header in {path}")
            block = stream.read(count * PARTICLE.itemsize)
            if len(block) != count * PARTICLE.itemsize:
                raise ValueError(f"Incomplete particle snapshot in {path}")
            yield timestamp(time), np.frombuffer(block,dtype=PARTICLE)

def deposition(path):
    total = dict(HPER=0.,NBUT=0.)
    n=0
    with path.open("rb") as stream:
        *_,sources,compression=struct.unpack(">4s7i",read_record(stream))
        if compression != 1:
            raise ValueError("Expected sparse cdump output")
        for _ in range(sources):
            read_record(stream)
        latrows,_,dlat,dlon,south,_=struct.unpack(">2i4f",read_record(stream))
        area=111198.323**2*dlat*dlon*np.cos(np.radians(south+dlat*np.arange(latrows)))
        nlevels, = struct.unpack_from(">i",read_record(stream))
        if struct.unpack(">i4s4s",read_record(stream)) != (2,b"HPER",b"NBUT"):
            raise ValueError("Unexpected concentration species")
        while start := read_record(stream):
            stop=read_record(stream)
            start=timestamp(struct.unpack(">6i",start))
            stop=timestamp(struct.unpack(">6i",stop))
            if stop<=start:
                raise ValueError("Invalid output interval")
            for _ in range(nlevels*len(total)):
                record=read_record(stream)
                label,z,count=struct.unpack_from(">4sii",record)
                if count*8+12!=len(record):
                    raise ValueError("Invalid sparse concentration record")
                if z==0:
                    total[label.decode()]+=sum(float(area[y-1]*v)
                                               for _,y,v in struct.iter_unpack(">hhf",record[12:]))
            n+=1
    return n,total

def terrain(case, source):
    lat,lon,first,_=CASES[case]
    geo=unpack(source/"geo.dods")
    i0,i1,j0,j1=grid_bounds(lat,lon,geo)
    y=geo["XLAT"][j0:j1+1,i0:i1+1].ravel()
    x=geo["XLONG"][j0:j1+1,i0:i1+1].ravel()
    surface=unpack(source/case/f"{first:%Y%m%d%H}_3d.dods")["Z"][0,0].ravel()
    cos_lat=np.cos(np.radians(lat))
    index=cKDTree(np.column_stack((y,x*cos_lat)))
    def altitude(positions):
        lat,lon,agl=positions.T
        return agl + surface[index.query(np.column_stack((lat,lon*cos_lat)))[1]]
    return altitude

def window_offsets(raw):
    return (datetime.fromisoformat(raw["start_utc"].removesuffix("Z")),
            datetime.fromisoformat(raw["end_utc"].removesuffix("Z")),
            1000*float(raw["altitude_min_km"]),1000*float(raw["altitude_max_km"]))

def dump_summary(case, mode, path, window, box, altitude):
    start, end, low, high = window
    snapshots=[]
    for time, dump in dumps(path):
        pos=dump["position"]
        passive=dump["mass"][:,1]
        msl=altitude(pos)
        if len(msl):
            lat,lon,_=pos.T
            in_box=(box[0]<=lat)&(lat<=box[1])&(box[2]<=lon)&(lon<=box[3])
            in_band=(low<=msl)&(msl<=high)
            wet_mass=float(dump["mass"][:,0].sum(dtype=np.float64))
            passive_mass=float(passive.sum(dtype=np.float64))
            in_window=start<=time<=end
            snapshots.append(dict(case=case,mode=mode,time_utc=time.isoformat(),
                                  in_outflow_window=in_window,
                                  max_height_msl_m=float(msl.max()),airborne_h2o2_g=wet_mass,
                                  airborne_nbut_g=passive_mass,
                                  nbut_in_altitude_band_g=float(passive[in_band].sum(dtype=np.float64)),
                                  nbut_in_box_and_band_g=float(passive[in_box&in_band].sum(dtype=np.float64)),
                                  h2o2_in_box_and_band_g=float(dump["mass"][in_box&in_band,0].sum(dtype=np.float64))))
    window_rows=[row for row in snapshots if row["in_outflow_window"]]
    passive_sum=sum(row["nbut_in_box_and_band_g"] for row in window_rows)
    peroxide_sum=sum(row["h2o2_in_box_and_band_g"] for row in window_rows)
    regional_depletion=(1-peroxide_sum/passive_sum)*100 if passive_sum else None
    return snapshots,dict(case=case,mode=mode,regional_outflow_depletion_pct=regional_depletion,max_height_msl_m=max(row["max_height_msl_m"] for row in snapshots),
                          max_during_window_msl_m=max(row["max_height_msl_m"] for row in window_rows),
                          outflow_snapshots=len(window_rows),
                          altitude_hits=sum(row["nbut_in_altitude_band_g"]>0 for row in window_rows),
                          box_and_altitude_hits=sum(row["nbut_in_box_and_band_g"]>0 for row in window_rows),
                          final_h2o2_g=snapshots[-1]["airborne_h2o2_g"],
                          final_nbut_g=snapshots[-1]["airborne_nbut_g"])

def write(path, data):
    with path.open("w",newline="") as stream:
        out=csv.DictWriter(stream,fieldnames=list(data[0]))
        out.writeheader()
        out.writerows(data)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs",type=Path)
    parser.add_argument("observed_windows",type=Path)
    parser.add_argument("--source",type=Path,default=HERE/"conus404_cache",help="CONUS404 staging directory")
    args=parser.parse_args()
    config=json.loads((HERE/"cases.json").read_text())
    with args.observed_windows.open() as stream:
        windows={row["case"]:window_offsets(row) for row in csv.DictReader(stream)
                 if row["case"] in CASES and row["role"]=="outflow" and "H2O2" in row["species"]}
    all_snaps=[]
    totals=[]
    for case in CASES:
        altitude=terrain(case,args.source)
        passive_reference=None
        for mode in MODELS:
            directory=args.runs/f"{case}_{mode}"
            n,total=deposition(directory/"cdump")
            snaps, summary=dump_summary(case,mode,directory/"PARDUMP",windows[case],
                                         config[case]["outflow_box"],altitude)
            passive=[tuple(r[k] for k in ("time_utc","max_height_msl_m","airborne_nbut_g",
                                         "nbut_in_altitude_band_g","nbut_in_box_and_band_g")) for r in snaps]
            if passive_reference is None:
                passive_reference=passive
            elif passive_reference!=passive:
                raise ValueError(f"{case}: passive transport differs between modes")
            if total["NBUT"]!=0 or (mode=="wet-off" and total["HPER"]!=0):
                raise ValueError(f"{case}: wet-off mass deposited")
            summary.update(h2o2_deposited_g=total["HPER"],nbut_deposited_g=total["NBUT"],cdump_intervals=n)
            totals.append(summary)
            all_snaps.extend(snaps)
            print(summary,flush=True)
    write(args.runs/"summary.csv",totals)
    write(args.runs/"particles.csv",all_snaps)

if __name__=="__main__":
    main()
