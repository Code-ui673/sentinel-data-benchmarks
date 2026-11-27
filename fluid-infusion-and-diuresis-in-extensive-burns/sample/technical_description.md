# Major Burn Fluid Resuscitation and Urine Output Trajectories

300 patients copied from the full release, all 49 timestamps and related rows. Five linked tables; no records regenerated.
Known first-day totals and time-shape parameters support trajectory reconstruction and early-window method evaluation.

## patients
scenario descriptors, allowed baseline predictors

- patient_id: string; identifier. Synthetic patient linkage key.
- tbsa_percent: float64; % body surface. Burned share of total body surface; values 20, 30, 40, 50 or 60.
- full_thickness_fraction: float64; fraction of burned area. Share of burned area assigned full-thickness injury; values 0.2, 0.5 or 0.8.

## observed_hourly
observed predictor channels; restrict to early window for benchmark

- patient_id: string; identifier. Patient linkage key.
- hour: int16; hours since scenario start. Integer times from 0 through 48 inclusive.
- fluid_cumulative_norm_ml_kg_pct: float64; mL/kg/%TBSA. Cumulative first-day fluid quantity. At hours 24-48 this carries forward the hour-24 value; it is not second-day administered fluid.
- urine_output_ml_kg_h: float64; mL/kg/hour. Hourly synthetic urine-output observation, with controlled within-patient variation.

## truth_hourly
reference state, excluded from predictors

- patient_id: string; identifier. Patient linkage key.
- hour: int16; hours since scenario start. Integer times from 0 through 48 inclusive.
- capillary_leak_state: float64; relative 0 to 1. Dimensionless reference curve; not a permeability measurement. It is uncoupled from observed fluid, urine and the target.

## truth_patient
known construction parameters, excluded from predictors

- patient_id: string; identifier. Patient linkage key.
- fluid_need_24h_norm_ml_kg_pct: float64; mL/kg/%TBSA. Known generated first-day fluid total used to construct the observed trajectory; not an individually optimized treatment volume.
- trajectory_gamma: float64; dimensionless. Known temporal allocation exponent, chosen from 0.8, 1.0 and 1.2.

## labels
separate benchmark target

- patient_id: string; identifier. Patient linkage key.
- synthetic_aki_risk_label: int8; binary target. Separate stochastic kidney-injury benchmark label from the documented simulation rule; no clinical event time is assigned.

## Model
F24 is positive-truncated Normal(5.2,1.1^2). Ubar is positive-truncated Normal(1.2,0.5^2).
These are controlled patient-level simulation distributions anchored to published aggregate summaries.
Fluid(t)=F24*(min(t,24)/24)^gamma; gamma is 0.8, 1.0 or 1.2.
Hourly urine=max(0.01,Normal(Ubar,0.12^2)).
Relative reference state=A*sin(pi*t/96), default A=1. The same reference curve is present for every scenario.
This curve is stored for reference and is not causally coupled to fluid, urine or the synthetic target in this edition.
The binary target uses a documented noisy logistic simulation rule, with no clinical event-time model.
See simulation_settings.csv for coefficients and parameter_sources.csv for source summaries.

## Working with the time horizon
The fluid column is a first-day cumulative quantity. It becomes a carry-forward value after hour 24.
A flat second-day value is not a claim that fluid treatment has stopped. This release does not synthesize second-day treatment volumes.
The normalized fluid unit is mL per kilogram per percentage point of burned body surface. Body weight is not generated.
The depth descriptor is a fraction of the burned area. The relative reference curve has no physical permeability units.

## Prediction workflow
Compute maximum observed fluid through hour 12 and mean observed urine output through hour 12, add burn extent and full-thickness fraction.
Join the separate binary target by patient_id after feature construction. Keep complete patients together within each split.
Use truth_patient and truth_hourly for inspection and reference comparisons, not as predictive inputs.

## Research scope
The five-table design supports reproducible method comparison, import testing and time-series analysis.
Clinical deployment requires validation on the intended real patient cohort.
