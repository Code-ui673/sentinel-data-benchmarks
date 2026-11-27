CSV READING GUIDE
UTF-8, comma-delimited, decimal point, LF line endings, first row is the header, no saved index.
Floating values use 17 significant digits. Read with schema.json rather than spreadsheet type inference.
patient_id is a string linkage key; hour is integer; quantitative columns are float64; the target is int8.
Tables with hour use the composite patient_id/hour key; other tables have one row per patient.
The full release has 10000 patients, 490000 observations and 490000 relative reference-state rows.
The sample has 300 patients and 14700 rows per hourly table, copied from the full release.
fluid_cumulative_norm_ml_kg_pct means cumulative FIRST-DAY fluid in mL per kg per percentage point burned.
At hours 24 through 48, that column carries the first-day total forward. It does not quantify second-day infusion.
urine_output_ml_kg_h is a separate synthetic hourly channel. It does not form a feedback-controlled treatment policy.
truth_hourly and truth_patient provide known reference values for checking methods, kept outside training features.
The baseline uses observed hours 0 through 12 plus the two patient descriptors; labels are joined separately.
Python:
  import json, pandas as pd
  schema=json.load(open('schema.json',encoding='utf-8'))
  info=schema['tables']['observed_hourly']['columns']
  types={k:('string' if v['type']=='string' else v['type']) for k,v in info.items()}
  data=pd.read_csv('observed_hourly.csv',dtype=types,float_precision='round_trip')
R:
  data=read.csv('observed_hourly.csv',colClasses=c(patient_id='character',hour='integer'))
Keep original files untouched and save analysis outputs to a separate directory.
