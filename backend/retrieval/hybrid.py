
from itertools import combinations

from retrieval.vector import VectorRetriever
from retrieval.graph_tools import GraphRetriever
from retrieval.entity_linker import EntityLinker
from retrieval.router import RetrievalRouter


class HybridRetriever:

    def __init__(self):

        self.vector = VectorRetriever()

        self.vector.load_index()

        self.graph = GraphRetriever(
            curated_only=True
        )

        self.linker = EntityLinker(
            self.graph.graph
        )

        self.router = RetrievalRouter()

    def get_relationship(self, question):

        question = question.lower()

        mapping = [

            ("symptom", "PRESENTS_WITH"),
            ("risk factor", "RISK_FACTOR"),
            ("complication", "HAS_COMPLICATION"),
            ("diagnos", "DIAGNOSED_BY"),
            ("monitor", "MONITORED_BY"),
            ("interact", "INTERACTS_WITH"),
            ("contraindicat", "CONTRAINDICATED_IN"),
            ("treat", "TREATED_WITH")
        ]

        for keyword, relationship in mapping:

            if keyword in question:
                return relationship

        return None

    def retrieve(
        self,
        question,
        mode="auto",
        top_k=5
    ):

        if mode not in {
            "auto", "vector", "graph", "hybrid"
        }:

            raise ValueError("Invalid retrieval mode")

        entities = self.linker.link(question)

        decision = self.router.route(
            question, entities
        )

        selected_mode = (
            decision["mode"]
            if mode == "auto"
            else mode
        )

        result = {

            "question": question,

            "mode": selected_mode,

            "routing_reason": (
                decision["reason"]
                if mode == "auto"
                else "Manually selected mode"
            ),

            "entities": entities,

            "vector_results": [],

            "graph_results": [],

            "paths": [],

            "shared_neighbors": [],

            "fallback_used": False
        }

        relationship = self.get_relationship(
            question
        )

        if selected_mode in ["graph", "hybrid"]:

            for entity in entities[:5]:

                result["graph_results"].extend(

                    self.graph.neighbors(

                        entity["id"],

                        relationship=relationship,

                        direction="outgoing",

                        limit=15
                    )
                )

            for first, second in combinations(
                entities[:5], 2
            ):

                for source, target in [
                    (first["id"], second["id"]),
                    (second["id"], first["id"])
                ]:

                    result["paths"].extend(

                        self.graph.find_paths(

                            source,
                            target,

                            max_hops=3,
                            max_paths=3
                        )
                    )

                result["shared_neighbors"].extend(

                    self.graph.shared_neighbors(

                        first["id"],
                        second["id"]
                    )
                )

        if selected_mode in ["vector", "hybrid"]:

            result["vector_results"] = (
                self.vector.search(
                    question,
                    top_k=top_k
                )
            )

        # Fallback for automatic routing only.
        # Explicit graph mode remains graph-only
        # for fair evaluation.

        if (

            mode == "auto"

            and selected_mode == "graph"

            and not result["graph_results"]

            and not result["paths"]

            and not result["shared_neighbors"]

        ):

            result["vector_results"] = (
                self.vector.search(
                    question,
                    top_k=top_k
                )
            )

            result["mode"] = "vector"

            result["fallback_used"] = True

        return result
