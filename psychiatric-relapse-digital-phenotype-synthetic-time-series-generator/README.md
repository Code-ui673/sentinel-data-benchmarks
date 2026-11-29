# Psychiatric Relapse Digital Phenotype Trajectories: Synthetic Time Series + Generator: free sample

**This folder holds only the free sample (200 of 5,000 episodes), the shipped benchmark script with its published results, and a notebook that checks the sample.** The full package (dataset, generator, manual) is sold at https://sentineldata.com.ua/dataset/psychiatric-relapse-digital-phenotype-synthetic-time-series-generator?utm_source=github&utm_medium=readme&utm_campaign=psychiatric-relapse-digital-phenotype-synthetic-time-series-generator

**DOI (Zenodo record with documentation):** https://doi.org/10.5281/zenodo.24627361

**Status: MODEL-GENERATED / SYNTHETIC.** Not patient data, not clinical evidence.

| Folder | What is in it |
|---|---|
| `sample/` | The 200-episode sample exactly as shipped on the product page (8 files) |
| `validation/` | `benchmark_script.py` unmodified, the published five-fold results, the validation report, requirements |
| `notebook/` | `validate_sample.ipynb`, executed: structure and equation checks on the sample and a run of the shipped benchmark script on it |

`benchmark_script.py` runs on this sample as it is: `python validation/benchmark_script.py --dataset sample --output results.csv`. With 40 test episodes per fold the scores move a lot, so only the published full-release figures should be quoted. The case windows of the benchmark use the hidden event day, so every score from it is a retrospective diagnostic.

5,000 synthetic schizophrenia-spectrum episodes, each observed for 180 consecutive days, and the Python generator that built them, sold as one package. Every day carries five aggregated digital-behaviour proxies (sleep, activity, mobility, screen use, communication) and a synthetic anomaly flag. Half of the episodes contain a hidden relapse event with a ramp of latent change before it, half are controls. The hidden event day, the latent intensity and the 28-day future-event label sit in their own tables, so you can test whether a feature pipeline has touched the answer. If 5,000 episodes are not enough, the generator builds as many as you want from a seed you choose. The package contains no patient records.


## In plain words

Passive sensing studies in schizophrenia-spectrum relapse research record a phone or a wearable every day and turn the stream into a few behaviour proxies: how much the person slept, how active they were, how far they moved, how much they used the screen and how often they communicated. The question is whether a drift in those proxies shows up before a relapse. This package builds a controlled synthetic version of that setting, where the answer is known and kept in a separate file.

Each of the 5,000 episodes is either a relapse case or a control, in exactly equal numbers. For a case, a hidden event day R is drawn uniformly from days 90 to 150. A latent intensity then rises linearly from 0 to 1 over the 28 days before R. For a control the intensity is zero for all 180 days. Five continuous proxies are standard normal noise plus a small shift that grows with the intensity, and a binary anomaly flag becomes more likely as the intensity rises. The latent intensity, the event day and the 28-day label are written to separate tables.

The generator ships next to the data. It is plain Python source that runs locally with numpy, pandas and scikit-learn. A different seed or a different even episode count gives a new library of the same design. No subscription, metered API or remote service is involved.

Please keep the scope in mind. The coefficients are engineering assumptions, not measured effect sizes. The 50 to 50 mix of cases and controls is an evaluation device, not a prevalence. Nothing in the package has been validated against real patients.


## 1. Overview

| Parameter | Value |
|---|---|
| Product | Dataset and generator in one package, one-time purchase |
| Edition | 1.1, 4 November 2026 |
| Condition context | Schizophrenia-spectrum relapse research, synthetic scenarios only |
| Episodes | 5,000: 2,500 relapse-case scenarios and 2,500 control scenarios |
| Follow-up | 180 consecutive days per episode, days 0 to 179 |
| Daily records | 900,000 observed days, no missing values |
| Features | Five standardized proxies (sleep, activity, mobility, screen, communication) plus a binary anomaly flag |
| Tables | 5 linked CSV tables joined on patient_id and day |
| Truth | Hidden daily latent intensity and the event day of each case, in separate files |
| Label | relapse_within_28d, a synthetic future-event label with a 28-day horizon |
| Benchmark | Five-fold logistic regression, mean ROC AUC 0.8111176 (folds 0.789424 to 0.831256), event-aligned and retrospective |
| Negative control | ROC AUC 0.4392 with signal and anomaly enrichment switched off (separate 400-episode run) |
| Seed | Release seed 130013 |
| Software | Python 3.13, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0 (versions named in the benchmark script) |
| Format | CSV, UTF-8, comma-separated, header row; optional Parquet output needs pyarrow |
| Origin | Fully synthetic, no real patient records |


## 2. What the package contains

One purchase covers the delivered dataset and the generator that built it. The dataset is ready to use as supplied. The generator is for the day you want to reproduce the release or build another library of the same design.

| Component | Content |
|---|---|
| Dataset | The five CSV tables of the release: patients, observed_daily, labels_daily, truth_daily, truth_relapse |
| Generator | reference_generator.py, requirements.txt, config.json (fixed release scale and seed record), validation_summary.json (output metadata and table hashes), generator.sha256 (integrity fingerprint of the engine source) and a user manual |
| Validation kit | benchmark_script.py, its raw per-fold results in benchmark_results.csv and the validation report |
| Documents | Product passport, validation report, pricing methodology and the user manual |
| Free sample | 200 episodes copied from the release, available before purchase |


## 3. The five tables

| Table | Rows | Role |
|---|---|---|
| patients.csv | 5,000 | Episode index and scenario class |
| observed_daily.csv | 900,000 | Five daily proxies and the anomaly flag; the only training input |
| labels_daily.csv | 900,000 | Future-event label with a 28-day horizon; the classification target |
| truth_daily.csv | 900,000 | Hidden latent change intensity; ground truth, not a model input |
| truth_relapse.csv | 2,500 | Event day of each case episode; ground truth, not a model input |

The separation contract is part of the product. observed_daily.csv carries only observable proxies. labels_daily.csv carries the classification target. truth_daily.csv and truth_relapse.csv are ground-truth tables and must stay outside model inputs. The daily tables hold 900,000 unique (patient_id, day) keys each, and event rows exist only for the 2,500 case episodes. The patient_id is an artificial identifier.


## 4. Data dictionary

| Table | Column | Type | Meaning |
|---|---|---|---|
| patients | patient_id | string | Synthetic episode key |
| patients | scenario_class | category | relapse_case or control; a scenario assignment, not a prevalence |
| observed_daily | patient_id | string | Synthetic episode key |
| observed_daily | day | integer | Elapsed day, 0 to 179 |
| observed_daily | sleep_anomaly_z | float | Sleep-behaviour proxy |
| observed_daily | activity_anomaly_z | float | Activity proxy |
| observed_daily | mobility_anomaly_z | float | Movement proxy without route coordinates |
| observed_daily | screen_anomaly_z | float | Screen-use proxy |
| observed_daily | communication_anomaly_z | float | Communication-frequency proxy, no content |
| observed_daily | anomaly_flag | integer | Bernoulli flag of a modelled anomalous day |
| labels_daily | patient_id | string | Synthetic episode key |
| labels_daily | day | integer | Day 0 to 179 |
| labels_daily | relapse_within_28d | integer | Future-event label; never an input feature |
| truth_daily | patient_id | string | Synthetic episode key |
| truth_daily | day | integer | Day 0 to 179 |
| truth_daily | latent_change_intensity | float | Model state clipped to 0 to 1 |
| truth_relapse | patient_id | string | Case-only episode key |
| truth_relapse | relapse_day | integer | Hidden event day, 90 to 150 |

The five continuous fields are in standardized synthetic units. Day indices and flags are stored as integers. The table names are the same in the full delivery and in the sample.


## 5. The generative model

Each episode is assigned at random to a balanced case or control scenario. For a case, the event day R is drawn uniformly from the integers 90 to 150, which keeps the whole 28-day window inside the 180-day episode. The time index t runs from 0 to 179. The latent intensity of a case is a clipped linear ramp, and a control has intensity zero throughout:

```
I(t) = clip( 1 - (R - t) / 28 , 0 , 1 )          control: I(t) = 0
p(t)  = clip( 0.08 * (1 + (2.12 - 1) * I(t)) , 0 , 1 )
X_k(t) = N(0,1) + 0.50 * d_k * I(t)            d = (-1, -1, -1, +1, -1)
```

The anomaly flag is a Bernoulli draw with probability p(t). Each of the five continuous channels is standard normal noise with independent draws per channel and day, plus a signed shift proportional to the same intensity. The five channels share one latent driver, and their day-to-day innovations are independent. The reference generator uses closed-form daily expressions. No continuous ODE integrator is involved.

| Symbol | Value | Status |
|---|---|---|
| Number of episodes | 5,000 | Design |
| Follow-up | 180 days | Design |
| Anomaly probability at zero intensity | 0.08 | Design |
| Anomaly multiplier | 2.12 | Published contextual anchor |
| Feature signal strength | 0.50 | Design |
| Feature shift vector | (-1, -1, -1, +1, -1) | Design |
| Event placement | days 90 to 150 | Design |
| Label look-ahead | 28 days | Research horizon |

The daily label is 1 for a case episode only when the event lies strictly ahead and no more than 28 days away. Every case therefore has exactly 28 positive days. Controls have none. The label is a scheduled synthetic event and not an observed clinical outcome.


## 6. The generator

The generator is the executable Python code that built the entire release. You give it an even number of episodes, a seed, a format and an output directory. The engine assigns scenario classes, draws the hidden event days, simulates the observable proxies and writes labels and truth to separate tables. It refuses an odd episode count and checks for missing values and for truth columns in the observed output before a build is accepted.

| Option | Example | Effect |
|---|---|---|
| --n | 5000 | Even size of the balanced episode library |
| --seed | 130013 | Random-number reproducibility |
| --format | csv | Serialization format of the outputs |
| --out | release | Directory of the five outputs |

These commands are the examples from the passport. The first rebuilds the release scale with the release seed, the second makes a small test library. Both write five CSV tables and validation_summary.json.

```
python reference_generator.py --n 5000 --seed 130013 --format csv --out release
python reference_generator.py --n 200 --seed 130013 --format csv --out local_test
```

Row counts should equal n times 180 for every daily table and n divided by 2 for truth_relapse. The validation summary records the table hashes, the package versions and the internal one-split score. Changing the seed is an ordinary reproducible experiment. Changing the mathematical model or its constants creates a different model release that needs a full re-validation. The generator supports CSV and an optional Parquet path. Parquet needs a compatible pyarrow, and file extensions are never silently substituted.


## 7. Integrity checks

Technical validation was run on the production CSV files. The full observed table has an anomaly-flag mean of 0.098386667. That number is a simulation outcome, not an epidemiological rate.

| Check | Result | Criterion |
|---|---|---|
| Rows in patients and in each daily table | 5,000 and 900,000 | Exact expected shape |
| Case-only event rows | 2,500 | One per case |
| Missing values | 0 | None accepted |
| Share of case episodes | 0.5000 | Exactly 50 to 50 by construction |
| Truth-only columns in the observed file | 0 | Observed and truth separated |

SHA-256 file manifests accompany the release for byte-level checking. The exact generator source and the data edition should be kept together. If the model constants or the numerical code change, a new release needs the full quality and benchmark suite again.


## 8. The benchmark

The benchmark is a logistic regression from scikit-learn. Its inputs are seven-day means of six observed fields: the five continuous proxies and the anomaly flag. The folds come from a stratified five-fold split at the episode level, so no episode appears on both sides of a split. For a case episode the seven-day window ends 14 days before the hidden event day. For a control the window ends on day 120. Each fold fits on 4,000 episodes and scores 1,000 held-out episodes. The random seed is 130013. The target of the benchmark is membership of the case or control scenario.

| Fold | Train | Test | ROC AUC |
|---|---|---|---|
| 1 | 4,000 | 1,000 | 0.828180 |
| 2 | 4,000 | 1,000 | 0.810444 |
| 3 | 4,000 | 1,000 | 0.831256 |
| 4 | 4,000 | 1,000 | 0.789424 |
| 5 | 4,000 | 1,000 | 0.796284 |
| Mean |  |  | 0.8111176 |

All five raw fold values are delivered in benchmark_results.csv, together with the two published comparator values stored in each row. The numbers were recomputed from the full released data and no model coefficient was changed after they were inspected. The earlier standardized zero-signal run, with the continuous shift and the anomaly enrichment switched off, gave ROC AUC 0.4392. That value belongs to a separate 400-episode diagnostic run and not to the five-fold estimate. The reference tests found no truth columns in observed_daily.csv.


## 9. How to read the benchmark

- Retrospective, not prospective. The case windows are placed using the hidden event day, which a deployed system does not have. The AUC is a retrospective diagnostic score of a synthetic signal. It says nothing about an early-warning system and nothing about screening, sensitivity or specificity in a clinic.
- A different target from the label. The benchmark separates the two scenario classes. It does not score the daily relapse_within_28d label. If you want to work on the label itself, you build the windows and the evaluation yourself, and you need prediction times that are chosen without knowing the future.
- Published comparators are context only. Murthy (2026) reported pooled ROC AUC 0.720 for behavioral passive-sensor models and 0.806 for multimodal approaches in a published meta-analysis. The cohorts, outcome definitions and pipelines of those studies differ from this synthetic benchmark. A higher internal synthetic score is not evidence of better clinical prediction.
- What the literature supports. Barnett and colleagues (2018) described short-horizon anomaly enrichment and Cohen and colleagues (2023) reported elevated anomaly counts in the month before relapse. These papers motivate the general temporal structure. They do not validate the engineered signs, the noise distribution or the event-selected seven-day windows.
- Run on the free sample. The benchmark script runs on the free sample as it is. On the 200 sample episodes it gave fold AUC values of 0.7475, 0.8700, 0.8075, 0.7100 and 0.8525, mean 0.7975, with 160 training and 40 test episodes per fold. This is a smoke test. The sample is part of the release, so it is not independent confirmation of the published figure, and 40 test episodes per fold make the folds noisy.


## 10. Assumptions

These values are implementation decisions. They set the shape and the difficulty of the simulated data and are not measured clinical constants.

| Assumption | Value | Purpose |
|---|---|---|
| population_size | 5000 | Scenario-library size; an engineering choice, not a prevalence |
| episode_days | 180 | Fixed observation window |
| case_fraction | 0.5 | Balanced benchmark design, explicitly not an epidemiological prevalence |
| baseline_anomaly_probability | 0.08 | Difficulty-control constant |
| signal_strength | 0.50 | Calibration constant that keeps a detectable pre-event change; not a clinical effect size |
| relapse_day_placement | 90 to 150 | Keeps the 28-day pre-event window inside a 180-day episode |
| warning_window | 28 | Upper edge of the source-supported one to four week early-warning interval; not a claim that every relapse is predictable |
| feature_shift_signs | -1, -1, -1, +1, -1 | Synthetic directional pattern; no clinical directionality claim |
| relapse_anomaly_multiplier | 2.12 | Source-backed month-before-relapse anomaly ratio used as a calibration anchor |
| benchmark_window | 7 | Aggregation window for the benchmark |
| benchmark_case_offset | 14 | Engineering placement that avoids label-edge leakage |
| control_benchmark_day | 120 | Interior control window |
| benchmark_test_fraction | 0.25 | Hold-out fraction of the internal one-split score |
| smoke_test_n | 600 | Reference smoke-test size for this build |


## 11. What you can build

- Moving-average, lagged-window and anomaly-summary methods on daily records, with standardized channels.
- Leakage tests. You can check a pipeline against the separate truth files and against the retrospective event-alignment caveat.
- Generative-model experiments. Run the generator with a changed signal strength, watch where classification degrades and test the zero-signal limit locally.
- Schema and ETL development: joins on a composite key, deterministic samples, chunked CSV reading and large-scale episode and day indexing.
- Teaching material on temporal outcome leakage and on validation machinery for longitudinal labelled data.


## 12. What this package does not do

- The mix of cases and controls is fixed at 50 to 50. Population relapse rates cannot be estimated from it.
- The five proxies are Gaussian noise plus an imposed common directional shift. The coefficients are engineering assumptions.
- The anomaly flag is a separate Bernoulli process. It is a teaching channel and not a clinical detector.
- Medication, diagnosis automation, care setting, comorbidity and real participant variability are not represented.
- The data contain no gaps from device outages. The 180-day completeness is deliberately artificial, so a real-world pipeline must handle missing observations separately.
- The generator does not reproduce individual real patients, drug effects or a physiological process model.
- Message contents, recordings, exact movement paths and contact identities are excluded.
- External validation against an independent real clinical cohort has not been performed. Synthetic AUC is not a clinical operating characteristic. Nothing here may be described as a measurement of real patients or as a decision rule for individual care.


## 13. Scientific background

- Fang and Chen (2026). Systematic review on horizon and sensing domains. BMC Psychiatry. DOI 10.1186/s12888-026-08157-z.
- Murthy (2026). Pooled AUC of passive-sensing models, the published comparators. Asian Journal of Psychiatry. DOI 10.1016/j.ajp.2026.105153.
- Barnett et al. (2018). Short-horizon anomaly finding before relapse. Neuropsychopharmacology. DOI 10.1038/s41386-018-0030-z.
- Cohen et al. (2023). Month-before-event enrichment, the source of the 2.12 anchor. Schizophrenia. DOI 10.1038/s41537-023-00332-5.
- Ben-Zeev et al. (2017). Monitoring platform and passive modalities. Psychiatric Rehabilitation Journal. DOI 10.1037/prj0000243.

The literature supports daily sensing proxies as research objects. It does not establish the five directional coefficients used by this generator. The passport lists 11 source-anchored audit fields next to these five publications.


## 14. Price and delivery

- One-time price: US $200 for the dataset and the generator together. There is no subscription and nothing expires or renews.
- The pricing methodology PDF next to the passport sets out how the price was reached and what else is on the market.
- The purchase covers this delivered edition and the included reference generator, subject to the distributor's licensing terms. Further research, new models, service support and custom extractions are not part of the price.
- The package contains no patient records. The label is a synthetic target and not a recorded outcome.


## Free sample

The free sample holds 200 episodes copied from the final release without resampling and without any new generation: 100 relapse-case episodes and 100 control episodes, chosen deterministically from the patient index. The episode identifiers run from PSY000000 to PSY000202. Every sampled episode keeps all 180 days in every table, and the ground truth is kept for the sampled cases only.

| Table | Rows in the sample | Rows in the full dataset |
|---|---|---|
| patients.csv | 200 | 5,000 |
| observed_daily.csv | 36,000 | 900,000 |
| labels_daily.csv | 36,000 | 900,000 |
| truth_daily.csv | 36,000 | 900,000 |
| truth_relapse.csv | 100 | 2,500 |

| Property | Sample |
|---|---|
| Scenario classes | 100 relapse_case, 100 control |
| Daily rows per episode | 180 in every table, days 0 to 179 |
| Positive label days | 2,800 of 36,000 (7.8 percent); every case has exactly 28 positive days |
| Event days in the sample | 92 to 150, mean 117.0 |
| Anomaly-flag mean | 0.0971 (full release 0.0984) |
| Missing values | 0 |
| Duplicate patient and day keys | 0 |
| Files | 8: the five CSV tables, CSV_README.txt, manifest.json with SHA-256 hashes of the tables, and the English sample passport |

Use the sample to check parsing, joins and the separation of observed values from truth, and to run benchmark_script.py once end to end (see validation/README.txt). The sample and the full release share their records, so a score on the sample is not independent corroboration of the published five-fold result.

## License

The sample and the code in this folder are released under CC BY-NC 4.0. The full package is licensed separately on the product page.

## Citation

Code Sentinel Data, Chekerskyi, M. (2026). Psychiatric Relapse Digital Phenotype Trajectories: Synthetic Time Series + Generator, Free Sample. Zenodo. https://doi.org/10.5281/zenodo.24627361

## Links

- Product page: https://sentineldata.com.ua/dataset/psychiatric-relapse-digital-phenotype-synthetic-time-series-generator?utm_source=github&utm_medium=readme&utm_campaign=psychiatric-relapse-digital-phenotype-synthetic-time-series-generator
- Zenodo: https://doi.org/10.5281/zenodo.24627361
