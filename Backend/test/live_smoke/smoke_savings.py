"""Live check of POST /api/savings. Usage: python smoke_savings.py [start_date]"""

import sys

from smoke_common import post_json, print_outcome

start_date = sys.argv[1] if len(sys.argv) > 1 else "2015-01-01"
print_outcome(*post_json("/api/savings", {"start_date": start_date}))
