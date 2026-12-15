# AGENTS.md

Instructions for every coding agent working in this repo. Keep it under ~100 lines: it is loaded into every agent's context. Detail goes in the reference docs below, read only when needed.

## Project
speechlab is a single Python repo that follows a speech AI curriculum (recognition, generation, agents): dataset downloaders and loaders, downloads of existing models, metrics, benchmarks of speech models, and a final deliverable, a French voice-control ASR for music. It is a personal project for one learner: no licensing or multi-user constraints. Phase 0 builds only the scaffold; features are added phase by phase.

## Stack
- Python 3.12+, managed with uv (`uv add`, `uv sync`, `uv run`), src layout, package `speechlab` in `src/speechlab/`.
- ruff for lint and format; pytest for tests; pyright for type checks.
- Hugging Face libraries (`datasets`, `transformers`, `huggingface_hub`) come with the first task that needs them.
- Do not swap uv, the src layout, or the `data/` and `models/` folders without a decision record.
- No new dependency unless the task names it.

## Commands
- Install: `uv sync`; hooks once per clone: `uv run pre-commit install`
- Test: `uv run pytest`
- Type check: `uv run pyright`
- All checks (ruff check, ruff format, pyright; also run by the pre-commit hook): `uv run pre-commit run --all-files`
- Lint / format: `uv run ruff check` and `uv run ruff format --check` (to apply formatting: `uv run ruff format`)
- Run locally: not applicable yet; scripts in `scripts/` run with `uv run python scripts/<name>.py`.

## Conventions
- Package code goes in one of the subpackages `src/speechlab/{data,text,metrics,models,eval}`; a new top-level subpackage needs a decision record.
- Scripts in `scripts/` read YAML configs from `configs/` and call the package; paths are relative to the project root.
- Datasets go to `data/`, model weights to `models/` (both git-ignored); small outputs go to `results/` (committed).
- Tests live in `tests/`, mirror the package layout, and use pytest with fixtures and fake data only.

## Reference docs
<!-- Project-wide docs, each with when to read it. Task-specific files go in the plan's read_first instead. -->
- `docs/design.md`: goal, architecture, stack and data layout. Read before changing the layout or adding a dependency.
- `docs/INDEX.md`: every doc section with its size and a one-line summary (made by `lib index --write`). Start here, then read only the section you need with `lib doc <path>#<heading>`.
- `docs/decisions/`: lasting design decisions; `grep -H "^- Area:" docs/decisions/*.md` lists them by area. Check the ones about the area you change.

## Workflow rules
Shared by every project: `~/repertoire/rules/workflow.md` (loaded in every session).

## Standards
Language standards: `~/repertoire/standards/<language>.md` (python, typescript). Read the section you need. This AGENTS.md adds only what is specific to the project, beyond the standards.

## Rules from review
<!-- One line per rule, added by R- PRs: "- <rule> (from #<PR>)" -->
