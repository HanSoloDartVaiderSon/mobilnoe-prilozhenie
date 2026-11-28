"""Клиент Ollama: стриминг чата по SSE и работа с моделями."""
import json
from typing import AsyncIterator
import httpx
from fastapi import HTTPException

class OllamaClient:
    def __init__(self, base_url: str, timeout: float = 120.0):
        self.base = base_url.rstrip("/")
        self._timeout = timeout

    async def health(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=3) as c:
                r = await c.get(f"{self.base}/api/tags")
                return r.status_code == 200
        except httpx.HTTPError:
            return False

    async def list_models(self) -> list[str]:
        try:
            async with httpx.AsyncClient(timeout=5) as c:
                r = await c.get(f"{self.base}/api/tags")
                r.raise_for_status()
                return [m["name"] for m in r.json().get("models", [])]
        except httpx.HTTPError:
            raise HTTPException(502, "Ollama недоступен. Запустите Ollama и убедитесь, что модели скачаны.")

    async def chat(self, payload: dict) -> dict:
        payload = {**payload, "stream": False}
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as c:
                r = await c.post(f"{self.base}/api/chat", json=payload)
                if r.status_code != 200:
                    raise HTTPException(502, f"Ollama error: {r.text[:200]}")
                return r.json()
        except httpx.HTTPError:
            raise HTTPException(502, "Ollama недоступен. Запустите Ollama и убедитесь, что модели скачаны.")

    async def chat_stream(self, payload: dict) -> AsyncIterator[str]:
        """Yield только текст ответа, по кусочку на каждое событие SSE."""
        payload = {**payload, "stream": True}
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as c:
                async with c.stream("POST", f"{self.base}/api/chat", json=payload) as r:
                    if r.status_code != 200:
                        raise HTTPException(502, "Ollama unavailable")
                    async for line in r.aiter_lines():
                        if not line.strip():
                            continue
                        chunk = json.loads(line)
                        piece = chunk.get("message", {}).get("content", "")
                        if piece:
                            yield piece
                        if chunk.get("done"):
                            break
        except httpx.HTTPError:
            raise HTTPException(502, "Ollama недоступен. Запустите Ollama и убедитесь, что модели скачаны.")
