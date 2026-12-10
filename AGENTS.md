# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Critical Non-Obvious Patterns

### API Authentication & Caching
- **Credentials file required**: Create `udaje.txt` in the repo root with format `email password` (space-separated, single line); account from https://pojmy.kinit.sk/profile
- **All file paths live in `sts_sk/paths.py`**: scripts must use those constants, never bare relative filenames
- **Cache files are UTF-8-sig encoded**: All JSON cache files (`caches/concept_cache.json`, `caches/lemma_cache.json`) use `utf-8-sig` encoding, not standard `utf-8`
- **Global token state**: `api_utils.py` uses module-level `token` variable that persists across imports
- **API rate limiting**: Hard-coded 0.5s sleep in `get_concept_data()` before each `/api/concept` call
- **Missing lemmas tracking**: Lemmas without concepts are logged to `caches/missing_lemmas.csv` and tracked in global `missing_lemmas` set to avoid duplicate logging

### Tree Building & Similarity
- **Namespace fallback logic**: When building trees, namespace is extracted from `typeOf[0]` first, then falls back to `synonymum[0]`, then defaults to "Nezaradené" (not "Unknown" or "Uncategorized")
- **Circular reference prevention**: `Node.add_child()` walks up parent chain to prevent cycles before adding child (`sts_sk/tree.py`)
- **Power parameter format**: Power values are strings like "power7", not integers - extracted via `int(power.replace("power", ""))` in `exponentiate_score()`
- **Local vs global power scope**: `power_scope="local"` applies exponentiation to individual scores before aggregation; `"global"` applies after aggregation

### Dataset & Evaluation
- **Dataset format**: Tab-separated with score in column 0, sentence1 in column 1, sentence2 in column 2 (not typical CSV)
- **Stratified split uses composite labels**: Combines score bucket + length bucket + name bucket as single stratification key (e.g., "3_medium_1")
- **Score scaling for metrics**: Model scores (0-1 range) are scaled to 1-5 via `1 + s * 4` for MAE/MSE/RMSE calculations in `scripts/experiments/final_test.py`
- **Pearson results delimiter**: CSV output uses semicolon `;` delimiter, not comma

### Experiment Configuration
- **Conditional config generation**: `one_to_many` matching generates configs with both word_agg and sentence_agg; other matchings only use sentence_agg (word_agg is None)
- **Index weighting replaces aggregation**: When `index_weight_type` is set (linear/prime/exponential), it replaces sentence-level aggregation, not supplements it
- **Prime weights use sympy**: Prime number generation uses `sympy.primerange(0,1000)` - requires sympy dependency

## Commands

Run from the repo root as modules (core code is the `sts_sk` package):

```bash
python -m scripts.experiments.experiment        # grid search (train split)
python -m scripts.experiments.pearson_eval      # Pearson for all configs
python -m scripts.experiments.final_test        # best config on test split
python -m scripts.analysis.analyze_correlation  # parameter correlations
```

## Dependencies

Managed with [uv](https://docs.astral.sh/uv/). All versions are pinned exactly (`==`) in `pyproject.toml`, and the full dependency tree (including transitive deps) is locked in `uv.lock`; both are committed.

```bash
uv sync                 # create/update .venv exactly from uv.lock (includes dev group)
uv run <command>        # run inside the project env, e.g. `uv run python -m scripts.experiments.experiment`
uv add pkg==X.Y.Z       # add a new pinned dependency (use --dev for dev tools)
```

- Don't use `pip install` into `.venv`; it bypasses the lockfile
- Upgrading is deliberate: change the pin in `pyproject.toml`, then `uv lock` and `uv sync`

## Linting & Type Checking

Config lives in `pyproject.toml`. Run both before committing:

```bash
ruff check .          # lint (auto-fix safe issues: ruff check --fix .)
mypy                  # strict type check of sts_sk/ and scripts/
```

- All functions must have type annotations (ruff `ANN` rules + mypy `strict`)
- Shared types live in `sts_sk/typedefs.py`: `DatasetRow`, `ConceptData`, `WordAnalysis`, and `Literal` aliases for config values (`Matching`, `AggMode`, `SimilarityType`, ...) so typos in config strings are caught by mypy
