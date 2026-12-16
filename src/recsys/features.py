"""R6 numeric features at one label-week cutoff; this module never reads outcomes."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from recsys.folds import PredictionInputs,GroundTruth,FinalTestAccessError,evaluation_population

SOURCES=('recent','decayed','repeat','cosine','cooccurrence','fallback')
FEATURE_GROUPS={
    'retrieval':('pool_rank','pool_score',*[n for s in SOURCES for n in (f'from_{s}',f'{s}_rank',f'{s}_score')],
                 'neural_similarity','neural_available','neural_top200'),
    'customer':('user_count','user_unique_articles','user_price_mean','user_frequency_per_week','user_last_days','user_recent_short','user_recent_long','user_known'),
    'article':('item_count','item_unique_buyers','item_price_mean','item_last_days','item_recent_short','item_recent_long','item_decayed_count'),
    'interaction':('pair_count','pair_last_days','pair_recent_short','pair_recent_long','pair_seen'),
    'price':('price_difference','price_ratio')}
FEATURES=tuple(n for fields in FEATURE_GROUPS.values() for n in fields)
META=('customer_id','article_id','label_week')


def development_week(week: int) -> None:
    if week==12:raise FinalTestAccessError('W12 is sealed until the frozen R7 evaluation')
    if type(week) is not int or not 2<=week<=11:raise ValueError('Invalid development label week')


def feature_matrix(frame: pd.DataFrame, columns: tuple[str,...]=FEATURES) -> np.ndarray:
    if len(set(columns))!=len(columns) or not set(columns)<=set(FEATURES):
        raise ValueError('Unknown, duplicate, identifier or label feature')
    if tuple(c for c in frame.columns if c in FEATURES)!=FEATURES:
        raise ValueError('Feature schema/order differs from training')
    unexpected=set(frame.columns)-set(META)-set(FEATURES)-{'label'}
    if unexpected:raise ValueError(f'Unexpected feature-table fields: {sorted(unexpected)}')
    if any(frame[c].dtype!=np.dtype('float32') for c in FEATURES):raise ValueError('Features must be float32')
    X=frame.loc[:,list(columns)].to_numpy(dtype=np.float32)
    if np.isinf(X).any():raise ValueError('Infinite feature')
    return np.ascontiguousarray(X)


class HistoricalFeatures:
    def __init__(self, inputs: PredictionInputs, config: dict):
        development_week(inputs.label_week)
        dates=pd.to_datetime(inputs.history['t_dat'])
        if (dates>=pd.Timestamp(inputs.cutoff)).any() or (inputs.history['week']>=inputs.label_week).any():
            raise ValueError('Features require strictly pre-cutoff history')
        self.inputs,self.config=inputs,config
        h=inputs.history.copy()
        h['_age']=(pd.Timestamp(inputs.cutoff)-dates).dt.days.astype('float64')
        if len(h) and (h['_age']<1).any():raise ValueError('Invalid history age')
        h['_decay']=np.exp2(-h['_age']/config['decay_half_life'])
        self.users=h.groupby('customer_id',observed=True).agg(user_count=('article_id','size'),
            user_unique_articles=('article_id','nunique'),user_price_mean=('price','mean'),user_last_days=('_age','min'))
        self.users['user_frequency_per_week']=self.users['user_count']/(inputs.label_week-1)
        self.users['user_known']=1.
        self.items=h.groupby('article_id',observed=True).agg(item_count=('customer_id','size'),
            item_unique_buyers=('customer_id','nunique'),item_price_mean=('price','mean'),item_last_days=('_age','min'),item_decayed_count=('_decay','sum'))
        self.pairs=h.groupby(['customer_id','article_id'],observed=True).agg(pair_count=('price','size'),pair_last_days=('_age','min'))
        self.pairs['pair_seen']=1.
        for suffix,days in [('short',config['short_days']),('long',config['long_days'])]:
            recent=h[h['_age']<=days]
            for table,keys,prefix in [(self.users,'customer_id','user'),(self.items,'article_id','item'),(self.pairs,['customer_id','article_id'],'pair')]:
                table[f'{prefix}_recent_{suffix}']=recent.groupby(keys,observed=True).size().reindex(table.index,fill_value=0)
        for table in (self.users,self.items,self.pairs):
            for c in table.columns:table[c]=table[c].astype('float32')

    def transform(self, candidates: pd.DataFrame) -> pd.DataFrame:
        expected={'customer_id','article_id',*FEATURE_GROUPS['retrieval']}
        if set(candidates.columns)!=expected:raise ValueError('Invalid prediction-side candidate columns; labels are forbidden')
        if candidates.duplicated(['customer_id','article_id']).any():raise ValueError('Duplicate candidate pair')
        if not candidates['article_id'].isin(self.inputs.eligible_articles).all():raise ValueError('Ineligible candidate')
        result=candidates.copy();result['_order']=np.arange(len(result))
        for table,keys in [(self.users,['customer_id']),(self.items,['article_id']),(self.pairs,['customer_id','article_id'])]:
            result=result.merge(table.reset_index(),on=keys,how='left',validate='many_to_one',sort=False)
            if len(result)!=len(candidates):raise AssertionError('Feature join changed row count')
        result=result.sort_values('_order',kind='stable').drop(columns='_order').reset_index(drop=True)
        zeros=('user_count','user_unique_articles','user_frequency_per_week','user_known','user_recent_short','user_recent_long',
               'pair_count','pair_recent_short','pair_recent_long','pair_seen')
        result[list(zeros)]=result[list(zeros)].fillna(0.)
        result['price_difference']=result['item_price_mean']-result['user_price_mean']
        result['price_ratio']=result['item_price_mean']/result['user_price_mean'].where(result['user_price_mean']>0)
        result['label_week']=np.uint8(self.inputs.label_week)
        result=result.loc[:,[*META,*FEATURES]]
        for c in ('customer_id','article_id'):result[c]=result[c].astype('string[pyarrow]')
        for c in FEATURES:result[c]=result[c].astype('float32')
        if np.isinf(result[list(FEATURES)].to_numpy()).any():raise ValueError('Nonfinite feature transformation')
        return result


def attach_relevance(frame: pd.DataFrame, inputs: PredictionInputs, labels: GroundTruth) -> pd.DataFrame:
    evaluation_population(inputs,labels)  # Metadata/cutoff agreement; labels remain evaluation-side.
    if 'label' in frame or frame.duplicated(list(META)).any():raise ValueError('Duplicate or already-labelled candidates')
    if not frame['label_week'].eq(labels.label_week).all():raise ValueError('Label week differs')
    positive=labels.purchases[['customer_id','article_id']].drop_duplicates().assign(label=np.uint8(1))
    out=frame.merge(positive,on=['customer_id','article_id'],how='left',validate='one_to_one',sort=False)
    if len(out)!=len(frame):raise AssertionError('Labels inserted candidate rows')
    out['label']=out['label'].fillna(0).astype('uint8')
    return out


def dataset_statistics(frame: pd.DataFrame, labels: GroundTruth) -> dict:
    groups=frame.groupby(['label_week','customer_id'],observed=True)['label'].agg(['size','sum'])
    full_sizes={u:len(items) for u,items in labels.articles_by_customer.items()}
    # Diagnostic ceilings only; actual predictions never receive these labels.
    relevant=groups['sum'].to_numpy();g=np.array([full_sizes[u] for w,u in groups.index])
    m=np.minimum(12,relevant)
    return {'users':len(groups),'pairs':len(frame),'positive_labels':int(frame.label.sum()),'negative_labels':int(len(frame)-frame.label.sum()),
        'positive_proportion':float(frame.label.mean()),'no_positive_groups':int((groups['sum']==0).sum()),
        'candidate_recall_ceiling':float(np.mean(relevant/g)),'oracle_map@12':float(np.mean(m/np.minimum(12,g))),
        'oracle_recall@12':float(np.mean(m/g)),'feature_count':len(FEATURES),
        'missing_features':{c:int(frame[c].isna().sum()) for c in FEATURES},'dtypes':{c:str(frame[c].dtype) for c in frame.columns},
        'memory_bytes':int(frame.memory_usage(deep=True).sum())}
