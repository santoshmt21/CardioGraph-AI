
import json
import re
import networkx as nx

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

GRAPH_PATH = BASE_DIR / "data/processed/knowledge_graph.json"
SYNONYMS_PATH = BASE_DIR / "graph/synonyms.json"


def normalize(text):

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        text.lower()
    ).strip()


class EntityLinker:

    def __init__(self, graph=None):

        if graph is None:

            data = json.loads(
                GRAPH_PATH.read_text(encoding="utf-8")
            )

            graph = nx.node_link_graph(
                data,
                edges="edges"
            )

        self.graph = graph

        self.aliases = {}

        for node_id, attributes in graph.nodes(data=True):

            self.aliases[normalize(node_id)] = node_id

            name = attributes.get("name", node_id)

            self.aliases[normalize(name)] = node_id

        if SYNONYMS_PATH.exists():

            synonyms = json.loads(
                SYNONYMS_PATH.read_text(encoding="utf-8")
            )

            for canonical, alternatives in synonyms.items():

                node_id = self.aliases.get(
                    normalize(canonical)
                )

                if node_id:

                    for alias in alternatives:

                        self.aliases[
                            normalize(alias)
                        ] = node_id

        custom_aliases = {

            "t2dm": "type_2_diabetes",
            "t2d": "type_2_diabetes",
            "ckd": "chronic_kidney_disease",
            "dkd": "diabetic_kidney_disease",
            "diabetic nephropathy": "diabetic_kidney_disease",
            "htn": "hypertension",
            "high blood pressure": "hypertension",
            "egfr": "egfr_blood_test",
            "gfr": "egfr_blood_test",
            "a1c": "hba1c",
            "hba1c": "hba1c",
            "hemoglobin a1c": "hba1c",
            "afib": "atrial_fibrillation",
            "cad": "coronary_artery_disease"
        }

        for alias, node_id in custom_aliases.items():

            if node_id in graph:

                self.aliases[
                    normalize(alias)
                ] = node_id

    def link(self, question):

        question = normalize(question)

        results = []
        found = set()
        occupied = []

        aliases = sorted(
            self.aliases,
            key=len,
            reverse=True
        )

        for alias in aliases:

            if not alias:
                continue

            pattern = (
                r"\b" + re.escape(alias) + r"\b"
            )

            for match in re.finditer(pattern, question):

                start, end = match.span()

                if any(
                    start < b and end > a
                    for a, b in occupied
                ):
                    continue

                node_id = self.aliases[alias]

                if node_id in found:
                    continue

                found.add(node_id)
                occupied.append((start, end))

                results.append({
                    "id": node_id,
                    "name": self.graph.nodes[node_id].get(
                        "name", node_id
                    ),
                    "type": self.graph.nodes[node_id].get(
                        "type", "Unknown"
                    ),
                    "matched_text": alias,
                    "position": start
                })

        return sorted(
            results,
            key=lambda item: item["position"]
        )


if __name__ == "__main__":

    linker = EntityLinker()

    questions = [

        "What are the symptoms of T2DM?",

        "How are diabetes and CKD related?",

        "What is the relationship between "
        "high blood pressure and heart failure?",

        "How is eGFR used in diabetic nephropathy?",

        "Can metformin interact with warfarin?"
    ]

    for question in questions:

        print("\nQuestion:", question)

        for entity in linker.link(question):

            print(entity)
