import pandas

HORIZON_EDGES = [0, 1, 2, 4, 8, 15, 30, float("inf")]
HORIZON_LABELS = ["0-1", "1-2", "2-4", "4-8", "8-15", "15-30", "30+"]

TIME_EDGES = [0, 5, 7, 10, 16, 19, 24]
TIME_LABELS = ["night", "05-07", "07-10", "10-16", "16-19", "19-24"]

MAX_BRACKET_S=60

def trip_predictions(split, moments):
    trips = moments[["train", "request_id", "trip", "destination"]].rename(columns={"destination": "trip_destination"})
    predictions = split.merge(trips, on=["train", "request_id"])

    this_trip = predictions["destination_naptan_id"] == predictions["trip_destination"]
    return predictions[this_trip], round(1 - this_trip.mean(), 4)# the rest say "Check Front of Train"

def link_predictions(predictions, arrivals, terminus):
    actual = pandas.concat([arrivals, terminus])[["trip", "station", "arrival", "bracket_s"]]
    linked = predictions.merge(actual, left_on=["trip", "naptan_id"], right_on=["trip", "station"])

    linked = linked[linked["arrival"] >= linked["tfl_newest_timestamp"] - pandas.Timedelta(seconds=90)]
    linked = linked.sort_values("arrival").drop_duplicates("prediction_id")

    linked["error_s"] = (linked["expected_arrival"] - linked["arrival"]).dt.total_seconds()
    linked["horizon"] = pandas.cut(linked["time_to_station"] / 60, HORIZON_EDGES, labels=HORIZON_LABELS, right=False)
    return linked

def usable_errors(linked, day):
    keep = [
        "prediction_id",
        "line_id",
        "train",
        "naptan_id",
        "platform_name",
        "direction",
        "destination_naptan_id",
        "tfl_newest_timestamp",
        "time_to_station",
        "expected_arrival",
        "arrival",
        "bracket_s",
        "error_s",
        "horizon"
    ]
    on_day = (linked["tfl_newest_timestamp"] >= day) & (linked["tfl_newest_timestamp"] < day + pandas.Timedelta(days=1))
    return linked.loc[on_day & (linked["bracket_s"] <= MAX_BRACKET_S), keep]

def horizon_table(errors):

    errors = errors.assign(abs_error_s=errors["error_s"].abs())

    return errors.groupby(["line_id", "horizon"], observed=True).agg(
        predictions=("error_s", "size"),
        median_abs_s=("abs_error_s", "median"),
        median_signed_s=("error_s", "median")).reset_index()

def time_band(times):
    return pandas.cut(times.dt.hour, TIME_EDGES, labels=TIME_LABELS, right=False)