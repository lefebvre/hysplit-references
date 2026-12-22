# WRF hindcast plan for the Colorado and Alabama DC3 holdouts

Build one reproducible WRF-ARW meteorology workflow and complete it for the Colorado storm first. Steps 1–4 cover Colorado only. Alabama waits for a decision in step 5, made with the Colorado results, the measured cost, and the availability of Li et al.'s output or code. The build, domain design, output, ARL conversion and scoring carry over to Alabama if it goes ahead.

Colorado starts with three parallel runs: a free NAM-ANL control, RAP initial conditions, and assimilation of surface and sounding observations before initiation. Radar assimilation is held back until a run fails the acceptance criteria in a way radar can correct. Assimilation ends before the tracer release. Fix the acceptance criteria before the first run. Keep the legacy HYSPLIT gas sink and any future NAME-style candidate on the same accepted meteorology, source, rain forcing, and aircraft sample cohort. [Current CONUS404 baselines](../dc3-vapor-validation/inputs/holdouts/README.md) · [Storm-specific meteorology sources](dc3-holdout-meteorology-sources.md)

## What earlier simulations established

Cummings tested 12 and 18 UTC starts, NAM-ANL, ECMWF, NARR and GFS initial conditions, Morrison, Thompson and NSSL microphysics, YSU and MYJ boundary layers, 1 km single domains and 3 → 1 km nests, lightning data assimilation and convective damping for Colorado. None placed the convection satisfactorily. GFS and NARR lacked the Denver Cyclone, and NAM-ANL and ECMWF lacked the north-northwesterly low-level winds between Denver and the Front Range. A free NAM-ANL run is therefore expected to reproduce this error. [Cummings dissertation, §10.1](cummings-2017-dc3-dissertation.pdf#page=165) · [Table 14](cummings-2017-dc3-dissertation.pdf#page=167)

The campaign's 12 UTC 3 km forecast did reproduce the Colorado convection and timing. Its initial state came from a 50-member, 15 km WRF-DART ensemble with GFS boundaries, which is the likelier source of its skill. The sources disagree on its physics: Cummings describes Morrison and YSU, and Weisman's pre-campaign description lists Thompson and MYJ. Treat the physics as unresolved and the data assimilation as the transferable lesson. [Weisman (2012), forecast design](weisman-2012-dc3-forecast.pdf#page=3)

## Proposed configuration

All times are UTC on June 6–7, 2012. The domain center and time window are proposed settings for review.

| WRF integration and initial and boundary data | Inner-domain coverage | H₂O₂ outflow to reproduce |
| --- | --- | --- |
| Jun 6 12:00 to Jun 7 03:00. NAM-ANL at Jun 6 12:00 and 18:00 and Jun 7 00:00 and 06:00. Run `real.exe` through 06:00 so the last boundary interval is defined, and stop `wrf.exe` at 03:00. | 451 × 361 points centered near 40.5°N, 103.8°W. Cover the Front Range convergence near 105°W, both sampled cells, and the eastward anvil past the outflow box edge at 102.45°W. | DC-8, Jun 6 23:56:30 to Jun 7 00:09:30 at 11.81–11.92 km MSL. |

Use Lambert-conformal, fixed **9 → 3 → 1 km** nests with 3:1 ratios. Start domain layout review with approximately 181 × 181 and 241 × 241 points for the outer two domains and the inner size above. Each inner dimension is a multiple of three plus one. Plot terrain, radar coverage, and the aircraft legs on the domains before fixing the nest locations. Keep the inflow, updrafts and outflow at least 50 km inside the inner-nest boundary zone. Start with about 55 vertical levels and a 50 hPa top, with enough levels through the boundary layer, freezing region and 10–12 km outflow. Save outer-domain history every 30 minutes, the 3 km output every 10 minutes and the 1 km output every 5 minutes. Retain restart files around storm initiation and the start of the relevant aircraft legs. [Published aircraft windows](../dc3-vapor-validation/inputs/flight_windows.csv)

Set `do_avgflx_em = 1` on every domain. The history files then carry winds averaged over each output interval and coupled to the column dry-air mass. At 1 km with 5-minute output, a single snapshot of `W` undersamples evolving updrafts. These fields cannot be recovered after the run.

Use Morrison two-moment microphysics, YSU, Noah, RRTMG, and the Grell-Freitas scale-aware cumulus scheme on the 9 km grid only. Deep cumulus parameterization stays off on the 3 and 1 km grids. Run Thompson microphysics as a single-change sensitivity. A short pilot sets the time step and MPI layout from the observed stability, timing and output size. Prioritize the placement of the low-level convergence. The later GV inflow and early HNO₃-only GV outflow remain separate cohorts in the aircraft comparison.

## Data assimilation timing

Each analysis update adds increments that are not in dynamical balance with the model. Vertical motion adjusts noisily afterwards, and a time-averaged mass flux spanning an update loses its mass consistency. HYSPLIT particles moving through that interval follow winds partly set by the analysis. Observations should therefore set the storm environment and placement, while transport follows continuous model dynamics. End the last analysis update at least 30 minutes before the tracer release, by 21:30 on June 6 (release 22:14).

## Acceptance criteria

Fix these values before the first WRF run. The numbers are proposals for review. Steps 2 and 3 use them to accept a run or to escalate, and step 4 uses them to qualify transport. Changing a value after a run has been scored requires a recorded reason and a rescore of every earlier run.

- **Initiation.** The modeled target cell first reaches 35 dBZ within 30 minutes of the observed cell.
- **Position.** The modeled cell centroid lies within 20 km of the observed centroid at each radar time from the inflow window through the end of the outflow window.
- **Footprint.** The modeled and observed ≥35 dBZ footprints overlap at every one of those radar times.
- **Depth.** The 18 dBZ echo top lies within 2 km of the observed top during active lofting.
- **Transport.** Wet-off passive tracer from the unchanged source is present in at least half of the outflow merge samples in the aircraft window, and in no fewer than three.

When radar data are assimilated, evaluate the radar criteria only against withheld scans or an independent radar. When surface observations are assimilated, verify the low-level winds against withheld stations. Record every configuration run, including failures, in a run register with its namelist, inputs, assimilation times and scores.

## 1. Build the model and stage the observations

1. Pin the existing WRF v4.8.1 checkout and a WPS release tag. No WPS checkout exists yet. Build the real-data ARW executables, WPS and WRFDA with consistent compilers, NetCDF C and Fortran, and MPI for the production runs. WRFDA is a separate build of the same source (`./configure wrfda`) in its own directory. Record versions, build configuration, and logs. Verify `geogrid.exe`, `ungrib.exe`, `metgrid.exe`, `real.exe`, `wrf.exe` and `da_wrfvar.exe` in a clean pilot directory. [WRF initialization guide](https://www2.mmm.ucar.edu/wrf/site/documentation/users_guide/real_initialization.html) · [WPS guide](https://www2.mmm.ucar.edu/wrf/site/documentation/users_guide/wps.html) · [WRFDA guide](https://www2.mmm.ucar.edu/wrf/site/documentation/users_guide/wrfda.html)
2. Retrieve the original [12 km NAM analyses](https://gdex.ucar.edu/datasets/d609000/), the [RAP 13 km hourly analyses](https://www.ncei.noaa.gov/products/weather-climate-models/rapid-refresh-update) and the [WPS mandatory geographic data](https://www2.mmm.ucar.edu/wrf/users/download/get_sources_wps_geog.html). RAP became operational on May 1, 2012 and assimilates surface observations hourly. Cummings did not test it. Check whether each 2012 file is GRIB1 or GRIB2 and select the matching variable table. Verify the individual archive objects, pressure levels, moisture, and surface and soil fields. Keep URLs, cycle times and SHA-256 hashes. If a package lacks the required fields, fall back to [ERA5](https://gdex.ucar.edu/datasets/d633000/) and document the switch. The existing CONUS404 ARL subset serves as the HYSPLIT comparison input.
3. Retrieve [NCEP PREPBUFR](https://gdex.ucar.edu/datasets/d337000/) surface, sounding and aircraft observations from 12:00 through the release, and MADIS mesonet data where available. Choose the withheld verification stations before the first assimilation run and record them in the run register.
4. Gather consecutive KFTG Level II volumes from before initiation through the outflow. Use the existing scans as initial anchors and retain Stage IV at its observed UTC times. Include pre-storm soundings to check the inflow profiles and local convergence. Retrieve the DC-8 and GV merges for aircraft position, altitude, cloud water, and paired gas and tracer samples through the existing access paths. Add CHILL/Pawnee only if needed for dual-Doppler constraints. [Data access and exact radar products](dc3-holdout-meteorology-sources.md) · [Aircraft granule manifest](../dc3-vapor-validation/inputs/nasa_granules.csv)

**Deliverable** — a reproducible build including WRFDA, input and observation manifests, the withheld station list, domain plots showing the observation coverage, and the fixed acceptance criteria.

## 2. Execute and evaluate the initial runs

1. Run WPS and `real.exe` for the control. Verify the complete time axis, parent and child geometry, boundary updates, and initial profiles. Run a short pilot with the intended history fields and estimate full-run storage and compute from the measured cost. Confirm that the pilot output contains every field listed below.
2. Run the three configurations in parallel. Each differs from the control in one respect.
   - **Control.** Free-running from NAM-ANL.
   - **RAP.** Free-running from RAP analyses, with hourly RAP boundaries.
   - **Surface and sounding assimilation.** NAM-ANL background with WRFDA 3DVar cycled hourly from 12 to 18 UTC on the 9 and 3 km domains, using PREPBUFR and MADIS observations except the withheld stations. Use the background-error statistics distributed with WRFDA (CV3), which need no domain-specific estimation. Verify observation counts, innovations and analysis increments in the first cycle before cycling. Run freely from 18 UTC.
3. Save these fields in every run:
   - native model-level `U`, `V` and `W`, `AVGFLX_RUM`, `AVGFLX_RVM` and `AVGFLX_WWM`
   - `P` and `PB`, perturbation potential temperature, `PH` and `PHB`, `ALT`, `MU`, `MUB`, `MUU` and `MUV`
   - `QVAPOR`, hydrometeor mixing ratios and reflectivity
   - `HGT`, `PSFC`, `PBLH`, `UST`, `ZNT`, `HFX`, `LH`, `SWDOWN`, `T2`, `U10` and `V10`
   - `MAPFAC_M`, `MAPFAC_U` and `MAPFAC_V`, with the projection and vertical-coordinate metadata
   - `RAINC` and `RAINNC` accumulations
   
   `RAINC` is zero on the 3 and 1 km grids because cumulus is off there. Record restart times so accumulations can be differenced correctly.
4. Match individual cells to radar across the inflow, active lofting and outflow windows. Compare initiation time, centroid and track, ≥35 dBZ footprint and overlap, and consistently defined echo tops against the acceptance criteria. Compare hourly modeled rainfall to Stage IV on common support. Check pre-storm low-level wind, moisture and stability against the available soundings and the withheld stations. Check the Denver Cyclone circulation and the north-northwesterly flow along the Front Range in each run. Preserve observed UTC throughout. Time or location adjustments belong in labeled sensitivity runs.
5. Convert each run to ARL as in step 4.1 and run the wet-off tracer screen from step 4.2. Score transport against the acceptance criteria.

**Deliverable** — native WRF output, paired radar comparisons, Stage IV comparisons, the tracer screens, and a diagnosis of any storm-position, timing, or depth error. Show how far the RAP and assimilation runs moved the low-level circulation and the storm from the control. The current CONUS404 tracer overlap is insufficient on its own because its modeled core is displaced.

## 3. Add storm constraints if the initial runs miss

Use the diagnosed error to choose the next constraint. Change one input or physics choice at a time. Correct the pre-storm environment before the storm itself: radar cannot correct convergence before initiation, because there are no echoes yet. Follow the [data assimilation timing](#data-assimilation-timing) rule for every run.

- **Combinations.** If RAP and surface assimilation each correct part of the error, cycle the assimilation on a RAP background. WRF observation nudging that ends before 21:30 is an alternative to 3DVar cycling.
- **Radar assimilation.** If initiation is right but the cell still drifts from the observed track, prepare quality-controlled reflectivity and dealiased radial velocity and convert them to the WRFDA observation format. Verify observation counts and analysis increments in a single cycle before cycling near initiation. Keep the run without radar as the control. Withhold selected scans or an independent radar for verification. End the cycling by 21:30. [WRFDA radar documentation](https://www2.mmm.ucar.edu/wrf/site/documentation/users_guide/wrfda.html)
- **Cost of radar assimilation.** The 3 and 1 km grids need their own background-error statistics (CV7 through `gen_be`), estimated from pairs of forecasts. Budget those forecasts before starting.
- **Independent checks.** Use CHILL/Pawnee retrievals to check updraft and outflow winds where dual-Doppler geometry is good. If the historical NCAR forecast becomes available, screen it by the same criteria as the local hindcasts. Cummings found lightning assimilation did not improve this storm. [Colorado retrieval example](lang-2017-dc3-dual-doppler.pdf#page=16)

**Deliverable** — a comparison showing whether the extra constraints improved the sampled storm's location, timing and depth, with the assimilation times of each run.

## 4. Convert to ARL and qualify the case for scavenging

1. Convert the accepted inner-domain window with NOAA `arw2arl`. Start from `WRFDATA.CFG.masscoupled` in HYSPLIT's `data2arl/arw2arl` directory rather than the generated `-c2` configuration. Besides the averaged winds, `MUU`, `MUV`, the map factors and the surface fluxes, it maps `MUB` to `MUBA`, `MU` to `MUPE` and `ALT` to `ALT0`, which HYSPLIT's WRF vertical interpolation needs. Keep their conversion factors at 1.0: HYSPLIT adds `MUBA` and `MUPE` into the dry hydrostatic surface pressure minus the model-top pressure, in Pa, and reads `ALT0` as inverse dry density in m³/kg. Remove `TKE_PBL` and the convective flux fields, which this configuration does not produce, and match the counts and the `cnv2dv` list length to the remaining fields. `arw2arl` writes `hybrid_wrfvcoords.txt` for WRF's hybrid vertical coordinate. Place it in the same directory as the ARL file; without it, HYSPLIT falls back to its default sigma interpolation. Begin the converted window one output interval early so the first packed rain increment is not zero. Check native and decoded ARL profiles through an updraft and a background column. Check grid registration, vertical coordinate and pressure-velocity units, levels through the anvil, precipitation increments across restarts, and the HYSPLIT log. Confirm the time-averaging, `MUBA` and `MUPE` notices, and that no fallback warnings appear for `ALT0` or the hybrid coordinate file. Exercise a parent-grid fallback only if trajectory coverage requires it. [NOAA converter note](noaa-arw2arl-conversion.pdf)
2. Run the unchanged wet-off source first. Compare the tracer's altitude, location, and arrival time against the aircraft windows and the current CONUS404 result. Once the aircraft merges are available, use actual coordinates and sampling intervals and assess passive-tracer dilution by cohort. Use the broad outflow box for screening and retain the exact aircraft heights for co-sampling. A single tracer hit in the broad box is insufficient.
3. Qualify transport against the fixed acceptance criteria before reviewing peroxide loss. Report radar time and position offsets, echo-top error, passive-tracer dilution, the count of matched samples, and any assimilation updates inside the transport window. If coverage remains inadequate, retain the run as a transport sensitivity.
4. After transport qualifies, run wet-off, legacy `WETGAS`, and the gas-specific NAME-style candidate when available. Compare native WRF rain and Stage IV in paired forcing tests, keeping winds and cohorts fixed. Report aircraft-normalized scavenging separately from surface deposition.
5. Preserve the accepted WRF and ARL files, namelists, manifests, logs, run register and scores in `hysplit-references`, with large binaries kept locally and checksummed. [Existing measurement and scoring workflow](../dc3-vapor-validation/README.md)

**Completion condition** — Colorado has either a versioned meteorological driver that supports paired aircraft scoring or a reproducible record of the specific transport or observation gap that prevents scoring.

## 5. Decide on Alabama

Make this decision after Colorado reaches its completion condition. Until then, no Alabama data are staged and no Alabama runs are made.

### What constrains the Alabama case

Li et al.'s best Alabama simulation started at 15 UTC from 3-hourly GFS fields, with WSM6 microphysics, YSU, Noah, RRTMG, Grell 3-D cumulus on the 15 km grid only, and lightning data assimilation from the North Alabama Lightning Mapping Array. NAM-ANL initial conditions gave too much precipitation for this storm. Their model "failed to simulate the storm without the help of LDA." The lightning assimilation followed Fierro et al.: it continuously nudged water vapour toward saturation in grid columns with observed lightning. Li et al. raised coefficient A to 0.93, so nudged columns reach at least 93% of saturation. They moved the nudged layer down to 285–261 K, scaled C to the array's VHF source counts, and reduced relative humidity to 75% across the domain, from the lifted condensation level to 6 km, for the 3 hours before initiation. [Li et al. (2017), §3.1 and Table 1](li-2017-dc3-convective-transport.pdf#page=8) · [§3.3 and §4](li-2017-dc3-convective-transport.pdf#page=10)

WRF v4.8.1 does not provide this scheme. The Registry still declares Fierro-style lightning nudging options (`nudge_lightning`, `nudge_light_times`, `nudge_light_timee`, `nudge_light_int`, `path_to_files`), but no code reads them and the gridded lightning field `ltg_dat` is commented out. WRF's `lightning_option` schemes only predict flash rates from the simulated storm. WRFDA has a different, 3DVar lightning operator: it converts observed flash rates into updraft, divergence and water-vapour pseudo-observations, applied at each analysis time.

The Alabama cells formed after the DC-8 inflow sampling, and the tracer release is at 19:31 on May 21. Lightning or radar assimilation that places the cells must therefore continue into the transport window, contrary to the Colorado timing rule. Continuous nudging disturbs the averaged winds less than intermittent analysis updates.

Nudging toward saturation also changes the humidity HYSPLIT uses to define cloud. HYSPLIT's wet removal reads only surface precipitation, temperature and humidity. It places the cloud base where relative humidity reaches `RHB` (default 80%) and the top where it falls to `RHT` (60%), and it does not read hydrometeors. Nudged columns would be treated as cloud, so part of the modeled scavenging would come from the assimilation.

### Inputs to the decision

- Which Colorado configuration qualified transport, if any, and whether radar assimilation was needed.
- The measured cost per 1 km run, storage per run, and the effort the WRFDA work took.
- Whether Yunyao Li can provide the Alabama model output or the modified lightning assimilation code. This request has the longest lead time. Sending it during the Colorado work keeps options A and B open without committing to either.

### Options

- **A. Screen Li et al.'s output.** If their 600 m and 3 km fields are provided, convert them as in step 4.1 and apply the acceptance criteria. No new WRF runs are needed. Their fields include nudging through the transport window, so the scavenging caveats below apply.
- **B. Run local WRF with ported lightning nudging.** Use the Colorado workflow with the configuration below. Port Li et al.'s scheme on its own branch, using the existing Registry options and their code or their equation (1) and humidity damping. Retrieve the array's VHF source data for 15:00–22:00 on May 21 and grid it to the 3 and 1 km domains at the nudging interval. Test the port before any Alabama run:
  - With no lightning input, output is bit-identical to the unmodified build.
  - In a single-column test, water-vapour increments match equation (1) with Li et al.'s coefficients and stay within the 285–261 K layer.
  - The humidity damping applies only during its scheduled 3 hours and only between the lifted condensation level and 6 km.
  
  Run a free GFS control, the step 2 surface and sounding assimilation cycled from 15 to 18 UTC, and the lightning nudging run in parallel. If assimilation and nudging each correct part of the error, run the nudging on the assimilated background.
- **C. Run local WRF with WRFDA lightning assimilation.** Use the existing 3DVar lightning operator instead of a port. Its updates are intermittent and fall inside the transport window. Record every update time and check the averaged fluxes across them.
- **D. Keep Alabama as a transport sensitivity.** Retain the CONUS404 replay and record the specific transport gap that prevents aircraft scoring.

Proposed configuration for options B and C, all times UTC on May 21, 2012:

| WRF integration and initial and boundary data | Inner-domain coverage | H₂O₂ outflow to reproduce |
| --- | --- | --- |
| May 21 15:00 to May 22 00:00. GFS fields every 3 hours from May 21 15:00 to May 22 00:00, as in Li et al. Confirm which cycles and forecast hours supply the off-synoptic times. | 361 × 361 points centered near 35.4°N, 86.5°W. Cover the prefrontal inflow and cell development over northern Alabama and southern Tennessee, plus the GV anvil leg. | GV, May 21 20:50:30 to 21:14:30 at 10.04–10.06 km MSL. |

Use WSM6 microphysics with the Colorado physics otherwise, and run Morrison as a single-change sensitivity. Prioritize the timing of weak prefrontal initiation. Verify against KHTX, adding ARMOR if KHTX coverage is insufficient. [Alabama radar study](https://doi.org/10.1175/MWR-D-14-00250.1)

For any option with lightning nudging or assimilation:
- Report the fraction of modeled peroxide removal that occurs in nudged columns while nudging is active.
- Compare HYSPLIT's humidity-defined cloud layer with the native WRF cloud water and ice along the sampled cells.
- Record whether the pre-initiation humidity damping changed the cloud layer at the release.
