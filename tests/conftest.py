import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_ollama
from app.services.ollama_client import OllamaClient

class FakeOllama(OllamaClient):
    """Подменяет сеть фейковыми ответами — тесты не требуют запущенного Ollama."""
    async def health(self): return True
    async def list_models(self): return ["llama3:8b", "qwen2.5:7b"]
    async def chat(self, payload): return {"message": {"content": f"echo: {payload['messages'][-1]['content']}"}}

@pytest.fixture
def client():
    app.dependency_overrides[get_ollama] = lambda: FakeOllama("fake")
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
