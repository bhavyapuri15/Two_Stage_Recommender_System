"""Bounded, label-free R5 candidate feature export for later cutoff-correct ranking."""
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from recsys.baselines import Candidate, SourceEvidence
from recsys.retrieval import combine_candidates
from recsys.two_tower import history_identity

SOURCES=('repeat','cosine','cooccurrence','decayed','recent','fallback','neural','classical_hybrid')
SCHEMA=pa.schema([('customer_id',pa.string()),('article_id',pa.string()),('rank',pa.int16()),('pool_score',pa.float64()),
    ('provenance',pa.list_(pa.struct([('source',pa.string()),('rank',pa.int32()),('score',pa.float64())]))),
    ('from_neural_pool',pa.bool_()),('neural_similarity',pa.float64()),('neural_fallback',pa.bool_()),
    *[(name,typ) for source in SOURCES for name,typ in [(f'from_{source}',pa.bool_()),(f'{source}_rank',pa.int32()),(f'{source}_score',pa.float64())]]])


def candidate_rows(users: dict[str,list[Candidate]], neural: dict[str,list[Candidate]], eligible: frozenset[str]):
    rows=[]
    for u,candidates in users.items():
        if len(candidates)>200 or len({c.article_id for c in candidates})!=len(candidates):
            raise ValueError('Candidate output must have at most200 unique items')
        neural_map={c.article_id:c for c in neural[u]}
        for rank,candidate in enumerate(candidates,start=1):
            if candidate.article_id not in eligible:
                raise ValueError('Cannot export an ineligible candidate')
            record={name:None for name in SCHEMA.names}
            record.update({f'from_{source}':False for source in SOURCES})
            record.update(customer_id=u,article_id=candidate.article_id,rank=rank,pool_score=candidate.score,
                from_neural_pool=candidate.article_id in neural_map,neural_fallback=False)
            record['provenance']=[{'source':e.source,'rank':e.rank,'score':e.score} for e in candidate.provenance]
            for source in candidate.provenance:
                if source.source not in SOURCES:
                    raise ValueError('Unrecognized source evidence')
                record[f'from_{source.source}']=True
                if record[f'{source.source}_rank'] is None:
                    record[f'{source.source}_rank']=source.rank;record[f'{source.source}_score']=source.score
            if candidate.article_id in neural_map:
                matches=[s for s in neural_map[candidate.article_id].provenance if s.source=='neural']
                record['neural_similarity']=matches[0].score if matches else None
                record['neural_fallback']=not bool(matches)
            rows.append(record)
    return rows


def export_candidates(folder: Path, retriever, classical, users: list[str], *, logq_correction: bool, batch_size: int=128):
    counts={'neural':0,'combined':0}
    eligible=frozenset(retriever.inputs.eligible_articles)
    writers={name:pq.ParquetWriter(folder/f'{name}-candidates.parquet',SCHEMA,compression='zstd',use_dictionary=True) for name in counts}
    try:
        for start in range(0,len(users),batch_size):
            batch=users[start:start+batch_size]
            neural=retriever.recommend(batch,200)
            historical=classical.recommend('hybrid',batch,200,with_provenance=True)
            historical={u:[Candidate(c.article_id,c.score,c.provenance+(SourceEvidence('classical_hybrid',rank,c.score),))
                for rank,c in enumerate(row,start=1)] for u,row in historical.items()}
            combined={u:combine_candidates(historical[u],neural[u],200) for u in batch}
            for name,pool in [('neural',neural),('combined',combined)]:
                rows=candidate_rows(pool,neural,eligible)
                writers[name].write_table(pa.Table.from_pylist(rows,schema=SCHEMA));counts[name]+=len(rows)
    finally:
        for writer in writers.values():writer.close()
    identity=history_identity(retriever.inputs)
    # Map lists remain in checkpoint/Q files; compact sidecar explicitly binds this export.
    identity={k:v for k,v in identity.items() if k not in ('customer_ids','article_ids')}
    from recsys.retrieval import model_fingerprint
    (folder/'candidate-identity.json').write_text(json.dumps({'identity':identity,'model_sha256':model_fingerprint(retriever.model),
        'logq_correction':logq_correction,'budget':200,'rows':counts,
        'warning':'No labels included. Rebuild each R6 training label cutoff; later-fold artifacts cannot flow backward.'},indent=2))
    return counts
