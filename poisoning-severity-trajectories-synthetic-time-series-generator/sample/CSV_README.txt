CSV FORMAT AND READING GUIDE
Encoding UTF-8; delimiter comma; decimal point; header present; LF line endings; no index.
CSV does not carry types. Use schema.json to read IDs as strings and grades as integers.
Do not save back through spreadsheet auto-formatting: that can alter precision and types.
Each episode has 13 observations at hours 0,2,...,24. Join by episode_id and hour where present.
episode_id is a linkage key, not a predictor. observed contains six allowed input channels.
episodes includes scenario metadata and must not be included in the predictive feature set.
truth contains hidden synthetic state; labels contains the separate engineering endpoint.
All numeric zeros are valid. Missing values are prohibited. There is no clinical missingness model.
Python: pandas.read_csv('observed.csv', dtype={'episode_id':'string','hour':'int16'}, float_precision='round_trip')
R: readr::read_csv('observed.csv', col_types=readr::cols(episode_id=readr::col_character(), hour=readr::col_integer()))
For exact Python logical types, read each table using its dtype map from schema.json. The full generator also provides load_tables().
Use separate files and new directories for modified data. Retain the supplied files unchanged.
The generator is a CSV edition; no file is represented as Parquet.
