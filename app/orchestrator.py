from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from app.agents.analytics import AnalyticsAgent
from app.agents.financial_planning import FinancialPlanningAgent
from app.agents.market_research import MarketResearchAgent
from app.agents.marketing import MarketingAgent
from app.agents.product_generator import ProductGeneratorAgent
from app.models import PipelineRequest, PipelineResult
from app.services.ads import AdsService
from app.services.deployment import DeploymentService
from app.services.llm import LLMService
from app.services.trends import TrendDiscoveryService


class Orchestrator:
    def __init__(self, artifacts_root: Path) -> None:
        self.llm_service = LLMService()
        self.market_agent = MarketResearchAgent(TrendDiscoveryService())
        self.product_agent = ProductGeneratorAgent(self.llm_service)
        self.marketing_agent = MarketingAgent(AdsService())
        self.analytics_agent = AnalyticsAgent()
        self.finance_agent = FinancialPlanningAgent()
        self.deployment_service = DeploymentService()
        self.artifacts_root = artifacts_root

    def run(self, req: PipelineRequest, run_id: int = 0) -> PipelineResult:
        market = self.market_agent.run(topic=req.topic, target_region=req.target_region)
        product = self.product_agent.run(market=market, use_llm=req.use_llm)
        marketing = self.marketing_agent.run(
            product=product,
            budget_usd=req.budget_usd,
            target_region=req.target_region,
        )
        analytics = self.analytics_agent.run(
            marketing=marketing,
            target_region=req.target_region,
            evidence_strength=market.validation_status,
        )
        finance = self.finance_agent.run(analytics=analytics, product=product, budget_usd=req.budget_usd)

        safe_topic = req.topic.lower().replace(" ", "_").replace("/", "_")
        artifact_dir = self.artifacts_root / safe_topic
        self.deployment_service.generate_landing_page(product.product_name, product.landing_page_markdown, artifact_dir)
        self.deployment_service.generate_backend_plan(product.backend_scaffold_plan, artifact_dir)

        created_at = datetime.now(UTC).isoformat()
        return PipelineResult(
            run_id=run_id,
            created_at=created_at,
            market_research=market,
            product=product,
            marketing=marketing,
            analytics=analytics,
            finance=finance,
            executive_summary=self._build_executive_summary(
                req=req,
                market_confidence=market.confidence,
                market_problem=market.recommended_problem,
                product_name=product.product_name,
                projected_break_even=finance.break_even_month,
                paid_conversions=analytics.funnel_metrics["paid_conversions"],
                validation_status=market.validation_status,
            ),
        )

    @staticmethod
    def _build_executive_summary(
        req: PipelineRequest,
        market_confidence: float,
        market_problem: str,
        product_name: str,
        projected_break_even: int,
        paid_conversions: float,
        validation_status: str,
    ) -> dict[str, object]:
        if validation_status == "insufficient_evidence":
            top_risk = "No strong real-world signal found yet for this exact topic and market."
        elif validation_status == "weak_signal":
            top_risk = "Current demand signal is weak; treat projections as directional only."
        else:
            top_risk = "Model still needs live conversion calibration from your first campaigns."
        return {
            "top_problem": market_problem,
            "product_pitch": f"{product_name} targets the highest-confidence pain point for {req.topic}.",
            "go_to_market": "Target professional operators first, then scale after activation metrics are stable.",
            "key_risks": [
                top_risk,
                "Free public sources can miss niche conversations and undercount demand.",
            ],
            "next_7_day_actions": [
                "Collect 10 direct user interviews and compare against extracted pain points.",
                "Run 2-3 topic variants and compare real signal strength.",
                "Track signup and activation events to calibrate funnel assumptions.",
            ],
            "projection_snapshot": {
                "market_confidence": market_confidence,
                "estimated_paid_conversions_month1": paid_conversions,
                "break_even_month": projected_break_even,
                "budget_usd": req.budget_usd,
            },
            "data_quality_note": "Uses free public sources (Reddit/HN) only; no synthetic demand fallback.",
        }
