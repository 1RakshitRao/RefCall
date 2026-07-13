"""
Ollama provider — local LLM for development.

Phase 3 additions:
  - Classifier runs first to get controversy type
  - Vector store search is filtered by that type
  - Retrieved chunks are higher quality and more relevant
"""

import json
import os

import httpx

from .base_provider import BaseProvider
from .vector_store import get_vector_store
from .classifier import get_classifier
from schemas import IncidentRequest, IncidentResponse
from prompts.system import build_prompt_with_context


class OllamaProvider(BaseProvider):

    def __init__(self):
        # Native Ollama HTTP API — avoids openai/httpx version conflicts
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
        self.vector_store = get_vector_store()
        self.classifier = get_classifier()

    def analyze_incident(self, request: IncidentRequest) -> IncidentResponse:

        # ── Stage 1: Classify ─────────────────────────────────────────
        controversy_type, confidence = self.classifier.classify(
            description=request.description or "",
            match_name=request.match_name or ""
        )

        print(f"\n[OllamaProvider] Classified as: {controversy_type.value} "
              f"(confidence: {confidence})")

        # ── Stage 2: Filtered retrieval ───────────────────────────────
        chunks = self.vector_store.search(
            query=" ".join(filter(None, [
                request.match_name,
                request.description
            ])),
            top_k=3,
            controversy_filter=[controversy_type.value]
        )

        print(f"[OllamaProvider] Retrieved {len(chunks)} filtered chunks:")
        for c in chunks:
            print(f"  → Law {c['law_number']} / {c['article']} "
                  f"(score: {c['score']})")

        # ── Stage 3: Build grounded prompt ───────────────────────────
        system_prompt = build_prompt_with_context(chunks)

        # ── Stage 4: Build user message ──────────────────────────────
        parts = []
        if request.match_name:
            parts.append(f"Match: {request.match_name}")
        if request.description:
            parts.append(f"Incident: {request.description}")
        parts.append(f"Classified controversy type: {controversy_type.value}")

        # ── Stage 5: Generate ─────────────────────────────────────────
        payload = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.1},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "\n".join(parts)},
            ],
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
        except httpx.ConnectError as e:
            raise RuntimeError(
                f"Cannot reach Ollama at {self.base_url}. "
                "Start it with `ollama serve` and ensure the model is pulled."
            ) from e
        except httpx.HTTPStatusError as e:
            raise RuntimeError(
                f"Ollama request failed ({e.response.status_code}): {e.response.text}"
            ) from e

        raw = response.json().get("message", {}).get("content", "")
        return self._parse(raw, controversy_type)

    def _parse(self, raw: str, classified_type=None) -> IncidentResponse:
        """
        Parses and validates the model's JSON output.

        If the model returns the wrong controversy_type, we override
        it with the classifier's output — the classifier is more
        reliable for this specific task than the generator.
        """
        clean = raw.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        clean = clean.strip()

        try:
            parsed = json.loads(clean)

            if classified_type:
                parsed["controversy_type"] = classified_type.value

            return IncidentResponse(**parsed)

        except Exception as e:
            print(f"[OllamaProvider] Parse failed. Raw output:\n{raw}")
            raise ValueError(f"Model returned invalid response: {e}") from e
