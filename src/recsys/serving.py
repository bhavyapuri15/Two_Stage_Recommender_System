"""Label-free serving of the R7 selected predictor; no outcome or model fitting IO."""
from dataclasses import dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import time

import pyarrow.parquet as pq

from recsys.final_system import expand_predictions, file_hash, validate_final_config

CUSTOMER_PATTERN = r'^[0-9a-f]{64}$'
ARTICLE_PATTERN = r'^[0-9]{10}$'
FILES = ('config.json', 'personal.parquet', 'fallback.json', 'eligible.parquet')


class ArtifactError(ValueError):
    """A serving bundle is absent, corrupt or incompatible with this implementation."""


def model_version(role: str, hashes: dict[str, str]) -> str:
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()[:16]
    return f'{role}-repeat-v1-{digest}'


def checked_file(folder: Path, name: str) -> Path:
    path = folder / name
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(folder.resolve()):
        raise ArtifactError(f'Missing or unsafe serving artifact: {name}')
    return path


@dataclass(frozen=True)
class Recommendation:
    customer_id: str
    model_version: str
    number_returned: int
    article_ids: list[str]
    ranking_scores: None
    fallback_used: bool
    personalized: bool
    processing_time_ms: float
    phase_timings_ms: dict[str, float]


class RecommendationService:
    """One immutable snapshot per process. Calls return fresh ordered lists."""
    def __init__(self, manifest: dict, prefixes: dict[str, list[str]], fallback: list[str], eligible: frozenset[str]):
        self.manifest = manifest
        self._prefixes, self._fallback, self._eligible = prefixes, fallback, eligible

    @classmethod
    def load(cls, folder: Path):
        start = time.perf_counter(); folder = Path(folder)
        try:
            manifest = json.loads(checked_file(folder, 'manifest.json').read_text())
            required = {'format_version','artifact_role','architecture','model_version','candidate_budget',
                'feature_schema_version','feature_schema','embedding_dimension','training_cutoff_exclusive','counts','source_provenance','files'}
            if set(manifest) != required or manifest['format_version'] != 1:
                raise ArtifactError('Unsupported serving manifest schema')
            if manifest['artifact_role'] not in ('frozen_final','historical_rebuild','synthetic_demo') or manifest['architecture'] != 'repeat_recency_with_popularity_identity_rank':
                raise ArtifactError('Unsupported serving model architecture/role')
            if manifest['candidate_budget'] != 200 or manifest['feature_schema_version'] != 'repeat-prefix-v1' or manifest['feature_schema'] != [] or manifest['embedding_dimension'] is not None:
                raise ArtifactError('Serving feature schema is incompatible')
            date.fromisoformat(manifest['training_cutoff_exclusive'])
            hashes = manifest['files']
            if set(hashes) != set(FILES) or any(not re.fullmatch(r'[0-9a-f]{64}', h) for h in hashes.values()):
                raise ArtifactError('Invalid serving checksum map')
            for name in FILES:
                if file_hash(checked_file(folder,name)) != hashes[name]:
                    raise ArtifactError(f'Serving checksum mismatch: {name}')
            if manifest['model_version'] != model_version(manifest['artifact_role'],hashes):
                raise ArtifactError('Serving model version mismatch')
            config = json.loads((folder/'config.json').read_text()); validate_final_config(config)
            if manifest['artifact_role'] == 'frozen_final':
                provenance = manifest['source_provenance']
                if provenance['config_sha256'] != hashes['config.json'] or provenance['prediction_hashes']['personal.parquet'] != hashes['personal.parquet'] or provenance['prediction_hashes']['fallback.json'] != hashes['fallback.json']:
                    raise ArtifactError('Frozen prediction provenance mismatch')
            catalogue = pq.ParquetFile(folder/'eligible.parquet').read()
            if catalogue.column_names != ['article_id']:
                raise ArtifactError('Invalid eligible catalogue columns')
            articles = catalogue.column('article_id').to_pylist()
            if not articles or any(not isinstance(a,str) or not re.fullmatch(ARTICLE_PATTERN,a) for a in articles) or articles != sorted(set(articles)):
                raise ArtifactError('Eligible catalogue requires sorted unique fixed-width IDs')
            canonical = {a:a for a in articles}; eligible = frozenset(articles)
            fallback = json.loads((folder/'fallback.json').read_text())
            if set(fallback) != {'articles'}: raise ArtifactError('Invalid fallback schema')
            fallback = fallback['articles']
            if not isinstance(fallback,list) or len(fallback) != min(200,len(eligible)) or len(fallback) != len(set(fallback)) or not set(fallback) <= eligible:
                raise ArtifactError('Invalid fallback eligibility/uniqueness/budget')
            personal = pq.ParquetFile(folder/'personal.parquet').read()
            if personal.column_names != ['customer_id','prefix_articles']:
                raise ArtifactError('Invalid personalized prefix schema')
            prefixes = {}
            for row in personal.to_pylist():
                u, items = row['customer_id'], row['prefix_articles']
                if not isinstance(u,str) or not re.fullmatch(CUSTOMER_PATTERN,u) or u in prefixes:
                    raise ArtifactError('Invalid or duplicated customer ID in serving prefixes')
                if not isinstance(items,list) or not 1 <= len(items) <= 200 or len(items) != len(set(items)) or not set(items) <= eligible:
                    raise ArtifactError('Invalid personalized prefix eligibility/uniqueness/budget')
                prefixes[u] = [canonical[a] for a in items]
            if manifest['counts'] != {'personalized_customers':len(prefixes),'eligible_articles':len(eligible)}:
                raise ArtifactError('Serving artifact counts differ from manifest')
            service = cls(manifest,prefixes,[canonical[a] for a in fallback],eligible)
            service.startup_seconds = time.perf_counter()-start
            return service
        except ArtifactError:
            raise
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ArtifactError(f'Cannot load serving bundle ({type(exc).__name__}); check configured path and schema') from exc

    def recommend(self, customer_ids: list[str], k: int=12) -> list[Recommendation]:
        if not 1 <= len(customer_ids) <= 100 or len(customer_ids) != len(set(customer_ids)):
            raise ValueError('Expected1..100 distinct customer IDs')
        if any(not isinstance(u,str) or not re.fullmatch(CUSTOMER_PATTERN,u) for u in customer_ids):
            raise ValueError('Customer IDs must be64 lowercase hexadecimal characters')
        if type(k) is not int or not 1 <= k <= 200:raise ValueError('k must be1..200')
        start=time.perf_counter()
        prefix_lengths={u:len(self._prefixes.get(u,())) for u in customer_ids}
        lookup_ms=(time.perf_counter()-start)*1000
        tick=time.perf_counter()
        ranked=expand_predictions(self._prefixes,self._fallback,customer_ids,k)
        retrieve_rank_ms=(time.perf_counter()-tick)*1000
        elapsed=(time.perf_counter()-start)*1000
        phases={'customer_lookup':lookup_ms,'candidate_completion_and_topk':retrieve_rank_ms,
                'feature_generation':0.0,'learned_ranking':0.0}
        return [Recommendation(u,self.manifest['model_version'],len(ranked[u]),ranked[u],None,
                prefix_lengths[u]<len(ranked[u]),prefix_lengths[u]>0,elapsed,phases) for u in customer_ids]

    def model_info(self) -> dict:
        return {k:self.manifest[k] for k in ('architecture','artifact_role','model_version','candidate_budget',
            'embedding_dimension','feature_schema_version','feature_schema','training_cutoff_exclusive')}
