
import json
import time
import requests

from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT = BASE_DIR / "data/raw/medlineplus.json"

TOPICS = {
    "Type 2 Diabetes": "diabetestype2",
    "Diabetes": "diabetes",
    "Hypertension": "highbloodpressure",
    "Chronic Kidney Disease": "chronickidneydisease",
    "Heart Failure": "heartfailure",
    "Atrial Fibrillation": "atrialfibrillation",
    "Obesity": "obesity",
    "Coronary Artery Disease": "coronaryarterydisease",
    "High Cholesterol": "cholesterol",
    "Metabolic Syndrome": "metabolicsyndrome",
    "Diabetic Kidney Disease": "diabetickidneyproblems",
    "Diabetic Neuropathy": "diabeticnerveproblems",
    "Diabetic Eye Disease": "diabeticeyeproblems",
    "Heart Attack": "heartattack",
    "Stroke": "stroke",
    "Prediabetes": "prediabetes",
    "Hypoglycemia": "lowbloodglucose",
    "Atherosclerosis": "atherosclerosis",
    "Sleep Apnea": "sleepapnea",
    "Peripheral Arterial Disease": "peripheralarterialdisease",
}


def download_topic(name, slug):
    url = f"https://medlineplus.gov/{slug}.html"

    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "CardioGraphAI-Educational/1.0"}
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    section = (
        soup.select_one("#topic-summary")
        or soup.select_one(".summary")
    )

    if not section:
        raise ValueError("Medical summary not found")

    text = section.get_text(separator=" ", strip=True)

    if len(text) < 100:
        raise ValueError("Insufficient medical content")

    return {
        "id": f"medlineplus_{slug}",
        "title": name,
        "source": "MedlinePlus",
        "url": response.url,
        "text": text
    }


def main():
    documents = []

    for name, slug in TOPICS.items():
        try:
            document = download_topic(name, slug)
            documents.append(document)
            print(f"[SUCCESS] {name}")
        except Exception as e:
            print(f"[FAILED] {name}: {e}")

        time.sleep(0.5)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(documents, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nDownloaded {len(documents)} medical documents")
    print(f"Saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
