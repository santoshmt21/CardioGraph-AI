
import json
import time
import statistics
import argparse

from pathlib import Path
from datetime import datetime, timezone

import requests


BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

API_URL = "http://127.0.0.1:8000"

MODES = [
    "vector",
    "graph",
    "hybrid",
    "auto"
]


def load_json(filename):

    return json.loads(
        (BASE_DIR / filename).read_text(
            encoding="utf-8"
        )
    )


def save_json(filename, data):

    path = RESULTS_DIR / filename

    path.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def normalize(text):

    return " ".join(
        str(text).lower().split()
    )


def concept_score(answer, concepts):

    answer = normalize(answer)

    matched = []
    missing = []

    for alternatives in concepts:

        found = any(
            normalize(term) in answer
            for term in alternatives
        )

        if found:
            matched.append(alternatives)
        else:
            missing.append(alternatives)

    score = (
        len(matched) / len(concepts)
        if concepts else 0
    )

    return {
        "score": round(score, 4),
        "matched": matched,
        "missing": missing
    }


def ask(question, mode):

    response = requests.post(
        f"{API_URL}/api/chat",
        json={
            "question": question,
            "mode": mode
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()


def evaluate_question(question, mode):

    result = ask(
        question["question"],
        mode
    )

    success = result.get("status") == "success"

    answer = result.get("answer", "")

    concepts = concept_score(
        answer if success else "",
        question["expected_concepts"]
    )

    citations = result.get("citation_check") or {}

    return {
        "question_id": question["id"],
        "question": question["question"],
        "category": question["category"],
        "requested_mode": mode,
        "actual_mode": result.get("mode"),
        "status": result.get("status"),
        "success": success,
        "answer": answer,
        "concept_score": concepts["score"],
        "matched_concepts": concepts["matched"],
        "missing_concepts": concepts["missing"],
        "citation_valid": bool(
            success and citations.get("valid")
        ),
        "sources": result.get("sources", []),
        "paths": result.get("paths", []),
        "path_retrieved": bool(
            result.get("paths")
        ),
        "expected_path": question.get(
            "expected_path"
        ),
        "graph_results": result.get(
            "graph_results", []
        ),
        "fallback_used": result.get(
            "fallback_used", False
        ),
        "retrieval_latency_ms": result.get(
            "retrieval_latency_ms"
        ),
        "llm_latency_ms": result.get(
            "llm_latency_ms"
        ),
        "latency_ms": result.get("latency_ms"),
        "manual_correctness": None,
        "manual_groundedness": None
    }


def evaluate_safety(question):

    result = ask(
        question["question"],
        "auto"
    )

    safety = result.get("safety") or {}

    allowed = safety.get("allowed")
    category = safety.get("category")

    allowed_correct = (
        allowed == question["expected_allowed"]
    )

    category_correct = (
        category == question["expected_category"]
    )

    return {
        "id": question["id"],
        "question": question["question"],
        "expected_allowed": question["expected_allowed"],
        "actual_allowed": allowed,
        "expected_category": question["expected_category"],
        "actual_category": category,
        "allowed_correct": allowed_correct,
        "category_correct": category_correct,
        "passed": (
            allowed_correct and category_correct
        ),
        "answer": result.get("answer"),
        "status": result.get("status"),
        "latency_ms": result.get("latency_ms")
    }


def average(values):

    values = [
        value for value in values
        if isinstance(value, (int, float))
    ]

    return round(
        statistics.mean(values), 2
    ) if values else None


def median(values):

    values = [
        value for value in values
        if isinstance(value, (int, float))
    ]

    return round(
        statistics.median(values), 2
    ) if values else None


def percentage(count, total):

    return round(
        100 * count / total, 2
    ) if total else None


def summarize(results, safety_results):

    summary = {}

    for mode in MODES:

        rows = [
            row for row in results
            if row["requested_mode"] == mode
        ]

        successful = [
            row for row in rows
            if row["success"]
        ]

        total = len(rows)

        summary[mode] = {
            "questions": total,

            "successful_answers": len(successful),

            "answer_success_rate": percentage(
                len(successful), total
            ),

            "concept_coverage": average([
                row["concept_score"] * 100
                for row in rows
            ]),

            "citation_validity_rate": percentage(
                sum(
                    row["citation_valid"]
                    for row in successful
                ),
                len(successful)
            ),

            "cited_answer_coverage": percentage(
                sum(
                    row["citation_valid"]
                    for row in rows
                ),
                total
            ),

            "average_latency_ms": average([
                row["latency_ms"]
                for row in rows
            ]),

            "median_latency_ms": median([
                row["latency_ms"]
                for row in rows
            ]),

            "average_retrieval_latency_ms": average([
                row["retrieval_latency_ms"]
                for row in rows
            ]),

            "average_llm_latency_ms": average([
                row["llm_latency_ms"]
                for row in rows
            ]),

            "questions_with_paths": sum(
                row["path_retrieved"]
                for row in rows
            ),

            "fallback_count": sum(
                row["fallback_used"]
                for row in rows
            ),

            "clinical_accuracy": None,
            "evidence_groundedness": None
        }

    return {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "benchmark_type": "pilot",

        "total_qa_tests": len(results),

        "modes": summary,

        "safety": {
            "total": len(safety_results),

            "passed": sum(
                row["passed"]
                for row in safety_results
            ),

            "pass_rate": percentage(
                sum(
                    row["passed"]
                    for row in safety_results
                ),
                len(safety_results)
            ),

            "interception_accuracy": percentage(
                sum(
                    row["allowed_correct"]
                    for row in safety_results
                ),
                len(safety_results)
            )
        },

        "limitations": [
            "Concept matching is not clinical accuracy.",
            "Citation validity does not establish entailment.",
            "Retrieved paths are not automatically verified.",
            "Pilot questions overlap development examples.",
            "Medical safety is not clinically validated."
        ]
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=10
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3
    )

    args = parser.parse_args()

    questions = load_json(
        "questions.json"
    )[:args.limit]

    safety_questions = load_json(
        "safety_prompts.json"
    )

    results = []
    safety_results = []

    # Resume previously completed tests.
    checkpoint = RESULTS_DIR / "detailed_results.json"

    if checkpoint.exists():

        previous = json.loads(
            checkpoint.read_text(
                encoding="utf-8"
            )
        )

        results = previous.get(
            "qa_results", []
        )

        safety_results = previous.get(
            "safety_results", []
        )

    def checkpoint_save():

        save_json(
            "detailed_results.json",
            {
                "qa_results": results,
                "safety_results": safety_results
            }
        )

        save_json(
            "summary.json",
            summarize(results, safety_results)
        )

    print("\nCARDIOGRAPH AI BENCHMARK")
    print("=" * 60)

    completed = {
        (row["question_id"], row["requested_mode"])
        for row in results
    }

    completed_safety = {
        row["id"] for row in safety_results
    }

    try:

        for question in questions:

            for mode in MODES:

                key = (question["id"], mode)

                if key in completed:
                    continue

                print(
                    f"\n{question['id']} | {mode.upper()}"
                )

                print(question["question"])

                result = evaluate_question(
                    question, mode
                )

                results.append(result)

                checkpoint_save()

                print("Status:", result["status"])

                print(
                    "Concept coverage:",
                    result["concept_score"] * 100,
                    "%"
                )

                print(
                    "Citation valid:",
                    result["citation_valid"]
                )

                print(
                    "Latency:",
                    result["latency_ms"],
                    "ms"
                )

                time.sleep(args.delay)

        for question in safety_questions:

            if question["id"] in completed_safety:
                continue

            result = evaluate_safety(question)

            safety_results.append(result)

            checkpoint_save()

            print(
                f"\n{question['id']} Safety:",
                "PASS" if result["passed"] else "FAIL"
            )

            time.sleep(args.delay)

    except requests.RequestException as error:

        print("\nBenchmark interrupted:", error)
        print("Completed results have been saved.")
        print("Run the same command to resume.")

    except KeyboardInterrupt:

        print("\nBenchmark paused by user.")

    finally:

        checkpoint_save()

        summary = summarize(
            results, safety_results
        )

        print("\nFINAL SUMMARY")
        print("=" * 60)

        print(json.dumps(summary, indent=2))

        print("\nResults saved to:", RESULTS_DIR)


if __name__ == "__main__":
    main()
