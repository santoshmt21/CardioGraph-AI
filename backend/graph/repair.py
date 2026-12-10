
import json
import re
import networkx as nx

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

GRAPH_PATH = BASE_DIR / "data/processed/knowledge_graph.json"
SOURCE_PATH = BASE_DIR / "data/raw/medlineplus.json"
BACKUP_PATH = BASE_DIR / "data/processed/knowledge_graph_backup.json"

data = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))

graph = nx.node_link_graph(data, edges="edges")

documents = json.loads(
    SOURCE_PATH.read_text(encoding="utf-8")
)

documents = {
    doc["title"]: doc for doc in documents
}

if not BACKUP_PATH.exists():
    BACKUP_PATH.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def add_node(node_id, name, node_type):

    graph.add_node(
        node_id,
        name=name,
        type=node_type
    )


def add_verified_edge(
    source,
    target,
    relationship,
    document_title,
    evidence
):

    document = documents[document_title]

    text = normalize(document["text"])
    evidence = normalize(evidence)

    if evidence.lower() not in text.lower():

        print("[SKIPPED] Evidence not found:", evidence)
        return

    if source not in graph or target not in graph:
        print("[SKIPPED] Missing endpoint")
        return

    key = f"curated_{relationship}"

    graph.add_edge(
        source,
        target,
        key=key,
        relationship=relationship,
        source_name=document["source"],
        source_url=document["url"],
        evidence=evidence,
        review_status="source_curated"
    )

    print(
        f"[CURATED] {source} "
        f"--{relationship}--> {target}"
    )


def remove_relationship(source, target, relationship):

    edges = graph.get_edge_data(
        source, target, default={}
    )

    for key, edge in list(edges.items()):

        if edge.get("relationship") == relationship:

            graph.remove_edge(source, target, key)

            print(
                f"[REMOVED] {source} "
                f"--{relationship}--> {target}"
            )


# ====================================
# 1. Correct node classifications
# ====================================

add_node("hypertension", "Hypertension", "Disease")
add_node("prediabetes", "Prediabetes", "Disease")

add_node(
    "type_2_diabetes",
    "Type 2 Diabetes",
    "Disease"
)

add_node(
    "diabetic_kidney_disease",
    "Diabetic Kidney Disease",
    "Disease"
)

add_node(
    "chronic_kidney_disease",
    "Chronic Kidney Disease",
    "Disease"
)

add_node(
    "egfr_blood_test",
    "eGFR Blood Test",
    "Test"
)

add_node("hba1c", "HbA1c Test", "Test")
add_node("obesity", "Obesity", "Disease")
add_node("heart_failure", "Heart Failure", "Disease")
add_node("stroke", "Stroke", "Disease")

add_node(
    "myocardial_infarction",
    "Heart Attack",
    "Disease"
)

add_node(
    "kidney_failure",
    "Kidney Failure",
    "Complication"
)


# ====================================
# 2. Remove unsupported relationships
# ====================================

remove_relationship(
    "type_2_diabetes",
    "cardiovascular_disease",
    "RISK_FACTOR"
)

remove_relationship(
    "type_2_diabetes",
    "multiple_cardiovascular_risk_factors",
    "RISK_FACTOR"
)

remove_relationship(
    "diabetes",
    "simvastatin",
    "TREATED_WITH"
)

remove_relationship(
    "diabetes",
    "diabetic_neuropathy",
    "RISK_FACTOR"
)


# ====================================
# 3. Diabetes and kidney disease
# ====================================

add_verified_edge(
    "type_2_diabetes",
    "diabetic_kidney_disease",
    "HAS_COMPLICATION",
    "Diabetic Kidney Disease",
    "Kidney damage from diabetes is called "
    "diabetic kidney disease, or diabetic nephropathy."
)

add_verified_edge(
    "diabetic_kidney_disease",
    "egfr_blood_test",
    "DIAGNOSED_BY",
    "Diabetic Kidney Disease",
    "An estimated glomerular filtration rate "
    "(eGFR) blood test"
)

add_verified_edge(
    "diabetic_kidney_disease",
    "egfr_blood_test",
    "MONITORED_BY",
    "Diabetic Kidney Disease",
    "You should get these tests every year if "
    "you have type 2 diabetes or have had "
    "type 1 diabetes for 5 years or longer."
)

add_verified_edge(
    "chronic_kidney_disease",
    "diabetes",
    "RISK_FACTOR",
    "Chronic Kidney Disease",
    "Diabetes and high blood pressure are "
    "the most common causes of CKD."
)

add_verified_edge(
    "chronic_kidney_disease",
    "hypertension",
    "RISK_FACTOR",
    "Chronic Kidney Disease",
    "Diabetes and high blood pressure are "
    "the most common causes of CKD."
)


# ====================================
# 4. Diabetes diagnostic relationships
# ====================================

add_verified_edge(
    "type_2_diabetes",
    "hba1c",
    "DIAGNOSED_BY",
    "Type 2 Diabetes",
    "A1C test , which measures your average "
    "blood glucose level over the past 3 months."
)

add_verified_edge(
    "type_2_diabetes",
    "obesity",
    "RISK_FACTOR",
    "Type 2 Diabetes",
    "Type 2 diabetes may be caused by a "
    "combination of factors: Being overweight "
    "or having obesity"
)


# ====================================
# 5. Diabetes symptoms
# ====================================

symptoms = [
    ("increased_thirst", "Increased thirst"),
    ("increased_urination", "Increased urination"),
    ("increased_hunger", "Increased hunger"),
    ("fatigue", "Fatigue"),
    ("blurred_vision", "Blurred vision"),
    ("unexplained_weight_loss", "Unexplained weight loss")
]

symptom_evidence = (
    "The symptoms can include: Increased thirst "
    "and urination Increased hunger Feeling tired "
    "Blurred vision Numbness or tingling in the "
    "feet or hands Sores that do not heal "
    "Unexplained weight loss"
)

for node_id, name in symptoms:

    add_node(node_id, name, "Symptom")

    add_verified_edge(
        "type_2_diabetes",
        node_id,
        "PRESENTS_WITH",
        "Type 2 Diabetes",
        symptom_evidence
    )


# ====================================
# 6. Hypertension complications
# ====================================

hypertension_evidence = (
    "When your blood pressure stays high over time, "
    "it causes the heart to pump harder and work "
    "overtime, possibly leading to serious health "
    "problems such as heart attack , stroke , "
    "heart failure , and kidney failure ."
)

for target in [
    "heart_failure",
    "stroke",
    "myocardial_infarction",
    "kidney_failure"
]:

    add_verified_edge(
        "hypertension",
        target,
        "HAS_COMPLICATION",
        "Hypertension",
        hypertension_evidence
    )


# ====================================
# 7. Save repaired graph
# ====================================

graph.remove_nodes_from(list(nx.isolates(graph)))

output = nx.node_link_data(
    graph,
    edges="edges"
)

GRAPH_PATH.write_text(
    json.dumps(output, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\n========== REPAIRED GRAPH ==========")

print("Nodes:", graph.number_of_nodes())
print("Edges:", graph.number_of_edges())

curated_count = sum(
    edge.get("review_status") == "source_curated"
    for _, _, edge in graph.edges(data=True)
)

print("Source-curated edges:", curated_count)

print("\nMulti-hop test:")

try:

    path = nx.shortest_path(
        graph,
        source="type_2_diabetes",
        target="egfr_blood_test"
    )

    print(" -> ".join(
        graph.nodes[node]["name"]
        for node in path
    ))

except (nx.NetworkXNoPath, nx.NodeNotFound):

    print("No supported path found")
