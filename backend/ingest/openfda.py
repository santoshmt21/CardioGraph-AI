
import json
import time
import requests

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT = BASE_DIR / "data/raw/openfda.json"

API_URL = "https://api.fda.gov/drug/label.json"

DRUGS = [
    "metformin",
    "empagliflozin",
    "dapagliflozin",
    "canagliflozin",
    "semaglutide",
    "liraglutide",
    "dulaglutide",
    "sitagliptin",
    "glipizide",
    "glimepiride",
    "pioglitazone",
    "insulin glargine",
    "lisinopril",
    "enalapril",
    "ramipril",
    "losartan",
    "valsartan",
    "telmisartan",
    "amlodipine",
    "nifedipine",
    "hydrochlorothiazide",
    "chlorthalidone",
    "furosemide",
    "torsemide",
    "spironolactone",
    "eplerenone",
    "finerenone",
    "metoprolol",
    "carvedilol",
    "bisoprolol",
    "atenolol",
    "atorvastatin",
    "rosuvastatin",
    "simvastatin",
    "ezetimibe",
    "apixaban",
    "rivaroxaban",
    "warfarin",
    "clopidogrel",
    "digoxin"
]

FIELDS = [
    "indications_and_usage",
    "contraindications",
    "drug_interactions",
    "warnings_and_precautions"
]


def download_drug(drug):
    response = requests.get(
        API_URL,
        params={
            "search": f'openfda.generic_name:"{drug}"',
            "limit": 1
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()["results"][0]

    sections = {}

    for field in FIELDS:
        values = result.get(field, [])

        if values:
            sections[field] = "\n".join(values)

    text = "\n\n".join(
        f"{key.upper()}:\n{value}"
        for key, value in sections.items()
    )

    if not text:
        raise ValueError("No usable label sections")

    set_id = result.get("set_id", "")

    source_url = (
        "https://dailymed.nlm.nih.gov/dailymed/"
        f"drugInfo.cfm?setid={set_id}"
        if set_id else response.url
    )

    return {
        "id": f"openfda_{drug.replace(' ', '_')}",
        "title": drug,
        "source": "openFDA",
        "url": source_url,
        "text": text,
        "label_id": result.get("id"),
        "effective_time": result.get("effective_time")
    }


def main():
    documents = []

    for drug in DRUGS:
        try:
            document = download_drug(drug)
            documents.append(document)
            print(f"[SUCCESS] {drug}")

        except Exception as e:
            print(f"[FAILED] {drug}: {e}")

        time.sleep(0.3)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(documents, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nDownloaded {len(documents)} drug labels")
    print(f"Saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
