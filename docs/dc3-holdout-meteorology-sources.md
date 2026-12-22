# Storm-specific meteorology for the DC3 holdouts

Archive checks completed December 16, 2026. The [current replays](../dc3-vapor-validation/inputs/holdouts/README.md) use hourly 4 km CONUS404 meteorology. Radar shows that the misplaced storm cores are the main constraint on using either replay to score peroxide scavenging. The following simulations offer a stronger starting point.

| Case | First-choice meteorology | Access |
| --- | --- | --- |
| Northern Alabama, May 21 | Li et al.'s 600 m WRF-Chem inner domain with lightning data assimilation, with the 3 km parent for coverage | The paper directs model-output requests to Yunyao Li. [Article](https://doi.org/10.1002/2017JD026461) |
| Northeastern Colorado, June 6–7 | NCAR's real-time 3 km DC3 WRF-ARW forecast initialized **June 6 at 12 UTC** | The legacy model catalog lists the WRF product family. The date-specific and product listings checked did not expose the 3-D output for the requested cycle. [NCAR campaign support](https://www.mmm.ucar.edu/field-campaigns/forecast-support/previous) · [Legacy forecast catalog](https://catalog.eol.ucar.edu/cgi-bin/dc3_2012/model/index2html.low_bandwidth) |

## Alabama

Li et al. evaluated storm structure against NEXRAD and evaluated convective transport against aircraft measurements. The Alabama setup used 15 km, 3 km, and 600 m grids with 10-minute outputs. Figure 1 gives observed and modeled reflectivity comparisons at 20:10, 20:20, and 20:50 UTC. Request the full inner-domain output for **18:30–23:00 UTC May 21** and the corresponding parent fields, keeping all native vertical levels and the archived timestamps. Coverage through the last GV sample at 21:14:30 UTC is essential. [Archived paper](li-2017-dc3-convective-transport.pdf) · [Alabama radar study](https://doi.org/10.1175/MWR-D-14-00250.1)

## Colorado

Cummings tested several 1 km WRF configurations during this event. Chapter 10.1 documents their storm-placement limitations and identifies the campaign's 12 UTC 3 km forecast as reproducing the observed convection and timing. That forecast used 15 km WRF-DART initialization. Ask NCAR MMM for native fields for **21:00 UTC June 6 through 02:00 UTC June 7**, from the **June 6 12 UTC operational campaign cycle**. Confirm the file cadence and whether the export includes 3-D vertical velocity before committing to the replay. [Cummings dissertation, §10.1](cummings-2017-dc3-dissertation.pdf#page=165) · [NCAR forecast design](weisman-2012-dc3-forecast.pdf)

If the forecast fields cannot be recovered, Colorado has an observation-based route. Lang demonstrated dual-Doppler wind synthesis from the actual June 6 CSU CHILL and Pawnee volumes. The NCAR order listings identify the daily files below. The order service requires an email address. Radar radial velocities can constrain three-dimensional storm winds in the overlapping radar coverage. A full dispersion driver still needs thermodynamics, rain, and winds outside that coverage from a model background or a new radar-constrained WRF replay. [Lang's retrieval example](lang-2017-dc3-dual-doppler.pdf#page=16) · [CHILL order listing](https://data.eol.ucar.edu/cgi-bin/codiac/fgr_form/id=353.084) · [Pawnee order listing](https://data.eol.ucar.edu/cgi-bin/codiac/fgr_form/id=353.095)

| UTC day | CHILL | Pawnee |
| --- | --- | --- |
| June 6 | `CHILL.20120606.dorade.tgz` | `PAW.20120606.dorade.tgz` |
| June 7 | `CHILL.20120607.dorade.tgz` | `PAW.20120607.dorade.tgz` |

## Acquisition and acceptance check

Request native WRF winds including `W`, `P/PB`, `T`, `QVAPOR`, `PH/PHB`, surface height and pressure, boundary-layer height, near-surface winds and temperature, total and convective rain accumulations as available, and projection and vertical-coordinate metadata. Request modeled reflectivity and hydrometeor mixing ratios for evaluating storm placement, rain exposure, and phase. Include any reset or restart metadata needed to difference rain accumulations across files. [NOAA ARW-to-ARL note](noaa-arw2arl-conversion.pdf)

Evaluate cell position, timing and depth against the archived NEXRAD volumes. Run the co-released passive tracer against the published outflow window before examining peroxide loss. Use the actual aircraft locations and matched samples for scheme scoring. The public operational HRRR archive starts in September 2014. The Utah experimental archive documentation lists surface analysis files. Neither provides a verified 3-D driver for these 2012 windows. [Operational HRRR archive](https://mesowest.utah.edu/html/hrrr/) · [Utah archive inventory](https://home.chpc.utah.edu/~u0553130/Brian_Blaylock/hrrr_FAQ.html)
