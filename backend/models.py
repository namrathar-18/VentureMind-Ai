from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UploadedDocument(BaseModel):
    filename: str
    content_type: str | None = None
    text: str


class StartupProfile(BaseModel):
    startup_name: str
    industry: str
    business_model: str
    revenue_streams: list[str]
    market_segment: str
    target_customers: list[str]
    funding_stage: str


class Competitor(BaseModel):
    name: str
    type: str
    rationale: str
    strength_score: int = Field(ge=0, le=100)
    market_position_score: int = Field(ge=0, le=100)
    innovation_score: int = Field(ge=0, le=100)


class FounderEvaluation(BaseModel):
    founder_experience: str
    technical_background: str
    leadership_history: str
    previous_ventures: str
    founder_credibility_score: int = Field(ge=0, le=100)


class RiskAssessment(BaseModel):
    financial_risks: list[str]
    market_risks: list[str]
    regulatory_risks: list[str]
    technology_risks: list[str]
    investment_risk_rating: str
    risk_score: int = Field(ge=0, le=100)


class FundingPrediction(BaseModel):
    seed_probability: int = Field(ge=0, le=100)
    series_a_probability: int = Field(ge=0, le=100)
    series_b_probability: int = Field(ge=0, le=100)


class VCReport(BaseModel):
    executive_summary: str
    strengths: list[str]
    weaknesses: list[str]
    market_opportunity: str
    risk_analysis: str
    investment_recommendation: str


class ImprovementCoach(BaseModel):
    pricing_models: list[str]
    revenue_models: list[str]
    market_expansion_ideas: list[str]
    product_improvements: list[str]


class AnalysisResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=utc_now)
    documents: list[str]
    profile: StartupProfile
    competitors: list[Competitor]
    founder: FounderEvaluation
    risks: RiskAssessment
    report: VCReport
    coach: ImprovementCoach
    funding_prediction: FundingPrediction
    source_excerpt: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    analysis_id: str
    question: str


class ChatResponse(BaseModel):
    answer: str
    analysis_id: str
