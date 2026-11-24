# PTB-XL Feature Cohort
## Sample

Start here to check a reader, a three-way join or downstream handling of arrays and nulls. The slice contains 1,000 original ECGs across 993 patients. It uses 100 records from each source fold.

| Split | ECGs | Original folds |
| --- | --- | --- |
| Train | 800 | 1–8 |
| Validation | 100 | 9 |
| Test | 100 | 10 |

Read the three tables and join by ecg_id. Each sampled row keeps its values, key, quality status and fold assignment. Use the full holdout to compare model scores.

Source recordings by Patrick Wagner, Nils Strodthoff, Ralf-Dieter Bousseljot, Wojciech Samek and Tobias Schaeffter. [PhysioNet PTB-XL v1.0.3](https://doi.org/10.13026/kfzx-aw45). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
