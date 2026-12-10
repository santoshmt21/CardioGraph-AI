# CardioGraph AI

### Voice-Enabled Hybrid GraphRAG for Cardiometabolic Medicine

CardioGraph AI is an AI-powered medical education research prototype combining retrieval-augmented generation (RAG), medical knowledge graphs, large language models, and voice interaction to provide source-grounded information about cardiometabolic diseases.

> **Medical disclaimer:** This prototype is for educational and research purposes only. It is not a medical device, diagnostic system, prescribing assistant, or emergency assessment tool.

## Key Features

- Hybrid vector RAG and GraphRAG retrieval
- Multi-hop medical knowledge graph reasoning
- Automatic retrieval mode selection
- Voice-to-text transcription using Whisper
- Text-to-speech using browser speech synthesis
- Interactive medical knowledge graph visualization
- Source citations and evidence visualization
- Rule-based medical safety screening
- Comparative retrieval evaluation dashboard
- Lightweight ONNX-based embedding inference
- Server-wide API rate and concurrency limits
- Docker-based deployment

## Medical Domains

- Type 2 Diabetes
- Hypertension
- Chronic Kidney Disease
- Heart Failure
- Atrial Fibrillation
- Obesity
- Coronary Artery Disease

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI Backend]
    B --> C[Medical Safety Gate]
    C -->|Restricted Request| D[Safety Response]
    C -->|Informational Request| E[Retrieval Router]
    E --> F[Vector RAG]
    E --> G[GraphRAG]
    E --> H[Hybrid RAG]
    F --> I[FAISS and ONNX]
    G --> J[NetworkX Knowledge Graph]
    H --> I
    H --> J
    I --> K[Evidence Context]
    J --> K
    K --> L[Groq LLM]
    L --> M[Citation Validation]
    M --> N[Response and Sources]
    N --> A
    A --> O[Browser Text-to-Speech]
    A --> P[Voice Recording]
    P --> Q[Groq Whisper]
    Q --> A
```

## Technology Stack

| Category | Technologies |
| --- | --- |
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI, Uvicorn |
| Large language model | GPT-OSS-20B via Groq |
| Speech recognition | Whisper Large V3 Turbo |
| Text-to-speech | Browser Speech Synthesis API |
| Embedding model | all-MiniLM-L6-v2 |
| Inference engine | ONNX Runtime |
| Vector database | FAISS |
| Knowledge graph | NetworkX |
| Visualization | React Force Graph, Recharts |
| Containerization | Docker |
| Target deployment | Render, Vercel |

## Knowledge Base Statistics

| Metric | Value |
| --- | ---: |
| Source documents | 59 |
| Vector chunks | 421 |
| Embedding dimensions | 384 |
| Knowledge graph nodes | 184 |
| Knowledge graph relationships | 212 |
| Source-curated retrievable relationships | 17 |

### Data Sources

- MedlinePlus
- openFDA Drug Label Database

Source provenance and supporting evidence are retained for knowledge graph relationships.

## Retrieval Modes

1. **Vector RAG:** Semantic similarity search using FAISS embeddings.
2. **GraphRAG:** Entity-based retrieval and multi-hop knowledge graph traversal.
3. **Hybrid RAG:** Combines semantic retrieval with structured graph evidence.
4. **Auto:** Selects a retrieval strategy based on the input question.

## Experimental Results

The pilot benchmark contains 40 question-answering trials across four retrieval modes and 10 safety test cases.

| Metric | Vector | Graph | Hybrid | Auto |
| --- | ---: | ---: | ---: | ---: |
| Answer success rate | 100% | 60% | 100% | 100% |
| Concept coverage | 94.17% | 56.67% | 100% | 100% |
| Citation ID validity among successful answers | 100% | 100% | 100% | 100% |
| Average latency | 3.44 s | 0.90 s | 3.49 s | 4.30 s |
| Median latency | 2.71 s | 0.52 s | 1.45 s | 3.92 s |

The safety gate passed all 10 pilot benchmark cases and 17 separate unit test cases.

Hybrid retrieval demonstrated complete concept coverage and successful answer generation across the pilot questions. Graph-only latency includes four early abstentions.

## Backend Optimization

The original PyTorch-based embedding implementation was replaced with ONNX Runtime to reduce memory requirements.

| Metric | Result |
| --- | ---: |
| Original Windows backend memory | 557.20 MiB |
| Optimized Windows backend memory | 215.94 MiB |
| Windows memory reduction | 61.25% |
| Linux Docker memory observed | 200.90 MiB |
| Docker memory limit | 512 MiB |
| Tested embedding cosine similarity | Approximately 1.0 |
| Top-5 retrieval agreement on three queries | 100% |

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Backend health |
| `GET` | `/api/stats` | Knowledge base statistics |
| `POST` | `/api/chat` | Medical information retrieval |
| `POST` | `/api/transcribe` | Audio transcription |
| `GET` | `/api/graph` | Knowledge graph visualization |
| `GET` | `/api/entities` | Medical entity search |
| `GET` | `/api/evaluation` | Pilot benchmark results |

## Local Installation

### Backend

```powershell
cd backend
python -m venv venv_prod
venv_prod\Scripts\activate
pip install -r requirements-prod.txt
copy .env.example .env
```

Set `GROQ_API_KEY` in `.env`, then download the ONNX model and start the backend:

```powershell
python -m retrieval.download_onnx
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Ensure the required processed knowledge graph, FAISS index, and vector metadata are available.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Configure `VITE_API_URL` to point to the backend. The local default is `http://localhost:8000`.

### Docker

From the `backend` directory:

```powershell
docker build -t cardiograph-ai-backend:v1 .
docker run --rm --memory=512m --memory-swap=512m --cpus=0.5 -p 127.0.0.1:8000:8000 --env-file .env cardiograph-ai-backend:v1
```

The Docker build downloads the ONNX model and verifies that the processed graph and vector files are present.

## Evaluation

With the backend running, run the benchmark from the `backend` directory:

```powershell
python -m eval.run_eval --limit 10 --delay 7
```

Evaluation results are stored in `backend/eval/results/`. Archive existing results before starting a fresh benchmark.

## Limitations

- The benchmark is a small development-overlapping pilot.
- Concept coverage does not represent clinical accuracy.
- Citation ID validation does not establish factual entailment.
- Only a subset of extracted graph relationships is enabled for retrieval.
- Medical safety screening is rule-based and not clinically validated.
- API availability and response latency depend on external service quotas.
- Source-data redistribution is subject to applicable licensing terms.

## Medical and Privacy Disclaimer

CardioGraph AI is intended exclusively for educational and research purposes. It is not a medical device, diagnostic system, prescribing assistant, or emergency assessment tool.

Do not submit personal health information. Questions and voice recordings may be processed by external AI services.

## Developer

**Santosh Talekattu**  
Information Science and Engineering  
SJB Institute of Technology, Bengaluru

## Project Status

Functional research prototype with successful local and Linux Docker testing. Online deployment is in preparation.
