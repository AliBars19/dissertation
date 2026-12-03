import pandas

PLANNED_STOPS = [# in order to prevent our critera from failing due to planned breaks in the pilot im adding this
    ("2026-11-19T06:09:00Z", "2026-11-19T06:14:00Z"),  # VPS reboot (logger README step 13)
    ("2026-11-19T12:37:00Z", "2026-11-19T12:48:00Z")  #logger moved in db
]

def failure_rate(requests):#looks at the amount of times requests failed and calcs a percentage too. all of this will be useful when mr matplotlib comes around
    failed = requests["error"].notna().sum()
    total = len(requests)
    share = failed / total 
    return {"failed": failed, "total": total, "share": share}

def longest_gap(requests, planned_stops=PLANNED_STOPS):#code doesnt work for some reason without palnned_stops=PLANNED
    successful_requests = requests[requests["error"].isna()].sort_values("sent_at")
    times = successful_requests["sent_at"]
    gaps = times.diff().dt.total_seconds()
    started_at = times.shift()

    planned = pandas.Series(False, index=gaps.index)
    for start, end in planned_stops:
        covers = (started_at <= pandas.Timestamp(start)) & (times >= pandas.Timestamp(end))
        planned = planned | covers

    unplanned = gaps[~planned]
    row = unplanned.idxmax()
    return {
        "longest_gaps": unplanned.max(),
        "ended_at": successful_requests.loc[row, "sent_at"],
        "longest_with_planned": gaps.max(),
        "planned_left_out": int(planned.sum()),
    }

def empty_runs(requests):#i found out that some of the api results especially late at night before some lines closed simply returned '[]' this is a 200 response but its empty so were accounting for that in our report aswells
    successful_requests = requests[requests["error"].isna()].sort_values("sent_at")
    empty = successful_requests["record_count"] == 0
    run = (empty != empty.shift()).cumsum()

    run = successful_requests[empty].groupby(run[empty]).agg(
        first_req_id=("request_id","first"), 
        last_req_id=("request_id","last") , 
        irst_sent_at=("sent_at","first") , 
        last_sent_at=("sent_at","last") ,
        size=("request_id","size"))
    
    return run