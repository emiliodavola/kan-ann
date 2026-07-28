# Archive: migrate-conda-to-uv

## Status: CLOSED ✅

### Summary
Migration from conda (environment.yml) to uv (pyproject.toml + uv.lock) completed and verified.

### Artifactos generados

| Fase | Archivo | Engram |
|------|---------|--------|
| Init | `openspec/config.yaml` | `sdd-init/kan-ann` |
| Proposal | `openspec/changes/migrate-conda-to-uv/proposal.md` | `sdd/migrate-conda-to-uv/proposal` |
| Spec | `openspec/changes/migrate-conda-to-uv/spec.md` | `sdd/migrate-conda-to-uv/spec` |
| Design | `openspec/changes/migrate-conda-to-uv/design.md` | `sdd/migrate-conda-to-uv/design` |
| Tasks | `openspec/changes/migrate-conda-to-uv/tasks.md` | `sdd/migrate-conda-to-uv/tasks` |
| Apply | Branch `migrate-uv` (10 commits) | — |
| Verify | Reporte inline | — |
| Archive | `openspec/changes/migrate-conda-to-uv/archive.md` | `sdd/migrate-conda-to-uv/archive` |

### Commits on branch `migrate-uv`
```
98c263f docs: write original references section in English
741b402 docs: add original author references (video + colab notebook)
9a53133 fix: lower torch pin to >=2.0 for CUDA compatibility on Windows
8597d21 chore: add .gitattributes with LF default, CRLF for Windows scripts
322961b fix: remove duckdb and openai deps, enable torch CUDA 12.4 on Windows
4859a73 ci: enable mypy as automatic pre-commit hook
ded8b55 docs: add AGENTS.md with project conventions and agent rules
cc77e01 style: apply ruff fixes and pre-commit formatting
1aba1e5 chore: remove environment.yml, update README for uv
5ca2929 feat: migrate from conda to uv
```

### PR
- **#1** — `migrate-uv` → `dev`
- Estado: Pendiente de merge

### Dev drift vs spec (intencional)
- **PyTorch CUDA 12.4 desde pytorch-cu124 index** (no PyPI standard — Windows no tiene CUDA en PyPI)
- **torch >=2.0** (no >=2.7 — decisión del usuario por compatibilidad CUDA en Windows)
- **openai y duckdb eliminados** (decisión del usuario)
- **requires-python <3.14** (no <3.13 — ajuste técnico por resolución uv)
- **uv.lock trackeado** (no ignorado — el diseño original recomendaba trackearlo)

### Próximos pasos sugeridos
- Mergear PR #1 a `dev`
- Luego mergear `dev` → `main`
- Agregar tests (`tests/`)
- Configurar CI/CD (GitHub Actions)
