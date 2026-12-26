from certificate_inspector import inspect
from datetime import datetime, timezone
r = inspect([{'name': 'a', 'not_after': '2026-01-05T00:00:00Z'}, {'name': 'b', 'not_after': '2025-12-01T00:00:00Z'}], datetime(2026, 1, 1, tzinfo=timezone.utc))
assert [x['status'] for x in r] == ['expired', 'expiring']
print('Expiry tests passed')
