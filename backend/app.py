
import time
import logging
import json
from pathlib import Path

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Query
)

from fastapi.middleware.cors import CORSMiddleware

from starlette.concurrency import run_in_threadpool

from pydantic import BaseModel, Field

from groq import RateLimitError, APIConnectionError

from config import ALLOWED_ORIGINS, MAX_AUDIO_SIZE
from middleware import APIProtectionMiddleware
from agent.answer import CardioGraphAgent
from voice.transcribe import VoiceTranscriber


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("cardiograph")

ALLOWED_AUDIO_TYPES = {
    "audio/webm",
    "video/webm",
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp4",
    "audio/ogg",
    "audio/flac",
    "audio/x-m4a"
}


# =====================================
# APPLICATION LIFESPAN
# =====================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting CardioGraph AI")

    app.state.agent = CardioGraphAgent()

    app.state.transcriber = VoiceTranscriber()

    logger.info("CardioGraph AI is ready")

    yield

    logger.info("Shutting down CardioGraph AI")


app = FastAPI(

    title="CardioGraph AI",

    description=(
        "Voice-enabled GraphRAG for "
        "cardiometabolic medical education"
    ),

    version="1.0.0",

    lifespan=lifespan
)


app.add_middleware(APIProtectionMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


# =====================================
# REQUEST SCHEMAS
# =====================================

class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    mode: Literal[
        "auto",
        "vector",
        "graph",
        "hybrid"
    ] = "auto"


# =====================================
# BASIC ENDPOINTS
# =====================================

@app.get("/")
def root():

    return {
        "project": "CardioGraph AI",
        "version": "1.0.0",
        "status": "running",
        "purpose": "Medical education prototype",
        "docs": "/docs"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "agent_loaded": hasattr(
            app.state, "agent"
        ),
        "voice_loaded": hasattr(
            app.state, "transcriber"
        )
    }


# =====================================
# CHAT ENDPOINT
# =====================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        result = app.state.agent.ask(
            question,
            mode=request.mode
        )

        return result

    except RateLimitError:

        raise HTTPException(
            status_code=429,
            detail=(
                "AI service rate limit reached. "
                "Please try again later."
            )
        )

    except APIConnectionError:

        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable"
        )

    except Exception:

        logger.error("Chat processing failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the question"
        )


# =====================================
# KNOWLEDGE GRAPH ENDPOINT
# =====================================

@app.get("/api/graph")
def get_graph(

    curated_only: bool = True,

    entity: str | None = None,

    depth: int = Query(
        default=2,
        ge=1,
        le=3
    )
):

    retriever = app.state.agent.retriever.graph

    graph = (
        retriever.search_graph
        if curated_only
        else retriever.graph
    )

    if entity:

        if entity not in graph:

            raise HTTPException(
                status_code=404,
                detail="Medical entity not found"
            )

        selected = {entity}
        frontier = {entity}

        for _ in range(depth):

            next_frontier = set()

            for node in frontier:

                next_frontier.update(
                    graph.successors(node)
                )

                next_frontier.update(
                    graph.predecessors(node)
                )

            next_frontier -= selected

            selected.update(next_frontier)

            frontier = next_frontier

        graph = graph.subgraph(selected)

    elif curated_only:

        connected = [
            node
            for node in graph.nodes
            if graph.degree(node) > 0
        ]

        graph = graph.subgraph(connected)

    nodes = []

    for node_id, data in graph.nodes(data=True):

        nodes.append({
            "id": node_id,
            "name": data.get("name", node_id),
            "type": data.get("type", "Unknown")
        })

    links = []

    for source, target, key, data in graph.edges(
        keys=True,
        data=True
    ):

        links.append({

            "id": f"{source}:{target}:{key}",

            "source": source,

            "target": target,

            "relationship": data.get(
                "relationship", "UNKNOWN"
            ),

            "source_name": data.get(
                "source_name"
            ),

            "source_url": data.get(
                "source_url"
            ),

            "evidence": data.get(
                "evidence"
            ),

            "review_status": data.get(
                "review_status", "unreviewed"
            )
        })

    return {
        "nodes": nodes,
        "links": links,
        "node_count": len(nodes),
        "edge_count": len(links),
        "curated_only": curated_only
    }


# =====================================
# STATISTICS ENDPOINT
# =====================================

@app.get("/api/stats")
def get_statistics():

    retriever = app.state.agent.retriever

    graph_stats = (
        retriever.graph.get_statistics()
    )

    vector = retriever.vector

    document_ids = {
        chunk["document_id"]
        for chunk in vector.chunks
    }

    return {

        "project": "CardioGraph AI",

        "documents": len(document_ids),

        "vector_chunks": len(vector.chunks),

        "embedding_dimension": vector.index.d,

        "graph": graph_stats,

        "retrieval_modes": [
            "auto",
            "vector",
            "graph",
            "hybrid"
        ],

        "llm_model": app.state.agent.model,

        "asr_model": app.state.transcriber.model,

        "embedding_model": (
            "sentence-transformers/all-MiniLM-L6-v2"
        ),

        "embedding_engine": "ONNX Runtime",

        "medical_validation": (
            "Educational prototype; "
            "not clinically validated"
        )
    }


# =====================================
# ENTITY SEARCH ENDPOINT
# =====================================

@app.get("/api/entities")
def get_entities(

    q: str = Query(
        default="",
        max_length=100
    ),

    node_type: str | None = None,

    limit: int = Query(
        default=20,
        ge=1,
        le=200
    )
):

    graph = (
        app.state.agent.retriever.graph.graph
    )

    query = q.lower().strip()

    results = []

    for node_id, data in graph.nodes(data=True):

        name = data.get("name", node_id)

        entity_type = data.get(
            "type", "Unknown"
        )

        if node_type and entity_type != node_type:
            continue

        if query and (
            query not in name.lower()
            and query not in node_id.lower()
        ):
            continue

        results.append({
            "id": node_id,
            "name": name,
            "type": entity_type
        })

    results.sort(
        key=lambda item: item["name"].lower()
    )

    return {
        "total": len(results),
        "entities": results[:limit]
    }


# =====================================
# VOICE TRANSCRIPTION ENDPOINT
# =====================================

@app.post("/api/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...)
):

    start = time.perf_counter()

    content_type = (
        file.content_type or ""
    ).split(";")[0].lower()

    if content_type not in ALLOWED_AUDIO_TYPES:

        await file.close()

        raise HTTPException(
            status_code=415,
            detail="Unsupported audio format"
        )

    try:

        audio_bytes = await file.read(
            MAX_AUDIO_SIZE + 1
        )

        if not audio_bytes:

            raise HTTPException(
                status_code=400,
                detail="Audio file is empty"
            )

        if len(audio_bytes) > MAX_AUDIO_SIZE:

            raise HTTPException(
                status_code=413,
                detail="Audio file exceeds 10 MB"
            )

        result = await run_in_threadpool(

            app.state.transcriber.transcribe,

            file.filename or "recording.webm",

            audio_bytes
        )

        return {

            "status": "success",

            "text": result["text"],

            "model": result["model"],

            "latency_ms": round(
                (time.perf_counter() - start) * 1000,
                2
            )
        }

    except HTTPException:
        raise

    except RateLimitError:

        raise HTTPException(
            status_code=429,
            detail="Transcription rate limit reached"
        )

    except APIConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Transcription service unavailable"
        )

    except Exception:

        logger.error("Audio transcription failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to transcribe audio"
        )

    finally:

        await file.close()


@app.get("/api/evaluation")
def get_evaluation():
    results_path = (
        Path(__file__).resolve().parent
        / "eval"
        / "results"
        / "summary.json"
    )
    if not results_path.exists():
        return {
            "status": "pending",
            "message": "Benchmark not yet generated."
        }
    try:
        results = json.loads(
            results_path.read_text(
                encoding="utf-8"
            )
        )
        return {
            "status": "available",
            **results
        }
    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to load evaluation results"
        )
