from processing.main.routes import load_routes

SHARED_LINES=[
    "circle",
    "district",
    "hammersmith-city",
    "metropolitan"
]

def route_ends(sequences):# the stations where each shared line's routes start or finish
    ends = {}
    for line in SHARED_LINES:
        ends[line] = set()
        for route in load_routes(sequences, line):
            ends[line].add(route[0])
            ends[line].add(route[-1])
    return ends

def choose_line(labels, destination, ends):# which line one train really is, from the labels TfL showed it under
    if len(labels) == 1:
        return list(labels)[0]
    if "circle" in labels:#circle line data only ever hold circle line data unlike the other 3 subsurface
        return "circle"
    fits = [line for line in labels if destination in ends[line]]
    if len(fits) == 1:
        return fits[0]
    return None

def real_lines(predictions, ends):# predictions from the four shared lines together
    predictions = predictions.copy()
    predictions["tfl_label"] = predictions["line_id"]

    # diff labels for the same train
    moment = ["vehicle_id", "request_id", "current_location"]
    trains = predictions.groupby(moment).agg(
        labels=("tfl_label", set),
        destination=("destination_naptan_id", "first")).reset_index()
    trains["real_line"] = [choose_line(l, d, ends) for l, d in zip(trains["labels"], trains["destination"])]

    predictions = predictions.merge(trains[moment + ["real_line"]], on=moment, how="left")
    predictions["line_id"] = predictions["real_line"].fillna(predictions["tfl_label"])

    # a prediction copied under two labels counts once: the one from the newer TfL data
    predictions = predictions.sort_values("tfl_newest_timestamp", ascending=False)
    predictions["copy"] = predictions.duplicated(["vehicle_id", "request_id", "naptan_id", "platform_name", "current_location"])
    return predictions.drop(columns="real_line")