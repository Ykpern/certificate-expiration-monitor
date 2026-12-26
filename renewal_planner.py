"""Expiry-aware renewal schedule with overdue and deadline groups."""

from datetime import datetime,timedelta

def analyze(data):
    now=datetime.fromisoformat(data["now"].replace("Z","+00:00"))
    threshold=data["threshold"]
    schedule=[]
    for certificate in data["certificates"]:
        expiry=datetime.fromisoformat(certificate["not_after"].replace("Z","+00:00"))
        seconds=(expiry-now).total_seconds()
        days=seconds/86400
        deadline=expiry-timedelta(days=threshold)
        schedule.append({"name":certificate["name"],"days_remaining":round(days,2),
                         "priority":"expired" if days<=0 else "due" if deadline<=now else "scheduled",
                         "renew_by":deadline.isoformat()})
    schedule.sort(key=lambda x:x["days_remaining"])
    return {"renewals":schedule,"immediate":sum(x["priority"]!="scheduled" for x in schedule)}
