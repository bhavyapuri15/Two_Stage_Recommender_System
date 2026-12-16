# H&M recommendation experiments and final evaluation

## Problem and experimental contract

Predict 12 articles per customer for the next week. Retrieval constructs an eligible pool; ranking orders it. All histories use only the final 12-week slice. W9/W10/W11 are development label weeks; W12 is a sealed final test until the committed freeze and one-time workflow. Ground truth retains all distinct purchased articles, including historically unseen items. The development subset is the fixed approximately 10% customer hash sample. Full and subset catalogues are different tasks.

```mermaid
flowchart LR
  H[Strictly historical transactions] --> C[Eligible retrieval candidates]
  C --> R[Identity, heuristic or learned ranking]
  R --> P[12 unique article IDs]
  G[Separate label-week truth] --> E[R2 evaluation]
  P --> E
```

Audited development artifacts: `outputs/r7/20261217-032628-402500/results.json`. Actual R7 code/source hashes and prior artifact references are retained there. All 13 systems were reconstructed; historical hashes, users and key metrics matched the prior R3/R5/R6 runs. R4 exact matrix/FAISS tests and original neural learnability tests remain in the regression suite. No remote GPU result is claimed.

## Comparable development systems

Same subset users, historical eligibility and 200-candidate budget within each fold. CR100 below means the first 100 of that 200-list. R3/R5 hybrids retain their original K-specific top12 quotas, so their final 12 need not be a prefix or subset of their 200 pool. Their candidate-pool oracle describes that pool and is not an upper bound for a different K-specific final list. Ranking-only comparisons (R6) share exactly recent200 and never leave it. Different retrieval systems legitimately change the pool.

| System | MAP12 | R12 | P12 | NDCG12 | CR100 | CR200 | Coverage12 | Head R12 | Tail R12 | Pool oracle AP12 | Pool oracle R12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 0.006556 | 0.021074 | 0.004901 | 0.012677 | 0.103665 | 0.166921 | 0.000539 | 0.050646 | 0.000000 | 0.167700 | 0.166921 |
| decayed | 0.006636 | 0.021150 | 0.004848 | 0.012751 | 0.103561 | 0.160434 | 0.000539 | 0.049134 | 0.000000 | 0.161133 | 0.160434 |
| repeat | 0.021296 | 0.039521 | 0.008035 | 0.030209 | 0.087438 | 0.116705 | 0.487024 | 0.057865 | 0.024514 | 0.117097 | 0.116705 |
| cosine | 0.007146 | 0.018313 | 0.003915 | 0.011964 | 0.062305 | 0.095619 | 0.714315 | 0.022609 | 0.014091 | 0.095909 | 0.095619 |
| cooccurrence | 0.011092 | 0.028464 | 0.006535 | 0.018945 | 0.087815 | 0.120444 | 0.282312 | 0.054074 | 0.009905 | 0.120865 | 0.120444 |
| hybrid | 0.020377 | 0.039105 | 0.007561 | 0.029090 | 0.092703 | 0.143680 | 0.584618 | 0.061968 | 0.019959 | 0.144155 | 0.143680 |
| neural_uncorrected | 0.003302 | 0.008082 | 0.001725 | 0.005527 | 0.031874 | 0.047596 | 0.876535 | 0.013662 | 0.003353 | 0.047758 | 0.047596 |
| combined_uncorrected | 0.019127 | 0.029946 | 0.005432 | 0.025368 | 0.092703 | 0.104379 | 0.861492 | 0.040745 | 0.018982 | 0.104648 | 0.104379 |
| neural_logq | 0.004082 | 0.011530 | 0.002923 | 0.007785 | 0.058952 | 0.090041 | 0.002693 | 0.027309 | 0.000000 | 0.090416 | 0.090041 |
| combined_logq | 0.019542 | 0.033462 | 0.006378 | 0.026845 | 0.092703 | 0.125894 | 0.567853 | 0.049693 | 0.018713 | 0.126265 | 0.125894 |
| heuristic | 0.012220 | 0.027097 | 0.006070 | 0.019437 | 0.103665 | 0.166921 | 0.008972 | 0.062308 | 0.001239 | 0.167700 | 0.166921 |
| binary | 0.012997 | 0.030758 | 0.006828 | 0.021216 | 0.103665 | 0.166921 | 0.008988 | 0.069458 | 0.002085 | 0.167700 | 0.166921 |
| lambdarank | 0.007965 | 0.021158 | 0.004861 | 0.013939 | 0.103665 | 0.166921 | 0.006823 | 0.048460 | 0.000875 | 0.167700 | 0.166921 |

Equal-weight means across folds. Full-truth macro MAP is the primary selection criterion; the oracle reorders retrieved relevant articles diagnostically and is never a prediction input. AP oracle=min(12,retrieved relevant)/min(12,all relevant); recall oracle=min(12,retrieved relevant)/all relevant.

| System | W9 MAP12 | W10 MAP12 | W11 MAP12 | Mean MAP12 |
| --- | ---: | ---: | ---: | ---: |
| recent | 0.006904 | 0.006824 | 0.005940 | 0.006556 |
| decayed | 0.006251 | 0.007210 | 0.006446 | 0.006636 |
| repeat | 0.019111 | 0.022101 | 0.022677 | 0.021296 |
| cosine | 0.006651 | 0.007860 | 0.006926 | 0.007146 |
| cooccurrence | 0.011082 | 0.011948 | 0.010247 | 0.011092 |
| hybrid | 0.018281 | 0.020945 | 0.021904 | 0.020377 |
| neural_uncorrected | 0.002746 | 0.003682 | 0.003478 | 0.003302 |
| combined_uncorrected | 0.017113 | 0.019639 | 0.020630 | 0.019127 |
| neural_logq | 0.004310 | 0.004359 | 0.003577 | 0.004082 |
| combined_logq | 0.017503 | 0.020020 | 0.021102 | 0.019542 |
| heuristic | 0.012519 | 0.012603 | 0.011540 | 0.012220 |
| binary | 0.013537 | 0.012961 | 0.012492 | 0.012997 |
| lambdarank | 0.011829 | 0.005915 | 0.006151 | 0.007965 |

## Controlled comparisons and uncertainty

Paired bootstrap uses aligned customer scores, 2000 draws, seed 42 and 95% percentile intervals separately within each fold. Do not pool repeated customer-week observations as independent samples. Intervals condition on selected trained models and do not cover seed variation, temporal shift or development model selection/multiple testing. Relative delta divides by the baseline mean and is undefined at zero.

| Week | Comparison | Metric | Absolute delta | Relative delta | 95% interval |
| --- | --- | --- | ---: | ---: | --- |
| W9 | repeat_minus_hybrid | ap@12 | +0.000830 | 0.045429 | [+0.000085, +0.001580] |
| W9 | neural_logq_minus_hybrid | ap@12 | -0.013970 | -0.764206 | [-0.016359, -0.011750] |
| W9 | neural_logq_minus_hybrid | candidate_recall@200 | -0.055610 | -0.410664 | [-0.060607, -0.050665] |
| W9 | combined_logq_minus_hybrid | ap@12 | -0.000778 | -0.042532 | [-0.000975, -0.000576] |
| W9 | combined_logq_minus_hybrid | candidate_recall@200 | -0.018014 | -0.133028 | [-0.020750, -0.015281] |
| W9 | neural_logq_minus_neural_uncorrected | ap@12 | +0.001565 | 0.569757 | [+0.000861, +0.002339] |
| W9 | neural_logq_minus_neural_uncorrected | candidate_recall@200 | +0.036365 | 0.837152 | [+0.032489, +0.040166] |
| W9 | combined_logq_minus_combined_uncorrected | ap@12 | +0.000390 | 0.022814 | [+0.000273, +0.000519] |
| W9 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | +0.018773 | 0.190339 | [+0.016570, +0.021174] |
| W9 | binary_minus_recent | ap@12 | +0.006633 | 0.960691 | [+0.005019, +0.008298] |
| W9 | binary_minus_heuristic | ap@12 | +0.001018 | 0.081328 | [-0.000026, +0.002019] |
| W9 | lambdarank_minus_binary | ap@12 | -0.001708 | -0.126175 | [-0.002689, -0.000772] |
| W10 | repeat_minus_hybrid | ap@12 | +0.001155 | 0.055161 | [+0.000313, +0.002000] |
| W10 | neural_logq_minus_hybrid | ap@12 | -0.016586 | -0.791875 | [-0.019243, -0.014170] |
| W10 | neural_logq_minus_hybrid | candidate_recall@200 | -0.054499 | -0.372520 | [-0.059663, -0.049577] |
| W10 | combined_logq_minus_hybrid | ap@12 | -0.000925 | -0.044165 | [-0.001147, -0.000690] |
| W10 | combined_logq_minus_hybrid | candidate_recall@200 | -0.018056 | -0.123418 | [-0.021114, -0.015006] |
| W10 | neural_logq_minus_neural_uncorrected | ap@12 | +0.000677 | 0.183830 | [-0.000307, +0.001590] |
| W10 | neural_logq_minus_neural_uncorrected | candidate_recall@200 | +0.040217 | 0.779653 | [+0.035832, +0.045039] |
| W10 | combined_logq_minus_combined_uncorrected | ap@12 | +0.000381 | 0.019382 | [+0.000267, +0.000506] |
| W10 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | +0.021807 | 0.204879 | [+0.019208, +0.024645] |
| W10 | binary_minus_recent | ap@12 | +0.006137 | 0.899263 | [+0.004332, +0.008007] |
| W10 | binary_minus_heuristic | ap@12 | +0.000359 | 0.028448 | [-0.000656, +0.001352] |
| W10 | lambdarank_minus_binary | ap@12 | -0.007046 | -0.543620 | [-0.008769, -0.005389] |
| W11 | repeat_minus_hybrid | ap@12 | +0.000773 | 0.035272 | [-0.000228, +0.001678] |
| W11 | neural_logq_minus_hybrid | ap@12 | -0.018327 | -0.836700 | [-0.020972, -0.015734] |
| W11 | neural_logq_minus_hybrid | candidate_recall@200 | -0.050806 | -0.340235 | [-0.056014, -0.045122] |
| W11 | combined_logq_minus_hybrid | ap@12 | -0.000802 | -0.036615 | [-0.001050, -0.000581] |
| W11 | combined_logq_minus_hybrid | candidate_recall@200 | -0.017287 | -0.115767 | [-0.020024, -0.014542] |
| W11 | neural_logq_minus_neural_uncorrected | ap@12 | +0.000099 | 0.028572 | [-0.000986, +0.001128] |
| W11 | neural_logq_minus_neural_uncorrected | candidate_recall@200 | +0.050754 | 1.062552 | [+0.046195, +0.055848] |
| W11 | combined_logq_minus_combined_uncorrected | ap@12 | +0.000473 | 0.022905 | [+0.000353, +0.000603] |
| W11 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | +0.023967 | 0.221768 | [+0.021341, +0.026825] |
| W11 | binary_minus_recent | ap@12 | +0.006552 | 1.102931 | [+0.004948, +0.008121] |
| W11 | binary_minus_heuristic | ap@12 | +0.000952 | 0.082494 | [+0.000052, +0.001932] |
| W11 | lambdarank_minus_binary | ap@12 | -0.006341 | -0.507619 | [-0.007938, -0.004714] |

R5 correction comparison holds architecture, initialization, pair order, optimizer, temperature, seed, maximum 10 epochs and best-CR200 selection policy constant. Selected epochs differ: uncorrected10/10/10, corrected2/1/2. This estimates correction plus its response under that common selection policy, not a fixed-epoch-only contrast. LogQ improves measured neural retrieval, but neural/combined systems remain below the strongest classical end-to-end MAP.

## Retrained feature ablations

Both binary and LambdaRank are retrained for every removal on W9-W11, holding the R6 recent200 rows, feature values, capacity, seed and early-stopping rule constant. Each uses the same own-cutoff W7/W8, W8/W9 or W9/W10 training tables. Binary retains no-positive groups; LambdaRank excludes groups without relevance contrast. This objective-appropriate comparison does not isolate loss alone. The four semantic removal views overlap; correlated surviving features can proxy removed information.

| Removal view | Exact removed columns |
| --- | --- |
| retrieval | `pool_rank`, `pool_score`, `from_recent`, `recent_rank`, `recent_score`, `from_decayed`, `decayed_rank`, `decayed_score`, `from_repeat`, `repeat_rank`, `repeat_score`, `from_cosine`, `cosine_rank`, `cosine_score`, `from_cooccurrence`, `cooccurrence_rank`, `cooccurrence_score`, `from_fallback`, `fallback_rank`, `fallback_score`, `neural_similarity`, `neural_available`, `neural_top200` |
| popularity_recency | `pool_rank`, `pool_score`, `from_recent`, `recent_rank`, `recent_score`, `from_decayed`, `decayed_rank`, `decayed_score`, `from_fallback`, `fallback_rank`, `fallback_score`, `user_count`, `user_unique_articles`, `user_frequency_per_week`, `user_last_days`, `user_recent_short`, `user_recent_long`, `item_count`, `item_unique_buyers`, `item_last_days`, `item_recent_short`, `item_recent_long`, `item_decayed_count`, `pair_last_days`, `pair_recent_short`, `pair_recent_long` |
| repeat | `from_repeat`, `repeat_rank`, `repeat_score`, `pair_count`, `pair_last_days`, `pair_recent_short`, `pair_recent_long`, `pair_seen` |
| compatibility | `user_price_mean`, `item_price_mean`, `price_difference`, `price_ratio` |

| Ablation | W9 MAP | W10 MAP | W11 MAP | Mean MAP |
| --- | ---: | ---: | ---: | ---: |
| binary_without_retrieval | 0.012320 | 0.011972 | 0.011748 | 0.012013 |
| lambdarank_without_retrieval | 0.009375 | 0.006187 | 0.008778 | 0.008113 |
| binary_without_popularity_recency | 0.012797 | 0.012326 | 0.012225 | 0.012449 |
| lambdarank_without_popularity_recency | 0.012345 | 0.011129 | 0.011406 | 0.011627 |
| binary_without_repeat | 0.010753 | 0.010305 | 0.008234 | 0.009764 |
| lambdarank_without_repeat | 0.005085 | 0.005896 | 0.005718 | 0.005566 |
| binary_without_compatibility | 0.013617 | 0.012369 | 0.011846 | 0.012610 |
| lambdarank_without_compatibility | 0.005493 | 0.005913 | 0.004724 | 0.005377 |

| Week | Removed model | AP delta versus full model | 95% interval |
| --- | --- | ---: | --- |
| W9 | binary_without_retrieval | -0.001217 | [-0.001992, -0.000461] |
| W9 | lambdarank_without_retrieval | -0.002454 | [-0.003575, -0.001415] |
| W9 | binary_without_popularity_recency | -0.000740 | [-0.001739, +0.000173] |
| W9 | lambdarank_without_popularity_recency | +0.000516 | [-0.000427, +0.001472] |
| W9 | binary_without_repeat | -0.002784 | [-0.003990, -0.001592] |
| W9 | lambdarank_without_repeat | -0.006744 | [-0.008400, -0.005164] |
| W9 | binary_without_compatibility | +0.000080 | [-0.000566, +0.000747] |
| W9 | lambdarank_without_compatibility | -0.006335 | [-0.007973, -0.004898] |
| W10 | binary_without_retrieval | -0.000989 | [-0.001714, -0.000254] |
| W10 | lambdarank_without_retrieval | +0.000272 | [-0.000821, +0.001352] |
| W10 | binary_without_popularity_recency | -0.000635 | [-0.001439, +0.000146] |
| W10 | lambdarank_without_popularity_recency | +0.005214 | [+0.003637, +0.006877] |
| W10 | binary_without_repeat | -0.002656 | [-0.004000, -0.001370] |
| W10 | lambdarank_without_repeat | -0.000020 | [-0.001015, +0.001010] |
| W10 | binary_without_compatibility | -0.000593 | [-0.001071, -0.000135] |
| W10 | lambdarank_without_compatibility | -0.000002 | [-0.001058, +0.001041] |
| W11 | binary_without_retrieval | -0.000744 | [-0.001731, +0.000158] |
| W11 | lambdarank_without_retrieval | +0.002627 | [+0.001204, +0.004076] |
| W11 | binary_without_popularity_recency | -0.000267 | [-0.000941, +0.000386] |
| W11 | lambdarank_without_popularity_recency | +0.005255 | [+0.003563, +0.006946] |
| W11 | binary_without_repeat | -0.004258 | [-0.005561, -0.002932] |
| W11 | lambdarank_without_repeat | -0.000433 | [-0.001408, +0.000560] |
| W11 | binary_without_compatibility | -0.000646 | [-0.001230, -0.000108] |
| W11 | lambdarank_without_compatibility | -0.001427 | [-0.002236, -0.000577] |

Inspect per-fold removals rather than attributing causality to gain/split importance. A high-gain feature can fail out of time. No removed feature is zeroed at inference as a substitute for retraining. Static metadata/category/colour preferences remain unavailable; price compatibility is the implemented compatibility proxy.

## Error and segment analysis

Activity bins use historical transaction counts only: cold=0, low=1-5, medium=6-20, high>20. Existing means all non-cold users. Repeat-majority means at least half of actual distinct label-week articles appeared in that customer's permitted history; this purchase-mix segment is evaluation-only. Head=ceil(10% of eligible catalogue), historical count descending with article-ID ties. Tail recall excludes users with no eligible tail truth; ineligible targets stay in overall denominators.

| Week | Repeat-system segment | Users | MAP12 | MAP 95% interval | R12 | CR200 | Oracle AP12 |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| W9 | cold | 3,028 | 0.005359 | [0.004202, 0.006711] | 0.015846 | 0.084930 | 0.085324 |
| W9 | existing | 4,954 | 0.027517 | [0.024099, 0.031080] | 0.048834 | 0.114351 | 0.114718 |
| W9 | low | 2,440 | 0.023460 | [0.018798, 0.028668] | 0.037215 | 0.105209 | 0.105343 |
| W9 | medium | 2,076 | 0.030361 | [0.024746, 0.036064] | 0.058172 | 0.120745 | 0.121050 |
| W9 | high | 438 | 0.036634 | [0.024390, 0.049359] | 0.069297 | 0.134976 | 0.136934 |
| W9 | repeat_majority | 216 | 0.507964 | [0.465351, 0.552445] | 0.773710 | 0.816975 | 0.816975 |
| W9 | new_majority | 7,766 | 0.005515 | [0.004806, 0.006274] | 0.015810 | 0.083337 | 0.083725 |
| W10 | cold | 2,670 | 0.005583 | [0.004031, 0.007382] | 0.014542 | 0.102112 | 0.102551 |
| W10 | existing | 4,930 | 0.031046 | [0.027226, 0.034831] | 0.055319 | 0.130711 | 0.131047 |
| W10 | low | 2,313 | 0.027137 | [0.021964, 0.032584] | 0.044189 | 0.127552 | 0.127732 |
| W10 | medium | 2,140 | 0.034721 | [0.028711, 0.040867] | 0.064268 | 0.135982 | 0.136291 |
| W10 | high | 477 | 0.033516 | [0.022108, 0.046372] | 0.069139 | 0.122384 | 0.123588 |
| W10 | repeat_majority | 254 | 0.501811 | [0.461148, 0.544844] | 0.797525 | 0.823903 | 0.823903 |
| W10 | new_majority | 7,346 | 0.005514 | [0.004720, 0.006361] | 0.014835 | 0.096348 | 0.096733 |
| W11 | cold | 2,351 | 0.004043 | [0.002812, 0.005383] | 0.011894 | 0.106187 | 0.106487 |
| W11 | existing | 4,793 | 0.031817 | [0.028044, 0.035920] | 0.055651 | 0.136109 | 0.136597 |
| W11 | low | 2,104 | 0.029841 | [0.023933, 0.036321] | 0.045513 | 0.136873 | 0.137125 |
| W11 | medium | 2,112 | 0.034112 | [0.028635, 0.040386] | 0.060062 | 0.134646 | 0.135231 |
| W11 | high | 577 | 0.030619 | [0.022865, 0.038841] | 0.076473 | 0.138675 | 0.139672 |
| W11 | repeat_majority | 246 | 0.504994 | [0.465255, 0.547251] | 0.780972 | 0.816347 | 0.816347 |
| W11 | new_majority | 6,898 | 0.005476 | [0.004761, 0.006297] | 0.014871 | 0.101652 | 0.102093 |

All system segment means are logged automatically; interval-bearing segments are additionally calculated for repeat, hybrid and binary.

| Week | System | Distinct targets | Ineligible | Eligible absent from200 | Retrieved outside12 | Top12 hits | Top12 items outside200 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | repeat | 25,211 | 2,256 | 20,542 | 1,692 | 721 | 0 |
| W9 | hybrid | 25,211 | 2,256 | 19,883 | 2,387 | 685 | 0 |
| W9 | neural_logq | 25,211 | 2,256 | 21,020 | 1,656 | 279 | 0 |
| W9 | combined_logq | 25,211 | 2,256 | 20,316 | 2,076 | 563 | 0 |
| W9 | binary | 25,211 | 2,256 | 18,943 | 3,330 | 682 | 0 |
| W9 | lambdarank | 25,211 | 2,256 | 18,943 | 3,460 | 552 | 0 |
| W10 | repeat | 23,971 | 2,465 | 18,928 | 1,848 | 730 | 0 |
| W10 | hybrid | 23,971 | 2,465 | 18,463 | 2,366 | 677 | 0 |
| W10 | neural_logq | 23,971 | 2,465 | 19,449 | 1,791 | 266 | 0 |
| W10 | combined_logq | 23,971 | 2,465 | 18,843 | 2,088 | 575 | 0 |
| W10 | binary | 23,971 | 2,465 | 17,701 | 3,182 | 623 | 0 |
| W10 | lambdarank | 23,971 | 2,465 | 17,701 | 3,391 | 414 | 0 |
| W11 | repeat | 22,196 | 2,271 | 17,377 | 1,813 | 735 | 0 |
| W11 | hybrid | 22,196 | 2,271 | 16,928 | 2,302 | 695 | 0 |
| W11 | neural_logq | 22,196 | 2,271 | 17,831 | 1,842 | 252 | 0 |
| W11 | combined_logq | 22,196 | 2,271 | 17,293 | 2,036 | 596 | 0 |
| W11 | binary | 22,196 | 2,271 | 16,505 | 2,860 | 560 | 0 |
| W11 | lambdarank | 22,196 | 2,271 | 16,505 | 3,053 | 367 | 0 |

Counts partition distinct customer-article truth pairs, not macro recall. K-specific hybrid top12 hits outside200 are credited as hits and excluded from absent-pool misses; the last column counts all output items outside200 and explains this exception. Repeat and all R6 controlled rankings are closed-pool.

| Week | Anonymous repeat case | History activity | Targets | Repeat share | Ineligible / absent200 / below 12 / hits | Interpretation |
| --- | --- | --- | ---: | ---: | --- | --- |
| W9 | case1 (ineligible) | cold | 10 | 0.00 | 9 / 1 / 0 / 0 | No recorded pre-cutoff sale: historical eligibility prevents recommendation. |
| W9 | case2 (not_retrieved) | cold | 40 | 0.00 | 1 / 36 / 3 / 0 | Eligible purchases outside the pool: repeat-first/fallback retrieval limits discovery. |
| W9 | case3 (ranked_below12) | high | 6 | 1.00 | 0 / 0 / 6 / 0 | Relevant candidates available but ordered below 12: recency/count ordering is imperfect. |
| W9 | case4 (top12_hit) | medium | 7 | 0.71 | 0 / 2 / 0 / 5 | History supports some correct repeats; remaining misses still require separate diagnosis. |
| W10 | case1 (ineligible) | cold | 22 | 0.00 | 13 / 9 / 0 / 0 | No recorded pre-cutoff sale: historical eligibility prevents recommendation. |
| W10 | case2 (not_retrieved) | cold | 41 | 0.00 | 3 / 37 / 1 / 0 | Eligible purchases outside the pool: repeat-first/fallback retrieval limits discovery. |
| W10 | case3 (ranked_below12) | high | 22 | 0.00 | 2 / 15 / 5 / 0 | Relevant candidates available but ordered below 12: recency/count ordering is imperfect. |
| W10 | case4 (top12_hit) | low | 10 | 0.50 | 2 / 3 / 0 / 5 | History supports some correct repeats; remaining misses still require separate diagnosis. |
| W11 | case1 (ineligible) | high | 22 | 0.00 | 12 / 10 / 0 / 0 | No recorded pre-cutoff sale: historical eligibility prevents recommendation. |
| W11 | case2 (not_retrieved) | medium | 32 | 0.00 | 0 / 28 / 4 / 0 | Eligible purchases outside the pool: repeat-first/fallback retrieval limits discovery. |
| W11 | case3 (ranked_below12) | medium | 21 | 0.00 | 0 / 15 / 6 / 0 | Relevant candidates available but ordered below 12: recency/count ordering is imperfect. |
| W11 | case4 (top12_hit) | medium | 6 | 1.00 | 0 / 0 / 0 / 6 | History supports some correct repeats; remaining misses still require separate diagnosis. |

Cases are deterministic examples selected for a failure count, not a representative random sample. No raw customer identifiers or reversible hashes are published. Likely explanations are descriptive, not identified causes.

## Costs and final development selection

| Week | R7 reconstruction +8 retrains seconds | Whole-process peak GiB | Shared classical fit seconds |
| --- | ---: | ---: | ---: |
| W9 | 111.01 | 3.124 | 2.42 |
| W10 | 111.17 | 3.408 | 2.38 |
| W11 | 109.26 | 3.455 | 2.75 |

Per-system original training, recomputed retrieval/scoring and cached feature times are logged in each model runtime record. These are local CPU timings; shared fits and historical runs must not be summed as independent costs. Exact search is used; no approximate-index recall loss or GPU timing is claimed.

Highest mean MAP across all audited systems and retrained removals: **repeat=0.021296**. Choose by development only, considering simplicity and stability. The selected classical repeat order uses last-purchase recency, count and original article-ID ties, with historical total-popularity completion. No learned embedding or ranker is needed in the final selected system; the two-stage learned implementation remains a measured alternative, not a required deployment cost.

| Full-history corroboration | Repeat MAP12 | Hybrid MAP12 | Repeat-minus-hybrid delta | 95% interval |
| --- | ---: | ---: | ---: | --- |
| W9 | 0.019048 | 0.018783 | +0.000265 | [-0.000017, +0.000560] |
| W10 | 0.022293 | 0.021970 | +0.000324 | [+0.000058, +0.000594] |
| W11 | 0.023959 | 0.023943 | +0.000015 | [-0.000296, +0.000316] |

Full-history reference is a separate task from subset comparisons. The repeat/hybrid gap may be uncertain; simpler repeat is selected without claiming statistical dominance in every full fold. Its catalogue tail and novel-item weaknesses remain explicit.

## Freeze and final evaluation

The final configuration is a JSON document valid as YAML1.2 in configs/final.yaml. It records the development choice,200/12 budgets, ordering/fallback, inactive neural/ranker schedules, empty learned feature schema, population, seeds, metric definitions and commands. Configuration and evaluator code must be committed and the tree clean. verify binds passing dependency/regression checks to that exact commit/hash; prepare uses only W1-W11 and registry IDs.

All original R1 customer registry IDs are prediction queries before W12 is opened. Metadata attributes are unused. A lossless prefix-plus-common-fallback artifact defines 200 unique eligible predictions per query, including cold users, without duplicating millions of fallback lists. W12 labels only identify evaluation purchasers and truth after predictions are saved. Original R2 developer access guards remain sealed. The separate final evaluator claims an exclusive durable ledger before any heldout file read; completed or failed-after-access runs cannot be repeated or reset. No baseline comparison is admitted in the final run.

**Completed one-time full-history W12 evaluation.** This is separate from all development tables.

Frozen code `e2c4f58192d40f30dbef4e5fa937251df667fd42`, configuration SHA256 `c8d72cd6176ec15a2a6be9d1dd838123d4066aa4da16ffa9b966258747eb1b76`, prediction manifest SHA256 `0d69794b33b7bc9a1a257ba2c7ec611c93bcc396766c89406cbfc55aa7382bf5`. Evaluation timestamp `2026-12-16T22:07:24.271061+00:00`, users 68,984. No post-holdout model or feature selection.

| W12 metric | Value | Customer-bootstrap95% interval |
| --- | ---: | --- |
| map@12 | 0.024010 | [0.023141, 0.024877] |
| recall@12 | 0.045130 | [0.043853, 0.046400] |
| precision@12 | 0.008898 | [0.008663, 0.009134] |
| ndcg@12 | 0.033801 | [0.032807, 0.034795] |
| candidate_recall@100 | 0.101041 | [0.099231, 0.102748] |
| candidate_recall@200 | 0.134222 | [0.132175, 0.136134] |
| head_recall@12 | 0.056220 | [0.054502, 0.057853] |
| long_tail_recall@12 | 0.023628 | [0.022359, 0.024984] |
| coverage@12 | 0.628251 | Descriptive; no interval claimed |
| oracle_ap@12 | 0.134781 | Descriptive; no interval claimed |
| oracle_recall@12 | 0.134211 | Descriptive; no interval claimed |

W12 distinct-target error partition: `{'ineligible': 8678, 'not_retrieved': 179679, 'ranked_below12': 18005, 'top12_hit': 7366}`. Final segment summaries and their within-week AP intervals are retained in the actual final result/log. Confidence intervals resample users with the frozen model; they do not cover training variation or future business performance.

## Reproduction and limitations

```bash
source .venv/bin/activate
python scripts/run_experiments.py --config configs/experiments.toml
python scripts/report_experiments.py --run outputs/r7/20261217-032628-402500/results.json
# After committing final.yaml and evaluator changes; clean working tree:
python scripts/final_evaluation.py verify
python scripts/final_evaluation.py prepare
python scripts/final_evaluation.py evaluate  # once only
python scripts/final_evaluation.py status
# After completion, rebuild report from saved results without reading W12:
python scripts/report_experiments.py --run outputs/r7/20261217-032628-402500/results.json --final outputs/final-W12/results.json
```

Preparation is intentionally non-overwriting. The once-only ledger is never deleted for reproduction. Historical predictions may be regenerated in a separate experiment without reopening the sealed final labels; the completed W12 score is read from its saved report. Dataset/model/prediction artifacts and raw IDs remain ignored.

Limits: only12 weeks, static metadata availability unverified, sparse positives, purchase frequency/recency bias, unknown and novel-article restrictions, candidate recall ceilings, finite development selection, one seed and CPU-oriented scale. Repeat-first has no semantic generalization to entirely new items. Offline non-purchases are not proven dislike. Serving, latency SLAs, online experiments and deployment remain R8 work.

![Development MAP comparison](figures/r7/comparison.png)

![Retrained feature removals](figures/r7/ablations.png)

![Repeat target failure partition](figures/r7/failures.png)
