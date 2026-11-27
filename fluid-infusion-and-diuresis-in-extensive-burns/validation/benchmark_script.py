# Pre-registration SHA256: ea706be8407c14e5bc3936489b895c4f42af7612930e0b540916397898476392
#!/usr/bin/env python3
"""Synthetic kidney-injury prediction benchmark.
Python 3.11.9; numpy 2.3.5; pandas 2.2.3; scikit-learn 1.8.0.
Seed 170017. Only the four documented early-window predictors are allowed.
"""
from pathlib import Path
import sys,argparse,json,warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split,StratifiedKFold
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,accuracy_score
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent.parent;GEN=ROOT/'GENERATOR'/'GENERATOR'
sys.path.insert(0,str(GEN))
from reference_generator import load_tables,features,configuration,write_csv,file_hash,require
warnings.filterwarnings('error',category=ConvergenceWarning)

def run(dataset,out):
    c=configuration();frames=load_tables(dataset);X,y=features(frames);idx=np.arange(len(y));seed=c['seed']
    a,b=train_test_split(idx,test_size=c['test_fraction'],random_state=seed,stratify=y)
    splitdefs=[('holdout',0,a,b)]
    for i,(tr,te) in enumerate(StratifiedKFold(n_splits=c['cv_folds'],shuffle=True,random_state=seed).split(X,y),1):splitdefs.append(('cv',i,tr,te))
    results=[];preds=[];membership=[]
    for split,fold,tr,te in splitdefs:
        require(not set(X.index[tr])&set(X.index[te]),'Patient overlap')
        with threadpool_limits(limits=1):
            model=LogisticRegression(max_iter=c['max_iter']).fit(X.iloc[tr],y.iloc[tr])
            p=model.predict_proba(X.iloc[te])[:,1]
        vals=dict(roc_auc=roc_auc_score(y.iloc[te],p),average_precision=average_precision_score(y.iloc[te],p),brier_score=brier_score_loss(y.iloc[te],p),accuracy=accuracy_score(y.iloc[te],p>=c['accuracy_threshold']))
        for metric,value in vals.items():results.append(dict(split=split,fold=fold,metric=metric,value=float(value),train_n=len(tr),test_n=len(te),seed=seed,model='LogisticRegression',feature_count=4,generator_sha256=file_hash(GEN/'reference_generator.py'),audit_sha256=c['audit_sha256'],preregistration_sha256=c['preregistration_sha256'],comparator_scope='PUBLISHED_REAL_90_DAY_AKI_CONTEXT_ONLY'))
        preds.extend(dict(split=split,fold=fold,patient_id=pid,label=int(t),probability=float(prob)) for pid,t,prob in zip(X.index[te],y.iloc[te],p))
        membership.extend(dict(split=split,fold=fold,patient_id=X.index[j],partition=part) for part,ii in [('train',tr),('test',te)] for j in ii)
    control_rng=np.random.default_rng(seed+1);permuted=control_rng.permutation(y.iloc[a].to_numpy())
    with threadpool_limits(limits=1):
        control=LogisticRegression(max_iter=c['max_iter']).fit(X.iloc[a],permuted)
        cp=control.predict_proba(X.iloc[b])[:,1]
    control_report=dict(kind='training_label_permutation',train_seed=seed+1,heldout_labels_unchanged=True,roc_auc=float(roc_auc_score(y.iloc[b],cp)),average_precision=float(average_precision_score(y.iloc[b],cp)))
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    write_csv(pd.DataFrame(results),out/'benchmark_results.csv');write_csv(pd.DataFrame(preds),out/'benchmark_predictions.csv');write_csv(pd.DataFrame(membership),out/'split_membership.csv')
    write_csv(pd.DataFrame([control_report]),out/'negative_control.csv')
    report=dict(metrics=results,feature_names=list(X.columns),subject_overlap=0,truth_features=0,training_label_permutation=control_report,near_perfect_trigger=any(x['value']>=c['near_perfect_auc'] for x in results if x['metric']=='roc_auc'),published_context=dict(logistic_auc=.875,xgboost_auc=.920,source_pmid='29961290',clinical_horizon_days=90),same_endpoint_external_validation=False)
    (out/'benchmark_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',default=str(ROOT/'DATASET'));p.add_argument('--out',default=str(Path(__file__).parent));a=p.parse_args();print(json.dumps(run(a.dataset,a.out)))
