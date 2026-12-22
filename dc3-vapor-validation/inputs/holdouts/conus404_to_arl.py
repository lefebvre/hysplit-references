#!/usr/bin/env python3
"""Convert retrieved CONUS404 subsets to HYSPLIT Lambert pressure-level grids."""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from conus404 import CASES, grid_bounds, unpack

# Resolve the boundary layer and both aircraft outflow heights.
PRESSURES = np.append(np.arange(1050, 199, -25), np.arange(190, 59, -10))
SURFACE = "SHGT PRSS TPP1 DIFR PBLH T02M U10M V10M".split()
UPPER = "HGTS TEMP UWND VWND WWND DIFW SPHU".split()
G = 9.81
RD = 287.04

def config(nx, ny, lat, lon):
    reference, antipode, orientation = 30., 50., -97.9
    lat1, lat2 = np.radians([reference, antipode])
    tangent = np.degrees(np.arcsin(np.log(np.cos(lat1)/np.cos(lat2)) /
                       np.log(np.tan(np.pi/4+lat2/2)/np.tan(np.pi/4+lat1/2))))
    setup = (tangent, orientation, reference, orientation, 4., 0., tangent,
             (nx+1)/2, (ny+1)/2, lat, lon, 0.)
    header = ("Model Type:".ljust(20)+"C404\n"+" "*20+"  99\n"+" "*20+"   2\n" +
              "".join(f"{v:30.5f}\n" for v in setup) +
              "".join(f"{n:24d}\n" for n in (nx,ny,len(PRESSURES)+1)))
    return header + "".join(f"{z:26.1f}{len(names):3d} {' '.join(names)}\n"
                           for z,names in [(0,SURFACE)]+[(z,UPPER) for z in PRESSURES])

def pressure_grid(data, surface):
    p = np.asarray(data["P"][0]/100., dtype=float)
    t = data["TK"][0]
    q = data["QVAPOR"][0]
    z = data["Z"][0]
    if np.any(np.diff(p,axis=0)>=0) or np.any(q<0) or np.any(~np.isfinite(p)):
        raise ValueError("Nonphysical vertical profiles in CONUS404 subset")
    u = (data["U"][0,:,:,1:] + data["U"][0,:,:,:-1])*0.5
    v = (data["V"][0,:,1:,:] + data["V"][0,:,:-1,:])*0.5
    w = (data["W"][0,1:] + data["W"][0,:-1])*0.5
    height = (z[1:]+z[:-1])*0.5
    virtual = t*(1+.6077*q)
    omega = -w*G*p/(RD*virtual)
    logp = np.log(p)
    row,col = np.indices(p.shape[1:])
    fields = [height,t,u,v,omega,q/(1+q)]
    for level in PRESSURES:
        k = np.clip(np.sum(p>=level,axis=0)-1,0,len(p)-2)
        lower, upper = logp[k,row,col], logp[k+1,row,col]
        weight = np.clip((np.log(level)-lower)/(upper-lower),0.,1.)
        out = [v[k,row,col]*(1-weight)+v[k+1,row,col]*weight for v in fields]
        # Below-ground heights continue the lowest layer hydrostatically.
        # Vertical motion is zero beneath the terrain.
        below = level>p[0]
        out[0][below] = (height[0] - RD*virtual[0]/G*np.log(level/p[0]))[below]
        out[4][level>surface["PSFC"][0]/100.] = 0.
        yield from out

def verify_levels(path, nx, ny, frames):
    """Check the fixed-width ARL index retained the requested pressure levels."""
    length = nx * ny + 50
    expected = [0, *PRESSURES]
    records = 1 + len(SURFACE) + len(PRESSURES) * len(UPPER)
    if path.stat().st_size != frames * records * length:
        raise ValueError(f"Unexpected ARL record count in {path}")
    with path.open("rb") as stream:
        for frame in range(frames):
            stream.seek(frame * records * length)
            header = stream.read(length)
            if header[14:18] != b"INDX" or header[50:54] != b"C404":
                raise ValueError(f"Missing C404 index at frame {frame}")
            at = 50 + 108
            for pressure in expected:
                packed = float(header[at:at+6])
                if packed != pressure:
                    raise ValueError(f"Incorrect ARL pressure {packed} hPa at frame {frame}; expected {pressure}")
                nfields = int(header[at+6:at+8])
                at += 8 + 8*nfields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging",type=Path,help="directory produced by conus404.py")
    parser.add_argument("case",choices=CASES)
    parser.add_argument("output",type=Path,help="new ARL file")
    parser.add_argument("--hysplit",required=True,type=Path)
    args=parser.parse_args()
    geo=unpack(args.staging/"geo.dods")
    latitude,longitude,start,end=CASES[args.case]
    i0,i1,j0,j1=grid_bounds(latitude,longitude,geo)
    j,i=(j0+j1)//2,(i0+i1)//2
    grid=config(i1-i0+1,j1-j0+1,geo["XLAT"][j,i],geo["XLONG"][j,i])
    library=args.hysplit.resolve()/"library"
    with TemporaryDirectory() as work:
        work=Path(work)
        cfg=work/"C404.CFG"
        cfg.write_text(grid)
        payload=work/"met.bin"
        with payload.open("wb") as out:
            for step in range(int((end-start).total_seconds()/3600)+1):
                stamp=start+timedelta(hours=step)
                files=args.staging/args.case
                met=unpack(files/f"{stamp:%Y%m%d%H}_3d.dods")
                sfc=unpack(files/f"{stamp:%Y%m%d%H}_2d.dods")
                out.write(struct.pack("=5i",stamp.year%100,stamp.month,stamp.day,stamp.hour,stamp.minute))
                values=(met["Z"][0,0],sfc["PSFC"][0]*0.01,sfc["PREC_ACC_NC"][0]*0.001,
                        sfc["PBLH"][0],sfc["T2"][0],sfc["U10"][0],sfc["V10"][0])
                for array in (*values,*pressure_grid(met,sfc)):
                    if not np.isfinite(array).all():
                        raise ValueError(f"Missing data at {stamp}")
                    out.write(np.asarray(array,dtype=np.float32).tobytes())
        packer=work/"pack_conus404"
        source=Path(__file__).with_name("pack_conus404.f90")
        subprocess.run(["gfortran","-I"+str(library/"hysplit"),str(source),
                        str(library/"libhysplit.a"),"-o",str(packer)],check=True)
        subprocess.run([str(packer),str(cfg),str(payload),str(args.output.resolve())],check=True)
        verify_levels(args.output, i1-i0+1, j1-j0+1, int((end-start).total_seconds()/3600)+1)

if __name__=="__main__":
    main()
