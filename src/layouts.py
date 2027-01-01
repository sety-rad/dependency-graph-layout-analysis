import networkx as nx
import numpy as np


def normalize_positions(
    pos: dict[str, tuple[float, float]],
) -> dict[str, tuple[float, float]]:
    """
    مختصات را با حفظ نسبت ابعاد (aspect ratio) به بازه‌ی [0, 1] می‌برد.
    """
    if not pos:
        return {}

    nodes = list(pos.keys())
    coords = np.array([pos[n] for n in nodes], dtype=float)
    min_xy = coords.min(axis=0)
    max_xy = coords.max(axis=0)
    span = float(np.max(max_xy - min_xy))

    if span == 0.0:
        return {node: (0.5, 0.5) for node in nodes}

    scaled = (coords - min_xy) / span
    return {
        node: (float(pt[0]), float(pt[1]))
        for node, pt in zip(nodes, scaled)
    }


def compute_layouts(
    G: nx.DiGraph,
    seed: int = 42,
) -> dict[str, dict[str, tuple[float, float]]]:
    """
    سه چیدمان Spring، Circular و Kamada-Kawai را محاسبه و نرمال‌سازی می‌کند.
    """
    G_undir = G.to_undirected()

    raw_layouts = {
        "spring": nx.spring_layout(G_undir, seed=seed),
        "circular": nx.circular_layout(G_undir),
        "kamada_kawai": nx.kamada_kawai_layout(G_undir),
    }

    return {
        name: normalize_positions(pos)
        for name, pos in raw_layouts.items()
    }
