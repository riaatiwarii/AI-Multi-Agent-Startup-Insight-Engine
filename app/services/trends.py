from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from app.services.http_client import HttpClient


@dataclass
class TrendItem:
    problem: str
    source: str
    evidence_snippet: str
    evidence_url: str | None
    mentions: int
    demand_score: float


class TrendDiscoveryService:
    """Free-source trend discovery using public endpoints.

    Sources:
    - Reddit public JSON search
    - Hacker News Algolia API
    """

    def __init__(self) -> None:
        self.http = HttpClient(timeout_sec=10)

    def discover(self, topic: str, target_region: str) -> list[TrendItem]:
        documents: list[dict[str, str | int | None]] = []
        documents.extend(self._reddit_docs(topic))
        documents.extend(self._hn_docs(topic))
        if not documents:
            return []

        extracted = self._extract_problem_signals(topic, documents)
        return extracted

    def _reddit_docs(self, topic: str) -> list[dict[str, str | int | None]]:
        query = self.http.urlencode(topic)
        url = (
            "https://www.reddit.com/search.json"
            f"?q={query}&sort=hot&limit=20&t=month"
        )
        payload = self.http.get_json(
            url,
            headers={
                "User-Agent": "StartupInABox/1.0 (market-research; +local-project)",
            },
        )
        if not payload:
            return []
        children = payload.get("data", {}).get("children", [])
        docs: list[dict[str, str | int | None]] = []
        for item in children:
            data = item.get("data", {})
            title = str(data.get("title", "")).strip()
            body = str(data.get("selftext", "")).strip()
            text = " ".join([title, body]).strip()
            if not text:
                continue
            docs.append(
                {
                    "text": text[:500],
                    "url": f"https://reddit.com{data.get('permalink', '')}",
                    "engagement": int(data.get("ups", 0)) + int(data.get("num_comments", 0)),
                    "source": "reddit",
                }
            )
        return docs

    def _hn_docs(self, topic: str) -> list[dict[str, str | int | None]]:
        query = self.http.urlencode(topic)
        url = f"https://hn.algolia.com/api/v1/search?query={query}&tags=story&hitsPerPage=20"
        payload = self.http.get_json(url)
        if not payload:
            return []
        hits = payload.get("hits", [])
        docs: list[dict[str, str | int | None]] = []
        for hit in hits:
            title = str(hit.get("title", "")).strip()
            story_text = str(hit.get("story_text", "")).strip()
            text = " ".join([title, story_text]).strip()
            if not text:
                continue
            hn_url = str(hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}")
            docs.append(
                {
                    "text": text[:500],
                    "url": hn_url,
                    "engagement": int(hit.get("points", 0)) + int(hit.get("num_comments", 0)),
                    "source": "hackernews",
                }
            )
        return docs

    def _extract_problem_signals(
        self,
        topic: str,
        docs: Iterable[dict[str, str | int | None]],
    ) -> list[TrendItem]:
        display_topic = self._display_topic(topic)
        patterns = {
            "Lead quality is inconsistent": ["low quality leads", "unqualified", "bad leads", "spam leads"],
            "Follow-up speed is too slow": ["slow response", "follow up", "missed reply", "delay response"],
            "Tooling is fragmented": ["too many tools", "fragmented", "multiple dashboards", "spreadsheet"],
            "Attribution is unclear": ["attribution", "which channel", "roas unclear", "can't track"],
            "Manual workflows waste time": ["manual", "copy paste", "repetitive task", "time-consuming"],
        }

        topic_tokens = [t for t in self._normalize_topic(topic).split(" ") if len(t) > 2]
        counts: Counter[str] = Counter()
        best_doc: dict[str, dict[str, str | int | None]] = {}
        max_mentions = 1

        for doc in docs:
            text = self._normalize_topic(str(doc.get("text", "")))
            if topic_tokens and not any(token in text for token in topic_tokens):
                continue
            for problem, terms in patterns.items():
                if any(term in text for term in terms):
                    weight = max(1, int(doc.get("engagement", 0)) // 15)
                    counts[problem] += weight
                    if problem not in best_doc or int(doc.get("engagement", 0)) > int(best_doc[problem].get("engagement", 0)):
                        best_doc[problem] = doc
                    max_mentions = max(max_mentions, counts[problem])

        items: list[TrendItem] = []
        for problem, mentions in counts.most_common(5):
            doc = best_doc.get(problem, {})
            score = min(0.95, 0.35 + (mentions / max_mentions) * 0.6)
            items.append(
                TrendItem(
                    problem=f"{display_topic}: {problem.lower()}",
                    source=f"free-web:{doc.get('source', 'aggregated')}",
                    evidence_snippet=str(doc.get("text", ""))[:180],
                    evidence_url=str(doc.get("url")) if doc.get("url") else None,
                    mentions=mentions,
                    demand_score=round(score, 2),
                )
            )
        return items

    @staticmethod
    def _normalize_topic(value: str) -> str:
        normalized = value.lower().strip()
        normalized = normalized.replace("air bnb", "airbnb").replace("air-bnb", "airbnb")
        normalized = re.sub(r"\s+", " ", normalized)
        return normalized

    @staticmethod
    def _display_topic(value: str) -> str:
        parts = value.split()
        normalized_parts: list[str] = []
        for part in parts:
            p = part.lower()
            if p in {"airbnb", "airbnb,", "airbnb."}:
                normalized_parts.append(part.replace("AirBnb", "Airbnb").replace("airbnb", "Airbnb"))
            else:
                normalized_parts.append(part)
        joined = " ".join(normalized_parts).replace("AirBnb", "Airbnb").replace("air bnb", "Airbnb")
        return joined
