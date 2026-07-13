from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional

# --- Enums first — these are your controlled vocabularies ---

class ControversyType(str, Enum):
    """
    The seven categories your classifier will route between.
    Using an Enum means Claude can only return one of these exact strings.
    If it hallucinates 'HANDBALL_FOUL' instead of 'HANDBALL', Pydantic rejects it.
    """
    OFFSIDE = "OFFSIDE"
    HANDBALL = "HANDBALL"
    FOUL_SEVERITY = "FOUL_SEVERITY"
    SIMULATION = "SIMULATION"
    PENALTY = "PENALTY"
    KEEPER_ENCROACHMENT = "KEEPER_ENCROACHMENT"
    VAR_PROTOCOL = "VAR_PROTOCOL"


class Verdict(str, Enum):
    """
    The three possible outcomes of a ruling analysis.
    Not four, not free text — exactly three controlled values.
    """
    VALID = "VALID_DECISION"
    INCORRECT = "INCORRECT_DECISION"
    DEBATABLE = "DEBATABLE"


# --- Input schema — what the API accepts ---

class IncidentRequest(BaseModel):
    """
    Everything a user can send us. Optional fields because
    a user might send only text, only an image, or both.
    At least one must be present — we validate that in the endpoint.
    """
    description: Optional[str] = Field(
        None,
        description="Fan's text description of the controversial moment",
        max_length=2000
    )
    match_name: Optional[str] = Field(
        None,
        description="e.g. 'Argentina vs Egypt, WC2026 Group Stage'",
        max_length=200
    )
    image_base64: Optional[str] = Field(
        None,
        description="Base64-encoded image of the incident"
    )
    image_media_type: Optional[str] = Field(
        None,
        description="e.g. 'image/jpeg' or 'image/png'"
    )

    class Config:
        # This makes the schema show up cleanly in /docs
        json_schema_extra = {
            "example": {
                "description": "The goal was allowed but the player looked offside",
                "match_name": "Argentina vs Egypt, WC2026",
            }
        }


# --- Output schema — what the API always returns ---

class IncidentResponse(BaseModel):
    """
    This is your contract with the frontend.
    Every field is typed. Every field is present.
    No 'it depends what Claude returns' — this is enforced.
    """
    title: str = Field(description="Short title of the incident, max 10 words")
    controversy_type: ControversyType = Field(description="Classified category of this controversy")
    verdict: Verdict = Field(description="Whether the decision was correct")
    verdict_reason: str = Field(description="One sentence summary")
    what_happened: str = Field(description="Plain English account of the incident")
    the_rule: str = Field(description="Exact rule that applies")
    why_fans_are_confused: str = Field(description="The common misconception")
    the_real_answer: str = Field(description="Definitive rulebook answer in simple terms")
    law_reference: str = Field(description="e.g. Law 11 — Offside")
    key_takeaway: str = Field(description="One shareable sentence to settle the argument")
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Claude's confidence in this ruling, 0 to 1"
    )