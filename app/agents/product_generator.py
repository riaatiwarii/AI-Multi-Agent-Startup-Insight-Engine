from __future__ import annotations

from app.models import MarketResearchOutput, ProductSpec
from app.services.llm import LLMService


class ProductGeneratorAgent:
    def __init__(self, llm_service: LLMService) -> None:
        self.llm_service = llm_service

    def run(self, market: MarketResearchOutput, use_llm: bool = False) -> ProductSpec:
        base = self._deterministic_spec(market)
        if not (use_llm and self.llm_service.available()):
            return base

        prompt = (
            "You are a startup product strategist.\n"
            f"Topic: {market.topic}\n"
            f"Top problem: {market.recommended_problem}\n"
            "Return JSON with keys: product_name, ideal_customer_profile, one_liner, features (array 4 items), "
            "pricing_tiers (starter,growth,scale numbers), landing_page_markdown, backend_scaffold_plan (array 5)."
        )
        generated = self.llm_service.generate_json(prompt)
        if not generated:
            return base

        try:
            return ProductSpec(
                product_name=str(generated.get("product_name", base.product_name)),
                ideal_customer_profile=str(
                    generated.get("ideal_customer_profile", base.ideal_customer_profile)
                ),
                one_liner=str(generated.get("one_liner", base.one_liner)),
                features=[str(x) for x in generated.get("features", base.features)][:6] or base.features,
                pricing_tiers={
                    "starter": float(generated.get("pricing_tiers", {}).get("starter", base.pricing_tiers["starter"])),
                    "growth": float(generated.get("pricing_tiers", {}).get("growth", base.pricing_tiers["growth"])),
                    "scale": float(generated.get("pricing_tiers", {}).get("scale", base.pricing_tiers["scale"])),
                },
                landing_page_markdown=str(generated.get("landing_page_markdown", base.landing_page_markdown)),
                backend_scaffold_plan=[
                    str(x) for x in generated.get("backend_scaffold_plan", base.backend_scaffold_plan)
                ][:8]
                or base.backend_scaffold_plan,
            )
        except (TypeError, ValueError):
            return base

    @staticmethod
    def _deterministic_spec(market: MarketResearchOutput) -> ProductSpec:
        product_name = ProductGeneratorAgent._topic_brand_name(market.topic)
        is_str = ProductGeneratorAgent._is_short_term_rental_topic(market.topic)
        if is_str:
            icp = "Professional short-term rental operators managing 10+ listings"
            one_liner = "AI Revenue Copilot for professional short-term rental operators."
            features = [
                "Cross-platform inbox and performance view (Airbnb + Booking.com + direct)",
                "Inquiry-to-booking probability scoring for every lead",
                "Review sentiment and ranking optimization recommendations",
                "Cancellation risk alerts with preventive actions",
            ]
            pricing_tiers = {"starter": 149.0, "growth": 299.0, "scale": 499.0}
        else:
            icp = "SMB operators with repeatable lead and follow-up workflows"
            one_liner = f"Automates pipeline ops for: {market.recommended_problem}"
            features = [
                "Unified lead intake and enrichment",
                "Auto-prioritized follow-up queue",
                "Conversion dashboard with bottleneck alerts",
                "CRM sync + webhook automation",
            ]
            pricing_tiers = {"starter": 49.0, "growth": 149.0, "scale": 399.0}
        landing_page_markdown = (
            f"## {one_liner}\n\n"
            "Stop losing revenue to manual operations.\n\n"
            "### Outcomes\n"
            "- Reduce response lag\n"
            "- Improve conversion rate\n"
            "- Centralize growth reporting\n"
        )
        backend_scaffold_plan = [
            "Create auth and organization model",
            "Implement lead ingestion REST endpoints",
            "Build workflow engine for follow-up automation",
            "Add event tracking for funnel analytics",
            "Expose admin dashboard APIs",
        ]
        return ProductSpec(
            product_name=product_name,
            ideal_customer_profile=icp,
            one_liner=one_liner,
            features=features,
            pricing_tiers=pricing_tiers,
            landing_page_markdown=landing_page_markdown,
            backend_scaffold_plan=backend_scaffold_plan,
        )

    @staticmethod
    def _topic_brand_name(topic: str) -> str:
        words = [w for w in topic.replace("/", " ").replace("-", " ").split() if w.isalpha() or w.isalnum()]
        if not words:
            return "InsightPilot AI"
        picks = words[:2]
        merged = "".join(part.capitalize() for part in picks)
        if len(merged) < 5:
            merged = f"{merged}Pilot"
        return f"{merged} AI"

    @staticmethod
    def _is_short_term_rental_topic(topic: str) -> bool:
        lowered = topic.lower()
        tokens = ("airbnb", "booking.com", "short-term rental", "vacation rental", "host")
        return any(token in lowered for token in tokens)
