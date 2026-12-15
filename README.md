# speechlab

A single Python repo that follows a speech AI curriculum (recognition, generation, agents): dataset downloaders and loaders, downloads of existing models, metrics, benchmarks of speech models, and a final deliverable, a French voice-control ASR for music. It is a personal learning project. Only the scaffold exists so far; features arrive phase by phase.

## Layout

| Path | Role |
|---|---|
| `src/speechlab/data/` | dataset downloaders and loaders |
| `src/speechlab/text/` | text processing |
| `src/speechlab/metrics/` | evaluation metrics |
| `src/speechlab/models/` | model download and wrappers |
| `src/speechlab/eval/` | benchmark runs |
| `scripts/` | entry-point scripts that call the package |
| `configs/` | YAML configs read by the scripts |
| `tests/` | pytest tests |
| `results/` | small benchmark outputs, committed |
| `data/` | downloaded datasets, git-ignored |
| `models/` | downloaded model weights, git-ignored |

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pre-commit install   # once per clone: runs the checks on every commit
```

## Development

```
uv run pytest                      # tests
uv run ruff check                  # lint
uv run ruff format --check         # format check (uv run ruff format applies it)
uv run pyright                     # type check
uv run pre-commit run --all-files  # ruff check, ruff format and pyright together
```

GitHub Actions runs lint, format check, type check and tests on CPU for every pull request and on pushes to `main`.
