"""Live check of POST /api/analyze/stream. Usage: python smoke_analysis_stream.py [period]"""

import json
import sys
import urllib.request

from smoke_common import BASE_URL, REQUEST_TIMEOUT_SECONDS

period = sys.argv[1] if len(sys.argv) > 1 else "1y"
request = urllib.request.Request(
    f"{BASE_URL}/api/analyze/stream",
    data=json.dumps({"period": period}).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
    event_name = ""
    for raw_line in response:
        line = raw_line.decode().rstrip("\n")
        if line.startswith("event: "):
            event_name = line.removeprefix("event: ")
        elif line.startswith("data: "):
            data = json.loads(line.removeprefix("data: "))
            if event_name == "status":
                print(f"[{data['type']}] {data['message']}")
            elif event_name == "artifact":
                print(f"  file: {data['filename']}")
            else:
                print(f"{event_name.upper()}: success={data['success']} {data['responseDetails']['message']}")
                overview = data["otherData"].get("ai_overview")
                if overview:
                    print(f"  AI overview: {overview['status']}")
