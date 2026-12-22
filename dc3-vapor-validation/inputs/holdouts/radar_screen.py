#!/usr/bin/env python3
"""Compare sampled NEXRAD composites to the nearest hourly CONUS404 frames."""
import argparse
import csv
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from metpy.io import Level2File
import numpy as np
from pyproj import Geod
from scipy.spatial import cKDTree

from conus404 import CASES, grid_bounds, unpack

KM=1000.
EFFECTIVE_RADIUS=6371000.*4/3
GEOD=Geod(ellps="WGS84")
REGIONS={"alabama": (34.75,36.15,-87.10,-85.50), "colorado_june_6": (39.55,41.60,-105.30,-102.45)}
LEVELS=np.arange(20,76,5)

def composite(path, lat, lon):
    radar=Level2File(str(path))
    factor=np.cos(np.radians(lat.mean()))
    tree=cKDTree(np.column_stack((lat.ravel(),lon.ravel()*factor)))
    grid=np.full(lat.size,-np.inf)
    for sweep in radar.sweeps:
        for ray in sweep:
            if b"REF" not in ray[-1] or ray[1] is None:
                continue
            header, strength=ray[-1][b"REF"]
            rng=(header.first_gate+header.gate_width*np.arange(strength.size))*KM
            elev=np.radians(ray[0].el_angle)
            height=np.sqrt(rng**2+EFFECTIVE_RADIUS**2+2*rng*EFFECTIVE_RADIUS*np.sin(elev))-EFFECTIVE_RADIUS
            keep=np.isfinite(strength)&(strength>=20)&(rng>=5*KM)&(rng<=180*KM)&(height>=750)
            if not keep.any():
                continue
            dist=EFFECTIVE_RADIUS*np.arcsin(rng[keep]*np.cos(elev)/(height[keep]+EFFECTIVE_RADIUS))
            site=ray[1]
            gate_lon,gate_lat,_=GEOD.fwd(np.full_like(dist,site.lon),np.full_like(dist,site.lat),
                                         np.full_like(dist,ray[0].az_angle),dist)
            distance,index=tree.query(np.column_stack((gate_lat,gate_lon*factor)))
            inside=distance<.028
            np.maximum.at(grid,index[inside],strength[keep][inside])
    return grid.reshape(lat.shape)

def iso(value):
    return datetime.fromisoformat(value.removesuffix("Z"))

def plot(case, directory, staging, output):
    name, (ctr_lat,ctr_lon,_,_) = case,CASES[case]
    geo=unpack(staging/"geo.dods")
    i0,i1,j0,j1=grid_bounds(ctr_lat,ctr_lon,geo)
    lat,lon=(geo[f][j0:j1+1,i0:i1+1] for f in ("XLAT","XLONG"))
    with (directory/"radar/manifest.csv").open() as stream:
        scans=list(csv.DictReader(stream))
    models={datetime.strptime(p.name[:10],"%Y%m%d%H"):p for p in (staging/name).glob("*_3d.dods")}
    cmap=plt.get_cmap("turbo")
    norm=BoundaryNorm(LEVELS,cmap.N)
    fig, axes=plt.subplots(2,len(scans),figsize=(11,6.4),sharex=True,sharey=True,layout="constrained")
    results=[]
    south,north,west,east=REGIONS[case]
    domain=(south<=lat)&(lat<=north)&(west<=lon)&(lon<=east)
    for column, scan in enumerate(scans):
        valid=iso(scan["scan_start_utc"])
        model_time=min(models,key=lambda t:abs(t-valid))
        storm=unpack(models[model_time])
        observed=composite(directory/"radar"/scan["filename"],lat,lon)
        simulated=storm["REFL_10CM"][0].max(axis=0)
        for row,(field,title) in enumerate(((observed,"NEXRAD "+valid.strftime("%H:%M")),
                                             (simulated,"CONUS404 "+model_time.strftime("%H:%M")))):
            ax=axes[row,column]
            image=ax.pcolormesh(lon,lat,np.where(field>=20,field,np.nan),cmap=cmap,norm=norm,shading="auto")
            ax.set_title(title+" UTC",fontsize=11)
            ax.set_xlim(west,east)
            ax.set_ylim(south,north)
            ax.set_aspect(1./np.cos(np.radians(ctr_lat)))
            ax.grid(alpha=.20)
        obs=(observed>=35)&domain
        mod=(simulated>=35)&domain
        results.append({"case":case,"scan_start_utc":valid.isoformat()+"Z","model_utc":model_time.isoformat()+"Z",
                        "radar_pixels_ge_35dbz":np.count_nonzero(obs),"model_pixels_ge_35dbz":np.count_nonzero(mod),
                        "overlap_pixels_ge_35dbz":np.count_nonzero(obs & mod)})
    fig.colorbar(image,ax=axes,shrink=.85,label="Composite reflectivity (dBZ)")
    fig.supxlabel("Longitude (°)")
    fig.supylabel("Latitude (°)")
    fig.savefig(output/f"{case}_radar_screen.png",dpi=160)
    plt.close(fig)
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases",type=Path,help="directory containing the two case inputs")
    parser.add_argument("staging",type=Path,help="CONUS404 source directory")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    rows=[]
    for case in CASES:
        rows.extend(plot(case,args.cases/case,args.staging,args.output))
    with (args.output/"radar_screen.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__=="__main__":
    main()
