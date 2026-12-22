# Two DC3 soluble-gas holdouts

[Northern Alabama, May 21](alabama/README.md) and [northeastern Colorado, June 6–7](colorado_june_6/README.md) bracket the published peroxide scavenging estimates for the four DC3 storms. Both cases have runnable HYSPLIT controls, paired passive and peroxide emissions, 4 km CONUS404 meteorology in ARL format, observed Stage IV rain, and original NEXRAD volumes with exact source manifests and SHA-256 checksums. The cases retain the [existing aircraft windows](../flight_windows.csv) and [the published scoring targets](../../../docs/bela-2016-dc3-vapor-targets.csv). [Bela et al. (2016), Figures 6–7 and Tables 5, 8–9](../../../docs/bela-2016-dc3-soluble-gases.pdf)

| Case | Observed H₂O₂ loss | Passive tracer in outflow altitude band and approximate area | Readiness |
| --- | ---: | ---: | --- |
| Alabama | 66 ± 8% | 0 of 24 minutes | The tracer reached the right altitude away from the sampled area. |
| Colorado | 97 ± 3% | 7 of 13 minutes | The tracer reached the broad sampling area. The radar screen showed displaced convective cores. |

The screening used HYSPLIT v5.5.0 with a one-minute step, seed 1, and one gram each of `HPER` and passive `NBUT` released together from a point approximating the published DC-8 inflow segment. The two legacy `WETGAS` runs used the same winds and changed only the precipitation input. Each passive trajectory screen counted one-minute snapshots in the published altitude range and an approximate geographic box read from the paper. All six runs completed. HYSPLIT logged an off-domain warning for both regional grids. Final passive mass was 1.0000 g in Alabama and 0.9999 g in Colorado. The aircraft merge and exact trajectories are needed to compute holdout scores. Both cases still need radar-constrained transport for a like-for-like model comparison. [Run diagnostics](results/summary.csv) · [Minute-level particle diagnostics](results/particles.csv) · [Radar overlap diagnostic](results/radar_screen.csv)

## Run HYSPLIT

From this directory, use a built `hycs_std` and a new destination for each case and mode. The runner shares the boundary tables from the [original Oklahoma input set](../oklahoma_hysplit/README.md). Runs produce a concentration dump every ten minutes and a particle snapshot each minute.

```sh
model=/home/lefebvre/projects/hysplit/exec/hycs_std
for case in alabama colorado_june_6; do
  for mode in wet-off native-rain stage4; do
    python3 run_holdout.py "$case" "/tmp/dc3-holdout-runs/${case}_${mode}" --model "$model" --mode "$mode"
  done
done
python3 diagnose_holdouts.py /tmp/dc3-holdout-runs ../flight_windows.csv
```

The diagnostic script requires NumPy, SciPy, and the local CONUS404 subset cache for terrain. It verifies identical passive transport across the wet modes and integrates the level-zero deposition. Its regional peroxide metric is one minus the ratio of summed peroxide and passive-tracer particle masses over the approximate outflow box and altitude band. Equal emissions make the wet-off regional mass ratio one. Aircraft scoring instead uses co-sampled gas and tracer mixing ratios with matched inflow and outflow cohorts.

## Meteorology and observations

[Storm-specific meteorology sources](../../../docs/dc3-holdout-meteorology-sources.md) documents the higher-fidelity candidates and their access. The [WRF hindcast plan](../../../docs/dc3-holdout-wrf-plan.md) specifies how to build and evaluate a local Colorado replay first, and the options for Alabama once Colorado is complete.

- **CONUS404.** The replay used hourly, 4 km WRF fields from the GDEX `d559000` 2-D and 3-D collections. Both 81 × 81 subsets use the original archive clock. The WRF archive exposes total pressure, air temperature and geometric heights. The converter destaggers the winds, interpolates in log-pressure to 49 pressure surfaces, and converts `W` to pressure velocity using the local virtual temperature. Below-ground heights use a hydrostatic extension of the lowest level, with zero vertical motion there. The model uses its default vertical interpolation and profile-based surface stability. The native rain rate is the archive's `PREC_ACC_NC` over the preceding hour. Each case's source manifest records the subset URLs and SHA-256. [GDEX archive](https://doi.org/10.5065/ZYY0-Y036) · [CONUS404 paper](https://doi.org/10.1175/BAMS-D-21-0326.1) · [USGS data release](https://doi.org/10.5066/P9PHPK4F)
- **Stage IV.** Each case contains hourly GRIBs and the time-labeled `TPP1` ARL files used by `KWET=2`. The converter uses nearest-neighbor sampling on a regional 0.04° grid and encodes each hourly rate in two half-hour records. Rain accumulation is a surface observation. It gives no direct estimate of how long the sampled parcel spent in liquid cloud or ice. [Stage IV dataset](https://gdex.ucar.edu/datasets/d507005/) · [Converter](../../stage4_to_arl.py)
- **Radar.** The cases retain three original Level II scans each. The screening comparison remaps observed reflectivity gates to the WRF crop and compares a radar composite with the closest hourly modeled composite. It uses gates at 5–180 km range and above 750 m relative to the radar antenna. The 35 dBZ overlap is a geometric screening diagnostic. The scan geometry, beam coverage and hourly model timestamps limit pixel-scale interpretation. The map comparisons show substantial cell displacement during the outflow windows. [NOAA archive](https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar) · [Public Level II objects](https://registry.opendata.aws/noaa-nexrad/)
- **Aircraft data.** The existing [NASA manifest](../nasa_granules.csv) gives the exact Version 1 merges and download URLs. NASA retrieval requires Earthdata sign-in. The NCAR catalog lists both dates in the DC-8 WAS and GV TOGA order forms. The NCAR order service requires an email address. Both case folders document the published cohorts and cloud mask. The replay uses approximate geometry digitized from the published figures. [NASA merge catalog](https://data.nasa.gov/dataset/dc3-merge-data-files-c96d4) · [NCAR DC-8 WAS](https://doi.org/10.26023/TS5C-4X1T-G901) · [NCAR GV TOGA](https://doi.org/10.26023/4KAB-SKWC-JK01)

## Rebuild the inputs

The local `conus404_cache/` holds the meteorology subset responses used for these conversions. Git ignores this cache. `conus404.py` recreates it with curl and NumPy. `conus404_to_arl.py` uses gfortran and the HYSPLIT packing library. `radar_screen.py` uses MetPy, pyproj and Matplotlib in addition to NumPy and SciPy.

```sh
hysplit=/home/lefebvre/projects/hysplit
python3 conus404.py conus404_cache
python3 conus404_to_arl.py conus404_cache alabama /tmp/conus404_alabama.arl --hysplit "$hysplit"
python3 conus404_to_arl.py conus404_cache colorado_june_6 /tmp/conus404_colorado.arl --hysplit "$hysplit"
python3 ../../stage4_to_arl.py alabama/stage4 /tmp/dc3-al-rain --hysplit "$hysplit" --bounds -90.8 33 -84 37.6
python3 ../../stage4_to_arl.py colorado_june_6/stage4 /tmp/dc3-co-rain --hysplit "$hysplit" --bounds -106.4 38.2 -100.4 42.8
python3 radar_screen.py . conus404_cache /tmp/dc3-radar-screen
(cd alabama && sha256sum -c SHA256SUMS)
(cd colorado_june_6 && sha256sum -c SHA256SUMS)
```
