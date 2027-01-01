from pathlib import Path
import networkx as nx
import numpy as np
import pandas as pd

from src.parser import extract_dependencies
from src.graph_builder import build_dependency_graph, summarize_graph
from src.layouts import compute_layouts, normalize_positions
from src.metrics import evaluate_layout
from src.visualize import plot_dependency_graph, plot_metrics_comparison

SPRING_SEEDS = [42, 43, 44, 45, 46]


def get_largest_wcc_subgraph(G: nx.DiGraph) -> nx.DiGraph:
    if G.number_of_nodes() == 0:
        return G
    largest_nodes = max(nx.weakly_connected_components(G), key=len)
    return G.subgraph(largest_nodes).copy()


def evaluate_spring_multiseed(
    G: nx.DiGraph,
    seeds: list[int],
) -> tuple[dict[str, float | int], dict[str, tuple[float, float]]]:
    G_undir = G.to_undirected()
    runs = []
    first_pos = None

    for idx, seed in enumerate(seeds):
        pos = normalize_positions(nx.spring_layout(G_undir, seed=seed))
        if idx == 0:
            first_pos = pos
        runs.append(evaluate_layout(G, pos))

    avg_metrics: dict[str, float | int] = {}
    for key in runs[0]:
        mean_val = float(np.mean([r[key] for r in runs]))
        avg_metrics[key] = round(mean_val, 4) if key != "edge_crossings" else round(mean_val, 2)

    return avg_metrics, first_pos


def analyze_project(name: str, target_dir: Path, outputs_dir: Path) -> list[dict]:
    modules, edges, syntax_errors = extract_dependencies(target_dir)
    G_full = build_dependency_graph(modules, edges)
    full_stats = summarize_graph(G_full)

    G = get_largest_wcc_subgraph(G_full)
    lcc_stats = summarize_graph(G)

    print(
        f"\n=== {name} ===\n"
        f"Full Graph: {full_stats['num_nodes']} nodes, {full_stats['num_directed_edges']} directed edges "
        f"| LCC Analyzed: {lcc_stats['num_nodes']} nodes, {lcc_stats['num_undirected_edges']} undirected edges "
        f"| Syntax Errors: {len(syntax_errors)}"
    )

    det_layouts = compute_layouts(G, seed=SPRING_SEEDS[0])
    spring_metrics, spring_pos = evaluate_spring_multiseed(G, SPRING_SEEDS)

    layout_results = [
        ("spring", spring_pos, spring_metrics),
        ("circular", det_layouts["circular"], evaluate_layout(G, det_layouts["circular"])),
        ("kamada_kawai", det_layouts["kamada_kawai"], evaluate_layout(G, det_layouts["kamada_kawai"])),
    ]

    rows: list[dict] = []
    for layout_name, pos, metrics in layout_results:
        row = {
            "project": name,
            "layout": layout_name,
            "total_nodes": full_stats["num_nodes"],
            "lcc_nodes": lcc_stats["num_nodes"],
            "directed_edges": lcc_stats["num_directed_edges"],
            "undirected_edges": lcc_stats["num_undirected_edges"],
            **metrics,
        }
        rows.append(row)

        title = (
            f"{name} - {layout_name} "
            f"(crossings={metrics['edge_crossings']}, "
            f"CV={metrics['edge_length_cv']}, "
            f"mean_min_angle={metrics['mean_min_angular_res_deg']}°)"
        )
        plot_dependency_graph(
            G=G,
            pos=pos,
            title=title,
            output_html=outputs_dir / f"{name}_{layout_name}.html",
        )

    return rows


def main() -> None:
    outputs_dir = Path("outputs")
    projects = {
        "tiny_sample": Path("data/tiny_sample"),
        "itsdangerous": Path("data/itsdangerous/src/itsdangerous"),
        "click": Path("data/click/src/click"),
        "flask": Path("data/flask/src/flask"),
        "rich": Path("data/rich/rich"),
    }

    all_rows: list[dict] = []
    for name, path in projects.items():
        if not path.exists():
            print(f"Skipping {name}: {path} not found.")
            continue
        all_rows.extend(analyze_project(name, path, outputs_dir))

    df = pd.DataFrame(all_rows)
    csv_path = outputs_dir / "metrics_summary.csv"
    df.to_csv(csv_path, index=False)

    plot_metrics_comparison(df, outputs_dir / "comparison_chart.html")

    print("\n--- Final Metrics Summary ---")
    print(df.to_string(index=False))
    print(f"\nSaved CSV: {csv_path}")
    print(f"Saved comparison chart: {outputs_dir / 'comparison_chart.html'}")


if __name__ == "__main__":
    main()


