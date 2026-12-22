# Oklahoma DC3 1 km WRF meteorology

The local archive preserves the three ARL files used in the HYSPLIT replay and the corresponding regional NetCDF inputs used by `arw2arl`. The files have 1 km spacing, a 309 × 275 mass grid, 89 WRF mass levels above the surface, and a 10-minute output interval. All files retain the simulation's original dynamics with shifted valid times. The release, Stage IV rain, and aircraft sampling times stayed on observed UTC.

| Shift earlier | Valid times, May 29–30, 2012 UTC | Frames | HYSPLIT input | Converter input |
| ---: | --- | ---: | --- | --- |
| 60 min | May 29 23:00 to May 30 01:00 | 13 | [Primary ARL](wrf_dc3_1km_10min_shift60.arl) | [NetCDF subset](wrf_dc3_shift60_13frames.nc) |
| 50 min | May 29 23:10 to May 30 00:20 | 8 | [Timing sensitivity ARL](wrf_dc3_1km_10min_shift50_hour1.arl) | [NetCDF subset](wrf_dc3_shift50_8frames.nc) |
| 70 min | May 29 22:50 to May 30 00:00 | 8 | [Timing sensitivity ARL](wrf_dc3_1km_10min_shift70_hour1.arl) | [NetCDF subset](wrf_dc3_shift70_8frames.nc) |

The 60-minute dataset drove the wet-off, WRF-rain, and Stage IV-rain runs. The 50- and 70-minute datasets drove wet-off timing checks. The ARL runs can use the meteorology files directly. For the primary run, point the [Oklahoma case CONTROL](../oklahoma_hysplit/CONTROL) to the primary ARL file, set the run duration to two hours, and end concentration sampling on May 30 at 01:00 UTC. The [Stage IV inputs](../oklahoma_stage4_arl/README.md) provide the independent hourly surface rainfall field.

The NetCDF inputs are the cropped, timestamp-shifted files used for conversion. [Source files and conversion assumptions](../../../docs/dc3-oklahoma-wrf-references.md) identifies the original University of Maryland NetCDF streams and documents the surface proxies and rain accumulation handling.

To regenerate an ARL file, run NOAA `arw2arl` in a fresh working directory with the corresponding NetCDF, [WRFDATA.CFG](WRFDATA.CFG), and `-n89`. The converter's [ARLDATA.CFG](ARLDATA.CFG) records the projection, grid, variables and packing levels shared by all three cases.

```sh
arw2arl -i/path/to/wrf_dc3_shift60_13frames.nc -v/path/to/WRFDATA.CFG -n89 -owrf_dc3_1km_10min_shift60.arl
```

The six meteorology binaries total about 7.8 GB and are stored locally outside Git history. From this directory, `sha256sum -c SHA256SUMS` checks all six binaries and the converter configuration files. [SHA-256 manifest](SHA256SUMS)
