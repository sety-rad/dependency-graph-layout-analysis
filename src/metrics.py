import math
import networkx as nx
import numpy as np


def _ccw(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _segments_intersect(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
    eps: float = 1e-12,
) -> bool:
    o1 = _ccw(a, b, c)
    o2 = _ccw(a, b, d)
    o3 = _ccw(c, d, a)
    o4 = _ccw(c, d, b)
    return (o1 * o2 < -eps) and (o3 * o4 < -eps)


def count_edge_crossings(
    G_undir: nx.Graph,
    pos: dict[str, tuple[float, float]],
) -> int:
    edges = [(u, v) for u, v in G_undir.edges() if u != v]
    crossings = 0
    num_edges = len(edges)

    for i in range(num_edges):
        u1, v1 = edges[i]
        p1, p2 = pos[u1], pos[v1]
        for j in range(i + 1, num_edges):
            u2, v2 = edges[j]
            if u1 in (u2, v2) or v1 in (u2, v2):
                continue
            p3, p4 = pos[u2], pos[v2]
            if _segments_intersect(p1, p2, p3, p4):
                crossings += 1

    return crossings


def edge_length_stats(
    G_undir: nx.Graph,
    pos: dict[str, tuple[float, float]],
) -> dict[str, float]:
    lengths = [
        math.hypot(pos[u][0] - pos[v][0], pos[u][1] - pos[v][1])
        for u, v in G_undir.edges()
        if u != v
    ]
    if not lengths:
        return {
            "edge_length_mean": 0.0,
            "edge_length_var": 0.0,
            "edge_length_cv": 0.0,
        }

    arr = np.array(lengths, dtype=float)
    mean_len = float(np.mean(arr))
    var_len = float(np.var(arr))
    std_len = float(np.std(arr))
    cv = (std_len / mean_len) if mean_len > 0 else 0.0

    return {
        "edge_length_mean": round(mean_len, 4),
        "edge_length_var": round(var_len, 4),
        "edge_length_cv": round(cv, 4),
    }


def angular_resolution_stats(
    G_undir: nx.Graph,
    pos: dict[str, tuple[float, float]],
) -> dict[str, float]:
    node_min_angles: list[float] = []

    for u in G_undir.nodes():
        neighbors = [v for v in G_undir.neighbors(u) if v != u]
        if len(neighbors) < 2:
            continue

        ux, uy = pos[u]
        angles = sorted(
            math.atan2(pos[v][1] - uy, pos[v][0] - ux)
            for v in neighbors
        )

        diffs = [
            angles[i + 1] - angles[i]
            for i in range(len(angles) - 1)
        ]
        diffs.append((2.0 * math.pi) - (angles[-1] - angles[0]))

        node_min_angles.append(math.degrees(min(diffs)))

    if not node_min_angles:
        return {
            "min_angular_res_deg": 0.0,
            "mean_min_angular_res_deg": 0.0,
        }

    return {
        "min_angular_res_deg": round(float(min(node_min_angles)), 2),
        "mean_min_angular_res_deg": round(float(np.mean(node_min_angles)), 2),
    }


def evaluate_layout(
    G: nx.DiGraph,
    pos: dict[str, tuple[float, float]],
) -> dict[str, float | int]:
    G_undir = G.to_undirected()
    crossings = count_edge_crossings(G_undir, pos)
    len_stats = edge_length_stats(G_undir, pos)
    ang_stats = angular_resolution_stats(G_undir, pos)

    return {
        "edge_crossings": crossings,
        **len_stats,
        **ang_stats,
    }
