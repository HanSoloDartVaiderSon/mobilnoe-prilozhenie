from fastapi.testclient import TestClient

def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "ollama": True}

def test_models(client: TestClient):
    r = client.get("/api/models")
    assert r.status_code == 200
    assert "llama3:8b" in r.json()["models"]

def test_chat_echo(client: TestClient):
    r = client.post("/api/chat", json={
        "model": "llama3:8b",
        "messages": [{"role": "user", "content": "ping"}]})
    assert r.status_code == 200
    assert r.json()["reply"] == "echo: ping"

def test_chat_validation(client: TestClient):
    # пустые messages -> 422
    r = client.post("/api/chat", json={"model": "llama3:8b", "messages": []})
    assert r.status_code == 422

def test_chat_uses_non_streaming(monkeypatch):
    # не-стриминговый чат должен явно просить у Ollama ответ одним JSON,
    # иначе Ollama шлёт поток NDJSON и r.json() падает на реальной модели
    from app.services.ollama_client import OllamaClient
    sent = {}

    class FakeResp:
        status_code = 200
        def json(self): return {"message": {"content": "ok"}}

    class FakeAsyncClient:
        def __init__(self, *a, **k): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, url, json=None):
            sent["url"] = url
            sent["payload"] = json
            return FakeResp()

    monkeypatch.setattr("app.services.ollama_client.httpx.AsyncClient", FakeAsyncClient)
    c = OllamaClient("http://ollama:11434")
    result = await_call(c.chat({"model": "llama3:8b", "messages": []}))
    assert result["message"]["content"] == "ok"
    assert sent["url"] == "http://ollama:11434/api/chat"
    assert sent["payload"].get("stream") is False

def await_call(coro):
    import asyncio
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

def test_transcribe_rejects_bad_format(client: TestClient):
    r = client.post("/api/transcribe", files={"file": ("x.txt", b"hi", "text/plain")})
    assert r.status_code == 415
