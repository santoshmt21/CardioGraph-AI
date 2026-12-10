
# CardioGraph AI — Data Sources

## MedlinePlus

Provider: U.S. National Library of Medicine (NLM)

Website: [https://medlineplus.gov/](https://medlineplus.gov/)

Used for:

- Medical conditions
- Symptoms
- Risk factors
- Complications
- Diagnostic and monitoring tests

### Attribution

Source: MedlinePlus, National Library of Medicine.

### Licensing

MedlinePlus health-topic summaries and medical-test information are public-domain materials under its published reuse policy.

Third-party copyrighted content is subject to separate restrictions.

Official policy:  
[https://medlineplus.gov/about/using/usingcontent/](https://medlineplus.gov/about/using/usingcontent/)

## openFDA

Provider: U.S. Food and Drug Administration (FDA)

Website: [https://open.fda.gov/apis/drug/label/](https://open.fda.gov/apis/drug/label/)

Used for:

- Drug indications
- Contraindications
- Drug interactions
- Warnings

### Attribution

Data provided by the U.S. Food and Drug Administration ([https://open.fda.gov](https://open.fda.gov)).

### Licensing

openFDA data is generally available under CC0 1.0 unless otherwise specified. Third-party copyright restrictions may apply.

Official policies:

- [https://open.fda.gov/license/](https://open.fda.gov/license/)
- [https://open.fda.gov/terms/](https://open.fda.gov/terms/)

## Data Processing

Medical relationships are extracted using structured LLM outputs and stored in NetworkX.

Each relationship contains:

- Source name
- Source URL
- Supporting evidence
- Review status

Vector embeddings are generated using all-MiniLM-L6-v2 with ONNX Runtime and indexed using FAISS.

## Redistribution

Source-data rights are separate from the application's source-code rights. Public redistribution requires verification of the specific ingested content and derived artifacts.

## Limitations

Automatically extracted relationships may contain errors, missing context or incomplete information.

CardioGraph AI is an educational research prototype and is not intended for clinical diagnosis, prescribing or emergency triage.

Neither NLM nor FDA endorses this application.
