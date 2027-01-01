from pathlib import Path
import networkx as nx
from src.metrics import evaluate_layout
from src.parser import extract_dependencies


def test_square_no_crossings():
    G = nx.DiGraph([("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")])
    pos = {"A": (0.0, 0.0), "B": (1.0, 0.0), "C": (1.0, 1.0), "D": (0.0, 1.0)}

    res = evaluate_layout(G, pos)
    assert res["edge_crossings"] == 0
    assert res["edge_length_var"] == 0.0
    assert res["min_angular_res_deg"] == 90.0


def test_square_with_diagonals_one_crossing():
    G = nx.DiGraph(
        [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")]
    )
    pos = {"A": (0.0, 0.0), "B": (1.0, 0.0), "C": (1.0, 1.0), "D": (0.0, 1.0)}

    res = evaluate_layout(G, pos)
    assert res["edge_crossings"] == 1
    assert res["min_angular_res_deg"] == 45.0


def test_tiny_sample_parser():
    modules, edges, errors = extract_dependencies(Path("data/tiny_sample"))
    assert len(errors) == 0
    assert len(modules) == 5
    assert len(edges) == 8
