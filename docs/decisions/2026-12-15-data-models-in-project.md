# Datasets and model weights live in git-ignored data/ and models/
- Date: 2026-12-15
- Area: data, storage
- Status: accepted
- Source: /new-project

## Context
Datasets and model weights are large and must never be committed, but must be easy to find on both machines (laptop CPU, home PC GPU).

## Decision
Downloads go to `data/` (datasets) and `models/` (weights) at the project root, both git-ignored. Small outputs go to `results/`, which is committed.

## Rejected options
- A cache folder outside the project set by an environment variable: one more thing to configure per machine.

## Consequences
Code resolves these folders from the project root. Disk usage grows inside the clone; deleting the clone deletes the downloads.
