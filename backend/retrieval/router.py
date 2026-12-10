
import re


class RetrievalRouter:

    RELATIONSHIP_KEYWORDS = [

        "relationship",
        "related",
        "connection",
        "associated",
        "risk factor",
        "complication",
        "interact",
        "interaction",
        "contraindication",
        "contraindicated",
        "symptoms",
        "diagnosed",
        "diagnostic",
        "monitored",
        "shared",
        "common"
    ]

    COMPLEX_KEYWORDS = [

        "how",
        "why",
        "compare",
        "difference",
        "affect",
        "cause",
        "mechanism",
        "explain"
    ]

    def route(self, question, entities):

        question = question.lower()

        has_relationship = any(
            word in question
            for word in self.RELATIONSHIP_KEYWORDS
        )

        is_complex = any(
            re.search(
                r"\b" + re.escape(word) + r"\b",
                question
            )
            for word in self.COMPLEX_KEYWORDS
        )

        if not entities:

            return {
                "mode": "vector",
                "reason": "No known graph entities"
            }

        if len(entities) >= 2 or is_complex:

            return {
                "mode": "hybrid",
                "reason": "Multi-entity or complex question"
            }

        if has_relationship:

            return {
                "mode": "graph",
                "reason": "Structured relationship question"
            }

        return {
            "mode": "vector",
            "reason": "General informational question"
        }
