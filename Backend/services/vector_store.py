"""
Vector store service — Qdrant (in-memory) + sentence-transformers.

What this does:
  1. Loads a local embedding model (all-MiniLM-L6-v2, ~90MB)
  2. Ingests IFAB chunks from the PDF pipeline or fallback
  3. Embeds all chunks into 384-dimension vectors
  4. Stores vectors + metadata in Qdrant
  5. At query time: embeds the query, finds closest chunks

Interview talking points:
  - Qdrant in-memory means zero infra for dev — no Docker needed
  - Cosine similarity measures direction in vector space, not magnitude
  - score_threshold=0.3 filters out noise before it reaches the prompt
  - Singleton pattern: model loads once at startup, not per request
  - controversy_filter bridges the classifier (Phase 3) to retrieval
"""

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchAny
)
from sentence_transformers import SentenceTransformer
from typing import Optional
import uuid
import os


COLLECTION_NAME = "ifab_laws"
EMBEDDING_MODEL  = "all-MiniLM-L6-v2"
VECTOR_SIZE      = 384


class VectorStoreService:

    def __init__(self):
        # ── Load embedding model ──────────────────────────────────────
        print("[VectorStore] Loading embedding model (all-MiniLM-L6-v2)...")
        self.encoder = SentenceTransformer(EMBEDDING_MODEL)

        # ── Start Qdrant in-memory ────────────────────────────────────
        print("[VectorStore] Starting Qdrant in-memory...")
        self.client = QdrantClient(":memory:")

        # ── Ingest chunks from PDF or fallback ───────────────────────
        print("[VectorStore] Ingesting knowledge base...")
        pdf_path = os.getenv("IFAB_PDF_PATH")
        from knowledge.pdf_ingester import ingest_pdf_or_fallback
        self.chunks = ingest_pdf_or_fallback(pdf_path)

        # ── Build collection and index ────────────────────────────────
        self._setup_collection()
        self._index_chunks()

        print(f"[VectorStore] Ready — {len(self.chunks)} chunks indexed.\n")

    def _setup_collection(self):
        """
        Creates the Qdrant collection with cosine distance.

        Why cosine? We compare vector directions, not magnitudes.
        Two texts are semantically similar if their vectors point
        in the same direction regardless of text length.
        """
        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )

    def _index_chunks(self):
        """
        Embeds every chunk and stores it in Qdrant.

        Each Qdrant point has three parts:
          - id: unique identifier (UUID)
          - vector: 384-float embedding of the chunk text
          - payload: metadata + original text
            (storing text in payload avoids a separate lookup at query time)
        """
        texts = [chunk["text"] for chunk in self.chunks]

        print(f"[VectorStore] Embedding {len(texts)} chunks...")
        embeddings = self.encoder.encode(
            texts,
            show_progress_bar=True,
            batch_size=32
        )

        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding.tolist(),
                payload={
                    **chunk["metadata"],
                    "text": chunk["text"]
                }
            )
            for chunk, embedding in zip(self.chunks, embeddings)
        ]

        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"[VectorStore] Indexed {len(points)} points into Qdrant.")

    def search(
        self,
        query: str,
        top_k: int = 3,
        controversy_filter: Optional[list[str]] = None
    ) -> list[dict]:
        """
        Embeds the query and finds the top_k most similar chunks.

        controversy_filter: only return chunks tagged with one of
        these controversy types. Phase 3 classifier feeds this param
        to narrow retrieval before the model generates a response.

        score_threshold=0.3: ignores chunks with very low similarity.
        Returning low-quality chunks adds noise to the prompt and
        degrades answer quality.
        """
        query_vector = self.encoder.encode(query).tolist()

        search_filter = None
        if controversy_filter:
            search_filter = Filter(
                must=[
                    FieldCondition(
                        key="controversy_types",
                        match=MatchAny(any=controversy_filter)
                    )
                ]
            )

        # qdrant-client >=1.12 removed .search(); use .query_points()
        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=top_k,
            query_filter=search_filter,
            with_payload=True,
            score_threshold=0.3,
        )

        return [
            {
                "text":        hit.payload["text"],
                "score":       round(hit.score, 3),
                "law_number":  hit.payload.get("law_number"),
                "law_name":    hit.payload.get("law_name"),
                "article":     hit.payload.get("article"),
                "source":      hit.payload.get("source"),
            }
            for hit in response.points
        ]

    def reload(self, new_chunks: list[dict]):
        """
        Re-indexes with a fresh set of chunks.
        Called by the data pipeline after a new PDF edition is ingested.
        Drops and recreates the collection for a clean slate.
        """
        print(f"[VectorStore] Reloading with {len(new_chunks)} chunks...")
        self.chunks = new_chunks
        self.client.delete_collection(COLLECTION_NAME)
        self._setup_collection()
        self._index_chunks()
        print("[VectorStore] Reload complete.")


# ── Singleton ─────────────────────────────────────────────────────────────────
# The vector store loads once at startup.
# Loading the model + embedding all chunks takes ~3-5 seconds.
# We never want that happening on a per-request basis.

_instance: Optional[VectorStoreService] = None


def get_vector_store() -> VectorStoreService:
    global _instance
    if _instance is None:
        _instance = VectorStoreService()
    return _instance