from main.core.logging.audit_log_store import AuditLogStore, AuditRecord


def _record(request_id="req-1", status_code=200):
    return AuditRecord(
        request_id=request_id,
        occurred_at="2026-11-22T10:00:00+00:00",
        http_method="POST",
        route_path="/api/forecast",
        query_string="",
        client_address="127.0.0.1",
        user_agent="test-agent",
        request_inputs='{"body":{"horizon_weeks":26}}',
        status_code=status_code,
        duration_ms=12.5,
    )


def test_records_are_stored_and_read_back_newest_first(tmp_path):
    store = AuditLogStore(tmp_path / "logs" / "audit.sqlite3")
    assert store.initialize() is True

    assert store.record_request(_record("req-1")) is True
    assert store.record_request(_record("req-2", status_code=422)) is True
    rows = store.fetch_recent_records()

    assert [row["request_id"] for row in rows] == ["req-2", "req-1"]
    assert rows[0]["status_code"] == 422
    assert rows[1]["request_inputs"] == '{"body":{"horizon_weeks":26}}'


def test_an_uninitialised_store_ignores_writes_without_raising(tmp_path):
    store = AuditLogStore(tmp_path / "audit.sqlite3")

    assert store.record_request(_record()) is False
    assert store.fetch_recent_records() == []


def test_an_unusable_database_path_disables_the_store(tmp_path):
    blocking_file = tmp_path / "file"
    blocking_file.write_text("x")
    store = AuditLogStore(blocking_file / "audit.sqlite3")

    assert store.initialize() is False
    assert store.is_ready is False


def test_a_long_user_agent_is_truncated(tmp_path):
    store = AuditLogStore(tmp_path / "audit.sqlite3")
    store.initialize()
    long_agent = AuditRecord(**{**_record().__dict__, "user_agent": "a" * 1000})

    store.record_request(long_agent)

    assert len(store.fetch_recent_records()[0]["user_agent"]) == 300
