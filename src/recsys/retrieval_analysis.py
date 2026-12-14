"""Evaluation-only historical popularity segments; primary R2 metrics are unchanged."""
import math

import numpy as np
import pandas as pd

from recsys.metrics import long_tail_articles


def add_popularity_metrics(per_user: pd.DataFrame, aggregate: dict, popularity: dict[str,int],
                           truth: dict, pools: dict, head_fraction: float) -> dict:
    tail = long_tail_articles(popularity,head_fraction)
    head = set(popularity)-tail
    unseen_pairs, unseen_users = 0,0
    for u in per_user.index:
        actual = set(truth[u])
        unknown = actual-set(popularity)
        unseen_pairs += len(unknown); unseen_users += bool(unknown)
        per_user.loc[u,'unseen_target_share'] = len(unknown)/len(actual)
        for segment,articles in [('head',head),('long_tail',tail)]:
            relevant=actual & articles
            for k in (100,200):
                per_user.loc[u,f'{segment}_recall@{k}'] = len(set(pools[k][u][:k]) & relevant)/len(relevant) if relevant else np.nan
        for k in (100,200):
            items=pools[k][u][:k]
            per_user.loc[u,f'retrieved_head_fraction@{k}'] = sum(a in head for a in items)/len(items) if items else np.nan
            per_user.loc[u,f'retrieved_mean_log1p_count@{k}'] = np.log1p([popularity[a] for a in items]).mean() if items else np.nan
    for col in per_user.columns:
        if col.startswith(('head_recall@','long_tail_recall@','retrieved_')) or col=='unseen_target_share':
            value=per_user[col].mean()
            aggregate[col]=float(value) if pd.notna(value) else None
    aggregate['head_users']=int(per_user['head_recall@200'].notna().sum())
    aggregate['long_tail_users']=int(per_user['long_tail_recall@200'].notna().sum())
    report={'head_articles':len(head),'tail_articles':len(tail),'head_rule':f'ceil({head_fraction}*eligible), historical count desc / original ID asc',
        'unseen_target_users':unseen_users,'unseen_target_distinct_customer_article_pairs':unseen_pairs,
        'all_target_distinct_customer_article_pairs':sum(len(truth[u]) for u in per_user.index),
        'mean_per_user_unseen_target_share':aggregate['unseen_target_share'],'unseen_target_recall':0. if unseen_pairs else None,
        'historical_head_transaction_share':sum(popularity[a] for a in head)/sum(popularity.values()) if popularity else None,
        'retrieved_popularity':{}}
    for k in (100,200):
        counts=np.fromiter((popularity[a] for u in per_user.index for a in pools[k][u][:k]),dtype=np.int64)
        head_slots=sum(a in head for u in per_user.index for a in pools[k][u][:k])
        report['retrieved_popularity'][str(k)]={'slots':len(counts),'head_slot_share':head_slots/len(counts) if len(counts) else None,
            'count_mean':float(counts.mean()) if len(counts) else None,
            'count_quantiles':dict(zip(['min','p25','median','p75','max'],np.quantile(counts,[0,.25,.5,.75,1]).tolist())) if len(counts) else None,
            'mean_log1p_count':float(np.log1p(counts).mean()) if len(counts) else None}
    return report
