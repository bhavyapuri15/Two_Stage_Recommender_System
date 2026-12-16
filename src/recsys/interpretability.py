"""Small deterministic, label-free native TreeSHAP diagnostics on used model scores."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from recsys.features import FEATURES,feature_matrix


def explain_predictions(booster,frame: pd.DataFrame,config: dict,folder: Path) -> dict:
    if 'label' in frame:raise ValueError('Do not select SHAP examples using labels')
    available=np.flatnonzero(frame.user_known.to_numpy()>0)
    positions=np.sort(np.random.default_rng(config['seed']).choice(available,min(config['shap_rows'],len(available)),replace=False))
    sample=frame.iloc[positions]
    if len(sample)==0:return {'rows':0,'customers':0,'scope':'No returning-customer model scores available'}
    X=feature_matrix(sample)
    contributions=booster.predict(X,pred_contrib=True,num_threads=config['threads'])
    raw=booster.predict(X,raw_score=True,num_threads=config['threads'])
    if not np.allclose(contributions.sum(axis=1),raw,atol=1e-7):raise AssertionError('Native TreeSHAP additivity failed')
    result=sample.copy();result['raw_prediction']=raw
    result['prediction']=booster.predict(X,num_threads=config['threads'])
    for i,c in enumerate(FEATURES):result[f'contribution_{c}']=contributions[:,i]
    result['bias']=contributions[:,-1]
    result.to_parquet(folder/'shap-sample.parquet',index=False)
    summary={'rows':len(sample),'customers':int(sample.customer_id.nunique()),'seed':config['seed'],
        'scope':'Uniform seeded sample of returning-customer candidate rows; no label selection; raw score units',
        'maximum_additivity_error':float(np.max(np.abs(contributions.sum(axis=1)-raw))),
        'mean_abs_contribution':dict(zip(FEATURES,np.abs(contributions[:,:-1]).mean(axis=0).tolist()))}
    (folder/'shap-summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    return summary
