import pandas as pd
import networkx as nx
import plotly.express as px
import plotly.graph_objects as go


# -----------------------------
# THEME
# -----------------------------
BG_TRANSPARENT = "rgba(0,0,0,0)"
PLOT_BG = "rgba(255,255,255,0.03)"
GRID = "rgba(255,255,255,0.10)"
TEXT = "#EDF2FF"
MUTED = "#B8C3E0"
BORDER = "rgba(255,255,255,0.10)"
HOVER_BG = "#111827"

CATEGORY_PALETTE = [
    "#8B5CF6", "#EC4899", "#38BDF8", "#22C55E",
    "#F59E0B", "#F97316", "#14B8A6", "#6366F1",
    "#EAB308", "#10B981", "#FB7185", "#60A5FA",
    "#A78BFA", "#34D399", "#F472B6"
]


def _base_layout(fig, title: str, x_title: str = "", y_title: str = ""):
    fig.update_layout(
        title=dict(
            text=title,
            x=0.02,
            xanchor="left",
            font=dict(size=22, color=TEXT, family="Inter, Segoe UI, sans-serif"),
        ),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif", size=13),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        margin=dict(l=40, r=30, t=70, b=40),
        hoverlabel=dict(
            bgcolor=HOVER_BG,
            bordercolor=BORDER,
            font=dict(color=TEXT, size=12),
        ),
        xaxis=dict(
            title=x_title,
            showgrid=True,
            gridcolor=GRID,
            zeroline=False,
            showline=False,
            tickfont=dict(color=MUTED),
            title_font=dict(color=TEXT),
        ),
        yaxis=dict(
            title=y_title,
            showgrid=True,
            gridcolor=GRID,
            zeroline=False,
            showline=False,
            tickfont=dict(color=MUTED),
            title_font=dict(color=TEXT),
        ),
        legend=dict(
            title_font=dict(color=TEXT),
            font=dict(color=MUTED),
            bgcolor="rgba(17,24,39,0.65)",
            bordercolor=BORDER,
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )
    return fig


def _empty_figure(title: str):
    fig = go.Figure()
    fig.update_layout(
        title=dict(
            text=title,
            x=0.02,
            xanchor="left",
            font=dict(size=22, color=TEXT),
        ),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        font=dict(color=TEXT),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        annotations=[
            dict(
                text="No data available",
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
                font=dict(size=16, color=MUTED),
            )
        ],
        margin=dict(l=20, r=20, t=70, b=20),
    )
    return fig


def compute_out_strength(G: nx.DiGraph) -> pd.DataFrame:
    out_strength = dict(G.out_degree(weight="weight"))
    df = pd.DataFrame(out_strength.items(), columns=["category", "out_strength"])
    return df.sort_values(by="out_strength", ascending=False).reset_index(drop=True)


def compute_in_strength(G: nx.DiGraph) -> pd.DataFrame:
    in_strength = dict(G.in_degree(weight="weight"))
    df = pd.DataFrame(in_strength.items(), columns=["category", "in_strength"])
    return df.sort_values(by="in_strength", ascending=False).reset_index(drop=True)


def compute_betweenness(G: nx.DiGraph) -> pd.DataFrame:
    if G.number_of_nodes() == 0:
        return pd.DataFrame(columns=["category", "betweenness"])

    bc = nx.betweenness_centrality(G, weight="weight", normalized=True)
    df = pd.DataFrame(bc.items(), columns=["category", "betweenness"])
    return df.sort_values(by="betweenness", ascending=False).reset_index(drop=True)


def get_top_transitions(edge_df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    if edge_df.empty:
        return pd.DataFrame(columns=["source", "target", "weight", "probability"])

    df = edge_df.copy()
    total_outgoing = df.groupby("source")["weight"].transform("sum")
    df["probability"] = df["weight"] / total_outgoing
    df = df.sort_values(by="weight", ascending=False)

    return df.head(top_n).reset_index(drop=True)


def get_spending_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["category", "count"])

    dist = df["category"].value_counts().reset_index()
    dist.columns = ["category", "count"]
    return dist


def generate_text_insights(
    out_strength_df: pd.DataFrame,
    in_strength_df: pd.DataFrame,
    betweenness_df: pd.DataFrame,
    top_transitions_df: pd.DataFrame,
) -> dict:
    insights = {
        "top_trigger": "No data available",
        "top_destination": "No data available",
        "top_bridge": "No data available",
        "top_transition": "No data available",
    }

    if not out_strength_df.empty:
        row = out_strength_df.iloc[0]
        insights["top_trigger"] = (
            f"{row['category']} is the strongest trigger category "
            f"with out-strength {row['out_strength']}."
        )

    if not in_strength_df.empty:
        row = in_strength_df.iloc[0]
        insights["top_destination"] = (
            f"{row['category']} is the strongest destination category "
            f"with in-strength {row['in_strength']}."
        )

    if not betweenness_df.empty:
        row = betweenness_df.iloc[0]
        insights["top_bridge"] = (
            f"{row['category']} acts as the main bridge category "
            f"with betweenness centrality {row['betweenness']:.4f}."
        )

    if not top_transitions_df.empty:
        row = top_transitions_df.iloc[0]
        insights["top_transition"] = (
            f"The most frequent spending transition is "
            f"{row['source']} → {row['target']} with frequency {row['weight']} "
            f"and probability {row['probability']:.2f}."
        )

    return insights


# -----------------------------
# VISUALIZATIONS
# -----------------------------

def plot_top_trigger_categories(out_strength_df: pd.DataFrame, top_n: int = 10):
    top_df = out_strength_df.head(top_n).copy()

    if top_df.empty:
        return _empty_figure("Top Trigger Categories")

    fig = px.bar(
        top_df,
        x="category",
        y="out_strength",
        color="category",
        title="Top Trigger Categories",
        text="out_strength",
        hover_data={"category": True, "out_strength": True},
        color_discrete_sequence=CATEGORY_PALETTE,
    )

    fig.update_traces(
        textposition="outside",
        marker_line_color="rgba(255,255,255,0.18)",
        marker_line_width=1.2,
        opacity=0.92,
        hovertemplate="<b>%{x}</b><br>Out-Strength: %{y}<extra></extra>",
    )

    _base_layout(fig, "Top Trigger Categories", "Category", "Out-Strength")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickangle=-25)
    return fig


def plot_top_destination_categories(in_strength_df: pd.DataFrame, top_n: int = 10):
    top_df = in_strength_df.head(top_n).copy()

    if top_df.empty:
        return _empty_figure("Top Destination Categories")

    fig = px.treemap(
        top_df,
        path=["category"],
        values="in_strength",
        color="in_strength",
        color_continuous_scale=[
            [0.0, "#1E293B"],
            [0.25, "#8B5CF6"],
            [0.5, "#EC4899"],
            [0.75, "#38BDF8"],
            [1.0, "#22C55E"],
        ],
        title="Top Destination Categories",
        hover_data={"category": True, "in_strength": True},
    )

    fig.update_traces(
        textfont=dict(color="white", size=14),
        marker_line_color="rgba(255,255,255,0.15)",
        marker_line_width=1,
        hovertemplate="<b>%{label}</b><br>In-Strength: %{value}<extra></extra>",
    )

    fig.update_layout(
        title=dict(text="Top Destination Categories", x=0.02, font=dict(size=22, color=TEXT)),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=PLOT_BG,
        margin=dict(l=20, r=20, t=70, b=20),
        coloraxis_colorbar=dict(
            title=dict(text="In-Strength", font=dict(color=TEXT)),
            tickcolor=MUTED,
            tickfont=dict(color=MUTED),
        ),
    )
    return fig


def plot_top_bridge_categories(betweenness_df: pd.DataFrame, top_n: int = 10):
    top_df = betweenness_df.head(top_n).copy()

    if top_df.empty:
        return _empty_figure("Bridge Categories (Betweenness Centrality)")

    fig = px.scatter(
        top_df,
        x="category",
        y="betweenness",
        size="betweenness",
        color="category",
        title="Bridge Categories (Betweenness Centrality)",
        hover_data={"category": True, "betweenness": ":.4f"},
        size_max=65,
        color_discrete_sequence=CATEGORY_PALETTE,
    )

    fig.update_traces(
        marker=dict(
            opacity=0.9,
            line=dict(width=1.6, color="rgba(255,255,255,0.18)")
        ),
        hovertemplate="<b>%{x}</b><br>Betweenness: %{y:.4f}<extra></extra>",
    )

    _base_layout(
        fig,
        "Bridge Categories (Betweenness Centrality)",
        "Category",
        "Betweenness Centrality",
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickangle=-25)
    return fig


def plot_top_transitions(top_transitions_df: pd.DataFrame):
    df = top_transitions_df.copy()
    if df.empty:
        return _empty_figure("Top Spending Transitions")

    df["transition"] = df["source"] + " → " + df["target"]
    df["label"] = (
        df["weight"].astype(str)
        + " | p="
        + df["probability"].round(2).astype(str)
    )

    fig = px.bar(
        df,
        x="weight",
        y="transition",
        color="source",
        orientation="h",
        title="Top Spending Transitions",
        text="label",
        hover_data={
            "source": True,
            "target": True,
            "weight": True,
            "probability": ":.2f",
        },
        color_discrete_sequence=CATEGORY_PALETTE,
    )

    fig.update_traces(
        textposition="outside",
        marker_line_color="rgba(255,255,255,0.18)",
        marker_line_width=1,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Source: %{customdata[0]}<br>"
            "Target: %{customdata[1]}<br>"
            "Frequency: %{x}<br>"
            "Probability: %{customdata[3]:.2f}<extra></extra>"
        ),
    )

    _base_layout(fig, "Top Spending Transitions", "Transition Frequency", "Transition")
    fig.update_layout(
        legend_title="Source Category",
        yaxis=dict(categoryorder="total ascending", tickfont=dict(color=MUTED)),
    )
    return fig


def plot_spending_distribution_pie(distribution_df: pd.DataFrame, top_n: int = 8):
    top_df = distribution_df.head(top_n).copy()

    if top_df.empty:
        return _empty_figure("Spending Category Distribution")

    fig = px.pie(
        top_df,
        names="category",
        values="count",
        title="Spending Category Distribution",
        color="category",
        color_discrete_sequence=CATEGORY_PALETTE,
        hole=0.45,
    )

    fig.update_traces(
        textinfo="percent+label",
        textfont=dict(color="white", size=13),
        marker=dict(line=dict(color="rgba(255,255,255,0.14)", width=1.2)),
        pull=[0.03] + [0] * (len(top_df) - 1),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
    )

    fig.update_layout(
        title=dict(text="Spending Category Distribution", x=0.02, font=dict(size=22, color=TEXT)),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        legend=dict(
            title="Category",
            font=dict(color=MUTED),
            bgcolor="rgba(17,24,39,0.65)",
            bordercolor=BORDER,
            borderwidth=1,
        ),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        margin=dict(l=20, r=20, t=70, b=20),
    )
    return fig


def plot_transition_heatmap(edge_df: pd.DataFrame):
    if edge_df.empty:
        return _empty_figure("Transition Matrix Heatmap")

    pivot = edge_df.pivot(index="source", columns="target", values="weight").fillna(0)

    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=[
            [0.0, "#0F172A"],
            [0.2, "#312E81"],
            [0.4, "#7C3AED"],
            [0.6, "#DB2777"],
            [0.8, "#0EA5E9"],
            [1.0, "#22C55E"],
        ],
        title="Transition Matrix Heatmap",
    )

    fig.update_traces(
        hovertemplate=(
            "Source: %{y}<br>"
            "Target: %{x}<br>"
            "Weight: %{z}<extra></extra>"
        )
    )

    fig.update_layout(
        title=dict(text="Transition Matrix Heatmap", x=0.02, font=dict(size=22, color=TEXT)),
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        margin=dict(l=40, r=30, t=70, b=40),
        xaxis=dict(title="Target Category", tickfont=dict(color=MUTED)),
        yaxis=dict(title="Source Category", tickfont=dict(color=MUTED)),
        coloraxis_colorbar=dict(
            title=dict(text="Weight", font=dict(color=TEXT)),
            tickfont=dict(color=MUTED),
        ),
    )
    return fig


def filter_graph_for_visualization(
    G: nx.DiGraph,
    min_node_strength: int = 10,
    min_edge_weight: int = 5
) -> nx.DiGraph:
    if G.number_of_nodes() == 0:
        return nx.DiGraph()

    node_strength = {
        node: G.in_degree(node, weight="weight") + G.out_degree(node, weight="weight")
        for node in G.nodes()
    }

    strong_nodes = [
        node for node, strength in node_strength.items()
        if strength >= min_node_strength
    ]
    H = G.subgraph(strong_nodes).copy()

    weak_edges = [
        (u, v)
        for u, v, data in H.edges(data=True)
        if data.get("weight", 0) < min_edge_weight
    ]
    H.remove_edges_from(weak_edges)

    isolated_nodes = list(nx.isolates(H))
    H.remove_nodes_from(isolated_nodes)

    return H


def plot_network_graph(
    G: nx.DiGraph,
    min_node_strength: int = 10,
    min_edge_weight: int = 5
):
    H = filter_graph_for_visualization(
        G,
        min_node_strength=min_node_strength,
        min_edge_weight=min_edge_weight,
    )

    if H.number_of_nodes() == 0:
        fig = go.Figure()
        fig.update_layout(
            title=dict(
                text="No network data available after filtering",
                x=0.02,
                font=dict(size=22, color=TEXT),
            ),
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=BG_TRANSPARENT,
            font=dict(color=TEXT),
        )
        return fig

    pos = nx.spring_layout(H, seed=42, k=0.8)

    edge_traces = []
    edge_hover_x = []
    edge_hover_y = []
    edge_hover_text = []

    max_weight = max(data.get("weight", 1) for _, _, data in H.edges(data=True))

    for u, v, data in H.edges(data=True):
        weight = data.get("weight", 0)

        x0, y0 = pos[u]
        x1, y1 = pos[v]

        normalized_width = 1 + (weight / max_weight) * 5

        edge_traces.append(
            go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode="lines",
                line=dict(width=normalized_width, color="rgba(203,213,225,0.42)"),
                hoverinfo="none",
                showlegend=False,
            )
        )

        edge_hover_x.append((x0 + x1) / 2)
        edge_hover_y.append((y0 + y1) / 2)
        edge_hover_text.append(
            f"{u} → {v}<br>Weight: {weight}"
        )

    edge_hover_trace = go.Scatter(
        x=edge_hover_x,
        y=edge_hover_y,
        mode="markers",
        marker=dict(size=12, color="rgba(0,0,0,0)"),
        text=edge_hover_text,
        hoverinfo="text",
        showlegend=False,
    )

    node_x = []
    node_y = []
    node_text = []
    node_size = []

    out_strength = dict(H.out_degree(weight="weight"))
    in_strength = dict(H.in_degree(weight="weight"))

    for node in H.nodes():
        x, y = pos[node]
        total_strength = out_strength.get(node, 0) + in_strength.get(node, 0)

        node_x.append(x)
        node_y.append(y)
        node_text.append(
            f"Category: {node}<br>"
            f"Out-Strength: {out_strength.get(node, 0)}<br>"
            f"In-Strength: {in_strength.get(node, 0)}<br>"
            f"Total Strength: {total_strength}"
        )
        node_size.append(max(22, total_strength * 0.18))

    node_colors = [CATEGORY_PALETTE[i % len(CATEGORY_PALETTE)] for i in range(len(H.nodes()))]

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=list(H.nodes()),
        textposition="top center",
        textfont=dict(
            size=13,
            color=TEXT,
            family="Inter, Segoe UI, sans-serif"
        ),
        hovertext=node_text,
        hoverinfo="text",
        marker=dict(
            size=node_size,
            color=node_colors,
            line=dict(width=2.2, color="rgba(255,255,255,0.18)"),
            opacity=0.92
        ),
        showlegend=False,
    )

    fig = go.Figure(data=edge_traces + [edge_hover_trace, node_trace])

    fig.update_layout(
        title=dict(
            text="Spending Behavior Network Graph",
            x=0.02,
            xanchor="left",
            font=dict(size=22, color=TEXT),
        ),
        hovermode="closest",
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        margin=dict(l=20, r=20, t=70, b=20),
    )
    return fig


def plot_sankey(top_transitions_df: pd.DataFrame, top_n: int = 6):
    df = top_transitions_df.head(top_n).copy()

    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text="No Sankey data available", x=0.02, font=dict(size=22, color=TEXT)),
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=BG_TRANSPARENT,
            font=dict(color=TEXT),
        )
        return fig

    labels = list(pd.unique(pd.concat([df["source"], df["target"]], ignore_index=True)))
    label_map = {label: i for i, label in enumerate(labels)}

    source = df["source"].map(label_map).tolist()
    target = df["target"].map(label_map).tolist()
    value = df["weight"].tolist()

    node_colors = [CATEGORY_PALETTE[i % len(CATEGORY_PALETTE)] for i in range(len(labels))]

    link_labels = [
        f"{s} → {t}<br>Frequency: {w}<br>Probability: {p:.2f}"
        for s, t, w, p in zip(
            df["source"], df["target"], df["weight"], df["probability"]
        )
    ]

    fig = go.Figure(
        data=[
            go.Sankey(
                arrangement="snap",
                textfont=dict(
                    color=TEXT,
                    size=14,
                    family="Inter, Segoe UI, sans-serif"
                ),
                node=dict(
                    pad=22,
                    thickness=26,
                    line=dict(color="rgba(255,255,255,0.18)", width=1),
                    label=labels,
                    color=node_colors,
                    hovertemplate="%{label}<extra></extra>",
                ),
                link=dict(
                    source=source,
                    target=target,
                    value=value,
                    color="rgba(203,213,225,0.28)",
                    customdata=link_labels,
                    hovertemplate="%{customdata}<extra></extra>",
                ),
            )
        ]
    )

    fig.update_layout(
        title=dict(
            text="Spending Flow Sankey Diagram",
            x=0.02,
            xanchor="left",
            font=dict(size=22, color=TEXT),
        ),
        font=dict(size=14, color=TEXT, family="Inter, Segoe UI, sans-serif"),
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=BG_TRANSPARENT,
        margin=dict(l=20, r=20, t=70, b=20),
    )
    return fig


def run_full_analysis(cleaned_df: pd.DataFrame, edge_df: pd.DataFrame, G: nx.DiGraph) -> dict:
    out_strength_df = compute_out_strength(G)
    in_strength_df = compute_in_strength(G)
    betweenness_df = compute_betweenness(G)
    top_transitions_df = get_top_transitions(edge_df)
    distribution_df = get_spending_distribution(cleaned_df)
    insights = generate_text_insights(
        out_strength_df,
        in_strength_df,
        betweenness_df,
        top_transitions_df,
    )

    return {
        "out_strength_df": out_strength_df,
        "in_strength_df": in_strength_df,
        "betweenness_df": betweenness_df,
        "top_transitions_df": top_transitions_df,
        "distribution_df": distribution_df,
        "insights": insights,
    }