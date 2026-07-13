"""
Controversy classifier — Phase 3 routing layer.

Takes a raw user query and classifies it into one of seven
controversy types before retrieval runs.

Why a separate classifier call instead of just doing it in
the main prompt?

Two reasons:
1. Speed — classification is a tiny call (50 tokens max).
   We get the label back in ~200ms and immediately narrow
   the retrieval. The main generation call then works with
   higher-quality, pre-filtered chunks.

2. Separation of concerns — the classifier only does one job.
   If retrieval quality is poor, you know whether the problem
   is classification (wrong label) or embedding (right label,
   wrong chunks). Easier to debug and improve independently.

Interview talking point:
"I used a two-stage pipeline — a lightweight classifier call
routes the query to the right subset of the knowledge base
before the main generation call runs. This is the same pattern
used in production RAG systems at scale — route first,
retrieve second, generate third."
"""

import json
import os

import httpx

from schemas import ControversyType


# Classification prompt — separate from the main system prompt.
# Kept minimal: one job, fast output, strict enum constraint.
CLASSIFIER_PROMPT = """You are a football incident classifier.

Classify the incident into EXACTLY ONE category. Return only JSON.

CATEGORIES — read carefully before choosing:

OFFSIDE           - player was in offside position, offside flag, 
                    goal disallowed for offside, armpit offside,
                    offside line decision. USE THIS for any offside 
                    position dispute even if VAR was involved.

HANDBALL          - ball touched hand or arm, handball in box,
                    accidental handball, arm position judgment.

FOUL_SEVERITY     - tackle severity, yellow vs red card decision,
                    studs up challenge, dangerous play.

SIMULATION        - diving, faking injury, going down without contact,
                    player fell over without being touched.

PENALTY           - should it have been a penalty, foul in the box,
                    penalty awarded or not awarded.

KEEPER_ENCROACHMENT - goalkeeper moved off line before penalty kick,
                      keeper position during a spot kick.

VAR_PROTOCOL      - ONLY use this when the question is specifically 
                    about the VAR review PROCESS itself, not about
                    the underlying incident. E.g. "why didn't VAR 
                    check that?" or "can VAR review a yellow card?"

CRITICAL RULE: If an incident involves offside AND VAR, classify as 
OFFSIDE — the underlying incident type takes priority over the 
technology used to review it.

Respond with ONLY this JSON, nothing else:
{"controversy_type": "CATEGORY_NAME", "confidence": 0.95}
"""


class ControversyClassifier:
    """
    Lightweight classifier that routes queries to the right
    controversy type before retrieval runs.

    Uses local Ollama via its native HTTP API —
    same model as the main pipeline, much smaller prompt.
    """

    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
        print(f"[Classifier] Ready using {self.model}")

    def classify(
        self,
        description: str,
        match_name: str = ""
    ) -> tuple[ControversyType, float]:
        query = " ".join(filter(None, [match_name, description]))

        try:
            payload = {
                "model": self.model,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.0},
                "messages": [
                    {"role": "system", "content": CLASSIFIER_PROMPT},
                    {"role": "user", "content": f"Classify this incident: {query}"},
                ],
            }

            with httpx.Client(timeout=60.0) as client:
                response = client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()

            raw = response.json().get("message", {}).get("content", "").strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            raw = raw.strip()

            parsed = json.loads(raw)
            controversy_str = parsed.get("controversy_type", "FOUL_SEVERITY")
            confidence = float(parsed.get("confidence", 0.5))

            controversy_type = ControversyType(controversy_str)

            print(f"[Classifier] '{query[:60]}' → {controversy_type.value} "
                  f"(confidence: {confidence})")
            return controversy_type, confidence

        except Exception as e:
            print(f"[Classifier] Failed: {e} — using keyword fallback")
            return self._keyword_fallback(query)

    def _keyword_fallback(self, query: str) -> tuple[ControversyType, float]:
        """
        Simple keyword-based fallback when the LLM classifier fails
        or returns low confidence. Checks for obvious keywords first.

        Not sophisticated — but reliable for the most common cases.
        This is a safety net, not the primary classifier.
        """
        query_lower = query.lower()

        keyword_map = [
            (["offside", "armpit", "saot"], ControversyType.OFFSIDE),
            (["handball", "hand ball", "arm position"], ControversyType.HANDBALL),
            (["dive", "diving", "simulation", "faking"], ControversyType.SIMULATION),
            (["penalty", "spot kick", "pen "], ControversyType.PENALTY),
            (["keeper", "goalkeeper", "encroach"], ControversyType.KEEPER_ENCROACHMENT),
            (["red card", "yellow card", "studs", "reckless"], ControversyType.FOUL_SEVERITY),
            (["var", "review", "protocol"], ControversyType.VAR_PROTOCOL),
        ]

        for keywords, controversy_type in keyword_map:
            if any(kw in query_lower for kw in keywords):
                print(f"[Classifier] Keyword fallback → {controversy_type.value}")
                return controversy_type, 0.6

        return ControversyType.FOUL_SEVERITY, 0.3


# Singleton — same reason as vector store
_instance = None

def get_classifier() -> ControversyClassifier:
    global _instance
    if _instance is None:
        _instance = ControversyClassifier()
    return _instance
