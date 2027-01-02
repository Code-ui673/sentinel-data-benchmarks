# High-Dose Methotrexate Clearance and Rescue Timing: free sample

> **This folder contains the validation materials, the published benchmark results and a free evaluation sample (200 of 20,000 patients, branch A only), not the full dataset.**
> **Full dataset (20,000 synthetic patients, 4 branches, 8 Parquet tables):** **[sentineldata.com.ua/dataset/high-dose-methotrexate-clearance-and-rescue-timing](https://sentineldata.com.ua/dataset/high-dose-methotrexate-clearance-and-rescue-timing?utm_source=github&utm_medium=readme&utm_campaign=benchmarks)**

**Also archived:** [Kaggle (free sample)](https://www.kaggle.com/datasets/corot7b/high-dose-methotrexate-clearance-and-rescue-timing) · [Hugging Face (DOI 10.57967/hf/13082)](https://doi.org/10.57967/hf/13082)

**Status: MODEL-GENERATED / SYNTHETIC.** These are not patient data and not clinical evidence, and they must not be used for dosing or clinical decisions. Leucovorin is a label only in this cohort, so branches A and B are identical.

**Start with the sample passport** (`sample/sample_passport_EN.pdf`). The full data passport is free on the dataset page and on Zenodo. It holds the equations, the parameter register with evidence tiers, the schema, the distributions and the defect list.

## What is in this folder

| Path | Content |
|---|---|
| `sample/` | First 200 patients (ids 0 to 199), branch A_standard only: eight Parquet tables, three small reference CSV files, `manifest.json` with SHA-256 hashes and the sample passport |
| `validation/benchmark_script.py` | The benchmark script exactly as shipped with the full dataset (unmodified). It needs all four branches and the trajectory file, so it does not run on the sample |
| `validation/benchmark_results.parquet` | The output of that script on the full release |
| `validation/validation_report_EN.pdf` | Validation report |
| `validation/README.txt` | How the script is run on the delivery |
| `validation/requirements.txt` | Package versions used to run the notebook |
| `notebook/validate_sample.ipynb` | Executed notebook: manifest hashes, structural checks, the documented rules on the stored values, the published results and a small smoke test on the sample |

## Published benchmark results (full release, 20,000 patients)

| Features for delayed elimination in branch A | Logistic AUC | Boosting AUC |
|---|---|---|
| BSA and dose only | 0.6223 | 0.6130 |
| BSA, dose, CL0, V1 | 0.9991 | 0.9998 |
| observed C24 only | 0.9910 | 0.9907 |
| observed C24 + C42 | 0.9977 | 0.9996 |
| observed C24 + C42 + C48 | 0.9989 | 0.9998 |
| BSA, dose, CL0, V1 + C24 | 0.9999 | 0.9999 |

The label is a threshold on a concentration, and that concentration is a function of the stored parameters, so these scores do not measure performance on patients. In the confounded-assignment example the naive gap is +0.7754 against a paired truth of -0.0050.

## In short

20,000 synthetic patients given one course of high-dose methotrexate, each simulated four times under four rescue strategies: standard care, standard care labelled without leucovorin, glucarpidase at 24 hours and glucarpidase at 48 hours. That makes 80,000 episodes. The kidney state, the drug amounts in three compartments and the concentration are stored for every hour of 14 days, 26.96 million trajectory rows in all. Because the same patient appears in every branch, the effect of the enzyme on one patient is a subtraction, and a causal method can be scored against the stored answer. The dataset contains no patient records.


## In plain words

High-dose methotrexate is cleared by the kidneys. When clearance is slow the drug stays in the blood for longer and damages the kidneys, and damaged kidneys clear it more slowly still. Two interventions are used against this. Leucovorin protects healthy cells. Glucarpidase is an enzyme that breaks methotrexate down in plasma within minutes. When the enzyme should be given is disputed, and records from real patients cannot settle it, because each patient receives only one strategy.

This dataset puts the question inside a mathematical model. Every patient is integrated through the same equations four times. The patient parameters are identical in the four runs, so any difference between two branches comes from the intervention alone. For one patient you can subtract branch A from branch C and read the effect of the early enzyme directly. In the full cohort the early enzyme removed the delayed-elimination flag from 408 patients and the late enzyme from 523, and added it to none.

The hourly state is kept. For every patient and branch there are 337 rows from hour 0 to hour 336 with the drug amount in each compartment, the kidney state K and the concentration. Next to it sit the observed concentrations at six draw times, as a clinic would see them, and a table of outcomes. The data describe a model world and not patients, and the page says where that matters.


## 1. Overview

| Parameter | Value |
|---|---|
| Product | Dataset, one-time purchase. No generator is included |
| Patients | 20,000 simulated patients, keys 0 to 19,999 |
| Branches | Four per patient: A_standard, B_no_rescue, C_gluc_early (enzyme at 24 h), D_gluc_late (enzyme at 48 h) |
| Episodes | 80,000 (patient by branch) |
| Regimen | Methotrexate 12 g per square metre of body surface as a 4-hour infusion, one course |
| Horizon | 336 hours (14 days), hourly trajectory output |
| Trajectory rows | 26,960,000 (80,000 episodes times 337 hourly rows) |
| Observed draws | Six times per episode: 24, 42, 48, 66, 72 and 96 hours (480,000 rows) |
| Tables | Eight Parquet tables, 627.7 MB in total, 620.8 MB of it trajectories |
| Outcomes | Delayed elimination (48 h and 72 h flags), kidney injury stage 0 to 3, peak, AUC, lowest kidney state |
| Ground truth | Paired outcomes for the same patient under every branch, plus the hourly model state |
| Calibration | Delayed elimination 25.86 percent against a published 26.1 percent; any-stage kidney injury 21.12 percent against 21 percent. Both were tuned |
| Seed | 20261225; two same-seed runs gave byte-identical files |
| Constants | 59 audited parameters; 6 traced to a captured source text, 22 of the 59 are read by the simulation |
| Format | Apache Parquet (Snappy compression, written by parquet-cpp-arrow 24.0.0), float64 throughout |
| Origin | Fully synthetic, no real patient records |
| Edition | 1.0 |


## 2. What the package contains

One purchase covers the delivered dataset and its documentation. The package is built from a DATASET folder with the eight Parquet tables and a manifest, and a VALIDATION folder with the benchmark script, its result table and the validation report. The benchmark script looks for the tables in a DATASET folder placed next to it.

| Item | Content |
|---|---|
| Patients and branches | 20,000 simulated patients, each run through four branches, 80,000 episodes |
| Trajectories | Hourly state from 0 to 336 h, 26,960,000 rows: drug in three compartments, kidney state, concentration |
| Observations | Six draw times per episode (24, 42, 48, 66, 72, 96 h) |
| Outcomes | AUC, peak, delayed elimination (24 h, 48 h and 72 h flags as described in the passport), kidney injury stage 0 to 3, time to a safe concentration |
| Known answers | Paired outcomes for the same patient under every branch, so a causal method can be scored against the truth |
| Documentation | Data passport (about 21 pages), validation report, a free 200-patient slice, schema, data dictionary and a 59-row constants audit |
| Validation | benchmark_script.py, the result table it writes, and the validation report |


## 3. The eight tables

| Table | Rows | Grain and role |
|---|---|---|
| patients | 20,000 | One row per patient: individual clearance, volumes, body surface area, dose |
| truth_events | 80,000 | Patient by branch: delayed-elimination flags, peak, time of peak, lowest kidney state, AUC |
| outcomes | 80,000 | Patient by branch: delayed elimination, kidney injury stage, peak, AUC, K nadir, renal recovery flag |
| interventions | 80,000 | Patient by branch: leucovorin label, glucarpidase flag and time, hydration level |
| observed_concentrations | 480,000 | Patient by branch by draw time: the concentration a clinic would measure, without assay noise |
| truth_trajectories | 26,960,000 | Patient by branch by hour: drug amounts in three compartments, kidney state K, concentration |
| parameter_audit | 59 | One row per model constant: value, unit and the source text as recorded |
| literature_registry | 50 | One row per constant: the source text as recorded |

The trajectory file is large, about 620 MB in 26 row groups. Read it one row group at a time with pyarrow, or filter by patient in DuckDB. Start with patients and outcomes. Join them on patient_id, keep the branch column when you compare strategies, and pull observed_concentrations when you want the features a clinic would have. The hourly table is there for curve work and for checking a method against the exact state.


## 4. The model

Three compartments hold the drug amounts A1 (central), A2 and A3 in micromoles. A kidney state K between 1 (intact) and 0 (failed) scales clearance. The equations are integrated with the classical fourth-order Runge-Kutta scheme at a fixed 15-minute step over 336 hours, 1,344 steps per episode, in float64.

```
dA1/dt = R_inf(t) - (CL + Q2 + Q3)/V1 * A1 + Q2/V2 * A2 + Q3/V3 * A3 - E_gluc(t) * A1
dA2/dt = Q2/V1 * A1 - Q2/V2 * A2
dA3/dt = Q3/V1 * A1 - Q3/V3 * A3
C      = A1 / V1
CL     = CL0 * f_BSA * K * f_ddi
dK/dt  = -k_dmg * C/(C + IC50) * (1 - h) + k_rec * (1 - K)
R_inf  = dose_umol / 4 h   for 0 <= t < 4 h, otherwise 0
E_gluc = k_g * exp(-lambda * (t - t_g))   for t >= t_g, otherwise 0
```

| Symbol | Value | Meaning |
|---|---|---|
| k_dmg | 0.030 per hour | Maximum damage rate of the kidney state |
| k_rec | 0.005 per hour | Recovery rate toward K = 1 |
| IC50 | 10 umol/L | Concentration at half-maximal damage |
| h | 0.53 | Hydration protection, the same for all patients |
| k_g | 18.8 per hour | Initial enzyme removal rate, from -ln(1 - 0.991) / 0.25 h |
| lambda | 0.347 per hour | Enzyme decay, half-life 2 hours |
| t_g | 24 h (C), 48 h (D) | Enzyme administration time |

K is clipped to the range 1e-6 to 1. When the concentration is low the saturable term goes to zero and damage stops. The hydration factor (1 - h) cuts damage by 53 percent. In the delivered cohort K reaches the floor of 1e-6 in 0.065 percent of episodes, and only in branches A and B. At the enzyme time the removal rate is 18.8 per hour, which takes out 99.1 percent of the central amount within 15 minutes. The peripheral compartments then refill the central one, so the concentration partly recovers afterwards.

Five reference checks built into the run: the degenerate limit with kidney damage switched off gives an AUC within 2 percent of dose over clearance, the largest total drug over dose in any of the 26.96 million rows is 0.873, so no drug is created from nothing, and the concentration column agrees with A1 over V1 to a relative gap of 2.71e-04.


## 5. Population and covariates

| Quantity | Distribution | Delivered mean | Delivered median |
|---|---|---|---|
| CL0 | 16 L/h times exp(N(0, 0.40 squared)) | 17.34 | 16.03 |
| V1 | 17.88 L times exp(N(0, 0.43 squared)) | 19.66 | 17.99 |
| BSA | Log-normal, centre 1.7 m2, spread 0.20 | 1.698 | 1.663 |
| Q2, V2, Q3, V3 | Constants 0.75, 5.32, 0.08, 5.37 | - | - |
| f_BSA | BSA / 1.73 | 0.981 | 0.962 |
| f_ddi | Constant 1.0 | 1.000 | 1.000 |
| Dose, g | 12 g/m2 times BSA | 20.37 | 19.96 |

Clearance varies about 3.7-fold between the 5th and 95th percentile (8.29 to 30.83 L/h). CL0, V1 and BSA are drawn independently, and the measured correlations between them are -0.007, 0.005 and -0.010. At any hour the effective clearance is CL0 times BSA/1.73 times K(t). BSA also scales the dose, so a large patient receives more drug and clears it faster. Peak concentration averages 683 umol/L and appears about 4 hours in, at the end of the infusion. By 24 hours the median concentration falls to 1.97 umol/L and by 72 hours to 0.105 umol/L.


## 6. The four branches

| Branch | Leucovorin label | Enzyme | Physics compared with A |
|---|---|---|---|
| A_standard | true | none | Reference |
| B_no_rescue | false | none | Identical to A, bit for bit |
| C_gluc_early | true | 24 h | Enzyme term from 24 h |
| D_gluc_late | true | 48 h | Enzyme term from 48 h |

Paired effects are computed as the branch minus A over the same 20,000 patients. The early enzyme lowers AUC by 43.2 umol*h/L on average (median 12.1) and lifts the lowest K by 0.0185. The kidney injury stage drops in 2,046 patients and rises in none. The late enzyme lowers AUC by 11.1 on average, and the stage drops in 147 patients, again with no rises. The 48-hour flag disappears in 1,061 patients after the early enzyme and in 1,883 after the late enzyme.

| Outcome | A | B | C | D |
|---|---|---|---|---|
| Delayed at 48 h | 11.08% | 11.08% | 5.78% | 1.67% |
| Delayed elimination (48 h or 72 h) | 25.86% | 25.86% | 23.82% | 23.24% |
| Kidney injury stage 1 | 20.24% | 20.24% | 11.76% | 20.77% |
| Stage 2 | 0.66% | 0.66% | 0.00% | 0.35% |
| Stage 3 | 0.21% | 0.21% | 0.00% | 0.00% |
| Median AUC, umol*h/L | 2,963 | 2,963 | 2,948 | 2,961 |
| Median lowest K | 0.817 | 0.817 | 0.823 | 0.817 |

The early enzyme does not win on the 72-hour flag. Delayed elimination is 23.82 percent in C and 23.24 percent in D. The 72-hour flag is read long after either dose. The passport gives a probable cause in the model structure that has no clinical support: after a dose at 48 hours the peripheral compartments have less time to refill the central one before hour 72. The enzyme matters most in the lowest clearance quartile, where delayed elimination is 87.3 percent in A, 15.7 percent in C and 0.4 percent in D, and it is close to nothing in the top quartile.


## 7. Outcome definitions

| Outcome | Rule in the data | Note |
|---|---|---|
| delayed_48h | C(48 h) > 1.0 umol/L | Read at the 15-minute grid point nearest 48 h |
| delayed_72h | C(72 h) >= 0.2 umol/L | Contains delayed_48h in all 80,000 rows |
| delayed_elimination | delayed_48h OR delayed_72h | Equal to delayed_72h in every row |
| aki_stage | K_nadir >= 0.75: 0; 0.50 to 0.75: 1; 0.33 to 0.50: 2; below 0.33: 3 | A model quantity. Creatinine is not simulated |
| renal_recovery_needed | aki_stage >= 1 | Duplicate of the stage flag |
| peak, peak_time | Maximum of C on the 15-minute grid | Identical across branches |
| auc | Trapezoid on the 15-minute grid, 0 to 336 h | Differs from an hourly recomputation by up to 3.56 percent |

The thresholds of 1.0 umol/L at 48 hours and 0.2 umol/L at 72 hours come from a 2025 study of delayed excretion (Frontiers in Pharmacology, doi 10.3389/fphar.2025.1662718), which also supplies the published share of 26.1 percent over 1,485 cycles used as a calibration target.


## 8. Schema, column by column

patients (20,000 rows, one per patient)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| CL0_L_h | float64 | L/h | Individual typical clearance before BSA scaling and kidney state | 3.719 to 75.48 |
| V1_L | float64 | L | Central volume of distribution | 3.102 to 95.58 |
| Q2_L_h | float64 | L/h | Flow to compartment 2 (constant) | 0.75 |
| V2_L | float64 | L | Volume of compartment 2 (constant) | 5.32 |
| Q3_L_h | float64 | L/h | Flow to compartment 3 (constant) | 0.08 |
| V3_L | float64 | L | Volume of compartment 3 (constant) | 5.37 |
| BSA_m2 | float64 | m2 | Body surface area | 0.7886 to 3.556 |
| f_BSA | float64 | - | BSA / 1.73, multiplies clearance | 0.4558 to 2.056 |
| f_ddi | float64 | - | Drug-interaction factor on clearance, 1.0 for every patient | 1 |
| dose_umol | float64 | umol | Total methotrexate dose | 2.082e+04 to 9.391e+04 |
| dose_g | float64 | g | Total dose, 12 g/m2 times BSA | 9.463 to 42.68 |

truth_events (80,000 rows, patient by branch)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| branch | string | - | A_standard, B_no_rescue, C_gluc_early or D_gluc_late | 4 values |
| delayed_elimination | bool | - | True if C(48 h) > 1.0 or C(72 h) >= 0.2 umol/L | 24.70% true over all branches |
| delayed_48h | bool | - | True if C(48 h) > 1.0 umol/L | 7.40% true |
| delayed_72h | bool | - | True if C(72 h) >= 0.2 umol/L | 24.70% true |
| peak_concentration_umol_L | float64 | umol/L | Maximum concentration on the 15-minute integration grid | 157 to 2347 |
| peak_time_h | float64 | h | Time of that maximum | 3.75 to 4 |
| K_min | float64 | - | Lowest value of the kidney state | 1e-06 to 0.94 |
| K_min_time_h | float64 | h | Time of K_min | 12.5 to 268.8 |
| auc_umol_h_L | float64 | umol*h/L | Trapezoid AUC over 0 to 336 h on the 15-minute grid | 614.3 to 1.849e+04 |

outcomes (80,000 rows, patient by branch)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| branch | string | - | Counterfactual branch | 4 values |
| delayed_elimination | bool | - | Same flag as in truth_events | 24.70% true |
| aki_stage | int32 | - | 0 none, 1, 2, 3 from the K_nadir cut-offs 0.75, 0.50, 0.33 | 0 to 3 |
| peak_concentration_umol_L | float64 | umol/L | Peak concentration | 157 to 2347 |
| auc_umol_h_L | float64 | umol*h/L | AUC over 0 to 336 h | 614.3 to 1.849e+04 |
| K_nadir | float64 | - | Lowest kidney function state | 1e-06 to 0.94 |
| renal_recovery_needed | bool | - | True when aki_stage >= 1 | 18.78% true |

interventions (80,000 rows, patient by branch)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| branch | string | - | Counterfactual branch | 4 values |
| leucovorin | bool | - | Leucovorin label: true in A, C, D and false in B. Carries no kinetic effect | true in A, C, D |
| glucarpidase | bool | - | True in branches C and D | true in C, D |
| glucarpidase_time_h | float64 | h | 24 in C, 48 in D, empty otherwise | 24, 48 or empty |
| hydration_level | float64 | - | Hydration protection level h, 0.53 everywhere | 0.53 |

observed_concentrations (480,000 rows, patient by branch by draw time)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| branch | string | - | Counterfactual branch | 4 values |
| time_h | float64 | h | Draw time: 24, 42, 48, 66, 72 or 96 h after the start of the infusion | 24 to 96 |
| concentration_umol_L | float64 | umol/L | Model concentration at that time, without assay noise | 0.00145 to 146.4 |

truth_trajectories (26,960,000 rows, patient by branch by hour)

| Column | Type | Unit | Meaning | Range |
|---|---|---|---|---|
| patient_id | int32 | - | Patient key | 0 to 19,999 |
| branch | string | - | Counterfactual branch | 4 values |
| time_h | float64 | h | Hourly grid 0, 1, ..., 336 (337 rows per episode) | 0 to 336 |
| A1_umol | float64 | umol | Drug amount in the central compartment | 0 to dose |
| A2_umol | float64 | umol | Drug amount in compartment 2 | >= 0 |
| A3_umol | float64 | umol | Drug amount in compartment 3 | >= 0 |
| K | float64 | - | Kidney function state, 1 = intact | 1e-6 to 1 |
| concentration_umol_L | float64 | umol/L | A1 / V1 | >= 0 |

parameter_audit (59 rows) holds the columns parameter, value, unit and source. literature_registry (50 rows) holds parameter and source. The value is empty for the two kidney rates, which the register does not list (see the defects below).


## 9. Distributions of the delivered data

Observed concentrations in branch A, umol/L:

| Hour | p5 | p25 | p50 | p75 | p95 | Mean |
|---|---|---|---|---|---|---|
| 24 | 0.3758 | 0.9611 | 1.97 | 4.335 | 15.59 | 4.396 |
| 42 | 0.06457 | 0.1623 | 0.3306 | 0.7353 | 2.969 | 0.8841 |
| 48 | 0.04582 | 0.1128 | 0.225 | 0.4838 | 1.892 | 0.599 |
| 66 | 0.0265 | 0.06299 | 0.1192 | 0.2357 | 0.7709 | 0.2775 |
| 72 | 0.02371 | 0.05596 | 0.1051 | 0.2054 | 0.6459 | 0.2351 |
| 96 | 0.01613 | 0.03777 | 0.07009 | 0.134 | 0.3908 | 0.1454 |

Median hourly concentration by branch, umol/L:

| Branch | 1 h | 4 h | 12 h | 24 h | 48 h | 72 h | 96 h | 168 h | 336 h |
|---|---|---|---|---|---|---|---|---|---|
| A | 384.3 | 633.3 | 9.711 | 1.97 | 0.225 | 0.1051 | 0.07009 | 0.02292 | 0.00178 |
| B | 384.3 | 633.3 | 9.711 | 1.97 | 0.225 | 0.1051 | 0.07009 | 0.02292 | 0.00178 |
| C | 384.3 | 633.3 | 9.711 | 0.4233 | 0.2065 | 0.1024 | 0.06863 | 0.02257 | 0.001763 |
| D | 384.3 | 633.3 | 9.711 | 1.97 | 0.04835 | 0.101 | 0.06967 | 0.02285 | 0.001778 |

Time until the concentration falls below 0.1 umol/L is 75 hours at the median in A and B, 25 hours in C and 48 hours in D. In A and B, 0.095 percent of episodes never get below 0.1 umol/L before hour 336.


## 10. Parameter register and evidence tiers

The parameter_audit table lists 59 constants and puts each in one of four tiers. The simulation reads 22 of the 59 rows. The other 37 are reference values that travel with the data and are marked as unused.

| Tier | Meaning | Count |
|---|---|---|
| VERIFIED | Value found in a text captured during the audit | 6 |
| ESTIMATE_SOURCED | Attributed to a source in the register, but the value was not found or the source was not re-read | 33 |
| DERIVED | Tuned or computed from other settings | 4 |
| DESIGN | A modelling choice with no external source | 16 |

Most constants are therefore model settings. The six VERIFIED values are the two delayed-elimination thresholds, the published delayed-elimination share of 0.261, the 24-hour toxicity threshold of 75 umol/L (not applied as a label), the published any-stage kidney injury share of 0.21 and the 500 mg/m2 lower bound of high dose. Typical clearance (16 L/h) and the clearance spread (0.40) are tuned so that delayed elimination lands near 26.1 percent, and the kidney IC50 of 10 umol/L is tuned with the kidney rates.


## 11. Validation

Forty-nine checks ran against the delivered tables: 42 passed, none failed, and 7 are findings reported as found. They cover structure, physical ranges, label consistency, the counterfactual layout, calibration anchors and the trajectory file. The script writes every count from the result table, and nothing was typed by hand.

| Group | Pass | Fail | Reported as found |
|---|---|---|---|
| Structure and keys | 11 | 0 | 0 |
| Physical ranges | 9 | 0 | 0 |
| Label consistency | 8 | 0 | 0 |
| Counterfactual structure | 5 | 0 | 5 |
| Trajectories (full file) | 9 | 0 | 0 |
| Calibration anchors | - | - | 2 |
| Total | 42 | 0 | 7 |

| Quantity | Target | Delivered | Relative gap | 95% interval of delivered |
|---|---|---|---|---|
| Delayed elimination, A | 0.2610 | 0.2586 | -0.92% | 0.2526 to 0.2647 |
| Any kidney injury, A | 0.2100 | 0.2112 | +0.55% | 0.2055 to 0.2169 |

Both targets lie inside the 95 percent interval of the delivered share. The match comes from tuning and does not claim that the model fits patient data. The trajectory checks ran on the full 620 MB file at build time, and the script repeats them whenever that file is present: 26,960,000 rows, 80,000 episodes, every episode 337 rows on the exact hourly grid, no missing values, no negative amounts, K inside (0, 1].

Reproducibility: two independent runs with seed 42 and 200 patients on the graphics card produced byte-identical files in all eight tables, and the full build took 66.5 seconds. The delivered trajectory file has SHA-256 55e106f4112845205b48a5a39031a726966950a5dc4b5cbc0e518e706432ffc3. Equality between a graphics-card run and a processor-only run was not tested.

Reference environment: Python 3.13, pandas 3.0, numpy 2.4, scikit-learn 1.9.1, pyarrow 24.0. Rerun with pip install pandas numpy pyarrow scikit-learn, then python benchmark_script.py path/to/tables benchmark_results.parquet. The tables take about two minutes, the trajectory file a few more.


## 12. Benchmark and how to read it

The task is to predict delayed elimination in branch A. The split is stratified 70/30 with seed 20261225, and AUC is measured on the held-out part. Logistic regression uses standardised inputs. Gradient boosting is scikit-learn HistGradientBoosting with default settings. C24, C42 and C48 enter as the log10 of the observed concentration.

| Features | Logistic AUC | Boosting AUC |
|---|---|---|
| BSA and dose only | 0.6223 | 0.6130 |
| BSA, dose, CL0, V1 | 0.9991 | 0.9998 |
| observed C24 only | 0.9910 | 0.9907 |
| observed C24 + C42 | 0.9977 | 0.9996 |
| observed C24 + C42 + C48 | 0.9989 | 0.9998 |
| BSA, dose, CL0, V1 + C24 | 0.9999 | 0.9999 |

These scores do not measure performance on patients. The label is a threshold on a concentration, and that concentration is a function of CL0, V1, BSA, dose and the kidney state. A model that sees those parameters recovers the label almost exactly. With BSA and dose alone the AUC is 0.62. A published model on 1,485 real cycles reached 0.842, and another on 1,729 patients reached 0.897. The model world has no assay noise, no missing covariates and no unmeasured causes, which makes the task far easier. Use the benchmark to debug pipelines and do not quote the scores as performance.

The second benchmark shows why counterfactual labels exist. A clinic gives the early enzyme (branch C) only to patients whose observed C24 is in the top 5 percent, 1,000 patients, and standard care to the others. The naive gap in delayed rate between the groups is +0.7754, treated minus untreated. For the same treated patients the paired truth, branch C minus branch A, is -0.0050. The naive gap is large and positive because the treated group was picked for a high concentration. The stored truth is close to zero, since most of those patients are delayed under either branch. A method that works from observed data has to land near the second number.


## 13. Findings and limits

The checks exposed three properties of the data, and they are part of what you buy.

- Branch A equals branch B. The leucovorin flag sits in the intervention table, yet no equation reads it. Hydration protection is 0.53 in every branch. Branches A and B solve identical equations from an identical start, and every number in outcomes, events and observed concentrations agrees exactly. A leucovorin effect estimated from A against B is zero by construction, and this cohort cannot answer that question. Use branch A as the control and branch C or D as the treatment.
- The rescue shows in the rescue hour. The integrator takes a fixed 15-minute step, and in the step that ends at the rescue time the last stage is evaluated exactly at that time, when the enzyme term is already on. The observed concentration at 24 h in branch C and at 48 h in branch D has a median of 21.5 percent of the branch A value (0.423 against 1.970 in C, 0.048 against 0.225 in D). Before the rescue hour the concentrations equal those of branch A, checked for D. Branch C has no draw before 24 h. Use only concentrations before the rescue hour, or branch A values, as features. The 48-hour flag in branch D is 1.67 percent against 11.08 percent in A.
- The enzyme goes to every patient in C and D. Glucarpidase is given at hour 24 or 48 to every patient, whatever the concentration at that moment. A comment in the engine source mentions a concentration threshold, but the code contains no such test. In clinical practice the enzyme goes to patients with a high level, so branches C and D describe a policy of treating everyone, and part of their advantage over A comes from patients who were already clearing the drug.

Scope limits of the model:

- One regimen only, 12 g/m2 over 4 hours. There are no other doses, no 24-hour infusions and no repeated courses.
- No age, sex, weight, creatinine, albumin, urine pH or co-medications. The kidney is one number K, and the covariates are body surface area, clearance and central volume.
- No toxicity beyond the kidney. Liver, marrow and mucosa effects are absent. A risk threshold of 75 umol/L at 24 hours is reached by 0.27 percent of patients and is not stored as a label.
- No assay noise. Observed concentrations equal the model values at the draw times, with no values below a detection limit.
- Peak concentration is the same in all four branches (mean 683 umol/L), because every rescue acts after the peak, so peak cannot separate the branches.
- Stage labels follow K, so they are a model quantity and not a KDIGO creatinine reading.
- No comparison with patient-level data. The only external numbers used are two published shares. There is no sensitivity analysis of the outcome shares to the tuned constants, and no test of the numerical method against an exact solution beyond one degenerate limit.

The validation report also lists the defects found during the audit and their status. Open in the data and disclosed: leucovorin is a label only, the rescue term enters the last Runge-Kutta stage of the rescue step, observed concentrations equal the exact model concentration, creatinine is not simulated, and the enzyme is given to every patient in C and D. Fixed in the documentation: the parameter register held no values for the two kidney rates, so the run used the defaults 0.030 and 0.005 per hour and the documentation now records them; earlier text misdescribed the body surface area draw, the interaction factor and the trajectory column names; a unit and a default patient count in the register were corrected. Peak and AUC in the events table come from the 15-minute grid and differ from an hourly recomputation by up to 3.55 percent and 3.56 percent.


## 14. Comparison with the literature

One rule, applied by code to the relative gap, produces every verdict: Match within 5 percent, In line within 15 percent, Close within 30 percent, Lower more than 30 percent below, Off more than 30 percent above.

| Quantity | Model | Literature | Verdict | Note |
|---|---|---|---|---|
| Delayed elimination share, branch A | 0.2586 | 0.261 | Match | Frontiers 2025, 1,485 cycles. Tuned, so the match is by construction |
| Any-stage kidney injury share, branch A | 0.2112 | 0.21 | Match | Clin Pharmacokinet 2026, 80 adults on 1.5 to 8 g/m2. Tuned |
| Typical clearance, median CL0 (L/h) | 16.03 | 11.8 | Off | Adult lymphoma study; different population and 4 h infusion at several doses. The model median is higher |
| Central volume, median V1 (L) | 17.99 | 42.2 | Lower | Adult lymphoma study. The model volume is far smaller than the adult estimate |
| Best published AUC for predicting delay (real data) | 0.9998 | 0.842 | Close | Frontiers 2025 XGBoost, internal validation. Model data are deterministic, so the AUC is not comparable |

The passport lists eleven publications, each checked against the Crossref registry for title, journal and year on 26 December 2026. They include the 2025 Frontiers in Pharmacology study of risk factors for delayed excretion in children, the 2026 Clinical Pharmacokinetics cystatin C model for adult lymphoma, a 2025 Kidney360 paper on preventing and treating kidney injury from high-dose methotrexate and a pooled analysis of glucarpidase treatment in 86 pediatric, adolescent and young adult patients (Pediatric Blood and Cancer, 2023). Other values in the register cite a leucovorin label, two registered trial protocols, a review of crystal nephropathy and a drug monograph. Those texts were not re-read during the audit, so the matching rows sit in the ESTIMATE_SOURCED tier.


## 15. Quick start

```
import pandas as pd
pat = pd.read_parquet("patients.parquet")
out = pd.read_parquet("outcomes.parquet")
obs = pd.read_parquet("observed_concentrations.parquet")

# paired effect of early enzyme (C) versus standard care (A)
w = out.pivot(index="patient_id", columns="branch", values="auc_umol_h_L")
print((w["C_gluc_early"] - w["A_standard"]).describe())

# features a clinic would have: concentrations at 24 h and 42 h in branch A
a = obs[obs.branch == "A_standard"].pivot(index="patient_id", columns="time_h", values="concentration_umol_L")
print(a[[24.0, 42.0]].describe())
```

The passport also carries five worked DuckDB queries that read the Parquet files in place: the delayed share by branch, the paired AUC change between early enzyme and standard care, the patients rescued by the late enzyme, one hourly curve, and the concentration at 24 hours against the delayed flag.


## 16. What the data are good for

- Tests of causal inference methods. The true effect for each patient is stored, so an estimator that sees one branch per patient can be scored against the paired answer. In the benchmark a naive comparison lands at +77.5 points while the true effect is -0.5.
- Prediction pipelines for delayed elimination. Features from the first draw times give a stable target, which helps to debug feature code, validation splits and calibration plots before real data arrive.
- Teaching pharmacokinetics. Hourly trajectories show three-compartment curves, the spread caused by clearance and the kidney feedback loop.
- Trajectory modelling. 80,000 curves of 337 hourly points are enough to train and test sequence models or functional regressions, and the generating equations are known.
- Pipeline and schema tests. Eight linked tables with consistent keys, from 59 rows to 27 million, put joins, streaming reads and storage formats under load.


## 17. Price and licence

- One-time price: US $290 for one licence, one organisation, internal use, paid once. There is no subscription and nothing expires or renews.
- The pricing methodology PDF next to the passport shows how the price was set. It lists the neighbouring offers checked on 26 December 2026 and the free alternatives, and it says what the product does not do.
- The dataset is sold without a generator. The package holds the delivered edition 1.0 with seed 20261225.
- The package contains no patient records. Every value comes from equations and random draws with a fixed seed.


## 18. Free sample

The free sample holds the first 200 patients of the full cohort (keys 0 to 199) and their standard-care branch A only. The values are identical to those of the same patients in the full cohort, so code that runs on the sample runs on the full data unchanged. Branches B, C and D are not in the sample, so the paired counterfactual structure is not represented and the effect of the enzyme cannot be estimated from it. The first 200 keys are not a random draw, which does no harm, since keys carry no meaning and patients are drawn independently.

| Table | Rows in the sample | Rows in the full dataset |
|---|---|---|
| sample_patients.parquet | 200 | 20,000 |
| sample_truth_events.parquet | 200 | 80,000 |
| sample_outcomes.parquet | 200 | 80,000 |
| sample_interventions.parquet | 200 | 80,000 |
| sample_observed_concentrations.parquet | 1,200 | 480,000 |
| sample_truth_trajectories.parquet | 67,400 | 26,960,000 |
| sample_parameter_audit.parquet | 59 | 59 |
| sample_literature_registry.parquet | 50 | 50 |

| Property | Sample |
|---|---|
| Patients | 200 (ids 0 to 199), branch A_standard only |
| Delayed elimination | 51 of 200 (25.5 percent; the full cohort has 25.9 percent) |
| Kidney injury stages | stage 0: 161, stage 1: 38, stage 2: 0, stage 3: 1 (19.5 percent any stage) |
| Hourly trajectory | 337 points per patient, 67,400 rows |
| Draw times | 24, 42, 48, 66, 72, 96 h |
| Files | 14: eight Parquet tables, dosing_protocols.csv, outcome_grades.csv, sampling_schedules.csv, about_parquet_format.txt, manifest.json with SHA-256 hashes and the English sample passport |

The sample also carries three small reference tables: four dosing protocols, nine outcome grade rules and four sampling schedules. Use the sample to check parsing, joins and units and to see the shape of the hourly curves. With 200 patients the shares carry an error of several percentage points, and 51 delayed patients are too few for judging model quality. The benchmark script and the validation report are part of the full package.


## Status

All data here is synthetic and comes from a mathematical model. It is not derived from real patient records.

## License

Sample and documentation: CC BY-NC 4.0. The full dataset is sold under a single-organisation internal-use licence at the product page.
