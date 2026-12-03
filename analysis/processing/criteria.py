import pandas

STRIKE_PERIOD=("2026-11-26T10:00:00Z", "2026-11-28T00:00:00Z")

def without_period(frame, period):#BASICALLT built to ignore this time frae
    start, end = pandas.Timestamp(period[0]), pandas.Timestamp(period[1])
    inside = (frame["arrival"] >= start) & (frame["arrival"] < end)
    return frame[~inside]

def criteria_1_and_2(arrivals,turn_arrivals):

    expected = pandas.concat([arrivals,turn_arrivals])

    brackets = expected["bracket_s"].round()

    usable=(brackets <= 90).sum()
    
    criteria1= usable/len(expected)
    criteria2= brackets.median()

    return {
        "expected_stops": len(expected),
        "criteria1": criteria1,
        "criteria1_pass": criteria1 >= 0.8,
        "criteria2":criteria2,
        "criteria2_pass":criteria2 <= 60,
    }

def criteria3(matches):#dont know why thisi wasnt in here before lol
    matched = matches[matches["matched"]]
    median_abs = matched["difference_s"].abs().median()
    days = matched["stopwatch"].dt.date.nunique()

    return{
        "matched": len(matched),
        "unmatches": len(matches)-len(matched),
        "days": days,
        "by_train": (matched["matched_by"] == "train").sum(),
        "nearest_same_share": matched["nearest_is_same"].mean(),
        "criteria3":median_abs,
        "criteria3_pass": (median_abs <=30) and (len(matched) >= 20) and (days >=2)
    }