# NASA JPL Evaluation 20 (2025) — atmospheric hydrogen kinetics review

## Reference and scope

Burkholder, J. B., Caravan, R. L., Huie, R. E., Orkin, V. L., Percival, C. J., Sander, R., Sander, S. P., and Wilmouth, D. M. (2025). *Chemical Kinetics and Photochemical Data for Use in Atmospheric Studies, Evaluation Number 20*. JPL Publication 25-1, Jet Propulsion Laboratory, Pasadena, California.

- [Archived PDF provided by the user](NASA_Data_Evaluation_20.pdf), 1505 pages, 20,861,893 bytes.
- [Publication DOI](https://doi.org/10.48577/jpl.KFQ0TZ) and [NASA evaluation site](https://science.jpl.nasa.gov/projects/data-evaluation/).
- PDF SHA-256: `835496c8fd180b29ff9fc456e038dc8fd34e829e5f6e00346b0837ad71b4169c`.
- Reviewed December 18, 2026, for the [HYSPLIT hydrogen chemistry plan](../../hysplit/H2_CHEMISTRY_PLAN.md) and atmospheric material-loss studies.

This is the primary evaluated reference for atmospheric gas-phase hydrogen reactions. The review concentrates on molecular hydrogen (H₂, HD, D₂), hydrogen radical chemistry, methane coupling and formation of H₂, with selected aqueous and photochemical data relevant to HYSPLIT. Printed page identifiers and physical PDF page numbers are both recorded below. The PDF carries the original copyright and publication information.

## 1. Changes from Evaluation 19

Evaluation 20 contains the earlier recommendations together with targeted updates; Section I.2 identifies excited oxygen O(¹D), NOx, halocarbon and furanoid chemistry, Criegee intermediates, iodine chemistry, photochemistry and gas–liquid solubility as evaluation priorities. Section I.7 records no changes to termolecular reactions, equilibrium constants, aqueous kinetics and thermodynamic parameters in this release. Individual reaction notes indicate their last evaluation date.

**The H₂ + OH and HD + OH rate expressions used in the HYSPLIT plan are unchanged.** The O(¹D) + H₂ entry was re-evaluated, retaining its nominal rate and branching while updating the uncertainty temperature dependence and discussing newer low-temperature data. O(¹D) + H₂O has revised rate parameters and uncertainty. These changes matter if the model eventually couples H₂ with atmospheric oxidant chemistry.

| Reaction | Evaluation 19-5 | Evaluation 25-1 |
|---|---|---|
| OH + H₂ | A = 2.8 × 10⁻¹², E/R = 1800 K | Same |
| OH + HD | A = 5.0 × 10⁻¹², E/R = 2130 K | Same |
| O(¹D) + H₂ | k = 1.2 × 10⁻¹⁰, f₍₂₉₈₎ = 1.15, g = 50 K | Same nominal k and f₍₂₉₈₎, g = 0 K |
| O(¹D) + H₂O | A = 1.63 × 10⁻¹⁰, E/R = −60 K, f₍₂₉₈₎ = 1.08 | A = 1.74 × 10⁻¹⁰, E/R = −45 K, f₍₂₉₈₎ = 1.15 |

Units of A and k in this table are cm³ molecule⁻¹ s⁻¹. [Evaluation 25-1, Table 1A](NASA_Data_Evaluation_20.pdf#page=20), [Table 1B](NASA_Data_Evaluation_20.pdf#page=67), [Evaluation 19-5, Table 1A](https://jpldataeval.jpl.nasa.gov/pdf/NASA-JPL%20Evaluation%2019-5.pdf#page=21), [Table 1B](https://jpldataeval.jpl.nasa.gov/pdf/NASA-JPL%20Evaluation%2019-5.pdf#page=67).

## 2. Recommended rate expressions for H₂/HD transport

For the two-parameter expressions below, use $k(T)=A\exp[-(E/R)/T]$, with absolute temperature in K, bimolecular rate coefficient in cm³ molecule⁻¹ s⁻¹, and oxidant number concentration in molecules/cm³.

| Reaction | A | E/R (K) | Tabulated k(298 K) | f(298 K) | g (K) | Experimental temperatures (K) | Source |
|---|---:|---:|---:|---:|---:|---|---|
| OH + H₂ → H₂O + H | 2.8 × 10⁻¹² | 1800 | 6.7 × 10⁻¹⁵ | 1.05 | 100 | 200–1050 | [1-54 B7](NASA_Data_Evaluation_20.pdf#page=67) |
| OH + HD → products | 5.0 × 10⁻¹² | 2130 | 4.0 × 10⁻¹⁵ | 1.15 | 50 | 248–418 | [1-54 B8](NASA_Data_Evaluation_20.pdf#page=67) |
| O(¹D) + H₂ → predominantly OH + H | 1.2 × 10⁻¹⁰ | 0 | 1.2 × 10⁻¹⁰ | 1.15 | 0 | 204–420 | [1-7 A5](NASA_Data_Evaluation_20.pdf#page=20) |
| Cl + H₂ → HCl + H | 3.05 × 10⁻¹¹ | 2270 | 1.5 × 10⁻¹⁴ | 1.10 | 100 | 199–3000 | [1-253 F74](NASA_Data_Evaluation_20.pdf#page=266) |
| F + H₂ → HF + H | 1.4 × 10⁻¹⁰ | 500 | 2.6 × 10⁻¹¹ | 1.20 | 200 | 77–765 | [1-194 E118](NASA_Data_Evaluation_20.pdf#page=207) |

The reaction notes qualify these recommendations.

- **OH + H₂ (B7, printed p. 1-58).** The tabulated experimental span is 200–1050 K, but the recommended two-parameter expression has an explicit validity range of **200–300 K**. The note estimates deviations of about 10% near 200 and 250 K. Consult the laboratory studies for a fit suitable for warmer boundary-layer air. The upper temperature limit also applied in Evaluation 19.
- **OH + HD (B8, printed p. 1-58).** The underlying measurements span 248–418 K. Extrapolation below 248 K needs a stated policy and uncertainty treatment. The note cites a measured H₂/HD reaction-rate ratio of 1.65 ± 0.05 at 298 K. The two Arrhenius expressions give 1.695 at 298 K, consistent at the level of the quoted comparison.
- **O(¹D) + H₂ (A5, printed p. 1-17).** Retain the temperature-independent evaluated rate for the supported atmospheric regime. The note also cites measurements extending to 50 K. Reactive H + OH production dominates; the physical-quenching branch is less than 1%. Separate isotope measurements exist for O(¹D) + HD and D₂ in the cited primary literature.
- For HD, a total reaction loss coefficient is sufficient for a terminal molecular-H₂ isotope sink. A product-resolved radical mechanism requires measured or justified branching between H₂O + D and HDO + H.

See [B7/B8 notes](NASA_Data_Evaluation_20.pdf#page=71), [A5 note](NASA_Data_Evaluation_20.pdf#page=30), [F74 note](NASA_Data_Evaluation_20.pdf#page=298).

### Independently calculated reference values

The following use the full listed Arrhenius coefficients, before rounding.

| T (K) | k(H₂ + OH) | k(HD + OH) | αOH = kHD/kH₂ | Applicability |
|---:|---:|---:|---:|---|
| 200 | 3.4555 × 10⁻¹⁶ | 1.1850 × 10⁻¹⁶ | 0.34295 | HD extrapolated |
| 220 | 7.8314 × 10⁻¹⁶ | 3.1204 × 10⁻¹⁶ | 0.39845 | HD extrapolated |
| 248 | 1.9725 × 10⁻¹⁵ | 9.3098 × 10⁻¹⁶ | 0.47198 | Both within stated ranges |
| 250 | 2.0904 × 10⁻¹⁵ | 9.9720 × 10⁻¹⁶ | 0.47703 | Both within stated ranges |
| 273 | 3.8342 × 10⁻¹⁵ | 2.0442 × 10⁻¹⁵ | 0.53314 | Both within stated ranges |
| 298 | 6.6666 × 10⁻¹⁵ | 3.9335 × 10⁻¹⁵ | 0.59004 | Both within stated ranges |
| 300 | 6.9405 × 10⁻¹⁵ | 4.1255 × 10⁻¹⁵ | 0.59441 | Both within stated ranges |
| 310 | 8.4226 × 10⁻¹⁵ | 5.1874 × 10⁻¹⁵ | 0.61588 | H₂ extrapolated |

The model should preserve the listed A and E/R values in exact analytic tests. The rounded k(298 K) column in JPL provides a cross-check with its own reporting precision.

### Temperature-dependent uncertainty

Section 1.3 specifies the multiplicative uncertainty factor

$$
f(T)=f(298)\exp\big[g|1/T-1/298|\big].
$$

The interval $[k/f,kf]$ has approximately one-standard-deviation interpretation. The panel suggests $[k/f^2,kf^2]$ as an approximate 95% interval. These are expert-evaluated bounds. The g parameter alone does not represent uncertainty in the Arrhenius activation temperature.

At 250 K the calculated f values are 1.120 for H₂ + OH and 1.188 for HD + OH. The separate rate uncertainties do not specify their covariance. For isotope-ratio uncertainty use measured isotope effects where available and account for their correlation with the underlying H₂ kinetic data. The plan's 0.1‰ target concerns numerical error. The physical uncertainty of the rates is much larger. [JPL Section 1.3](NASA_Data_Evaluation_20.pdf#page=17).

## 3. Other atmospheric pathways and coupling to methane

The current prescribed-OH model can use the pseudo-first-order loss $\lambda_i=k_i(T)[OH]$ with the exact update $W_i=\exp(-\int\lambda_i\,dt)$. JPL also supplies rates for additional pathways that deserve assessment before declaring the H₂/HD atmospheric mechanism comprehensive.

### Additional oxidants

With prescribed O(¹D), Cl and F, extend the linear sink to the sum of their pseudo-first-order loss rates when warranted by the target conditions. For O(¹D), use the destructive branch rather than total excited-oxygen removal if explicitly distinguishing physical quenching.

As an illustrative significance check at 298 K, with [OH] = 10⁶ molecules/cm³, the H₂ loss frequency is 6.67 × 10⁻⁹ s⁻¹. Using the evaluated O(¹D) + H₂ coefficient, O(¹D) at roughly 0.56 atoms/cm³ would contribute 1% of this OH loss; roughly 56 atoms/cm³ would contribute a comparable loss. These are calculated thresholds, not ambient concentration estimates. Assess integrated oxidant exposure from an appropriate chemistry-model dataset before adding or excluding pathways. HD-specific rates and branching need separate support.

### H₂ and methane reaction network

| Reaction or process | Reference data |
|---|---|
| OH + CH₄ → CH₃ + H₂O | A = 2.45 × 10⁻¹², E/R = 1775 K, k(298 K) = 6.3 × 10⁻¹⁵, f(298 K) = 1.10, g = 100 K. [Table 1D, D14](NASA_Data_Evaluation_20.pdf#page=108) |
| OH + CH₃D → products | A = 3.5 × 10⁻¹², E/R = 1950 K, k(298 K) = 5.0 × 10⁻¹⁵, f(298 K) = 1.15, g = 200 K. [Table 1D, D16](NASA_Data_Evaluation_20.pdf#page=108) |
| O(¹D) + CH₄ | Total k = 1.75 × 10⁻¹⁰. Branching at 298 K is about 75% CH₃ + OH, 20% CH₃O or CH₂OH + H, 5% CH₂O + H₂, with associated uncertainties. [Table 1A, A13](NASA_Data_Evaluation_20.pdf#page=21), [note](NASA_Data_Evaluation_20.pdf#page=34) |
| O(¹D) + H₂O | k(T) = 1.74 × 10⁻¹⁰ exp(45/T), predominantly forming two OH radicals. [Table 1A, A6](NASA_Data_Evaluation_20.pdf#page=20) |
| H + O₂ + M → HO₂ + M | Low-pressure limit k₀ = 5.3 × 10⁻³² (T/298)⁻¹·⁸ cm⁶ molecule⁻² s⁻¹; high-pressure limit k∞ = 9.5 × 10⁻¹¹ (T/298)⁰·⁴ cm³ molecule⁻¹ s⁻¹. The table gives k = 1.15 × 10⁻¹² cm³ molecule⁻¹ s⁻¹ at 298 K and 1 atm. Use the Section 2 falloff formulation. [Table 2-1, B1](NASA_Data_Evaluation_20.pdf#page=468) |
| HO₂ and OH radical recycling and termination | Include the applicable H/HO₂, OH/HO₂, HO₂/HO₂, OH/O₃ and HO₂/NO chemistry in a coupled mechanism. [Table 1B](NASA_Data_Evaluation_20.pdf#page=67), [Table 1C](NASA_Data_Evaluation_20.pdf#page=84) |
| Formaldehyde photolysis | A molecular channel CH₂O + photon → H₂ + CO and competing radical channels. Wavelength-dependent absorption cross sections and quantum yields should be combined with actinic flux. [Photochemistry D3, printed p. 4-93 onward](NASA_Data_Evaluation_20.pdf#page=675) |
| Hydrogen peroxide photolysis | H₂O₂ + photon → 2 OH, with wavelength-dependent cross sections and yields. [Photochemistry B3](NASA_Data_Evaluation_20.pdf#page=624) |

In the table, bimolecular A and k values use cm³ molecule⁻¹ s⁻¹ unless a different unit is explicitly specified.

For methane oxidation, D14 also provides a three-parameter alternative $k(T)=2.80\times10^{-14}T^{0.667}\exp(-1575/T)$ with T expressed numerically in kelvin. If a database uses $(T/298)^n$, convert the prefactor accordingly. [D14 note](NASA_Data_Evaluation_20.pdf#page=120).

H₂ and CH₄ compete for OH. For a fixed OH field, both pollutants can be treated as independent first-order losses, but changes in OH due to H₂ emissions require a coupled chemical mechanism with radical recycling. The methane lifetime effect is distinct from methane production. Atmospheric CH₄ oxidation can produce formaldehyde, which can produce H₂ under photolysis. Hydrogenotrophic methanogenesis in anaerobic soils and subsurface environments requires biological process rates from other sources.

A suitable isotope-chemistry network reference is [Pieterse, Krol and Röckmann (2009)](https://doi.org/10.5194/acp-9-8503-2009). For a broader atmospheric mechanism, the [Master Chemical Mechanism](https://www.mcm.york.ac.uk/MCM) and [GEOS-Chem full-chemistry reaction definitions](https://github.com/geoschem/geos-chem/blob/main/KPP/fullchem/fullchem.eqn) provide useful network and implementation references.

## 4. Isotope-specific data gaps and primary references

Evaluation 25-1 has specific atmospheric recommendations for OH + HD and OH + CH₃D. It also cites measurements of D₂, OD and other isotopically substituted reactants. The primary H₂ tables inspected do not provide a dedicated evaluated OH + D₂ or O(¹D) + HD/D₂ row. Avoid assigning unverified rates by treating D₂ as HD or applying a common KIE across all oxidants.

| Primary reference | Relevant data |
|---|---|
| [Talukdar et al. (1996), JP9518724](https://doi.org/10.1021/jp9518724) | OH and isotopically labeled hydrogen kinetics; source for JPL B8 |
| [Talukdar and Ravishankara (1996)](https://doi.org/10.1016/0009-2614(96)00203-5) | O(¹D) + H₂, HD, D₂ rates and H-atom yield from HD |
| [Ehhalt et al. (1989)](https://doi.org/10.1029/JD094iD07p09831) | Measured OH hydrogen isotope effect |
| [Orkin et al. (2006)](https://doi.org/10.1021/jp057035b) | OH + H₂ kinetics from 200 to 480 K for evaluating warm-air behavior |
| [Ravishankara et al. (1981)](https://doi.org/10.1021/j150617a018) | OH reactions with H₂ and D₂ from 250 to 1050 K |
| [Hickson and Suleimanov (2017)](https://doi.org/10.1021/acs.jpca.7b00722) | Low-temperature O(¹D) + H₂ kinetics cited in the updated A5 |
| [Gierczak et al. (1997)](https://doi.org/10.1021/jp963892r) | OH reactions with methane isotopologues |

The papers are identified from the evaluation notes; their full texts were not separately reviewed for this digest. Use the [NIST kinetics database](https://kinetics.nist.gov/) and [IUPAC atmospheric kinetics evaluation](https://iupac-aeris.ipsl.fr/) to cross-check and fill specific data gaps.

## 5. Other material-loss data

Section 5.3.2 Table Eq1 gives pure-water solubility coefficients at 298 K in mol L⁻¹ atm⁻¹, including H₂O₂ at 8.70 × 10⁴ and CH₄ at 1.41 × 10⁻³. The H₂O₂ value is about 4.8% above the existing HYSPLIT material-loss fixture (83,000), which uses other evaluated evidence. Both are appropriate for a documented sensitivity comparison. CH₄ closely matches the existing 0.00142 fixture. The simple hydrogen/oxygen portion of Table Eq1 lists atomic H, OH, HO₂ and H₂O₂. Molecular H₂, HD and D₂ solubilities require other references, including the archive's [Fernández-Prini gas solubility evaluation](fernandez-prini-2003-gas-solubility.pdf) and [IUPAC deuterium solubility extract](nist-iupac-deuterium-water.pdf).

See [Table Eq1, printed pp. 5-163–5-164](NASA_Data_Evaluation_20.pdf#page=1226) and [existing material-loss reference inventory](material_loss_references.md).

## 6. Implications for implementation

1. Cite JPL 25-1 Table 1B and notes B7/B8 in package 1 of the HYSPLIT plan. Existing H₂ and HD A and E/R parameters can be retained.
2. Document the H₂ rate validity limit of 300 K as well as the HD low-temperature limit of 248 K. Choose a supported fit or a controlled extrapolation for warmer boundary-layer and cold upper-tropospheric calculations. Add temperature-limit and rate tests.
3. Add the tabulated f(298 K), g and validity bounds to the kinetic reference database. Preserve the original units and source note. Support independently prescribed oxidant concentrations in any expanded linear-sink calculation.
4. Quantify the potential O(¹D), Cl and F contributions using plausible regional oxidant exposure before selecting any further sinks. Derive HD and D₂ coefficients from isotope-specific data where warranted.
5. For a future methane-coupled mechanism, include product branching, pressure-dependent radical reactions, photolysis and coupled OH/HO₂ chemistry. A prescribed-OH calculation remains appropriate for the existing dilute regional attribution scope.
6. For machine-readable kinetics, retain species and reaction identifiers, isotope-specific stoichiometry, rate-law type, coefficients, units, recommended temperature/pressure domain, experimental range, uncertainty, source edition and last evaluation date.

The PDF supplies evaluated kinetics and photochemical parameters. Regional soil uptake, microbial methanogenesis, oxidant concentration fields and source/boundary isotope signatures have their own observational and modeling requirements. No implementation, source-code changes or HYSPLIT model simulations were performed for this reference review.
