import pandas

from processing.pilot.stopwatch import nearest
from processing.main.routes import load_routes
from processing.main.routes import match_on_line

def day_arrivals(arrivals, terminus, linked, line, day):
    platforms = linked.drop_duplicates(["trip", "naptan_id"])[["trip", "naptan_id", "platform_name"]]
    found = pandas.concat([arrivals, terminus])[["trip", "train", "station", "arrival", "bracket_s", "seen_at"]]
    found = found.merge(platforms, left_on=["trip", "station"], right_on=["trip", "naptan_id"], how="left").drop(columns="naptan_id")
    on_day = (found["arrival"] >= day) & (found["arrival"] < day + pandas.Timedelta(days=1))
    return found[on_day].assign(line_id=line, vehicle_id=found["train"].str.split("|").str[0])

def match_main_stopwatch(timings, derived, sequences, names):
    rows = []
    for _, t in timings.iterrows():
        arrivals = pandas.read_pickle(f"{derived}/arrivals_{t['line']}_{t['arrival_utc'].date()}.pkl.gz")
        stations = sorted({naptan for route in load_routes(sequences, t["line"]) for naptan in route})
        station = match_on_line(t["station"], stations, names)
        facing = arrivals["platform_name"].str.lower().str.startswith(t["direction"].lower(), na=False)
        candidates = arrivals[(arrivals["station"] == station) & facing].reset_index(drop=True)

        same_train = candidates[candidates["vehicle_id"] == t["train_number"]]
        any_train = nearest(candidates, t["arrival_utc"])
        this_train = nearest(same_train, t["arrival_utc"])
        nearest_is_same = any_train is not None and candidates.loc[any_train[0], "vehicle_id"] == t["train_number"]
        best = this_train if this_train is not None else any_train

        row = {"stopwatch": t["arrival_utc"], "line": t["line"], "station": t["station"], "train_number": t["train_number"],
               "matched": best is not None, "nearest_is_same": nearest_is_same}
        if best is not None:
            row.update(matched_by="train" if this_train is not None else "nearest", difference_s=best[1],
                       vehicle_id=candidates.loc[best[0], "vehicle_id"], seen_at=candidates.loc[best[0], "seen_at"])
        rows.append(row)
    return pandas.DataFrame(rows)