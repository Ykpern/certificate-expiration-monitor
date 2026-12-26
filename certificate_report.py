"""Analyze an inventory at a reproducible reference time, group certificate status, and create a prioritized renewal schedule."""
from datetime import datetime
from collections import Counter
from certificate_inspector import inspect

def base_run(data):
    now = datetime.fromisoformat(data['now'].replace('Z', '+00:00'))
    rows = inspect(data['certificates'], now, data.get('threshold', 30))
    counts = Counter((r['status'] for r in rows))
    actions = [{'name': r['name'], 'priority': 'immediate' if r['status'] == 'expired' else 'schedule', 'days_remaining': r['days_remaining']} for r in rows if r['status'] != 'ok']
    return {'inventory': rows, 'counts': dict(counts), 'renewal_plan': actions}


from renewal_planner import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
