# Runnable DC3 Oklahoma HYSPLIT input set

This concentration case runs from May 29, 2012 at 23:00 UTC through May 30 at 02:00 UTC. It releases one gram each of gaseous H₂O₂ and a passive *n*-butane tracer. The primary controls use the standard HYSPLIT gas wet-removal branch for H₂O₂ with `WETGAS=83000` mol/(L atm) and use the observed Stage IV precipitation through `KWET=2`. [Case and observation targets](../../README.md), [HYSPLIT gas scavenging inputs](https://hysplit2.arl.noaa.gov/hysplitusersguide/S314.htm).

| Input | What it supplies |
| --- | --- |
| [CONTROL](CONTROL) | Source, dates, species, deposition settings, and output grids. Ten-minute concentration averages include a level-zero deposition field and layers through 14 km MSL. |
| [SETUP.CFG](SETUP.CFG) | One-minute integration, a fixed seed, co-located H₂O₂ and passive tracer mass slots, Stage IV rain, and hourly particle dumps. Source heights use `KMSL=1`. |
| [Hourly NAM meteorology](met/nams_oklahoma_20120529_22-20120530_02.arl) | Five 12 km NAM hybrid-coordinate frames from 22:00 UTC through 02:00 UTC. The regional subgrid retains all 40 vertical levels and the native precipitation field. |
| [raindata.txt](raindata.txt), [May 29 rain](rain/ST420120529.arl), and [May 30 rain](rain/ST420120530.arl) | Stage IV external precipitation inputs. |
| [ASCDATA.CFG](ASCDATA.CFG) and `bdyfiles/` | Land use, roughness and terrain tables bundled from HYSPLIT. |

The source is a single point at **36.00°N, 97.20°W and 1,250 m MSL**, released from 23:10 through 23:16 UTC at 10 g/h per species. I estimated the horizontal position from the plotted southern inflow segment in Figure 1a. The altitude and rounded release window come from Table 5. The one-gram releases are normalized tracers for comparing the effects of wet scavenging. Exact flight coordinates, background profiles and mass fields would be needed for a quantitative comparison with the sampled inflow and anvil. [Bela et al., Figure 1 and Table 5](../../../docs/bela-2016-dc3-soluble-gases.pdf).

## Run the input set

From this directory, use a fresh output directory for each run and point the runner to a built `hycs_std`. The runner copies configuration files and links the static data into each run directory. The Stage IV case can also be run directly by invoking `hycs_std` in this directory.

```sh
python3 run.py /tmp/dc3-ok-stage4 --model /home/lefebvre/projects/hysplit/exec/hycs_std
python3 run.py /tmp/dc3-ok-nam --mode nam --model /home/lefebvre/projects/hysplit/exec/hycs_std
python3 run.py /tmp/dc3-ok-wet-off --mode wet-off --model /home/lefebvre/projects/hysplit/exec/hycs_std
```

The NAM mode uses [the native-rain setup](variants/SETUP.nam_rain.CFG). The wet-off mode also uses [the wet-off CONTROL](variants/CONTROL.wet_off). The two wet runs use the same gas removal equation and differ in precipitation forcing. The gas-specific NAME candidate needs its own executable or input support before it can be added to this comparison.

## Execution checks

All three runs reached 02:00 UTC with 18 concentration sampling intervals. The Stage IV run opened both rain files and logged zero precipitation fallback warnings. The passive tracer finished with one gram and identical particle positions across the three runs. Integrating the level-zero grid and adding the final airborne mass closed the H₂O₂ budget to within (4 	imes 10^{-6}) g in these runs.

| Mode | Final airborne H₂O₂ (g) | Cumulative ground H₂O₂ (g) |
| --- | ---: | ---: |
| Stage IV rain | 0.73415 | 0.26585 |
| NAM rain | 0.85298 | 0.14701 |
| Wet-off | 1.00000 | 0.00000 |

The highest particle at the end was about 5.04 km AGL. All output layers at and above the 10 km MSL level were empty throughout the run. The Oklahoma DC-8 outflow samples were collected at 10.34–10.70 km MSL. The simulations demonstrate runnable inputs and the effect of changing the rain field. The aircraft comparison requires meteorology that reproduces the observed storm lofting and co-sampling of the aircraft legs. [Bela et al., Table 5 and model configuration](../../../docs/bela-2016-dc3-soluble-gases.pdf).

## Meteorology provenance

The [source manifest](met/sources.csv) records the two NOAA ARL NAM objects, the exact byte ranges and range checksums. The two chunks were concatenated chronologically and NOAA's `xtrct_grid` was used with geographic corners 31°N, 104°W and 41°N, 90°W. All 40 native levels were retained. The resulting grid is 97 × 109 and the archived file SHA-256 is `18d7f24727095e5a96e4b1f395a8f425d544215214a8c67969b1f0645fc1ed6d`. [NOAA ARL meteorological archive](https://hysplit2.arl.noaa.gov/archives.php), [HYSPLIT subgrid utility](../../../../hysplit/source/xtrct_grid.f), [Stage IV conversion notes](../oklahoma_stage4_arl/README.md).
