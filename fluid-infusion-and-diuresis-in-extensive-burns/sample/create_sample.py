# Python 3.11.9; pandas 2.2.3. Deterministic subset selection; no new generation.
from pathlib import Path
import argparse,json
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--full',required=True);p.add_argument('--out',required=True);a=p.parse_args()
src=Path(a.full);dst=Path(a.out)
if dst.exists():raise FileExistsError('Choose a new output directory')
schema=json.loads((src/'schema.json').read_text(encoding='utf-8'));f={}
for name,info in schema['tables'].items():
    dtype={k:('string' if v['type']=='string' else v['type']) for k,v in info['columns'].items()}
    f[name]=pd.read_csv(src/(name+'.csv'),dtype=dtype,float_precision='round_trip')
ids=sorted(f['patients'].patient_id)[:300]
dst.mkdir(parents=True)
for name,d in f.items():d[d.patient_id.isin(ids)].to_csv(dst/(name+'.csv'),index=False,encoding='utf-8',lineterminator='\n',float_format='%.17g')
