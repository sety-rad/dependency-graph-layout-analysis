from pathlib import Path
import networkx as nx
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_dependency_graph(
    G: nx.DiGraph,
    pos: dict[str, tuple[float, float]],
    title: str,
    output_html: str | Path,
) -> None:
    edge_x: list[float | None] = []
    edge_y: list[float | None] = []

    for u, v in G.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1.2, color="#888888"),
        hoverinfo="none",
        mode="lines",
    )

    nodes = list(G.nodes())
    node_x = [pos[n][0] for n in nodes]
    node_y = [pos[n][1] for n in nodes]
    in_degrees = [G.in_degree(n) for n in nodes]
    out_degrees = [G.out_degree(n) for n in nodes]

    hover_text = [
        f"<b>{n}</b><br>in_degree (imported by): {ind}<br>out_degree (imports): {outd}"
        for n, ind, outd in zip(nodes, in_degrees, out_degrees)
    ]

    show_labels = len(nodes) <= 30
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text" if show_labels else "markers",
        text=[n.split(".")[-1] for n in nodes] if show_labels else None,
        textposition="top center",
        hovertext=hover_text,
        hoverinfo="text",
        marker=dict(
            showscale=True,
            colorscale="YlGnBu",
            color=in_degrees,
            size=[12 + 3 * ind for ind in in_degrees],
            colorbar=dict(title="In-Degree"),
            line=dict(width=1.5, color="#222222"),
        ),
    )

    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            title=dict(text=title, x=0.5),
            showlegend=False,
            hovermode="closest",
            margin=dict(b=20, l=20, r=20, t=60),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(
                showgrid=False,
                zeroline=False,
                showticklabels=False,
                scaleanchor="x",
                scaleratio=1,
            ),
            plot_bgcolor="white",
        ),
    )

    output_path = Path(output_html)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(output_path))


def plot_metrics_comparison(df: pd.DataFrame, output_html: str | Path) -> None:
    """
    نمودار میله‌ای مقایسه‌ای برای سه معیار اصلی روی همه‌ی پروژه‌ها می‌سازد.
    """
    metrics_info = [
        ("edge_crossings", "Edge Crossings (Lower is Better)"),
        ("edge_length_cv", "Edge-Length CV (Lower is Better)"),
        ("mean_min_angular_res_deg", "Mean Min Angular Res. ° (Higher is Better)"),
    ]
    colors = {
        "spring": "#2a9d8f",
        "circular": "#e76f51",
        "kamada_kawai": "#264653",
    }

    fig = make_subplots(
        rows=1,
        cols=3,
        subplot_titles=[title for _, title in metrics_info],
    )

    layouts = ["spring", "circular", "kamada_kawai"]
    for col_idx, (metric_col, _) in enumerate(metrics_info, start=1):
        for layout_name in layouts:
            sub = df[df["layout"] == layout_name]
            fig.add_trace(
                go.Bar(
                    name=layout_name,
                    x=sub["project"],
                    y=sub[metric_col],
                    marker_color=colors[layout_name],
                    showlegend=(col_idx == 1),
                ),
                row=1,
                col=col_idx,
            )

    fig.update_layout(
        title=dict(
            text="Graph Layout Quality Comparison Across Python Codebases",
            x=0.5,
        ),
        barmode="group",
        template="plotly_white",
        height=500,
    )

    output_path = Path(output_html)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(output_path))
