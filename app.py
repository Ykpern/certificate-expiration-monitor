from datetime import datetime, timezone

def inspect(records, now=None, threshold=30):
    now = now or datetime.now(timezone.utc)
    out = []
    for r in records:
        expiry = datetime.fromisoformat(r['not_after'].replace('Z', '+00:00'))
        days = (expiry - now).days
        out.append({'name': r['name'], 'days_remaining': days, 'status': 'expired' if expiry <= now else 'expiring' if days <= threshold else 'ok'})
    return sorted(out, key=lambda r: r['days_remaining'])
if __name__ == '__main__':
    import json
    print(json.dumps(inspect([{'name': 'example', 'not_after': '2027-02-01T00:00:00Z'}]), indent=2))
