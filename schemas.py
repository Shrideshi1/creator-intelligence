from typing import Literal

from pydantic import BaseModel, Field


class DealDetails(BaseModel):
    """Structured information extracted from a brand email."""

    brand_name: str | None
    contact_name: str | None
    creator_name: str | None
    campaign_name: str | None

    compensation_amount: float | None = Field(ge=0)
    currency: str | None

    compensation_type: Literal[
        "paid",
        "gifted",
        "affiliate",
        "hybrid",
        "unknown"
    ] | None

    deliverables: list[str]
    platforms: list[str]

    campaign_deadline: str | None
    usage_rights: str | None
    exclusivity: str | None
    additional_requirements: list[str]


class EmailReply(BaseModel):
    """Suggested reply for human review."""

    subject: str
    body: str


class EmailAnalysis(BaseModel):
    """Complete structured analysis of an incoming email."""

    classification: Literal[
        "brand_deal",
        "negotiation",
        "follow_up",
        "spam",
        "suspected_scam",
        "other"
    ]

    priority: Literal[
        "high",
        "medium",
        "low"
    ]

    summary: str

    risk_level: Literal[
        "low",
        "medium",
        "high"
    ]

    risk_indicators: list[str]

    deal_details: DealDetails

    missing_fields: list[str]

    recommended_action: Literal[
        "review_and_reply",
        "request_clarification",
        "negotiate",
        "verify_sender",
        "ignore"
    ]

    reply: EmailReply | None
