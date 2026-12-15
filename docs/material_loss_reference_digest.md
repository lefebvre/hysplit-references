# HYSPLIT material-loss reference digest

This digest covers the reference archive and the two repository guides it cites. It uses the archived publications, data, and records where available. Entries based on a public abstract, a landing record, or a relevant excerpt identify that evidence. Each suggested code change is a research or implementation candidate. The modernization plan groups the candidates and defines how they can be combined. [Reference archive](../README.md), [Modernization plan](../../hysplit/document/material_loss_modernization_plan.md).

## Process research

### 1. Bakels et al. (2024) — FLEXPART 11

Section 5 documents three changes with different causes and effects: size-resolved below-cloud collection, revised cloud identification, and interpolation of precipitation and cloud fields. Interpolating accumulated rainfall needs a reconstruction that preserves the interval total. Section 4 also treats nonspherical drag and orientation. **HYSPLIT seam:** compare wet kernels in `DEPELM` at fixed exposure first, then study accumulated-precipitation handling in `ADVMET` and `PRVALS` separately. Use the drag work to benchmark the existing Ganser option before adding orientation state. [Publisher PDF](bakels-2024-flexpart-11.pdf).

### 2. Wang, Zhang and Moran (2014) — below-cloud rain and snow

The authors fit diameter-dependent intensity power laws to the 90th percentile of an ensemble of theoretical scavenging estimates, informed by limited field comparisons. The original uncertainty spans orders of magnitude, especially for snow. **HYSPLIT seam:** add a candidate below-cloud rate in `DEPELM`, with a positive-rain case and a separate snow branch only when the forcing supplies a defensible phase. Reproduce the curves within the paper's size and intensity bounds and retain an alternative curve for sensitivity. The paper gives below-cloud collection and supplies no cloud-activation rule. [Publisher PDF](wang-2014-rain-snow-scavenging.pdf), [Rain uncertainty study](#69-wang-zhang-and-moran-2010--uncertainty-in-below-cloud-rain-scavenging).

### 3. Talvinen et al. (2025) — boreal aerosol and precipitation

The study compares size distributions and composition against precipitation accumulated along observed and model trajectories. Relative model removal changes with season and coincides with differences in aerosol size and diagnosed updraught or activation. **HYSPLIT seam:** report each trajectory's rain exposure and time spent in cloud from the meteorological adapter. Evaluate modeled and observed size responses by season and trajectory history. The data constrain a combined atmospheric response, so use them with synthetic cases that distinguish collection from activation and transport. [Publisher PDF](boreal-aerosol-precipitation-2025.pdf).

### 4. Norman and Heald (2025) — GEOS-Chem inorganic aerosol

Aircraft comparisons show sensitivity to cloud-condensate availability, pH-dependent effective Henry constants, and coupled inorganic partitioning. An alternative wet scheme improved some concentration biases while worsening sulfate bias and showing little improvement in some vertical comparisons. **HYSPLIT seam:** test temperature-dependent solubility in `DEPELM` first, then add pH and cloud-water dependencies one at a time alongside a sulfur budget in `PRCHEM` or the standard process loop. Assess gas, aerosol and deposited flux jointly. [Publisher PDF](geos-chem-inorganic-aerosol-2025.pdf).

### 5. Andreozzi et al. (2026) — ECMWF aerosol–cloud interactions

Cloud droplet number provides information that optical depth weakly constrains. The ECMWF experiments diagnose in-cloud scavenging, below-cloud scavenging and release after precipitation evaporates. Phase-dependent scavenging changes the mixed-phase response and improved Southern Ocean shortwave fluxes in the reported runs. **HYSPLIT seam:** retain a carried cloud or precipitation inventory before crediting the surface, using observed or supplied phase and condensate. Evaluate material and droplet budgets directly. The radiative comparison motivates tests and gives no transferable loss coefficient. [Publisher PDF](ecmwf-aerosol-cloud-2026.pdf).

### 6. Blichner et al. (2026) — precipitation and CCN replenishment

Lagged trajectory analysis finds that models differ in the size-dependent removal and subsequent replenishment of cloud condensation nuclei. New particle formation and growth can replenish CCN after a rain event, and temperature and site change the response. **HYSPLIT seam:** log elapsed time since rain and keep separate diagnostics for removal, evaporation return and any independently supplied production. A post-rain rise in counts alone cannot estimate the return fraction of a tracked release. Use number and mass metrics where the model carries both. [Publisher PDF](ccn-precipitation-evaluation-2026.pdf).

### 7. Jongenelen et al. (2025) — ammonia surface exchange

One year of dune-site gradient flux observations showed that three schemes give different total deposition and all missed emission events. External wet-surface resistance and compensation points strongly affected the result. **HYSPLIT seam:** retain `DEPDRY` resistance as the transport part of a signed flux calculation, with externally supplied background and surface state for initial tests. Test zero flux at compensation and both signs against independent flux observations. Avoid deriving a regional emission potential from the single site. [Publisher PDF](ammonia-exchange-evaluation-2025.pdf).

## Material behavior and parameterizations

### 8. Zieger et al. (2017) — sea-salt water uptake

Measured inorganic sea-salt diameter growth was 8–15% lower than pure NaCl in the reported experiments. The study also found size dependence at small diameters and discusses hydrates. **HYSPLIT seam:** keep an explicit dry salt or sea-salt composition in the corpus and compute ambient diameter and density once for settling and collection. Verify the specific RH and size range against the measured growth curves. Substituting halite properties for sea spray can shift several losses together. [Publisher PDF](zieger-2017-sea-salt.pdf).

### 9. Petters and Kreidenweis (2007) — hygroscopicity and activation

κ-Köhler provides a compact representation of equilibrium growth and critical supersaturation from dry size and κ, with volume-fraction mixing under the paper's assumptions. **HYSPLIT seam:** add an optional, sourced κ to the material metadata and expose one ambient-size calculation to dry and wet rate routines. The in-cloud option also needs a defensible supersaturation or activated fraction. Keep an activation test distinct from actual cloud-to-ground transfer. [Publisher PDF](petters-2007-hygroscopicity.pdf).

### 10. Massad et al. (2010) — ammonia exchange

The review parameterizes stomatal and ground compensation points and cuticular resistance. Temperature, nitrogen inputs, wetness and other surface properties matter. The compiled data lean toward temperate northern Europe. **HYSPLIT seam:** make an opt-in surface exchange operator beside the current resistance calculation, using signed surface flux and configured source ownership. Use an analytical prescribed-compensation test first and carry site-specific uncertainty into any field assessment. [Publisher PDF](massad-2010-ammonia.pdf).

### 11. Mozurkewich (1993) — ammonium nitrate equilibrium

The paper evaluates ammonium nitrate dissociation as a function of temperature and considers solution and small-particle effects. It supplies an equilibrium reference for the NH₃–HNO₃–NH₄NO₃ system. **HYSPLIT seam:** add an offline reversible partitioning benchmark and later call one equilibrium solver from the process loop. `CHEM02` fixed first-order rows cannot in general reproduce the concentration-dependent equilibrium. Use total ammoniacal and nitrate nitrogen budgets and identify solid versus aqueous conditions. [Archived paper](mozurkewich-1993-ammonium-nitrate.pdf).

### 12. Fountoukis and Nenes (2007) — ISORROPIA II

The solver represents equilibrium among common inorganic ions, their precursor gases, salts and aerosol water. Laboratory water uptake and comparisons with SCAPE2 constrain the formulation. Disagreement is larger at low RH, where solid-state treatment matters. **HYSPLIT seam:** use a standalone box reference before any solver integration. A future adapter needs background concentrations, temperature, RH and state ownership. Assign one module authority over aerosol water in the composition range it solves. [Publisher PDF](fountoukis-2007-isorropia.pdf).

### 13. DDEP — radon-222 decay

The evaluated sheet gives 3.8232 ± 0.0008 d and identifies the principal transition to Po-218. This establishes a nuclear timescale and daughter identity independently of atmospheric carrier behavior. **HYSPLIT seam:** use a versioned evaluation for `RHALF` and `NUCTREE`/`NUCDCY` chain tests and verify repeated timesteps in air and on the ground. Use separate aerosol attachment evidence for daughter mobility. [Evaluated table](ddep-radon-222.pdf).

### 14. Sander (2023) — Henry-law compilation

The compilation standardizes multiple reciprocal Henry conventions and gives chemical-specific values and temperature dependence when available. The local print is a landing-page summary. The publisher article documents the convention and compilation. **HYSPLIT seam:** normalize metadata to a named solubility convention at a reference temperature and evaluate the temperature dependence inside the wet-rate path. Preserve `WETGAS` for legacy inputs and keep effective dry surface uptake independent. [Archived print](sander-2023-henry-compilation.pdf) · [Publisher article](https://acp.copernicus.org/articles/23/10901/2023/).

### 15. Sander — argon record

The compiled measurements put argon at low, finite aqueous solubility, about 1.4 × 10⁻⁵ mol/(m³ Pa) near 298 K. **HYSPLIT seam:** keep a matched passive and weak-Henry pair for `DEPSET` and `DEPELM`. This checks explicit shutoff, unit conversions, numerical resolution at very small rates, and conservation under identical rain exposure. [Archived record](sander-argon.pdf).

### 16. Sander — ethylene glycol record

The record includes an evaluated 6.5 × 10³ mol/(m³ Pa) value and temperature-dependence evidence from specific sources. **HYSPLIT seam:** use it with a weak-solubility comparator to verify the upper end of the wet-gas response. Resolve whether finite droplet transfer changes our high-solubility prediction before extrapolating an equilibrium rate to real cloud residence times. The test begins with a released vapour. [Archived record](sander-ethylene-glycol.pdf).

### 17. Compernolle and Müller (2014) — polyol solubility

The authors estimate Henry constants and uncertainties from activity, vapour-pressure and solubility evidence, including ethylene glycol temperature dependence. Their cloud and aqueous aerosol partitioning examples depend on available liquid water. **HYSPLIT seam:** track measured versus derived properties in the corpus and test a water-dependent partitioning limit separately from irreversible rain removal. It is a source for equilibrium properties, with kinetic validation needed for a transfer-rate option. [Publisher PDF](compernolle-2014-polyols.pdf).

### 18. Goldberg and Parker (1985) — dissolved sulfur dioxide

The evaluation gives an intrinsic neutral SO₂ solubility of 1.23 ± 0.05 mol/(kg bar) at 298.15 K and thermodynamics for bisulfite and sulfite. **HYSPLIT seam:** retain intrinsic solubility for the temperature-dependent gas branch and calculate pH-dependent S(IV) speciation once in the coupled aqueous module. Sulfate production then uses that inventory. Effective dry `HENRY`, dissolved S(IV), and produced sulfate require separate accounting. [NIST paper](goldberg-1985-sulfur-dioxide.pdf).

### 19. Chai et al. (2023) — HYSPLIT sulfur dioxide and plume rise

The study uses aircraft measurements and independently reported plant emissions to evaluate an SO₂ inverse source estimate. Plume-rise choice and background subtraction materially affect the result. Section 2.2 documents the HYSPLIT dry and wet SO₂ inputs. **HYSPLIT seam:** reproduce the published input settings as a baseline and vary plume height/background independently of deposition. The case provides a concentration and transport benchmark with limited identification of individual loss processes. [Publisher PDF](chai-2023-hysplit-so2.pdf).

### 20. Ryder et al. (2019) — coarse and giant mineral dust

Aircraft data capture dust from submicron to giant sizes. Coarse and giant particles were removed rapidly early in transport, and large sizes persisted farther downwind than simple settling would suggest. **HYSPLIT seam:** compare emitted size bins, `EMSIZE`, and `DEPELM` drag against size-resolved vertical profiles and observed transport age. Test mixing, launch height and shape sensitivity while holding wet removal fixed before changing the settling scheme. [Publisher PDF](ryder-2019-mineral-dust.pdf).

### 21. Jones et al. (2022) — below-cloud scavenging review

Nominal theoretical and empirical submicron rain scavenging rates differ by one to two orders of magnitude in the review. Dust sensitivity experiments show large lifetime differences, with rear capture and phoresis affecting some comparisons. **HYSPLIT seam:** bracket `DEPELM` with defensible low and high collection options across coarse and accumulation sizes and compare fixed-exposure results. Use measured washout with transport and in-cloud controls before selecting a coefficient or adding mechanisms. [Publisher PDF](jones-2022-scavenging.pdf).

### 22. Zhang, Gong, Padro and Barrie (2001) — dry aerosol deposition

The scheme combines turbulent transfer, diffusion, impaction, interception, settling and rebound, with size, surface and humidification dependence. The local print is bibliographic. EPA's live abstract describes the formulation and its comparison with observations. **HYSPLIT seam:** compare the particle collection term in `DEPDRY` across forest, open land and water while supplying one diameter and one settling velocity. Initial rebound reduces capture while `DEPSUS` moves already deposited material later. Obtain the full paper before reproducing its coefficients. [Archived record](zhang-2001-dry-deposition.pdf) · [EPA abstract](https://hero.epa.gov/reference/24970/).

### 23. Zhou et al. (2020) — size-segregated urban aerosol

Measurements at three heights on Canton Tower showed dominant fine sulfate and seasonal changes in nitrate size distributions. The authors infer roles for aqueous production and coarse uptake of nitric acid from composition and cases. **HYSPLIT seam:** route a conserved sulfur or nitrogen inventory into the actual product size bins at the chemistry-to-carrier interface. Use height- and size-resolved comparisons. The observed modes reflect the campaign and are inappropriate as universal emitted bin weights. [Publisher PDF](sulfate-2020-size-resolved.pdf).

### 24. Handbook of Mineralogy — quartz

The handbook distinguishes measured quartz crystal density near 2.65 g/cm³ from lower reported values for massive material, and documents crystal habit. **HYSPLIT seam:** validate `PDENS` for dry crystal regression particles in `DEPSET`/`DEPELM`. Store size and shape by emitted population so the same mineral can span Stokes and non-Stokes regimes. The density tells little about collection or activation. [Handbook PDF](quartz-handbook.pdf).

### 25. Handbook of Mineralogy — halite

It reports measured and calculated crystal densities of 2.168 and 2.165 g/cm³ and describes solubility and crystal form. **HYSPLIT seam:** pin the dry NaCl fixture in `DEPSET`; compute density after water uptake in the common aerosol-property calculation, with solute mass fixed. Cubic crystal habit alone cannot establish an atmospheric particle's shape or the composition of sea spray. [Handbook PDF](halite-handbook.pdf).

### 26. Handbook of Mineralogy — gypsum

The record identifies hydrated CaSO₄·2H₂O, measured density near 2.317 g/cm³ and multiple habits. **HYSPLIT seam:** keep gypsum distinct from anhydrite in material metadata and vary shape in the settling benchmark. If dissolution is modeled, its dry reference mass includes structural water, distinct from reversible aerosol water. The handbook establishes crystal properties. [Handbook PDF](gypsum-handbook.pdf).

### 27. USGS — quartz solubility

The report discusses low ambient-temperature crystalline quartz solubility in pure water, slow equilibration, and greater solubility of amorphous silica. This supports the approximate 6 ppm SiO₂ reference in the corpus. **HYSPLIT seam:** use quartz as a low-solubility contrast in activation and droplet collection while varying diameter independently. Develop dissolution only for a use case with measured rates and liquid history. Bulk equilibrium cannot calibrate a scavenging coefficient. [USGS report](usgs-quartz-solubility.pdf).

### 28. USGS PHREEQC — gypsum and anhydrite

Example 2 computes about 15.1 mmol per kg water each of dissolved Ca and sulfate for gypsum in pure water at 25 °C and illustrates a stability transition under changing temperature and pressure. This is a modeled equilibrium example. **HYSPLIT seam:** use it for an offline solute-accounting limit if mineral dissolution is added. Dissolved sulfur and calcium must follow the water-bound inventory. Actual droplet chemistry requires validated ionic and temperature conditions. [Archived example](usgs-phreeqc-gypsum.pdf).

### 29. EPA — carbon black reassessment

The EPA assessment describes commercial carbon black as an insoluble particulate material. Its scope is exposure and regulatory reassessment. **HYSPLIT seam:** use a dry carbon-black proxy to verify that solid solubility does not control mechanical washout. If modeling aged atmospheric black carbon, use distinct coating or activation measurements. The reassessment provides no atmospheric growth or scavenging rate. [EPA report](epa-carbon-black.pdf).

### 30. PubChem — sodium chloride solubility

The archived entry gives 36.0 g per 100 g water at 25 °C and retains provenance for other reported values. **HYSPLIT seam:** attach the value to dry NaCl material metadata and any test for an equilibrated droplet. Use growth or activation data to derive atmospheric size or CCN behavior. The bulk value does not set `WETIN` or `WETLO`. [Archived JSON](pubchem-sodium-chloride.json).

### 31. PubChem — ammonium sulfate solubility

The entry reports 76.7 g per 100 g water at 25 °C, with values at other temperatures. **HYSPLIT seam:** use ammonium sulfate as a soluble solid contrast to quartz and carbon black with matched diameters. If adding droplet dissolution or inorganic partitioning, carry ammonium and sulfate stoichiometrically. Derive growth and activation from separate evidence. [Archived JSON](pubchem-ammonium-sulfate.json).

### 32. DDEP — beryllium-7 decay

The evaluated half-life is 53.22 ± 0.06 d. Beryllium-7 decays by electron capture to stable lithium-7, including an excited-state branch with a gamma emission. **HYSPLIT seam:** use one decay rate in `DEPELM` and `DEPRAD` and distinguish branching in nuclear products or emissions from the removal of the parent. Aerosol carrier properties enter separately. [Evaluated table](ddep-beryllium-7.pdf).

### 33. NUBASE2020 — evaluated nuclear data

The fixed-width table records half-lives, uncertainties, decay modes and isomers. Its radon-222 value differs slightly from DDEP and the INL report, while its beryllium-7 value agrees with DDEP. **HYSPLIT seam:** pin one edition for a `NUCTREE` dataset, test parsing of branches and states, and verify `NUCDCY` against independent Bateman solutions in atom counts and per-isotope activity. Avoid building a chain from inconsistent evaluations. [Evaluated data table](nubase2020.txt).

### 34. INL (2022) — environmental report

Table HI-1 lists the radon-222 half-life currently used by the parent-only fixture, 3.8235 d, and the adopted beryllium-7 value of 53.22 d. Monitoring chapters provide context on air and environmental sampling. **HYSPLIT seam:** use the report to document the legacy `RHALF` regression inputs and sampling conventions. Use evaluated nuclear data for chain construction and study-specific activity and source data for any INL field comparison. [Report, Table HI-1](inl-2022-report.pdf#page=23).

### 35. Zhang et al. (2021) — beryllium-7 and lead-210 dataset paper

The paper compiles annual surface air concentration and deposition flux observations worldwide, with method, precipitation and location where available. Bulk, wet-only and dry measurements have different interpretations. **HYSPLIT seam:** match site, time window, source assumptions and collector type to `CONSUM` output and ground decay handling. Use the compilation to evaluate annual patterns and constrain process magnitude, with short-duration cases needed to evaluate storm loss. [Publisher PDF](zhang-2021-beryllium-dataset-paper.pdf).

### 36. Zhang et al. (2021) — Zenodo landing record

The version 3 record identifies the data release, authors, publication date and CC BY 4.0 license. **HYSPLIT seam:** pin the dataset version and citation when adding a reproducible observation benchmark. Keep collector, error and decay-correction metadata when importing it. The landing page describes the dataset. Entry 56 reviews the actual workbook. [Archived landing record](zhang-2021-zenodo.pdf) · [Dataset DOI](https://doi.org/10.5281/zenodo.4785136).

### 37. CARB-hosted HYSPLIT4 User's Guide — legacy Table I

The archived edition documents five deposition records and tabulates historical dry-resistance inputs, including the SO₂ settings used in the corpus. **HYSPLIT seam:** retain the examples as named legacy `CONTROL` fixtures. Check sign and branch boundaries against `DEPSET` and `DEPELM` in the pinned checkout before documenting any migration. The table's effective dry Henry value describes surface uptake and is distinct from a wet equilibrium constant. [Archived guide](carb-hysplit4-guide.pdf#page=90).

### 38. NADP National Trends Network — wet-only chemistry

Sites use a precipitation-triggered collector and gauge, usually collecting weekly samples. Quality-screened chemistry includes sulfate, nitrate, ammonium, major ions and pH. **HYSPLIT seam:** expose wet-only flux before combining it with dry deposition in `CONSUM`. Compare with valid weekly samples over their exact intervals and assess gauge precipitation separately. Collected rain pH can constrain a scenario or a sensitivity range. It does not establish in-cloud pH along an earlier trajectory. [Archived network description](nadp-ntn.pdf).

### 39. EPA CASTNET — deposition products

CASTNET ambient concentrations are measured. The TDep dry maps combine measured concentrations with CMAQ deposition velocities and fluxes, and the wet fields fuse NTN measurements with precipitation estimates. **HYSPLIT seam:** use ambient concentrations and collocated NTN data for observation comparisons. Label the TDep maps as model-assisted context. Test a change to `DEPDRY` with directly measured fluxes or velocities where available. [Archived product definitions](epa-castnet.pdf).

### 40. NIST Chemistry WebBook — helium

The WebBook lists a low finite reference value of roughly 0.00037 mol/(kg bar) at 298.15 K and a temperature-dependence entry. **HYSPLIT seam:** maintain helium with configured zero loss as a passive run and a separate measured-solubility option for `DEPELM` low-rate and unit-conversion tests. Its passive test setting is a model choice. [Archived WebBook](nist-helium.pdf).

### 41. NIST Chemistry WebBook — argon

The record anchors the identity and 39.948 g/mol molar mass. The Sander species record provides the separate solubility evidence. **HYSPLIT seam:** check species identification, gas classification and the inactive `CONTROL` path in `DEPSET` with argon. The identity record alone supplies no deposition velocity. [Archived WebBook](nist-argon.pdf).

### 42. NIST Chemistry WebBook — carbon dioxide

Several Henry entries near 298.15 K give about 0.034 mol/(kg bar), with documented temperature coefficients that differ across sources. **HYSPLIT seam:** make CO₂ an intermediate weak-uptake check for `WETGAS(T)`, preserving which entry and convention the fixture uses. Treat dissolved-carbon speciation as a distinct pH-dependent case. [Archived WebBook](nist-carbon-dioxide.pdf).

### 43. NIST Chemistry WebBook — sulfur dioxide

The record identifies SO₂ and gives 64.064 g/mol. It supports traceable input and stoichiometry alongside the dedicated dissolved-sulfur thermodynamic evaluation. **HYSPLIT seam:** use it for formula and molar-mass checks in `DEPSET` and `CHEM02` product accounting. Source wet thermodynamics and dry reactivity independently. [Archived WebBook](nist-sulfur-dioxide.pdf).

### 44. NIST Chemistry WebBook — ammonia

The table includes approximately 58 mol/(kg bar) and a 4100 K temperature coefficient among reported entries at the WebBook reference conditions. **HYSPLIT seam:** start with the sourced reversible gas–water equilibrium limit in `DEPELM`, then add pH-dependent NH₄⁺ speciation in a coupled option. Surface compensation and gas–particle equilibrium each require their own state inputs. [Archived WebBook](nist-ammonia.pdf).

### 45. NIST Chemistry WebBook — n-hexane

The listing includes 0.00055 mol/(kg bar) at 298.15 K, a low-solubility vapour reference. **HYSPLIT seam:** verify small but nonzero gas-path loss across the vapour corpus in `DEPSET` and `DEPELM`. Assume an already airborne vapour for this case. An evaporating liquid release requires a source model and gas-phase oxidation requires separate kinetics. [Archived WebBook](nist-hexane.pdf).

### 46. NIST Chemistry WebBook — acetone

The record includes a reference near 30 mol/(kg bar), with source-specific temperature dependence and comments. It provides a mid-range vapour case between n-hexane and peroxide. **HYSPLIT seam:** use a matched-temperature scenario to test the wet-gas conversion and uptake curve. Preserve the source row and temperature coefficient rather than averaging values with different methods. [Archived WebBook](nist-acetone.pdf).

### 47. NIST Chemistry WebBook — hydrogen peroxide

The WebBook includes 82,000 mol/(kg bar) at 298.15 K and a 7400 K temperature coefficient. **HYSPLIT seam:** test a strongly soluble vapour in `DEPELM`, checking finite, bounded removal over timestep and temperature sweeps. If adding sulfur oxidation, declare whether peroxide has a carried inventory or a prescribed background and debit it consistently. [Archived WebBook](nist-hydrogen-peroxide.pdf).

### 48. NIST Chemistry WebBook — sulfate

The entry lists the sulfate ion at 96.064 g/mol. It does not identify the physical particle composition or water content. **HYSPLIT seam:** use sulfate-equivalent mass to test `CHEM02` or `PRCHEM` yields and sulfur closure. Specify salt composition and size separately for dry and wet deposition. [Archived WebBook](nist-sulfate.pdf).

### 49. Hardacre et al. (2021) — SO2 and sulfate in UKESM1

The model captured long-term trends but had distinct geographic and seasonal SO₂ and sulfate biases. Updating SO₂ dry deposition improved some comparisons without resolving all discrepancies. **HYSPLIT seam:** vary gas resistance in `DEPDRY` separately from sulfate production and wet loss, then evaluate paired SO₂ and sulfate concentrations and deposition. Use one common meteorological baseline while isolating changes. [Publisher PDF](so2-sulfate-2021.pdf).

### 50. Porstendörfer et al. (2000) — outdoor radon progeny

The available abstract and article preview describe two measurement approaches and an activity distribution that can be represented with three lognormal modes. The aerosol-associated daughters have a different physical fate from the noble-gas parent. **HYSPLIT seam:** verify daughter inventory in `NUCDCY` first, then use phase- and carrier-specific trajectories or bins with documented activity weighting. Do not infer attachment kinetics from the reported snapshots alone. [Publisher preview](https://www.sciencedirect.com/science/article/pii/S0265931X00000436).

### 51. O’Sullivan et al. (1996) — peroxide Henry measurements

The abstract and indexed results describe temperature-dependent peroxide and hydroperoxide solubilities measured under aqueous collection conditions. Hydrogen peroxide is near 8.33 × 10⁴ mol/(L atm) at 25 °C in the reported conditions. **HYSPLIT seam:** use the measured curve with its temperature and pH context in the `WETGAS` candidate. Keep a peroxide-only case before invoking oxidative sulfur loss. Obtain the experimental details before extrapolating beyond reported conditions. [Publisher abstract](https://pubs.acs.org/doi/abs/10.1021/jp951168n).

### 52. Ganser (1993) — spherical and nonspherical drag

The publisher abstract describes Stokes and Newton shape factors and a generalized Reynolds number, with shape characterized by sphericity and projected area. **HYSPLIT seam:** benchmark the existing negative-`SHAPE` branch in `DEPELM` in spherical, nonspherical and transition cases. Compare the checkout's implemented factors, applicability and iteration convergence against the original equations before adopting a wider shape model. This review uses the abstract and published equation cross-checks. [Publisher preview](https://www.sciencedirect.com/science/article/pii/003259109380051B) · [Equation cross-check](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/dem_cfd_coupling/sec-drag_force.html).

### 53. Papastefanou (2009) — beryllium-7 on ambient aerosol

The accessible publisher PDF reports 0.76–1.18 µm activity median aerodynamic diameters in 11 Thessaloniki measurements, dominated by accumulation-mode aerosol. Site comparisons show variation. **HYSPLIT seam:** benchmark activity-weighted size bin assignments using density, shape and slip to map aerodynamic to geometric diameter. Keep the half-life independent of carrier size in `DEPSET` and the deposition operators. [Publisher PDF](https://aaqr.org/articles/aaqr-09-01-oa-0004.pdf).

### 54. NOAA — particle wet-deposition tutorial

The tutorial describes the coefficient-mode example with 8 × 10⁻⁵ for in- and below-cloud removal. It shows the input setup and a resulting deposition footprint. **HYSPLIT seam:** retain a named tutorial regression for `DEPSET`/`DEPELM`, using the source as a legacy example. A candidate size-aware branch needs independent collection evidence and must preserve the user's selected legacy rate mode. [NOAA tutorial](https://www.ready.noaa.gov/documents/Tutorial_2023/html/chem_wetp.html) · [NOAA wet deposition options](https://www.ready.noaa.gov/documents/TutorialX/html/plume_rain.html).

### 55. Rockhold et al. (2009) — PNNL-18844

Table A.4 in the publicly indexed report on subsurface data assimilation includes specific-gravity values of 2.65 for quartz, 2.32 for gypsum and 2.165 for halite. These correspond to dry mineral densities in g/cm³ at the table's precision. The adjacent density-log values are different quantities. **HYSPLIT seam:** cross-check the dry `PDENS` fixture against the Handbook of Mineralogy. The report supplies corroborating solid properties for the corpus. [PNNL report](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-18844.pdf#page=71).

### 56. Zhang et al. (2021) — archived workbook

The workbook contains eight sheets covering annual air concentrations and fluxes, cross-isotope ratios and derived deposition velocities. The flux sheets include collector methods and, where available, dry contribution and decay correction. Several rows report bulk collection or missing metadata. **HYSPLIT seam:** curate matched site-period pairs for `CONSUM` and `DEPRAD` evaluation with explicit units and quality filters. A bulk-flux-to-air ratio from the workbook is an effective total deposition velocity and should not calibrate `DEPDRY` alone. [Archived workbook](zhang-2021-beryllium-dataset.xlsx) · [Dataset DOI](https://doi.org/10.5281/zenodo.4785136).

## Repository documentation

### 57. NOAA — deposition definitions S314

S314 documents the `CONTROL` records, field signs, resistance and settling selectors, wet removal inputs, decay and resuspension. Height zero exposes deposition in concentration files. **HYSPLIT seam:** use `DEPSET` and `DEPELM` tests to preserve the interpretation of existing records. Test documentation-sensitive limits such as `WETIN=1` and `DECAY=0` against the checkout. Make additional physical properties opt-in and independently visible in run metadata. [Repository S314](../../hysplit/html/S314.htm) · [NOAA S314](https://www.ready.noaa.gov/hysplitusersguide/S314.htm).

### 58. NOAA — repository User’s Guide

The full guide supplies the run configuration context for ARL weather input, precipitation substitution, chemistry modes, dispersion geometry and concentration sampling. **HYSPLIT seam:** verify new capabilities through the actual `CONTROL`/`SETUP.CFG` entry points, serial and OpenMP loops, and restart/output paths. Describe prerequisites and missing-field behavior where the user enables each option, and keep the legacy output contract available. [Repository guide](../../hysplit/document/user_guide.pdf).

## Radionuclide additions

### 59. DDEP — cesium-137 decay

The evaluation gives a 30.018 ± 0.022 year half-life and a 94.57 ± 0.26% branch feeding the metastable level of Ba-137. **HYSPLIT seam:** use the parent half-life for slow particle-bound loss in `DEPELM`/`DEPRAD` and the branch for a fast daughter-ingrowth check in `NUCDCY`. Use the archived NUBASE2020 evaluation for the 2.552-minute daughter half-life and retain a distinct ID for the metastable daughter. [DDEP table](ddep-cesium-137.pdf), [NUBASE2020 Ba-137m](nubase2020.txt#L2785).

### 60. Fernández-Prini et al. (2003) — gas solubility in water

The authors evaluate gas-solubility correlations for hydrogen, methane, krypton and other gases. At 298.15 K, Sander reports 7.8 × 10⁻⁶, 1.4 × 10⁻⁵ and 2.5 × 10⁻⁵ mol/(m³ Pa), respectively, from this evaluation. **HYSPLIT seam:** use the values for weak `WETGAS` checks. For Kr-85, use elemental krypton as the solubility proxy and test `RHALF` separately. [NIST-hosted paper](fernandez-prini-2003-gas-solubility.pdf), [Sander hydrogen](https://henrys-law.org/henry/casrn/1333-74-0), [Sander methane](https://henrys-law.org/henry/casrn/74-82-8), [Sander krypton](https://henrys-law.org/henry/casrn/7439-90-9).

### 61. IUPAC — deuterium solubility in water

The extract compiles measurements of molecular D₂ dissolved in ordinary water, including the experiments of Muccitelli and Wen. Sander expresses the selected 298.15 K value as 7.9 × 10⁻⁶ mol/(m³ Pa). **HYSPLIT seam:** use this value in the weak `WETGAS` test for molecular deuterium, with isotope exchange outside that case. [IUPAC extract](nist-iupac-deuterium-water.pdf), [Sander deuterium entry](https://henrys-law.org/henry/casrn/7782-39-0).

## Gas surface exchange additions

### 62. Nickford et al. (2024) — bulk air–sea CO₂ flux

The study uses the water–air partial pressure difference, seawater solubility and transfer velocity to estimate a signed flux. Collocated measurements and the treatment of wind and sea state change the inferred uptake in the study region. **HYSPLIT seam:** add a signed surface boundary flux with explicit pressure and water-state inputs. Start with a prescribed transfer velocity to check uptake, zero flux and outgassing before testing wind sensitivity. [NOAA-hosted paper](nickford-2024-air-sea-co2.pdf).

### 63. Tuite et al. (2021) — surface HONO sources during CalNex

The study compares observed vertical profiles with a model that includes surface nitrite storage and release alongside other chemical sources. It attributes more daytime production in the evaluated case to other surface processes, including photolysis of adsorbed nitric acid or nitrate. **HYSPLIT seam:** track previously deposited nitrite in a persistent surface inventory and account for its return separately from newly produced HONO. Use the corpus case to verify the transfer first. [NOAA-hosted paper](calnex-2021-hono-surface-reservoir.pdf).

### 64. Eugster et al. (2006) — fog-water transfer to forest canopy

The field study uses eddy covariance and a size-resolved droplet spectrometer to estimate net fog-water flux to a tropical forest canopy, with corrections for condensation and advection. **HYSPLIT seam:** check diagnosed fog-water delivery independently of the solute loading and the rain-scavenging rate. Use the water flux as evidence for canopy interception and pair it with chemistry measurements for material deposition. [USDA-hosted paper](eugster-2006-fog-water-flux.pdf).

## Molecular hydrogen loss

### 65. Paulot et al. (2024) — NOAA H₂ observations and sink budget

The authors compare recalibrated NOAA observations with GFDL AM4.1, test the sensitivity of deposition velocity to meteorology and soil uptake assumptions, and describe OH oxidation as less than one third of the global sink. The H₂ records constrain the combined response to emissions, production, transport and loss. Use them to evaluate background and seasonality, with independently constrained OH for the oxidation test. **HYSPLIT seams:** `DEPDRY` for soil uptake and the `CHEM02` rate provider for oxidation. [Archived PDF](hydrogen-noaa-budget-2024.pdf), [Publisher](https://doi.org/10.5194/acp-24-4217-2024).

### 66. Tardito Chaudhri and Stevenson (2025) — soil deposition of atmospheric H₂

Section 2 defines a prototype uptake scheme whose moisture response combines microbial activity and gas diffusion, with a separate temperature response and soil texture dependence. The authors use the atmospheric seasonal cycle to constrain the scheme at planetary scale. **HYSPLIT seam:** reproduce the published rate curves offline before passing an effective soil uptake velocity to `DEPELM`. Evaluate transfer to local runs with independent near-surface H₂ and soil flux observations. [Archived PDF](hydrogen-soil-deposition-2025.pdf), [Publisher](https://doi.org/10.5194/acp-25-7369-2025).

### 67. Smith-Downey et al. (2008) — chamber measurements of H₂ soil uptake

California field chambers give mean H₂ deposition velocities of 0.63 mm/s for forest, 0.51 mm/s for desert and 0.35 mm/s for marsh. The soil profiles and removal experiments show how extremely dry surface soil and diffusion to active layers can limit uptake. **HYSPLIT seam:** use the measured velocities as site-conditioned references for `DRYVL` and treat the soil observations as constraints on the proposed `DEPDRY` extension. [Archived PDF](smith-downey-2008-hydrogen-soil.pdf), [Caltech record](https://authors.library.caltech.edu/records/g524t-17t78).

### 68. Yonemura et al. (2000) — paired H₂ and CH₄ soil deposition

Closed chambers compare H₂ and CH₄ uptake over neighbouring arable and forest soils. The publisher abstract reports higher H₂ velocities than CH₄ at the forest site. **HYSPLIT seam:** use paired `DRYVL` sensitivity cases on a common surface when comparing the gases. The chamber velocities describe uptake at those sites. Model atmospheric transfer consistently with the measurement height and flux definition. [Publisher abstract](https://doi.org/10.1029/1999JD901156).

## Below-cloud rain scavenging uncertainty

### 69. Wang, Zhang and Moran (2010) — uncertainty in below-cloud rain scavenging

The paper compares collection efficiency, raindrop size distributions and drop fall speeds. Among the formulations compared, varying collection efficiency changes calculated scavenging rates by one to two orders of magnitude for particles 0.01–3 µm in diameter. Figure 8 and Table 3 compare theoretical and empirical rates with laboratory and field estimates at 1, 5 and 10 mm/h. Controlled collection agrees better with theory than most field estimates for submicron particles, where mixing and cloud processes can also affect measured concentrations. **HYSPLIT seam:** use the comparison to select a sensitivity curve for the below-cloud branch of `DEPELM` and diagnose precipitation exposure and mixing before fitting `WETLO` to field data. The 2014 parameterization draws on this study, so reserve independent events for field validation. [Archived PDF](wang-2010-rain-scavenging-uncertainty.pdf), [Publisher](https://doi.org/10.5194/acp-10-5685-2010).

## Stage 5 field references

- **Niu et al. (2023).** The authors use size-resolved particle counts around rain events and compare the changes with concurrent CO, aerosol composition and air-mass histories. Their normal-event subset gives rain-by-size color bands useful for screening the particle washout coefficient. The high apparent-loss events illustrate air-mass replacement. **HYSPLIT seam.** Evaluate size-dependent collection in the particle wet branch of `DEPELM` while holding cloud exposure fixed. Check whether meteorology and source changes explain any remaining difference. [Publisher PDF](niu-2023-aerosol-rain.pdf), [Stage 5 comparison](../../hysplit/document/material_loss_stage5.md#size-resolved-rain-scavenging-at-sorpes).
- **Zhao et al. (2015).** Lanzhou observations cover rain and snow and include particle and hydrometeor size distributions. Published event-average rain and a class-level coefficient envelope support a precipitation-exposure sensitivity test. **HYSPLIT seam.** Test the dependence on rain intensity and hydrometeor class. Event chronology and paired concentration data are required to separate time aggregation, transport and removal. [Article](https://doi.org/10.1016/j.atmosenv.2014.11.051).
- **Yao et al. (2024).** The archived figure data pair hourly rainfall and rainwater chemistry with derived bulk composition results. **HYSPLIT seam.** Use this dataset for an integrated chemistry or partitioning comparison with compatible aerosol and gas outputs. The data provided for those figures have limited use for a size-resolved collision benchmark. [Article](https://doi.org/10.1029/2023JD039487), [source data](https://doi.org/10.6084/m9.figshare.23540865).
- **Russell et al. (2025).** EPCAPE deployed particle sizing, CO, rain and cloud instrumentation at Scripps Pier and complementary measurements at Mt. Soledad. **HYSPLIT seam.** Collocate the hourly precipitation input and cloud-base classification with the field series. Use CO, winds and mixing depth to screen changes in background and air mass before estimating loss. [DOE campaign report](russell-2025-epcape-campaign.pdf).

## Highly soluble vapour scavenging

- **Bela et al. (2016).** Four DC3 storms provide matched inflow and outflow observations. Normalizing the sampled soluble gases to *n*-butane estimates depletion after accounting for dilution. Modeled peroxide scavenging changes markedly with assumed ice retention. **HYSPLIT seam.** Compare an optional gas rate with the current equilibrium sink while holding the storm exposure and phase treatment fixed. Evaluate gas survival along the aircraft legs. [Paper and targets](bela-2016-dc3-soluble-gases.pdf).
- **Barth et al. (2016).** Alternative estimates based on hydrocarbon-derived entrainment provide a sensitivity check for peroxide depletion in overlapping DC3 storms. **HYSPLIT seam.** Carry a passive dilution control and evaluate the vertical background and entrainment of sampled parcels. [Paper](barth-2016-dc3-peroxides.pdf).
- **Xuan et al. (2020).** Beijing measurements pair gaseous peroxide and rain chemistry. Changes in cloud and drop chemistry and possible gas release affect how rainwater peroxide relates to local gas depletion. **HYSPLIT seam.** Evaluate gas removal and surface transfer as coupled observations. Finite uptake, droplet evaporation and aqueous chemistry can be tested independently from changing the gas sink coefficient. [Paper](xuan-2020-hydrogen-peroxide-rain.pdf).
- **Garrett et al. (2006).** ICARTT aircraft observations use HNO₃ relative to excess CO and relate depletion to precipitation production in nearby clouds. **HYSPLIT seam.** Examine gas rainout and the role of cloud water conversion using the same observed air-mass pairs. The volumetric cloud diagnostic needs its own observation operator. [Paper](garrett-2006-icartt-nitric-acid.pdf).
- **Webster, Thomson and Jones.** NAME's wet-deposition description gives a rain-intensity power law with separate coefficients for cloud exposure and precipitation classes. **HYSPLIT seam.** Treat any gas-specific application as a candidate requiring its own coefficients and validation. The standard HYSPLIT NAME-style option uses the particle branch. [Met Office presentation](name-wet-deposition.pdf).
