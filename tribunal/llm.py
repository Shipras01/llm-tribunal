import os
import time

import httpx


class LLMError(RuntimeError):
    pass


class LLM:
    """Minimal client for any OpenAI-compatible chat API (Groq by default)."""

    def __init__(self):
        self.key = os.getenv("LLM_API_KEY")
        self.base = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
        self.model = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
        if not self.key:
            raise LLMError("Set the LLM_API_KEY environment variable first.")

    def __call__(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        for attempt in range(4):
            try:
                r = httpx.post(
                    f"{self.base}/chat/completions",
                    headers={"Authorization": f"Bearer {self.key}"},
                    json=payload,
                    timeout=60,
                )
            except httpx.HTTPError as e:
                raise LLMError(f"Network error: {e}") from e
            if r.status_code == 429 and attempt < 3:  # free tiers rate-limit often
                time.sleep(15 * (attempt + 1))
                continue
            if r.is_error:
                raise LLMError(f"API error {r.status_code}: {r.text[:200]}")
            return r.json()["choices"][0]["message"]["content"]
