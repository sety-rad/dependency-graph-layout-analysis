# Graph Drawing and Layout Quality Analysis of Dependency Networks

An AST-based static analysis pipeline in Python that extracts module-level internal dependencies from Python codebases, builds directed dependency graphs with NetworkX, and compares three graph-drawing layouts (**Spring**, **Circular**, and **Kamada-Kawai**) using geometric readability metrics and interactive Plotly visualizations.

## Overview

Software dependency networks vary widely in size and density, and no single layout algorithm optimizes every readability criterion. This project evaluates layout quality across four real-world Python libraries of different sizes (`itsdangerous`, `click`, `flask`, and `rich`) plus a 5-module synthetic validation sample (`tiny_sample`).

### Pipeline
1. **AST Dependency Extraction (`src/parser.py`):** Parses `.py` files using Python's `ast` module without executing target code. Resolves both absolute (`import a.b`, `from a import b`) and relative (`from . import b`, `from ..pkg import c`) imports, keeping only internal module-to-module edges and excluding standard library/third-party packages as well as `tests/`, `docs/`, and `examples/`.
2. **Graph Construction (`src/graph_builder.py`):** Builds a directed graph (`nx.DiGraph`) where `u -> v` means module `u` imports module `v`, and summarizes node/edge counts, density, weakly connected components, bidirectional imports, and cycles.
3. **Layout Computation (`src/layouts.py`):** Computes 2D coordinates on the undirected representation of the largest weakly connected component (LCC) using:
   - `spring_layout` (averaged over 5 fixed random seeds: `42, 43, 44, 45, 46`)
   - `circular_layout` (deterministic)
   - `kamada_kawai_layout` (deterministic)
   
   All layouts are isotropically min-max normalized to `[0, 1]` while preserving aspect ratio so edge-length and angular metrics remain directly comparable.
4. **Geometric Quality Metrics (`src/metrics.py`):**
   - **Edge Crossings:** Number of intersecting non-adjacent edge pairs using a 2D orientation (CCW) segment-intersection test.
   - **Edge-Length Uniformity:** Mean, variance, and coefficient of variation ($\text{CV} = \sigma_L / \mu_L$) of Euclidean edge lengths.
   - **Angular Resolution:** Minimum angle (degrees) between adjacent incident edges per node (degree $\ge 2$), reported as both global minimum and mean per-node minimum.
5. **Interactive Visualization (`src/visualize.py`):** Exports interactive Plotly HTML plots for each layout (node size and color encoded by `in_degree`, with hover metadata) and a grouped bar chart comparing metrics across projects.

## Dataset Sources

All target repositories were cloned shallowly (`--depth 1`) and analyzed on their core package directory only:

| Project | Analyzed Path | Commit Hash | Nodes (LCC) | Directed Edges | Undirected Edges |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `tiny_sample` | `data/tiny_sample` | Local 5-module test fixture | 5 (5) | 8 | 7 |
| `itsdangerous` | `src/itsdangerous` | `672971d66a2ef9f85151e53283113f33d642dabd` | 8 (8) | 21 | 21 |
| `click` | `src/click` | `fb0a8e1a6283e5267478120a6cc0a01909fff3b0` | 17 (17) | 57 | 50 |
| `flask` | `src/flask` | `49943b5a94413a530761350f04e896f76e8d620e` | 24 (24) | 95 | 79 |
| `rich` | `rich` | `7d1483398facc2a90e7dd247cf5a355980fb2d97` | 100 (100) | 419 | 387 |

Zero syntax errors were encountered across all analyzed files.

## Results

Full metrics are saved in `outputs/metrics_summary.csv`. For `spring`, values are the mean across 5 seeds (`42–46`). The interactive `spring` plots show the seed `42` layout, while the metrics in their titles are the 5-seed means.

| Project | Layout | Edge Crossings ↓ | Edge-Length Mean | Edge-Length Var ↓ | Edge-Length CV ↓ | Min Angular Res. (°) ↑ | Mean Min Angular Res. (°) ↑ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `tiny_sample` | `spring` | **0.0** | 0.4983 | **0.0021** | **0.0912** | **49.83** | **52.67** |
| `tiny_sample` | `circular` | 3.0 | 0.8363 | 0.0357 | 0.2260 | 36.00 | 43.20 |
| `tiny_sample` | `kamada_kawai` | 1.0 | 0.4930 | 0.0096 | 0.1990 | 34.07 | 38.64 |
| `itsdangerous` | `spring` | **19.8** | 0.3062 | **0.0098** | 0.3213 | 4.97 | 13.96 |
| `itsdangerous` | `circular` | 36.0 | 0.7182 | 0.0556 | 0.3284 | **22.50** | **22.50** |
| `itsdangerous` | `kamada_kawai` | 21.0 | 0.3763 | 0.0115 | **0.2852** | 12.78 | 19.73 |
| `click` | `spring` | **62.2** | 0.2251 | 0.0057 | 0.3325 | 1.97 | 15.60 |
| `click` | `circular` | 310.0 | 0.6835 | 0.0750 | 0.4006 | **10.59** | **20.47** |
| `click` | `kamada_kawai` | 67.0 | 0.2585 | **0.0052** | **0.2796** | 2.61 | 17.96 |
| `flask` | `spring` | **224.6** | 0.2136 | 0.0069 | 0.3885 | 0.57 | 12.61 |
| `flask` | `circular` | 721.0 | 0.6290 | 0.0844 | 0.4619 | **7.50** | **33.59** |
| `flask` | `kamada_kawai` | 239.0 | 0.2572 | **0.0060** | **0.3024** | 0.91 | 16.21 |
| `rich` | `spring` | **7111.0** | 0.1131 | 0.0032 | 0.5015 | 0.01 | 6.99 |
| `rich` | `circular` | 20551.0 | 0.5612 | 0.0925 | 0.5419 | **1.80** | **11.05** |
| `rich` | `kamada_kawai` | 7262.0 | 0.1599 | **0.0031** | **0.3480** | 0.03 | 8.94 |

### Key Findings
- **Edge Crossings:** `spring` produces the fewest crossings on every codebase, with `kamada_kawai` close behind (within 2%–8%). `circular` degrades rapidly with graph size and density, generating roughly 3x–5x more crossings than `spring` on `click`, `flask`, and `rich`.
- **Edge-Length Uniformity:** `kamada_kawai` achieves the lowest edge-length CV across all four real-world codebases (e.g., `0.3480` vs. `0.5015` for `spring` and `0.5419` for `circular` on `rich`), consistent with its stress-minimization objective.
- **Angular Resolution:** `circular` maintains the highest minimum and mean-minimum angular resolution on all four real codebases, with its global minimum matching the geometric bound of $180^\circ / n$ for $n$ vertices evenly spaced on a circle. Between the two force-directed methods, `kamada_kawai` outperforms `spring` on angular resolution across every real codebase.

### Visual Samples

![Layout Metrics Comparison](assets/comparison_chart.png)

| `click` (Kamada-Kawai) | `flask` (Kamada-Kawai) |
| :---: | :---: |
| ![Click Kamada-Kawai](assets/click_kamada_kawai.png) | ![Flask Kamada-Kawai](assets/flask_kamada_kawai.png) |

## Project Structure

```text
dependency-graph-layout-analysis/
├── assets/                 # Static PNG exports for documentation
├── outputs/
│   └── metrics_summary.csv # Aggregated layout metrics
├── src/
│   ├── parser.py           # AST-based dependency extractor
│   ├── graph_builder.py    # NetworkX DiGraph construction and stats
│   ├── layouts.py          # Layout computation and isotropic normalization
│   ├── metrics.py          # Crossings, edge-length, and angular resolution
│   └── visualize.py        # Interactive Plotly graphs and comparison charts
├── tests/
│   └── test_metrics.py     # Unit tests for geometric metrics and parser
├── main.py                 # End-to-end benchmark runner
├── pytest.ini
└── requirements.txt
```

## Setup and Reproduction

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows PowerShell: .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Fetch the target repositories into `data/` at the exact commits listed above:
   ```bash
   git init data/itsdangerous
   git -C data/itsdangerous fetch --depth 1 https://github.com/pallets/itsdangerous.git 672971d66a2ef9f85151e53283113f33d642dabd
   git -C data/itsdangerous checkout FETCH_HEAD

   git init data/click
   git -C data/click fetch --depth 1 https://github.com/pallets/click.git fb0a8e1a6283e5267478120a6cc0a01909fff3b0
   git -C data/click checkout FETCH_HEAD

   git init data/flask
   git -C data/flask fetch --depth 1 https://github.com/pallets/flask.git 49943b5a94413a530761350f04e896f76e8d620e
   git -C data/flask checkout FETCH_HEAD

   git init data/rich
   git -C data/rich fetch --depth 1 https://github.com/Textualize/rich.git 7d1483398facc2a90e7dd247cf5a355980fb2d97
   git -C data/rich checkout FETCH_HEAD
   ```
3. Run unit tests:
   ```bash
   pytest -v
   ```
4. Run the full analysis pipeline:
   ```bash
   python main.py
   ```

## Limitations
- **Static AST Scope:** Dynamic imports (e.g., `importlib.import_module`) are not captured; imports inside functions or `if TYPE_CHECKING:` blocks are included because `ast.walk` traverses the full syntax tree.
- **Undirected Layout Geometry:** Edge crossings, edge-length statistics, and angular resolution are computed on the undirected projection of the dependency graph so bidirectional imports are not double-counted as overlapping segments.
- **Edge Direction in Plots:** Edges are drawn without arrowheads; the direction of each dependency is reflected only in the `in_degree` / `out_degree` values.
- **Reproducibility:** Dependency versions are not pinned, so the last decimal of some metrics may differ slightly between library versions.
