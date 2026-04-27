import os
import pickle
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import mplcursors


# -----------------------------------
# CONFIG
# -----------------------------------
RESULTS_DIR = "results"
GRAPH_FILE = "data/graph.gpickle"

BG_COLOR = "#0b1020"
PANEL_COLOR = "#111827"
TEXT_COLOR = "#f8fafc"
MUTED_TEXT = "#cbd5e1"
GRID_COLOR = "#475569"
EDGE_COLOR = "#cbd5e1"
LABEL_BOX_COLOR = "#0f172a"


# -----------------------------------
# HELPERS
# -----------------------------------
def ensure_results_dir():
    os.makedirs(RESULTS_DIR, exist_ok=True)


def apply_dark_axes(ax):
    ax.set_facecolor(PANEL_COLOR)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.tick_params(colors=MUTED_TEXT)
    ax.xaxis.label.set_color(TEXT_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.title.set_color(TEXT_COLOR)


def add_bar_labels(ax, bars, fmt_func):
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            fmt_func(height),
            ha="center",
            va="bottom",
            color=TEXT_COLOR,
            fontsize=10,
            fontweight="bold",
        )


def add_hover_for_vertical_bars(bars, labels, values, value_label):
    cursor = mplcursors.cursor(bars, hover=mplcursors.HoverMode.Transient)

    @cursor.connect("add")
    def on_add(sel):
        idx = sel.index
        sel.annotation.set_text(
            f"Category: {labels[idx]}\n{value_label}: {values[idx]}"
        )
        sel.annotation.get_bbox_patch().set(fc=LABEL_BOX_COLOR, alpha=0.95, ec="#334155")
        sel.annotation.arrow_patch.set_color("#94a3b8")


def add_hover_for_horizontal_bars(bars, labels, values, value_label):
    cursor = mplcursors.cursor(bars, hover=mplcursors.HoverMode.Transient)

    @cursor.connect("add")
    def on_add(sel):
        idx = sel.index
        sel.annotation.set_text(
            f"{value_label}: {labels[idx]}\nFrequency: {values[idx]}"
        )
        sel.annotation.get_bbox_patch().set(fc=LABEL_BOX_COLOR, alpha=0.95, ec="#334155")
        sel.annotation.arrow_patch.set_color("#94a3b8")


# -----------------------------------
# STEP 1: Load graph from Niha output
# -----------------------------------
def load_graph(graph_path=GRAPH_FILE):
    with open(graph_path, "rb") as f:
        G = pickle.load(f)

    print("Graph loaded successfully")
    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    return G


# -----------------------------------
# STEP 2: Compute graph metrics
# -----------------------------------
def compute_graph_metrics(G):
    out_strength = dict(G.out_degree(weight="weight"))
    in_strength = dict(G.in_degree(weight="weight"))
    bet = nx.betweenness_centrality(G, weight="weight")

    metrics_df = pd.DataFrame({
        "category": list(G.nodes())
    })
    metrics_df["out_strength"] = metrics_df["category"].map(out_strength)
    metrics_df["in_strength"] = metrics_df["category"].map(in_strength)
    metrics_df["betweenness"] = metrics_df["category"].map(bet)

    metrics_df = metrics_df.sort_values(by="out_strength", ascending=False)
    metrics_df.to_csv(f"{RESULTS_DIR}/category_metrics.csv", index=False)

    print("\nTop categories by out-strength:")
    print(metrics_df[["category", "out_strength"]].head(10))

    return out_strength, in_strength, bet, metrics_df


# -----------------------------------
# STEP 3: Top Trigger Categories
# -----------------------------------
def plot_top_trigger_categories(out_strength):
    top_out = sorted(out_strength.items(), key=lambda x: x[1], reverse=True)[:10]
    labels_out = [x[0] for x in top_out]
    values_out = [x[1] for x in top_out]

    colors = plt.cm.viridis(np.linspace(0.15, 0.95, len(values_out)))

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor(BG_COLOR)
    apply_dark_axes(ax)

    bars = ax.bar(labels_out, values_out, color=colors, edgecolor="#e2e8f0", linewidth=0.6)
    add_bar_labels(ax, bars, lambda h: f"{int(h)}")
    add_hover_for_vertical_bars(bars, labels_out, values_out, "Outgoing Weight")

    ax.set_ylabel("Outgoing Transition Weight")
    ax.set_title("Top Trigger Spending Categories", fontsize=15, fontweight="bold", pad=14)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color=GRID_COLOR)
    plt.xticks(rotation=45, ha="right", color=MUTED_TEXT)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/top_trigger_categories.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 4: Spending Distribution Pie Chart
# -----------------------------------
def plot_spending_distribution_pie(out_strength):
    top_out = sorted(out_strength.items(), key=lambda x: x[1], reverse=True)[:10]
    labels_out = [x[0] for x in top_out]
    values_out = [x[1] for x in top_out]

    fig, ax = plt.subplots(figsize=(7, 7))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    wedges, texts, autotexts = ax.pie(
        values_out,
        autopct="%1.1f%%",
        startangle=140,
        colors=plt.cm.viridis(np.linspace(0.15, 0.95, len(values_out))),
        wedgeprops=dict(edgecolor=BG_COLOR, linewidth=1.2),
        textprops=dict(color=TEXT_COLOR, fontsize=10, fontweight="bold")
    )

    legend = ax.legend(
        wedges,
        labels_out,
        title="Categories",
        loc="upper right",
        bbox_to_anchor=(1.3, 1.0),
        frameon=True,
        facecolor=PANEL_COLOR,
        edgecolor="#334155"
    )
    plt.setp(legend.get_title(), color=TEXT_COLOR, fontweight="bold")
    for text in legend.get_texts():
        text.set_color(MUTED_TEXT)

    ax.set_title("Spending Distribution by Top Trigger Categories", fontsize=15, fontweight="bold", color=TEXT_COLOR, pad=14)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/spending_distribution_pie.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 5: Top Destination Categories
# -----------------------------------
def plot_top_destination_categories(in_strength):
    top_in = sorted(in_strength.items(), key=lambda x: x[1], reverse=True)[:10]
    labels_in = [x[0] for x in top_in]
    values_in = [x[1] for x in top_in]

    colors = plt.cm.coolwarm(np.linspace(0.15, 0.95, len(values_in)))

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor(BG_COLOR)
    apply_dark_axes(ax)

    bars = ax.bar(labels_in, values_in, color=colors, edgecolor="#e2e8f0", linewidth=0.6)
    add_bar_labels(ax, bars, lambda h: f"{int(h)}")
    add_hover_for_vertical_bars(bars, labels_in, values_in, "Incoming Weight")

    ax.set_ylabel("Incoming Transition Weight")
    ax.set_title("Top Destination Spending Categories", fontsize=15, fontweight="bold", pad=14)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color=GRID_COLOR)
    plt.xticks(rotation=45, ha="right", color=MUTED_TEXT)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/top_destination_categories.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 6: Top Bridge Categories
# -----------------------------------
def plot_top_bridge_categories(bet):
    top_bet = sorted(bet.items(), key=lambda x: x[1], reverse=True)[:10]
    labels_bet = [x[0] for x in top_bet]
    values_bet = [x[1] for x in top_bet]

    mean_bet = np.mean(values_bet)
    colors = ["#ef4444" if v > mean_bet else "#38bdf8" for v in values_bet]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor(BG_COLOR)
    apply_dark_axes(ax)

    bars = ax.bar(labels_bet, values_bet, color=colors, edgecolor="#e2e8f0", linewidth=0.6)
    add_bar_labels(ax, bars, lambda h: f"{round(h, 3)}")

    cursor = mplcursors.cursor(bars, hover=mplcursors.HoverMode.Transient)

    @cursor.connect("add")
    def on_add_bridge(sel):
        idx = sel.index
        sel.annotation.set_text(
            f"Category: {labels_bet[idx]}\nBetweenness: {values_bet[idx]:.4f}"
        )
        sel.annotation.get_bbox_patch().set(fc=LABEL_BOX_COLOR, alpha=0.95, ec="#334155")
        sel.annotation.arrow_patch.set_color("#94a3b8")

    ax.set_ylabel("Betweenness Centrality")
    ax.set_title("Top Bridge Categories", fontsize=15, fontweight="bold", pad=14)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color=GRID_COLOR)
    plt.xticks(rotation=45, ha="right", color=MUTED_TEXT)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/top_bridge_categories.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 7: Top 15 Spending Transitions
# -----------------------------------
def plot_top_spending_transitions(G):
    top_edges = sorted(G.edges(data=True), key=lambda x: x[2]["weight"], reverse=True)[:15]
    edge_names = [f"{u} → {v}" for u, v, d in top_edges]
    edge_values = [d["weight"] for u, v, d in top_edges]

    colors = plt.cm.plasma(np.linspace(0.12, 0.95, len(edge_values)))

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor(BG_COLOR)
    apply_dark_axes(ax)

    bars = ax.barh(edge_names, edge_values, color=colors, edgecolor="#e2e8f0", linewidth=0.6)

    for i, v in enumerate(edge_values):
        ax.text(v, i, f" {v}", va="center", color=TEXT_COLOR, fontsize=10, fontweight="bold")

    add_hover_for_horizontal_bars(bars, edge_names, edge_values, "Transition")

    ax.set_xlabel("Transition Frequency")
    ax.set_title("Top Spending Transitions", fontsize=15, fontweight="bold", pad=14)
    ax.invert_yaxis()

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/top_15_transitions.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 8: Transition Matrix Heatmap
# -----------------------------------
def plot_transition_heatmap(G):
    all_nodes = sorted(G.nodes())
    matrix_df = pd.DataFrame(0, index=all_nodes, columns=all_nodes)

    for u, v, d in G.edges(data=True):
        matrix_df.loc[u, v] = d["weight"]

    fig, ax = plt.subplots(figsize=(12, 10))
    fig.patch.set_facecolor(BG_COLOR)
    apply_dark_axes(ax)

    im = ax.imshow(matrix_df.values, cmap="YlOrRd", aspect="auto")
    cbar = plt.colorbar(im, label="Transition Weight")
    cbar.ax.yaxis.label.set_color(TEXT_COLOR)
    cbar.ax.tick_params(colors=MUTED_TEXT)
    cbar.outline.set_edgecolor("#334155")

    ax.set_xticks(range(len(all_nodes)))
    ax.set_xticklabels(all_nodes, rotation=90, color=MUTED_TEXT)
    ax.set_yticks(range(len(all_nodes)))
    ax.set_yticklabels(all_nodes, color=MUTED_TEXT)
    ax.set_title("Category Transition Heatmap", fontsize=15, fontweight="bold", pad=14)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/transition_matrix_heatmap.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 9: Top Transition Network Graph
# -----------------------------------
def plot_top_transition_network(G, out_strength, in_strength):
    top_edges_graph = sorted(G.edges(data=True), key=lambda x: x[2]["weight"], reverse=True)[:10]

    H = nx.DiGraph()
    for u, v, d in top_edges_graph:
        H.add_edge(u, v, weight=d["weight"])

    fig, ax = plt.subplots(figsize=(12, 8))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    pos = nx.spring_layout(H, seed=42, k=2.0)

    node_sizes = []
    node_labels = list(H.nodes())
    for node in H.nodes():
        size = (H.in_degree(node, weight="weight") + H.out_degree(node, weight="weight")) * 15 + 1200
        node_sizes.append(size)

    node_collection = nx.draw_networkx_nodes(
        H,
        pos,
        node_size=node_sizes,
        node_color="#8b5cf6",
        edgecolors="white",
        linewidths=1.4,
        ax=ax
    )

    nx.draw_networkx_labels(
        H,
        pos,
        font_size=10,
        font_weight="bold",
        font_color="white",
        ax=ax
    )

    nx.draw_networkx_edges(
        H,
        pos,
        arrows=True,
        arrowsize=20,
        width=2,
        edge_color=EDGE_COLOR,
        connectionstyle="arc3,rad=0.08",
        ax=ax
    )

    nx.draw_networkx_edge_labels(
        H,
        pos,
        edge_labels={(u, v): d["weight"] for u, v, d in H.edges(data=True)},
        font_size=9,
        font_color="#fbbf24",
        bbox=dict(facecolor=LABEL_BOX_COLOR, edgecolor="none", alpha=0.92, boxstyle="round,pad=0.25"),
        ax=ax
    )

    node_cursor = mplcursors.cursor(node_collection, hover=mplcursors.HoverMode.Transient)

    @node_cursor.connect("add")
    def on_add_node(sel):
        idx = sel.index
        node = node_labels[idx]
        sel.annotation.set_text(
            f"Category: {node}\nOut: {out_strength.get(node, 0)}\nIn: {in_strength.get(node, 0)}"
        )
        sel.annotation.get_bbox_patch().set(fc=LABEL_BOX_COLOR, alpha=0.95, ec="#334155")
        sel.annotation.arrow_patch.set_color("#94a3b8")

    ax.set_title("Top Spending Transition Network", fontsize=15, fontweight="bold", color=TEXT_COLOR, pad=14)
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/top_transition_network.png", facecolor=fig.get_facecolor(), dpi=300)
    plt.show()
    plt.close()


# -----------------------------------
# STEP 10: Print final insights
# -----------------------------------
def print_final_insights(out_strength, in_strength, bet):
    top_trigger = max(out_strength, key=out_strength.get)
    top_destination = max(in_strength, key=in_strength.get)
    top_bridge = max(bet, key=bet.get)

    print("\nKey Insights:")
    print("Top Trigger Category:", top_trigger, "->", out_strength[top_trigger])
    print("Top Destination Category:", top_destination, "->", in_strength[top_destination])
    print("Top Bridge Category:", top_bridge, "->", bet[top_bridge])

    print("\nSaved files in results/:")
    print("- category_metrics.csv")
    print("- top_trigger_categories.png")
    print("- spending_distribution_pie.png")
    print("- top_destination_categories.png")
    print("- top_bridge_categories.png")
    print("- top_15_transitions.png")
    print("- transition_matrix_heatmap.png")
    print("- top_transition_network.png")


# -----------------------------------
# MAIN
# -----------------------------------
def run_analysis():
    ensure_results_dir()

    G = load_graph()
    out_strength, in_strength, bet, metrics_df = compute_graph_metrics(G)

    plot_top_trigger_categories(out_strength)
    plot_spending_distribution_pie(out_strength)
    plot_top_destination_categories(in_strength)
    plot_top_bridge_categories(bet)
    plot_top_spending_transitions(G)
    plot_transition_heatmap(G)
    plot_top_transition_network(G, out_strength, in_strength)

    print_final_insights(out_strength, in_strength, bet)

    return {
        "graph": G,
        "metrics_df": metrics_df,
        "out_strength": out_strength,
        "in_strength": in_strength,
        "betweenness": bet,
    }


if __name__ == "__main__":
    run_analysis()