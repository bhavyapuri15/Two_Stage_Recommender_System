# R0: Repository, environment and dataset setup

## Scope and architecture

Use the existing `hm-2stagerecsys` checkout as the project root (the prompt's
`hm-recsys/` is a schematic name). Preserve its Git history. R0 establishes a
Python package, reproducible environment, ignored data directories, dataset
acquisition instructions and executable setup verification. It performs no
transaction analysis, conversion, training, scoring or temporal splitting.

Use the locally available Python 3.12 on Apple Silicon and an isolated `.venv`.
Start with NumPy, pandas, PyArrow, SciPy, pytest and the official Kaggle CLI.
Explicitly include `six`: the installed Kaggle 2.2.5 imports it without declaring
it as a dependency. Verify CLI startup as well as pip dependency metadata.
Pin direct dependencies and record the resolved transitive environment separately.
Use a minimal `pyproject.toml` for editable installation and pytest discovery.
Defer PyTorch, FAISS, LightGBM, FastAPI and notebook tooling until their milestones.
Future GPU environments will need their own validated dependency resolution.

## Assumptions and alternatives

- The machine is macOS 15.5 / arm64. Python 3.12.15 is installed separately
  from the default Python 3.14.0. Explicitly choose 3.12 so shell defaults do
  not change the project interpreter.
- Use pip and venv already provided by Python; an extra environment manager,
  Docker and a full ML stack are unnecessary for R0.
- Download only `articles.csv`, `customers.csv` and `transactions_train.csv`
  from the H&M competition. Images and submission files are unnecessary.
- Credentials and acceptance of Kaggle competition terms belong to the user.
  Never print or commit secrets. Complete all independent setup if credentials
  are absent, and report the dataset as blocked rather than ready.
- R0 verification may inspect CSV headers and file presence, but never purchase
  rows, dates, distributions or W12 outcomes. It does not certify data integrity
  beyond headers. R1 will isolate W12 before any development loading or EDA.
- The static metadata is not automatically point-in-time safe. Later milestones
  must document availability assumptions and reject clearly unsafe features.
- Keep the full raw files unchanged. Article IDs must eventually be loaded as
  strings, and transaction duplicates must not be removed blindly.

## Verification plan

1. Create `.gitignore` before creating the environment or acquiring data.
2. Install dependencies and the local package; run `pip check`.
3. Exercise NumPy/SciPy on synthetic arrays and round-trip synthetic fixed-width
   article IDs through pandas/PyArrow in memory. No real dataset is needed.
4. Test the header-only checker with synthetic missing/malformed files and with
   a stream that forbids reading beyond the header.
5. Check Git ignore rules for data, secrets, environments and model artifacts.
6. Run a setup checker which logs its command, configuration, observed results,
   exit status and decision automatically to `docs/log.md` when requested.
   Missing data must fail strict verification; an explicit environment-only
   mode may succeed while reporting data as pending.
7. Inspect the staged paths and diff before making small setup commits.

No recommendation metrics or experiment claims are produced in R0. Permanent
evaluation constraints are kept in `AGENTS.md`; enforcement of temporal loading
and leakage tests belongs to R1/R2 and subsequent milestones.
