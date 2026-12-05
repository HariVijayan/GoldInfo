"""
Shared helpers for the live smoke scripts.

These scripts call a RUNNING server (uvicorn main.app:app) and the real
market data and model. They are for manual checks, not unit tests, so they
are not named test_*.py and pytest does not collect them.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 360


def post_json(route: str, payload: dict) -> tuple[int, dict]:
    request = urllib.request.Request(
        f"{BASE_URL}{route}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())
    except urllib.error.URLError as error:
        sys.exit(f"Could not reach {BASE_URL}. Start the server first. ({error.reason})")


def print_outcome(status_code: int, body: dict) -> None:
    details = body["responseDetails"]
    print(f"HTTP {status_code}  success={body['success']}  code={details['code']}  request={details['requestId']}")
    for error in body["errors"]:
        print(f"  error: {error['message']}")

    other_data = body.get("otherData", {})
    overview = other_data.get("ai_overview")
    if overview:
        print(f"  AI overview: {overview['status']}" + (f" ({overview['message']})" if overview["message"] else ""))
        for view_name, text in overview["views"].items():
            print(f"  [{view_name.upper()}] {text}")
    metadata = other_data.get("metadata")
    if metadata:
        print(f"  files: {', '.join(file['filename'] for file in metadata['files'])}")
