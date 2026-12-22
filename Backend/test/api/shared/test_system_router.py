from types import SimpleNamespace

from main.core.llm import model_pipelines as registry


def test_health_reports_the_service_in_the_standard_format(api_client):
    response = api_client.get("/api/health")
    body = response.json()

    assert response.status_code == 200 and body["success"] is True
    assert body["otherData"]["status"] == "ok"
    assert body["otherData"]["service"] == "Gold Trends API"
    assert body["responseDetails"]["code"] == "HEALTH_OK"


def test_models_are_listed_in_the_standard_format(api_client, monkeypatch):
    class Client:
        def list(self):
            return SimpleNamespace(models=[SimpleNamespace(model="qwen2.5:1.5b", size=1)])

        def show(self, model_id):
            return SimpleNamespace(capabilities=["completion"], details=None)

    monkeypatch.setattr(registry, "build_ollama_client", lambda: Client())

    body = api_client.get("/api/models").json()

    assert body["success"] is True
    assert body["otherData"]["models"][0]["model_id"] == "qwen2.5:1.5b"
    assert "supports_tool_calling" not in body["otherData"]["models"][0]
    assert body["otherData"]["providers"][0]["is_reachable"] is True


def test_an_unreachable_provider_is_still_a_successful_answer(api_client, monkeypatch):
    class Client:
        def list(self):
            raise ConnectionError("down")

    monkeypatch.setattr(registry, "build_ollama_client", lambda: Client())

    body = api_client.get("/api/models").json()

    assert body["success"] is True and body["otherData"]["models"] == []
    assert body["otherData"]["providers"][0]["is_reachable"] is False
