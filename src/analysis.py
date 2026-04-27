import os
import json
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd


# -------------------------------
# STEP 1: Create Sample Graph
# -------------------------------
def create_sample_graph():
    G = nx.DiGraph()

    G.add_edge("coffee", "snacks", weight=3)
    G.add_edge("snacks", "shopping", weight=2)
    G.add_edge("coffee", "shopping", weight=1)
    G.add_edge("shopping", "coffee", weight=2)

    return G


# -------------------------------
# STEP 2: Degree Centrality
# -------------------------------
def calculate_degree_metrics(G):
    in_deg = dict(G.in_degree(weight="weight"))
    out_deg = dict(G.out_degree(weight="weight"))
    return in_deg, out_deg


# -------------------------------
# STEP 3: Betweenness Centrality
# -------------------------------
def calculate_betweenness(G):
    bet = nx.betweenness_centrality(G, weight="weight")
    return bet


# -------------------------------
# STEP 4: Transition Probabilities
# -------------------------------
def calculate_transition_probabilities(G):
    transition_prob = {}

    for u in G.nodes():
        total_weight = sum([G[u][v]["weight"] for v in G.successors(u)])

        probs = {}
        for v in G.successors(u):
            probs[v] = G[u][v]["weight"] / total_weight

        transition_prob[u] = probs

    return transition_prob


# -------------------------------
# STEP 5: Save Results
# -------------------------------
def save_results(in_deg, out_deg, transition_prob, output_dir="results"):
    os.makedirs(output_dir, exist_ok=True)

    pd.DataFrame.from_dict(
        in_deg, orient="index", columns=["in_degree"]
    ).to_csv(os.path.join(output_dir, "in_degree.csv"))

    pd.DataFrame.from_dict(
        out_deg, orient="index", columns=["out_degree"]
    ).to_csv(os.path.join(output_dir, "out_degree.csv"))

    with open(os.path.join(output_dir, "transition_prob.json"), "w") as f:
        json.dump(transition_prob, f, indent=4)


# -------------------------------
# STEP 6: Visualization
# -------------------------------
def plot_sample_graph(G):
    fig, ax = plt.subplots(figsize=(9, 6))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")

    pos = nx.spring_layout(G, seed=42)

    edge_weights = [G[u][v]["weight"] for u, v in G.edges()]
    edge_widths = [1 + w for w in edge_weights]

    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=2600,
        node_color="#8b5cf6",
        edgecolors="#ffffff",
        linewidths=1.6,
        ax=ax,
    )

    nx.draw_networkx_labels(
        G,
        pos,
        font_size=12,
        font_weight="bold",
        font_color="white",
        ax=ax,
    )

    nx.draw_networkx_edges(
        G,
        pos,
        width=edge_widths,
        edge_color="#38bdf8",
        arrows=True,
        arrowsize=22,
        arrowstyle="-|>",
        connectionstyle="arc3,rad=0.08",
        ax=ax,
    )

    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels={(u, v): d["weight"] for (u, v, d) in G.edges(data=True)},
        font_color="#fbbf24",
        font_size=11,
        bbox=dict(
            facecolor="#1e293b",
            edgecolor="#334155",
            boxstyle="round,pad=0.25",
            alpha=0.95,
        ),
        ax=ax,
    )

    ax.set_title(
        "Sample Spending Graph",
        fontsize=18,
        fontweight="bold",
        color="white",
        pad=18,
    )

    ax.axis("off")
    plt.tight_layout()
    return fig


# -------------------------------
# MAIN RUNNER
# -------------------------------
def run_analysis():
    G = create_sample_graph()

    in_deg, out_deg = calculate_degree_metrics(G)
    bet = calculate_betweenness(G)
    transition_prob = calculate_transition_probabilities(G)

    print("\nIn-degree:", in_deg)
    print("Out-degree:", out_deg)

    print("\nBetweenness Centrality:", bet)

    print("\nTransition Probabilities:")
    for k, v in transition_prob.items():
        print(k, "->", v)

    save_results(in_deg, out_deg, transition_prob)

    fig = plot_sample_graph(G)
    plt.show()

    return {
        "graph": G,
        "in_degree": in_deg,
        "out_degree": out_deg,
        "betweenness": bet,
        "transition_probabilities": transition_prob,
        "figure": fig,
    }


if __name__ == "__main__":
    run_analysis()