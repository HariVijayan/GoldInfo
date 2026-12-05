"""Live check of POST /api/savings/monthly. Usage: python smoke_savings_monthly.py [start_date]"""

import sys

from smoke_common import post_json, print_outcome

start_date = sys.argv[1] if len(sys.argv) > 1 else "2015-01-01"
print_outcome(*post_json("/api/savings/monthly", {"start_date": start_date}))
