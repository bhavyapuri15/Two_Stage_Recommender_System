"""R4 ID-only reference and optional explicit training-only feature interfaces."""
from dataclasses import dataclass
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import Dataset

from recsys.folds import PredictionInputs
from recsys.metrics import positive_integer


def seed_everything(seed: int, threads: int = 4) -> None:
    if type(seed) is not int or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    positive_integer(threads, 'threads')
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)


def history_identity(inputs: PredictionInputs) -> dict:
    """Exact input identity prevents stale model/index reuse across folds or populations."""
    return {'label_week': inputs.label_week, 'cutoff': str(inputs.cutoff), 'subset': inputs.subset,
            'history_sha256': hashlib.sha256(pd.util.hash_pandas_object(inputs.history, index=False).values.tobytes()).hexdigest(),
            'customer_ids': list(inputs.customer_map.ids), 'article_ids': list(inputs.article_map.ids)}


class PurchaseDataset(Dataset):
    """One equally sampled historical purchase per row; no behavioural feature lookups.

    Only (customer_index, article_index) is supplied. Parameters can learn from all
    permitted training rows, but no target/future history summary is an input.
    Duplicate purchase records remain examples; unknown indices are rejected here.
    """
    def __init__(self, inputs: PredictionInputs):
        history = inputs.history
        if (pd.to_datetime(history['t_dat']) >= pd.Timestamp(inputs.cutoff)).any():
            raise ValueError('Training targets must be strictly before fold cutoff')
        users = inputs.customer_map.encode(history['customer_id'])
        items = inputs.article_map.encode(history['article_id'])
        if (users == 0).any() or (items == 0).any():
            raise ValueError('Training examples contain unknown indices')
        self.pairs = torch.from_numpy(np.column_stack([users, items])).long()

    def __len__(self) -> int:
        return len(self.pairs)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        return self.pairs[index, 0], self.pairs[index, 1]


@dataclass
class FeaturePreprocessor:
    """Optional preprocessing only: caller must separately certify historical availability.

    Fit exclusively on supplied training rows; categories reserve 0 for unknown or
    missing. Numeric missing values use training mean plus an explicit missing flag.
    Reference training does not enable this interface or load static metadata.
    """
    categories: dict[str, tuple[str, ...]]
    numerical: dict[str, tuple[float, float]]

    @classmethod
    def fit(cls, frame: pd.DataFrame, categorical: list[str], numerical: list[str]):
        if len(set(categorical + numerical)) != len(categorical + numerical):
            raise ValueError('Feature names must be distinct')
        cats = {c: tuple(sorted(frame[c].dropna().astype(str).unique())) for c in categorical}
        stats = {}
        for c in numerical:
            values = pd.to_numeric(frame[c], errors='raise').to_numpy(dtype=float, na_value=np.nan)
            if np.isinf(values).any():
                raise ValueError('Infinite numerical feature')
            valid = values[~np.isnan(values)]
            mean, scale = (float(valid.mean()), float(valid.std())) if len(valid) else (0., 1.)
            stats[c] = (mean, scale if scale > 0 else 1.)
        return cls(cats, stats)

    def transform(self, frame: pd.DataFrame) -> tuple[torch.Tensor, torch.Tensor]:
        categorical = []
        for c, vocab in self.categories.items():
            mapping = {v: i for i, v in enumerate(vocab, start=1)}
            categorical.append(frame[c].astype('string').map(mapping).fillna(0).to_numpy(dtype=np.int64))
        numeric = []
        for c, (mean, scale) in self.numerical.items():
            values = pd.to_numeric(frame[c], errors='raise').to_numpy(dtype=float, na_value=np.nan)
            if np.isinf(values).any():
                raise ValueError('Infinite numerical feature')
            missing = np.isnan(values)
            numeric.extend([(np.where(missing, mean, values) - mean)/scale, missing.astype(float)])
        cats = np.column_stack(categorical) if categorical else np.empty((len(frame), 0), dtype=np.int64)
        numbers = np.column_stack(numeric).astype(np.float32) if numeric else np.empty((len(frame), 0), dtype=np.float32)
        return torch.from_numpy(cats), torch.from_numpy(numbers)


class Tower(nn.Module):
    """(B,) IDs + optional (B,C) category IDs and (B,F) numbers -> (B,D) unit vectors."""
    def __init__(self, vocabulary_size: int, id_dim: int, hidden_dim: int, output_dim: int,
                 category_sizes: tuple[int, ...] = (), numeric_dim: int = 0):
        super().__init__()
        for value in (vocabulary_size, id_dim, hidden_dim, output_dim, *category_sizes):
            positive_integer(value)
        if type(numeric_dim) is not int or numeric_dim < 0:
            raise ValueError('numeric_dim must be nonnegative')
        self.id_embedding = nn.Embedding(vocabulary_size, id_dim, padding_idx=0)
        self.categories = nn.ModuleList(nn.Embedding(size, min(8, id_dim), padding_idx=0) for size in category_sizes)
        self.numeric_dim = numeric_dim
        width = id_dim + len(category_sizes)*min(8, id_dim) + numeric_dim
        self.mlp = nn.Sequential(nn.Linear(width, hidden_dim), nn.ReLU(), nn.Linear(hidden_dim, output_dim))

    def forward(self, ids: torch.Tensor, categorical: torch.Tensor | None = None,
                numerical: torch.Tensor | None = None) -> torch.Tensor:
        if ids.ndim != 1 or ids.dtype != torch.long:
            raise ValueError('IDs must be a (B,) int64 tensor')
        values = [self.id_embedding(ids)]
        if self.categories:
            if categorical is None or categorical.shape != (len(ids), len(self.categories)):
                raise ValueError('Missing/invalid categorical tensor')
            values.extend(layer(categorical[:, i]) for i, layer in enumerate(self.categories))
        elif categorical is not None and categorical.shape != (len(ids), 0):
            raise ValueError('Unexpected categorical features')
        if self.numeric_dim:
            if numerical is None or numerical.shape != (len(ids), self.numeric_dim) or not torch.isfinite(numerical).all():
                raise ValueError('Missing/invalid numerical tensor')
            values.append(numerical)
        elif numerical is not None and numerical.shape != (len(ids), 0):
            raise ValueError('Unexpected numerical features')
        return F.normalize(self.mlp(torch.cat(values, dim=1)), p=2, dim=1, eps=1e-12)


class TwoTower(nn.Module):
    def __init__(self, customers: int, articles: int, id_dim: int = 64, hidden_dim: int = 64, embedding_dim: int = 64,
                 user_category_sizes: tuple[int, ...] = (), item_category_sizes: tuple[int, ...] = (),
                 user_numeric_dim: int = 0, item_numeric_dim: int = 0):
        super().__init__()
        self.architecture = dict(customers=customers, articles=articles, id_dim=id_dim,
                                 hidden_dim=hidden_dim, embedding_dim=embedding_dim, user_category_sizes=user_category_sizes,
                                 item_category_sizes=item_category_sizes, user_numeric_dim=user_numeric_dim, item_numeric_dim=item_numeric_dim)
        self.user_tower = Tower(customers, id_dim, hidden_dim, embedding_dim, user_category_sizes, user_numeric_dim)
        self.item_tower = Tower(articles, id_dim, hidden_dim, embedding_dim, item_category_sizes, item_numeric_dim)

    def forward(self, users: torch.Tensor, items: torch.Tensor, *, user_features: dict | None = None,
                item_features: dict | None = None) -> tuple[torch.Tensor, torch.Tensor]:
        return self.user_tower(users, **(user_features or {})), self.item_tower(items, **(item_features or {}))


def in_batch_logits(users: torch.Tensor, items: torch.Tensor, item_ids: torch.Tensor,
                    temperature: float = .1, *, item_log_q: torch.Tensor | None = None) -> torch.Tensor:
    """(B,D) towers -> masked (B,B) logits; optional (B,) column logQ, applied once.

    Q is fixed training-row sampling probability, not a learned tensor. Masking
    excludes only duplicate copies of the target item, preserving R4's policy.
    """
    if isinstance(temperature, bool) or not np.isfinite(temperature) or temperature <= 0:
        raise ValueError('temperature must be positive and finite')
    if users.ndim != 2 or users.shape != items.shape or len(users) == 0 or item_ids.shape != (len(users),) or item_ids.dtype != torch.long:
        raise ValueError('Invalid in-batch tensor shapes/types')
    if users.device != items.device or item_ids.device != users.device:
        raise ValueError('In-batch tensors must share a device')
    if not torch.isfinite(users).all() or not torch.isfinite(items).all():
        raise ValueError('Nonfinite embeddings')
    if (item_ids <= 0).any():
        raise ValueError('Training item IDs must be known, positive indices')
    logits = users @ items.T / temperature
    if item_log_q is not None:
        if item_log_q.shape != (len(users),) or not item_log_q.is_floating_point() or item_log_q.device != logits.device:
            raise ValueError('logQ must be a same-device floating (B,) tensor')
        if item_log_q.requires_grad or not torch.isfinite(item_log_q).all() or (item_log_q > 0).any():
            raise ValueError('logQ must be fixed, finite and nonpositive')
        logits = logits - item_log_q.to(logits.dtype)[None, :]
    if not torch.isfinite(logits).all():
        raise FloatingPointError('Nonfinite unmasked logits; check temperature/logQ')
    same_item = item_ids[:, None].eq(item_ids[None, :])
    same_item.fill_diagonal_(False)
    return logits.masked_fill(same_item, -torch.inf)


def in_batch_loss(users: torch.Tensor, items: torch.Tensor, item_ids: torch.Tensor,
                  temperature: float = .1, *, item_log_q: torch.Tensor | None = None) -> tuple[torch.Tensor, bool]:
    """Diagonal CE; no other-positive masking. All-same-item batches skip AdamW.

    Omitting item_log_q preserves R4. Correction changes training only; retrieval
    still scores unit-vector dot products without subtracting logQ a second time.
    """
    logits = in_batch_logits(users,items,item_ids,temperature,item_log_q=item_log_q)
    if torch.unique(item_ids).numel() < 2:
        return (users.sum() + items.sum()) * 0, True
    return F.cross_entropy(logits, torch.arange(len(users), device=users.device)), False


def save_checkpoint(path: Path, model: TwoTower, inputs: PredictionInputs, *, epoch: int,
                    optimizer=None, config: dict | None = None) -> None:
    torch.save({'architecture': model.architecture, 'state_dict': {k: v.detach().cpu() for k, v in model.state_dict().items()},
                'identity': history_identity(inputs), 'epoch': epoch, 'config': config or {},
                'optimizer_state': optimizer.state_dict() if optimizer else None}, path)


def load_checkpoint(path: Path, inputs: PredictionInputs) -> tuple[TwoTower, dict]:
    payload = torch.load(path, map_location='cpu', weights_only=True)
    if payload['identity'] != history_identity(inputs):
        raise ValueError('Checkpoint history/fold/vocabulary mismatch')
    model = TwoTower(**payload['architecture'])
    model.load_state_dict(payload['state_dict'])
    model.eval()
    return model, payload
