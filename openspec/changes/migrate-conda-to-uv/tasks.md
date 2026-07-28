# Tasks: conda → uv Migration

## Task Dependency Graph

```
T1 (scaffold)
 ├── T2 (runtime deps) ──┐
 └── T3 (dev deps) ──────┤
                          ├── T4 (package) → T5 (.gitignore) → T6 (lock+sync) → T7 (verify) → T8 (commit migration)
                                                                                                    └── T9 (cleanup)
```

## T1: Scaffold uv project

**Command**: Create branch and initialize uv

```bash
git checkout -b migrate-uv
uv init --app --python 3.12
git checkout README.md     # restore original README if overwritten
```

**Verification**:
- [ ] `pyproject.toml` exists at project root
- [ ] `.python-version` exists with `3.12`
- [ ] Git branch is `migrate-uv`

**Effort**: ~2 min

---

## T2: Add runtime dependencies

**Command**: Add all 22 runtime packages

The exact pin versions from `environment.yml` become `>=` floors. Packages: torch, torchvision, torchaudio, numpy, scipy, scikit-learn, pandas, matplotlib, altair, pykan, marimo, openai, httpx, duckdb, polars, pyarrow, tqdm, pillow, pydantic, networkx, jinja2

```bash
uv add torch torchvision torchaudio numpy scipy scikit-learn pandas matplotlib altair "pykan>=0.2.8,<0.3" marimo openai httpx duckdb polars pyarrow tqdm pillow pydantic networkx jinja2
```

**Verification**:
- [ ] `uv run python -c "import torch; import numpy; import scipy; import sklearn; import pandas; import matplotlib; import marimo; import kan; import openai; import httpx; import duckdb; import polars; import pyarrow; import tqdm; import PIL; import pydantic; import networkx"` succeeds without errors
- [ ] `uv run python -c "import torch; print(torch.__version__)"` outputs 2.x (CUDA 12.4)

**Effort**: ~5 min (depends on download speed)

---

## T3: Add dev dependencies

**Command**:
```bash
uv add --dev pytest ruff
```

**Verification**:
- [ ] `uv run pytest --version` returns `pytest 8.x`
- [ ] `uv run ruff --version` returns `ruff 0.x`

**Effort**: ~1 min

*Note: Can run in parallel with T2*

---

## T4: Create package structure

**Commands**:
```bash
mkdir -p src/kan_ann
```

Create `src/__init__.py`:
```python
# kan-ann: Kolmogorov-Arnold Network experiments
```

Create `src/kan_ann/__init__.py`:
```python
# kan-ann package — KAN experiments with PyTorch
```

**Verification**:
- [ ] `uv run python -c "import kan_ann"` succeeds
- [ ] `uv run python -c "import src"` succeeds
- [ ] `ls src/kan_ann/__init__.py` exists

**Effort**: ~2 min

---

## T5: Update .gitignore

**Changes**:
1. Uncomment `uv.lock` (line 101) — remove `#` prefix
2. Add `.python-version` after the uv section (after line 101)

**Verification**:
- [ ] `git status --short` shows `uv.lock` as untracked (will be added in T8)
- [ ] `.gitignore` contains `uv.lock` (uncommented) and `.python-version`

**Effort**: ~1 min

---

## T6: Generate lock file + install

**Commands**:
```bash
uv lock
uv sync
```

**Verification**:
- [ ] `uv.lock` file exists
- [ ] `uv sync --frozen` passes without errors
- [ ] `.venv/` directory exists and is gitignored

**Effort**: ~5-10 min (depends on resolution + download)

---

## T7: Verify migration

**Commands**:
```bash
# Python version
uv run python --version                    # → Python 3.12.x

# Package import
uv run python -c 'import kan_ann'          # → no error

# Notebook checks
uv run marimo edit src/kan_pytorch.py      # verify no import errors
uv run marimo edit src/kan_pykan.py        # verify no import errors

# PyTorch + CUDA
uv run python -c 'import torch; print(torch.__version__)'
uv run python -c 'import torch; print(torch.cuda.is_available())'

# Dev tools
uv run pytest                              # passes (no tests is fine)
uv run ruff check src/                     # passes

# Lock file tracking
git ls-files --others --ignored .venv      # .venv is ignored
```

**Verification**:
- All checks pass
- [ ] Python 3.12 confirmed
- [ ] `import kan_ann` works
- [ ] Marimo notebooks open without errors
- [ ] PyTorch loads correctly
- [ ] CUDA available on GPU machine
- [ ] pytest and ruff work

**Effort**: ~5 min

---

## T8: Commit migration

**Command**:
```bash
git add -A
git commit -m "feat: migrate from conda to uv

- Python 3.9 -> 3.12 with uv
- PyTorch CUDA 11.8 -> 12.4 (standard PyPI index)
- Add src/kan_ann/ package structure
- pyproject.toml + uv.lock for reproducible installs
- Remove nvidia-*-cu11 and triton deps (CUDA 12.4 bundled)
- Drop conda-forge system libs (not needed on Windows)
"
```

**Verification**:
- [ ] `git log --oneline -1` shows the migration commit
- [ ] `git diff --stat main` shows the changed files
- [ ] Branch is `migrate-uv`, user reviews before merging

**Effort**: ~1 min

---

## T9: Cleanup environment.yml + README

**Commands**:
```bash
git rm environment.yml
# Edit README.md:
# - Replace conda install instructions with uv
# - Add uv install prerequisite (pipx install uv or winget install astral.uv)
# - Add quickstart: uv sync && uv run marimo edit src/kan_pytorch.py
git add README.md
git commit -m "chore: remove environment.yml, update README for uv"
```

**README changes**:
- Replace `conda env create -f environment.yml` with `uv sync`
- Replace `conda activate kan-nn-pytorch` with `uv run`
- Add prerequisite: `pipx install uv` (or `winget install astral.uv` on Windows)
- Quick start section

**Verification**:
- [ ] `git ls-files environment.yml` returns nothing
- [ ] README.md has uv commands (no conda references)
- [ ] User reviews and merges the branch

**Effort**: ~5 min

---

## Summary

| Task | Description | Dependencies | Effort |
|------|------------|-------------|--------|
| T1 | Scaffold uv project | — | ~2 min |
| T2 | Add runtime deps | T1 | ~5 min |
| T3 | Add dev deps | T1 | ~1 min |
| T4 | Create package structure | T1 | ~2 min |
| T5 | Update .gitignore | T1 | ~1 min |
| T6 | Generate lock + install | T2, T3, T4, T5 | ~10 min |
| T7 | Verify migration | T6 | ~5 min |
| T8 | Commit migration | T7 | ~1 min |
| T9 | Cleanup environment.yml + README | T8 | ~5 min |
| **Total** | | | **~32 min** |

## Review Workload Forecast

- **Estimated changed lines**: ~120-150
- **Files changed**: ~8-10
- **Risk level**: LOW-MEDIUM
- **Chained PRs recommended**: No
- **Budget ok**: Yes (well under 1200-line limit)
