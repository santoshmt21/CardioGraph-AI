
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

path = BASE_DIR / "data/raw/medlineplus.json"

documents = json.loads(
    path.read_text(encoding="utf-8")
)

topics = [
    "Type 2 Diabetes",
    "Diabetes",
    "Chronic Kidney Disease",
    "Diabetic Kidney Disease",
    "Hypertension"
]

keywords = [
    "kidney",
    "diabetes",
    "albumin",
    "egfr",
    "gfr",
    "urine",
    "blood pressure",
    "blood test"
]

for document in documents:

    if document["title"] not in topics:
        continue

    print("\n" + "=" * 70)
    print("TOPIC:", document["title"])
    print("SOURCE:", document["url"])
    print("=" * 70)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        document["text"]
    )

    for sentence in sentences:
        if any(
            keyword in sentence.lower()
            for keyword in keywords
        ):
            print("\n", sentence)
