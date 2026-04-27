import os
import pickle
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D


# -----------------------------------
# STEP 1: Load dataset
# -----------------------------------
def load_dataset(file_path="data/budget_data.csv"):
    df = pd.read_csv(file_path)

    print("\nOriginal Data:")
    print(df.head())

    return df


# -----------------------------------
# STEP 2: Clean column names
# -----------------------------------
def clean_column_names(df):
    df.columns = df.columns.str.strip().str.lower()
    return df


# -----------------------------------
# STEP 3: Clean category values
# -----------------------------------
def clean_category_values(df):
    df["category"] = df["category"].astype(str).str.strip().str.lower()

    df["category"] = df["category"].replace({
        "restuarant": "restaurant",
        "coffe": "coffee"
    })

    return df


# -----------------------------------
# STEP 4: Convert date column
# -----------------------------------
def convert_date_column(df):
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


# -----------------------------------
# STEP 5: Drop missing values
# -----------------------------------
def drop_missing_values(df):
    df = df.dropna(subset=["date", "category", "amount"])
    return df


# -----------------------------------
# STEP 6: Sort by date
# -----------------------------------
def sort_by_date(df):
    df = df.sort_values(by="date").reset_index(drop=True)

    print("\nCleaned Data:")
    print(df.head())

    return df


# -----------------------------------
# STEP 7: Create transitions
# -----------------------------------
def create_transitions(df):
    edges = []

    for i in range(len(df) - 1):
        source = df.loc[i, "category"]
        target = df.loc[i + 1, "category"]

        if source != target:
            edges.append((source, target))

    print("\nSample Transitions:")
    print(edges[:10])

    return edges


# -----------------------------------
# STEP 8: Build directed weighted graph
# -----------------------------------
def build_weighted_graph(edges):
    G = nx.DiGraph()

    for source, target in edges:
        if G.has_edge(source, target):
            G[source][target]["weight"] += 1
        else:
            G.add_edge(source, target, weight=1)

    print("\nGraph Summary:")
    print("Number of nodes:", G.number_of_nodes())
    print("Number of edges:", G.number_of_edges())

    return G


# -----------------------------------
# STEP 9 / 10 / 11: Save outputs
# -----------------------------------
def save_outputs(df, G, output_dir="data"):
    os.makedirs(output_dir, exist_ok=True)

    cleaned_path = os.path.join(output_dir, "cleaned_budget_data.csv")
    edge_path = os.path.join(output_dir, "edge_list.csv")
    graph_path = os.path.join(output_dir, "graph.gpickle")

    df.to_csv(cleaned_path, index=False)

    edge_data = []
    for u, v, d in G.edges(data=True):
        edge_data.append([u, v, d["weight"]])

    edge_df = pd.DataFrame(edge_data, columns=["source", "target", "weight"])
    edge_df.to_csv(edge_path, index=False)

    with open(graph_path, "wb") as f:
        pickle.dump(G, f)

    print("\nFiles saved successfully:")
    print(f"- {cleaned_path}")
    print(f"- {edge_path}")
    print(f"- {graph_path}")

    return edge_df


# -----------------------------------
# STEP 12: Final Non-Overlapping Graph
# -----------------------------------
def plot_top_spending_transitions(G):
    top_edges = sorted(
        G.edges(data=True),
        key=lambda x: x[2]["weight"],
        reverse=True
    )[:10]

    H = nx.DiGraph()
    for u, v, d in top_edges:
        H.add_edge(u, v, weight=d["weight"])

    # Fixed node sizes
    node_sizes_map = {
        "market": 7800,
        "coffee": 6800,
        "restaurant": 5200,
        "business lunch": 4300,
        "transport": 2200
    }
    node_sizes = [node_sizes_map.get(node, 2500) for node in H.nodes()]

    # Fixed colors
    node_color_map = {
        "coffee": "#8b5cf6",
        "market": "#ec4899",
        "restaurant": "#f59e0b",
        "business lunch": "#38bdf8",
        "transport": "#22c55e"
    }
    node_colors = [node_color_map.get(node, "#94a3b8") for node in H.nodes()]

    # Manual positions
    pos = {
        "business lunch": (-2.8, 1.4),
        "market": (0.2, 0.6),
        "coffee": (-0.9, -0.5),
        "restaurant": (-1.4, -2.0),
        "transport": (3.2, 0.0)
    }

    fig, ax = plt.subplots(figsize=(14, 9))
    fig.patch.set_facecolor("#0b1020")
    ax.set_facecolor("#0b1020")

    # Draw nodes
    nx.draw_networkx_nodes(
        H,
        pos,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors="white",
        linewidths=1.8,
        ax=ax
    )

    # Draw labels
    nx.draw_networkx_labels(
        H,
        pos,
        font_size=11,
        font_weight="bold",
        font_color="white",
        ax=ax
    )

    # Draw edges
    for u, v, d in H.edges(data=True):
        if {u, v} == {"coffee", "market"}:
            rad = 0.32 if u == "coffee" else -0.32
        elif {u, v} == {"coffee", "restaurant"}:
            rad = 0.22 if u == "coffee" else -0.22
        elif {u, v} == {"business lunch", "market"}:
            rad = 0.12
        else:
            rad = 0.08

        nx.draw_networkx_edges(
            H,
            pos,
            edgelist=[(u, v)],
            edge_color="#cbd5e1",
            arrows=True,
            arrowsize=24,
            width=2.4,
            connectionstyle=f"arc3,rad={rad}",
            ax=ax
        )

    # Draw normal edge labels except coffee-market pair
    normal_edge_labels = {}
    for u, v, d in H.edges(data=True):
        if {u, v} != {"coffee", "market"}:
            normal_edge_labels[(u, v)] = d["weight"]

    nx.draw_networkx_edge_labels(
        H,
        pos,
        edge_labels=normal_edge_labels,
        font_size=11,
        font_color="#fbbf24",
        rotate=False,
        bbox=dict(
            facecolor="#111827",
            edgecolor="none",
            alpha=0.95,
            boxstyle="round,pad=0.25"
        ),
        ax=ax
    )

    # Manually place coffee-market values
    if H.has_edge("coffee", "market"):
        ax.text(
            -0.35, -0.05, str(H["coffee"]["market"]["weight"]),
            fontsize=11,
            color="#fbbf24",
            bbox=dict(facecolor="#111827", edgecolor="none", alpha=0.95, boxstyle="round,pad=0.25")
        )

    if H.has_edge("market", "coffee"):
        ax.text(
            -0.55, 0.15, str(H["market"]["coffee"]["weight"]),
            fontsize=11,
            color="#fbbf24",
            bbox=dict(facecolor="#111827", edgecolor="none", alpha=0.95, boxstyle="round,pad=0.25")
        )

    # Legend
    legend_elements = [
        Patch(facecolor="#8b5cf6", edgecolor="white", label="Node = category"),
        Line2D([0], [0], color="#cbd5e1", lw=2.4, label="Edge = transition"),
        Line2D([0], [0], marker=">", color="#cbd5e1", linestyle="None", markersize=10, label="Arrow = direction"),
    ]

    legend = ax.legend(
        handles=legend_elements,
        loc="upper left",
        fontsize=11,
        frameon=True,
        facecolor="#111827",
        edgecolor="#334155"
    )
    for text in legend.get_texts():
        text.set_color("white")

    ax.set_title(
        "Top Spending Category Transitions",
        fontsize=20,
        fontweight="bold",
        color="white",
        pad=20
    )
    ax.set_xlabel(
        "Edge labels show transition frequency.",
        fontsize=11,
        color="#cbd5e1",
        labelpad=15
    )

    ax.axis("off")
    ax.set_xlim(-4, 4)
    ax.set_ylim(-2.8, 2.4)

    plt.tight_layout()
    plt.show()

    return fig


# -----------------------------------
# MAIN RUNNER
# -----------------------------------
def run_preprocessing_pipeline():
    df = load_dataset()
    df = clean_column_names(df)
    df = clean_category_values(df)
    df = convert_date_column(df)
    df = drop_missing_values(df)
    df = sort_by_date(df)

    edges = create_transitions(df)
    G = build_weighted_graph(edges)
    edge_df = save_outputs(df, G)

    plot_top_spending_transitions(G)

    return {
        "cleaned_df": df,
        "edge_df": edge_df,
        "graph": G
    }


if __name__ == "__main__":
    run_preprocessing_pipeline()