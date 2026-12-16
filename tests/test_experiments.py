import numpy as np
import pandas as pd
import pytest

from conftest import item, user
from recsys.experiments import analyse, compare, feature_removals, mean_ci
from recsys.features import FEATURES
from recsys.folds import build_dataset


def settings():
    return {'head_fraction': .1, 'bootstrap_iterations': 100, 'confidence': .95, 'seed': 42}


def test_manual_error_partition_oracle_and_history_segments(source_factory):
    source = source_factory([(1,1,1,.2),(2,1,2,.3),(3,2,3,.4),(9,1,4,.5)])
    inputs = build_dataset(9,source=source,subset=False)
    truth = {user(1): frozenset(item(i) for i in (1,2,3,4)),user(9):frozenset([item(1)])}
    pred = {user(1):[item(1)],user(9):[item(3)]}
    pools = {user(1):[item(1),item(2)],user(9):[item(1),item(3)]}
    report,per=analyse(inputs,truth,pred,pools,settings(),segment_intervals=True)
    assert report['target_partition']=={'ineligible':1,'not_retrieved':1,'ranked_below12':2,'top12_hit':1}
    assert per.loc[user(1),'oracle_ap@12']==.5
    assert report['segments']['cold']['users']==1
    assert per.loc[user(1),'purchase_mix']=='repeat_majority'
    assert report['top12_pool_violations']==0
    assert all('customer_id' not in c for c in report['representative_cases'])
    assert all(user(1) not in str(c) for c in report['representative_cases'])
    assert report['segments']['cold']['ap_ci95']['lower']==0


def test_semantic_removals_are_real_schema_subsets():
    removals=feature_removals()
    assert set(removals)=={'retrieval','popularity_recency','repeat','compatibility'}
    for columns in removals.values():
        assert 0<len(columns)<len(FEATURES) and set(columns)<set(FEATURES)
    assert 'repeat_score' in removals['repeat']
    assert 'pool_rank' in removals['popularity_recency']
    assert 'price_ratio' in removals['compatibility']
    assert 'neural_similarity' in removals['retrieval']


def test_comparison_rejects_mismatched_users_and_segment_masks():
    old=pd.DataFrame({'ap@12':[.1,np.nan]},index=['a','b'])
    new=old.iloc[::-1].copy()
    result=compare(old,new,settings(),('ap@12',))
    assert result['ap@12']['absolute_improvement']==0
    with pytest.raises(ValueError):compare(old,new.rename(index={'a':'c'}),settings(),('ap@12',))
    with pytest.raises(ValueError):compare(old,new.fillna(0),settings(),('ap@12',))
    assert mean_ci({},settings()) is None
