from __future__ import annotations

from app.models import EvidenceQuote, MarketResearchOutput, ProblemSignal
from app.services.trends import TrendDiscoveryService


class MarketResearchAgent:
    def __init__(self, trends: TrendDiscoveryService) -> None:
        self.trends = trends

    def run(self, topic: str, target_region: str) -> MarketResearchOutput:
        trend_items = self.trends.discover(topic=topic, target_region=target_region)
        if not trend_items:
            return MarketResearchOutput(
                topic=topic,
                signals=[],
                evidence_quotes=[],
                sources_used=[],
                validation_status="insufficient_evidence",
                real_signal_count=0,
                tam_hint_usd=0.0,
                recommended_problem="Insufficient real demand evidence for this exact topic.",
                confidence=0.0,
            )

        signals = [
            ProblemSignal(
                problem=item.problem,
                source=item.source,
                evidence_snippet=item.evidence_snippet,
                evidence_url=item.evidence_url,
                mentions=item.mentions,
                demand_score=item.demand_score,
            )
            for item in trend_items
        ]
        evidence_quotes = [
            EvidenceQuote(
                quote=signal.evidence_snippet,
                source=signal.source,
                url=signal.evidence_url,
            )
            for signal in signals[:5]
            if signal.evidence_snippet
        ]

        best = max(signals, key=lambda s: s.demand_score)
        mentions_sum = sum(s.mentions for s in signals)
        tam_hint_usd = 10_000_000 + 2_500_000 * mentions_sum * best.demand_score
        confidence = round(best.demand_score, 2)
        validation_status = "validated" if mentions_sum >= 6 and confidence >= 0.55 else "weak_signal"

        return MarketResearchOutput(
            topic=topic,
            signals=signals,
            evidence_quotes=evidence_quotes,
            sources_used=sorted({signal.source for signal in signals}),
            validation_status=validation_status,
            real_signal_count=len(signals),
            tam_hint_usd=round(tam_hint_usd, 2),
            recommended_problem=best.problem,
            confidence=confidence,
        )
