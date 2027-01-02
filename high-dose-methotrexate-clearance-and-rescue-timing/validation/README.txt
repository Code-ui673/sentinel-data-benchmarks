benchmark_script.py is the script exactly as shipped with the full dataset (unmodified).
It reads patients, truth_events, outcomes, observed_concentrations and interventions as Parquet files
from a DATASET folder, plus truth_trajectories.parquet (one row group at a time), and writes benchmark_results.parquet.
The full dataset holds all four branches for 20,000 patients. The free sample holds branch A only for 200 patients,
so the script does not run on the sample. benchmark_results.parquet is the output of the script on the full release.
Run on the full dataset:  python benchmark_script.py path/to/DATASET benchmark_results.parquet
Seed 20261225. Reference run: Python 3.13, pandas 3.0, numpy 2.4, scikit-learn 1.9.1, pyarrow 24.0.
