# Technical Design: conda → uv Migration

## 1. Project Structure

### Before
```
kan-ann/
├── .gitignore
├── environment.yml     # 149 lines, conda-forge + pip
├── LICENSE
├── README.md
└── src/
    ├── kan_pytorch.py   # marimo notebook (KAN from scratch)
    └── kan_pykan.py     # marimo notebook (pykan library)
```

### After
```
kan-ann/
├── .gitignore           # uncomment uv.lock, add .python-version
├── .python-version      # uv-managed Python version pin
├── pyproject.toml       # PEP 621, single source of truth
├── uv.lock              # tracked in git for reproducibility
├── LICENSE
├── README.md            # updated with uv instructions
└── src/
    ├── __init__.py       # enables `import src` if needed
    ├── kan_ann/
    │   └── __init__.py   # formal package: `import kan_ann`
    ├── kan_pytorch.py    # unchanged
    └── kan_pykan.py      # unchanged
```

## 2. pyproject.toml

```toml
[project]
name = "kan-ann"
version = "0.1.0"
description = "Kolmogorov-Arnold Networks — PyTorch experiments"
requires-python = ">=3.12"
dependencies = [
    "torch>=2.7.0",
    "torchvision>=0.22.0",
    "torchaudio>=2.7.0",
    "numpy>=1.26.3",
    "scipy>=1.13.1",
    "scikit-learn>=1.6.1",
    "pandas>=2.2.3",
    "matplotlib>=3.9.4",
    "altair>=5.5.0",
    "pykan>=0.2.8,<0.3",
    "marimo>=0.13.6",
    "openai>=1.78.0",
    "httpx>=0.28.1",
    "duckdb>=1.2.2",
    "polars>=1.29.0",
    "pyarrow>=20.0.0",
    "tqdm>=4.67.1",
    "pillow>=11.0.0",
    "pydantic>=2.11.4",
    "networkx>=3.2.1",
    "jinja2>=3.1.4",
]

[dependency-groups]
dev = [
    "pytest>=8.3.5",
    "ruff>=0.11.8",
]

[tool.uv]
# No extra index needed — PyTorch CUDA 12.4 is the default on PyPI
native-tls = true
```

### Notes:
- `nvidia-*-cu11` packages are **dropped** — CUDA 12.4 runtime is bundled in the PyPI torch wheel
- `triton` is **dropped** — Linux-only, not available on Windows
- `pydantic-core` is a transitive dep of `pydantic`, not listed explicitly
- PyTorch CUDA 12.4 is the **default** PyPI wheel on Linux/Windows — no `--index-url` or `--extra-index-url` needed
- `pykan` pinned `<0.3` for stability per spec R4
- No build backend needed — this is an application, not a library

## 3. src/kan_ann/__init__.py

```python
# kan-ann: Kolmogorov-Arnold Network experiments
```

Minimal package init — just enough for `import kan_ann` to resolve.

## 4. .gitignore Changes

| Line | Change | Reason |
|------|--------|--------|
| 101 | `#uv.lock` → `uv.lock` (uncomment) | Lock file must be tracked for reproducibility |
| (add after 101) | `.python-version` | uv-managed Python version pin (auto-generated) |

`.venv` is already at line 133, no change needed.
`.ruff_cache` is already at line 171, no change needed.
`.pytest_cache/` is already at line 51, no change needed.

## 5. Migration Execution Plan

### Step 1: Create branch
```bash
git checkout -b migrate-uv
```

### Step 2: Scaffold uv project
```bash
uv init --app --python 3.12
```
This creates: `pyproject.toml`, `.python-version`, `README.md` (overwrites — careful).

### Step 3: Restore README from git if overwritten
```bash
git checkout README.md
```

### Step 4: Add runtime dependencies
```bash
uv add torch torchvision torchaudio numpy scipy scikit-learn pandas matplotlib altair pykan marimo openai httpx duckdb polars pyarrow tqdm pillow pydantic networkx jinja2
```

### Step 5: Add dev dependencies
```bash
uv add --dev pytest ruff
```

### Step 6: Create package structure
```bash
mkdir -p src/kan_ann
```

Create `src/kan_ann/__init__.py` with minimal content.

### Step 7: Update .gitignore
- Uncomment `uv.lock` (line 101)
- Add `.python-version` after the uv section

### Step 8: Generate lock file
```bash
uv lock
```

### Step 9: Install everything
```bash
uv sync
```

### Step 10: Verify
Run all verification commands (see section 6).

### Step 11: Commit migration
```bash
git add -A
git commit -m "feat: migrate from conda to uv

- Python 3.9 → 3.12
- PyTorch CUDA 11.8 → 12.4
- Add src/kan_ann/ package structure
- pyproject.toml + uv.lock for reproducibility
- Remove nvidia-*-cu11 and triton deps"
```

### Step 12: Delete environment.yml and update README
```bash
git rm environment.yml
# Update README.md with uv instructions
git add README.md
git commit -m "chore: remove environment.yml, update README for uv"
```

### Step 13: Present to user for review
User reviews commits on branch `migrate-uv`, then merges when satisfied.

## 6. Verification Commands

```bash
# Basic environment check
uv run python --version                    # → Python 3.12.x
uv run python -c 'import kan_ann'          # → no error

# Notebook checks
uv run marimo edit src/kan_pytorch.py      # → opens without import errors
uv run marimo edit src/kan_pykan.py        # → opens without import errors

# PyTorch checks
uv run python -c 'import torch; print(torch.__version__)'       # → 2.x
uv run python -c 'import torch; print(torch.cuda.is_available())'  # → True on GPU

# Dev tooling
uv run pytest                              # → passes (no tests = OK)
uv run ruff check src/                     # → passes

# Lock file
git ls-files uv.lock                       # → tracked
git ls-files environment.yml               # → empty (deleted)
grep ".venv" .gitignore                    # → exists (ignored)
```

## 7. Rollback Plan

If anything fails:
```bash
git checkout main  # or dev
conda env create -f environment.yml -n kan-nn-pytorch
conda activate kan-nn-pytorch
```

The `environment.yml` is kept until verification passes. If the migration succeeds, the user reviews and merges `migrate-uv` into main. If it fails or the user isn't satisfied, delete the branch and nothing is lost.
