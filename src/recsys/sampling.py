"""Exact marginal item frequencies for uniformly shuffled training purchase rows."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from recsys.folds import IDMap


@dataclass(frozen=True)
class ArticleSampling:
    """Index-aligned fixed Q. Zero-count slots have neutral log storage, never valid lookup.

    No smoothing/clipping or assumption that an item is sampled uniformly. The
    estimator accepts the actual pair population; weighted/resampled loaders need
    another explicitly justified estimator and must not reuse this distribution.
    """
    article_ids: tuple[str, ...]
    counts: torch.Tensor
    probabilities: torch.Tensor
    log_q: torch.Tensor

    @classmethod
    def fit(cls, article_indices: torch.Tensor, article_ids: tuple[str, ...]) -> 'ArticleSampling':
        IDMap(article_ids)  # Sorted, distinct original string IDs; slot0 is not fitted.
        if article_indices.ndim != 1 or article_indices.dtype != torch.long or not len(article_indices):
            raise ValueError('Sampling requires a nonempty int64 item-index vector')
        indices = article_indices.detach().cpu()
        if (indices <= 0).any() or (indices > len(article_ids)).any():
            raise ValueError('Unknown/out-of-vocabulary training article')
        counts = torch.bincount(indices, minlength=len(article_ids)+1)
        probabilities = counts.to(torch.float64) / len(indices)
        if not torch.isfinite(probabilities).all() or not torch.isclose(probabilities.sum(),torch.tensor(1.,dtype=torch.float64)):
            raise ValueError('Invalid sampling distribution')
        logs = torch.zeros_like(probabilities)
        positive = counts > 0
        logs[positive] = probabilities[positive].log()  # Never evaluate log(0).
        return cls(article_ids,counts,probabilities,logs.to(torch.float32))

    def to(self, device: str) -> 'ArticleSampling':
        return ArticleSampling(self.article_ids,self.counts.to(device),self.probabilities.to(device),self.log_q.to(device))

    def batch_log_q(self, items: torch.Tensor) -> torch.Tensor:
        if items.ndim != 1 or items.dtype != torch.long or items.device != self.log_q.device:
            raise ValueError('Sampling lookup requires a same-device (B,) int64 tensor')
        if (items <= 0).any() or (items >= len(self.counts)).any():
            raise ValueError('Unknown/out-of-vocabulary sampling lookup')
        if (self.counts[items] <= 0).any():
            raise ValueError('Cannot correct a zero-probability article')
        return self.log_q[items]

    def fingerprint(self) -> str:
        digest = hashlib.sha256(json.dumps(self.article_ids).encode())
        digest.update(self.counts.detach().cpu().numpy().tobytes())
        return digest.hexdigest()

    def summary(self) -> dict:
        q = self.probabilities[self.counts > 0]
        return {'training_pairs':int(self.counts.sum()),'positive_articles':len(q),
                'zero_count_known_articles':int((self.counts[1:]==0).sum()),'unknown_count':int(self.counts[0]),
                'probability_sum':float(q.sum()),'minimum_positive_q':float(q.min()),'maximum_q':float(q.max()),
                'smoothing':False,'clipping':False,'sampler':'uniform purchase rows, shuffled without replacement',
                'sha256':self.fingerprint()}

    def save(self, path: Path, identity: dict) -> None:
        np.savez_compressed(path,article_ids=np.asarray(self.article_ids),counts=self.counts.cpu().numpy(),
            probabilities=self.probabilities.cpu().numpy(),log_q=self.log_q.cpu().numpy(),
            identity=json.dumps(identity,sort_keys=True),sha256=self.fingerprint())
