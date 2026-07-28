# Change Proposal: Migrate conda → uv

## Problem
- Current conda environment (`kan-nn-pytorch`) is heavy, slow to resolve, and Linux-specific (prefix: `/home/edav/miniconda3/envs/...`)
- No `pyproject.toml` — no standard project metadata, no locked reproducible install
- No formal package structure — code lives in flat marimo scripts without reusable modules
- Need modern, fast, cross-platform Python tooling

## Scope (In)
1. Migrate from conda (`environment.yml`) to **uv** (`pyproject.toml` + `uv.lock`)
2. Upgrade Python **3.9 → 3.12**
3. Upgrade PyTorch CUDA target **11.8 → 12.4** (standard PyTorch index, no custom extra index)
4. Re-create `pyproject.toml` with all runtime dependencies mapped from `environment.yml`
5. Create formal package structure: `src/kan_ann/` with `__init__.py`
6. Keep existing marimo notebooks in `src/` as scripts
7. Update `.gitignore` — uncomment `uv.lock`, ensure `.venv` is covered, add standard uv entries
8. Generate `uv.lock` for fully reproducible installs
9. Delete `environment.yml` once migration is stable
10. Verify notebooks run and `torch.cuda.is_available()` works

## Scope (Out)
- Pre-commit configuration (handled manually by user)
- CI/CD pipeline
- Test infrastructure beyond what uv provides
- Python versions beyond 3.12
- Changes to model architecture or experiment code

## Dependencies
| Group | Key packages |
|-------|-------------|
| **Runtime** | torch 2.x (CUDA 12.4), torchvision, torchaudio, numpy, scipy, scikit-learn, pandas, matplotlib, altair, pykan, marimo, openai, httpx, duckdb, polars, pyarrow, tqdm, pillow, pydantic, networkx, jinja2, pydantic-core |
| **Dev** | pytest, ruff |
| **Transitive** | Resolved automatically by uv from PyPI |

## Approach
1. Create feature branch `migrate-uv` (no commits to main/dev)
2. Run `uv init --app --python 3.12` to scaffold `pyproject.toml`
3. Add all runtime dependencies via `uv add`
4. Add dev dependencies via `uv add --dev`
5. Create `src/kan_ann/__init__.py` and organize source files
6. Update `.gitignore` for uv
7. Run `uv lock` to generate `uv.lock`
8. Run `uv sync` to install everything
9. Verify: launch notebooks, check `torch.cuda.is_available()`
10. Delete `environment.yml`
11. User reviews on branch and merges

## Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| Version resolution differs between conda & uv | MEDIUM | Pin exact versions in pyproject.toml; verify with `uv sync --frozen` |
| pykan compatibility with Python 3.12 + newer torch | MEDIUM | Test after install; fall back to Python 3.11 if needed |
| CUDA 12.4 driver required on target machine | LOW | `torch.cuda.is_available()` check in verification step |
| marimo notebook compatibility with newer deps | LOW | `__generated_with` is informational; marimo opens older notebooks fine |
| triton (Linux-only) not available on Windows | LOW | torch runs CUDA without triton on Windows; no functional impact |

## Success Criteria
- [ ] `uv sync --frozen` completes without errors
- [ ] `uv run marimo edit src/kan_pytorch.py` opens the notebook
- [ ] `torch.cuda.is_available()` returns `True` (on GPU machine)
- [ ] All imports from `kan_pytorch.py` and `kan_pykan.py` resolve correctly
- [ ] `environment.yml` deleted after verification
