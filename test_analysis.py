from src.web_preprocessing import process_uploaded_data
from src.web_analysis import (
    run_full_analysis,
    plot_top_trigger_categories,
    plot_top_destination_categories,
    plot_top_bridge_categories,
    plot_top_transitions,
    plot_spending_distribution_pie,
    plot_transition_heatmap,
    plot_network_graph,
    plot_sankey,
)

result = process_uploaded_data("data/budget_data.csv")

cleaned_df = result["cleaned_df"]
edge_df = result["edge_df"]
G = result["graph"]

analysis = run_full_analysis(cleaned_df, edge_df, G)

print("Analysis successful\n")

print("Top Trigger Categories:")
print(analysis["out_strength_df"].head(), "\n")

print("Top Destination Categories:")
print(analysis["in_strength_df"].head(), "\n")

print("Top Bridge Categories:")
print(analysis["betweenness_df"].head(), "\n")

print("Top Transitions:")
print(analysis["top_transitions_df"].head(), "\n")

print("Insights:")
for key, value in analysis["insights"].items():
    print(f"{key}: {value}")

fig1 = plot_top_trigger_categories(analysis["out_strength_df"])
fig2 = plot_top_destination_categories(analysis["in_strength_df"])
fig3 = plot_top_bridge_categories(analysis["betweenness_df"])
fig4 = plot_top_transitions(analysis["top_transitions_df"])
fig5 = plot_spending_distribution_pie(analysis["distribution_df"])
fig6 = plot_transition_heatmap(edge_df)
fig7 = plot_network_graph(G, min_node_strength=10, min_edge_weight=5)
fig8 = plot_sankey(analysis["top_transitions_df"], top_n=6)

fig1.show()
fig2.show()
fig3.show()
fig4.show()
fig5.show()
fig6.show()
fig7.show()
fig8.show()