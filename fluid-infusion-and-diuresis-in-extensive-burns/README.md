# Fluid infusion and diuresis in extensive burns — free sample

> **This folder contains the validation materials, the published benchmark results and a free evaluation sample (300 of 10,000 scenarios) — not the full dataset.**
> **Full dataset (10,000 synthetic burn scenarios, 5 linked tables):** **[sentineldata.com.ua/dataset/fluid-infusion-and-diuresis-in-extensive-burns](https://sentineldata.com.ua/dataset/fluid-infusion-and-diuresis-in-extensive-burns?utm_source=github&utm_medium=readme&utm_campaign=fluid-infusion-and-diuresis-in-extensive-burns)**

**DOI (Zenodo):** [10.5281/zenodo.24598472](https://doi.org/10.5281/zenodo.24598472)
**Also archived:** [Kaggle (free sample)](https://www.kaggle.com/datasets/corot7b/fluid-infusion-and-diuresis-in-extensive-burns) · [Hugging Face (DOI 10.57967/hf/11901)](https://doi.org/10.57967/hf/11901)

**Status: MODEL-GENERATED / SYNTHETIC.** These are not patient data and not clinical evidence, and they must not be used for clinical decisions. The binary target is a stochastic synthetic label, not a recorded diagnosis.

**Start with the sample passport** (`sample/sample_passport_EN.pdf`). The full dataset passport is free on the dataset page and on Zenodo. It holds the field dictionary, every equation, the check log and the baseline results.

## What is in this folder

| Path | Content |
|---|---|
| `sample/` | 300 scenarios (BRN000000 to BRN000299): `patients`, `observed_hourly`, `truth_hourly`, `truth_patient`, `labels` as CSV, `schema.json`, the sample passport, the technical description, the simulation settings, the parameter sources and the references |
| `validation/benchmark_script.py` | The benchmark script exactly as shipped with the full dataset (unmodified). It needs the full release and the generator module of the delivery |
| `validation/benchmark_results.csv` | Holdout and five-fold results of that script on the full release |
| `validation/negative_control.csv` | The training-label permutation control |
| `validation/validation_report_EN.pdf` | Validation report |
| `validation/README.txt` | How the script is run on the delivery, as shipped |
| `validation/requirements.txt` | Package versions used to run the notebook |
| `notebook/validate_sample.ipynb` | Executed notebook: structural and equation checks on the sample, a smoke test of the passport's baseline re-implemented from its description, and the published full-release results next to it |

## Published benchmark results (full release, holdout of 2,500 patients)

| Metric | Value |
|---|---|
| ROC AUC | 0.644664 |
| Average precision | 0.239802 |
| Brier score | 0.124187 |
| Accuracy at the default threshold | 0.848400 |
| Five-fold ROC AUC | 0.669765, 0.670857, 0.660226, 0.655787, 0.633342 |
| Training-label permutation control | AUC 0.437192, average precision 0.130007 |

The label is built from a noisy rule, and an exact-latent model reaches an AUC of only about 0.66. The notebook shows the sample smoke test beside these figures. With 75 test scenarios it is a pipeline check and not an estimate of full-release performance.

## In plain words

When someone is badly burned, fluid leaks out of the blood vessels into the damaged tissue, and the doctors replace it through a drip. Too little fluid starves the organs. Too much causes swelling. The kidneys are the usual early gauge: urine output tells the team whether the circulation is holding up. That is the situation this table reproduces, with numbers instead of patients.

Each of the 10,000 scenarios has 49 hourly points, from hour 0 to hour 48. The first channel is the fluid given so far, counted per kilogram of body weight and per percentage point of burned surface. It starts at zero, climbs through the first day and stops at a known total at hour 24. The second channel is urine output per kilogram per hour, with the ups and downs of a real chart. A third channel is a smooth reference curve for tissue leak, which is the same for everybody and is there as a known time axis.

A kidney-injury label sits in its own file. It is not a diagnosis and it has no clinical time. It comes from a written probability rule with random noise, so you can check what a model learned against what was put in. The documented rule gives about 15.1 percent positives, and the ceiling for a model that knows the true latent values is an AUC of about 0.66. The delivered baseline reaches 0.645. A result far above 0.66 on this label means the pipeline found something other than the rule, and the dataset works as a leakage check for that reason.

The true construction parameters are stored next to the observed data but in separate tables: the first-day fluid total and the time-shape exponent of every scenario, and the reference curve. You can score a method against the truth after it has made its predictions.

## 1. Overview

| Parameter | Value |
|---|---|
| Scenarios | 10,000 synthetic adults, burned surface 20, 30, 40, 50 or 60 percent of total body surface area (TBSA) |
| Time grid | 49 hourly points per scenario, hour 0 to hour 48 inclusive |
| Tables | 5 linked CSV tables joined on patient_id |
| Rows | 10,000 per patient table; 490,000 per hourly table, 980,000 hourly rows in total |
| Observed channels | Cumulative first-day fluid (mL/kg/%TBSA) and hourly urine output (mL/kg/hour) |
| Truth tables | Known first-day fluid total and time-shape exponent per scenario; reference tissue-leak curve per hour |
| Target | Separate binary synthetic kidney-injury label, stochastic, with no event time |
| Baseline | Logistic regression on four hour 0-12 features: holdout ROC AUC 0.645, average precision 0.240, Brier score 0.124 |
| Seed | Release seed 170017, byte-identical on a second complete run |
| Missing values | None generated |
| Format | CSV (UTF-8, comma, LF, 17 significant digits) with schema.json for logical types |
| Edition | 1.0, passport dated 5 November 2026 |

## 2. The five tables

| Table | Rows | What it holds |
|---|---|---|
| patients.csv | 10,000 | Scenario descriptors: burned surface percentage and full-thickness fraction. Allowed baseline predictors |
| observed_hourly.csv | 490,000 | Cumulative first-day fluid and hourly urine output. Restrict to hours 0-12 for the benchmark |
| truth_hourly.csv | 490,000 | Relative tissue-leak reference state per hour. Excluded from predictors |
| truth_patient.csv | 10,000 | Known first-day fluid total and time-shape exponent per scenario. Excluded from predictors |
| labels.csv | 10,000 | The separate benchmark target |

Join observed_hourly to patients on patient_id, many to one. Build one feature row per patient from hours 0 to 12, then join the labels once. Keep all rows of a patient in the same evaluation fold. Keep the truth tables out of the model until predictions are finished, and use them afterwards to look at construction and errors.

## 3. How a scenario is built

Fluid. The first-day total F24 is drawn from a normal distribution with mean 5.2 and standard deviation 1.1 mL/kg/%TBSA, and draws that are zero or negative are rejected. The shape of the climb is set by an exponent g chosen uniformly from 0.8, 1.0 and 1.2. The cumulative curve is F(t) = F24 × [min(t, 24) / 24]^g, so the exponent changes when the total accumulates and leaves the final value alone. After hour 24 the channel keeps the completed first-day total.

Urine. Each scenario gets a patient-level mean U drawn from a normal distribution with mean 1.2 and standard deviation 0.5 mL/kg/hour, again with non-positive draws rejected. Each hourly value is then max(0.01, Normal(U, 0.12²)). The 0.01 floor is a numerical design rule. The latent mean is not exported as a predictor. Urine output here is a generated observation, not a measured response to the infusion.

Reference state. The tissue-leak curve is L(t) = A × sin(π t / 96) with amplitude A = 1. It rises from 0 at hour 0 to 1 at hour 48, it is the same in every scenario, and it is monotone on the exported interval.

| Quantity | Rule | Source of the numbers |
|---|---|---|
| First-day fluid F24 | Normal(5.2, 1.1²), positive draws only | Aggregate of a quantitative review of burn resuscitation volumes (Shah et al. 2020), used as centre and spread |
| Time-shape exponent g | Uniform over 0.8, 1.0, 1.2 | Design parameter |
| Urine mean U | Normal(1.2, 0.5²), positive draws only | Same review, aggregate urine summary |
| Hourly urine noise | Normal(U, 0.12²), floor 0.01 | Design parameter |
| Leak reference L(t) | A × sin(π t / 96), A = 1 | A source that describes maximal edema on day two motivates the horizon; mapping that approximate day to an exact hour 48 is a design approximation, not a measured peak |
| Burn size | Uniform over 20, 30, 40, 50, 60 percent TBSA | The adult guideline threshold of 20 percent defines the scope |
| Full-thickness fraction | Uniform over 0.2, 0.5, 0.8 | Design parameter |

Using aggregate means and spreads as the centre and spread for individual draws is an explicit modelling choice. It is not an estimate of the distribution of individual patients. The passport states this in the same words.

## 4. Reading the channels correctly

- **Fluid is a first-day total, not a rate.** The unit is mL/kg/%TBSA. A value of 5.2 describes the normalised cumulative first-day total. Body weight is not a generated field, so volumes in litres cannot be recovered.
- **Fluid stops at hour 24.** From hour 24 to hour 48 the channel holds the completed first-day total, so first-day exposure stays available during follow-up. Fluid given on day two is not represented.
- **Urine is an hourly observation.** It carries within-patient variation around a patient-level mean. It is not a feedback response to the infusion, and the data contain no treatment policy.
- **The leak channel carries no information about the target.** It is one curve shared by all 10,000 scenarios, independent of fluid, urine and the label. A zero-amplitude control leaves the other channels unchanged. Its role is a known time reference and an interface for a future coupled model. It does not estimate individual vascular permeability.

## 5. The target, and what a score means

The label is a Bernoulli draw with probability sigmoid(z), where z = −2.1 + 0.45 × (F24 − 5.2) − 0.8 × (U − 1.2) + (depth − 0.5) + e. Depth is the full-thickness share of the burned area. The noise term e is Normal(0, 0.9²) on the logit scale. The coefficients are design parameters that create a controlled noisy task. They are not clinical effect estimates. No diagnosis threshold, laboratory trajectory or event time is encoded.

The reference numbers below were computed from the documented equation by simulating 4 million draws with the same positive truncation of fluid and urine. They describe the design, and the delivered files match it within the tolerance given in the validation report.

| Quantity | Value | How obtained |
|---|---|---|
| Share of positive labels | about 15.1% | Simulation of the target equation (holdout of the release: 378 of 2,500, 15.12%) |
| ...by full-thickness fraction 0.2 / 0.5 / 0.8 | 11.9% / 15.0% / 18.5% | Same simulation |
| Accuracy of always answering "no event" | about 0.849 | 1 minus the share positive |
| Delivered baseline accuracy | 0.848 | Holdout, 2,500 patients |
| Brier score of a base-rate-only forecast | about 0.128 | p(1 − p) |
| Delivered baseline Brier score | 0.124 | Holdout |
| Average precision of random ranking | about 0.151 | Equals the share positive |
| Delivered baseline average precision | 0.240 | Holdout |
| AUC ceiling with the exact latent values | about 0.66 | Simulation using the true fluid, mean urine and depth |
| Delivered baseline ROC AUC | 0.645 | Holdout; five-fold range 0.633 to 0.671 |

Accuracy is not a useful score on this label. The delivered baseline is no better than a model that never predicts an event. Use ROC AUC, average precision against the base rate and the Brier score. These results describe the supplied synthetic task and say nothing about kidney injury in real patients.

## 6. Published clinical context

Tang and colleagues studied 157 severely burned patients and acute kidney injury within 90 days, and reported AUCs of 0.875 for logistic regression and 0.920 for gradient boosting. That study has a different population, a different observation process and a different outcome horizon. The target in this dataset is a constructed binary variable without a clinical event time, so the two numbers answer different questions, and the validation report presents them separately.

The numerical anchors for fluid and urine come from one quantitative review, which reports 5.2 ± 1.1 mL/kg/%TBSA and 1.2 ± 0.5 mL/kg/hour as aggregates. A separate adult cohort reported 6.7 ± 2.8 mL/kg/%TBSA. The two describe different patient groups and aggregation levels, so the passport keeps them as separate contexts and takes the review as the default anchor. The guideline starting rate of 2 mL/kg/%TBSA is not used in place of a completed first-day total.

The passport lists five references:

- Cartotto R et al. American Burn Association Clinical Practice Guidelines on Burn Shock Resuscitation. 2024. DOI 10.1093/jbcr/irad125
- Shah A et al. Fluid volumes infused during burn resuscitation 1980-2015: a quantitative review. 2020. DOI 10.1016/j.burns.2019.11.013
- Cartotto RC et al. How well does the Parkland formula estimate actual fluid resuscitation volumes? 2002. DOI 10.1097/00004630-200207000-00006
- Edgar DW, Fear M, Wood FM. A descriptive study of the temporal patterns of volume and contents change in human acute burn edema: application in evidence-based intervention and research design. 2016. DOI 10.1097/BCR.0000000000000393
- Tang CQ et al. Comparison of machine learning method and logistic regression model in prediction of acute kidney injury in severely burned patients. 2018. DOI 10.3760/cma.j.issn.1009-2587.2018.06.006

## 7. The scenario grid

All 45 combinations of burned surface (20, 30, 40, 50, 60 percent), full-thickness fraction (0.2, 0.5, 0.8) and time-shape exponent (0.8, 1.0, 1.2) occur in the release. The categories are sampled independently and uniformly for deliberate scenario coverage. That makes the cohort a parameter grid. It is not an estimate of a hospital case mix, and it does not generate age, sex, body weight, vital signs, laboratory tests or comorbidities.

## 8. Checks and reproducibility

| Check | Result |
|---|---|
| Schema, logical types, completeness, keys, patient linkage, time grid, ranges | All five tables passed |
| Fluid curve | Starts at zero, reaches the known first-day total at hour 24 and keeps it afterwards |
| Second complete run | Byte-identical CSV files for every table |
| Repeated benchmark run | Outputs matched byte for byte |
| Production fluid, mean and standard deviation | 5.205366 and 1.113678 |
| Latent urine mean, mean and standard deviation | 1.216018 and 0.489671 |
| Deviation from the positive-truncated design moments | Below the prespecified 5 percent tolerance |
| Parameter grid | All 45 combinations present |
| Shared-grid checks at 1, 0.5 and 0.25 hours | Zero differences for the deterministic fluid and state formulas |
| Zero-amplitude control | Leak state confirmed uncoupled from the other channels |
| Tests | Invalid inputs, deliberate table corruption, the predictor allowlist and deterministic generation |

The reference release uses seed 170017, Python 3.11.9, NumPy 2.3.5 and pandas 2.2.3, and the benchmark uses scikit-learn 1.8.0. Other versions can change numerical serialisation or random-number behaviour, so use the recorded versions for a byte-level replay. These checks test that the documented design was carried out. They do not show that the design is clinically right.

## 9. Baseline benchmark and the negative control

The baseline is a logistic regression with max_iter = 500 on four predictors that are available through hour 12: the maximum cumulative fluid over hours 0 to 12, the mean urine output over the same 13 time points, the burned surface percentage and the full-thickness fraction. A stratified patient-level split puts 7,500 scenarios in training and 2,500 in the holdout, seed 170017. No truth-table field enters the predictor matrix.

| Holdout metric (2,500 patients) | Value |
|---|---|
| ROC AUC | 0.644664 |
| Average precision | 0.239802 |
| Brier score | 0.124187 |
| Accuracy at the default threshold | 0.848400 |

| Five-fold cross-validation, fold | ROC AUC | Average precision | Brier score |
|---|---|---|---|
| 1 | 0.669765 | 0.268114 | 0.121860 |
| 2 | 0.670857 | 0.269159 | 0.121884 |
| 3 | 0.660226 | 0.270661 | 0.122262 |
| 4 | 0.655787 | 0.248438 | 0.123406 |
| 5 | 0.633342 | 0.231686 | 0.124864 |

In the negative control only the training labels were permuted (seed 170018) and the held-out labels were left alone. The resulting AUC was 0.437192 and the average precision 0.130007. One permutation is not a null-distribution confidence interval, and the report says so. The per-fold metrics, the predictions, the split membership and the control are delivered as CSV files, together with the benchmark script.

## 10. What this dataset does not do

Read this before buying. Most of these limits follow directly from how the data are built.

- The label is mostly noise by design. Target probability is a logistic function of four inputs plus noise with standard deviation 0.9 on the logit scale, and the coefficients are design parameters.
- The leak channel carries no information. It is one curve shared by all scenarios and independent of fluid, urine and the target.
- Fluid stops at hour 24. Day-two fluid is not represented.
- There are few variables. Age, sex, body weight, vital signs, laboratory tests and comorbidities are not generated. Fluid is normalised per kilogram, yet no body weight exists in the data.
- The scenarios form a parameter grid. The case mix of a real hospital is not reproduced.
- Clinical anchoring is thin. Individual draws use aggregate summaries from one review as centres and spreads, and these are modelling choices.
- Free burn-simulation data exist. The comparison table below lists them. A project that only needs physiology-simulator output may not need this product.

## 11. What you can build

- Feature engineering on short hourly series: slopes, areas, ratios and time-to-plateau from the first 12 hours.
- A temporal model that recovers the first-day fluid total or the time-shape exponent from the early window, scored against truth_patient afterwards.
- A leakage and overfitting check for a modelling pipeline, since any score well above the 0.66 ceiling points to something other than the documented rule.
- Software integration and loader tests with five joined tables, composite keys and explicit units.
- Teaching material on first-day burn resuscitation quantities, with transparent construction and a known answer.

## 12. Data schema

| Table and field | Type | Unit and meaning |
|---|---|---|
| patients.patient_id | string | Synthetic patient linkage key |
| patients.tbsa_percent | float64 | % body surface. Burned share of total body surface: 20, 30, 40, 50 or 60 |
| patients.full_thickness_fraction | float64 | Fraction of burned area with full-thickness injury: 0.2, 0.5 or 0.8 |
| observed_hourly.hour | int16 | Hours since scenario start, 0 to 48 inclusive |
| observed_hourly.fluid_cumulative_norm_ml_kg_pct | float64 | mL/kg/%TBSA. Cumulative first-day fluid; carries the hour-24 value forward to hour 48 |
| observed_hourly.urine_output_ml_kg_h | float64 | mL/kg/hour. Hourly synthetic urine output with controlled within-patient variation |
| truth_hourly.capillary_leak_state | float64 | Relative 0 to 1. Reference curve, not a permeability measurement |
| truth_patient.fluid_need_24h_norm_ml_kg_pct | float64 | mL/kg/%TBSA. Known generated first-day fluid total; not an optimised treatment volume |
| truth_patient.trajectory_gamma | float64 | Known temporal allocation exponent: 0.8, 1.0 or 1.2 |
| labels.synthetic_aki_risk_label | int8 | Binary target from the documented stochastic rule; no clinical event time |

Every table also carries patient_id as its key or part of it. CSV has no stored column types. The delivery includes schema.json, which gives the logical types, and the passport lists the field dictionary in full. Read the files with the schema, not with spreadsheet type inference, and use round-trip float parsing for exact comparisons.

## 13. Free alternatives and the generator

The price rationale in the delivery compares this dataset with what is published. Provider pages were checked on 7 November 2026. No paid offer with this exact burn-trajectory scope was found. The closest in topic is free simulator output, and the closest in price are the tiers of general record generators, which are sold on different terms.

| Option | Price, USD | Scope |
|---|---|---|
| BurnCare Physiology Data (Zenodo) | 0 | Simulator output for one standard male patient, burns 20-40% TBSA, 24 hours. No cohort |
| Synthea | 0 | Open-source general synthetic patient generator |
| MIMIC-IV Demo | 0 | 100 real de-identified ICU patients |
| eICU Collaborative Research Database Demo | 0 | Open-access demo of a multi-centre critical-care database |
| patientdatasets Starter | 149 | 250 synthetic multi-specialty EHR records; 500 records cost 229 |
| Mockaroo Silver | 60 per year | Generic data generation, up to 100,000 rows per file |
| This dataset | 200 | 10,000 burn scenarios, 980,000 hourly rows, separate truth tables, executable baseline |

A generator source package for the same design is priced separately at USD 390 in the price rationale. It adds source code, regeneration with your own size and seed, tests, a runnable demo and an integration adapter. Choose the dataset for a stable cohort that is ready to inspect and model. Choose the generator for new realisations or code inspection. The price is a launch judgement and not a measured willingness to pay.

## Sample contents (300 scenarios)

| Table | Rows | Columns |
|---|---|---|
| patients.csv | 300 | 3 |
| observed_hourly.csv | 14,700 | 4 |
| truth_hourly.csv | 14,700 | 3 |
| truth_patient.csv | 300 | 3 |
| labels.csv | 300 | 2 |

| Sample content | Count |
|---|---|
| Burned surface 20 / 30 / 40 / 50 / 60 % | 64 / 60 / 55 / 65 / 56 |
| Full-thickness fraction 0.2 / 0.5 / 0.8 | 88 / 112 / 100 |
| Time-shape exponent 0.8 / 1.0 / 1.2 | 102 / 107 / 91 |
| Parameter combinations present | 45 of 45 |
| Positive labels | 55 of 300 (18.3%; the design gives about 15.1%) |
| Mean first-day fluid total (SD) | 5.224 (1.090) mL/kg/%TBSA |
| Mean urine output over all rows | 1.161 mL/kg/hour |
| Urine values at the 0.01 floor | 70 of 14,700 |

The sample is the first 300 patient identifiers in lexicographic order, copied from the release without resampling. Read the CSV files with `schema.json` rather than with spreadsheet type inference. The five tables join on `patient_id`.

## Licensing

The sample and the documentation in this folder are shared under **CC BY-NC 4.0** (non-commercial use, attribution required). The full dataset is offered on the dataset page under the terms of its sales offer.

## Citation

Code Sentinel Data, Chekerskyi, M. (2026). Fluid infusion and diuresis in extensive burns - Free Sample. Zenodo. https://doi.org/10.5281/zenodo.24598472

## Links

- **Full dataset:** https://sentineldata.com.ua/dataset/fluid-infusion-and-diuresis-in-extensive-burns?utm_source=github&utm_medium=readme&utm_campaign=fluid-infusion-and-diuresis-in-extensive-burns
- **Zenodo DOI:** https://doi.org/10.5281/zenodo.24598472
- **Hugging Face DOI:** https://doi.org/10.57967/hf/11901
- **Kaggle:** https://www.kaggle.com/datasets/corot7b/fluid-infusion-and-diuresis-in-extensive-burns
