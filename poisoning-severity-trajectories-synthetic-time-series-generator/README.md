# Poisoning Severity Trajectories: Synthetic Time Series + Generator: free sample

**This folder holds only the free sample (300 of 20,000 episodes), the shipped benchmark script and a notebook that checks the sample.** The full package (dataset, generator, tests, benchmark, manuals) is sold at https://sentineldata.com.ua/dataset/poisoning-severity-trajectories-synthetic-time-series-generator?utm_source=github&utm_medium=readme&utm_campaign=poisoning-severity-trajectories-synthetic-time-series-generator

**DOI (Zenodo record with documentation):** https://doi.org/10.5281/zenodo.24624435

**Status: MODEL-GENERATED / SYNTHETIC.** Not patient data, not clinical evidence.

| Folder | What is in it |
|---|---|
| `sample/` | The 300-episode sample exactly as shipped on the product page (13 files) |
| `validation/` | `benchmark_script.py` unmodified, the published results, the validation report, requirements |
| `notebook/` | `validate_sample.ipynb`, executed: structure and equation checks on the sample and a smoke test of the baseline |

`benchmark_script.py` imports `reference_generator` from the GENERATOR folder of the full package and reads the full 20,000-episode release, so it does not run on this sample. The notebook re-implements the baseline from its description. With about 75 test episodes the smoke-test scores move a lot from draw to draw, so only the published full-release figures should be quoted.

20,000 synthetic hospital-observation episodes and the generator that built them, sold as one package. Each episode follows a single severity course over 24 hours and is recorded at 13 time points through six noisy channels. The true severity at every time point is stored in its own file, next to a separate outcome label. A method can be checked against the answer key episode by episode. If 20,000 episodes are too few, the generator builds as many as you want from a seed you choose. The package contains no patient records.


## In plain words

A hospital chart records a handful of vital signs and bedside scores over time, and a clinician reads the trend. This package reproduces that situation with numbers instead of patients. Every episode starts at a severity grade from 0 to 3 and then moves in one of three ways during the day: it improves, it stays level or it gets worse. Six channels watch that one hidden severity: respiration, oxygenation, systolic pressure, pulse, consciousness and temperature. Each channel adds its own random noise and is rounded to a whole grade on the same 0 to 3 scale.

The hidden severity is kept. It sits in truth.csv with the same episode keys and the same 13 time points as the observations, so you can put an estimate next to the real value for every row. A separate table holds one outcome label per episode, adverse_course. The label comes from a written rule on the hidden trajectory, with 8 percent of labels flipped at random. About 42.7 percent of the 20,000 labels are positive (8,543 episodes, counted from the supplied benchmark predictions).

The generator ships next to the data. One command rebuilds the delivered release byte for byte, and another builds a fresh population of any size. The same seed always gives the same files.

The title borrows its vocabulary from the Poisoning Severity Score (PSS) and from the six observation domains of the National Early Warning Score 2 (NEWS2). This edition models no substance, no exposure, no treatment and no demographics. It is a compact, transparent test environment for time-series methods and for the software around them.


## 1. Overview

| Parameter | Value |
|---|---|
| Product | Dataset and generator in one package, one-time purchase |
| Episodes | 20,000 synthetic hospital-observation episodes |
| Time grid | 13 time points per episode, hours 0 to 24 in steps of 2 |
| Channels | Six noisy observation channels on a common ordinal 0 to 3 scale: respiration, oxygenation, systolic pressure, pulse, consciousness, temperature |
| Rows | 20,000 in episodes and labels; 260,000 in observed and in truth |
| Tables | 4 linked CSV tables (episodes, observed, truth, labels) joined on episode_id; observed and truth also on hour |
| Scenarios | Three directions of change (improve, plateau, worsen) and four starting grades (0 to 3) |
| Target | Separate binary label adverse_course, about 42.7 percent positive, 8 percent random flips |
| Baseline | Logistic regression on the first six hours: holdout ROC AUC 0.788, five-fold range 0.787 to 0.803 |
| Label ceiling | ROC AUC about 0.916 for a model that knows the scenario and the starting grade |
| Seed | Release seed 150015; repeated full-size runs gave identical files |
| Software pins | Python 3.11.9, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0 |
| Missing values | None generated |
| Format | CSV (UTF-8, comma, LF line endings, 17 significant digits) with schema.json for logical types |
| Origin | Fully synthetic, no real patient records |
| Edition | 1.1 |


## 2. What the package contains

One purchase covers the delivered dataset and the generator that built it. The dataset is ready to use as supplied. The generator is there for the day you want to reproduce the files byte for byte, or build a larger population with a different seed. The package has six folders.

| Folder | Contents |
|---|---|
| DATASET | The four CSV tables, schema.json, config.json, a manifest with SHA-256 checksums, the technical description, and the generate.py and reference_generator.py scripts |
| GENERATOR | reference_generator.py, generate.py, config.json, schema.json, requirements.txt, environment_lock.txt, a README and tests/test_contract.py |
| VALIDATION | benchmark_script.py, benchmark results and predictions, the exact split membership, and the validation report |
| SAMPLE | A small extract of the dataset in the same schema, for a first look |
| DEMO | A runnable demonstration, clinical_demo.pyz, with its own passport |
| MANUAL | The user manual |

The documents come in English and Russian: the dataset passport, the generator passport, the validation report and the user manual.


## 3. The four tables

| Table | Rows | Role |
|---|---|---|
| episodes.csv | 20,000 | Scenario metadata; excluded from the predictors |
| observed.csv | 260,000 | Six noisy channels, 13 time points per episode |
| truth.csv | 260,000 | Hidden synthetic state: latent severity and its rounded grade |
| labels.csv | 20,000 | Separate synthetic target |

Start with observed.csv for the time-series inputs and labels.csv for the target. Build the early-window features first, then join the labels by episode_id. Sort by episode_id and hour when you plot a trajectory. Keep truth.csv aside as a reference for inspecting errors and comparing estimated states with the known course. Use episodes.csv to group results by starting severity and by direction of change. The model sees observations and you keep the information needed to explain and check its predictions.


## 4. How an episode is built

For episode i the hidden severity is S(t) = clip(S0 + d*t + b, 0, 3). S0 is drawn uniformly from the integer grades 0 to 3. The scenario slope d is -0.08 for improve, 0 for plateau and +0.08 for worsen, in synthetic severity units per hour. One offset b is drawn from a normal distribution with standard deviation 0.08 and held fixed for the whole episode.

At each time point every channel adds independent normal noise with standard deviation 0.65 to S(t), clips the result to the range 0 to 3 and rounds it with NumPy rint, which rounds ties to even. Clipping creates mass at the boundaries, and a trajectory can reach a boundary and stay there. A plateau has constant latent severity, while its measured scores still fluctuate.

The unperturbed label equals 1 when the final rounded grade is at least 3, or when the latent severity change between hour 0 and hour 24 is at least 0.75. An independent Bernoulli draw then flips the label with probability 0.08. The target therefore reflects both the final severity and the change over time, and the flips keep the prediction task from being trivial.

Every slope, distribution and noise level is an engineering setting. The published sources support the severity vocabulary and the names of the observation domains. They do not support the noise, the target rule or the balance of the population as measured clinical facts.


## 5. Assumptions log

Each entry below is a design setting. A change creates a new dataset version and the validation has to be repeated.

| Parameter | Value |
|---|---|
| population_size | 20000 |
| time_hours | 0:2:24 |
| slope | 0.08 |
| offset_sd | 0.08 |
| noise_sd | 0.65 |
| flip_probability | 0.08 |
| delta_threshold | 0.75 |
| grade_threshold | 3 |
| holdout_fraction | 0.25 |
| cv_folds | 5 |
| seed | 150015 |
| max_iter | 500 |
| score_bounds | 0:3 |
| class_design | improve / plateau / worsen |
| rounding | ties_to_even |
| initial_grade_sampling | uniform_integer_0_3 |
| score_min | 0 |
| score_max | 3 |
| early_end_hour | 6 |
| offset_mean | 0 |
| noise_mean | 0 |
| classification_probability_cutoff | 0.5 |
| cv_shuffle | True |


## 6. Data schema

episodes.csv (scenario metadata, not predictors)

| Column | Type | Definition |
|---|---|---|
| episode_id | string | Synthetic linkage key; contains no real patient identity |
| initial_pss_grade | int8 | Initial severity grade, sampled uniformly for scenario coverage; reserved for grouping and evaluation |
| trajectory_class | category | Hidden engineering trajectory scenario; excluded from benchmark inputs |

observed.csv (allowed input channels)

| Column | Type | Definition |
|---|---|---|
| episode_id | string | Synthetic linkage key; contains no real patient identity |
| hour | int16 | Elapsed observation time from start |
| respiration_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |
| oxygenation_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |
| systolic_pressure_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |
| pulse_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |
| consciousness_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |
| temperature_score | int8 | Noisy observation channel on the shared 0 to 3 severity scale |

truth.csv (hidden synthetic state, not predictors)

| Column | Type | Definition |
|---|---|---|
| episode_id | string | Synthetic linkage key; contains no real patient identity |
| hour | int16 | Elapsed observation time from start |
| latent_severity | float64 | Clipped hidden continuous synthetic severity |
| pss_grade | int8 | Rounded synthetic severity on the documented 0 to 3 scale |

labels.csv (synthetic target, not a predictor)

| Column | Type | Definition |
|---|---|---|
| episode_id | string | Synthetic linkage key; contains no real patient identity |
| adverse_course | int8 | Separate binary target for the documented prediction task |


## 7. Integrity checks

Every table was checked for missing and non-finite values, exact shape, key uniqueness and complete episode linkage. The observation hours match the full grid for every episode. Integer fields and permitted categories were checked after the CSV files were read back, and the typed values were compared with the generated arrays. Latent severity stays inside the declared range and follows its scenario direction. No monotonic constraint is imposed on the noisy scores.

- Two same-seed smoke runs were byte-identical, and repeated full-size generation gave identical files.
- Setting the slope to zero produced a maximum latent temporal change of 0.0.
- The analytical curve evaluated on 0.5-, 1- and 2-hour grids agreed at the shared times within 1e-12.
- Deliberate missing values, duplicate keys, wrong hours, out-of-range values and an inserted truth column were all rejected by the validation.
- The manifests carry SHA-256 hashes for the data files and the code files.


## 8. Benchmark: predicting adverse_course from the first six hours

The benchmark predicts adverse_course from the observations at hours 0, 2, 4 and 6. The features are the mean of each channel over those four observations and the hour-6 minus hour-0 change of each channel, which gives twelve predictors. episode_id is used only for joins. Neither initial_pss_grade nor trajectory_class may be a predictor, and the future observations, the hidden severity, the rounded truth and the target itself are excluded. Split units are episodes, so all rows of one episode stay together.

The estimator is scikit-learn LogisticRegression with max_iter=500 and the library defaults of version 1.8.0. The holdout is a stratified episode split with test_size=0.25 and random_state=150015, and the five folds are StratifiedKFold with shuffle=True and the same random_state. No hyperparameter search and no generator tuning was done against the scores. Convergence warnings are treated as errors. All predictors are built before splitting from early observations only, and no population-fitted preprocessing happens before the split.

| Split | ROC AUC | Average precision | Brier score | Accuracy |
|---|---|---|---|---|
| Holdout (15,000 train / 5,000 test) | 0.788131 | 0.715196 | 0.184892 | 0.721400 |
| CV fold 1 | 0.793169 | 0.721213 | 0.182038 | 0.737500 |
| CV fold 2 | 0.793766 | 0.725434 | 0.182533 | 0.722750 |
| CV fold 3 | 0.787081 | 0.721321 | 0.185245 | 0.717500 |
| CV fold 4 | 0.786668 | 0.721166 | 0.185025 | 0.730250 |
| CV fold 5 | 0.803438 | 0.733237 | 0.178279 | 0.739750 |

The five folds are internal checks on a generated population. The unrounded metrics, every prediction and the exact split membership are supplied as CSV. No same-endpoint validation on real patient data is included, and the benchmark makes no clinical claim.


## 9. How to read the benchmark

This part was added after the benchmark was fixed. It changes no figure. It shows how much of the result comes from the scenario design, so that the numbers are read correctly.

- Ceiling of the label. The label is almost entirely set by the scenario class and the starting grade. A logistic regression given only trajectory_class and initial_pss_grade, both excluded from the benchmark inputs, reaches ROC AUC 0.916 in five-fold cross-validation. The same model given the complete hidden severity trajectory also reaches 0.916. About 0.916 is the practical ceiling, in line with the 8 percent flip probability. The benchmark result of 0.788 is lower because the six channels are noisy and only the first six hours are used. The gap of about 0.13 AUC is the room for your own method.
- One shared signal. All six channels observe the same hidden severity with independent noise, so the twelve predictors carry one signal. Each channel alone gives a ROC AUC of about 0.70. Two pooled features, the average of the six channel means and the average of the six hour-6 minus hour-0 changes, give 0.793 in five-fold cross-validation, the same as the twelve-feature model.
- Where the signal is. Inside the improve and the worsen scenarios the benchmark predictors do not separate the labels (ROC AUC about 0.50), because the label there is fixed by the scenario. Inside the plateau scenario they do (about 0.88), because the label depends on the starting grade. The scenario class can be recovered from the early observations with an accuracy of 0.55, against 0.33 for chance.
- Method of the addendum. Logistic regression with max_iter 2000, stratified five-fold cross-validation on the delivered CSV files, scikit-learn 1.7.2, computed on 27 November 2026.


## 10. Running the generator

Install Python 3.11.9 and the exact requirements in a virtual environment. The generator never overwrites existing CSV data, so give it a new output directory. This command rebuilds the delivered release:

```
python reference_generator.py --n 20000 --seed 150015 --out new_release
```

This one builds a fresh population of another size with another seed:

```
python reference_generator.py --n 100000 --seed 7 --out my_run
```

The command line takes n, seed and out, and nothing else. n must be a positive integer. The observation grid, the bounds, the class list, the coefficients, the target rule and the benchmark settings live in config.json. A different n or seed gives a new population from the same design. A changed configuration is a new product version and cannot inherit the metrics of this release.

The generator validates all four tables before it returns, so do not run Python with the -O flag, because the validation uses assertions. To check determinism, the zero-slope case, the separation of scenario metadata from the predictors and the rejection of corrupted tables, run the tests and the benchmark like this:

```
python tests/test_contract.py
python benchmark_script.py --dataset ../DATASET --out new_benchmark
```

The benchmark command is run from the VALIDATION folder. Two full-size runs of the generator were compared and matched.


## 11. Reproducibility

Use Python 3.11.9 with NumPy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0, and the transitive versions pinned in requirements.txt. The seed is 150015. Repeat a run in a new directory. Compare the original bytes before you open a file in a spreadsheet editor, because a different runtime or an edited file can change the serialized output. Read the files with the dtypes from schema.json, so that the IDs stay strings and the floating values keep their precision.


## 12. What you can build

- Early-warning and trajectory-classification pipelines that are tested against a known severity course.
- State-estimation methods that can be scored against latent_severity at every time point.
- Leakage audits. The label has a known ceiling of about 0.916, and a score far above it means the pipeline found something other than the rule.
- Teaching and demonstrations of time-series evaluation with an answer key.
- Test fixtures for loaders, joins on composite keys, schema validation and data-contract tests, including the supplied test that rejects a table with a truth column slipped in.
- Scaling tests with the generator, from a few hundred to hundreds of thousands of episodes.


## 13. What this package does not do

- All six channels watch one shared severity factor. There are no separate organ-system equations.
- There are three scenario slopes only (-0.08, 0 and +0.08 per hour).
- The label follows the scenario and the starting grade, with 8 percent random flips.
- Substances, exposure, treatment selection, raw physiological thresholds, fatal courses and demographics are not modeled.
- The title uses the Poisoning Severity Score and NEWS2 as vocabulary. The channels do not implement NEWS2.
- Nothing here has been validated on real patients. The package suits method and software testing. Clinical models need real patient data.


## 14. Scientific background

- Persson HE, Sjoberg GK, Haines JA, Pronczuk de Garbino J. Poisoning severity score. Grading of acute poisoning. J Toxicol Clin Toxicol, 1998. DOI 10.3109/15563659809028940.
- Beuhler MC et al. 2024 Annual report of the National Poison Data System (NPDS) from America's Poison Centers: 42nd annual report. Clinical Toxicology, 2025. DOI 10.1080/15563650.2025.2571299.
- Royal College of Physicians. National Early Warning Score (NEWS) 2, 2017.
- He S, Chen X, Lu Z. Application, challenges and prospects of artificial intelligence in acute poisoning management. World J Emerg Med, 2026. DOI 10.5847/wjem.j.1920-8642.2026.075.

The references explain the severity vocabulary and the choice of observation domains. The supplied parameter audit lists six sourced parameters (the PSS grade range and its 80 percent inter-center concordance, the six NEWS2 domains, and two NPDS counts used as context only), and the literature registry lists the four references above with what was and was not taken from each.


## 15. Price and delivery

- One-time price: US $290 for the dataset and the generator together. There is no subscription and nothing expires or renews.
- The pricing methodology PDF next to the passport explains how the price was set and what else is on the market.
- The package contains no patient records. The binary outcome is a synthetic target, not a recorded diagnosis.

The delivery holds the DATASET, GENERATOR, VALIDATION, SAMPLE, DEMO and MANUAL folders described in section 2.


## Free sample

The free sample holds 300 episodes copied from the final release without resampling: the first 300 episode identifiers in sorted order, TOX000000 to TOX000299. It is not a separate generated population. The script create_subset.py in the sample shows the selection, and it copies rows from a full release without generating anything.

| Table | Rows in the sample | Rows in the full dataset |
|---|---|---|
| episodes.csv | 300 | 20,000 |
| observed.csv | 3,900 | 260,000 |
| truth.csv | 3,900 | 260,000 |
| labels.csv | 300 | 20,000 |

| Property | Sample |
|---|---|
| Scenario classes | improve 100, plateau 111, worsen 89 |
| Starting grades 0 / 1 / 2 / 3 | 74 / 87 / 73 / 66 episodes |
| Positive labels | 121 of 300 (40.3 percent; the full release has 42.7 percent) |
| Time grid | 13 points per episode, hours 0 to 24 in steps of 2 |
| Files | 13: the four tables, schema.json, technical_description.md, CSV_README.txt, engineering_assumptions.csv, parameter_audit.csv, literature_registry.csv, create_subset.py, manifest.json (SHA-256 hashes) and the English sample passport |

Use the sample to check parsing, joins and units. Its proportions come from a plain draw of identifiers, so its label rate differs a little from the full release. Treat the sample scores as a smoke test and use the published holdout figures above for comparison with the baseline. The benchmark script and the generator are part of the full package and are not in the sample.

## License

The sample and the code in this folder are released under CC BY-NC 4.0. The full package is licensed separately on the product page.

## Citation

Code Sentinel Data, Chekerskyi, M. (2026). Poisoning Severity Trajectories: Synthetic Time Series + Generator, Free Sample. Zenodo. https://doi.org/10.5281/zenodo.24624435

## Links

- Product page: https://sentineldata.com.ua/dataset/poisoning-severity-trajectories-synthetic-time-series-generator?utm_source=github&utm_medium=readme&utm_campaign=poisoning-severity-trajectories-synthetic-time-series-generator
- Zenodo: https://doi.org/10.5281/zenodo.24624435
