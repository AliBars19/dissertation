import pandas

from processing.main.errors import HORIZON_EDGES
from processing.main.errors import HORIZON_LABELS

def prediction_changes(split, moments, day):

    trips = moments[["train", "request_id", "trip"]]

    predictions = split.merge(trips, on=["train", "request_id"])
    
    predictions = predictions.drop_duplicates(["trip", "naptan_id", "request_id"])
    predictions = predictions.sort_values("tfl_newest_timestamp")

    predictions["change_s"] = predictions.groupby(["trip", "naptan_id"])["expected_arrival"].diff().dt.total_seconds()
    predictions["horizon"] = pandas.cut(predictions["time_to_station"] / 60, HORIZON_EDGES, labels=HORIZON_LABELS, right=False)

    on_day = (predictions["tfl_newest_timestamp"] >= day) & (predictions["tfl_newest_timestamp"] < day + pandas.Timedelta(days=1))
    keep = ["line_id", "train", "naptan_id", "tfl_newest_timestamp", "time_to_station", "change_s", "horizon"]
    
    return predictions.loc[on_day & predictions["change_s"].notna(), keep]

def stability_table(changes):# median size of a change and the share of changes over 60 seconds
    
    changes = changes.assign(abs_change_s=changes["change_s"].abs(), over_60s=changes["change_s"].abs() > 60)
    
    return changes.groupby(["line_id", "horizon"], observed=True).agg(
        changes=("change_s", "size"),
        median_abs_change_s=("abs_change_s", "median"),
        share_over_60s=("over_60s", "mean")).reset_index()