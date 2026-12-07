# R1 implementation and teaching guide

Read [measured results](R1-results.md) for actual shapes, counts, memory, timings,
repeat shares, novelty and weekly turnover. [The design](design/R1.md) specifies
all 37 inspected source columns and every week boundary. This guide explains
how to defend the implementation; it makes no recommendation-performance claim.

## Data flow and shapes

```mermaid
flowchart TD
    A[Raw transactions: five columns] --> B[Date-only scan establishes final day]
    B --> C[Parse and validate bounded CSV blocks]
    C --> D[Filter final 84 calendar days; append week]
    D --> E[W1–W11 development Parquet]
    D --> F[Isolated W12 and sealed ingestion audit]
    E --> G[Stable customer membership: all allowed histories]
    E --> H[Safe development loader]
    G --> H
    H --> I[EDA calculations, CSV comparison, figures and notebook]
    J[Raw article/customer metadata] --> K[Validate keys and ranges; compact Parquet]
```

`transactions_train.csv` has five columns. Each bounded Arrow batch has shape
`(batch_rows, 5)`; filtering changes its row count and appending `week` gives six
columns. The collected W1–W11 output is `(3,146,652, 6)`, and the customer sample
is `(313,441, 6)`. Metadata retains `(105,542, 25)` article rows/columns and
`(1,371,980, 7)` customer rows/columns. There is no full-history DataFrame and no
dense user–item matrix. Full raw/84-day/W12 counts are reconciled internally and
stored only in the ignored heldout audit, honouring the W12 restriction.

The only intentional transaction reductions are the 84-day filter, W12 isolation
from development, and customer sampling. Repeated purchases remain separate
records. Analysis-only distinct-pair counts do not alter storage.

## Important functions

| Function | Responsibility and why it exists |
| --- | --- |
| `inspect_header` | Check actual columns, duplicate headers and required fields before selecting data |
| `transaction_batches` | Arrow streaming CSV reader with explicit types; avoids loading the 3.2 GiB raw transaction file at once |
| `find_last_date` | Read only dates to establish the permitted final-day anchor |
| `Calendar.bounds` / `assign` | Contiguous seven-day intervals and one vectorized week assignment per date; outside dates receive 0 |
| `validate_transactions` | Reject missing required values, invalid ID widths, nonfinite/negative prices and invalid channels |
| `prepare_metadata` / `compact_integer` | Validate unique keys and ranges before narrowing; preserve nullable flags and real `-1` Unknown codes |
| `sampled` | SHA-256 threshold selection independent of input order or purchase frequency |
| `prepare_data` | Write a staging tree, reconcile counts, fingerprint inputs and publish only after successful completion |
| `iter_development` / `load_development` | Read only explicit W1–W11 partitions; validate schema, dates, weeks, paths and manifest row counts |
| `join_metadata` | Reject duplicate/missing keys and enforce a many-to-one join |
| `sparsity` | Count distinct observed pairs without constructing every possible pair |
| `repeat_purchases` | Compare each pair's first observed week with each label week |
| `weekly_analysis` | Sequential history sets, novelty shares and deterministic top-K turnover |
| `benchmark_loads` | Compare identical rows/order/types and validate equality outside measured time |

## Types, pandas and NumPy operations

IDs stay strings: converting `0100000001` to an integer would destroy the leading
zero. String storage is not an embedding index. Arrow date32 represents calendar
days in four bytes; uint8 is sufficient for channels {1,2} and weeks 1–12. Price
remains float64 to avoid unnecessary precision loss from float32 conversion.

For nonmissing metadata values, `pd.to_numeric(errors='raise')` validates numeric
conversion, then finite/integer/range checks run **before** narrowing. Nullable
integer types retain missingness. Several real article codes use `-1`; signed
storage preserves that Unknown category. Text becomes `category` only when its
measured memory is smaller. Its category codes are storage internals and must
never be reused as future fold-specific model indices.

`np.where` selects a week number or zero for each date. Integer division by seven
maps day offsets 0–6 to W1, 7–13 to W2, and so on. Array shapes remain `(batch_rows,)`.
Arrow boolean filtering selects matching rows across every column together.

`drop_duplicates(['customer_id', 'article_id'])` counts observed pairs;
`groupby(...).min()` gives first observed week; `value_counts()` gives purchase
frequencies; `isin()` tests membership. `merge(validate='many_to_one')` permits
many purchases per article while forbidding metadata duplicates from expanding
rows. `memory_usage(deep=True)` measures the frame, while process peak RSS captures
broader allocations. Neither is equivalent to raw file size.

## Complexity and memory

Let N be raw rows, B rows per CSV block, M metadata rows, U distinct development
customers, A distinct development articles and P distinct development pairs.

- Date scan, typed parsing and final byte hashing are linear in source size.
  Streaming transaction memory is O(B); metadata and cached membership add
  O(M + U). Parquet buffers and temporary conversions add constants. Foreign-key
  checks rebuild an Arrow lookup per retained block, adding O(M) work per such
  block; this is a deliberate simple bounded-memory tradeoff, not strictly O(N).
- Sampling hashes each distinct development customer once: O(U) work and O(U)
  cached membership, plus O(N) row membership checks. IDs have fixed width.
- The full-development EDA materializes O(N_dev) data. Distinct pairs/first-week
  grouping need O(P) extra state; no O(U*A) allocation occurs. The measured peak
  EDA process RSS was about 1.54 GiB on this 16 GiB machine.
- Popularity counting is expected O(N_dev); sorting article/customer counts is
  O(A log A + U log U). Weekly analysis performs eleven frame scans and sorts
  weekly article counts. Eleven is fixed by the experiment contract.
- I/O benchmarks repeat linear-size reads and equality checks. Equality is kept
  outside the load timer. Memory includes a reference frame and one loaded copy. Arrow CSV parsing is
  multithreaded; Parquet is read part-by-part with column threading. The measured
  comparison includes the chosen weekly file layout, not just format/codec cost.
  CSV was faster in the measured warm-cache median; Parquet was smaller. The
  three individual CSV trials varied, so this is not a universal speed ranking.

## What the tests establish

The synthetic suite verifies all 84 included days plus exterior boundaries;
range filtering; exact IDs/prices/duplicate retention; deterministic sampling
across orderings and processes; and complete sampled histories. Empty datasets,
missing columns, invalid numeric values and missing/duplicate metadata fail
explicitly. An empty subset retains its typed six-column schema.

Loader tests reject W12 requests, symlinked partitions, deliberately misdated
rows and missing stored rows. A guarded file reader proves normal loading never
opens the heldout tree. These are R1 isolation tests, not the complete R2 canary,
label-shuffle or cutoff-shift evaluation suite.

Hand-calculated analysis examples check repeated-record versus distinct-pair
shares, pair-based sparsity, top-fraction ceiling, deterministic tie breaks,
novelty, top-K Jaccard and undefined empty denominators. Benchmark equality tests
cover leading zeros, float precision, duplicate records and matching schemas.
The final suite contains 46 passing tests (including the original 8 setup tests);
exact commands and outputs are automatically recorded in `docs/log.md`.

## Five modelling hypotheses supported by the EDA

1. The top 10% of observed articles account for 65.73% of purchases. A popularity
   baseline is a meaningful reference; later analysis must also check long-tail
   coverage rather than judging only popular items.
2. Consecutive top-100 Jaccard ranges from roughly 0.258 to 0.439. Popular articles
   change substantially, motivating tests of recent versus longer-window
   popularity in R3. EDA does not determine an optimal decay rate.
3. Prior-pair repeats are only 2.21–2.87% of W9–W11 records within available history.
   Previous purchases can supply some candidates, but a repeat-only strategy
   would miss most observed purchases.
4. Between 32.65% and 38.19% of W9–W11 customers are unseen earlier in the slice.
   Unknown-customer fallback handling matters. This does not imply those people
   are genuinely new customers, since pre-W1 history is intentionally unavailable.
5. Only 2,784,442 of 18,637,233,804 possible observed-entity pairs occur. This
   sparsity motivates scalable retrieval and careful negative sampling later;
   an unobserved pair is not automatically evidence that the customer dislikes it.

## Three risks to understand

1. **Point-in-time leakage:** static age, activity, membership and other metadata
   have no historical snapshots. Storing them does not authorize their use as
   past features. Future mappings/features must be fitted strictly pre-cutoff.
2. **History truncation and sampling:** W1 is an artificial history start. Novelty
   and repeats are conditional on that slice; the 10% sample also has different
   popularity counts from full development. State the population for each run.
3. **Isolation is an API guarantee:** ordinary loaders reject W12 and bad
   partitions, but a developer can bypass them with direct filesystem reads.
   Never point generic Parquet readers at the preparation root; use the safe API.
   W12 remains reserved for the frozen final evaluation in R7.

## Reproduce

```bash
source .venv/bin/activate
python -m pip install --no-cache-dir -r requirements.txt -c requirements.lock.txt
python -m pip install --no-cache-dir --no-build-isolation --no-deps -e .
python -m pip check
python -m pytest -q
python scripts/prepare_data.py --config configs/data.toml
python scripts/run_eda.py --config configs/data.toml
python scripts/execute_notebook.py
```

Preparation is intentionally not destructive/idempotent: if the output already
exists, skip it, or use a copied config with a fresh output directory. EDA can be
rerun and appends another measured log entry; timings may change. The notebook
uses the default prepared/report paths. No raw data, processed data, benchmark
CSV, credentials, checkpoints or model artifacts are committed.

## Educational notebook extension

`notebooks/eda.ipynb` now teaches raw header inspection, development-scoped metadata
schemas, missing counts/percentages, exact-record versus pair duplicates, numeric
quantiles/IQR diagnostics, categorical distributions, article-level Spearman
relationships, daily volume and verified type/memory comparisons. Every important
code cell has preceding Markdown and outputs interpret actual computed values.
The final ledger explains why missingness, duplicates and potential outliers are
retained. Five small PNGs are under `docs/figures/r1/educational/`.

Re-execute with `python scripts/execute_notebook.py`. Original R1 benchmark
timings remain labelled as the prior logged run; educational diagnostics are
computed fresh and logged separately. Transaction exploration uses W1–W11 only;
metadata distributions refer to development-observed entities, never the heldout
customer or article population. The notebook adds no model preprocessing.
