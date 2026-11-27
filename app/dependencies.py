from functools import lru_cache
from fastapi import Depends
from .config import settings
from .services.ollama_client import OllamaClient

@lru_cache
def _build_client() -> OllamaClient:
    return OllamaClient(settings.ollama_url)

def get_ollama() -> OllamaClient:
    return _build_client()
