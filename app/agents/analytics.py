from __future__ import annotations

from app.models import AnalyticsOutput, MarketingPlan


class AnalyticsAgent:
    def run(self, marketing: MarketingPlan, target_region: str, evidence_strength: str) -> AnalyticsOutput:
        spend = sum(marketing.budget_split.values())
        cpc, signup_rate, paid_rate = self._benchmarks(target_region=target_region, evidence_strength=evidence_strength)
        clicks = max(spend / cpc, 1.0)
        signups = max(clicks * signup_rate, 1.0)
        paid = max(signups * paid_rate, 1.0)

        funnel = {
            "ad_spend_usd": round(spend, 2),
            "clicks": round(clicks, 2),
            "signups": round(signups, 2),
            "paid_conversions": round(paid, 2),
            "signup_rate": round(signups / clicks, 4),
            "paid_rate": round(paid / signups, 4),
        }
        benchmark_used = {
            "cpc_usd": round(cpc, 2),
            "signup_rate": signup_rate,
            "paid_rate": paid_rate,
        }
        bottlenecks = ["Signup to paid conversion is the primary risk in cold traffic."]
        recommendations = [
            "Add vertical-specific case studies and performance benchmarks above the fold.",
            "Run assisted onboarding and activation nudges in first 7 days.",
            "Retarget high-intent visitors who viewed pricing but did not start trial.",
        ]
        return AnalyticsOutput(
            funnel_metrics=funnel,
            benchmark_used=benchmark_used,
            bottlenecks=bottlenecks,
            recommendations=recommendations,
        )

    @staticmethod
    def _benchmarks(target_region: str, evidence_strength: str) -> tuple[float, float, float]:
        region = target_region.strip().upper()
        if region in {"IN", "INDIA"}:
            cpc = 0.55
            signup_rate = 0.04
            paid_rate = 0.07
        else:
            cpc = 1.2
            signup_rate = 0.06
            paid_rate = 0.1

        if evidence_strength == "insufficient_evidence":
            signup_rate *= 0.7
            paid_rate *= 0.75
        elif evidence_strength == "weak_signal":
            signup_rate *= 0.85
            paid_rate *= 0.85
        return cpc, signup_rate, paid_rate
