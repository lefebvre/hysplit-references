# Oklahoma Stage IV precipitation for HYSPLIT

The two daily ARL files supply observed surface rain to the Oklahoma replay from **18:00 UTC on May 29 to 02:00 UTC on May 30, 2012**, with the final hourly accumulation ending at 02:00. Use a separate three-dimensional meteorology file in `CONTROL` for winds, temperature, humidity and cloud diagnosis. HYSPLIT requires its primary meteorology to contain a precipitation field to activate wet removal. [Original GRIBs and source manifest](../oklahoma_stage4/manifest.csv), [NOAA ARL converters](https://ready.arl.noaa.gov/HYSPLIT_data2arl.php), [HYSPLIT startup check](../../../../hysplit/source/hymodelc.F#L1753).

| File | UTC record labels |
| --- | --- |
| [ST420120529.arl](ST420120529.arl) | May 29, 18:30 through 23:30 at 30-minute intervals |
| [ST420120530.arl](ST420120530.arl) | May 30, 00:00 through 02:00 at 30-minute intervals |

Copy both ARL files and [raindata.txt](raindata.txt) into the HYSPLIT run directory. Add `KWET=2` to the run's existing `&SETUP` namelist. Use [SETUP.kwet2.CFG](SETUP.kwet2.CFG) as the `SETUP.CFG` only when no other namelist settings are needed. To keep the ARL files in this archive, set line 1 of the run's `raindata.txt` to this directory with a trailing slash. The next three lines identify the filename pattern and the `TPP1` variable. Its stored unit is metres of water over one hour. The last line converts hourly depth to metres per minute. [HYSPLIT precipitation reader](../../../../hysplit/library/hysplit/prvals.f), [Particle-loop override](../../../../hysplit/source/parloop_ser.F#L795).

## Conversion and verification

Stage IV uses a polar stereographic grid. The converter selects the nearest source grid cell in projected coordinates at each node of a 0.04° latitude–longitude grid spanning 30–42°N and 106–89°W. The 426 × 301 subset covers the Oklahoma study region. Every selected source cell had valid precipitation. Each hourly mean rate appears at both half-hour interval ends for that hour. For example, the hour ending at 00:00 UTC appears at 23:30 and 00:00 at the same rate. The original hourly accumulation is preserved in time. HYSPLIT can fall back to its primary meteorology outside the supplied grid and time range. [Original NOAA Stage IV product](https://gdex.ucar.edu/datasets/d507005/).

The converter uses `pygrib` and PROJ to decode and regrid. It calls HYSPLIT's `PAKSET`, `PAKREC` and `PAKNDX` routines to write the packed records. The converter checks the original GRIB SHA-256 hashes, precipitation interval metadata, ARL record dates, and reconstructed grid values. The maximum absolute packing error was 0.1220 mm/h, measured against the regridded input. The check also confirmed that all zero-rain nodes stayed dry. A separate native `PRVALS` probe passed 128 queries covering wet and dry nodes, the two daily files, midnight rollover, startup and locations outside the grid.

To recreate the files, run from the case directory with Python, GNU Fortran and a built HYSPLIT `library/libhysplit.a`. The output directory must be new.

```sh
python3 -m pip install pygrib pyproj numpy
python3 stage4_to_arl.py inputs/oklahoma_stage4 /tmp/oklahoma_stage4_arl \
  --hysplit /home/lefebvre/projects/hysplit
```

[Conversion script](../../stage4_to_arl.py) · [NOAA library driver](../../pack_stage4.f90)
