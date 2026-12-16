"""Historical-only R6 retrieval fitting and bounded candidate scoring. No label loader."""
import hashlib
import json
from itertools import chain
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from recsys.baselines import BaselineSuite,Candidate,SourceEvidence
from recsys.candidate_export import candidate_rows
from recsys.features import FEATURES,FEATURE_GROUPS,HistoricalFeatures,development_week
from recsys.retrieval import NeuralRetriever,model_fingerprint
from recsys.sampling import ArticleSampling
from recsys.training import train_epoch
from recsys.two_tower import PurchaseDataset,TwoTower,history_identity,save_checkpoint,load_checkpoint,seed_everything


def config_digest(config: dict) -> str:
    return hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()


def fit_historical_neural(inputs,config: dict,folder: Path):
    development_week(inputs.label_week)
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'fixed.pt';policy={'neural':config['neural'],'seed':config['seed'],'policy':'fixed_epochs_no_labels'}
    if path.exists():
        model,payload=load_checkpoint(path,inputs)
        if payload['config']!=policy or payload['epoch']!=config['neural']['epochs']:
            raise ValueError('Retrieval checkpoint selection/cutoff policy mismatch')
        return model,[]
    seed_everything(config['seed'],config['threads']);cfg=config['neural']
    dataset=PurchaseDataset(inputs)
    model=TwoTower(len(inputs.customer_map.ids)+1,len(inputs.article_map.ids)+1,cfg['id_dim'],cfg['hidden_dim'],cfg['embedding_dim'])
    sampling=ArticleSampling.fit(dataset.pairs[:,1],inputs.article_map.ids)
    sampling.save(folder/'sampling.npz',history_identity(inputs))
    loader=DataLoader(dataset,batch_size=cfg['batch_size'],shuffle=True,num_workers=0,drop_last=False,generator=torch.Generator().manual_seed(config['seed']))
    optimizer=torch.optim.AdamW(model.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
    curves=[]
    for epoch in range(1,cfg['epochs']+1):
        curves.append({'epoch':epoch,**train_epoch(model,loader,optimizer,temperature=cfg['temperature'],device='cpu',
            sampling=sampling if cfg['logq_correction'] else None,audit_order=True)})
    save_checkpoint(path,model,inputs,epoch=cfg['epochs'],optimizer=optimizer,config=policy)
    (folder/'epochs.json').write_text(json.dumps(curves,indent=2))
    return model.eval(),curves


def complete_candidates(inputs, candidates: dict, k: int) -> dict:
    eligible=set(inputs.eligible_articles);fill=None;result={}
    for u,rows in candidates.items():
        chosen=[];seen=set();target=min(k,len(eligible))
        for c in rows:
            if c.article_id not in eligible:raise ValueError('Ineligible retrieval candidate')
            if c.article_id not in seen:
                chosen.append(c);seen.add(c.article_id)
            if len(chosen)==target:break
        if len(chosen)<target:
            if fill is None:
                fallback=inputs.article_popularity.sort_values(['transactions','article_id'],ascending=[False,True])
                fill=[Candidate(str(a),float(n),(SourceEvidence('fallback',rank,float(n)),)) for rank,(a,n) in enumerate(zip(fallback.article_id,fallback.transactions),1)]
            for c in fill:
                if c.article_id not in seen:
                    chosen.append(c);seen.add(c.article_id)
                if len(chosen)==target:break
        result[u]=chosen
    return result



class RetrievalContext:
    def __init__(self,inputs,config: dict,classical_config: dict,folder: Path):
        development_week(inputs.label_week)
        self.inputs,self.config=inputs,config
        self.classical=BaselineSuite(inputs,classical_config)
        self.model,self.curves=fit_historical_neural(inputs,config,folder)
        self.neural=NeuralRetriever(self.model,inputs,batch_size=config['query_batch_size'],backend='matrix')
        self.features=HistoricalFeatures(inputs,config)
        self.lineage={'identity':{k:v for k,v in history_identity(inputs).items() if k not in ('customer_ids','article_ids')},
            'neural_sha256':model_fingerprint(self.model),'neural_policy':'fixed_epochs_no_labels','neural_epochs':config['neural']['epochs'],
            'feature_config_sha256':config_digest({k:config[k] for k in ('short_days','long_days','decay_half_life','candidate_model','candidate_k','classical_profile','neural')}),
            'classical_config':classical_config,'feature_columns':list(FEATURES),'metadata_policy':inputs.metadata_policy}

    def build(self,users: list[str]) -> pd.DataFrame:
        primary=self.classical.recommend(self.config['candidate_model'],users,self.config['candidate_k'],with_provenance=True)
        primary=complete_candidates(self.inputs,primary,self.config['candidate_k'])
        neural=self.neural.recommend(users,200)
        raw=pd.DataFrame(candidate_rows(primary,neural,frozenset(self.inputs.eligible_articles)))
        out=pd.DataFrame({'customer_id':raw.customer_id,'article_id':raw.article_id,
                          'pool_rank':raw['rank'],'pool_score':raw.pool_score})
        for c in FEATURE_GROUPS['retrieval']:
            if c in raw:out[c]=raw[c]
        # Score every selected pair, not just the top200 neural shortlist.
        user_ids=self.inputs.encode_customers(users)
        with torch.inference_mode():
            U=self.model.user_tower(torch.as_tensor(user_ids)).numpy()
        vectors={u:v for u,i,v in zip(users,user_ids,U) if i>0 and np.linalg.norm(v)>1e-8}
        uindex={u:i for i,u in enumerate(users)};item_index=self.inputs.article_map.to_index
        encoded_u=np.fromiter((uindex[u] for u in out.customer_id),dtype=np.int64)
        encoded_i=np.fromiter((item_index[a]-1 for a in out.article_id),dtype=np.int64)
        cosine=np.einsum('ij,ij->i',U[encoded_u],self.neural.index.vectors[encoded_i])
        valid=out.customer_id.isin(vectors).to_numpy()
        out['neural_similarity']=np.where(valid,cosine,np.nan)
        out['neural_available']=valid.astype(float)
        out['neural_top200']=raw.from_neural_pool.to_numpy() & valid
        out=out.loc[:,['customer_id','article_id',*FEATURE_GROUPS['retrieval']]]
        return self.features.transform(out)
