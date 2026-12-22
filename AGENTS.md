# AGENTS.md — kan-ann

## Project Overview

Kolmogorov-Arnold Network (KAN) experiments with PyTorch. Two implementations:
- `src/kan_pytorch.py` — KAN from scratch using PyTorch (custom B-spline activation)
- `src/kan_pykan.py` — KAN using the `pykan` library

Both are [Marimo](https://marimo.io) notebooks (`.py` with `# %%` cells).

## Tech Stack

| Layer | Choice |
|---|---|
| Python | 3.12 |
| Package manager | [uv](https://docs.astral.sh/uv/) >= 0.5 |
| ML framework | PyTorch 2.x (CUDA 12.4) |
| Notebooks | Marimo 0.13+ |
| Data | numpy, scipy, scikit-learn, pandas, polars |
| Viz | matplotlib, altair |
| Linting | ruff |
| Testing | pytest |
| Pre-commit | ruff (lint+format), trailing-whitespace, end-of-file-fixer, yaml/json/toml validation |

## Project Structure

```
kan-ann/
├── pyproject.toml          # PEP 621, single source of truth
├── uv.lock                 # Locked deps (tracked in git)
├── .python-version         # Python 3.12
├── .pre-commit-config.yaml # Pre-commit hooks
├── AGENTS.md               # This file
├── src/
│   ├── __init__.py
│   ├── kan_ann/
│   │   └── __init__.py     # Formal package: import kan_ann
│   ├── kan_pytorch.py      # KAN from scratch (marimo)
│   └── kan_pykan.py        # KAN with pykan (marimo)
├── openspec/
│   ├── config.yaml         # SDD project config
│   └── changes/            # SDD change artifacts
└── .gitignore
```

## Common Commands

All commands run through `uv` — never use bare `python` or `pip`.

```bash
# Environment
uv sync                    # Install all deps from lock file
uv sync --frozen           # Install without resolving (uses lock only)
uv lock                    # Regenerate lock file after dep changes
uv add <package>           # Add runtime dep
uv add --dev <package>     # Add dev dep
uv run <command>           # Run any command in the env

# Development
uv run marimo edit src/kan_pytorch.py   # Open notebook
uv run pytest               # Run tests
uv run ruff check src/      # Lint
uv run ruff format src/     # Format
uv run pre-commit run --all-files  # Run all pre-commit hooks

# Python
uv run python -c "import kan_ann"  # Verify package import
uv run python script.py
```

## Development Conventions

### Pre-commit
Pre-commit hooks run automatically on `git commit`. To skip temporarily:
```bash
git commit --no-verify -m "..."
```

### Branch Strategy
- Single long-lived branch: `main`
- **No commits to `main` directly**
- Feature branches: `feature/<name>` or descriptive names like `migrate-uv`
- All changes go through a branch → review → merge cycle into `main`

### Coding Style
- Ruff handles both linting and formatting (no black/isort/flake8)
- Marimo notebook format: `# %%` cell markers, `app.cell` decorator
- Package imports go in `src/kan_ann/` for reusable code
- Notebooks in `src/` are also importable via `src/` path

### Source files
- Marimo notebooks are plain Python files — treat them as regular source
- Do NOT modify `__generated_with` version markers in marimo notebooks
- Keep cell returns explicit (marimo convention: `return var1, var2`)

## AI Agent Rules

### SDD Workflow (Spec-Driven Development)
This project uses SDD for structured changes:

1. **Preflight** — session config (interactive/auto, artifact store, PR strategy)
2. **Explore** — investigate before proposing
3. **Propose** — PRD with scope, approach, risks
4. **Spec** — requirements and acceptance criteria
5. **Design** — technical design and architecture
6. **Tasks** — breakdown into actionable units
7. **Apply** — implement changes
8. **Verify** — validate against spec
9. **Archive** — persist final state

### Sub-agent delegation
- Orchestrator (`gentle-orchestrator`) coordinates, never executes inline
- Phase executors (`sdd-apply`, `sdd-verify`, etc.) do NOT delegate further
- SDD artifacts stored in both `openspec/` (files) and Engram (memory)

### Agent behavior
1. Always check `uv run <command>` — never use bare `python` or `pip`
2. For structural questions, use CodeGraph before broad file searches
3. Save decisions, bugs, and discoveries to Engram via `mem_save`
4. Commit messages follow conventional commits: `feat:`, `fix:`, `chore:`, `style:`, `docs:`
5. Never add "Co-Authored-By" or AI attribution to commits

### Pre-commit hooks (ruff)
- `ruff check --fix` — auto-fix lint issues
- `ruff format` — auto-format
- `trailing-whitespace` — clean whitespace
- `end-of-file-fixer` — ensure trailing newlines
- `check-yaml/json/toml` — validate config files
- `check-merge-conflict` — prevent partial merge artifacts
- `detect-private-key` — prevent credential leaks
- `mypy` (manual only) — type checking on demand
