# DC3 soluble-vapour validation case

Start with the [runnable Oklahoma HYSPLIT input set](inputs/oklahoma_hysplit/README.md). It includes `CONTROL`, both rain options, the wet-off control and the archived NAM transport meteorology. The 12 km NAM run does not reproduce the sampled anvil altitude. The [1 km WRF meteorology archive](inputs/oklahoma_wrf_arl/README.md) holds the ARL and NetCDF files for the replay that reaches that altitude during the published outflow window. Its data sources, storm timing and conversion references are in the [Oklahoma WRF replay bibliography](../docs/dc3-oklahoma-wrf-references.md). The [Alabama and Colorado holdout cases](inputs/holdouts/README.md) include runnable inputs and radar and passive-tracer screening results.

Use the **May 29–30, 2012 central Oklahoma storm** to compare the HYSPLIT Henry-law gas sink with a gas-specific NAME-style sink. HYSPLIT's existing particle RATIO and NAME-style coefficient settings do not change precipitating vapour removal. The gas comparison requires an implementation with species-specific rate coefficients. Use hydrogen peroxide as the main endpoint and nitric acid as a secondary high-solubility check. [Bela et al. (2016)](../docs/bela-2016-dc3-soluble-gases.pdf), [Met Office NAME method](../docs/name-wet-deposition.pdf), [HYSPLIT wet branch](../../hysplit/library/hysplit/depelm.f#L359).

| Storm | Role | H₂O₂ scavenging | HNO₃ scavenging |
| --- | --- | ---: | ---: |
| Oklahoma, May 29–30 | Development and first replay | 86 ± 4% | 87 ± 17% |
| Alabama, May 21 | Holdout | 66 ± 8% | 75 ± 7% |
| Colorado, June 6–7 | Holdout | 97 ± 3% | 91 ± 21% |
| Southern Colorado, June 22–23 | Holdout | 81 ± 6% | 95 ± 12% |

Values are the observed estimates and reported uncertainty widths from Bela et al., Tables 7 and 9. They estimate net gas depletion after dilution correction in deep convection. Ice retention, chemical production and evaporation can affect the result. The case does not observe surface H₂O₂ mass transfer. Use the separate Beijing rainwater observations to investigate surface flux and release during rain. [Published targets](../docs/bela-2016-dc3-vapor-targets.csv), [Barth et al. (2016)](../docs/barth-2016-dc3-peroxides.pdf), [Xuan et al. (2020)](../docs/xuan-2020-hydrogen-peroxide-rain.pdf).

## Inputs

| Input | Content and use |
| --- | --- |
| [Flight windows](inputs/flight_windows.csv) | Published UTC intervals, altitude ranges and species-specific aircraft assignments from Bela et al., Tables 5 and 8. Oklahoma H₂O₂ outflow uses the DC-8. The GV outflow also contributes to HNO₃. The file uses calendar UTC across midnight. |
| [NASA granules](inputs/nasa_granules.csv) | Seven exact NASA aircraft merge files and their time coverage, from collection `C3880594534-LARC_CLOUD`. DC-8 whole-air-sampler and GV TOGA merges provide the starting time bases for pairing gases with *n*-butane. All 11 flight intervals fall within the listed coverage. File retrieval requires Earthdata sign-in. Local verification used the published observations and a synthetic ICARTT record. Confirm the variable labels and quality flags when the raw files are available. [NASA archive](https://search.earthdata.nasa.gov/search/granules?p=C3880594534-LARC_CLOUD) |
| [Published observations](../docs/bela-2016-dc3-vapor-targets.csv), [passive tracer](inputs/observed_passive_tracer.csv), and [Oklahoma outflow](inputs/observed_outflow.csv) | Case-level gas efficiencies, apparent passive-tracer dilution and uncertainties from Tables 7–9. Oklahoma absolute outflow mixing ratios and sampling standard deviations come from Table 6. |
| Oklahoma surface precipitation [Original GRIBs](inputs/oklahoma_stage4/manifest.csv) · [HYSPLIT ARL inputs](inputs/oklahoma_stage4_arl/README.md) | Eight NOAA Stage IV one-hour grids cover 18:00 UTC on May 29 through 02:00 UTC on May 30. The HYSPLIT files retain the hourly mean rain rate in two half-hour records per hour. The original manifest records exact URLs and SHA-256 hashes. The observations constrain surface accumulation. Diagnose cloud geometry, vertical motion and phase from independent observations and common three-dimensional meteorology. [Stage IV product](https://gdex.ucar.edu/datasets/d507005/), [Iowa Mesonet archive](https://mesonet.agron.iastate.edu/archive/data/2012/05/30/stage4/) |
| [Published WRF-Chem example](example/bela2016_wrf_chem.csv) | Selected Oklahoma model outputs from Bela et al., Tables 6–7. R0 and R0.25 differ in prescribed ice retention. The zero scavenging efficiency is defined by the published wet-off reference. These are reference results for exercising the workflow. |

## Reproduce the published example

Run from this directory with Python 3.10 or newer. Normalization and scoring use the standard library. Install Matplotlib in a virtual environment to render the plot.

```sh
mkdir -p /tmp/dc3-published
python3 dc3.py compare example/bela2016_wrf_chem.csv \
  --output /tmp/dc3-published/scores.csv --summary /tmp/dc3-published/summary.json
python3 -m venv /tmp/dc3-plot-venv
/tmp/dc3-plot-venv/bin/python -m pip install -r requirements-plot.txt
/tmp/dc3-plot-venv/bin/python plot_dc3.py /tmp/dc3-published/scores.csv \
  /tmp/dc3-published/oklahoma.png --title 'DC3 Oklahoma • Published WRF-Chem comparison'
```

[View the generated Oklahoma plot](example/oklahoma_published.png). The H₂O₂ errors for R0 and R0.25 are −6 and +14 percentage points, respectively. The example has no holdout results. Its published modeled scavenging efficiencies use the wet-off method in Bela Eq. 4, whereas the observations use the gas-to-tracer ratio in Eq. 2. [Bela et al., Sect. 2.4](../docs/bela-2016-dc3-soluble-gases.pdf).

## Prepare and measure a HYSPLIT comparison

1. **Retrieve and inspect the aircraft merges.** Use [the file manifest](inputs/nasa_granules.csv) and an Earthdata session. Use `python3 dc3.py columns FLIGHT.ict` to list ICARTT column names and their definitions. Retain the native *n*-butane sampling intervals. If the merged gas or cloud fields leave gaps, join records from the corresponding higher-rate files by sampler time bounds before normalization, respecting their instrument quality flags. [NASA ICARTT format](https://www-air.larc.nasa.gov/missions/etc/IcarttDataFormat.htm), [Bela et al., Sect. 2.4](../docs/bela-2016-dc3-soluble-gases.pdf).
2. **Normalize measured gas and tracer quantities.** Use `extract` for each species and aircraft. The command below takes the variable names from the chosen merge. Optional factors after `=` convert the units after applying the ICARTT scale factor. For example, use a factor of `0.001` for a gas channel in pptv or altitude in km. For volumetric water in g/m³, provide `--dry-air-density` with its column in kg/m³. Omit that option when water channels are already mixing ratios in g/kg dry air. Supply total water or the relevant measured liquid and ice components. Preserve midpoint UTC and aircraft coordinates for co-sampling. The extractor marks file-defined missing or detection-limit flags as blank. A sensitivity to censoring should be evaluated from instrument-specific limits, particularly for HNO₃.

   ```sh
   python3 dc3.py extract "$FLIGHT_FILE" /tmp/ok_dc8_h2o2.csv \
     --case oklahoma --aircraft DC8 --species H2O2 \
     --gas "$H2O2_COLUMN" --tracer "$N_BUTANE_COLUMN" \
     --time "$MIDPOINT_COLUMN" --water "$TOTAL_WATER_COLUMN" \
     --latitude "$LATITUDE_COLUMN" --longitude "$LONGITUDE_COLUMN" --altitude "$ALTITUDE_COLUMN"
   ```

3. **Run the transport control and the two wet schemes.** Use common source and background profiles, meteorology, dry deposition, chemistry, and seeds. Run wet-off, legacy `WETGAS`, and the gas NAME-style candidate. Before comparing losses, use the passive *n*-butane surrogate to check inflow/outflow dilution and radar to check storm location, timing and cloud depth. The published Oklahoma passive-tracer decline is 55 ± 12 percentage points over the combined aircraft sample. With raw observations, compare passive dilution on the same sample cohort used to score each vapour. Use the archived Stage IV totals as a surface precipitation check. Use the [packed precipitation inputs](inputs/oklahoma_stage4_arl/README.md) with `KWET=2` to compare the observed-rate forcing with the primary meteorology's precipitation. The observed surface grids do not resolve parcel-scale rain exposure. [DC3 radar catalog](https://catalog.eol.ucar.edu/cgi-bin/dc3_2012/radar/index), [Bela et al., Sects. 2.2–2.4](../docs/bela-2016-dc3-soluble-gases.pdf).
4. **Co-sample and export model results.** Interpolate simulated gas and tracer at the aircraft sample locations, time intervals and altitudes. Export the same `run,case,aircraft,time_utc,species,gas_ppbv,n_butane_ppbv` fields with distinct run names, such as `wet_off`, `legacy` and `name`. Use the identical observed sample IDs and UTC midpoints across methods. For model mass output, convert both tracer and species to gas mixing ratio with the appropriate molar mass and local air state. Retain rain rate, cloud residence, phase and source metadata with the model run. The scoring script consumes this sampled CSV.
5. **Compute and plot the paired scores.** `measure` uses the observed flight windows, species-specific aircraft, and the observed 0.01 g/kg cloud mask. It keeps common valid measurements across the supplied runs and reports counts before and after matching. Altitude bounds in the window table describe the observed legs. Check altitude and cloud placement independently when sampling the model. The script takes the mean of paired gas-to-*n*-butane ratios separately for inflow and outflow, then computes the percentage decrease. It also reports absolute outflow gas and the apparent passive tracer depletion. `compare --target matched` uses the observed result from this identical cohort. It retains published targets and their uncertainty in the CSV for context. Matched-cohort uncertainties require a separate analysis. For externally calculated event estimates or the archived example, use the default `--target published`.

   ```sh
   python3 dc3.py measure observations/*.csv runs/*.csv --case oklahoma --output /tmp/dc3_measurements.csv
   python3 dc3.py compare /tmp/dc3_measurements.csv --target matched \
     --output /tmp/dc3_scores.csv --summary /tmp/dc3_summary.json
   /tmp/dc3-plot-venv/bin/python plot_dc3.py /tmp/dc3_scores.csv /tmp/dc3_scores.png
   ```

The summary reports species-specific mean absolute and signed errors in percentage points over the storms available to every supplied model. It also reports a shared holdout subset excluding Oklahoma. Keep the candidate's gas coefficients fixed before holdout scoring. Prefer the candidate if it reduces H₂O₂ holdout errors with credible transport and the result survives sensitivity to exposure, phase and mixing. If changing the phase or rain forcing changes which scheme wins, report that uncertainty. One storm cannot identify separate cloud and below-cloud coefficients or validate their effects across precipitation regimes.

The regression checks exercise missing and censored observations, UTC rollover, matched sample selection, and published-case scoring.

```sh
python3 -m unittest -v test_dc3.py
```
