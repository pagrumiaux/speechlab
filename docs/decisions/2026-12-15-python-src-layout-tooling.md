# One Python package in a src layout, managed with uv
- Date: 2026-12-15
- Area: layout, tooling
- Status: accepted
- Source: /new-project

## Context
The repo serves a whole speech AI curriculum, so every module must share one structure and one toolchain.

## Decision
One package `speechlab` under `src/` with subpackages `data`, `text`, `metrics`, `models`, `eval`; `scripts/`, `configs/` (YAML), `tests/` beside it. uv, ruff, pyright, pytest and pre-commit; GitHub Actions CI on CPU.

## Rejected options
- Notebook-only workspace: code is not reused across curriculum modules.
- Flat layout: tests can import the source tree instead of the installed package.

## Consequences
New code goes in one of the subpackages; a new top-level subpackage needs a decision record.
