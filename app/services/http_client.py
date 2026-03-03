from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class HttpClient:
    def __init__(self, timeout_sec: int = 10) -> None:
        self.timeout_sec = timeout_sec
        self._ssl_context = ssl.create_default_context()

    def get_json(self, url: str, headers: dict[str, str] | None = None) -> dict[str, Any] | None:
        req = urllib.request.Request(url, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec, context=self._ssl_context) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError):
            return None

    @staticmethod
    def urlencode(value: str) -> str:
        return urllib.parse.quote_plus(value)
