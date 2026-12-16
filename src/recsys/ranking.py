"""R6 grouped model fitting, artifact guards and label-free Stage2 scoring."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

from recsys.features import FEATURES,FEATURE_GROUPS,feature_matrix,development_week


@dataclass
class GroupedData:
    frame: pd.DataFrame
    X: np.ndarray
    y: np.ndarray
    groups: np.ndarray


def validate_groups(frame: pd.DataFrame,groups: np.ndarray) -> None:
    if len(frame)==0 or groups.ndim!=1 or not np.issubdtype(groups.dtype,np.integer) or (groups<=0).any() or int(groups.sum())!=len(frame):
        raise ValueError('Group sizes must cover nonempty rows exactly')
    weeks=frame.label_week.to_numpy();users=frame.customer_id.to_numpy()
    starts=np.flatnonzero(np.r_[True,(weeks[1:]!=weeks[:-1]) | (users[1:]!=users[:-1])])
    expected=np.diff(np.r_[starts,len(frame)])
    if not np.array_equal(groups,expected):raise ValueError('Groups differ from contiguous row order')
    keys=pd.MultiIndex.from_arrays([weeks[starts],users[starts]])
    if not keys.is_unique:raise ValueError('A customer-week group is noncontiguous')


def prepare_groups(frame: pd.DataFrame,columns: tuple[str,...]=FEATURES,*,informative_only=False) -> GroupedData:
    if frame.duplicated(['label_week','customer_id','article_id']).any():raise ValueError('Duplicate customer-week candidate')
    if 'label' not in frame or not frame.label.isin([0,1]).all():raise ValueError('Binary labels required')
    for week in frame.label_week.unique():development_week(int(week))
    selected=frame
    if informative_only:
        grouped=frame.groupby(['label_week','customer_id'],observed=True)['label']
        total=grouped.transform('sum');size=grouped.transform('size')
        selected=frame[(total>0)&(total<size)&(size>1)]
    ordered=selected.sort_values(['label_week','customer_id','article_id'],kind='stable').reset_index(drop=True)
    groups=ordered.groupby(['label_week','customer_id'],observed=True,sort=False).size().to_numpy(dtype=np.int32)
    validate_groups(ordered,groups)
    return GroupedData(ordered,feature_matrix(ordered,columns),ordered.label.to_numpy(dtype=np.int32),groups)


def group_statistics(frame):
    counts=frame.groupby(['label_week','customer_id'],observed=True).label.agg(['size','sum'])
    return {'rows':len(frame),'groups':len(counts),'zero_positive_groups':int((counts['sum']==0).sum()),
        'all_positive_groups':int((counts['sum']==counts['size']).sum()),'singleton_groups':int((counts['size']==1).sum())}


def train_booster(train: pd.DataFrame,valid: pd.DataFrame,method: str,config: dict,columns: tuple[str,...]=FEATURES):
    import lightgbm as lgb
    if method not in ('binary','lambdarank'):raise ValueError('Unsupported supervised objective')
    if max(train.label_week)>=min(valid.label_week):raise ValueError('Ranker training labels must precede validation week')
    start=time.perf_counter()
    training=prepare_groups(train,columns,informative_only=method=='lambdarank')
    validation=prepare_groups(valid[valid.user_known>0],columns,informative_only=True)
    parameters={**config['lightgbm'],'objective':method,'metric':['ndcg','binary_logloss'] if method=='binary' else 'ndcg','eval_at':[12],
        'seed':config['seed'],'data_random_seed':config['seed'],'feature_fraction_seed':config['seed'],
        'num_threads':config['threads'],'deterministic':True,'force_col_wise':True,'verbosity':-1,'label_gain':[0,1]}
    dtrain=lgb.Dataset(training.X,label=training.y,group=training.groups,feature_name=list(columns),free_raw_data=True)
    dvalid=lgb.Dataset(validation.X,label=validation.y,group=validation.groups,reference=dtrain,feature_name=list(columns),free_raw_data=True)
    curves={}
    booster=lgb.train(parameters,dtrain,num_boost_round=config['num_boost_round'],valid_sets=[dtrain,dvalid],valid_names=['train','valid'],
        callbacks=[lgb.record_evaluation(curves),lgb.early_stopping(config['early_stopping_rounds'],first_metric_only=True,verbose=False)])
    info={'method':method,'parameters':parameters,'training_all':group_statistics(train),'training_used':group_statistics(training.frame),
        'validation_all':group_statistics(valid),'validation_used':group_statistics(validation.frame),
        'validation_scope':'returning customers with mixed candidate relevance; native NDCG differs from full-truth R2',
        'best_iteration':booster.best_iteration,'curves':curves,'train_seconds':time.perf_counter()-start,
        'importance':{'split':dict(zip(columns,booster.feature_importance('split').tolist())),
                      'gain':dict(zip(columns,booster.feature_importance('gain').tolist()))}}
    return booster,info


def lineage_settings(lineage: dict) -> dict:
    return {'feature_config_sha256':lineage['feature_config_sha256'],'classical_config':lineage['classical_config'],
            'subset':lineage['identity']['subset']}


def save_ranker(folder: Path,booster,info: dict,train: pd.DataFrame,validation_week: int,lineage: dict,columns: tuple[str,...]=FEATURES):
    development_week(validation_week)
    if booster.feature_name()!=list(columns) or int(train.label_week.max())>=validation_week:
        raise ValueError('Saved model features or temporal metadata differ')
    folder.mkdir(parents=True,exist_ok=False)
    booster.save_model(str(folder/'model.txt'),num_iteration=booster.best_iteration)
    meta={'schema':list(FEATURES),'model_features':list(columns),'dtype':'float32','training_label_weeks':sorted(int(w) for w in train.label_week.unique()),
        'validation_week':validation_week,'minimum_prediction_week':int(train.label_week.max())+1,
        'settings':lineage_settings(lineage),'training_sha256':hashlib.sha256(pd.util.hash_pandas_object(train,index=False).values.tobytes()).hexdigest(),
        'model_sha256':hashlib.sha256((folder/'model.txt').read_bytes()).hexdigest(),'fit':info}
    (folder/'metadata.json').write_text(json.dumps(meta,indent=2,allow_nan=False))
    return meta


class RankerArtifact:
    def __init__(self,folder: Path):
        import lightgbm as lgb
        self.folder=Path(folder);self.metadata=json.loads((self.folder/'metadata.json').read_text())
        if self.metadata['schema']!=list(FEATURES):raise ValueError('Ranker feature schema mismatch')
        if hashlib.sha256((self.folder/'model.txt').read_bytes()).hexdigest()!=self.metadata['model_sha256']:raise ValueError('Ranker model hash mismatch')
        self.model=lgb.Booster(model_file=str(self.folder/'model.txt'))
        if self.model.feature_name()!=self.metadata['model_features']:raise ValueError('Model feature names differ')

    def score(self,frame: pd.DataFrame,lineage: dict) -> np.ndarray:
        if 'label' in frame:raise ValueError('Labels forbidden at ranker inference')
        week=int(lineage['identity']['label_week']);development_week(week)
        if not frame.label_week.eq(week).all() or week<self.metadata['minimum_prediction_week']:
            raise ValueError('Ranker artifact cannot flow backwards across cutoffs')
        if lineage_settings(lineage)!=self.metadata['settings']:raise ValueError('Prediction feature/retrieval settings differ')
        X=feature_matrix(frame,tuple(self.metadata['model_features']))
        values=np.asarray(self.model.predict(X,num_threads=self.metadata['fit']['parameters']['num_threads']),dtype=np.float64)
        if values.shape!=(len(frame),) or not np.isfinite(values).all():raise ValueError('Invalid ranking scores')
        return values


def heuristic_scores(frame: pd.DataFrame) -> np.ndarray:
    decay=np.exp2(-frame.pair_last_days.fillna(np.inf).to_numpy()/7.)
    return 2*frame.pair_seen.to_numpy()+decay+1/(1+frame.pool_rank.to_numpy())


def rank_predictions(frame: pd.DataFrame,scores: np.ndarray,k: int=12) -> dict[str,list[str]]:
    if len(frame)==0:return {}
    if type(k) is not int or k<1 or len(scores)!=len(frame) or not np.isfinite(scores).all():raise ValueError('Invalid ranking request')
    if frame.duplicated(['label_week','customer_id','article_id']).any() or frame.label_week.nunique()!=1:raise ValueError('Invalid candidate groups')
    # Shared cold-start policy: original popularity candidate order, no learned preference.
    values=np.asarray(scores,dtype=np.float64).copy()
    cold=frame.user_known.to_numpy()==0;values[cold]=-frame.pool_rank.to_numpy()[cold]
    ordered=frame.assign(_rank_score=values).sort_values(['customer_id','_rank_score','article_id'],ascending=[True,False,True],kind='stable')
    chosen=ordered.groupby('customer_id',observed=True,sort=False).head(k)
    return chosen.groupby('customer_id',observed=True,sort=False).article_id.agg(list).to_dict()


class TwoStageRecommender:
    """Prediction-only interface; retrieval context contains no outcome purchases."""
    def __init__(self,context,ranker: RankerArtifact):self.context,self.ranker=context,ranker

    def recommend(self,customers: list[str],k: int=12) -> dict[str,list[str]]:
        if not customers:return {}
        tables=[]
        for start in range(0,len(customers),self.context.config['query_batch_size']):
            tables.append(self.context.build(customers[start:start+self.context.config['query_batch_size']]))
        frame=pd.concat(tables,ignore_index=True)
        return rank_predictions(frame,self.ranker.score(frame,self.context.lineage),k)
