# Northern Alabama · May 21, 2012

This weak multicell storm was sampled by the DC-8 at inflow and by the GV at outflow. Bela et al. report H₂O₂ scavenging of **66 ± 8%**, HNO₃ scavenging of **75 ± 7%**, and an apparent passive *n*-butane decline of **41 ± 11%**. Keep the DC-8 and GV instrument selections and the published cloud mask when calculating scores. The comparison crosses aircraft, so retain each instrument's quality flags and detection limits. [Bela et al., Figure 6 and Tables 5, 8–9](../../../../docs/bela-2016-dc3-soluble-gases.pdf)

| Leg | UTC | Aircraft | Height MSL |
| --- | --- | --- | --- |
| Inflow | 19:30:43–19:38:00 | DC-8 | 1.18–1.22 km |
| Outflow | 20:50:30–21:14:30 | GV | 10.04–10.06 km |

The [control](CONTROL) releases at 35.72°N, 86.25°W and 1,200 m MSL from 19:31 to 19:38 UTC, a point estimated from the plotted inflow segment. The approximate GV outflow box spans 35.40–35.86°N and 86.68–86.18°W. The [wet-off control](CONTROL.wet_off) uses the same source. The [shared runner](../README.md#run-hysplit) supports wet-off, CONUS404 native rain, and Stage IV rain.

During the GV window, passive tracer was present in the published altitude band in eight of 24 snapshots. All eight hits were outside the outflow box, north or east of it. Tests at two alternative inflow locations, 35.78°N, 86.38°W and 35.60°N, 86.05°W, yielded no simultaneous location and altitude hits either. Legacy H₂O₂ surface deposition was 95.9% with native rain and 32.3% with Stage IV. Those totals quantify modeled rain exposure across the domain. An anvil scavenging score requires overlap with the sampled area. [Particle and deposition summaries](../results/summary.csv) · [Source sensitivity](../results/alabama_source_sensitivity.csv) · [Radar comparison](../results/alabama_radar_screen.png)

The archived CONUS404 run has a band of modeled convection north and east of the observed main echoes around the outflow window. Li et al. used WRF-Chem at 3 km and 600 m with lightning assimilation and evaluated the storm against Doppler observations. Their published simulation output is available by request. For a higher-fidelity replay, the required subset is 18:30–23:00 UTC May 21 with 5–10 minute winds, vertical velocity, thermodynamics, rain, and the grid and terrain fields. KHTX and ARMOR provide independent timing and location references. [Li et al. (2017), Alabama transport](../../../../docs/li-2017-dc3-convective-transport.pdf) · [Mecikalski et al. (2015), radar and lightning](https://doi.org/10.1175/MWR-D-14-00250.1) · [KHTX scan manifest](radar/manifest.csv)
