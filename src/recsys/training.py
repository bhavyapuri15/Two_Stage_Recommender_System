"""Small explicit R4 optimization loop shared by CPU and GPU entry points."""
import hashlib
import math
import time

import torch
from torch.utils.data import DataLoader

from recsys.metrics import positive_integer
from recsys.sampling import ArticleSampling
from recsys.two_tower import TwoTower, in_batch_loss, seed_everything


def train_epoch(model: TwoTower, loader: DataLoader, optimizer, *, temperature: float, device: str,
                sampling: ArticleSampling | None = None, audit_order: bool = False) -> dict:
    model.train()
    started = time.perf_counter()
    total, trained, skipped, seen = 0., 0, 0, 0
    order = hashlib.sha256() if audit_order else None
    for users, items in loader:
        if order is not None:
            order.update(torch.stack([users,items],dim=1).numpy().tobytes())
        users, items = users.to(device), items.to(device)
        seen += len(users)
        optimizer.zero_grad(set_to_none=True)
        U, V = model(users, items)
        loss, insufficient = in_batch_loss(U, V, items, temperature,
                                           item_log_q=sampling.batch_log_q(items) if sampling is not None else None)
        if insufficient:
            skipped += len(users)
            continue  # Even AdamW weight decay must not update an unlearnable batch.
        if not torch.isfinite(loss):
            raise FloatingPointError('Nonfinite training loss')
        loss.backward()
        if any(p.grad is not None and not torch.isfinite(p.grad).all() for p in model.parameters()):
            raise FloatingPointError('Nonfinite gradient')
        optimizer.step()
        total += float(loss.detach()) * len(users)
        trained += len(users)
    if not trained:
        raise ValueError('No training batch had at least two distinct articles')
    return {'batch_order_sha256':order.hexdigest() if order is not None else None, 'loss': total/trained, 'seen_records': seen, 'trained_records': trained,
            'skipped_records': skipped, 'train_seconds': time.perf_counter()-started}


def overfit_diagnostic() -> dict:
    """Synthetic learnability check, never evidence of recommendation generalization."""
    seed_everything(7, 1)
    model = TwoTower(9,9,16,24,8)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.02, weight_decay=0)
    ids = torch.arange(1,9)
    before = model.user_tower.id_embedding.weight.detach().clone()
    losses, first_gradient = [], None
    for step in range(160):
        model.train(); optimizer.zero_grad(set_to_none=True)
        U,V = model(ids,ids)
        loss, skipped = in_batch_loss(U,V,ids,.2)
        if skipped or not torch.isfinite(loss):
            raise AssertionError('Toy loss invalid')
        loss.backward()
        if any(p.grad is not None and not torch.isfinite(p.grad).all() for p in model.parameters()):
            raise AssertionError('Toy gradients invalid')
        if step == 0:
            first_gradient = float(model.user_tower.id_embedding.weight.grad[1:].abs().sum())
        optimizer.step(); losses.append(float(loss.detach()))
    model.eval()
    with torch.inference_mode():
        U,V = model(ids,ids)
        accuracy = float(((U@V.T).argmax(dim=1) == torch.arange(8)).float().mean())
    changed = not torch.equal(before,model.user_tower.id_embedding.weight)
    if not (losses[-1] < losses[0]*.1 and accuracy == 1 and first_gradient > 0 and changed):
        raise AssertionError('Toy problem did not overfit')
    return {'initial_loss': losses[0], 'final_loss': losses[-1], 'positive_top1_accuracy': accuracy,
            'first_embedding_gradient_l1': first_gradient, 'parameters_updated': changed, 'steps':160}


def validate_training_config(config: dict) -> None:
    if config['label_weeks'] != [9,10,11]:
        raise ValueError('R4 runner permits W9–W11 only; W12 is sealed')
    if type(config['subset']) is not bool:
        raise ValueError('subset must be boolean')
    for key in ('threads','id_dim','hidden_dim','embedding_dim','batch_size','epochs','query_batch_size','bootstrap_iterations'):
        positive_integer(config[key],key)
    if type(config['seed']) is not int or not 0 <= config['seed'] < 2**32:
        raise ValueError('seed must fit NumPy uint32')
    for key in ('learning_rate','temperature'):
        if isinstance(config[key],bool) or not math.isfinite(config[key]) or config[key] <= 0:
            raise ValueError(f'Invalid {key}')
    if isinstance(config['weight_decay'],bool) or not math.isfinite(config['weight_decay']) or config['weight_decay'] < 0:
        raise ValueError('Invalid weight decay')
    for key in ('logq_correction','audit_batch_order','head_tail_analysis','candidate_export'):
        if key in config and type(config[key]) is not bool:
            raise ValueError(f'{key} must be boolean')
    if config['device'] not in ('cpu','cuda'):
        raise ValueError('Use explicit cpu or cuda device')
    if config['retrieval_backend'] not in ('matrix','faiss','auto'):
        raise ValueError('Invalid retrieval backend')
    if not 0 < config['confidence'] < 1 or not 0 < config['head_fraction'] < 1:
        raise ValueError('Invalid confidence/head fraction')
