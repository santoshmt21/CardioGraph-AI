
import json
import re
import faiss
import numpy as np

from pathlib import Path
from retrieval.onnx_encoder import ONNXEncoder


BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data/raw"
PROCESSED_DIR = BASE_DIR / "data/processed"

INDEX_PATH = PROCESSED_DIR / "vector_index.faiss"
METADATA_PATH = PROCESSED_DIR / "vector_metadata.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_DIMENSION = 384


class VectorRetriever:

    def __init__(self):

        print("Loading ONNX embedding model...")

        self.model = ONNXEncoder()

        self.index = None
        self.chunks = []

    def load_documents(self):

        documents = []

        for filename in [
            "medlineplus.json",
            "openfda.json"
        ]:

            path = RAW_DIR / filename

            if path.exists():

                documents.extend(
                    json.loads(
                        path.read_text(encoding="utf-8")
                    )
                )

        return documents

    def chunk_document(
        self,
        document,
        chunk_size=160,
        overlap=40
    ):

        text = re.sub(
            r"\s+",
            " ",
            document["text"]
        ).strip()

        words = text.split()

        chunks = []

        step = chunk_size - overlap

        for start in range(0, len(words), step):

            end = min(start + chunk_size, len(words))

            chunk_text = " ".join(words[start:end])

            if not chunk_text:
                continue

            chunks.append({
                "chunk_id": (
                    f"{document['id']}_{start}"
                ),
                "document_id": document["id"],
                "title": document["title"],
                "source_name": document["source"],
                "source_url": document["url"],
                "text": chunk_text
            })

            if end == len(words):
                break

        return chunks

    def build_index(self):

        documents = self.load_documents()

        print(f"Documents loaded: {len(documents)}")

        self.chunks = []

        for document in documents:

            self.chunks.extend(
                self.chunk_document(document)
            )

        if not self.chunks:
            raise ValueError("No document chunks found")

        print(f"Total chunks: {len(self.chunks)}")

        texts = [
            f"{chunk['title']}: {chunk['text']}"
            for chunk in self.chunks
        ]

        print("Generating ONNX embeddings...")

        batches = []

        batch_size = 32

        for start in range(0, len(texts), batch_size):

            batch = texts[start:start + batch_size]

            batch_embeddings = self.model.encode(
                batch,
                normalize_embeddings=True
            )

            batches.append(batch_embeddings)

            print(
                f"Embedded "
                f"{min(start + batch_size, len(texts))}"
                f"/{len(texts)} chunks"
            )

        embeddings = np.concatenate(
            batches,
            axis=0
        )

        embeddings = np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )

        dimension = embeddings.shape[1]

        if dimension != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Unexpected embedding dimension: {dimension}"
            )

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        PROCESSED_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(INDEX_PATH)
        )

        METADATA_PATH.write_text(
            json.dumps(
                self.chunks,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print("\nVector index created successfully!")
        print("Embedding engine: ONNX Runtime")
        print("Embedding dimension:", dimension)
        print("Indexed vectors:", self.index.ntotal)
        print("Index saved to:", INDEX_PATH)

    def load_index(self):

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"FAISS index not found: {INDEX_PATH}"
            )

        if not METADATA_PATH.exists():
            raise FileNotFoundError(
                f"Vector metadata not found: {METADATA_PATH}"
            )

        self.index = faiss.read_index(
            str(INDEX_PATH)
        )

        self.chunks = json.loads(
            METADATA_PATH.read_text(
                encoding="utf-8"
            )
        )

        if self.index.ntotal != len(self.chunks):
            raise ValueError("Index and metadata mismatch")

        if self.index.d != EMBEDDING_DIMENSION:
            raise ValueError(
                "FAISS index dimension mismatch"
            )

        print(
            f"Loaded {self.index.ntotal} vectors"
        )

        print("Embedding engine: ONNX Runtime")

    def search(self, query, top_k=5):

        if not query.strip() or top_k <= 0:
            return []

        if self.index is None:
            self.load_index()

        if self.index.ntotal == 0:
            return []

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        )

        query_embedding = np.ascontiguousarray(
            query_embedding,
            dtype=np.float32
        )

        scores, indices = self.index.search(
            query_embedding,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(
            scores[0],
            indices[0]
        ):

            if index < 0:
                continue

            result = self.chunks[index].copy()

            result["score"] = float(score)

            results.append(result)

        return results


if __name__ == "__main__":

    retriever = VectorRetriever()

    retriever.load_index()

    results = retriever.search(
        "What is type 2 diabetes?",
        top_k=3
    )

    for result in results:

        print("\nTitle:", result["title"])
        print("Source:", result["source_name"])
        print("Score:", result["score"])
        print("URL:", result["source_url"])
