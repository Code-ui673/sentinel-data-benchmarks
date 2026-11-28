#!/usr/bin/env python3
"""Internal synthetic benchmark. No clinical external-validation claim.
Exact dependency pins: see requirements.txt in the generator package.
"""
from pathlib import Path
import argparse,sys,json,hashlib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split,StratifiedKFold
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,accuracy_score
from sklearn.exceptions import ConvergenceWarning
import warnings
warnings.filterwarnings('error',category=ConvergenceWarning)
ROOT=Path(__file__).resolve().parent.parent
GEN=ROOT/'GENERATOR'/'GENERATOR'
sys.path.insert(0,str(GEN))
from reference_generator import load_tables,features,configuration,file_hash,write_csv
def run(dataset,out):
    c=configuration();f=load_tables(dataset);X,y=features(f);idx=np.arange(len(y));seed=c['seed']
    tr,te=train_test_split(idx,test_size=c['test_fraction'],random_state=seed,stratify=y)
    splits=[('holdout',0,tr,te)]
    for i,(a,b) in enumerate(StratifiedKFold(n_splits=c['cv_folds'],shuffle=True,random_state=seed).split(X,y),1):splits.append(('cv',i,a,b))
    metrics=[];preds=[];membership=[]
    for split,fold,a,b in splits:
        assert not set(X.index[a])&set(X.index[b])
        m=LogisticRegression(max_iter=c['max_iter']).fit(X.iloc[a],y.iloc[a]);p=m.predict_proba(X.iloc[b])[:,1]
        for metric,value in [('roc_auc',roc_auc_score(y.iloc[b],p)),('average_precision',average_precision_score(y.iloc[b],p)),('brier_score',brier_score_loss(y.iloc[b],p)),('accuracy',accuracy_score(y.iloc[b],p>=0.5))]:
            metrics.append(dict(split=split,fold=fold,metric=metric,value=float(value),train_n=len(a),test_n=len(b),seed=seed,model='LogisticRegression',features=len(X.columns),generator_sha256=file_hash(GEN/'reference_generator.py'),audit_sha256=c['audit_sha256'],preregistration_sha256=c['preregistration_sha256'],external_comparator_status='NOT_SAME_ENDPOINT_CONTEXT_ONLY'))
        preds.extend(dict(split=split,fold=fold,episode_id=e,adverse_course=int(t),probability=float(pr)) for e,t,pr in zip(X.index[b],y.iloc[b],p))
        membership.extend(dict(split=split,fold=fold,episode_id=X.index[j],partition=part) for part,ii in [('train',a),('test',b)] for j in ii)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    write_csv(pd.DataFrame(metrics),out/'benchmark_results.csv');write_csv(pd.DataFrame(preds),out/'benchmark_predictions.csv');write_csv(pd.DataFrame(membership),out/'split_membership.csv')
    result={'metrics':metrics,'feature_names':list(X.columns),'truth_features':0,'metadata_features':0,'subject_overlap':0,'near_perfect_trigger':any(z['value']>=c['near_perfect_auc'] for z in metrics if z['metric']=='roc_auc'),'same_endpoint_external_validation':False}
    (out/'benchmark_manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',default=str(ROOT/'DATASET'));p.add_argument('--out',default=str(Path(__file__).parent));a=p.parse_args();print(json.dumps(run(a.dataset,a.out)))
