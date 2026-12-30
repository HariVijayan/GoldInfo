from fastapi import FastAPI
from fastapi.testclient import TestClient

from main.core.security import rate_limit_middleware as limits


def _client(**options):
    application = FastAPI()

    @application.get("/read")
    def read():
        return {}

    @application.post("/run")
    def run():
        return {}

    options = {"runs_per_minute": 2, "lookups_per_minute": 3, **options}
    application.add_middleware(limits.RateLimitMiddleware, **options)
    return TestClient(application, client=("10.0.0.1", 5000))


def test_runs_and_lookups_are_limited_separately():
    client = _client()

    assert [client.post("/run").status_code for _ in range(3)] == [200, 200, 429]
    assert [client.get("/read").status_code for _ in range(4)] == [200, 200, 200, 429]


def test_a_refusal_says_when_to_retry_in_the_standard_shape():
    client = _client(runs_per_minute=1)
    client.post("/run")

    response = client.post("/run")

    assert 1 <= int(response.headers["retry-after"]) <= 60
    assert response.json()["success"] is False
    assert response.json()["errors"][0]["code"] == limits.RATE_LIMITED_CODE


def test_the_window_slides(monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(limits.time, "monotonic", lambda: clock[0])
    client = _client(runs_per_minute=1)

    assert client.post("/run").status_code == 200
    clock[0] += 59
    assert client.post("/run").status_code == 429
    clock[0] += 2
    assert client.post("/run").status_code == 200


def test_a_forwarded_address_is_ignored_from_an_untrusted_caller():
    client = _client(runs_per_minute=1)

    codes = [
        client.post("/run", headers={"X-Forwarded-For": f"1.1.1.{i}"}).status_code
        for i in range(2)
    ]

    assert codes == [200, 429]


def test_a_trusted_proxy_names_the_caller_and_spoofed_entries_are_ignored():
    client = _client(runs_per_minute=1, trusted_proxy_ips=("10.0.0.1",))

    def post(forwarded):
        return client.post("/run", headers={"X-Forwarded-For": forwarded}).status_code

    assert post("2.2.2.2") == 200
    assert post("3.3.3.3") == 200
    assert post("9.9.9.9, 2.2.2.2") == 429  # the left entry is the caller's own claim


def test_the_memory_of_callers_is_bounded(monkeypatch):
    monkeypatch.setattr(limits, "MAXIMUM_TRACKED_CALLERS", 5)
    middleware = limits.RateLimitMiddleware(None, 10, 10)

    for number in range(50):
        middleware._register_request(f"caller-{number}", True)

    assert len(middleware._request_times) == 5
