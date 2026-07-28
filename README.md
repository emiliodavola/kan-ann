# kan-ann

Kolmogorov-Arnold Network experiments with PyTorch and pykan.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) >= 0.5
  - Install: `pipx install uv` or `winget install astral.uv` (Windows)

## Quick Start

```bash
# Clone and install dependencies
git clone <repo-url>
cd kan-ann
uv sync

# Launch notebooks
uv run marimo edit src/kan_pytorch.py
uv run marimo edit src/kan_pykan.py
```

## Development

```bash
# Run tests
uv run pytest

# Lint and format
uv run ruff check src/
uv run ruff format src/
```

## Original References

Estos notebooks están basados en el material de **Humai**:

- 📺 [Video explicativo en YouTube](https://youtu.be/hNTE7y5Usqg?t=309)
- 📓 [Notebook original en Google Colab](https://colab.research.google.com/drive/1zgKiPOLPu0vaW3p_xBxQWzIjLLkq6Ayf?usp=sharing)

## Notes

- Python 3.12
- PyTorch with CUDA 12.4 support (falls back to CPU if no GPU available)
- All dependencies locked via `uv.lock` for reproducible installs
