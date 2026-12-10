import json
import networkx as nx

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

path = BASE_DIR / "data/processed/knowledge_graph.json"

data = json.loads(path.read_text(encoding="utf-8"))

graph = nx.node_link_graph(data, edges="edges")

print("Graph loaded successfully!")
print("Nodes:", graph.number_of_nodes())
print("Edges:", graph.number_of_edges())

entity = "type_2_diabetes"

if entity in graph:
    print("\nRelationships of Type 2 Diabetes:\n")

    for source, target, edge in graph.out_edges(
        entity, data=True
    ):
        source_name = graph.nodes[source].get("name", source)
        target_name = graph.nodes[target].get("name", target)

        relationship = edge.get("relationship", "UNKNOWN")

        print(
            f"{source_name} "
            f"--{relationship}--> "
            f"{target_name}"
        )

        print("Source:", edge.get("source_name", "Not available"))
        print("Source URL:", edge.get("source_url", "Not available"))
        print("Evidence:", edge.get("evidence", "Not available"))
        print()

else:
    print("Type 2 Diabetes node not found")

print("\nMulti-hop path test:")

try:
    path = nx.shortest_path(
        graph,
        source="type_2_diabetes",
        target="egfr_blood_test"
    )

    print(
        " -> ".join(
            graph.nodes[node].get("name", node)
            for node in path
        )
    )

    print("\nMulti-hop path found successfully!")

except (nx.NetworkXNoPath, nx.NodeNotFound):
    print("No supported directed path found.")
