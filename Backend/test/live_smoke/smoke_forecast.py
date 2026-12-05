"""Live check of POST /api/forecast. Usage: python smoke_forecast.py [horizon_weeks]"""

import sys

from smoke_common import post_json, print_outcome

horizon_weeks = int(sys.argv[1]) if len(sys.argv) > 1 else 26
print_outcome(*post_json("/api/forecast", {"horizon_weeks": horizon_weeks, "frequency": "weekly"}))
