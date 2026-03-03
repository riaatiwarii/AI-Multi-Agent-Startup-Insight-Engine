from __future__ import annotations

from app.models import MarketingPlan, ProductSpec
from app.services.ads import AdsService


class MarketingAgent:
    def __init__(self, ads_service: AdsService) -> None:
        self.ads_service = ads_service

    def run(self, product: ProductSpec, budget_usd: float, target_region: str) -> MarketingPlan:
        region = target_region.strip().upper()
        if region in {"IN", "INDIA"}:
            channels = ["google", "meta", "youtube"]
            budget_split = {
                "google": round(budget_usd * 0.45, 2),
                "meta": round(budget_usd * 0.35, 2),
                "youtube": round(budget_usd * 0.2, 2),
            }
        else:
            channels = ["google", "linkedin", "meta"]
            budget_split = {
                "google": round(budget_usd * 0.5, 2),
                "linkedin": round(budget_usd * 0.3, 2),
                "meta": round(budget_usd * 0.2, 2),
            }
        ad_creatives = [
            f"{product.product_name}: increase occupancy and booking conversion.",
            f"{product.product_name}: prioritize high-probability inquiries automatically.",
            f"{product.product_name}: improve ranking with review and response intelligence.",
        ]
        initial_campaigns = self.ads_service.create_campaigns(channels=channels, budget_split=budget_split)

        return MarketingPlan(
            channels=channels,
            ad_creatives=ad_creatives,
            initial_campaigns=initial_campaigns,
            budget_split=budget_split,
        )
