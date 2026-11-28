# Python 3.11.9; pandas 2.2.3. Deterministic selection; no random seed is used.
"""Copy a linked subset from supplied full CSV tables; never regenerate records."""
from pathlib import Path
import argparse
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--full',required=True);p.add_argument('--out',required=True);a=p.parse_args()
src=Path(a.full);dst=Path(a.out)
if dst.exists():raise FileExistsError('Choose a new output directory')
frames={n:pd.read_csv(src/(n+'.csv'),dtype={'episode_id':'string'},float_precision='round_trip') for n in ['episodes','observed','truth','labels']}
ids=sorted(frames['episodes'].episode_id)[:300]
dst.mkdir(parents=True)
for n,d in frames.items():d[d.episode_id.isin(ids)].to_csv(dst/(n+'.csv'),index=False,encoding='utf-8',lineterminator='\n',float_format='%.17g')
