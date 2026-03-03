from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from app.services.http_client import HttpClient


class LLMService:
    """Optional LLM service.

    Free/local-first:
    - ollama (local, no key)
    - huggingface inference (free tier token optional)
    """

    def __init__(self) -> None:
        env = self._load_dotenv()
        self.provider = self._env("LLM_PROVIDER", "none", env).strip().lower()
        self.model = self._env("LLM_MODEL", "llama3.1:8b", env).strip()
        self.ollama_url = self._env("OLLAMA_URL", "http://localhost:11434", env).strip().rstrip("/")
        self.hf_token = self._env("HUGGINGFACE_API_TOKEN", "", env).strip()
        self.http = HttpClient(timeout_sec=25)

    def available(self) -> bool:
        if self.provider == "ollama":
            return True
        if self.provider == "huggingface":
            return bool(self.hf_token)
        return False

    def generate_json(self, prompt: str) -> dict[str, Any] | None:
        raw = self.generate_text(prompt + "\nReturn valid JSON only.")
        if not raw:
            return None
        try:
            start = raw.find("{")
            end = raw.rfind("}")
            if start == -1 or end == -1:
                return None
            return json.loads(raw[start : end + 1])
        except (json.JSONDecodeError, ValueError):
            return None

    def generate_text(self, prompt: str) -> str | None:
        if self.provider == "ollama":
            return self._ollama_generate(prompt)
        if self.provider == "huggingface" and self.hf_token:
            return self._huggingface_generate(prompt)
        return None

    def _ollama_generate(self, prompt: str) -> str | None:
        import urllib.request

        url = f"{self.ollama_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
                return str(data.get("response", "")).strip() or None
        except Exception:
            return None

    @staticmethod
    def _load_dotenv() -> dict[str, str]:
        dotenv_path = Path(".env")
        if not dotenv_path.exists():
            return {}
        values: dict[str, str] = {}
        for raw in dotenv_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip("'").strip('"')
        return values

    @staticmethod
    def _env(key: str, default: str, dotenv_values: dict[str, str]) -> str:
        from_os = os.getenv(key)
        if from_os is not None:
            return from_os
        return dotenv_values.get(key, default)

    def _huggingface_generate(self, prompt: str) -> str | None:
        import urllib.request

        url = f"https://api-inference.huggingface.co/models/{self.model}"
        req = urllib.request.Request(
            url,
            data=json.dumps({"inputs": prompt, "options": {"wait_for_model": True}}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.hf_token}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as response:
                data = json.loads(response.read().decode("utf-8"))
                if isinstance(data, list) and data:
                    return str(data[0].get("generated_text", "")).strip() or None
                if isinstance(data, dict):
                    return str(data.get("generated_text", "")).strip() or None
                return None
        except Exception:
            return None
