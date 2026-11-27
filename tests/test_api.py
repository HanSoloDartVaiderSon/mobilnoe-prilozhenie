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

def test_transcribe_rejects_bad_format(client: TestClient):
    r = client.post("/api/transcribe", files={"file": ("x.txt", b"hi", "text/plain")})
    assert r.status_code == 415
