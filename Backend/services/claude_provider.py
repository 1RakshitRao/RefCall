"""
Claude provider — Anthropic API for production.

Same Phase 3 pattern as OllamaProvider:
classify → filtered retrieve → generate.
"""

import anthropic
import json
import os
from dotenv import load_dotenv
from pathlib import Path

from .base_provider import BaseProvider
from .vector_store import get_vector_store
from .classifier import get_classifier
from schemas import IncidentRequest, IncidentResponse
from prompts.system import build_prompt_with_context

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")


class ClaudeProvider(BaseProvider):

    def __init__(self):
        self.client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        self.model = "claude-sonnet-4-6"
        self.vector_store = get_vector_store()
        self.classifier = get_classifier()

    def analyze_incident(self, request: IncidentRequest) -> IncidentResponse:

        # ── Stage 1: Classify ─────────────────────────────────────────
        controversy_type, confidence = self.classifier.classify(
            description=request.description or "",
            match_name=request.match_name or ""
        )

        print(f"\n[ClaudeProvider] Classified as: {controversy_type.value} "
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

        print(f"[ClaudeProvider] Retrieved {len(chunks)} filtered chunks:")
        for c in chunks:
            print(f"  → Law {c['law_number']} / {c['article']} "
                  f"(score: {c['score']})")

        # ── Stage 3: Build grounded prompt ───────────────────────────
        system_prompt = build_prompt_with_context(chunks)

        # ── Stage 4: Build multimodal message ────────────────────────
        content = []

        if request.image_base64 and request.image_media_type:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": request.image_media_type,
                    "data": request.image_base64,
                }
            })

        parts = []
        if request.match_name:
            parts.append(f"Match: {request.match_name}")
        if request.description:
            parts.append(f"Incident: {request.description}")
        parts.append(f"Classified controversy type: {controversy_type.value}")

        content.append({"type": "text", "text": "\n".join(parts)})

        # ── Stage 5: Generate ─────────────────────────────────────────
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": content}]
        )

        raw = response.content[0].text
        return self._parse(raw, controversy_type)

    def _parse(self, raw: str, classified_type=None) -> IncidentResponse:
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
            print(f"[ClaudeProvider] Parse failed. Raw output:\n{raw}")
            raise ValueError(f"Model returned invalid response: {e}")