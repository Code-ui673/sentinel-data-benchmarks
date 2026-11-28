# Poisoning Severity Trajectories CSV technical description

300 episodes copied from the full release; 3900 observed rows and 3900 truth rows; 300 labels.
CSV edition 1.0. Seed 150015. The known underlying trajectories make this a controlled environment for time-series research and method evaluation.

# CSV typed schema

## episodes
Role: scenario metadata, not predictors

- episode_id: string; identifier; Synthetic linkage key; contains no real patient identity.
- initial_pss_grade: int8; ordinal grade; Initial severity grade, sampled uniformly for scenario coverage; reserved for grouping and evaluation.
- trajectory_class: category; engineering scenario; Hidden engineering trajectory scenario; excluded from benchmark inputs.

## observed
Role: allowed observed input channels

- episode_id: string; identifier; Synthetic linkage key; contains no real patient identity.
- hour: int16; hours; Elapsed observation time from start.
- respiration_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.
- oxygenation_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.
- systolic_pressure_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.
- pulse_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.
- consciousness_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.
- temperature_score: int8; dimensionless synthetic score; Noisy observation channel on the shared 0 to 3 severity scale.

## truth
Role: hidden synthetic truth, not predictors

- episode_id: string; identifier; Synthetic linkage key; contains no real patient identity.
- hour: int16; hours; Elapsed observation time from start.
- latent_severity: float64; dimensionless latent units; Clipped hidden continuous synthetic severity.
- pss_grade: int8; ordinal grade; Rounded synthetic severity on the documented 0 to 3 scale.

## labels
Role: synthetic target, not predictors

- episode_id: string; identifier; Synthetic linkage key; contains no real patient identity.
- adverse_course: int8; binary synthetic label; Separate binary target for the documented prediction task.

# Model specification
S_i(t) = clip(S0_i + d_c*t + b_i, 0, 3). d_c = -0.08, 0, +0.08 by scenario.
b_i ~ Normal(0, 0.08^2), sampled once per episode and held constant over time.
score_ij(t) = rint(clip(S_i(t) + epsilon_ij(t), 0, 3)); epsilon ~ Normal(0, 0.65^2).
pss_grade = rint(S_i(t)); ties-to-even. y_raw = final_grade>=3 OR S_i(24)-S_i(0)>=0.75.
y = XOR(y_raw, Bernoulli(0.08)), one flip per episode after all trajectories.
All distributions, slopes, offsets, clipping and target rules are engineering settings.
Sources support severity vocabulary and domain names only. Clinical deployment requires validation on the relevant real-world cohort.
Sampling and draw order follow the embedded reference generator; explicit casts do not change values.


# Predictor contract
Only observed scores through hour 6 are inputs: six means and six hour-6 minus hour-0 deltas.
Episodes metadata, labels, future measurements and truth never enter X. episode_id is linkage only.
Subject train/test intersection must be empty. All CV folds are disjoint by episode within each split.
The target is structurally generated from latent trajectory; synthetic predictability is an engineering test.

## Reading the sample
The free sample contains 300 episodes and 3900 rows per time-series table, selected from the final full release. It is not a separate generated population. create_subset.py copies the selected IDs and related rows from a supplied full release; it does not generate trajectories.

## Interpretation limits
The six channels give parallel noisy views of a shared severity trajectory. The three directions of change support separate evaluation of improvement, stability and deterioration. Clipping keeps scores within the documented range, while controlled target noise makes prediction less trivial. This edition focuses on general severity dynamics; substance-specific exposure, treatment and separate organ-system equations are outside its scope. Clinical deployment requires validation on the intended real-world cohort.
