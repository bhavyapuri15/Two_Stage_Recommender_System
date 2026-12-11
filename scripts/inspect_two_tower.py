"""Inspect selected R4 embeddings on training rows only; no new held-out claims."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from recsys.folds import build_dataset
from recsys.retrieval import NeuralRetriever
from recsys.runlog import log_run
from recsys.two_tower import PurchaseDataset, load_checkpoint, seed_everything

ROOT=Path(__file__).resolve().parents[1]


def mean_pair_cosine(vectors):
    rows=np.asarray(vectors,dtype=np.float64)
    if len(rows)<2:
        return None
    summed=rows.sum(axis=0)
    return float((summed@summed - np.square(rows).sum())/(len(rows)*(len(rows)-1)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    args=parser.parse_args()
    report=json.loads(args.run.read_text());config=report['config']
    if [r['label_week'] for r in report['folds']] != [9,10,11] or not config['subset']:
        raise ValueError('Only complete subset development reports are supported')
    records=[]
    seed_everything(config['seed'],config['threads'])
    for row in report['folds']:
        week=row['label_week']
        inputs=build_dataset(week,root=ROOT/config['prepared_dir'],subset=True)
        model,_=load_checkpoint(args.run.parent/f'W{week}/best.pt',inputs)
        pairs=PurchaseDataset(inputs).pairs
        positions=np.random.default_rng(config['seed']).choice(len(pairs),min(2048,len(pairs)),replace=False)
        sample=pairs[positions]
        with torch.inference_mode():
            U,V=model(sample[:,0],sample[:,1])
            permutation=torch.as_tensor(np.random.default_rng(config['seed']).permutation(len(sample)))
            valid=sample[:,1] != sample[permutation,1]
            positive=(U*V).sum(dim=1)
            different=(U*V[permutation]).sum(dim=1)[valid]
            correct=0
            for start in range(0,len(sample),128):
                end=start+128
                logits=U[start:end]@V[start:end].T
                predicted=sample[start:end,1][logits.argmax(dim=1)]
                correct+=int((predicted==sample[start:end,1]).sum())
        retriever=NeuralRetriever(model,inputs,batch_size=config['query_batch_size'])
        records.append({'label_week':week,'sampled_training_rows':len(sample),'distinct_training_customers_in_sample':int(sample[:,0].unique().numel()),
            'observed_pair_cosine_mean':float(positive.mean()),'permuted_different_item_cosine_mean':float(different.mean()),
            'permuted_valid_rows':int(valid.sum()),'training_batch128_positive_item_top1':correct/len(sample),
            'item_mean_pairwise_cosine':mean_pair_cosine(retriever.index.vectors),
            'training_user_mean_pairwise_cosine':mean_pair_cosine(U.numpy()),
            'item_coordinate_std_mean':float(retriever.index.vectors.std(axis=0).mean())})
    output={'method':'2048 uniformly sampled training records without replacement; seed42; permuted comparison excludes same target ID; top1 among contiguous sample batches of at most128; all historical item vectors for spread.',
            'warning':'Training-fit diagnostics only; neither validation performance nor causal evidence about negative sampling.','folds':records}
    (args.run.parent/'diagnostics.json').write_text(json.dumps(output,indent=2,allow_nan=False))
    log_run(ROOT,'R4 training-only embedding inspection',config,output,'Interpret alongside development metrics; no future or W12 outcomes read.')
    print(json.dumps(output,indent=2))


if __name__=='__main__':
    main()
