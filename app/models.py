from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PipelineRequest(BaseModel):
    topic: str = Field(..., min_length=3, description="Business niche/topic to explore.")
    budget_usd: float = Field(1000.0, ge=0.0)
    target_region: str = Field("US", min_length=2)
    use_llm: bool = Field(
        False,
        description="Enable optional LLM enhancement when a free provider is configured.",
    )


class ProblemSignal(BaseModel):
    problem: str
    source: str
    evidence_snippet: str
    evidence_url: str | None = None
    mentions: int = Field(1, ge=1)
    demand_score: float = Field(..., ge=0.0, le=1.0)


class EvidenceQuote(BaseModel):
    quote: str
    source: str
    url: str | None = None


class MarketResearchOutput(BaseModel):
    topic: str
    signals: list[ProblemSignal]
    evidence_quotes: list[EvidenceQuote]
    sources_used: list[str]
    validation_status: str
    real_signal_count: int = Field(0, ge=0)
    tam_hint_usd: float
    recommended_problem: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class ProductSpec(BaseModel):
    product_name: str
    ideal_customer_profile: str
    one_liner: str
    features: list[str]
    pricing_tiers: dict[str, float]
    landing_page_markdown: str
    backend_scaffold_plan: list[str]


class MarketingPlan(BaseModel):
    channels: list[str]
    ad_creatives: list[str]
    initial_campaigns: list[dict[str, Any]]
    budget_split: dict[str, float]


class AnalyticsOutput(BaseModel):
    funnel_metrics: dict[str, float]
    benchmark_used: dict[str, float]
    bottlenecks: list[str]
    recommendations: list[str]


class FinancialPlan(BaseModel):
    assumptions: dict[str, float]
    monthly_projection: list[dict[str, float]]
    break_even_month: int
    runway_months: int


class PipelineResult(BaseModel):
    run_id: int
    created_at: str
    market_research: MarketResearchOutput
    product: ProductSpec
    marketing: MarketingPlan
    analytics: AnalyticsOutput
    finance: FinancialPlan
    executive_summary: dict[str, Any]


class RunListItem(BaseModel):
    run_id: int
    created_at: str
    topic: str
    budget_usd: float
    target_region: str
