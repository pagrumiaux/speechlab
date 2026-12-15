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
