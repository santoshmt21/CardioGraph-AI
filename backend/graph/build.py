
import json
import re
import networkx as nx

from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT = BASE_DIR / "data/processed/extracted_graph.json"
OUTPUT = BASE_DIR / "data/processed/knowledge_graph.json"

SYNONYMS = BASE_DIR / "graph/synonyms.json"

VALID_TYPES = {
    "PRESENTS_WITH": ({"Disease"}, {"Symptom"}),
    "RISK_FACTOR": (
        {"Disease"}, {"RiskFactor", "Disease"}
    ),
    "DIAGNOSED_BY": ({"Disease"}, {"Test"}),
    "MONITORED_BY": (
        {"Disease", "Complication"}, {"Test"}
    ),
    "HAS_COMPLICATION": (
        {"Disease"}, {"Disease", "Complication"}
    ),
    "TREATED_WITH": ({"Disease"}, {"Drug"}),
    "INTERACTS_WITH": ({"Drug"}, {"Drug"}),
    "CONTRAINDICATED_IN": (
        {"Drug"}, {"Disease", "Complication"}
    )
}


def slug(text):
    return re.sub(
        r"[^a-z0-9]+", "_", text.lower()
    ).strip("_")


def build_graph():
    data = json.loads(
        INPUT.read_text(encoding="utf-8")
    )

    synonyms = json.loads(
        SYNONYMS.read_text(encoding="utf-8")
    )

    aliases = {}

    for canonical, alternatives in synonyms.items():
        aliases[slug(canonical)] = slug(canonical)

        for alternative in alternatives:
            aliases[slug(alternative)] = slug(canonical)

    def canonical_id(node_id):
        return aliases.get(node_id, node_id)

    graph = nx.MultiDiGraph()

    for node in data["nodes"]:
        node_id = canonical_id(node["id"])

        if graph.has_node(node_id):
            continue

        graph.add_node(
            node_id,
            name=node["name"],
            type=node["type"]
        )

    seen = set()
    rejected = 0

    for edge in data["edges"]:
        source = canonical_id(edge["source_node"])
        target = canonical_id(edge["target_node"])
        relation = edge["relationship"]

        if source not in graph or target not in graph:
            rejected += 1
            continue

        if source == target:
            rejected += 1
            continue

        if relation in VALID_TYPES:
            source_types, target_types = VALID_TYPES[relation]

            if (
                graph.nodes[source]["type"] not in source_types
                or graph.nodes[target]["type"] not in target_types
            ):
                rejected += 1
                continue

        signature = (
            source,
            target,
            relation,
            edge["source_url"],
            edge["evidence"]
        )

        if signature in seen:
            continue

        seen.add(signature)

        graph.add_edge(
            source,
            target,
            relationship=relation,
            source_name=edge["source"],
            source_url=edge["source_url"],
            evidence=edge["evidence"],
            review_status="unreviewed"
        )

    graph.remove_nodes_from(list(nx.isolates(graph)))

    print("\n========== KNOWLEDGE GRAPH ==========")
    print(f"Total nodes: {graph.number_of_nodes()}")
    print(f"Total edges: {graph.number_of_edges()}")
    print(f"Rejected edges: {rejected}")

    print("\nNode distribution:")

    node_counts = Counter(
        data["type"]
        for _, data in graph.nodes(data=True)
    )

    for node_type, count in node_counts.items():
        print(f"{node_type}: {count}")

    print("\nRelationship distribution:")

    edge_counts = Counter(
        data["relationship"]
        for _, _, data in graph.edges(data=True)
    )

    for relationship, count in edge_counts.items():
        print(f"{relationship}: {count}")

    OUTPUT.write_text(
        json.dumps(
            nx.node_link_data(graph, edges="edges"),
            indent=2
        ),
        encoding="utf-8"
    )

    print(f"\nGraph saved to: {OUTPUT}")

    return graph


if __name__ == "__main__":
    build_graph()
