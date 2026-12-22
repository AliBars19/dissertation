import pandas 

DIRECTIONS = {"Southbound": "inbound", "Northbound":"outbound"}
MAX_GAP = 180

def load_stopwatch(csv, shift_s=30):

    timings = pandas.read_csv(csv, dtype={"train_number": str})
    timings["arrival_utc"] = pandas.to_datetime(timings["arrival_utc"], utc=True, format="ISO8601")#used ol iso for the logger too
    timings["arrival_utc"] = timings["arrival_utc"] + pandas.Timedelta(seconds=shift_s)
    return timings

def nearest(candidates, when):
    gaps = (candidates["arrival"] - when).dt.total_seconds()
    if len(gaps) == 0 or gaps.abs().min() > MAX_GAP:
        return None #so no closed line data goes through shouldnt be the case with our beefy 400mb db tho
    best = gaps.abs().idxmin()
    return best, gaps[best]

def match_stopwatch(timings,expected,clean_trials,station_names):
    expected = expected.reset_index(drop=True)

    trip_direction = clean_trials.groupby("trip")["direction"].first()
    expected["direction"] = expected["trip"].map(trip_direction)

    station_ids = {}
    for id,name in station_names.items():
        station_ids[name] = id

    rows=[]

    for _, t in timings.iterrows():
        station = station_ids[t["station"]]
        direction = DIRECTIONS[t["direction"]]
        candidates = expected[(expected["station"] == station) & (expected["direction"] == direction)]

        same_train = candidates[candidates["vehicle_id"] == t["train_number"]]
        any_train = nearest(candidates, t["arrival_utc"])
        this_train = nearest(same_train, t["arrival_utc"])

        #vvv one of the decisions that i made (d40)is by matching train number first and if there isnt a match then it aflls back to the neartest train 
        nearest_is_same = any_train is not None and candidates.loc[any_train[0], "vehicle_id"] == t["train_number"]

        if this_train is not None:
            best, gap = this_train
            matched_by = "train"
        elif any_train is not None:
            best, gap = any_train
            matched_by = "nearest"
        else:
            rows.append({
                "stopwatch": t["arrival_utc"],
                "station": t["station"],
                "train_number": t["train_number"],
                "matched": False,
                "nearest_is_same": False,
            })
            continue #so it doesnt overwrite the next thing below
        
        rows.append({
            "stopwatch": t["arrival_utc"],
            "station": t["station"],
            "train_number": t["train_number"],
            "matched": True,
            "matched_by": matched_by,
            "nearest_is_same": nearest_is_same,
            "difference_s": gap,
            "vehicle_id": candidates.loc[best, "vehicle_id"],
            "seen_at": candidates.loc[best, "seen_at"],
        })



    return pandas.DataFrame(rows)
