benchmark_script.py is the script of the release, unmodified.

Usage (needs patients.csv, observed_daily.csv and truth_relapse.csv in the folder):
    python benchmark_script.py --dataset <folder with the CSV tables> --output results.csv

It builds seven-day means of six observed fields, aligns the case window to the hidden event day (case window ends 14 days before the event, control window ends on day 120) and scores a logistic regression with stratified five-fold cross-validation at the episode level. The seed is 130013.

Because the case window uses the hidden event day, the result is a retrospective diagnostic of the synthetic signal. It is not an early-warning result.

On the full release (5,000 episodes) the published results are in benchmark_results.csv: mean ROC AUC 0.8111176. The script also runs on the 200-episode free sample in ../sample (160 training and 40 test episodes per fold). That is a smoke test and not an independent estimate, because the sample is part of the release.
