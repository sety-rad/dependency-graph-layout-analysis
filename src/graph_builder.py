import networkx as nx


def build_dependency_graph(
    modules: list[str],
    edges: list[tuple[str, str]],
) -> nx.DiGraph:
    G = nx.DiGraph()
    G.add_nodes_from(modules)
    G.add_edges_from(edges)
    return G


def summarize_graph(G: nx.DiGraph) -> dict:
    undirected = G.to_undirected()
    wcc = list(nx.weakly_connected_components(G))
    isolated = list(nx.isolates(G))
    bidirectional_pairs = [
        (u, v) for u, v in G.edges() if u < v and G.has_edge(v, u)
    ]

    return {
        "num_nodes": G.number_of_nodes(),
        "num_directed_edges": G.number_of_edges(),
        "num_undirected_edges": undirected.number_of_edges(),
        "directed_density": round(nx.density(G), 4),
        "undirected_density": round(nx.density(undirected), 4),
        "weakly_connected_components": len(wcc),
        "largest_wcc_size": max((len(c) for c in wcc), default=0),
        "isolated_nodes": len(isolated),
        "bidirectional_pairs": len(bidirectional_pairs),
        "has_cycle": not nx.is_directed_acyclic_graph(G),
    }
