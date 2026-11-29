# Real ECG Feature Table — free sample

> **This folder contains the validation code, the published benchmark results and a free evaluation sample (1,000 of 21,799 ECGs) — not the full dataset.**
> **Full dataset (21,799 ECGs from 18,869 patients, 3 joined tables):** **[sentineldata.com.ua/dataset/real-ecg-feature-table](https://sentineldata.com.ua/dataset/real-ecg-feature-table?utm_source=github&utm_medium=readme&utm_campaign=real-ecg-feature-table)**

**DOI (Zenodo):** [10.5281/zenodo.24511747](https://doi.org/10.5281/zenodo.24511747)
**Also archived:** [Kaggle (free sample)](https://www.kaggle.com/datasets/corot7b/real-ecg-feature-table) · [Hugging Face (DOI 10.57967/hf/11831)](https://doi.org/10.57967/hf/11831)

**Status: REAL RECORDINGS, PROCESSED.** The ECGs, patient identifiers and diagnostic annotations come from PhysioNet PTB-XL v1.0.3 (CC BY 4.0). This edition adds measurements extracted from the waveforms and five binary labels aggregated from the source diagnostic codes. The measurements are intended for research and need independent validation for clinical use. The authors of PTB-XL and PhysioNet do not endorse this edition.

## What is in this folder

| Path | Content |
|---|---|
| `sample/` | 1,000 ECGs from 993 patients (100 per source fold): `cohort`, `features`, `labels_binary` as Parquet and CSV, the data dictionary (93 fields), sample passport, attribution and licence files, manifest of hashes |
| `validation/benchmark_script.py` | The benchmark script exactly as shipped with the full dataset (unmodified) |
| `validation/benchmark_results.parquet` | Per-label results of that script on the full cohort, validation and test folds |
| `validation/validation_report_EN.pdf` | Validation report |
| `validation/requirements.txt` | Package versions used to run the notebook |
| `notebook/validate_sample.ipynb` | Executed notebook: structural checks on the sample, a smoke test of the script's own baseline, and the published full-cohort results next to it |

## Published benchmark results (full cohort, test fold 10, 2,157 eligible ECGs)

| Label | Test AUROC | Test AP |
|---|---|---|
| NORM | 0.858 | 0.795 |
| MI | 0.803 | 0.581 |
| STTC | 0.847 | 0.606 |
| CD | 0.826 | 0.687 |
| HYP | 0.836 | 0.550 |
| **Macro** | **0.834** (95% patient-bootstrap CI 0.821–0.845) | 0.644 |

One-vs-rest logistic regression on 73 waveform features, imputation and scaling fitted on folds 1 to 8. Two published neural models score higher on the designated test fold (Wavelet+NN 0.874, ResNet1D-Wang 0.930, Strodthoff et al., DOI 10.1109/JBHI.2020.3022989). That comparison is loose: earlier PTB-XL release, different label eligibility, different model.

## Running the notebook

1. `pip install -r validation/requirements.txt jupyter`
2. Open `notebook/validate_sample.ipynb` and run all cells.

The script's `validate()` and `run()` are written for the full 21,799-ECG delivery and stop at their first size assertion on the sample. The notebook loads the script as a module, runs sample-sized checks of the same kind, and uses the script's own `fit_baseline` and `metrics_for_fold` for a smoke test. With about 100 test ECGs the scores are noisy and say nothing about full-cohort performance. To reproduce the published numbers, run `python benchmark_script.py --data <folder with the three tables and the dictionary> --output <folder>` on the full delivery.

## The full dataset

Three tables joined one-to-one on `ecg_id`: `cohort` (13 fields), `features` (74 fields), `labels_binary` (6 fields). 73 measurements per ECG (rate and rhythm, PR, QRS and QT intervals, axis, and R, S, T, ST and Q-wave values for each of 12 leads), the original ten patient-grouped folds, and every missing value left visible (QRS duration is null in 2,451 rows, Bazett QTc in 2,863). The free **dataset passport** (PDF on the dataset page) holds the protocol, the null count of every field and the check log. One-time price US $300. The source recordings and a feature table for them (PTB-XL+) are free; the price rationale says so.

## Citation

Code Sentinel Data, Chekerskyi, M. (2026). *Real ECG Feature Table* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24511747

Source: Wagner P, Strodthoff N, Bousseljot R, Samek W, Schaeffter T (2022). *PTB-XL, a large publicly available electrocardiography dataset* (v1.0.3). PhysioNet. https://doi.org/10.13026/kfzx-aw45

## License

CC BY 4.0, the same licence as the source recordings. Credit PhysioNet PTB-XL v1.0.3 and its authors, and say that the tables were modified. See `sample/LICENSE.txt` and `sample/CITATION.txt`.
