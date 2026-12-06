# R1 measured results

Generated: 2026-12-06T15:45:11+05:30. Full W1–W11 unless explicitly labelled subset.

## Data and preparation

- Full development shape: **[3146652, 6]**; subset shape: **[313441, 6]**.
- Distinct development customers: **467,943**; articles: **39,828**.
- Development dates: **2020-07-01 through 2020-09-15** (inclusive).
- Selected customers: **46,580 / 467,943 (9.95%)**.
- Selected transaction share: **9.96%**; all allowed selected-customer histories retained.
- Preparation retains all five original fields and adds `week`; no deduplication or imputation.
- Full ingestion row accounting is sealed with W12. Public counts intentionally exclude W12.

| Metadata | Input rows | Output shape | String-frame MiB | Compact-frame MiB |
| --- | ---: | --- | ---: | ---: |
| articles | 105,542 | [105542, 25] | 51.90 | 21.69 |
| customers | 1,371,980 | [1371980, 7] | 262.47 | 195.45 |

## Memory and comparable loading

- Development DataFrame deep memory: **288.46 MiB**.
- Maximum ingestion Arrow transaction block: **6.98 MiB** (not total process RAM).
- EDA process peak RSS: **1572.67 MiB**.
- Same-row development CSV: **335.93 MiB**; Parquet: **43.59 MiB**.
- Median CSV load: **0.0706 s**; Parquet: **0.1294 s**; ratio: **0.55×**.
- Benchmark: Same full W1–W11 rows, 6 columns, order and Arrow dtypes; warm-cache, one warmup each, alternating order; parsing included, equality checking and writing excluded; 3 timed repeats per format. Not a cold-disk throughput claim.

## Interaction patterns

- Distinct customer–article pairs: **2,784,442**; denominator: **18,637,233,804** possible pairs.
- Unobserved-pair fraction: **99.99%**. Duplicate purchases do not increase distinct-pair density.
- Top 1% (399 articles, rounded up) account for **18.12%** of purchases.
- Top 10% (3,983 articles, rounded up) account for **65.73%** of purchases.

| Label week | Purchase records | Repeat records | Record repeat share | Distinct pairs | Repeated pairs | Pair repeat share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 283,181 | 6,253 | 2.21% | 255,172 | 5,290 | 2.07% |
| W10 | 264,657 | 6,847 | 2.59% | 238,074 | 5,757 | 2.42% |
| W11 | 255,241 | 7,338 | 2.87% | 227,910 | 6,102 | 2.68% |

## Weekly novelty and shift

“New” means unseen since W1 in the available slice, not necessarily new to H&M.

| Week | Transactions | Distinct users | Distinct articles | New users (share) | New articles (share) | Top-100 Jaccard with previous week |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| W1 | 337,419 | 85,648 | 21,503 | No prior history | No prior history | — |
| W2 | 286,672 | 75,996 | 20,598 | 60,103 (79.09%) | 3,860 (18.74%) | 0.379 |
| W3 | 289,528 | 77,277 | 20,553 | 53,075 (68.68%) | 2,587 (12.59%) | 0.370 |
| W4 | 299,469 | 80,591 | 21,204 | 48,955 (60.74%) | 2,198 (10.37%) | 0.351 |
| W5 | 319,469 | 82,802 | 20,646 | 44,521 (53.77%) | 1,632 (7.90%) | 0.274 |
| W6 | 289,161 | 74,833 | 19,482 | 35,937 (48.02%) | 1,288 (6.61%) | 0.307 |
| W7 | 265,211 | 71,094 | 19,446 | 29,965 (42.15%) | 1,295 (6.66%) | 0.274 |
| W8 | 256,644 | 72,035 | 19,976 | 28,637 (39.75%) | 1,519 (7.60%) | 0.258 |
| W9 | 283,181 | 80,253 | 19,614 | 30,646 (38.19%) | 1,314 (6.70%) | 0.370 |
| W10 | 264,657 | 75,822 | 19,362 | 26,944 (35.54%) | 1,407 (7.27%) | 0.439 |
| W11 | 255,241 | 72,019 | 18,611 | 23,512 (32.65%) | 1,225 (6.58%) | 0.351 |

## Figures

![Weekly volume and top-100 turnover](figures/r1/weekly-shift.png)

![Article concentration and customer/article purchase frequencies](figures/r1/popularity.png)

![Novelty and repeated purchases](figures/r1/novelty-repeats.png)

Exact per-column dtypes/missingness, frequency quantiles, weekly top-five IDs, raw file sizes, individual benchmark trials and configuration are in `docs/log.md` and the ignored `outputs/r1/eda.json`.

These are descriptive statistics, not model performance. No W12 outcomes or R2 evaluation tests were used.
