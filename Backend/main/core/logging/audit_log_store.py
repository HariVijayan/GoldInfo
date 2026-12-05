"""
Audit log: a queryable record of every API request, kept in SQLite.

The system log answers "what is the server doing". The audit log answers
"who asked for what, when, and what happened". One row is stored per
request with the route, the sanitized inputs, the outcome and the timing.

Writing a row must never break a request, so failures are logged and
swallowed. Each write opens its own short-lived connection, which keeps the
store safe to use from the server's worker threads.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger("goldinfo.audit")

_CREATE_TABLE_STATEMENT = """
CREATE TABLE IF NOT EXISTS request_audit_log (
    audit_log_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id      TEXT    NOT NULL,
    occurred_at     TEXT    NOT NULL,
    http_method     TEXT    NOT NULL,
    route_path      TEXT    NOT NULL,
    query_string    TEXT    NOT NULL,
    client_address  TEXT    NOT NULL,
    user_agent      TEXT    NOT NULL,
    request_inputs  TEXT    NOT NULL,
    status_code     INTEGER NOT NULL,
    duration_ms     REAL    NOT NULL
)
"""

_CREATE_INDEX_STATEMENT = (
    "CREATE INDEX IF NOT EXISTS request_audit_log_request_id "
    "ON request_audit_log (request_id)"
)

_INSERT_STATEMENT = """
INSERT INTO request_audit_log (
    request_id, occurred_at, http_method, route_path, query_string,
    client_address, user_agent, request_inputs, status_code, duration_ms
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

MAXIMUM_USER_AGENT_CHARACTERS = 300


@dataclass(frozen=True)
class AuditRecord:
    request_id: str
    occurred_at: str
    http_method: str
    route_path: str
    query_string: str
    client_address: str
    user_agent: str
    request_inputs: str
    status_code: int
    duration_ms: float


class AuditLogStore:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        self._write_lock = threading.Lock()
        self._is_ready = False

    @property
    def is_ready(self) -> bool:
        return self._is_ready

    def initialize(self) -> bool:
        """Create the table if needed. Returns False when the file is unusable."""

        try:
            self._database_path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self._database_path)) as connection:
                connection.execute(_CREATE_TABLE_STATEMENT)
                connection.execute(_CREATE_INDEX_STATEMENT)
                connection.commit()
        except (OSError, sqlite3.Error) as exc:
            logger.warning(
                "Audit log disabled, could not prepare %s: %s",
                self._database_path,
                exc,
            )
            self._is_ready = False
            return False

        self._is_ready = True
        return True

    def record_request(self, audit_record: AuditRecord) -> bool:
        """Store one row. Never raises."""

        if not self._is_ready:
            return False

        try:
            with self._write_lock, closing(
                sqlite3.connect(self._database_path, timeout=5.0)
            ) as connection:
                connection.execute(
                    _INSERT_STATEMENT,
                    (
                        audit_record.request_id,
                        audit_record.occurred_at,
                        audit_record.http_method,
                        audit_record.route_path,
                        audit_record.query_string,
                        audit_record.client_address,
                        audit_record.user_agent[:MAXIMUM_USER_AGENT_CHARACTERS],
                        audit_record.request_inputs,
                        audit_record.status_code,
                        audit_record.duration_ms,
                    ),
                )
                connection.commit()
        except sqlite3.Error as exc:
            logger.warning("Could not write the audit record: %s", exc)
            return False
        return True

    def fetch_recent_records(self, limit: int = 50) -> list[dict]:
        """Newest rows first. For diagnostics and tests."""

        if not self._is_ready:
            return []

        with closing(sqlite3.connect(self._database_path)) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT * FROM request_audit_log "
                "ORDER BY audit_log_id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]
