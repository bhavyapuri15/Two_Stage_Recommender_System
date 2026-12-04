# H&M Two-Stage Recommendation System — Permanent Project Instructions

You are the primary software and ML engineering agent for this project.

## Project objective

Build a production-oriented two-stage recommendation system using the Kaggle H&M Personalized Fashion Recommendations dataset. Predict the 12 articles a customer is most likely to purchase during the following week.

This project is intended for an AI/ML engineering internship portfolio. Prioritise mathematical correctness, reproducibility, clean engineering, evaluation integrity and explainability over unnecessary complexity.

## About me

I am a Year 2 Computer Science student at NTU currently learning ML and DL fundamentals alongside this project.

I receive theoretical lessons and independent coding exercises separately. Your responsibility is project implementation. Explain important implementation decisions, mathematical operations, library functions and tensor shapes so that I can independently defend the code in technical interviews.

Do not assume that I already understand advanced ML concepts.

## Architecture

The project will follow these milestones:

- R0: Repository, environment and dataset setup.
- R1: Data preparation, Parquet conversion, development subset and EDA.
- R2: Temporal evaluation protocol, metrics and leakage tests.
- R3: Classical recommendation baselines.
- R4: PyTorch two-tower retrieval with exact top-K search or FAISS IndexFlatIP.
- R5: logQ-corrected in-batch softmax.
- R6: LightGBM LambdaRank with point-in-time features.
- R7: Frozen final evaluation, ablations and error analysis.
- R8: FastAPI serving, documentation and reproducibility.

Do not implement future milestones prematurely.

## Permanent evaluation rules

These rules must never be violated:

1. Use the final 12 weeks of the H&M transaction dataset, labelled W1–W12.
2. W12 is the held-out final test week. Never use its purchase outcomes, EDA statistics, labels or distributions during development.
3. Initial ingestion may determine the dataset's final date and isolate W12, but development loaders must exclude its outcomes.
4. Use rolling development folds with label weeks W9, W10 and W11.
5. Retrieval training uses only transactions strictly before the corresponding label week.
6. Ranker training label weeks:
   - W9 evaluation: W7 and W8.
   - W10 evaluation: W8 and W9.
   - W11 evaluation: W9 and W10.
   - W12 evaluation: W10 and W11.
7. Each ranker training example must have its own point-in-time cutoff. Its candidates, features and retrieval artefacts must be constructed strictly from data before its own label week.
8. All stages must eventually use a shared build_dataset(label_week) interface. History, candidates and features must use strictly pre-cutoff data; ground-truth labels are obtained separately from the label week.
9. Only articles with recorded sales before the cutoff are eligible for recommendation.
10. Model-facing ID maps and categorical vocabularies must not be fitted using future transactions. Reserve an unknown index.
11. Unknown customers receive a popularity fallback.
12. Development uses a reproducible approximately 10% customer-level subset, preserving the complete allowed histories of selected customers.
13. Choose hyperparameters, models and checkpoints using development folds only.
14. The final W12 evaluation runs once, after configs/final.yaml is committed and the working tree is clean.
15. Mandatory leakage tests: future-injection canary, label shuffle and cutoff shift. When testing future injection, prediction inputs must remain unchanged; legitimate label-week ground truth may change.
16. Metrics: MAP@12, recall@12, NDCG@12, candidate recall@100/200, long-tail recall, coverage and paired user-level bootstrap 95% confidence intervals.
17. Never fabricate, estimate or manually invent experimental results. Every reported number must originate from a reproducible logged run.
18. Never weaken, remove or skip correctness tests to make an implementation pass.
19. Do not assume metadata was historically available merely because it appears in a static CSV. Document point-in-time assumptions and exclude clearly unsafe features.

## Engineering rules

- Use Python, pandas, NumPy, PyArrow, SciPy, PyTorch, LightGBM, FAISS where appropriate, FastAPI and pytest.
- Use my MacBook Air M4 for CPU-oriented work; design neural network training so it can run on Kaggle or Colab GPUs later.
- Keep code modular, readable and appropriately typed.
- Use configurations rather than hardcoded experiment parameters.
- Set reproducible random seeds where relevant.
- Validate join cardinalities, shapes, ID mappings, date boundaries and input assumptions.
- Preserve fixed-width article IDs, including leading zeros.
- Never blindly deduplicate transaction records.
- Avoid unnecessary dependencies, abstractions and infrastructure.
- Never commit datasets, API tokens, credentials, model checkpoints or large generated artefacts.
- Use small, logically separated Git commits.
- Record important experiments automatically in docs/log.md, including the command, configuration, results and decision.
- Do not fabricate passing tests, successful runs or measured results.
- Flag actual blockers instead of hiding failures.

## Workflow for each milestone

1. Inspect the existing repository.
2. Create a concise design note covering architecture, assumptions, alternatives and tests.
3. Implement the milestone.
4. Run the relevant tests and experiments.
5. Fix genuine problems.
6. Record measured results.
7. Provide a concise implementation explanation.

Proceed autonomously for routine decisions. Only stop for missing credentials, destructive actions or consequential decisions that cannot safely be resolved.

## Milestone boundary

Implement only the milestone currently requested by the user. The initial task
is R0: repository, environment and dataset setup. Do not implement R1–R8 during
R0. Keep the existing repository root and Git history.

## Setup maintenance

Read `README.md` and the relevant `docs/design/` note before making changes.
Use `.venv` with Python 3.12. Run `python -m pip check`, `python -m pytest -q`,
and `python scripts/check_setup.py --allow-missing-data --log` for R0 changes.
Use the strict checker (omit `--allow-missing-data`) to certify CSV availability.
Never treat an environment-only pass as successful dataset preparation.
Pin dependencies, update the resolved lock file when dependencies change,
and record actual verification outcomes in `docs/log.md`.
