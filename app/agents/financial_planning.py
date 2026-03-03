from __future__ import annotations

from app.models import AnalyticsOutput, FinancialPlan, ProductSpec


class FinancialPlanningAgent:
    def run(self, analytics: AnalyticsOutput, product: ProductSpec, budget_usd: float) -> FinancialPlan:
        mrr_start = analytics.funnel_metrics["paid_conversions"] * product.pricing_tiers["growth"]
        churn = 0.08
        growth = 0.12
        monthly_projection: list[dict[str, float]] = []
        mrr = mrr_start
        opex = budget_usd + 3000.0

        break_even_month = 0
        for month in range(1, 13):
            mrr = mrr * (1 + growth - churn)
            profit = mrr - opex
            monthly_projection.append(
                {
                    "month": float(month),
                    "mrr_usd": round(mrr, 2),
                    "opex_usd": round(opex, 2),
                    "profit_usd": round(profit, 2),
                }
            )
            if profit > 0 and break_even_month == 0:
                break_even_month = month

        assumptions = {
            "monthly_churn": churn,
            "net_monthly_growth": growth - churn,
            "average_plan_price_usd": product.pricing_tiers["growth"],
            "base_opex_usd": opex,
            "benchmark_signup_rate": analytics.benchmark_used["signup_rate"],
            "benchmark_paid_rate": analytics.benchmark_used["paid_rate"],
        }

        runway_months = int(max(3, 18 - budget_usd / 500))
        return FinancialPlan(
            assumptions=assumptions,
            monthly_projection=monthly_projection,
            break_even_month=break_even_month,
            runway_months=runway_months,
        )
