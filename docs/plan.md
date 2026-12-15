# Plan

Format: `docs/PLAN_FORMAT.md` (in ~/repertoire). Goals and architecture: `docs/design.md`.
Later phases are added with `/compose` before they start.

## Phase 0 — Scaffold

### P0.S1 — Project skeleton and tooling
- goal: The package installs with uv, tests run and lint passes with one command each, and the folder layout from the design exists, so every later task starts from a green baseline.
- depends_on: []
- touches: [AGENTS.md, .claude/settings.json, pyproject.toml, uv.lock, .python-version, .gitignore, src/, tests/, scripts/, configs/, results/, data/, models/]
- read_first: [docs/design.md#architecture, docs/decisions/2026-12-15-data-models-in-project.md]
- size: S
- acceptance:
  - `uv sync` succeeds on a fresh clone
  - `uv run pytest` runs and passes with one trivial test that imports `speechlab`
  - `uv run ruff check` and `uv run ruff format --check` pass
  - `src/speechlab/` has the subpackages `data`, `text`, `metrics`, `models`, `eval`, each with an `__init__.py`; `scripts/`, `configs/`, `results/` exist
  - `data/` and `models/` exist and their contents are git-ignored (`git check-ignore data/x models/x` succeeds)
  - AGENTS.md "Commands" lists the install, test and lint commands, and its "Project" and "Stack" sections are filled from `docs/design.md`
- test_first: false

### P0.S2 — Type checking and pre-commit
- goal: pyright checks the package and pre-commit runs ruff and pyright on every commit, so type and style errors are caught before a PR.
- depends_on: [P0.S1]
- touches: [pyproject.toml, uv.lock, .pre-commit-config.yaml, AGENTS.md]
- size: S
- acceptance:
  - `uv run pyright` passes with no errors
  - `uv run pre-commit run --all-files` passes and runs ruff check, ruff format and pyright
  - AGENTS.md "Commands" lists the pyright and pre-commit commands
- test_first: false

### P0.S3 — CI on GitHub Actions
- goal: Every PR runs lint, type check and tests on CPU in GitHub Actions, so a red PR is visible before review.
- depends_on: [P0.S2]
- touches: [.github/workflows/]
- size: S
- acceptance:
  - `.github/workflows/ci.yml` runs on pull requests and pushes to main, installs with uv, and runs `uv run ruff check`, `uv run ruff format --check`, `uv run pyright` and `uv run pytest`
  - the workflow passes on the task's own PR
- test_first: false

### P0.Z — Cleanup
- goal: Remove duplication and simplify the phase's config and code, with no change in behaviour.
- depends_on: [P0.S1, P0.S2, P0.S3]
- touches: [src/, pyproject.toml]
- acceptance:
  - no duplicated settings across pyproject.toml and .pre-commit-config.yaml; all existing checks and tests pass unchanged
- test_first: false
- dropped: true
- reason: The phase has no duplication or code to simplify (settings live only in pyproject.toml, src/ holds only empty package files), so the task-runner found nothing to change.

### P0.D — Docs
- goal: A README that says what the project is, its layout and how to install, test and lint it, and a CHANGELOG entry for phase 0.
- depends_on: [P0.S1, P0.S2, P0.S3]
- touches: [README.md, CHANGELOG.md]
- acceptance:
  - README documents the layout and the install, test, lint, type-check and pre-commit commands; CHANGELOG has a Phase 0 entry
- agent: docs-writer

## Phase 1 — Week 1: data, normaliser, metrics, baselines

### P1.S1 — Data root, dependencies and the DATA_ROOT decision
- goal: Datasets are found through a `DATA_ROOT` environment variable that defaults to `data/`, and the libraries most tasks of this phase need are declared once, so they do not fight over `pyproject.toml`.
- depends_on: []
- touches: [src/speechlab/paths.py, tests/test_paths.py, pyproject.toml, uv.lock, .env.example, .gitignore, docs/decisions/]
- read_first: [docs/decisions/2026-12-15-data-models-in-project.md#decision]
- size: S
- test_first: true
- acceptance:
  - `speechlab.paths.data_root()` returns the `DATA_ROOT` directory when the variable is set and `<project root>/data` when it is not; `models_root()` always returns `<project root>/models`
  - `pyproject.toml` declares `datasets`, `lhotse` and `num2words` as core dependencies, `jiwer` in the dev group, and the optional extras `whisper` (torch, transformers, accelerate) and `tracking` (wandb); `uv sync` still installs none of the extras
  - `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass
  - `docs/decisions/2026-12-15-data-models-in-project.md` has the status line `superseded by <new record file>` (format of `docs/decisions/README.md`) and the new record names it as superseded that makes `DATA_ROOT` the dataset location, keeps `models/` in the project, and rejects a `MODELS_ROOT` variable
  - `.env.example` documents `DATA_ROOT`; `.gitignore` ignores `.env`, `wandb/` and audio files

### P1.S2 — French text normaliser
- goal: One function that turns a reference or a hypothesis into the same normal form, so WER only counts real recognition errors; its rules are written in its docstring and in a decision record.
- depends_on: [P1.S1]
- touches: [src/speechlab/text/normalize.py, tests/text/, docs/decisions/]
- size: M
- test_first: true
- acceptance:
  - `normalize(text)` applies in order: Unicode NFC, lowercase, curly apostrophe `’` to `'`, punctuation removed except apostrophes and hyphens inside a word, digits converted to French words with num2words, whitespace collapsed and trimmed; accents are kept
  - the handmade cases pass: "Mets du Queen !" gives "mets du queen"; "J’adore" gives "j'adore"; "le 12 mars" gives "le douze mars"; "ÉTÉ" gives "été"; "l'artiste" and "peut-être" are unchanged; extra spaces collapse; an empty string stays empty; at least 15 cases in total, each with a known answer
  - `speechlab.text` exports a `RULES_VERSION` string, to bump when a rule changes
  - the rules are listed in the docstring of `normalize`, and a decision record `docs/decisions/<date>-text-normalisation-rules.md` lists them and the rejected alternatives (accents stripped, numbers kept as digits)
  - `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass

### P1.S3 — Edit distance and WER/CER metrics
- goal: Word and character error rates computed from an edit distance written in the repo, checked against jiwer, so scores can be trusted and every error type is counted separately.
- depends_on: [P1.S1]
- touches: [src/speechlab/metrics/, tests/metrics/]
- size: M
- test_first: true
- acceptance:
  - `edit_distance(ref, hyp)` returns substitutions, deletions, insertions and the reference length N as separate numbers, for words and for characters
  - `corpus_wer` and `corpus_cer` divide the summed errors by the summed N, not the mean of per-utterance rates; a crafted two-utterance pair shows the two differ
  - identical strings give 0; an empty hypothesis gives 100%; extra words give more than 100%
  - on at least 50 random reference/hypothesis pairs the S/D/I counts and the WER match `jiwer`
  - `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass

### P1.S4 — Speech-MASSIVE download and lhotse manifests
- goal: One script that downloads Speech-MASSIVE (fr-FR) into `DATA_ROOT`, builds lhotse cuts per split and the music/playback subset, and writes the data statistics, so every experiment reads the same data the same way on any machine.
- depends_on: [P1.S1]
- touches: [scripts/prepare_speech_massive.py, configs/speech_massive.yaml, src/speechlab/data/, tests/data/]
- size: M
- acceptance:
  - `uv run python scripts/prepare_speech_massive.py` downloads `FBK-MT/Speech-MASSIVE` (train, dev) and `FBK-MT/Speech-MASSIVE-test` (test), config `fr-FR`, into `DATA_ROOT`, and writes lhotse cuts per split; it reads its target folder only from `DATA_ROOT`; on the fake dataset a second run makes no network call and leaves the cuts byte-identical (the real download is proved by P1.S11)
  - each supervision keeps the text, the speaker and the custom fields intent, scenario and slots
  - `--inspect` prints the field names and one example of the real dataset without building anything, so the label names are checked, not assumed
  - the music/playback subset is chosen by the scenario and intent names listed in `configs/speech_massive.yaml`, not hard-coded in the code
  - `results/data_stats.md` is written with utterances, hours and speakers per split, and per scenario for the subset
  - `speechlab.data.fake` exports a helper that builds a tiny fake dataset; tests use it offline and pass in CI; `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass
- notes: The real label names are unknown until `--inspect` is run; the config ships with the likely names and the human task P1.S11 corrects them.

### P1.S5 — Evaluation runner with local run logging
- goal: Run any model on a manifest and keep everything needed to compare runs later: raw hypotheses, scores, speed and the context of the run.
- depends_on: [P1.S2, P1.S3, P1.S4]
- touches: [src/speechlab/eval/, src/speechlab/models/__init__.py, src/speechlab/models/base.py, src/speechlab/models/registry.py, scripts/run_eval.py, configs/eval.yaml, tests/eval/, results/baselines.csv]
- size: M
- test_first: true
- verify: true
- acceptance:
  - `models/base.py` defines the interface a model wrapper implements: transcribe a batch of audio and return texts
  - `models/registry.py` maps model names to wrappers and imports a wrapper lazily; it already lists `fake`, `whisper-small` (`speechlab.models.whisper`) and `parakeet-tdt-0.6b-v3` (`speechlab.models.parakeet`), so P1.S7 and P1.S8 do not edit it or `run_eval.py`
  - `uv run python scripts/run_eval.py --model fake --split dev` runs a built-in fake model end to end on a manifest built by the P1.S4 fake-dataset helper
  - a run writes `results/runs/<run_id>/hyps.jsonl` (id, reference, raw hypothesis) and `meta.json` (model, family, split, batch size, GPU or CPU, git commit, normaliser `RULES_VERSION`, date, WER, CER, RTFx)
  - RTFx is total audio duration divided by inference time, with model loading excluded
  - a row (model, family, split, WER, CER, RTFx, hardware, date) is appended to `results/baselines.csv`
  - `rescore` recomputes the scores of an existing run from its `hyps.jsonl` without loading any model
  - tests use the fake model and pass in CI; `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass

### P1.S6 — Weights & Biases tracking (optional)
- goal: The same runs can also be sent to Weights & Biases, to compare them in a dashboard and to be ready for the training weeks, without making the account mandatory.
- depends_on: [P1.S5]
- touches: [src/speechlab/eval/tracking.py, scripts/run_eval.py, tests/eval/test_tracking.py, docs/decisions/]
- size: S
- acceptance:
  - `run_eval.py --track` logs the run's config and the metrics (WER, CER, RTFx) to W&B, and attaches `hyps.jsonl` as an artifact; without `--track` nothing is sent and W&B need not be installed
  - the local files stay the source of truth: a run with `--track` writes exactly the same `meta.json` and CSV row as one without
  - a test runs with `WANDB_MODE=offline` or a mock and passes without an account, and the `tracking` extra is not required for the rest of the test suite
  - a decision record `docs/decisions/<date>-run-logging.md` states: local files first, W&B optional behind the `tracking` extra
  - `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass

### P1.S7 — Whisper-small wrapper
- goal: Whisper-small as a model the runner can call, with French fixed, so the encoder-decoder baseline can run.
- depends_on: [P1.S5]
- touches: [src/speechlab/models/whisper.py, tests/models/test_whisper.py, configs/whisper_small.yaml]
- size: M
- acceptance:
  - `run_eval.py --model whisper-small` loads `openai/whisper-small` through transformers into `models/`, with language `fr` and task `transcribe`, using fp16 on GPU and float32 on CPU
  - importing `speechlab.models` works without the `whisper` extra; the heavy imports happen only when the wrapper is created
  - a CPU test transcribes a one-second silent clip, and is skipped when the `whisper` extra is not installed; it passes with `uv run --extra whisper pytest tests/models/test_whisper.py`, and real-data proof is P1.S11
  - `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass without the extra

### P1.S8 — Parakeet TDT 0.6B v3 wrapper
- goal: Parakeet as a model the runner can call, so the transducer baseline can run next to Whisper.
- depends_on: [P1.S5]
- touches: [src/speechlab/models/parakeet.py, tests/models/test_parakeet.py, configs/parakeet.yaml, pyproject.toml, uv.lock]
- size: M
- acceptance:
  - `pyproject.toml` has an optional extra `nemo` with `nemo_toolkit[asr]`; `uv sync` without extras is unchanged and CI does not install it
  - `run_eval.py --model parakeet-tdt-0.6b-v3` loads `nvidia/parakeet-tdt-0.6b-v3` through NeMo and returns French transcripts
  - importing `speechlab.models` works without the `nemo` extra
  - a test of the wrapper with a mocked NeMo model passes in CI; a real-model test is skipped when `nemo` is absent (real-data proof is P1.S11)
  - `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass without the extra
- notes: If NeMo does not resolve or install on Python 3.12, say so in the PR and document the Kaggle fallback in the wrapper's docstring instead of forcing it.

### P1.S9 — Error sampling and tag counting
- goal: Tools to draw the 50 erroneous utterances per model and to count the tags afterwards, so the manual tagging produces a table with no spreadsheet work.
- depends_on: [P1.S5]
- touches: [src/speechlab/eval/errors.py, scripts/sample_errors.py, tests/eval/test_errors.py]
- size: S
- test_first: true
- acceptance:
  - `sample_errors.py --run <run_id> --n 50 --seed 0` picks 50 utterances whose normalised hypothesis differs from the reference, reproducibly, and appends rows (id, reference, hypothesis, tag empty, note empty) to `results/error_tags.csv` with a model column
  - `sample_errors.py --count` prints the number of utterances per tag and per model, rejects tags outside `entity`, `number`, `accent_spelling`, `homophone`, `hallucination`, `deletion`, `other`, and ignores rows with an empty tag
  - tests pass in CI; `uv run ruff check`, `uv run ruff format --check` and `uv run pyright` pass

### P1.S10 — [Human] Weights & Biases account
- goal: You have a W&B account and each machine you run on is logged in, so tracked runs can be sent.
- depends_on: []
- acceptance:
  - a W&B account exists and `wandb login` succeeded on the laptop and on the home PC (never paste the API key into an issue or a PR)

### P1.S11 — [Human] Real data and the two baselines
- goal: You run the data preparation and both models on real data, and the baselines table has its two rows.
- depends_on: [P1.S4, P1.S6, P1.S7, P1.S8, P1.S10]
- acceptance:
  - `DATA_ROOT` is set on the machine you use and `prepare_speech_massive.py --inspect` was run; the music/playback labels in `configs/speech_massive.yaml` match the real names
  - `prepare_speech_massive.py` rebuilt everything and `results/data_stats.md` is committed
  - you listened to 20 utterances and wrote three lines in the PR or an issue about accents, recording quality and how entities and numbers appear
  - `run_eval.py --track` ran for `whisper-small` and `parakeet-tdt-0.6b-v3` on the test split on the RTX 2060; `results/baselines.csv` has two rows and `results/runs/` holds both runs
  - you can explain the gap between the two rows in two sentences

### P1.S12 — [Human] Tag the errors
- goal: You read 50 errors per model and tag them, so the next weeks target what really fails.
- depends_on: [P1.S9, P1.S11]
- acceptance:
  - `results/error_tags.csv` has 50 tagged rows per model
  - the count table (`sample_errors.py --count`) is committed with two sentences on which tags dominate and what week 4 (entities and biasing) should target

### P1.Z — Cleanup
- goal: Remove duplication and simplify the phase's code, with no change in behaviour.
- depends_on: [P1.S1, P1.S2, P1.S3, P1.S4, P1.S5, P1.S6, P1.S7, P1.S8, P1.S9]
- touches: [src/, scripts/, tests/]
- acceptance:
  - `uv run ruff check`, `uv run ruff format --check`, `uv run pyright` and `uv run pytest` pass with no test file changed; no helper function is defined twice in `src/` or `scripts/`
- test_first: false

### P1.D — Docs
- goal: Document the data preparation, normaliser, metrics, evaluation runner and the baseline results in the README, and add a Phase 1 entry to the CHANGELOG.
- depends_on: [P1.S1, P1.S2, P1.S3, P1.S4, P1.S5, P1.S6, P1.S7, P1.S8, P1.S9, P1.S11]
- touches: [README.md, CHANGELOG.md]
- acceptance:
  - README documents `DATA_ROOT`, the extras, the commands to prepare the data and run an evaluation, and shows the baseline table; CHANGELOG has a Phase 1 entry
- agent: docs-writer
