# R2 development fold verification

Actual command: `python scripts/check_evaluation.py --config configs/evaluation.toml`.

W1 begins 2020-07-01. Evaluation cutoffs are 2020-08-26, 2020-09-02 and 2020-09-09. All dates, six-column schemas and original article-ID strings passed validation.

| Mode | Label week | History records | Historical customers | Eligible articles | Evaluation customers | Cold start | Returning |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Subset | W9 | 233,690 | 38,531 | 21,168 | 7,982 | 3,028 | 4,954 |
| Subset | W10 | 261,814 | 41,559 | 22,293 | 7,600 | 2,670 | 4,930 |
| Subset | W11 | 288,496 | 44,229 | 23,409 | 7,144 | 2,351 | 4,793 |
| Full | W9 | 2,343,573 | 386,841 | 35,882 | 80,253 | 30,646 | 49,607 |
| Full | W10 | 2,626,754 | 417,487 | 37,196 | 75,822 | 26,944 | 48,878 |
| Full | W11 | 2,891,411 | 444,431 | 38,603 | 72,019 | 23,512 | 48,507 |

Each ranker training input was also rebuilt and checked at its own label-week cutoff. W9 uses W7/W8 inputs; W10 uses W8/W9; W11 uses W9/W10. Ground truth retains label purchases of ineligible articles and customers with no historical transactions.

The catalogue uses the selected population's historical sales. Subset and full catalogue sizes differ intentionally. Cold start is relative to the available W1-onward history, not necessarily a genuinely new H&M customer.

W12 is defined only; its guard was tested with synthetic data. No W12 outcomes were read. No recommender predictions or model performance were measured in R2.

The initial 143-test R2 suite was expanded with further edge cases. The final suite reports 153 passing tests; the dependency check also passes. Exact outputs are recorded in `docs/log.md`.

R1 preparation/loading required no implementation changes. Arrow emitted sandbox CPU-cache sysctl warnings during the smoke check; loading and all fold assertions completed successfully. These warnings did not indicate data validation failures.

Reproduce with the command above. Runtime/configuration and exact per-fold counts (including ranker inputs and label records) are automatically logged in `docs/log.md`.
