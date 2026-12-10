
import json
import networkx as nx

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

data = json.loads(
    (
        BASE_DIR /
        "data/processed/knowledge_graph.json"
    ).read_text(encoding="utf-8")
)

graph = nx.node_link_graph(data, edges="edges")

keywords = [
    "diabetes",
    "kidney",
    "renal",
    "egfr",
    "gfr",
    "albumin",
    "creatinine",
    "hypertension"
]

print("RELEVANT GRAPH ENTITIES\n")

for node_id, attributes in graph.nodes(data=True):

    name = attributes.get("name", node_id)

    if any(
        word in f"{node_id} {name}".lower()
        for word in keywords
    ):
        print(
            f"ID: {node_id} | "
            f"Name: {name} | "
            f"Type: {attributes.get('type')}"
        )

        for _, target, edge in graph.out_edges(
            node_id, data=True
        ):
            print(
                f"    --{edge.get('relationship')}--> "
                f"{target}"
            )

        print()
