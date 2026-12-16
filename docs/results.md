# R3 classical recommendation baselines

All numbers below are measured development results. W12 outcomes were not accessed. R4 is not implemented.

Subset artifact: `outputs/r3/20261210-014303-665715/results.json`.

Full artifact: `outputs/r3/20261210-014610-412180/results.json`.

## Selection and search

Two predeclared parameter bundles were compared on W9-W11. Bundle **A** was selected by highest unweighted mean hybrid MAP@12 (ties by name). This selects a coherent source/quota bundle; it does not independently optimise every single source. Full development runs use that selected bundle without further tuning.

| Bundle | Model | Mean MAP@12 | Mean Candidate Recall@100 | Mean Candidate Recall@200 |
| --- | --- | ---: | ---: | ---: |
| A | recent | 0.006556 | 0.103665 | 0.166921 |
| A | decayed | 0.006636 | 0.103561 | 0.160434 |
| A | repeat | 0.021296 | 0.087438 | 0.116705 |
| A | cosine | 0.007146 | 0.062305 | 0.095619 |
| A | cooccurrence | 0.011092 | 0.087815 | 0.120444 |
| A | hybrid | 0.020377 | 0.103301 | 0.143680 |
| B | recent | 0.006457 | 0.100891 | 0.159351 |
| B | decayed | 0.006103 | 0.091791 | 0.144073 |
| B | repeat | 0.019568 | 0.087438 | 0.116705 |
| B | cosine | 0.007208 | 0.059946 | 0.088660 |
| B | cooccurrence | 0.011116 | 0.088147 | 0.121684 |
| B | hybrid | 0.009359 | 0.098631 | 0.136711 |

### Selected configuration

```json
{
  "recent_days": 7,
  "decay_half_life": 7.0,
  "repeat_strategy": "recency",
  "cosine_days": 56,
  "cooccurrence_days": 28,
  "cooccurrence_half_life": 7.0,
  "neighbours": 30,
  "block_size": 32,
  "max_block_nnz": 3000000,
  "priority": [
    "repeat",
    "cosine",
    "cooccurrence",
    "decayed",
    "recent"
  ],
  "quotas_12": [
    2,
    4,
    2,
    3,
    1
  ],
  "quotas_100": [
    10,
    40,
    25,
    20,
    5
  ],
  "quotas_200": [
    20,
    80,
    50,
    40,
    10
  ]
}
```

A favours shorter fashion trends and repeat priority. B broadens history/neighbours and moves collaborative sources earlier. This small bundled search does not isolate each parameter’s causal contribution or establish a global optimum. Development selection scores are optimistic estimates, not frozen final-test claims. The exploratory intervals are not adjusted for multiple model/metric comparisons.

Hybrid quotas are source-order-specific and differ at K=12/100/200. Duplicates do not consume a new-item quota; global historical popularity fills remaining slots. Scores from unlike sources are not summed. K=100 pools are evaluated separately rather than assumed to be prefixes of K=200.

## Visual comparison

![Measured development comparison](figures/r3/benchmarks.png)

## Subset: selected bundle A

| Week | Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | recent | 0.006904 | 0.005178 | 0.023382 | 0.013509 | 0.110503 | 0.172388 | 0.000567 | 0.000000 |
| W9 | decayed | 0.006251 | 0.004448 | 0.020943 | 0.012141 | 0.102659 | 0.152817 | 0.000567 | 0.000000 |
| W9 | repeat | 0.019111 | 0.007527 | 0.036320 | 0.027608 | 0.076200 | 0.103190 | 0.496740 | 0.019446 |
| W9 | cosine | 0.006651 | 0.003873 | 0.018035 | 0.011521 | 0.054240 | 0.083525 | 0.761905 | 0.013118 |
| W9 | cooccurrence | 0.011082 | 0.006327 | 0.027011 | 0.018712 | 0.075847 | 0.107446 | 0.307067 | 0.009143 |
| W9 | hybrid | 0.018281 | 0.007152 | 0.035642 | 0.026495 | 0.098328 | 0.135414 | 0.627220 | 0.015885 |
| W10 | recent | 0.006824 | 0.005186 | 0.020945 | 0.013088 | 0.106742 | 0.171044 | 0.000538 | 0.000000 |
| W10 | decayed | 0.007210 | 0.005219 | 0.021376 | 0.013570 | 0.107492 | 0.169700 | 0.000538 | 0.000000 |
| W10 | repeat | 0.022101 | 0.008004 | 0.040993 | 0.031024 | 0.090909 | 0.120664 | 0.489257 | 0.025772 |
| W10 | cosine | 0.007860 | 0.004046 | 0.019390 | 0.012786 | 0.065351 | 0.100598 | 0.708563 | 0.014252 |
| W10 | cooccurrence | 0.011948 | 0.006524 | 0.029791 | 0.019828 | 0.091501 | 0.124035 | 0.287444 | 0.011473 |
| W10 | hybrid | 0.020945 | 0.007423 | 0.039922 | 0.029548 | 0.104623 | 0.146299 | 0.580990 | 0.021771 |
| W11 | recent | 0.005940 | 0.004339 | 0.018895 | 0.011435 | 0.093749 | 0.157332 | 0.000513 | 0.000000 |
| W11 | decayed | 0.006446 | 0.004876 | 0.021130 | 0.012541 | 0.100533 | 0.158785 | 0.000513 | 0.000000 |
| W11 | repeat | 0.022677 | 0.008574 | 0.041251 | 0.031997 | 0.095206 | 0.126262 | 0.475074 | 0.028324 |
| W11 | cosine | 0.006926 | 0.003826 | 0.017515 | 0.011585 | 0.067325 | 0.102735 | 0.672476 | 0.014904 |
| W11 | cooccurrence | 0.010247 | 0.006754 | 0.028591 | 0.018295 | 0.096098 | 0.129851 | 0.252424 | 0.009100 |
| W11 | hybrid | 0.021904 | 0.008107 | 0.041752 | 0.031228 | 0.106952 | 0.149326 | 0.545645 | 0.022221 |

Equal-weight mean across the completed development folds:

| Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 0.006556 | 0.004901 | 0.021074 | 0.012677 | 0.103665 | 0.166921 | 0.000539 | 0.000000 |
| decayed | 0.006636 | 0.004848 | 0.021150 | 0.012751 | 0.103561 | 0.160434 | 0.000539 | 0.000000 |
| repeat | 0.021296 | 0.008035 | 0.039521 | 0.030209 | 0.087438 | 0.116705 | 0.487024 | 0.024514 |
| cosine | 0.007146 | 0.003915 | 0.018313 | 0.011964 | 0.062305 | 0.095619 | 0.714315 | 0.014091 |
| cooccurrence | 0.011092 | 0.006535 | 0.028464 | 0.018945 | 0.087815 | 0.120444 | 0.282312 | 0.009905 |
| hybrid | 0.020377 | 0.007561 | 0.039105 | 0.029090 | 0.103301 | 0.143680 | 0.584618 | 0.019959 |

Best mean MAP@12: **repeat (0.021296)**. Best mean CR@100: **recent (0.103665)**. Best mean CR@200: **recent (0.166921)**.

### Cold-start versus returning customers

| Week | Model | Segment | Users | MAP@12 | Recall@12 | NDCG@12 | CR@100 | CR@200 | Tail users |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | recent | cold_start | 3028 | 0.006874 | 0.022830 | 0.013284 | 0.109305 | 0.172059 | 2278 |
| W9 | recent | returning | 4954 | 0.006922 | 0.023719 | 0.013647 | 0.111235 | 0.172588 | 3767 |
| W9 | decayed | cold_start | 3028 | 0.006358 | 0.021541 | 0.012323 | 0.104994 | 0.152364 | 2278 |
| W9 | decayed | returning | 4954 | 0.006186 | 0.020578 | 0.012029 | 0.101231 | 0.153093 | 3767 |
| W9 | repeat | cold_start | 3028 | 0.005359 | 0.015846 | 0.010207 | 0.058508 | 0.084930 | 2278 |
| W9 | repeat | returning | 4954 | 0.027517 | 0.048834 | 0.038244 | 0.087013 | 0.114351 | 3767 |
| W9 | cosine | cold_start | 3028 | 0.005359 | 0.015846 | 0.010207 | 0.058508 | 0.084930 | 2278 |
| W9 | cosine | returning | 4954 | 0.007441 | 0.019373 | 0.012324 | 0.051632 | 0.082665 | 3767 |
| W9 | cooccurrence | cold_start | 3028 | 0.005359 | 0.015846 | 0.010207 | 0.058508 | 0.084930 | 2278 |
| W9 | cooccurrence | returning | 4954 | 0.014580 | 0.033836 | 0.023911 | 0.086445 | 0.121208 | 3767 |
| W9 | hybrid | cold_start | 3028 | 0.005864 | 0.016563 | 0.010674 | 0.074253 | 0.110725 | 2278 |
| W9 | hybrid | returning | 4954 | 0.025870 | 0.047304 | 0.036164 | 0.113044 | 0.150504 | 3767 |
| W10 | recent | cold_start | 2670 | 0.005773 | 0.019191 | 0.011705 | 0.101143 | 0.168295 | 1995 |
| W10 | recent | returning | 4930 | 0.007394 | 0.021895 | 0.013836 | 0.109774 | 0.172533 | 3665 |
| W10 | decayed | cold_start | 2670 | 0.006860 | 0.019820 | 0.012873 | 0.106732 | 0.170113 | 1995 |
| W10 | decayed | returning | 4930 | 0.007399 | 0.022218 | 0.013948 | 0.107904 | 0.169477 | 3665 |
| W10 | repeat | cold_start | 2670 | 0.005583 | 0.014542 | 0.010212 | 0.067992 | 0.102112 | 1995 |
| W10 | repeat | returning | 4930 | 0.031046 | 0.055319 | 0.042295 | 0.103321 | 0.130711 | 3665 |
| W10 | cosine | cold_start | 2670 | 0.005583 | 0.014542 | 0.010212 | 0.067992 | 0.102112 | 1995 |
| W10 | cosine | returning | 4930 | 0.009093 | 0.022016 | 0.014180 | 0.063921 | 0.099778 | 3665 |
| W10 | cooccurrence | cold_start | 2670 | 0.005583 | 0.014542 | 0.010212 | 0.067992 | 0.102112 | 1995 |
| W10 | cooccurrence | returning | 4930 | 0.015395 | 0.038049 | 0.025036 | 0.104233 | 0.135909 | 3665 |
| W10 | hybrid | cold_start | 2670 | 0.006111 | 0.014692 | 0.010619 | 0.072797 | 0.114170 | 1995 |
| W10 | hybrid | returning | 4930 | 0.028979 | 0.053586 | 0.039799 | 0.121860 | 0.163700 | 3665 |
| W11 | recent | cold_start | 2351 | 0.006047 | 0.018563 | 0.011259 | 0.093480 | 0.161018 | 1636 |
| W11 | recent | returning | 4793 | 0.005888 | 0.019058 | 0.011522 | 0.093881 | 0.155523 | 3497 |
| W11 | decayed | cold_start | 2351 | 0.006484 | 0.023156 | 0.013108 | 0.097869 | 0.161898 | 1636 |
| W11 | decayed | returning | 4793 | 0.006427 | 0.020137 | 0.012262 | 0.101839 | 0.157258 | 3497 |
| W11 | repeat | cold_start | 2351 | 0.004043 | 0.011894 | 0.008110 | 0.073228 | 0.106187 | 1636 |
| W11 | repeat | returning | 4793 | 0.031817 | 0.055651 | 0.043713 | 0.105986 | 0.136109 | 3497 |
| W11 | cosine | cold_start | 2351 | 0.004043 | 0.011894 | 0.008110 | 0.073228 | 0.106187 | 1636 |
| W11 | cosine | returning | 4793 | 0.008341 | 0.020271 | 0.013290 | 0.064430 | 0.101041 | 3497 |
| W11 | cooccurrence | cold_start | 2351 | 0.004043 | 0.011894 | 0.008110 | 0.073228 | 0.106187 | 1636 |
| W11 | cooccurrence | returning | 4793 | 0.013290 | 0.036780 | 0.023291 | 0.107316 | 0.141458 | 3497 |
| W11 | hybrid | cold_start | 2351 | 0.006175 | 0.019586 | 0.012006 | 0.073249 | 0.115387 | 1636 |
| W11 | hybrid | returning | 4793 | 0.029619 | 0.052624 | 0.040657 | 0.123484 | 0.165973 | 3497 |

### Eligibility and retrieval ceilings

| Week | Model | Eligibility R@12 ceiling | Candidate R@12 ceiling, C=100 | Candidate R@12 ceiling, C=200 | Tail users |
| --- | --- | ---: | ---: | ---: | ---: |
| W9 | recent | 0.912014 | 0.110503 | 0.172388 | 6045 |
| W9 | decayed | 0.912014 | 0.102659 | 0.152817 | 6045 |
| W9 | repeat | 0.912014 | 0.076200 | 0.103190 | 6045 |
| W9 | cosine | 0.912014 | 0.054240 | 0.083525 | 6045 |
| W9 | cooccurrence | 0.912014 | 0.075847 | 0.107446 | 6045 |
| W9 | hybrid | 0.912014 | 0.098328 | 0.135414 | 6045 |
| W10 | recent | 0.906437 | 0.106742 | 0.171044 | 5660 |
| W10 | decayed | 0.906437 | 0.107492 | 0.169700 | 5660 |
| W10 | repeat | 0.906437 | 0.090909 | 0.120664 | 5660 |
| W10 | cosine | 0.906437 | 0.065351 | 0.100598 | 5660 |
| W10 | cooccurrence | 0.906437 | 0.091501 | 0.124035 | 5660 |
| W10 | hybrid | 0.906437 | 0.104623 | 0.146299 | 5660 |
| W11 | recent | 0.905469 | 0.093749 | 0.157332 | 5133 |
| W11 | decayed | 0.905469 | 0.100533 | 0.158785 | 5133 |
| W11 | repeat | 0.905469 | 0.095206 | 0.126262 | 5133 |
| W11 | cosine | 0.905469 | 0.067325 | 0.102735 | 5133 |
| W11 | cooccurrence | 0.905469 | 0.096098 | 0.129851 | 5133 |
| W11 | hybrid | 0.905469 | 0.106952 | 0.149326 | 5133 |

### Paired hybrid-minus-source confidence intervals

Within-fold paired customer bootstrap: 2000 resamples, seed 42, 95% percentile intervals. Delta is hybrid minus baseline; relative delta is a fraction (0.10 means 10%) dividing by the baseline mean, undefined at zero. No repeated-user pooling across folds.

| Week | Baseline | Metric | Absolute delta | 95% lower | 95% upper | Relative delta |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| W9 | recent | ap@12 | 0.011377 | 0.009125 | 0.013602 | 1.647850 |
| W9 | recent | candidate_recall@100 | -0.012174 | -0.017475 | -0.006956 | -0.110170 |
| W9 | recent | candidate_recall@200 | -0.036974 | -0.043102 | -0.031038 | -0.214483 |
| W9 | decayed | ap@12 | 0.012029 | 0.009835 | 0.014278 | 1.924237 |
| W9 | decayed | candidate_recall@100 | -0.004330 | -0.009436 | 0.000500 | -0.042181 |
| W9 | decayed | candidate_recall@200 | -0.017403 | -0.023127 | -0.012046 | -0.113883 |
| W9 | repeat | ap@12 | -0.000830 | -0.001580 | -0.000085 | -0.043455 |
| W9 | repeat | candidate_recall@100 | 0.022129 | 0.018612 | 0.025753 | 0.290403 |
| W9 | repeat | candidate_recall@200 | 0.032223 | 0.027997 | 0.036229 | 0.312271 |
| W9 | cosine | ap@12 | 0.011629 | 0.009635 | 0.013826 | 1.748407 |
| W9 | cosine | candidate_recall@100 | 0.044088 | 0.040398 | 0.048113 | 0.812827 |
| W9 | cosine | candidate_recall@200 | 0.051889 | 0.047513 | 0.056288 | 0.621242 |
| W9 | cooccurrence | ap@12 | 0.007199 | 0.005119 | 0.009300 | 0.649561 |
| W9 | cooccurrence | candidate_recall@100 | 0.022482 | 0.018943 | 0.026237 | 0.296408 |
| W9 | cooccurrence | candidate_recall@200 | 0.027968 | 0.023867 | 0.031772 | 0.260296 |
| W10 | recent | ap@12 | 0.014121 | 0.011606 | 0.016772 | 2.069224 |
| W10 | recent | candidate_recall@100 | -0.002119 | -0.007861 | 0.004025 | -0.019852 |
| W10 | recent | candidate_recall@200 | -0.024744 | -0.031310 | -0.017918 | -0.144666 |
| W10 | decayed | ap@12 | 0.013736 | 0.011337 | 0.016230 | 1.905176 |
| W10 | decayed | candidate_recall@100 | -0.002869 | -0.008721 | 0.003226 | -0.026691 |
| W10 | decayed | candidate_recall@200 | -0.023401 | -0.029724 | -0.016811 | -0.137894 |
| W10 | repeat | ap@12 | -0.001155 | -0.002000 | -0.000313 | -0.052277 |
| W10 | repeat | candidate_recall@100 | 0.013714 | 0.010054 | 0.017424 | 0.150849 |
| W10 | repeat | candidate_recall@200 | 0.025635 | 0.021725 | 0.029653 | 0.212453 |
| W10 | cosine | ap@12 | 0.013085 | 0.010695 | 0.015507 | 1.664676 |
| W10 | cosine | candidate_recall@100 | 0.039272 | 0.035346 | 0.043208 | 0.600943 |
| W10 | cosine | candidate_recall@200 | 0.045701 | 0.041476 | 0.050231 | 0.454298 |
| W10 | cooccurrence | ap@12 | 0.008997 | 0.006687 | 0.011572 | 0.753042 |
| W10 | cooccurrence | candidate_recall@100 | 0.013122 | 0.009459 | 0.016909 | 0.143409 |
| W10 | cooccurrence | candidate_recall@200 | 0.022264 | 0.018513 | 0.025996 | 0.179497 |
| W11 | recent | ap@12 | 0.015964 | 0.013244 | 0.018605 | 2.687383 |
| W11 | recent | candidate_recall@100 | 0.013203 | 0.007173 | 0.018972 | 0.140834 |
| W11 | recent | candidate_recall@200 | -0.008006 | -0.015015 | -0.001405 | -0.050886 |
| W11 | decayed | ap@12 | 0.015458 | 0.012773 | 0.018123 | 2.398321 |
| W11 | decayed | candidate_recall@100 | 0.006419 | 0.000896 | 0.011988 | 0.063854 |
| W11 | decayed | candidate_recall@200 | -0.009459 | -0.015844 | -0.003092 | -0.059573 |
| W11 | repeat | ap@12 | -0.000773 | -0.001678 | 0.000228 | -0.034070 |
| W11 | repeat | candidate_recall@100 | 0.011746 | 0.008323 | 0.015403 | 0.123380 |
| W11 | repeat | candidate_recall@200 | 0.023064 | 0.019077 | 0.027163 | 0.182666 |
| W11 | cosine | ap@12 | 0.014978 | 0.012540 | 0.017509 | 2.162360 |
| W11 | cosine | candidate_recall@100 | 0.039627 | 0.035406 | 0.043675 | 0.588598 |
| W11 | cosine | candidate_recall@200 | 0.046591 | 0.042302 | 0.050882 | 0.453506 |
| W11 | cooccurrence | ap@12 | 0.011657 | 0.009016 | 0.014388 | 1.137672 |
| W11 | cooccurrence | candidate_recall@100 | 0.010854 | 0.007146 | 0.014479 | 0.112952 |
| W11 | cooccurrence | candidate_recall@200 | 0.019475 | 0.015414 | 0.023632 | 0.149979 |

### Label-shuffle diagnostics

Predictions fixed; label sets permuted among the same customer IDs using seed 42. No minimum decline is imposed. Constant global-popularity predictions should preserve macro scores under label permutation. Personalised methods may lose their user-specific signal.

| Week | Model | Original MAP@12 | Shuffled MAP@12 | Change |
| --- | --- | ---: | ---: | ---: |
| W9 | recent | 0.006904 | 0.006904 | 0.000000 |
| W9 | decayed | 0.006251 | 0.006251 | 0.000000 |
| W9 | repeat | 0.019111 | 0.002921 | -0.016191 |
| W9 | cosine | 0.006651 | 0.001944 | -0.004708 |
| W9 | cooccurrence | 0.011082 | 0.003605 | -0.007478 |
| W9 | hybrid | 0.018281 | 0.002837 | -0.015444 |
| W10 | recent | 0.006824 | 0.006824 | 0.000000 |
| W10 | decayed | 0.007210 | 0.007210 | 0.000000 |
| W10 | repeat | 0.022101 | 0.002994 | -0.019107 |
| W10 | cosine | 0.007860 | 0.002111 | -0.005749 |
| W10 | cooccurrence | 0.011948 | 0.003081 | -0.008867 |
| W10 | hybrid | 0.020945 | 0.003441 | -0.017504 |
| W11 | recent | 0.005940 | 0.005940 | 0.000000 |
| W11 | decayed | 0.006446 | 0.006446 | 0.000000 |
| W11 | repeat | 0.022677 | 0.002312 | -0.020365 |
| W11 | cosine | 0.006926 | 0.001325 | -0.005601 |
| W11 | cooccurrence | 0.010247 | 0.002604 | -0.007643 |
| W11 | hybrid | 0.021904 | 0.003791 | -0.018113 |

### Runtime and sparse storage

| Week | Suite fit s | Whole fold s, incl bootstrap | Process peak RSS GiB | Cosine graph MiB | Cooccurrence graph MiB | Largest sparse product block nnz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 2.58 | 21.65 | 0.372 | 5.49 | 3.46 | 12310 |
| W10 | 2.51 | 20.90 | 0.433 | 5.45 | 3.35 | 9892 |
| W11 | 2.65 | 19.79 | 0.517 | 5.47 | 3.25 | 10822 |

Recommendation generation and evaluation timings by model (means over completed folds):

| Model | Recommend s | Evaluate/shuffle s |
| --- | ---: | ---: |
| recent | 1.24 | 1.07 |
| decayed | 1.26 | 1.11 |
| repeat | 1.27 | 1.11 |
| cosine | 1.77 | 1.15 |
| cooccurrence | 1.61 | 1.10 |
| hybrid | 3.03 | 1.16 |
## Full: selected bundle A

| Week | Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | recent | 0.006828 | 0.005175 | 0.023267 | 0.013367 | 0.113977 | 0.176185 | 0.000334 | 0.000000 |
| W9 | decayed | 0.006775 | 0.004849 | 0.020937 | 0.012896 | 0.101758 | 0.155658 | 0.000334 | 0.000000 |
| W9 | repeat | 0.019048 | 0.007532 | 0.036324 | 0.027596 | 0.078423 | 0.105479 | 0.659244 | 0.017071 |
| W9 | cosine | 0.008975 | 0.004899 | 0.022078 | 0.014982 | 0.064557 | 0.094300 | 0.901092 | 0.008156 |
| W9 | cooccurrence | 0.010995 | 0.006066 | 0.026698 | 0.018381 | 0.085341 | 0.117212 | 0.295162 | 0.004450 |
| W9 | hybrid | 0.018783 | 0.007800 | 0.039122 | 0.027922 | 0.107527 | 0.151052 | 0.841174 | 0.012881 |
| W10 | recent | 0.006732 | 0.005746 | 0.025530 | 0.014007 | 0.115213 | 0.180324 | 0.000323 | 0.000000 |
| W10 | decayed | 0.007275 | 0.005843 | 0.026474 | 0.014860 | 0.110821 | 0.172070 | 0.000323 | 0.000000 |
| W10 | repeat | 0.022293 | 0.008230 | 0.041113 | 0.031462 | 0.090078 | 0.121611 | 0.652839 | 0.021221 |
| W10 | cosine | 0.009891 | 0.005185 | 0.024030 | 0.016162 | 0.071487 | 0.106683 | 0.860200 | 0.009616 |
| W10 | cooccurrence | 0.012583 | 0.006757 | 0.030699 | 0.020801 | 0.098647 | 0.134572 | 0.283848 | 0.006308 |
| W10 | hybrid | 0.021970 | 0.008250 | 0.043113 | 0.031544 | 0.121972 | 0.161341 | 0.803232 | 0.016235 |
| W11 | recent | 0.006604 | 0.004933 | 0.020905 | 0.012605 | 0.098929 | 0.167579 | 0.000311 | 0.000000 |
| W11 | decayed | 0.006617 | 0.005072 | 0.022939 | 0.013277 | 0.102874 | 0.161703 | 0.000311 | 0.000000 |
| W11 | repeat | 0.023959 | 0.008818 | 0.043618 | 0.033620 | 0.093747 | 0.126773 | 0.641142 | 0.023320 |
| W11 | cosine | 0.009537 | 0.005335 | 0.024439 | 0.015932 | 0.073661 | 0.110575 | 0.831205 | 0.009933 |
| W11 | cooccurrence | 0.012422 | 0.006938 | 0.031249 | 0.020753 | 0.102344 | 0.139740 | 0.271274 | 0.005763 |
| W11 | hybrid | 0.023943 | 0.008753 | 0.045787 | 0.034013 | 0.120345 | 0.163100 | 0.773696 | 0.017770 |

Equal-weight mean across the completed development folds:

| Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 0.006722 | 0.005285 | 0.023234 | 0.013326 | 0.109373 | 0.174696 | 0.000323 | 0.000000 |
| decayed | 0.006889 | 0.005254 | 0.023450 | 0.013677 | 0.105151 | 0.163143 | 0.000323 | 0.000000 |
| repeat | 0.021767 | 0.008194 | 0.040352 | 0.030893 | 0.087416 | 0.117954 | 0.651075 | 0.020537 |
| cosine | 0.009467 | 0.005140 | 0.023516 | 0.015692 | 0.069902 | 0.103853 | 0.864166 | 0.009235 |
| cooccurrence | 0.012000 | 0.006587 | 0.029549 | 0.019978 | 0.095444 | 0.130508 | 0.283428 | 0.005507 |
| hybrid | 0.021566 | 0.008268 | 0.042674 | 0.031160 | 0.116615 | 0.158498 | 0.806034 | 0.015628 |

Best mean MAP@12: **repeat (0.021767)**. Best mean CR@100: **hybrid (0.116615)**. Best mean CR@200: **recent (0.174696)**.

### Cold-start versus returning customers

| Week | Model | Segment | Users | MAP@12 | Recall@12 | NDCG@12 | CR@100 | CR@200 | Tail users |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | recent | cold_start | 30646 | 0.006053 | 0.022820 | 0.012549 | 0.114164 | 0.178894 | 21336 |
| W9 | recent | returning | 49607 | 0.007308 | 0.023543 | 0.013872 | 0.113861 | 0.174512 | 34876 |
| W9 | decayed | cold_start | 30646 | 0.006728 | 0.022390 | 0.013367 | 0.104168 | 0.156755 | 21336 |
| W9 | decayed | returning | 49607 | 0.006804 | 0.020039 | 0.012604 | 0.100270 | 0.154980 | 34876 |
| W9 | repeat | cold_start | 30646 | 0.005999 | 0.015166 | 0.010987 | 0.059856 | 0.088179 | 21336 |
| W9 | repeat | returning | 49607 | 0.027110 | 0.049396 | 0.037856 | 0.089893 | 0.116166 | 34876 |
| W9 | cosine | cold_start | 30646 | 0.005999 | 0.015166 | 0.010987 | 0.059856 | 0.088179 | 21336 |
| W9 | cosine | returning | 49607 | 0.010813 | 0.026348 | 0.017450 | 0.067461 | 0.098080 | 34876 |
| W9 | cooccurrence | cold_start | 30646 | 0.005999 | 0.015166 | 0.010987 | 0.059856 | 0.088179 | 21336 |
| W9 | cooccurrence | returning | 49607 | 0.014081 | 0.033822 | 0.022949 | 0.101085 | 0.135147 | 34876 |
| W9 | hybrid | cold_start | 30646 | 0.006037 | 0.017435 | 0.011427 | 0.071706 | 0.112316 | 21336 |
| W9 | hybrid | returning | 49607 | 0.026658 | 0.052520 | 0.038112 | 0.129657 | 0.174982 | 34876 |
| W10 | recent | cold_start | 26944 | 0.006108 | 0.024657 | 0.013115 | 0.114590 | 0.181373 | 17400 |
| W10 | recent | returning | 48878 | 0.007076 | 0.026011 | 0.014498 | 0.115556 | 0.179745 | 31965 |
| W10 | decayed | cold_start | 26944 | 0.007502 | 0.025070 | 0.014769 | 0.111719 | 0.174231 | 17400 |
| W10 | decayed | returning | 48878 | 0.007149 | 0.027248 | 0.014910 | 0.110326 | 0.170878 | 31965 |
| W10 | repeat | cold_start | 26944 | 0.006185 | 0.014416 | 0.010914 | 0.067418 | 0.099816 | 17400 |
| W10 | repeat | returning | 48878 | 0.031173 | 0.055830 | 0.042790 | 0.102570 | 0.133626 | 31965 |
| W10 | cosine | cold_start | 26944 | 0.006185 | 0.014416 | 0.010914 | 0.067418 | 0.099816 | 17400 |
| W10 | cosine | returning | 48878 | 0.011933 | 0.029330 | 0.019055 | 0.073729 | 0.110468 | 31965 |
| W10 | cooccurrence | cold_start | 26944 | 0.006185 | 0.014416 | 0.010914 | 0.067418 | 0.099816 | 17400 |
| W10 | cooccurrence | returning | 48878 | 0.016111 | 0.039676 | 0.026251 | 0.115862 | 0.153731 | 31965 |
| W10 | hybrid | cold_start | 26944 | 0.006282 | 0.015590 | 0.011169 | 0.078548 | 0.114231 | 17400 |
| W10 | hybrid | returning | 48878 | 0.030618 | 0.058285 | 0.042776 | 0.145910 | 0.187311 | 31965 |
| W11 | recent | cold_start | 23512 | 0.006869 | 0.022306 | 0.013300 | 0.100275 | 0.172585 | 15226 |
| W11 | recent | returning | 48507 | 0.006476 | 0.020226 | 0.012268 | 0.098277 | 0.165153 | 32206 |
| W11 | decayed | cold_start | 23512 | 0.006996 | 0.023271 | 0.013870 | 0.103999 | 0.165856 | 15226 |
| W11 | decayed | returning | 48507 | 0.006433 | 0.022778 | 0.012989 | 0.102329 | 0.159689 | 32206 |
| W11 | repeat | cold_start | 23512 | 0.004968 | 0.014465 | 0.009782 | 0.067445 | 0.103839 | 15226 |
| W11 | repeat | returning | 48507 | 0.033164 | 0.057749 | 0.045174 | 0.106495 | 0.137889 | 32206 |
| W11 | cosine | cold_start | 23512 | 0.004968 | 0.014465 | 0.009782 | 0.067445 | 0.103839 | 15226 |
| W11 | cosine | returning | 48507 | 0.011751 | 0.029274 | 0.018913 | 0.076674 | 0.113841 | 32206 |
| W11 | cooccurrence | cold_start | 23512 | 0.004968 | 0.014465 | 0.009782 | 0.067445 | 0.103839 | 15226 |
| W11 | cooccurrence | returning | 48507 | 0.016036 | 0.039385 | 0.026070 | 0.119260 | 0.157142 | 32206 |
| W11 | hybrid | cold_start | 23512 | 0.006192 | 0.018621 | 0.011964 | 0.074267 | 0.114399 | 15226 |
| W11 | hybrid | returning | 48507 | 0.032548 | 0.058955 | 0.044701 | 0.142679 | 0.186706 | 32206 |

### Eligibility and retrieval ceilings

| Week | Model | Eligibility R@12 ceiling | Candidate R@12 ceiling, C=100 | Candidate R@12 ceiling, C=200 | Tail users |
| --- | --- | ---: | ---: | ---: | ---: |
| W9 | recent | 0.967851 | 0.113977 | 0.176185 | 56212 |
| W9 | decayed | 0.967851 | 0.101758 | 0.155658 | 56212 |
| W9 | repeat | 0.967851 | 0.078423 | 0.105477 | 56212 |
| W9 | cosine | 0.967851 | 0.064555 | 0.094297 | 56212 |
| W9 | cooccurrence | 0.967851 | 0.085338 | 0.117206 | 56212 |
| W9 | hybrid | 0.967851 | 0.107527 | 0.151049 | 56212 |
| W10 | recent | 0.948052 | 0.115213 | 0.180323 | 49365 |
| W10 | decayed | 0.948052 | 0.110821 | 0.172070 | 49365 |
| W10 | repeat | 0.948052 | 0.090076 | 0.121608 | 49365 |
| W10 | cosine | 0.948052 | 0.071486 | 0.106682 | 49365 |
| W10 | cooccurrence | 0.948052 | 0.098647 | 0.134565 | 49365 |
| W10 | hybrid | 0.948052 | 0.121971 | 0.161336 | 49365 |
| W11 | recent | 0.950457 | 0.098929 | 0.167579 | 47432 |
| W11 | decayed | 0.950457 | 0.102874 | 0.161703 | 47432 |
| W11 | repeat | 0.950457 | 0.093747 | 0.126773 | 47432 |
| W11 | cosine | 0.950457 | 0.073661 | 0.110575 | 47432 |
| W11 | cooccurrence | 0.950457 | 0.102344 | 0.139738 | 47432 |
| W11 | hybrid | 0.950457 | 0.120345 | 0.163099 | 47432 |

### Paired hybrid-minus-source confidence intervals

Within-fold paired customer bootstrap: 2000 resamples, seed 42, 95% percentile intervals. Delta is hybrid minus baseline; relative delta is a fraction (0.10 means 10%) dividing by the baseline mean, undefined at zero. No repeated-user pooling across folds.

| Week | Baseline | Metric | Absolute delta | 95% lower | 95% upper | Relative delta |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| W9 | recent | ap@12 | 0.011955 | 0.011227 | 0.012717 | 1.750767 |
| W9 | recent | candidate_recall@100 | -0.006449 | -0.008369 | -0.004608 | -0.056584 |
| W9 | recent | candidate_recall@200 | -0.025133 | -0.027244 | -0.023101 | -0.142653 |
| W9 | decayed | ap@12 | 0.012008 | 0.011282 | 0.012755 | 1.772407 |
| W9 | decayed | candidate_recall@100 | 0.005769 | 0.004026 | 0.007448 | 0.056694 |
| W9 | decayed | candidate_recall@200 | -0.004606 | -0.006456 | -0.002855 | -0.029588 |
| W9 | repeat | ap@12 | -0.000265 | -0.000560 | 0.000017 | -0.013913 |
| W9 | repeat | candidate_recall@100 | 0.029104 | 0.027913 | 0.030308 | 0.371120 |
| W9 | repeat | candidate_recall@200 | 0.045573 | 0.044131 | 0.046918 | 0.432063 |
| W9 | cosine | ap@12 | 0.009809 | 0.009131 | 0.010498 | 1.092895 |
| W9 | cosine | candidate_recall@100 | 0.042971 | 0.041782 | 0.044240 | 0.665629 |
| W9 | cosine | candidate_recall@200 | 0.056752 | 0.055321 | 0.058148 | 0.601831 |
| W9 | cooccurrence | ap@12 | 0.007789 | 0.007076 | 0.008485 | 0.708387 |
| W9 | cooccurrence | candidate_recall@100 | 0.022187 | 0.021002 | 0.023371 | 0.259976 |
| W9 | cooccurrence | candidate_recall@200 | 0.033840 | 0.032442 | 0.035119 | 0.288713 |
| W10 | recent | ap@12 | 0.015238 | 0.014433 | 0.016059 | 2.263430 |
| W10 | recent | candidate_recall@100 | 0.006759 | 0.004806 | 0.008677 | 0.058670 |
| W10 | recent | candidate_recall@200 | -0.018982 | -0.021183 | -0.016864 | -0.105268 |
| W10 | decayed | ap@12 | 0.014695 | 0.013932 | 0.015505 | 2.020102 |
| W10 | decayed | candidate_recall@100 | 0.011151 | 0.009374 | 0.013002 | 0.100621 |
| W10 | decayed | candidate_recall@200 | -0.010728 | -0.012720 | -0.008651 | -0.062348 |
| W10 | repeat | ap@12 | -0.000324 | -0.000594 | -0.000058 | -0.014514 |
| W10 | repeat | candidate_recall@100 | 0.031894 | 0.030629 | 0.033264 | 0.354068 |
| W10 | repeat | candidate_recall@200 | 0.039730 | 0.038231 | 0.041164 | 0.326696 |
| W10 | cosine | ap@12 | 0.012079 | 0.011327 | 0.012832 | 1.221254 |
| W10 | cosine | candidate_recall@100 | 0.050485 | 0.049127 | 0.051799 | 0.706220 |
| W10 | cosine | candidate_recall@200 | 0.054658 | 0.053142 | 0.056062 | 0.512344 |
| W10 | cooccurrence | ap@12 | 0.009386 | 0.008600 | 0.010186 | 0.745932 |
| W10 | cooccurrence | candidate_recall@100 | 0.023325 | 0.022018 | 0.024578 | 0.236445 |
| W10 | cooccurrence | candidate_recall@200 | 0.026769 | 0.025510 | 0.028120 | 0.198923 |
| W11 | recent | ap@12 | 0.017339 | 0.016422 | 0.018223 | 2.625531 |
| W11 | recent | candidate_recall@100 | 0.021416 | 0.019392 | 0.023401 | 0.216474 |
| W11 | recent | candidate_recall@200 | -0.004479 | -0.006715 | -0.002320 | -0.026730 |
| W11 | decayed | ap@12 | 0.017326 | 0.016444 | 0.018209 | 2.618447 |
| W11 | decayed | candidate_recall@100 | 0.017471 | 0.015512 | 0.019286 | 0.169825 |
| W11 | decayed | candidate_recall@200 | 0.001397 | -0.000698 | 0.003503 | 0.008640 |
| W11 | repeat | ap@12 | -0.000015 | -0.000316 | 0.000296 | -0.000645 |
| W11 | repeat | candidate_recall@100 | 0.026598 | 0.025349 | 0.027881 | 0.283727 |
| W11 | repeat | candidate_recall@200 | 0.036327 | 0.034903 | 0.037761 | 0.286553 |
| W11 | cosine | ap@12 | 0.014407 | 0.013564 | 0.015258 | 1.510631 |
| W11 | cosine | candidate_recall@100 | 0.046684 | 0.045324 | 0.048020 | 0.633762 |
| W11 | cosine | candidate_recall@200 | 0.052524 | 0.051012 | 0.053993 | 0.475010 |
| W11 | cooccurrence | ap@12 | 0.011521 | 0.010646 | 0.012424 | 0.927421 |
| W11 | cooccurrence | candidate_recall@100 | 0.018001 | 0.016721 | 0.019289 | 0.175883 |
| W11 | cooccurrence | candidate_recall@200 | 0.023360 | 0.022017 | 0.024679 | 0.167167 |

### Label-shuffle diagnostics

Predictions fixed; label sets permuted among the same customer IDs using seed 42. No minimum decline is imposed. Constant global-popularity predictions should preserve macro scores under label permutation. Personalised methods may lose their user-specific signal.

| Week | Model | Original MAP@12 | Shuffled MAP@12 | Change |
| --- | --- | ---: | ---: | ---: |
| W9 | recent | 0.006828 | 0.006828 | 0.000000 |
| W9 | decayed | 0.006775 | 0.006775 | 0.000000 |
| W9 | repeat | 0.019048 | 0.003085 | -0.015964 |
| W9 | cosine | 0.008975 | 0.002151 | -0.006823 |
| W9 | cooccurrence | 0.010995 | 0.003453 | -0.007542 |
| W9 | hybrid | 0.018783 | 0.003453 | -0.015331 |
| W10 | recent | 0.006732 | 0.006732 | 0.000000 |
| W10 | decayed | 0.007275 | 0.007275 | 0.000000 |
| W10 | repeat | 0.022293 | 0.003069 | -0.019224 |
| W10 | cosine | 0.009891 | 0.002389 | -0.007502 |
| W10 | cooccurrence | 0.012583 | 0.003654 | -0.008929 |
| W10 | hybrid | 0.021970 | 0.003181 | -0.018789 |
| W11 | recent | 0.006604 | 0.006604 | 0.000000 |
| W11 | decayed | 0.006617 | 0.006617 | 0.000000 |
| W11 | repeat | 0.023959 | 0.002279 | -0.021680 |
| W11 | cosine | 0.009537 | 0.001803 | -0.007733 |
| W11 | cooccurrence | 0.012422 | 0.003268 | -0.009155 |
| W11 | hybrid | 0.023943 | 0.002893 | -0.021050 |

### Runtime and sparse storage

| Week | Suite fit s | Whole fold s, incl bootstrap | Process peak RSS GiB | Cosine graph MiB | Cooccurrence graph MiB | Largest sparse product block nnz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 20.62 | 280.79 | 1.501 | 10.36 | 7.77 | 82330 |
| W10 | 22.27 | 262.66 | 1.534 | 10.33 | 7.70 | 63017 |
| W11 | 23.37 | 260.34 | 2.269 | 10.41 | 7.68 | 61632 |

Recommendation generation and evaluation timings by model (means over completed folds):

| Model | Recommend s | Evaluate/shuffle s |
| --- | ---: | ---: |
| recent | 20.63 | 10.92 |
| decayed | 21.51 | 10.61 |
| repeat | 22.53 | 10.98 |
| cosine | 27.14 | 11.59 |
| cooccurrence | 25.62 | 11.20 |
| hybrid | 47.31 | 11.45 |

### Source complementarity

These are oracle recalls of unions of each source’s top-200 candidates. A two-source union can have up to 400 items and the five-source union up to 1,000; these are diagnostics, **not** Recall@200 at an equal candidate budget.

| Candidate union | Mean oracle recall |
| --- | ---: |
| recent+decayed | 0.191640 |
| recent+repeat | 0.221295 |
| recent+cosine | 0.222498 |
| recent+cooccurrence | 0.230052 |
| decayed+repeat | 0.204127 |
| decayed+cosine | 0.206591 |
| decayed+cooccurrence | 0.212943 |
| repeat+cosine | 0.144326 |
| repeat+cooccurrence | 0.151778 |
| cosine+cooccurrence | 0.141452 |
| all_five_sources_union | 0.261990 |

The strongest measured pair union is **recent+cooccurrence (0.230052)**, versus strongest single-source CR@200 **0.174696**. This shows relevant candidate complementarity, without proving the fixed-budget hybrid ranks or allocates it optimally.

## Interpretation and limitations

Across the subset search, best MAP@12 is **repeat, bundle A: 0.021296**. Best Candidate Recall@200 is **recent, bundle A: 0.166921**.

The hybrid is not assumed to win. Its MAP, candidate recall and paired intervals above show exactly where it improves or loses. Quota ordering trades precision at early ranks against candidate breadth; raw cosine/cooccurrence scores are not a learned ranker. Repeat purchase is useful for top-12 despite limited aggregate repeat prevalence, while global popularity can retrieve broader demand.

Cold-start results rely on popularity sources and historical fallback; no metadata-based cold-start model exists. Sparsity, time-varying demand and ineligible/new label articles remain difficult. Labels retain ineligible articles, so scores are not artificially improved by filtering truth. Tail excludes users with no relevant historical-tail articles; segment sizes are explicit.

Runtime is machine/run-specific. Process RSS is the process high-water mark, not an incremental per-model allocation; graph MiB includes CSR payload only, not all Python state. Full W9 gates later full folds on 1,800 seconds / 8 GiB. Small blocks bound the possible product dimensions but are not a hard OS allocator limit. LRU source-list caches are bounded to 128 users per fitted cutoff/config suite; no cross-fold disk reuse.

R4 should compare against both best MAP and best Candidate Recall@100/200 on the same population/catalogue, not only against this hybrid. The subset and full catalogue tasks differ; report them separately. Future neural models may need approximate search later, but R4 is not implemented here.

### Reproduction

```bash
source .venv/bin/activate
python -m pytest -q
python scripts/run_baselines.py --config configs/baselines.toml --mode subset
python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile A
python scripts/summarize_baselines.py --subset-run outputs/r3/20261210-014303-665715/results.json --full-run outputs/r3/20261210-014610-412180/results.json
```

Each experiment writes a new ignored timestamped directory. Replace the two report paths with the newly printed paths when reproducing. Per-user score Parquet, graph stats, exact config, code/history hashes and per-fold CIs stay in ignored outputs; compact aggregate results and logs are committed. No W12 outcomes or final.yaml are used.

<!-- R4 measured results -->

# R4 — neural retrieval development results

Source: `outputs/r4/20261211-152118-582953/results.json`. Exact configuration and source hashes are in that ignored report; dependencies: `{'torch': '2.9.1', 'faiss-cpu': '1.13.2', 'numpy': '2.5.5', 'pandas': '3.1.2'}`. These are actual cpu subset experiments, not full-population results. W12 outcomes remain sealed.

## Architecture and selection

ID embedding 64 → Linear 64 → ReLU → Linear 64 → L2 normalization, independently for each tower. No static or behavioural features are enabled. Historical ID maps reserve 0; transaction rows (including duplicates) are shuffled once per epoch without replacement. No dense user-item matrix, dropout, scheduler or logQ correction.

AdamW lr=0.001, weight decay=0.0001, batch=256, temperature=0.1, seed=42, CPU threads=4, maximum epochs=10. Select the earliest epoch with maximum development Candidate Recall@200 separately in each fold. Each fold starts from fresh weights. This selection uses W9–W11 labels and the metrics are exploratory, not unbiased final-test estimates.

| Week | History rows | Historical users | Eligible articles | Label users / cold | Parameters | Selected epoch | Train seconds (all epochs) | Final neural index + retrieval seconds | Peak process GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 233,690 | 38,531 | 21,168 | 7,982 / 3,028 | 3,837,504 | 10 | 85.33 | 2.54 | 1.115 |
| W10 | 261,814 | 41,559 | 22,293 | 7,600 / 2,670 | 4,103,296 | 10 | 112.68 | 2.72 | 1.126 |
| W11 | 288,496 | 44,229 | 23,409 | 7,144 / 2,351 | 4,345,600 | 10 | 154.21 | 2.61 | 1.126 |

Overfit diagnostic: 8 distinct pairs, 160 steps; loss 2.798217 → 0.023000, positive top-1 accuracy 100.0%; finite gradients, first ID-gradient L1=2.984078, parameter updates verified. This establishes toy learnability, not generalization.

Tensor shapes: IDs `(B,)` int64; lookup `(B,64)`, output `(B,64)`; scores/mask `(B,B)`; targets `(B,)`; article vectors `(I,64)` float32; query scores `(64,I)`. Parameter count is `(U+I+2)*id_dim + 2*((id_dim+1)*hidden_dim+(hidden_dim+1)*embedding_dim)`. Stored vectors require `I*D*4` bytes and bounded query scores `query_batch_size*I*4`; these exclude optimizer/Python memory. RSS above is the process high-water mark, not an incremental per-fold allocation.

## Equal-population comparison

Values below are unweighted W9–W11 fold means. Recent is the strongest individual R3 CR200 baseline; repeat is strongest on MAP. Same-run R3 profile A is recomputed on exactly the same subset/catalogue. The combined pool admits half classical-hybrid then half new neural items, deduplicates and fills to a **fixed total K**, independently for K=12/100/200. No unlike scores are added.

| Model | map@12 | recall@12 | ndcg@12 | candidate_recall@100 | candidate_recall@200 | long_tail_recall@12 | long_tail_recall@200 | coverage@12 | coverage@100 | coverage@200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 0.006556 | 0.021074 | 0.012677 | 0.103665 | 0.166921 | 0.000000 | 0.029238 | 0.000539 | 0.004494 | 0.008988 |
| repeat | 0.021296 | 0.039521 | 0.030209 | 0.087438 | 0.116705 | 0.024514 | 0.025576 | 0.487024 | 0.560119 | 0.560923 |
| hybrid | 0.020377 | 0.039105 | 0.029090 | 0.103301 | 0.143680 | 0.019959 | 0.040308 | 0.584618 | 0.929327 | 0.939889 |
| neural | 0.003302 | 0.008082 | 0.005527 | 0.031874 | 0.047596 | 0.003353 | 0.014096 | 0.876535 | 1.000000 | 1.000000 |
| combined | 0.019127 | 0.029946 | 0.025368 | 0.072504 | 0.104379 | 0.018982 | 0.040186 | 0.861492 | 0.999943 | 1.000000 |

Tail excludes the historical top 10% of eligible articles by transaction count, with ID ties; users with no relevant tail article are excluded from tail means. New/ineligible truth stays in ordinary metric denominators. Coverage is distinct returned eligible articles/catalogue.

### Per-fold scores and segments

| Week | Model | MAP12 | CR100 | CR200 | Tail R12 | Tail R200 | Tail users | Cold users | Cold AP12 | Cold CR200 | Returning users | Returning AP12 | Returning CR200 | Shuffled-label MAP12 | Recommend seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | recent | 0.006904 | 0.110503 | 0.172388 | 0.000000 | 0.039557 | 6045 | 3028 | 0.006874 | 0.172059 | 4954 | 0.006922 | 0.172588 | 0.006904 | 2.307 |
| W9 | repeat | 0.019111 | 0.076200 | 0.103190 | 0.019446 | 0.020619 | 6045 | 3028 | 0.005359 | 0.084930 | 4954 | 0.027517 | 0.114351 | 0.002921 | 2.222 |
| W9 | hybrid | 0.018281 | 0.098328 | 0.135414 | 0.015885 | 0.034391 | 6045 | 3028 | 0.005864 | 0.110725 | 4954 | 0.025870 | 0.150504 | 0.002837 | 4.719 |
| W9 | neural | 0.002746 | 0.028982 | 0.043439 | 0.001845 | 0.011581 | 6045 | 3028 | 0.005359 | 0.084930 | 4954 | 0.001149 | 0.018078 | 0.001884 | 2.539 |
| W9 | combined | 0.017113 | 0.068952 | 0.098627 | 0.015144 | 0.034343 | 6045 | 3028 | 0.005864 | 0.110725 | 4954 | 0.023988 | 0.091233 | 0.002086 | 8.871 |
| W10 | recent | 0.006824 | 0.106742 | 0.171044 | 0.000000 | 0.019417 | 5660 | 2670 | 0.005773 | 0.168295 | 4930 | 0.007394 | 0.172533 | 0.006824 | 2.305 |
| W10 | repeat | 0.022101 | 0.090909 | 0.120664 | 0.025772 | 0.026538 | 5660 | 2670 | 0.005583 | 0.102112 | 4930 | 0.031046 | 0.130711 | 0.002994 | 2.934 |
| W10 | hybrid | 0.020945 | 0.104623 | 0.146299 | 0.021771 | 0.041277 | 5660 | 2670 | 0.006111 | 0.114170 | 4930 | 0.028979 | 0.163700 | 0.003441 | 4.961 |
| W10 | neural | 0.003682 | 0.033758 | 0.051583 | 0.004273 | 0.016897 | 5660 | 2670 | 0.005583 | 0.102112 | 4930 | 0.002653 | 0.024217 | 0.001851 | 2.721 |
| W10 | combined | 0.019639 | 0.073964 | 0.106437 | 0.020666 | 0.041341 | 5660 | 2670 | 0.006111 | 0.114170 | 4930 | 0.026966 | 0.102249 | 0.002839 | 9.402 |
| W11 | recent | 0.005940 | 0.093749 | 0.157332 | 0.000000 | 0.028742 | 5133 | 2351 | 0.006047 | 0.161018 | 4793 | 0.005888 | 0.155523 | 0.005940 | 2.149 |
| W11 | repeat | 0.022677 | 0.095206 | 0.126262 | 0.028324 | 0.029571 | 5133 | 2351 | 0.004043 | 0.106187 | 4793 | 0.031817 | 0.136109 | 0.002312 | 2.007 |
| W11 | hybrid | 0.021904 | 0.106952 | 0.149326 | 0.022221 | 0.045255 | 5133 | 2351 | 0.006175 | 0.115387 | 4793 | 0.029619 | 0.165973 | 0.003791 | 4.390 |
| W11 | neural | 0.003478 | 0.032881 | 0.047766 | 0.003942 | 0.013810 | 5133 | 2351 | 0.004043 | 0.106187 | 4793 | 0.003200 | 0.019110 | 0.001052 | 2.615 |
| W11 | combined | 0.020630 | 0.074595 | 0.108072 | 0.021136 | 0.044874 | 5133 | 2351 | 0.006175 | 0.115387 | 4793 | 0.027720 | 0.104484 | 0.003050 | 8.075 |

Recommendation times exclude classical fitting. Neural includes selected CPU index construction and shared top200 retrieval; classical methods evaluate separate 12/100/200 requests, and combined includes both. These timings are not identical computational workloads. Label shuffle permutes truth among the same customers with predictions fixed. It is an association diagnostic, not a required arbitrary decline threshold. Cold neural users receive all-history R3 popularity, so their output is independent of learned user embeddings.

### Paired user bootstrap (new minus baseline)

2000 resamples, seed 42, 95% percentile intervals, paired within a fold. Repeated customers across folds are not pooled as independent rows. Selection and multiple comparisons remain limitations.

| Week | Comparison | Metric | Difference | 95% interval |
| --- | --- | --- | ---: | --- |
| W9 | neural_minus_recent | ap@12 | -0.004158 | [-0.005249, -0.003153] |
| W9 | neural_minus_recent | candidate_recall@100 | -0.081520 | [-0.086946, -0.076161] |
| W9 | neural_minus_recent | candidate_recall@200 | -0.128949 | [-0.135521, -0.122603] |
| W9 | neural_minus_repeat | ap@12 | -0.016365 | [-0.018591, -0.014304] |
| W9 | neural_minus_repeat | candidate_recall@100 | -0.047217 | [-0.051077, -0.043163] |
| W9 | neural_minus_repeat | candidate_recall@200 | -0.059751 | [-0.064066, -0.055353] |
| W9 | neural_minus_hybrid | ap@12 | -0.015535 | [-0.017787, -0.013364] |
| W9 | neural_minus_hybrid | candidate_recall@100 | -0.069346 | [-0.074007, -0.064887] |
| W9 | neural_minus_hybrid | candidate_recall@200 | -0.091975 | [-0.097186, -0.086629] |
| W9 | combined_minus_hybrid | ap@12 | -0.001168 | [-0.001395, -0.000965] |
| W9 | combined_minus_hybrid | candidate_recall@100 | -0.029377 | [-0.032318, -0.026595] |
| W9 | combined_minus_hybrid | candidate_recall@200 | -0.036786 | [-0.039948, -0.033732] |
| W9 | combined_minus_recent | ap@12 | +0.010209 | [+0.007964, +0.012468] |
| W9 | combined_minus_recent | candidate_recall@100 | -0.041551 | [-0.047659, -0.035797] |
| W9 | combined_minus_recent | candidate_recall@200 | -0.073761 | [-0.080306, -0.067231] |
| W9 | combined_minus_neural | ap@12 | +0.014367 | [+0.012209, +0.016627] |
| W9 | combined_minus_neural | candidate_recall@100 | +0.039969 | [+0.036271, +0.043845] |
| W9 | combined_minus_neural | candidate_recall@200 | +0.055188 | [+0.050928, +0.059423] |
| W10 | neural_minus_recent | ap@12 | -0.003142 | [-0.004460, -0.001687] |
| W10 | neural_minus_recent | candidate_recall@100 | -0.072984 | [-0.078545, -0.067378] |
| W10 | neural_minus_recent | candidate_recall@200 | -0.119461 | [-0.126585, -0.112729] |
| W10 | neural_minus_repeat | ap@12 | -0.018418 | [-0.020764, -0.016164] |
| W10 | neural_minus_repeat | candidate_recall@100 | -0.057151 | [-0.061502, -0.052887] |
| W10 | neural_minus_repeat | candidate_recall@200 | -0.069081 | [-0.074038, -0.064368] |
| W10 | neural_minus_hybrid | ap@12 | -0.017263 | [-0.019690, -0.014965] |
| W10 | neural_minus_hybrid | candidate_recall@100 | -0.070865 | [-0.075739, -0.066088] |
| W10 | neural_minus_hybrid | candidate_recall@200 | -0.094716 | [-0.100324, -0.089371] |
| W10 | combined_minus_hybrid | ap@12 | -0.001306 | [-0.001550, -0.001060] |
| W10 | combined_minus_hybrid | candidate_recall@100 | -0.030659 | [-0.033690, -0.027685] |
| W10 | combined_minus_hybrid | candidate_recall@200 | -0.039863 | [-0.043457, -0.036400] |
| W10 | combined_minus_recent | ap@12 | +0.012815 | [+0.010272, +0.015514] |
| W10 | combined_minus_recent | candidate_recall@100 | -0.032778 | [-0.039076, -0.026170] |
| W10 | combined_minus_recent | candidate_recall@200 | -0.064607 | [-0.071702, -0.057412] |
| W10 | combined_minus_neural | ap@12 | +0.015957 | [+0.013630, +0.018382] |
| W10 | combined_minus_neural | candidate_recall@100 | +0.040205 | [+0.036470, +0.044153] |
| W10 | combined_minus_neural | candidate_recall@200 | +0.054854 | [+0.050498, +0.059179] |
| W11 | neural_minus_recent | ap@12 | -0.002463 | [-0.003928, -0.001092] |
| W11 | neural_minus_recent | candidate_recall@100 | -0.060868 | [-0.066321, -0.055549] |
| W11 | neural_minus_recent | candidate_recall@200 | -0.109566 | [-0.116738, -0.103148] |
| W11 | neural_minus_repeat | ap@12 | -0.019199 | [-0.021742, -0.016772] |
| W11 | neural_minus_repeat | candidate_recall@100 | -0.062325 | [-0.066933, -0.057681] |
| W11 | neural_minus_repeat | candidate_recall@200 | -0.078496 | [-0.083650, -0.073141] |
| W11 | neural_minus_hybrid | ap@12 | -0.018426 | [-0.020917, -0.016028] |
| W11 | neural_minus_hybrid | candidate_recall@100 | -0.074071 | [-0.079048, -0.068688] |
| W11 | neural_minus_hybrid | candidate_recall@200 | -0.101560 | [-0.107543, -0.095443] |
| W11 | combined_minus_hybrid | ap@12 | -0.001275 | [-0.001512, -0.001051] |
| W11 | combined_minus_hybrid | candidate_recall@100 | -0.032357 | [-0.035437, -0.029178] |
| W11 | combined_minus_hybrid | candidate_recall@200 | -0.041254 | [-0.045005, -0.037727] |
| W11 | combined_minus_recent | ap@12 | +0.014689 | [+0.012006, +0.017330] |
| W11 | combined_minus_recent | candidate_recall@100 | -0.019154 | [-0.025390, -0.012915] |
| W11 | combined_minus_recent | candidate_recall@200 | -0.049260 | [-0.056569, -0.042497] |
| W11 | combined_minus_neural | ap@12 | +0.017152 | [+0.014794, +0.019650] |
| W11 | combined_minus_neural | candidate_recall@100 | +0.041714 | [+0.037614, +0.045684] |
| W11 | combined_minus_neural | candidate_recall@200 | +0.060306 | [+0.055416, +0.065071] |

## What the evidence says

Neural mean CR200 is **0.047596**, recent popularity **0.166921**, classical hybrid **0.143680**. Fixed-budget combined CR200 is **0.104379**. The neural run does not outperform the strongest classical retrieval comparator; do not promote it as a performance improvement.

The oracle union of hybrid top-200 and neural top-200 has mean recall **0.149310**, versus hybrid **0.143680**. Any gain indicates complementary relevant candidates, but this union may contain 400 items and is **not** equal-budget Recall@200. The measured 50/50 allocator loses useful classical slots; complementarity alone does not justify that allocation.

Neural tail recall@200=0.014096 versus recent=0.029238 and hybrid=0.040308. Read tail recall alongside coverage: a wider output vocabulary alone does not establish relevance.

Neural returning-customer CR200 ranges 0.018078–0.024217, while its cold popularity fallback ranges 0.084930–0.106187. The main measured weakness is personalized next-week relevance, rather than catalogue breadth: neural candidate coverage@200 is 1.000000. Exact-search tests agree and emitted recommendations are eligible. This does not prove a single causal explanation.

The toy optimization succeeds; real training loss and next-week retrieval measure different properties on sparse, truncated purchase history. Cold users cannot acquire personalized vectors; current folds also have unseen/ineligible articles. Uncorrected transaction-frequency negatives, other historical positives treated as negatives, changing fashion demand, and a short training schedule are plausible contributors, not causally proven explanations. Training loss alone is insufficient. A cosine objective without logQ does not guarantee popularity-dominated outputs; inspect actual coverage/tail metrics rather than assuming that effect.

R5 should isolate the effect of training-only item-sampling probabilities (logQ) against this uncorrected reference, retain duplicate masks and the identical folds/candidate budget, and inspect loss, embedding spread, head/tail recall and returning-customer performance. More epochs or safe historical behaviour representations are separate experiments; no such feature or logQ is implemented here. Choose the practical retriever from these measured comparisons, not from model complexity.

### Bounded epoch extension

The initial 5-epoch run `outputs/r4/20261211-151026-919615/results.json` had mean neural CR200=0.042965. Continued loss reduction and mostly late checkpoint selection prompted one predeclared extension to 10 epochs with all other training settings unchanged. This is a development experiment, not independent validation.

| Week | Initial selected epoch | Initial neural CR200 | Extended selected epoch | Extended neural CR200 |
| --- | ---: | ---: | ---: | ---: |
| W9 | 5 | 0.039413 | 10 | 0.043439 |
| W10 | 5 | 0.045036 | 10 | 0.051583 |
| W11 | 5 | 0.044445 | 10 | 0.047766 |
### Training-only embedding inspection

2048 uniformly sampled training records without replacement; seed42; permuted comparison excludes same target ID; top1 among contiguous sample batches of at most128; all historical item vectors for spread.

Training-fit diagnostics only; neither validation performance nor causal evidence about negative sampling.

| Week | Observed pair mean cosine | Permuted different-item mean cosine | Batch128 training item top1 | All-item mean pairwise cosine | Sample user mean pairwise cosine | Mean coordinate std |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 0.276606 | 0.045594 | 0.215820 | 0.061663 | 0.064537 | 0.120706 |
| W10 | 0.275079 | 0.035253 | 0.234375 | 0.059594 | 0.051639 | 0.120878 |
| W11 | 0.276518 | 0.041484 | 0.213867 | 0.061451 | 0.085017 | 0.120735 |

A positive training-pair gap establishes fitted association, not future relevance. Mean pairwise cosine and coordinate variation describe vector spread; they cannot on their own establish semantic quality or explain poor validation recall.

## Reproduce and limits

```bash
source .venv/bin/activate
python -m pytest -q
python scripts/train_two_tower.py --config configs/two_tower.toml
python scripts/train_two_tower.py --config configs/two_tower_extended.toml
python scripts/summarize_two_tower.py --run outputs/r4/20261211-152118-582953/results.json --reference-run outputs/r4/20261211-151026-919615/results.json
```

Each run writes new ignored output paths. Checkpoints include state, maps/history, optimizer state, config and epoch; loading verifies identity. Vector artifacts also bind to a model-weight fingerprint. Checkpoint loading supports inference; exact mid-training resume/RNG restoration is not implemented.

The GPU notebook is an unexecuted remote template that reuses this entry point. Only the execution device recorded above is measured; no full-population neural result is claimed. The pinned macOS wheels require isolated FAISS subprocess search due to an observed duplicate OpenMP runtime abort; Linux uses direct IndexFlatIP. The matrix backend is the measured local default. No approximate index, W12 evaluation, R5 correction or R6 ranker exists.

![Measured R4 loss and development retrieval curves](figures/r4/training.png)

![Measured equal-budget R4 comparison](figures/r4/comparison.png)

<!-- R5 measured results -->

# R5 — controlled logQ correction

Actual run: `outputs/r5/20261214-141351-638791/results.json`; device `cpu`; versions `{'torch': '2.9.1', 'numpy': '2.5.5', 'pandas': '3.1.2', 'pyarrow': '26.0.1', 'faiss-cpu': '1.13.2'}`. Six complete subset fold/arm runs; W12 remains sealed. No R6 ranker or remote/full-population training is claimed.

## Implementation and controlled protocol

Estimate Q(article)=count/N on the actual pre-cutoff purchase-pair column. Uniform row shuffling without replacement preserves this marginal; duplicate purchase records remain rows. No label frequencies, smoothing or clipping. Unknown/zero-count slots have neutral storage and are rejected at training lookup.

Training logits are `U @ V.T / temperature - batch_log_q[None,:]`. Correct both positive and negative columns, then apply the unchanged duplicate-positive mask and stable diagonal cross-entropy. No other-positive mask or logQ adjustment at inference. The marginal-Q correction is approximate for the finite without-replacement/masked batch, not a claim of unbiased full-catalogue likelihood.

Architecture and optimizer match R4: ID64, hidden64, output64, ReLU and L2; AdamW lr0.001, weight decay0.0001, batch256, temperature0.1, seed42, 10 epochs. Each fold/arm starts fresh, selecting best dev CR200 with earliest ties. Initial weights, pair population/Q and every epoch order match across arms; classical aggregates are also checked equal.

| Week | History pairs | Eligible items | Evaluated / cold users | Head / tail truth users | Unseen target users / pairs | Mean unseen truth share | Min Q | Max Q |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | 233,690 | 21,168 | 7,982 / 3,028 | 4,925 / 6,045 | 1,652 / 2,256 | 0.085579 | 0.00000428 | 0.001566 |
| W10 | 261,814 | 22,293 | 7,600 / 2,670 | 4,773 / 5,660 | 1,623 / 2,465 | 0.091031 | 0.00000382 | 0.001570 |
| W11 | 288,496 | 23,409 | 7,144 / 2,351 | 4,646 / 5,133 | 1,595 / 2,271 | 0.092638 | 0.00000347 | 0.001650 |

Head is ceil(10% of eligible items), ordered historical count descending/ID ascending; tail is the rest, identical to R2. Head/tail recalls are macro means over users with at least one truth item in that segment; report counts above and exclude empty segments, never fill undefined values with zero. Unseen target counts are distinct customer/article pairs, not raw records. Their recall is zero because they are ineligible; they remain in the primary overall denominator.

## Equal-budget mean development results

Unweighted means across W9–W11. Fresh uncorrected/corrected models use identical examples and catalogue. Classical profile A is recomputed on the same population; recent is strongest R3 CR200, repeat strongest MAP. Combined pools use a fixed total200 (half classical-hybrid, half new neural, deduplicate/fill); actual budget-specific12/100 pools are evaluated separately.

| Model | map@12 | recall@12 | ndcg@12 | candidate_recall@100 | candidate_recall@200 | head_recall@200 | long_tail_recall@200 | coverage@200 | retrieved_head_fraction@200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 0.006556 | 0.021074 | 0.012677 | 0.103665 | 0.166921 | 0.377422 | 0.029238 | 0.008988 | 0.881667 |
| repeat | 0.021296 | 0.039521 | 0.030209 | 0.087438 | 0.116705 | 0.243973 | 0.025576 | 0.560923 | 0.986185 |
| classical hybrid | 0.020377 | 0.039105 | 0.029090 | 0.103301 | 0.143680 | 0.293112 | 0.040308 | 0.939889 | 0.756392 |
| uncorrected neural | 0.003302 | 0.008082 | 0.005527 | 0.031874 | 0.047596 | 0.094111 | 0.014096 | 1.000000 | 0.414774 |
| logQ neural | 0.004082 | 0.011530 | 0.007785 | 0.058952 | 0.090041 | 0.214761 | 0.000000 | 0.028470 | 0.998811 |
| classical + uncorrected | 0.019127 | 0.029946 | 0.025368 | 0.072504 | 0.104379 | 0.195199 | 0.040186 | 1.000000 | 0.482198 |
| classical + logQ | 0.019542 | 0.033462 | 0.026845 | 0.088666 | 0.125894 | 0.251664 | 0.037296 | 0.939827 | 0.776023 |

Coverage is distinct returned eligible items/catalogue; retrieved head fraction measures output exposure, not relevant hits. A lower exposure count alone is not a relevance gain.

### Per-fold neural and combined performance

| Week | Arm / model | Selected epoch | MAP12 | NDCG12 | CR100 | CR200 | Head R100 | Head R200 | Tail R100 | Tail R200 | Cold CR200 | Returning CR200 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | uncorrected / neural | 10 | 0.002746 | 0.005096 | 0.028982 | 0.043439 | 0.061913 | 0.093608 | 0.006640 | 0.011581 | 0.084930 | 0.018078 |
| W9 | uncorrected / combined | 10 | 0.017113 | 0.022976 | 0.068952 | 0.098627 | 0.128403 | 0.194297 | 0.027170 | 0.034343 | 0.110725 | 0.091233 |
| W10 | uncorrected / neural | 10 | 0.003682 | 0.006168 | 0.033758 | 0.051583 | 0.066377 | 0.100944 | 0.010136 | 0.016897 | 0.102112 | 0.024217 |
| W10 | uncorrected / combined | 10 | 0.019639 | 0.025773 | 0.073964 | 0.106437 | 0.127438 | 0.199791 | 0.035248 | 0.041341 | 0.114170 | 0.102249 |
| W11 | uncorrected / neural | 10 | 0.003478 | 0.005316 | 0.032881 | 0.047766 | 0.058735 | 0.087781 | 0.010201 | 0.013810 | 0.106187 | 0.019110 |
| W11 | uncorrected / combined | 10 | 0.020630 | 0.027355 | 0.074595 | 0.108072 | 0.122031 | 0.191509 | 0.036143 | 0.044874 | 0.115387 | 0.104484 |
| W9 | logq / neural | 2 | 0.004310 | 0.008126 | 0.052666 | 0.079804 | 0.130164 | 0.197545 | 0.000000 | 0.000000 | 0.084930 | 0.076671 |
| W9 | logq / combined | 2 | 0.017503 | 0.024342 | 0.082648 | 0.117400 | 0.163678 | 0.245318 | 0.026512 | 0.031343 | 0.110725 | 0.121479 |
| W10 | logq / neural | 1 | 0.004359 | 0.007947 | 0.061131 | 0.091800 | 0.148774 | 0.223556 | 0.000000 | 0.000000 | 0.102112 | 0.086215 |
| W10 | logq / combined | 1 | 0.020020 | 0.027167 | 0.089487 | 0.128243 | 0.168704 | 0.258023 | 0.033718 | 0.038564 | 0.114170 | 0.135865 |
| W11 | logq / neural | 2 | 0.003577 | 0.007284 | 0.063059 | 0.098520 | 0.141753 | 0.223181 | 0.000000 | 0.000000 | 0.106187 | 0.094759 |
| W11 | logq / combined | 2 | 0.021102 | 0.029028 | 0.093862 | 0.132039 | 0.167519 | 0.251650 | 0.035066 | 0.041980 | 0.115387 | 0.140207 |

Cold neural users receive exactly the R3 all-history popularity fallback. Correction cannot change that branch. These are development-selected checkpoints; intervals below do not remove selection bias.

### Popularity of retrieved occurrences and measured runtime

Popularity statistics count an item once per appearance across user lists, using training-only transaction counts. Quantiles are within a fold over output occurrences. Coverage instead counts distinct items. Neural inference includes selected CPU checkpoint indexing plus shared200 retrieval; combined also includes classical list construction. Export and per-epoch validation are separate from optimizer time. Peak RSS is the whole process high-water mark, not isolated model or GPU memory.

| Week | Arm | Final loss | Epoch | Optimizer seconds | Index + neural retrieval seconds | Export seconds | Peak RSS GiB | Head slots@200 | Mean historical count | Count p25 / median / p75 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | uncorrected | 4.431640 | 10 | 94.07 | 2.51 | 51.83 | 1.297 | 0.438168 | 60.397 | 2 / 15 / 112 |
| W10 | uncorrected | 4.427821 | 10 | 109.41 | 2.79 | 45.95 | 1.297 | 0.413028 | 61.816 | 2 / 13 / 119 |
| W11 | uncorrected | 4.440640 | 10 | 127.56 | 2.68 | 39.34 | 1.297 | 0.393126 | 63.368 | 2 / 12 / 128 |
| W9 | logq | 4.536275 | 2 | 91.79 | 2.76 | 51.43 | 1.297 | 0.999999 | 136.933 | 101 / 125 / 152 |
| W10 | logq | 4.557721 | 1 | 124.14 | 3.27 | 47.44 | 1.297 | 0.996435 | 148.199 | 110 / 133 / 169 |
| W11 | logq | 4.556002 | 2 | 124.83 | 2.64 | 38.64 | 1.297 | 1.000000 | 163.829 | 121 / 141 / 183 |

Loss magnitudes across objectives are not directly comparable: logQ changes the choice logits. Compare each curve within its objective and use retrieval metrics for model selection.

## Paired evaluation uncertainty

2000 paired customer resamples per fold, 95% percentile intervals, seed42. Customer IDs are explicitly aligned. Segment CIs use the same nonempty-truth segment users. Relative delta is delta/abs(baseline mean), undefined for baseline0. No cross-fold pooling, training-seed variance or multiple-comparison correction.

| Week | Comparison | Metric | Users | Absolute delta | Relative delta | 95% interval | Direction |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| W9 | logq_minus_uncorrected | ap@12 | 7982 | +0.001565 | 0.569757 | [+0.000861, +0.002339] | positive |
| W9 | logq_minus_uncorrected | ndcg@12 | 7982 | +0.003030 | 0.594602 | [+0.002023, +0.004036] | positive |
| W9 | logq_minus_uncorrected | candidate_recall@100 | 7982 | +0.023684 | 0.817186 | [+0.020562, +0.026790] | positive |
| W9 | logq_minus_uncorrected | candidate_recall@200 | 7982 | +0.036365 | 0.837152 | [+0.032489, +0.040166] | positive |
| W9 | logq_minus_uncorrected | head_recall@100 | 4925 | +0.068251 | 1.102364 | [+0.061578, +0.075097] | positive |
| W9 | logq_minus_uncorrected | head_recall@200 | 4925 | +0.103937 | 1.110339 | [+0.096117, +0.111908] | positive |
| W9 | logq_minus_uncorrected | long_tail_recall@100 | 6045 | -0.006640 | -1.000000 | [-0.008535, -0.004846] | negative |
| W9 | logq_minus_uncorrected | long_tail_recall@200 | 6045 | -0.011581 | -1.000000 | [-0.014059, -0.009208] | negative |
| W9 | logq_minus_uncorrected | retrieved_head_fraction@200 | 7982 | +0.561830 | 1.282225 | [+0.551869, +0.571138] | positive |
| W9 | logq_minus_uncorrected | retrieved_mean_log1p_count@200 | 7982 | +1.885723 | 0.633574 | [+1.852232, +1.916988] | positive |
| W9 | combined_logq_minus_combined_uncorrected | ap@12 | 7982 | +0.000390 | 0.022814 | [+0.000273, +0.000519] | positive |
| W9 | combined_logq_minus_combined_uncorrected | ndcg@12 | 7982 | +0.001366 | 0.059474 | [+0.001002, +0.001761] | positive |
| W9 | combined_logq_minus_combined_uncorrected | candidate_recall@100 | 7982 | +0.013696 | 0.198638 | [+0.011789, +0.015784] | positive |
| W9 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | 7982 | +0.018773 | 0.190339 | [+0.016570, +0.021174] | positive |
| W9 | combined_logq_minus_combined_uncorrected | head_recall@100 | 4925 | +0.035275 | 0.274720 | [+0.030668, +0.039752] | positive |
| W9 | combined_logq_minus_combined_uncorrected | head_recall@200 | 4925 | +0.051021 | 0.262596 | [+0.045428, +0.056408] | positive |
| W9 | combined_logq_minus_combined_uncorrected | long_tail_recall@100 | 6045 | -0.000658 | -0.024214 | [-0.001150, -0.000259] | negative |
| W9 | combined_logq_minus_combined_uncorrected | long_tail_recall@200 | 6045 | -0.003000 | -0.087342 | [-0.004302, -0.001791] | negative |
| W9 | combined_logq_minus_combined_uncorrected | retrieved_head_fraction@200 | 7982 | +0.282272 | 0.571585 | [+0.277297, +0.286977] | positive |
| W9 | combined_logq_minus_combined_uncorrected | retrieved_mean_log1p_count@200 | 7982 | +0.993867 | 0.320467 | [+0.976150, +1.010406] | positive |
| W9 | combined_logq_minus_classical_hybrid | ap@12 | 7982 | -0.000778 | -0.042532 | [-0.000975, -0.000576] | negative |
| W9 | combined_logq_minus_classical_hybrid | ndcg@12 | 7982 | -0.002152 | -0.081240 | [-0.002652, -0.001668] | negative |
| W9 | combined_logq_minus_classical_hybrid | candidate_recall@100 | 7982 | -0.015681 | -0.159471 | [-0.018366, -0.013046] | negative |
| W9 | combined_logq_minus_classical_hybrid | candidate_recall@200 | 7982 | -0.018014 | -0.133028 | [-0.020750, -0.015281] | negative |
| W9 | combined_logq_minus_classical_hybrid | head_recall@100 | 4925 | -0.035401 | -0.177826 | [-0.041550, -0.029914] | negative |
| W9 | combined_logq_minus_classical_hybrid | head_recall@200 | 4925 | -0.043986 | -0.152041 | [-0.050838, -0.037675] | negative |
| W9 | combined_logq_minus_classical_hybrid | long_tail_recall@100 | 6045 | -0.002753 | -0.094079 | [-0.003850, -0.001767] | negative |
| W9 | combined_logq_minus_classical_hybrid | long_tail_recall@200 | 6045 | -0.003048 | -0.088619 | [-0.004218, -0.001990] | negative |
| W9 | combined_logq_minus_classical_hybrid | retrieved_head_fraction@200 | 7982 | +0.020093 | 0.026577 | [+0.019365, +0.020797] | positive |
| W9 | combined_logq_minus_classical_hybrid | retrieved_mean_log1p_count@200 | 7982 | +0.094291 | 0.023568 | [+0.091115, +0.097489] | positive |
| W10 | logq_minus_uncorrected | ap@12 | 7600 | +0.000677 | 0.183830 | [-0.000307, +0.001590] | includes zero |
| W10 | logq_minus_uncorrected | ndcg@12 | 7600 | +0.001779 | 0.288390 | [+0.000524, +0.002891] | positive |
| W10 | logq_minus_uncorrected | candidate_recall@100 | 7600 | +0.027373 | 0.810843 | [+0.023712, +0.031177] | positive |
| W10 | logq_minus_uncorrected | candidate_recall@200 | 7600 | +0.040217 | 0.779653 | [+0.035832, +0.045039] | positive |
| W10 | logq_minus_uncorrected | head_recall@100 | 4773 | +0.082397 | 1.241343 | [+0.075314, +0.089565] | positive |
| W10 | logq_minus_uncorrected | head_recall@200 | 4773 | +0.122612 | 1.214649 | [+0.113888, +0.131015] | positive |
| W10 | logq_minus_uncorrected | long_tail_recall@100 | 5660 | -0.010136 | -1.000000 | [-0.012389, -0.007933] | negative |
| W10 | logq_minus_uncorrected | long_tail_recall@200 | 5660 | -0.016897 | -1.000000 | [-0.019729, -0.014091] | negative |
| W10 | logq_minus_uncorrected | retrieved_head_fraction@200 | 7600 | +0.583407 | 1.412514 | [+0.573995, +0.592655] | positive |
| W10 | logq_minus_uncorrected | retrieved_mean_log1p_count@200 | 7600 | +1.979454 | 0.673223 | [+1.947281, +2.010507] | positive |
| W10 | combined_logq_minus_combined_uncorrected | ap@12 | 7600 | +0.000381 | 0.019382 | [+0.000267, +0.000506] | positive |
| W10 | combined_logq_minus_combined_uncorrected | ndcg@12 | 7600 | +0.001393 | 0.054052 | [+0.001038, +0.001776] | positive |
| W10 | combined_logq_minus_combined_uncorrected | candidate_recall@100 | 7600 | +0.015524 | 0.209880 | [+0.013355, +0.017909] | positive |
| W10 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | 7600 | +0.021807 | 0.204879 | [+0.019208, +0.024645] | positive |
| W10 | combined_logq_minus_combined_uncorrected | head_recall@100 | 4773 | +0.041267 | 0.323819 | [+0.036429, +0.046514] | positive |
| W10 | combined_logq_minus_combined_uncorrected | head_recall@200 | 4773 | +0.058232 | 0.291465 | [+0.052079, +0.064120] | positive |
| W10 | combined_logq_minus_combined_uncorrected | long_tail_recall@100 | 5660 | -0.001530 | -0.043405 | [-0.002411, -0.000760] | negative |
| W10 | combined_logq_minus_combined_uncorrected | long_tail_recall@200 | 5660 | -0.002777 | -0.067178 | [-0.003974, -0.001685] | negative |
| W10 | combined_logq_minus_combined_uncorrected | retrieved_head_fraction@200 | 7600 | +0.294179 | 0.610263 | [+0.289423, +0.298827] | positive |
| W10 | combined_logq_minus_combined_uncorrected | retrieved_mean_log1p_count@200 | 7600 | +1.052350 | 0.336297 | [+1.034983, +1.068893] | positive |
| W10 | combined_logq_minus_classical_hybrid | ap@12 | 7600 | -0.000925 | -0.044165 | [-0.001147, -0.000690] | negative |
| W10 | combined_logq_minus_classical_hybrid | ndcg@12 | 7600 | -0.002381 | -0.080584 | [-0.002977, -0.001764] | negative |
| W10 | combined_logq_minus_classical_hybrid | candidate_recall@100 | 7600 | -0.015136 | -0.144668 | [-0.018185, -0.012326] | negative |
| W10 | combined_logq_minus_classical_hybrid | candidate_recall@200 | 7600 | -0.018056 | -0.123418 | [-0.021114, -0.015006] | negative |
| W10 | combined_logq_minus_classical_hybrid | head_recall@100 | 4773 | -0.035379 | -0.173356 | [-0.041594, -0.028949] | negative |
| W10 | combined_logq_minus_classical_hybrid | head_recall@200 | 4773 | -0.041754 | -0.139282 | [-0.047944, -0.035435] | negative |
| W10 | combined_logq_minus_classical_hybrid | long_tail_recall@100 | 5660 | -0.002743 | -0.075229 | [-0.004056, -0.001596] | negative |
| W10 | combined_logq_minus_classical_hybrid | long_tail_recall@200 | 5660 | -0.002713 | -0.065738 | [-0.003850, -0.001758] | negative |
| W10 | combined_logq_minus_classical_hybrid | retrieved_head_fraction@200 | 7600 | +0.020065 | 0.026535 | [+0.019296, +0.020825] | positive |
| W10 | combined_logq_minus_classical_hybrid | retrieved_mean_log1p_count@200 | 7600 | +0.101418 | 0.024856 | [+0.097918, +0.104900] | positive |
| W11 | logq_minus_uncorrected | ap@12 | 7144 | +0.000099 | 0.028572 | [-0.000986, +0.001128] | includes zero |
| W11 | logq_minus_uncorrected | ndcg@12 | 7144 | +0.001968 | 0.370176 | [+0.000709, +0.003236] | positive |
| W11 | logq_minus_uncorrected | candidate_recall@100 | 7144 | +0.030178 | 0.917807 | [+0.026755, +0.033969] | positive |
| W11 | logq_minus_uncorrected | candidate_recall@200 | 7144 | +0.050754 | 1.062552 | [+0.046195, +0.055848] | positive |
| W11 | logq_minus_uncorrected | head_recall@100 | 4646 | +0.083018 | 1.413449 | [+0.075817, +0.090573] | positive |
| W11 | logq_minus_uncorrected | head_recall@200 | 4646 | +0.135400 | 1.542475 | [+0.126005, +0.144508] | positive |
| W11 | logq_minus_uncorrected | long_tail_recall@100 | 5133 | -0.010201 | -1.000000 | [-0.012697, -0.007863] | negative |
| W11 | logq_minus_uncorrected | long_tail_recall@200 | 5133 | -0.013810 | -1.000000 | [-0.016677, -0.010970] | negative |
| W11 | logq_minus_uncorrected | retrieved_head_fraction@200 | 7144 | +0.606874 | 1.543711 | [+0.597083, +0.616519] | positive |
| W11 | logq_minus_uncorrected | retrieved_mean_log1p_count@200 | 7144 | +2.123776 | 0.728581 | [+2.089582, +2.158026] | positive |
| W11 | combined_logq_minus_combined_uncorrected | ap@12 | 7144 | +0.000473 | 0.022905 | [+0.000353, +0.000603] | positive |
| W11 | combined_logq_minus_combined_uncorrected | ndcg@12 | 7144 | +0.001672 | 0.061127 | [+0.001296, +0.002059] | positive |
| W11 | combined_logq_minus_combined_uncorrected | candidate_recall@100 | 7144 | +0.019267 | 0.258289 | [+0.016904, +0.021743] | positive |
| W11 | combined_logq_minus_combined_uncorrected | candidate_recall@200 | 7144 | +0.023967 | 0.221768 | [+0.021341, +0.026825] | positive |
| W11 | combined_logq_minus_combined_uncorrected | head_recall@100 | 4646 | +0.045487 | 0.372751 | [+0.040451, +0.050627] | positive |
| W11 | combined_logq_minus_combined_uncorrected | head_recall@200 | 4646 | +0.060142 | 0.314041 | [+0.054345, +0.066252] | positive |
| W11 | combined_logq_minus_combined_uncorrected | long_tail_recall@100 | 5133 | -0.001077 | -0.029796 | [-0.001970, -0.000357] | negative |
| W11 | combined_logq_minus_combined_uncorrected | long_tail_recall@200 | 5133 | -0.002894 | -0.064488 | [-0.004201, -0.001694] | negative |
| W11 | combined_logq_minus_combined_uncorrected | retrieved_head_fraction@200 | 7144 | +0.305024 | 0.648023 | [+0.300086, +0.309993] | positive |
| W11 | combined_logq_minus_combined_uncorrected | retrieved_mean_log1p_count@200 | 7144 | +1.115520 | 0.354494 | [+1.097610, +1.133788] | positive |
| W11 | combined_logq_minus_classical_hybrid | ap@12 | 7144 | -0.000802 | -0.036615 | [-0.001050, -0.000581] | negative |
| W11 | combined_logq_minus_classical_hybrid | ndcg@12 | 7144 | -0.002201 | -0.070472 | [-0.002884, -0.001566] | negative |
| W11 | combined_logq_minus_classical_hybrid | candidate_recall@100 | 7144 | -0.013090 | -0.122393 | [-0.015825, -0.010545] | negative |
| W11 | combined_logq_minus_classical_hybrid | candidate_recall@200 | 7144 | -0.017287 | -0.115767 | [-0.020024, -0.014542] | negative |
| W11 | combined_logq_minus_classical_hybrid | head_recall@100 | 4646 | -0.030458 | -0.153844 | [-0.036588, -0.024688] | negative |
| W11 | combined_logq_minus_classical_hybrid | head_recall@200 | 4646 | -0.038604 | -0.133001 | [-0.045269, -0.032399] | negative |
| W11 | combined_logq_minus_classical_hybrid | long_tail_recall@100 | 5133 | -0.003362 | -0.087500 | [-0.004884, -0.001986] | negative |
| W11 | combined_logq_minus_classical_hybrid | long_tail_recall@200 | 5133 | -0.003275 | -0.072363 | [-0.004751, -0.001974] | negative |
| W11 | combined_logq_minus_classical_hybrid | retrieved_head_fraction@200 | 7144 | +0.018735 | 0.024750 | [+0.017989, +0.019432] | positive |
| W11 | combined_logq_minus_classical_hybrid | retrieved_mean_log1p_count@200 | 7144 | +0.112398 | 0.027084 | [+0.108723, +0.115992] | positive |

## Interpretation

Overall CR200: uncorrected **0.047596**, corrected **0.090041**, mean absolute delta **+0.042445**. Within-fold interval directions: W9=positive, W10=positive, W11=positive.

Long-tail R200: uncorrected **0.014096**, corrected **0.000000**, mean absolute delta **-0.014096**. Within-fold interval directions: W9=negative, W10=negative, W11=negative.

Head R200: uncorrected **0.094111**, corrected **0.214761**, mean absolute delta **+0.120650**. Within-fold interval directions: W9=positive, W10=positive, W11=positive.

Corrected neural versus strongest classical CR200: 0.090041 versus recent 0.166921; recent popularity remains stronger.

Fixed-budget classical+logQ CR200=0.125894, versus classical hybrid=0.143680. The tested allocator does not improve on classical hybrid.

In an idealized independent-negative classifier, uncorrected batch scores can resemble log(P(item|user)/Q(item)); correcting the choice logits lets underlying scores instead model conditional item likelihood. This is intuition, not an exact theorem for this masked without-replacement objective. Subtracting logQ raises rare-item columns in the *training* choice set. The network must adapt its scores under that objective; this is not a rare-item boost applied at serving. Increased head exposure or reduced tail recall is a possible empirical outcome, not a contradiction of the implementation. Report the whole trade-off instead of claiming success from one metric.

Only one seed, one architecture and one budget are studied. ID-only towers lack event-time behaviour/content and cannot personalize cold users. Slice-relative novelty, catalogue eligibility, masked finite-batch approximation, development checkpoint selection and temporal shift remain limitations. Loss/coverage alone cannot prove recommendation quality. No causal attribution to a particular remaining weakness is established.

## Candidate interface and reproduction

Ignored neural/combined Parquet files contain unique eligible original IDs, final rank, pool score, neural cosine (null for fallback), membership/source flags, source ranks/scores and complete overlapping provenance. Sidecars bind cutoff/history and checkpoint weights. Export is batched. R6 must rebuild its historical training label weeks with their own cutoffs; these evaluation-cutoff artifacts must not flow backwards. No ranking model or labels are added to exports.

```bash
source .venv/bin/activate
python scripts/run_logq_ablation.py --verify-only
python scripts/run_logq_ablation.py --config configs/logq.toml
python scripts/summarize_logq.py --run outputs/r5/20261214-141351-638791/results.json
```

Replace the report path with the new run printed by the runner. Run this summarizer after R3/R4 summarizers to preserve the R5 section. No new dependencies or inference-time logQ adjustment.

![Actual R5 training curves](figures/r5/training.png)

![Actual R5 overall/head/tail and exposure comparison](figures/r5/tradeoffs.png)

![Actual retrieved-popularity distributions](figures/r5/popularity.png)

Histogram bins count saved candidate occurrences, joined to their training-only Q counts; no validation frequencies enter the x-axis.

<!-- R6 measured results -->

# R6 — point-in-time two-stage ranking

Actual artifacts: `outputs/r6/20261216-183540-118056/ranking/results.json`; prepared data: `outputs/r6/20261216-183540-118056`; versions `{'lightgbm': '4.6.0', 'numpy': '2.5.5', 'pandas': '3.1.2', 'pyarrow': '26.0.1'}`. All three sampled development folds completed on CPU. W12 outcomes remain sealed and no final.yaml exists.

## Candidate decision and temporal lineage

Recent popularity profile A has the strongest existing subset candidate recall200 (0.166921), versus classical hybrid0.143680 and corrected neural0.090041. Use the same recent200 pool for every R6 ranker. These numbers motivate the pool; they do not imply its order or learned reranking beats other pools on MAP. No ground-truth articles are inserted.

Separate W7–W11 caches fit graphs, customer/article/pair summaries and fresh logQ neural parameters strictly before each own label week. Fixed two-epoch neural fits never inspect own-week labels or select a checkpoint on those labels. Neural cosine scores all selected candidate pairs; top200 membership is separate. Original IDs/unknown0 and historical eligibility are preserved. Undated static metadata/category/colour preferences are excluded.

| Evaluation | Ranker training label weeks | Validation rows | Cold / returning users |
| --- | --- | ---: | ---: |
| W9 | [7, 8] | 1,596,400 | 3,028 / 4,954 |
| W10 | [8, 9] | 1,520,000 | 2,670 / 4,930 |
| W11 | [9, 10] | 1,428,800 | 2,351 / 4,793 |

### Dataset statistics and feature schema

| Label week | Users | Candidate pairs | Positive / negative labels | Positive share | No-positive groups | CR ceiling | Oracle AP12 | Float feature count | Frame MiB | Fit / feature seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W7 | 7,214 | 1,442,800 | 2,866 / 1,439,934 | 0.001986 | 5,298 | 0.116455 | 0.117489 | 45 | 374.26 | 18.72 / 26.50 |
| W8 | 7,114 | 1,422,800 | 3,060 / 1,419,740 | 0.002151 | 4,943 | 0.139026 | 0.139862 | 45 | 369.07 | 20.35 / 26.56 |
| W9 | 7,982 | 1,596,400 | 4,012 / 1,592,388 | 0.002513 | 5,173 | 0.172388 | 0.173142 | 45 | 414.11 | 25.98 / 33.02 |
| W10 | 7,600 | 1,520,000 | 3,805 / 1,516,195 | 0.002503 | 4,929 | 0.171044 | 0.171804 | 45 | 394.29 | 29.22 / 31.90 |
| W11 | 7,144 | 1,428,800 | 3,420 / 1,425,380 | 0.002394 | 4,805 | 0.157332 | 0.158154 | 45 | 370.63 | 31.56 / 31.54 |

Training cohort follows the R2 label-purchaser population; many have no positive candidate because retrieval misses their purchases. No-positive customers remain in final evaluation. Counts are distinct candidate pairs and binary relevance; non-purchased candidates are offline negatives, not confirmed dislike.

All45 model columns are float32. Original string IDs, uint8 label_week and uint8 label are metadata excluded from X. No standardization, one-hot encoding, metadata vocabulary or implicit ID numerics. Missing retrieval/price/recency values remain NaN; absent historical customer/pair counts are0 with explicit flags. Detailed per-feature null counts, dtypes and memory measurements are automatically logged for every week.

| Feature group | Exact implemented columns |
| --- | --- |
| retrieval | `pool_rank`, `pool_score`, `from_recent`, `recent_rank`, `recent_score`, `from_decayed`, `decayed_rank`, `decayed_score`, `from_repeat`, `repeat_rank`, `repeat_score`, `from_cosine`, `cosine_rank`, `cosine_score`, `from_cooccurrence`, `cooccurrence_rank`, `cooccurrence_score`, `from_fallback`, `fallback_rank`, `fallback_score`, `neural_similarity`, `neural_available`, `neural_top200` |
| customer | `user_count`, `user_unique_articles`, `user_price_mean`, `user_frequency_per_week`, `user_last_days`, `user_recent_short`, `user_recent_long`, `user_known` |
| article | `item_count`, `item_unique_buyers`, `item_price_mean`, `item_last_days`, `item_recent_short`, `item_recent_long`, `item_decayed_count` |
| interaction | `pair_count`, `pair_last_days`, `pair_recent_short`, `pair_recent_long`, `pair_seen` |
| price | `price_difference`, `price_ratio` |

Recent windows use7/28 prior days and a7-day decay half-life. User frequency divides count by available W1-to-cutoff weeks. Price difference/ratio use only historical means; ratio with unknown/zero customer mean is NaN. Many-to-one joins preserve candidate row order/count. Duplicate pairs, ineligible items, schema drift and leaked target/ID feature names fail validation.

## Equal-pool model comparison

Unweighted W9–W11 means; same users and recent200 candidates for all methods. Cold users follow the same existing popularity order. Binary fits all training rows; LambdaRank drops no-positive/all-positive/singleton groups because they have no ranking pairs. Native early stopping uses returning mixed-relevance validation groups only. Thus this is an objective-appropriate benchmark, not a causal isolation of loss alone.

| Method | map@12 | precision@12 | recall@12 | ndcg@12 | coverage@12 | head_recall@12 | long_tail_recall@12 | candidate_recall@100 | candidate_recall@200 | oracle_ap@12 | oracle_recall@12 | map_fraction_of_oracle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| retrieval | 0.006556 | 0.004901 | 0.021074 | 0.012677 | 0.000539 | 0.050646 | 0.000000 | 0.103665 | 0.166921 | 0.167700 | 0.166921 | 0.039052 |
| heuristic | 0.012220 | 0.006070 | 0.027097 | 0.019437 | 0.008972 | 0.062308 | 0.001239 | 0.103665 | 0.166921 | 0.167700 | 0.166921 | 0.072874 |
| binary | 0.012997 | 0.006828 | 0.030758 | 0.021216 | 0.008988 | 0.069458 | 0.002085 | 0.103665 | 0.166921 | 0.167700 | 0.166921 | 0.077536 |
| lambdarank | 0.007965 | 0.004861 | 0.021158 | 0.013939 | 0.006823 | 0.048460 | 0.000875 | 0.103665 | 0.166921 | 0.167700 | 0.166921 | 0.047213 |

**Selected R6 method on this pool: binary**, by highest mean end-to-end MAP12=0.012997. This selection is development-only.

Oracle AP12=min(12,relevant candidates)/min(12,full truth size); oracle recall12=min(12,relevant candidates)/full truth size. They differ for customers with more than12 true articles. Reported map_fraction_of_oracle is the mean of within-fold ratios of macro MAP to macro oracle AP; it is not the mean of per-user normalized AP. The oracle only reorders existing candidates for a diagnostic and never enters actual predictions.

| Week | Method | MAP12 | R12 | NDCG12 | Head R12 | Tail R12 | Predict / rank seconds | Best iteration | Cold / returning AP12 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W9 | retrieval | 0.006904 | 0.023382 | 0.013509 | 0.055219 | 0.000000 | 0.001 / 0.306 | - | 0.006874 / 0.006922 |
| W9 | heuristic | 0.012519 | 0.029088 | 0.020095 | 0.066773 | 0.001425 | 0.012 / 0.406 | - | 0.006874 / 0.015968 |
| W9 | binary | 0.013537 | 0.032443 | 0.022051 | 0.073646 | 0.003480 | 0.297 / 0.394 | 11 | 0.006874 / 0.017609 |
| W9 | lambdarank | 0.011829 | 0.026252 | 0.018661 | 0.059308 | 0.001832 | 0.423 / 0.392 | 41 | 0.006874 / 0.014857 |
| W10 | retrieval | 0.006824 | 0.020945 | 0.013088 | 0.054511 | 0.000000 | 0.001 / 0.261 | - | 0.005773 / 0.007394 |
| W10 | heuristic | 0.012603 | 0.026980 | 0.019787 | 0.065268 | 0.001112 | 0.009 / 0.396 | - | 0.005773 / 0.016301 |
| W10 | binary | 0.012961 | 0.030779 | 0.021129 | 0.072190 | 0.001597 | 0.158 / 0.340 | 6 | 0.005773 / 0.016854 |
| W10 | lambdarank | 0.005915 | 0.018547 | 0.011550 | 0.046822 | 0.000118 | 0.265 / 0.409 | 10 | 0.005773 / 0.005992 |
| W11 | retrieval | 0.005940 | 0.018895 | 0.011435 | 0.042209 | 0.000000 | 0.000 / 0.232 | - | 0.006047 / 0.005888 |
| W11 | heuristic | 0.011540 | 0.025224 | 0.018430 | 0.054884 | 0.001179 | 0.007 / 0.306 | - | 0.006047 / 0.014234 |
| W11 | binary | 0.012492 | 0.029053 | 0.020467 | 0.062537 | 0.001179 | 0.316 / 0.418 | 33 | 0.006047 / 0.015653 |
| W11 | lambdarank | 0.006151 | 0.018674 | 0.011605 | 0.039250 | 0.000675 | 0.221 / 0.357 | 4 | 0.006047 / 0.006202 |

### Fitting and query groups

| Week | Objective | Train label weeks | All rows / groups | Used rows / groups | Validation used groups | Training seconds | Peak process GiB |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| W9 | binary | [7, 8] | 2,865,600 / 14,328 | 2,865,600 / 14,328 | 1,748 | 5.05 | 2.817 |
| W9 | lambdarank | [7, 8] | 2,865,600 / 14,328 | 817,400 / 4,087 | 1,748 | 3.23 | 2.817 |
| W10 | binary | [8, 9] | 3,019,200 / 15,096 | 3,019,200 / 15,096 | 1,723 | 4.58 | 2.854 |
| W10 | lambdarank | [8, 9] | 3,019,200 / 15,096 | 996,000 / 4,980 | 1,723 | 3.95 | 2.854 |
| W11 | binary | [9, 10] | 3,116,400 / 15,582 | 3,116,400 / 15,582 | 1,563 | 8.12 | 2.967 |
| W11 | lambdarank | [9, 10] | 3,116,400 / 15,582 | 1,096,000 / 5,480 | 1,563 | 2.05 | 2.967 |

Queries are contiguous (customer,label_week) groups sorted by week/customer/article. Sum(group sizes)=rows; the same customer in two weeks is two queries. Binary uses pointwise gradients; LambdaRank compares mixed-relevance articles within a query with NDCG-weighted swap gradients. No class weighting or negative downsampling. Max120 rounds, lr0.05,15 leaves/depth6,min leaf100,feature_fraction0.85,L2=1,max_bin63,truncation15,seed42/threads4.

Early stopping monitors native NDCG12 with patience15; binary also logs logloss. Native metrics are candidate-only and use a restricted validation cohort; they are not the final R2 metrics. Binary native training NDCG includes zero-positive groups, so do not interpret it as full-truth quality or compare it directly with LambdaRank training NDCG. Final method selection uses R2 MAP on all users. Runtime is local; RSS is a whole-process high-water mark.

### Paired within-fold uncertainty

2000 paired customer bootstrap draws, seed42,95% percentile intervals. Head/tail comparisons use only identical nonempty segment-truth users. No repeated-user cross-fold pooling or adjustment for checkpoint/method selection, multiple comparisons or training-seed variation.

| Week | Comparison | Metric | Absolute delta | Relative delta | 95% interval |
| --- | --- | --- | ---: | ---: | --- |
| W9 | heuristic_minus_retrieval | ap@12 | +0.005615 | 0.813225 | [+0.004270, +0.007072] |
| W9 | heuristic_minus_retrieval | recall@12 | +0.005706 | 0.244023 | [+0.004309, +0.007211] |
| W9 | heuristic_minus_retrieval | ndcg@12 | +0.006586 | 0.487493 | [+0.005123, +0.008141] |
| W9 | heuristic_minus_retrieval | head_recall@12 | +0.011554 | 0.209242 | [+0.008845, +0.014483] |
| W9 | heuristic_minus_retrieval | long_tail_recall@12 | +0.001425 | undefined | [+0.000634, +0.002344] |
| W9 | binary_minus_retrieval | ap@12 | +0.006633 | 0.960691 | [+0.005019, +0.008298] |
| W9 | binary_minus_retrieval | recall@12 | +0.009061 | 0.387512 | [+0.006616, +0.011432] |
| W9 | binary_minus_retrieval | ndcg@12 | +0.008542 | 0.632317 | [+0.006671, +0.010415] |
| W9 | binary_minus_retrieval | head_recall@12 | +0.018427 | 0.333711 | [+0.013590, +0.023595] |
| W9 | binary_minus_retrieval | long_tail_recall@12 | +0.003480 | undefined | [+0.002282, +0.004841] |
| W9 | lambdarank_minus_retrieval | ap@12 | +0.004925 | 0.713301 | [+0.003409, +0.006566] |
| W9 | lambdarank_minus_retrieval | recall@12 | +0.002870 | 0.122748 | [+0.000663, +0.005038] |
| W9 | lambdarank_minus_retrieval | ndcg@12 | +0.005152 | 0.381367 | [+0.003408, +0.006954] |
| W9 | lambdarank_minus_retrieval | head_recall@12 | +0.004089 | 0.074050 | [-0.000394, +0.008796] |
| W9 | lambdarank_minus_retrieval | long_tail_recall@12 | +0.001832 | undefined | [+0.001005, +0.002775] |
| W9 | lambdarank_minus_binary | ap@12 | -0.001708 | -0.126175 | [-0.002689, -0.000772] |
| W9 | lambdarank_minus_binary | recall@12 | -0.006191 | -0.190819 | [-0.007934, -0.004576] |
| W9 | lambdarank_minus_binary | ndcg@12 | -0.003390 | -0.153739 | [-0.004462, -0.002350] |
| W9 | lambdarank_minus_binary | head_recall@12 | -0.014338 | -0.194691 | [-0.018346, -0.010313] |
| W9 | lambdarank_minus_binary | long_tail_recall@12 | -0.001648 | -0.473535 | [-0.002649, -0.000776] |
| W9 | binary_minus_heuristic | ap@12 | +0.001018 | 0.081328 | [-0.000026, +0.002019] |
| W9 | binary_minus_heuristic | recall@12 | +0.003355 | 0.115343 | [+0.001374, +0.005296] |
| W9 | binary_minus_heuristic | ndcg@12 | +0.001956 | 0.097361 | [+0.000773, +0.003225] |
| W9 | binary_minus_heuristic | head_recall@12 | +0.006873 | 0.102931 | [+0.002953, +0.010861] |
| W9 | binary_minus_heuristic | long_tail_recall@12 | +0.002055 | 1.441378 | [+0.001169, +0.003067] |
| W10 | heuristic_minus_retrieval | ap@12 | +0.005778 | 0.846727 | [+0.004320, +0.007366] |
| W10 | heuristic_minus_retrieval | recall@12 | +0.006035 | 0.288149 | [+0.004553, +0.007668] |
| W10 | heuristic_minus_retrieval | ndcg@12 | +0.006700 | 0.511898 | [+0.005218, +0.008325] |
| W10 | heuristic_minus_retrieval | head_recall@12 | +0.010757 | 0.197342 | [+0.007869, +0.013723] |
| W10 | heuristic_minus_retrieval | long_tail_recall@12 | +0.001112 | undefined | [+0.000434, +0.001966] |
| W10 | binary_minus_retrieval | ap@12 | +0.006137 | 0.899263 | [+0.004332, +0.008007] |
| W10 | binary_minus_retrieval | recall@12 | +0.009834 | 0.469506 | [+0.007429, +0.012331] |
| W10 | binary_minus_retrieval | ndcg@12 | +0.008041 | 0.614397 | [+0.006106, +0.010041] |
| W10 | binary_minus_retrieval | head_recall@12 | +0.017679 | 0.324328 | [+0.012604, +0.022780] |
| W10 | binary_minus_retrieval | long_tail_recall@12 | +0.001597 | undefined | [+0.000795, +0.002621] |
| W10 | lambdarank_minus_retrieval | ap@12 | -0.000909 | -0.133215 | [-0.002142, +0.000299] |
| W10 | lambdarank_minus_retrieval | recall@12 | -0.002398 | -0.114484 | [-0.004570, -0.000093] |
| W10 | lambdarank_minus_retrieval | ndcg@12 | -0.001538 | -0.117504 | [-0.003107, -0.000017] |
| W10 | lambdarank_minus_retrieval | head_recall@12 | -0.007688 | -0.141044 | [-0.012757, -0.002242] |
| W10 | lambdarank_minus_retrieval | long_tail_recall@12 | +0.000118 | undefined | [+0.000000, +0.000294] |
| W10 | lambdarank_minus_binary | ap@12 | -0.007046 | -0.543620 | [-0.008769, -0.005389] |
| W10 | lambdarank_minus_binary | recall@12 | -0.012232 | -0.397405 | [-0.014778, -0.009696] |
| W10 | lambdarank_minus_binary | ndcg@12 | -0.009579 | -0.453359 | [-0.011555, -0.007719] |
| W10 | lambdarank_minus_binary | head_recall@12 | -0.025368 | -0.351402 | [-0.031134, -0.019895] |
| W10 | lambdarank_minus_binary | long_tail_recall@12 | -0.001480 | -0.926267 | [-0.002503, -0.000670] |
| W10 | binary_minus_heuristic | ap@12 | +0.000359 | 0.028448 | [-0.000656, +0.001352] |
| W10 | binary_minus_heuristic | recall@12 | +0.003798 | 0.140789 | [+0.001969, +0.005599] |
| W10 | binary_minus_heuristic | ndcg@12 | +0.001341 | 0.067795 | [+0.000192, +0.002487] |
| W10 | binary_minus_heuristic | head_recall@12 | +0.006922 | 0.106057 | [+0.002706, +0.010994] |
| W10 | binary_minus_heuristic | long_tail_recall@12 | +0.000486 | 0.437086 | [+0.000088, +0.001060] |
| W11 | heuristic_minus_retrieval | ap@12 | +0.005600 | 0.942672 | [+0.004186, +0.007064] |
| W11 | heuristic_minus_retrieval | recall@12 | +0.006329 | 0.334937 | [+0.004727, +0.008022] |
| W11 | heuristic_minus_retrieval | ndcg@12 | +0.006995 | 0.611680 | [+0.005428, +0.008592] |
| W11 | heuristic_minus_retrieval | head_recall@12 | +0.012675 | 0.300297 | [+0.009647, +0.015647] |
| W11 | heuristic_minus_retrieval | long_tail_recall@12 | +0.001179 | undefined | [+0.000536, +0.001929] |
| W11 | binary_minus_retrieval | ap@12 | +0.006552 | 1.102931 | [+0.004948, +0.008121] |
| W11 | binary_minus_retrieval | recall@12 | +0.010158 | 0.537575 | [+0.007865, +0.012317] |
| W11 | binary_minus_retrieval | ndcg@12 | +0.009032 | 0.789797 | [+0.007200, +0.010771] |
| W11 | binary_minus_retrieval | head_recall@12 | +0.020327 | 0.481588 | [+0.016007, +0.024519] |
| W11 | binary_minus_retrieval | long_tail_recall@12 | +0.001179 | undefined | [+0.000536, +0.001929] |
| W11 | lambdarank_minus_retrieval | ap@12 | +0.000211 | 0.035444 | [-0.000708, +0.001105] |
| W11 | lambdarank_minus_retrieval | recall@12 | -0.000221 | -0.011698 | [-0.002324, +0.001861] |
| W11 | lambdarank_minus_retrieval | ndcg@12 | +0.000170 | 0.014842 | [-0.001106, +0.001381] |
| W11 | lambdarank_minus_retrieval | head_recall@12 | -0.002959 | -0.070106 | [-0.007684, +0.001349] |
| W11 | lambdarank_minus_retrieval | long_tail_recall@12 | +0.000675 | undefined | [+0.000214, +0.001266] |
| W11 | lambdarank_minus_binary | ap@12 | -0.006341 | -0.507619 | [-0.007938, -0.004714] |
| W11 | lambdarank_minus_binary | recall@12 | -0.010379 | -0.357233 | [-0.012639, -0.008174] |
| W11 | lambdarank_minus_binary | ndcg@12 | -0.008862 | -0.432985 | [-0.010675, -0.007000] |
| W11 | lambdarank_minus_binary | head_recall@12 | -0.023287 | -0.372367 | [-0.028244, -0.018807] |
| W11 | lambdarank_minus_binary | long_tail_recall@12 | -0.000503 | -0.426997 | [-0.001039, -0.000097] |
| W11 | binary_minus_heuristic | ap@12 | +0.000952 | 0.082494 | [+0.000052, +0.001932] |
| W11 | binary_minus_heuristic | recall@12 | +0.003829 | 0.151796 | [+0.002299, +0.005386] |
| W11 | binary_minus_heuristic | ndcg@12 | +0.002037 | 0.110517 | [+0.000991, +0.003139] |
| W11 | binary_minus_heuristic | head_recall@12 | +0.007652 | 0.139423 | [+0.004342, +0.011000] |
| W11 | binary_minus_heuristic | long_tail_recall@12 | +0.000000 | 0.000000 | [+0.000000, +0.000000] |

## Importance, SHAP and the bounded ablation

Split importance counts splits; gain sums objective-specific split improvements. Normalize within each fold/model then average equally across folds. Raw gains from different objectives/iteration counts are not directly comparable. Correlated signals, missingness and feature cardinality affect attribution; none of these measures proves causality.

| Model | Top normalized gain features | Top normalized split features |
| --- | --- | --- |
| binary | repeat_score (26.0%), pool_rank (8.6%), cosine_score (7.9%), pair_last_days (7.0%), decayed_rank (6.6%), repeat_rank (6.5%) | item_price_mean (10.5%), pool_rank (7.6%), decayed_rank (7.3%), item_count (6.3%), cooccurrence_score (6.1%), user_last_days (5.2%) |
| lambdarank | pool_score (23.6%), item_price_mean (11.8%), pool_rank (11.5%), fallback_score (9.0%), decayed_rank (8.4%), item_recent_long (5.7%) | item_price_mean (12.5%), pool_score (12.2%), pool_rank (11.0%), decayed_rank (9.0%), fallback_rank (6.7%), fallback_score (6.2%) |

Native TreeSHAP uses a seeded sample of200 returning-customer candidate rows per fold/model, without labels. Frozen booster contributions plus bias are checked against raw predictions; they explain log-odds for binary and uncalibrated ranking scores for LambdaRank, not causal effects. Original IDs/feature values and contributions stay in ignored Parquet, with aggregate summaries only published.

| Week | Method | Explained rows / customers | Maximum raw-score additivity error |
| --- | --- | ---: | ---: |
| W9 | binary | 200 / 198 | 3.55e-15 |
| W9 | lambdarank | 200 / 198 | 4.44e-16 |
| W10 | binary | 200 / 197 | 1.78e-15 |
| W10 | lambdarank | 200 / 197 | 1.39e-16 |
| W11 | binary | 200 / 196 | 4.44e-15 |
| W11 | lambdarank | 200 / 196 | 9.71e-17 |

W11 local feature-group diagnostic: lambdarank_without_retrieval MAP12=0.008778 versus full LambdaRank=0.006151; delta=+0.002627,95% CI[+0.001204,+0.004076]. Same pool/config, retrieval columns removed. This is a one-fold diagnostic, not a newly selected global feature set or comprehensive R7 study.

## Broader project comparison and interpretation

Existing same-history R3 reference `outputs/r3/20261210-014303-665715/results.json`: repeat MAP12=0.021296, classical hybrid=0.020377, versus selected R6 binary=0.012997. Those references have different candidate pools. They are not controlled ranking-objective comparisons, but must remain practical system benchmarks. The new ranker is not assumed to be the strongest end-to-end project configuration.

Within the common recent200 pool, supervised feature learning improves on retrieval order: selected binary MAP12=0.012997, retrieval=0.006556. LambdaRank mean MAP12=0.007965; inspect its per-fold results and intervals rather than assuming a ranking-aware loss wins. The binary-versus-heuristic intervals qualify how much it gains over a simple repeat feature.

The shared candidate recall200=0.166921 means much label relevance is unretrieved. Mean oracle AP12=0.167700, while the selected model achieves an average within-fold fraction 7.8%. Both retrieval limits and weak ranking of available relevant candidates remain; a label-aware oracle is an upper bound, not a promise that a small model can reach it.

High retrieval-feature gain does not prove future usefulness: the W11 group removal can improve a weak LambdaRank despite those features receiving large training gain. Correlation, pointwise versus pairwise weighting, sparse positives, date shift and limited configuration tuning are plausible contributors, not identified causal explanations. Metadata preferences remain unavailable; price compatibility is the implemented preference proxy.

All no-positive/cold users remain in end-to-end evaluation, scores are tied by original article ID, and outputs remain inside the shared eligible candidate set. Label-shuffle MAP with fixed predictions is logged per method as an association diagnostic, without a forced decline threshold. This milestone is implementation-ready for R7 analysis; do not freeze a purportedly best new model or access W12 merely because a ranker now exists. Keep the stronger classical benchmarks while resolving the development quality choice.

## Reproduce and remaining scope

```bash
source .venv/bin/activate
python -m pip check
python -m pytest -q
python scripts/prepare_rank_data.py --config configs/ranking.toml
python scripts/train_ranker.py --data-run outputs/r6/20261216-183540-118056
python scripts/summarize_ranking.py --run outputs/r6/20261216-183540-118056/ranking/results.json --baseline-report outputs/r3/20261210-014303-665715/results.json
```

Preparation prints a fresh ignored timestamped directory and refuses to overwrite week tables; replace these paths with that new run. Existing prepared/model artifacts are retained, not overwritten by training. Models store text boosters, ordered schema/settings, temporal training/validation metadata and hashes; inference forbids label columns, schema drift, backwards model use and W12. The TwoStageRecommender accepts explicit query IDs with history-only context and returns top12 unique eligible IDs. No R7 frozen-run gate, final.yaml, W12 evaluation, serving API or remote/GPU claim.

![Measured ranking methods](figures/r6/comparison.png)

![Native learning curves](figures/r6/learning.png)

![Within-model normalized feature importance](figures/r6/importance.png)
