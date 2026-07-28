# Build Tooling Specification — uv Migration

## Purpose

Replace conda-based environment management with uv for faster, reproducible, cross-platform Python project setup. The project SHALL use `pyproject.toml` as the single source of truth for dependencies, `uv.lock` for deterministic installs, and `src/kan_ann/` as the importable package root.

## Requirements

### R1: uv toolchain adoption

The project SHALL use uv (>=0.5) as the sole package manager and virtual environment tool.

#### Scenario: Clean install from lock file

- GIVEN a clean checkout of the `migrate-uv` branch
- AND uv >=0.5 is installed on the host
- WHEN the user runs `uv sync --frozen`
- THEN all dependencies are installed without errors
- AND a `.venv/` directory exists at the project root
- AND `uv run python -c 'import kan_ann'` succeeds

#### Scenario: uv not installed

- GIVEN a clean checkout
- AND uv is NOT installed on the host
- WHEN the user runs `uv sync --frozen`
- THEN the command fails with a clear error
- AND the README MUST document the install prerequisite (`pipx install uv` or `winget install astral.uv`)

### R2: Python version management

The project SHALL target Python 3.12 and MUST pin it in `pyproject.toml` via `requires-python = ">=3.12,<3.13"`.

#### Scenario: Python version constraint

- GIVEN a clean checkout
- WHEN `uv python list` is run inside the project
- THEN Python 3.12.x appears as the resolved version
- AND `uv run python --version` outputs `Python 3.12.*`

### R3: PyTorch with CUDA 12.4

The project SHALL install PyTorch 2.x from the standard PyPI index (no `--index-url` or `+cu118` suffix). CUDA runtime is provided by the PyPI wheel; no separate `nvidia-*-cu*` PyPI packages SHALL be listed in dependencies.

#### Scenario: CUDA availability on GPU machine

- GIVEN the environment is installed via `uv sync --frozen`
- AND the host has an NVIDIA GPU with driver >= 550.x (CUDA 12.4 compatible)
- WHEN `uv run python -c 'import torch; print(torch.cuda.is_available())'` runs
- THEN the output is `True`

#### Scenario: Graceful degradation without GPU

- GIVEN the environment is installed on a machine without an NVIDIA GPU
- WHEN `uv run python -c 'import torch; print(torch.cuda.is_available())'` runs
- THEN the output is `False` without an error
- AND CPU-based torch operations work normally

### R4: Package structure

The project SHALL expose `src/kan_ann/` as an importable package with `__init__.py`. Existing notebooks (`src/kan_pytorch.py`, `src/kan_pykan.py`) SHALL remain in place and be importable via `src/` path resolution.

#### Scenario: Package import works

- GIVEN the environment is installed
- WHEN `uv run python -c 'import kan_ann'` runs
- THEN it succeeds without `ModuleNotFoundError`

#### Scenario: Notebook imports resolve

- GIVEN the environment is installed
- WHEN `uv run marimo edit src/kan_pytorch.py` launches
- THEN the notebook opens without import errors in its source cells

### R5: Reproducible lock file

The project SHALL commit `uv.lock` to version control. The `.gitignore` SHALL uncomment the `uv.lock` line (line 101) and ensure `.venv/` and `.python-version` are ignored.

#### Scenario: Lock file is versioned

- GIVEN the migration branch `migrate-uv`
- WHEN `git ls-files uv.lock` is run
- THEN `uv.lock` is tracked by git
- AND `.venv/` is NOT tracked (listed in `.gitignore`)

#### Scenario: Frozen sync succeeds against committed lock

- GIVEN `uv.lock` is committed
- WHEN `uv sync --frozen` runs
- THEN it passes without network resolution of dependencies

### R6: environment.yml removal

After successful verification, `environment.yml` SHALL be deleted from the repository on the `migrate-uv` branch.

#### Scenario: Conda file removed

- GIVEN all acceptance criteria pass
- WHEN `git ls-files environment.yml` is run
- THEN it returns nothing (file deleted and committed)
- AND the README is updated to replace conda install instructions with uv commands

## Dependency Spec

### Runtime packages (pinned from environment.yml)

| Package | Version | Notes |
|---------|---------|-------|
| torch | >=2.7.0 | Standard index; CUDA 12.4 wheel |
| torchvision | >=0.22.0 | Standard index |
| torchaudio | >=2.7.0 | Standard index |
| numpy | >=1.26.3 | |
| scipy | >=1.13.1 | |
| scikit-learn | >=1.6.1 | |
| pandas | >=2.2.3 | |
| matplotlib | >=3.9.4 | |
| altair | >=5.5.0 | |
| pykan | >=0.2.8,<0.3 | |
| marimo | >=0.13.6 | |
| openai | >=1.78.0 | |
| httpx | >=0.28.1 | |
| duckdb | >=1.2.2 | |
| polars | >=1.29.0 | |
| pyarrow | >=20.0.0 | |
| tqdm | >=4.67.1 | |
| pillow | >=11.0.0 | |
| pydantic | >=2.11.4 | |
| networkx | >=3.2.1 | |
| jinja2 | >=3.1.4 | |
| pydantic-core | >=2.33.2 | |

### Dropped packages (migration)

| Package | Reason |
|---------|--------|
| nvidia-cublas-cu11 (and all nvidia-*-cu11) | CUDA 12.4 bundled in PyPI torch wheel |
| triton | Linux-only; must NOT be listed on Windows |

### Dev packages

| Package | Version | Role |
|---------|---------|------|
| pytest | >=8.3.5 | Test runner |
| ruff | >=0.11.8 | Linter + formatter |

### Version strategy

Runtime packages use `>=` with the exact version from `environment.yml` as floor. `pykan` uses `<0.3` upper bound for stability. uv's lock file provides the deterministic pin at install time.

## Boundary Conditions

### Windows vs Linux

- `triton` is Linux-only and MUST NOT be a dependency on Windows. Use an optional dependency group or omit it entirely.
- Path handling: `uv` is cross-platform; no conda channel differences exist. All packages resolve from PyPI.
- Line endings: `uv.lock` is platform-independent.

### CUDA driver requirement

- `torch.cuda.is_available()` returns `True` only with NVIDIA driver >=550.x.
- No error on non-GPU machines — torch defaults to CPU.
- `nvidia-smi` check is the user's responsibility; not automated.

### uv availability

- If uv is not installed: `pipx install uv` or `winget install astral.uv` (Windows).
- The README MUST document this prerequisite.

## Verification Checklist

- [ ] `uv sync --frozen` completes without errors
- [ ] `.venv/` exists and is gitignored
- [ ] `uv run python --version` → `Python 3.12.*`
- [ ] `uv run python -c 'import kan_ann'` succeeds
- [ ] `uv run marimo edit src/kan_pytorch.py` opens without import errors
- [ ] `uv run marimo edit src/kan_pykan.py` opens without import errors
- [ ] `uv run python -c 'import torch; print(torch.__version__)'` outputs >=2.7.0
- [ ] `uv run python -c 'import torch; print(torch.cuda.is_available())'` returns `True` on GPU machine
- [ ] `uv run pytest` passes (if any tests exist)
- [ ] `uv run ruff check src/` passes
- [ ] `uv.lock` is tracked by git (not in .gitignore)
- [ ] `.venv/` is NOT tracked by git
- [ ] `environment.yml` is deleted and committed
- [ ] README updated with uv commands
