# Changelog

## Phase 0: scaffold

- Installable `speechlab` package with the `data`, `text`, `metrics`, `models` and `eval` subpackages, managed with uv.
- Project folders `scripts/`, `configs/`, `results/`, `data/` and `models/`; downloaded data and model weights are git-ignored.
- Tooling: pytest for tests, ruff for lint and format, pyright for type checks.
- pre-commit hooks run ruff and pyright on every commit.
- GitHub Actions CI runs lint, format check, type check and tests on every pull request.
