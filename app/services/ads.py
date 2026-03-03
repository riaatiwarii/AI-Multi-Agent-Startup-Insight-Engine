from __future__ import annotations


class AdsService:
    """Ad platform abstraction.

    Replace with Meta/Google/LinkedIn APIs for real campaign creation.
    """

    def create_campaigns(self, channels: list[str], budget_split: dict[str, float]) -> list[dict[str, str | float]]:
        campaigns: list[dict[str, str | float]] = []
        for channel in channels:
            campaigns.append(
                {
                    "channel": channel,
                    "campaign_name": f"{channel}-intent-capture",
                    "daily_budget_usd": round(budget_split.get(channel, 0.0) / 30, 2),
                }
            )
        return campaigns
