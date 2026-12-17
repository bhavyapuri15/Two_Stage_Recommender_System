# Verified portfolio and interview material

Use these descriptions for completed student-project work. Keep the scope labels:
local deployment, offline evaluation and a classical final serving choice. No
production traffic, commercial uplift, online A/B result or GPU run is claimed.

## Project title and description

**H&M Recommendation System: Temporal Retrieval, Ranking and FastAPI Serving**

Built a reproducible fashion-recommendation system with classical retrieval,
PyTorch two-tower embeddings, LogQ correction and point-in-time LightGBM ranking.
Compared models through temporal folds and controlled ablations, selected a simpler
repeat/popularity baseline using development evidence, and served the frozen
predictor through a tested FastAPI application and CPU Docker image.

## AI/ML engineering internship bullets

- Implemented PyTorch two-tower retrieval with LogQ-corrected in-batch softmax,
  exact matrix/FAISS search and LightGBM ranking over 45 point-in-time features;
  compared 13 systems and retrained 24 feature ablations across three temporal folds.
- Built leakage and evaluation safeguards with 273 regression tests and a
  commit/config/prediction-bound one-time holdout workflow; the development-selected
  repeat baseline achieved W12 MAP@12 **0.024010** (95% CI **0.023141–0.024877**).
- Served the frozen predictor through FastAPI and non-root CPU Docker with
  checksum-validated artifacts and cold-start fallback; measured **2.30 ms local
  single-request p95** over **10,000 requests at concurrency8** on Apple M4.

The third bullet measures the selected classical predictor, not neural/LightGBM
serving. If space permits, disclose that the strongest learned reranker improved
same-pool MAP from0.006556 to0.012997 but lost to repeat purchase overall. Do not
write that the neural or LambdaRank model won the project comparison.

## Data engineering / software engineering alternatives

- Built validated CSV-to-Parquet preparation for **3,146,652 development purchase
  records**, preserving fixed-width IDs and purchase multiplicity, with deterministic
  customer sampling, temporal partitions and sealed held-out outcomes.
- Designed versioned serving bundles for **467,943 history customers** and **39,828
  eligible articles**, with schema/checksum validation, shared offline/API ordering,
  strict HTTP contracts and privacy-conscious structured request logging.
- Containerized a Python3.12/FastAPI service with a minimal locked runtime,
  non-root execution and read-only artifact volumes; verified273 tests, batch/API
  parity and zero errors in the documented local benchmark workload.

Choose three bullets relevant to the role rather than stacking every technology.
Use the data-engineering emphasis on data validation/lineage, or the software
emphasis on interfaces, lifecycle, tests and deployment. These are project metrics,
not evidence of commercial-scale operation.

## Short LinkedIn project description

Built an H&M recommendation project from data preparation and temporal evaluation
to PyTorch retrieval, LogQ correction, LightGBM ranking and FastAPI/Docker serving.
Audited13 systems and24 retrained ablations, preserved a one-time final holdout,
and deployed the simpler repeat/popularity predictor because development results
supported it. The project includes273 tests, measured local API performance and
honest negative results; no production or online business impact is claimed.

## 60-second technical explanation

“I built a fashion recommender using H&M purchase data. I first prepared the final
12 weeks into validated Parquet, with a customer-level development sample and a
sealed final week. I implemented classical retrieval, a PyTorch two-tower model
with LogQ correction, and LightGBM ranking using45 historical features. Every
training example has its own cutoff so later purchases and model parameters
cannot leak into it. I compared13 systems and24 retrained ablations using rolling
folds and paired customer confidence intervals. The simpler repeat baseline won
development MAP, so I froze it rather than assuming the neural model was better.
The one-time final MAP@12 was0.024010. I then built a FastAPI service with validated
artifacts, cold-start fallback and a non-root Docker image. It passed273 tests
and measured2.30 ms local p95 latency. My next production steps would be fresh-data
validation, monitoring, authentication and a properly designed online experiment.”

## Ten project-specific interview questions

### 1. Why use retrieval followed by ranking?

Retrieval limits the expensive scoring problem to a feasible pool, here200 items.
The learned development pipeline reranks those candidates using richer features.
A missing relevant item cannot be recovered by ranking, which is why candidate
recall and oracle ceilings matter. The final selected runtime preserves classical
order because the learned alternatives did not justify additional complexity.

### 2. Where can temporal leakage hide beyond a feature join?

In retrieval weights, ID maps, vocabularies, popularity, candidate generation and
checkpoint selection. W8-labelled examples must use W1-W7 for every prediction-side
component; a network selected using W8 outcomes is unsafe for constructing those
same examples. R6 trains own-cutoff feature retrievers for a fixed two epochs.

### 3. How do the two towers and exact search work?

Separate customer/article ID embeddings pass through Linear/ReLU/Linear towers,
then L2 normalization. Their64-dimensional dot product is cosine similarity.
Matrix search and FAISS IndexFlatIP search the same eligible vectors, with
original-ID tie handling. On this Mac, FAISS is isolated from Torch's conflicting
OpenMP runtime in a subprocess; agreement is tested.

### 4. What does LogQ correct, and what are its limits?

Purchase-row sampling exposes popular articles more often as in-batch negatives.
The loss subtracts logQ(article) from temperature-scaled logits using counts from
that fold's actual training pairs. Duplicate target columns are masked. It is an
approximation for finite masked batches and does not remove false negatives or
guarantee tail improvement. Measured neural recall improves, but the model still
loses to classical systems and has weak tail recall.

### 5. Why can binary LightGBM beat LambdaRank?

Their gradient weighting and training-group information differ. Binary learns
pointwise relevance from all rows; LambdaRank emphasizes within-query NDCG swaps
and drops groups without relevance contrast. Sparse positives, feature proxies
and temporal shift can matter. Removal of popularity/recency improves LambdaRank,
but these experiments do not establish a single causal explanation or prove that
pairwise learning is generally worse.

### 6. What is a ranker query, and why not use customer ID as a numeric feature?

A query is one(customer,label_week) prediction point with contiguous candidate
rows. The same customer in two weeks is two queries with different history.
Group sizes must exactly partition X/y. IDs are lookup keys, not meaningful
numerical magnitudes; the feature matrix has an explicit float32 allowlist.

### 7. What do MAP and the confidence intervals mean here?

AP sums precision at each distinct relevant recommendation and divides by
min(12,number of true distinct articles). MAP averages AP over label-purchasing
customers, including cold users and misses. Paired bootstrap resamples aligned
customers within a fold, retaining shared difficulty. The intervals do not cover
training-seed variation, model-selection bias or future temporal drift.

### 8. Why did you deploy a simple baseline after building neural ranking?

Repeat purchase had the highest audited mean development MAP, including all
retrieval/ranking alternatives and feature removals. The full-history comparison
also supported its practical simplicity, though some paired gaps were uncertain.
A tested component is not automatically the best model. I kept the negative
results and deployed the development-selected winner without switching on W12.

### 9. How do offline predictions and HTTP responses remain consistent?

Both call `expand_predictions` over the same ordered personal prefixes and
historical popularity fallback. Bundles carry config/history/prediction provenance
and file hashes. FastAPI lifespan validates/loads once; requests perform lookup
and deterministic completion/topK. Unknown valid IDs use fallback. Scores are
null because the mixed classical ordering is not a calibrated purchase probability.

### 10. How did you protect the final test while adding serving?

The final config and code were committed, tests bound to that commit and predictions
saved for the complete registry before W12 access. An exclusive durable ledger
preceded the only outcome read and now records completed. R8 tests use synthetic
fixtures or saved historical prediction artifacts; it verifies ledger/result/config
hashes without reopening W12. Serving bundles contain no outcome purchases.
