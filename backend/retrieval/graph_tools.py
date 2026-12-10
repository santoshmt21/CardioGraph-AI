
import json
import networkx as nx

from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parents[1]

GRAPH_PATH = BASE_DIR / "data/processed/knowledge_graph.json"


class GraphRetriever:

    def __init__(self, curated_only=True):

        data = json.loads(
            GRAPH_PATH.read_text(encoding="utf-8")
        )

        self.graph = nx.node_link_graph(
            data,
            edges="edges"
        )

        self.curated_only = curated_only

        if curated_only:

            self.search_graph = nx.MultiDiGraph()

            self.search_graph.add_nodes_from(
                self.graph.nodes(data=True)
            )

            for u, v, key, edge in self.graph.edges(
                keys=True,
                data=True
            ):

                if edge.get("review_status") in {
                    "source_curated",
                    "clinically_reviewed"
                } and edge.get("source_url") and edge.get("evidence"):

                    self.search_graph.add_edge(
                        u, v, key=key, **edge
                    )

        else:

            self.search_graph = self.graph

    def format_edge(self, source, target, edge):

        return {

            "source_id": source,

            "source_entity": self.graph.nodes[source].get(
                "name", source
            ),

            "target_id": target,

            "target_entity": self.graph.nodes[target].get(
                "name", target
            ),

            "relationship": edge.get(
                "relationship", "UNKNOWN"
            ),

            "source_name": edge.get(
                "source_name", "Unknown"
            ),

            "source_url": edge.get("source_url"),

            "evidence": edge.get("evidence"),

            "review_status": edge.get(
                "review_status", "unreviewed"
            )
        }

    def neighbors(
        self,
        entity_id,
        relationship=None,
        direction="outgoing",
        limit=20
    ):

        if entity_id not in self.search_graph:
            return []

        edges = []

        if direction in ["outgoing", "both"]:

            edges.extend(
                self.search_graph.out_edges(
                    entity_id, data=True
                )
            )

        if direction in ["incoming", "both"]:

            edges.extend(
                self.search_graph.in_edges(
                    entity_id, data=True
                )
            )

        results = []

        for source, target, edge in edges:

            if relationship and (
                edge.get("relationship") != relationship
            ):
                continue

            results.append(
                self.format_edge(source, target, edge)
            )

        return results[:limit]

    def shared_neighbors(self, first, second):

        if (
            first not in self.search_graph
            or second not in self.search_graph
        ):
            return []

        first_neighbors = set(
            self.search_graph.successors(first)
        )

        second_neighbors = set(
            self.search_graph.successors(second)
        )

        common = first_neighbors & second_neighbors

        return [

            {
                "id": node,
                "name": self.graph.nodes[node].get(
                    "name", node
                ),
                "type": self.graph.nodes[node].get(
                    "type", "Unknown"
                ),
                "first_evidence": [
                    self.format_edge(first, node, edge)
                    for edge in self.search_graph[
                        first
                    ][node].values()
                ],
                "second_evidence": [
                    self.format_edge(second, node, edge)
                    for edge in self.search_graph[
                        second
                    ][node].values()
                ]
            }

            for node in sorted(common)
        ]

    def find_paths(
        self,
        source,
        target,
        max_hops=3,
        max_paths=5
    ):

        if (
            source not in self.search_graph
            or target not in self.search_graph
            or source == target
        ):
            return []

        simple_graph = nx.DiGraph(self.search_graph)

        results = []

        try:

            paths = nx.shortest_simple_paths(
                simple_graph,
                source,
                target
            )

            for path in paths:

                if len(path) - 1 > max_hops:
                    break

                steps = []

                for first, second in zip(
                    path, path[1:]
                ):

                    edges = self.search_graph.get_edge_data(
                        first, second
                    )

                    steps.append([

                        self.format_edge(
                            first, second, edge
                        )

                        for edge in edges.values()
                    ])

                results.append({

                    "path": path,

                    "names": [
                        self.graph.nodes[node].get(
                            "name", node
                        )
                        for node in path
                    ],

                    "hops": len(path) - 1,

                    "steps": steps
                })

                if len(results) >= max_paths:
                    break

        except (nx.NetworkXNoPath, nx.NodeNotFound):

            return []

        return results

    def filter_by_type(
        self,
        entity_id,
        node_type,
        direction="outgoing"
    ):

        results = []

        for edge in self.neighbors(
            entity_id,
            direction=direction,
            limit=1000
        ):

            other = (
                edge["target_id"]
                if edge["source_id"] == entity_id
                else edge["source_id"]
            )

            if self.graph.nodes[other].get(
                "type"
            ) == node_type:

                results.append(edge)

        return results

    def get_statistics(self):

        return {

            "total_nodes": self.graph.number_of_nodes(),

            "total_edges": self.graph.number_of_edges(),

            "retrievable_edges": (
                self.search_graph.number_of_edges()
            ),

            "node_types": dict(Counter(

                data.get("type", "Unknown")

                for _, data in self.graph.nodes(
                    data=True
                )
            )),

            "relationships": dict(Counter(

                data.get("relationship", "Unknown")

                for _, _, data in self.graph.edges(
                    data=True
                )
            ))
        }
