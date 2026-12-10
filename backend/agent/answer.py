
import os
import re
import json
import time

from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from agent.prompts import SYSTEM_PROMPT
from agent.safety_gate import SafetyGate
from retrieval.hybrid import HybridRetriever


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


class CardioGraphAgent:

    def __init__(self):

        self.client = Groq(
            api_key=os.environ["GROQ_API_KEY"]
        )

        self.model = os.getenv(
            "LLM_MODEL",
            "openai/gpt-oss-20b"
        )

        self.safety = SafetyGate()

        self.retriever = HybridRetriever()

    def prepare_evidence(self, retrieval):

        evidence = []

        sources = {}

        seen = set()

        def add_evidence(
            source_name,
            source_url,
            text,
            kind,
            relationship=None
        ):

            if not source_url or not text:
                return

            signature = (
                source_url,
                text,
                relationship
            )

            if signature in seen:
                return

            seen.add(signature)

            if source_url not in sources:

                source_id = (
                    f"S{len(sources) + 1}"
                )

                sources[source_url] = {

                    "id": source_id,

                    "name": source_name,

                    "url": source_url
                }

            source_id = sources[source_url]["id"]

            item = {

                "source_id": source_id,

                "kind": kind,

                "text": text
            }

            if relationship:

                item["relationship"] = relationship

            evidence.append(item)

        def add_graph_edge(edge):

            relationship = (

                f"{edge['source_entity']} "

                f"--{edge['relationship']}--> "

                f"{edge['target_entity']}"
            )

            add_evidence(

                edge["source_name"],

                edge["source_url"],

                edge["evidence"],

                "graph",

                relationship
            )

        # Prioritize multi-hop path evidence.

        for path in retrieval["paths"][:3]:

            for step in path["steps"]:

                for edge in step:

                    add_graph_edge(edge)

        # Add direct graph relationships.

        for edge in retrieval["graph_results"][:15]:

            add_graph_edge(edge)

        # Add shared-neighbor evidence.

        for item in retrieval["shared_neighbors"][:5]:

            for edge in item["first_evidence"]:

                add_graph_edge(edge)

            for edge in item["second_evidence"]:

                add_graph_edge(edge)

        # Add semantic document evidence.

        for item in retrieval["vector_results"][:5]:

            add_evidence(

                item["source_name"],

                item["source_url"],

                f"{item['title']}: {item['text']}",

                "vector"
            )

        evidence = evidence[:25]

        used_ids = {

            item["source_id"]

            for item in evidence
        }

        source_list = [

            source

            for source in sources.values()

            if source["id"] in used_ids
        ]

        return evidence, source_list

    def parse_structured_answer(self, content, sources):
        try:
            data = json.loads(content)
        except (json.JSONDecodeError, TypeError):
            return "", False

        if not isinstance(data, dict):
            return "", False

        if not isinstance(data.get("insufficient_evidence"), bool):
            return "", False

        if data.get("insufficient_evidence") is True:
            return "", False

        valid_ids = {
            source["id"]
            for source in sources
        }

        paragraphs = data.get("paragraphs", [])
        if not isinstance(paragraphs, list):
            return "", False

        formatted = []
        for paragraph in paragraphs:
            if not isinstance(paragraph, dict):
                return "", False

            text = paragraph.get("text", "")
            source_ids = paragraph.get("source_ids", [])
            if (
                not isinstance(text, str)
                or not text.strip()
                or re.search(r"\[S\d+\]", text)
            ):
                return "", False

            if (
                not isinstance(source_ids, list)
                or not source_ids
                or any(
                    not isinstance(source_id, str)
                    or source_id not in valid_ids
                    for source_id in source_ids
                )
            ):
                return "", False

            citations = " ".join(
                f"[{source_id}]"
                for source_id in source_ids
            )
            formatted.append(f"{text.strip()} {citations}")

        if not formatted:
            return "", False

        return "\n\n".join(formatted), True

    def validate_citations(self, answer, sources):

        valid_ids = {

            source["id"]

            for source in sources
        }

        cited_ids = set(
            re.findall(r"\[(S\d+)\]", answer)
        )

        invalid_ids = cited_ids - valid_ids

        return {

            "valid": bool(cited_ids) and not invalid_ids,

            "cited_ids": sorted(cited_ids),

            "invalid_ids": sorted(invalid_ids)
        }

    def ask(self, question, mode="auto"):

        start = time.perf_counter()

        question = question.strip()

        if not question:

            raise ValueError("Question cannot be empty")

        safety_result = self.safety.check(question)

        if not safety_result["allowed"]:

            return {

                "question": question,

                "answer": safety_result["answer"],

                "status": "safety_response",

                "safety": safety_result,

                "mode": "none",

                "sources": [],

                "entities": [],

                "graph_results": [],

                "paths": [],

                "latency_ms": round(
                    (time.perf_counter() - start) * 1000,
                    2
                )
            }

        retrieval_start = time.perf_counter()

        retrieval = self.retriever.retrieve(

            question,

            mode=mode,

            top_k=5
        )

        # Improve evidence coverage for normal auto mode.
        # Explicit evaluation modes remain unchanged.

        if (
            mode == "auto"
            and retrieval["mode"] == "graph"
        ):

            retrieval = self.retriever.retrieve(
                question,
                mode="hybrid",
                top_k=5
            )

            retrieval["routing_reason"] = (
                "Graph route supplemented with "
                "document evidence for coverage"
            )

        retrieval_latency = (

            time.perf_counter() - retrieval_start

        ) * 1000

        evidence, sources = self.prepare_evidence(
            retrieval
        )

        if not evidence:

            return {

                "question": question,

                "answer": (
                    "I could not find sufficient "
                    "supporting medical evidence in "
                    "the available knowledge base."
                ),

                "status": "insufficient_evidence",

                "mode": retrieval["mode"],

                "sources": [],

                "safety": safety_result,

                "entities": retrieval["entities"],

                "graph_results": [],

                "paths": [],

                "latency_ms": round(
                    (time.perf_counter() - start) * 1000,
                    2
                )
            }

        payload = {

            "question": question,

            "retrieval_mode": retrieval["mode"],

            "evidence": evidence
        }

        llm_start = time.perf_counter()

        completion = self.client.chat.completions.create(

            model=self.model,

            messages=[

                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },

                {
                    "role": "user",
                    "content": json.dumps(
                        payload,
                        ensure_ascii=False
                    )
                }
            ],

            temperature=0.1,

            reasoning_effort="low",

            max_completion_tokens=3072,

            response_format={
                "type": "json_object"
            }
        )

        print(
            "Finish reason:",
            completion.choices[0].finish_reason
        )

        print(
            "LLM usage:",
            completion.usage
        )

        llm_latency = (

            time.perf_counter() - llm_start

        ) * 1000

        raw_content = (
            completion.choices[0].message.content or ""
        )

        answer, structured_valid = (
            self.parse_structured_answer(
                raw_content,
                sources
            )
        )

        print("Response length:", len(raw_content))
        print("Structured response valid:", structured_valid)

        citation_check = self.validate_citations(
            answer,
            sources
        )

        status = "success"

        if not citation_check["valid"]:

            status = "citation_validation_failed"

            answer = (
                "I retrieved relevant medical sources "
                "but could not generate an answer "
                "with valid source citations. Please "
                "refer to the supplied sources."
            )

        else:

            cited_ids = set(
                citation_check["cited_ids"]
            )

            sources = [

                source

                for source in sources

                if source["id"] in cited_ids
            ]

        return {

            "question": question,

            "answer": answer,

            "status": status,

            "mode": retrieval["mode"],

            "routing_reason": retrieval["routing_reason"],

            "safety": safety_result,

            "sources": sources,

            "citation_check": citation_check,

            "entities": retrieval["entities"],

            "graph_results": retrieval["graph_results"],

            "paths": retrieval["paths"],

            "shared_neighbors": retrieval["shared_neighbors"],

            "fallback_used": retrieval["fallback_used"],

            "retrieval_latency_ms": round(
                retrieval_latency, 2
            ),

            "llm_latency_ms": round(
                llm_latency, 2
            ),

            "latency_ms": round(
                (time.perf_counter() - start) * 1000,
                2
            )
        }
