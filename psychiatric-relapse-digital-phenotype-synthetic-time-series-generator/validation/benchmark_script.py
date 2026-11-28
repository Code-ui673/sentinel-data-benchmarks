#!/usr/bin/env python3
"""Five-fold retrospective oracle-aligned synthetic benchmark. Python 3.13, numpy 2.3.5, pandas 2.2.3, sklearn 1.8.0."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
def run(folder):
    folder=Path(folder)
    pt=pd.read_csv(folder/'patients.csv')
    obs=pd.read_csv(folder/'observed_daily.csv')
    truth=pd.read_csv(folder/'truth_relapse.csv')
    assert len(obs)==180*len(pt)
    features=['sleep_anomaly_z','activity_anomaly_z','mobility_anomaly_z','screen_anomaly_z','communication_anomaly_z','anomaly_flag']
    matrix=obs[features].to_numpy().reshape(len(pt),180,6)
    rmap=dict(zip(truth.patient_id,truth.relapse_day))
    ids=pt.patient_id.to_numpy()
    cases=pt.scenario_class.eq('relapse_case').to_numpy()
    times=np.array([rmap.get(pid,-1) for pid in ids])
    idx=np.where(cases,times-14,120)
    X=matrix[np.arange(len(pt))[:,None],idx[:,None]-np.arange(6,-1,-1)[None,:],:].mean(axis=1)
    y=cases.astype('int8')
    rows=[]
    for fold,(train,test) in enumerate(StratifiedKFold(n_splits=5,shuffle=True,random_state=130013).split(X,y),1):
        model=LogisticRegression(max_iter=500,random_state=130013).fit(X[train],y[train])
        auc=float(roc_auc_score(y[test],model.predict_proba(X[test])[:,1]))
        rows.append(dict(fold=fold,roc_auc=auc,n_train=len(train),n_test=len(test),seed=130013,model='logistic_regression',comparator_behavioral_auc=0.72,comparator_multimodal_auc=0.806))
    return pd.DataFrame(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    run(a.dataset).to_csv(a.output,index=False)
