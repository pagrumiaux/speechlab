# speechlab — design

## Goal
A single Python repo that follows a speech AI curriculum (recognition, generation, agents): dataset downloaders and loaders, downloads of existing models, metrics, benchmarks of speech models, and later a French voice-control ASR for music.

Phase 0 only builds the scaffold: package layout, tooling and CI. Features are added phase by phase through `/compose`, as the curriculum needs them.

### Non-goals
- No feature code in phase 0: no downloader, loader, model or benchmark yet.
- No deployment, web interface or service.
- No datasets or model weights in git.

## Users
Me, as a learner. Personal project: no licensing or multi-user constraints.

## Architecture
One installable package, `speechlab`, in a `src` layout:

| Path | Role |
|---|---|
| `src/speechlab/data/` | dataset downloaders and loaders |
| `src/speechlab/text/` | text processing (normalisation, tokenisation) |
| `src/speechlab/metrics/` | evaluation metrics |
| `src/speechlab/models/` | model download and wrappers |
| `src/speechlab/eval/` | benchmark runs |
| `scripts/` | entry-point scripts that call the package |
| `configs/` | YAML configs read by the scripts |
| `tests/` | pytest, mirroring `src/speechlab/` |
| `results/` | small benchmark outputs, committed |
| `data/` | downloaded datasets, git-ignored |
| `models/` | downloaded model weights, git-ignored |

Scripts read a config, call the package, and write to `data/`, `models/` or `results/`. Paths are relative to the project root.

## Stack
- Python 3.12+, uv (install, run, lock), src layout.
- ruff (lint and format), pyright (types), pytest, pre-commit running the same checks.
- Hugging Face libraries (`datasets`, `transformers`, `huggingface_hub`) for datasets and models, added by the first task that needs them.
- GitHub Actions CI: lint, type check and tests on CPU.
- Must not be swapped without a decision record: uv, the src layout, the `data/` and `models/` folders.

## Data
- Datasets go to `data/`, model weights to `models/`; both git-ignored, both inside the project.
- `results/` holds small text outputs (tables, JSON) that are committed.
- Code runs on CPU (laptop) and GPU (home PC) without changes; CI runs on CPU only.

## Risks
- Scope creep: a "curriculum repo" can grow into a pile of unrelated code. Each phase adds one curriculum module through `/compose`.
- Disk usage on the laptop: datasets and models can be large; later downloaders should allow partial downloads.
- Heavy dependencies (torch) slow down CI; added only when a task needs them.

## Phases
- Phase 0: scaffold (layout, tooling, CI).
- Later phases, through `/compose`: dataset downloaders, model downloads, metrics and benchmarks, French music voice-control ASR, generation, agents.
