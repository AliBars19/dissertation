import json 
import re

from processing.common.positions import majority

def load_routes(folder, line):# loads every possible route for each train
    routes = []
    for direction in ["inbound", "outbound"]:
        with open(f"{folder}/{line}_{direction}.json") as file:
            data = json.load(file)
        for route in data["orderedLineRoutes"]:
            if route["naptanIds"] not in routes:
                routes.append(route["naptanIds"])
    return routes

def clean_name(name):# one spelling for every station name so TfL's texts and its station list compare equal
    name = name.lower()
    name = name.removesuffix(" underground station").removesuffix("-underground")
    name = name.replace("&", "and").replace("-", " ").replace("'", "").replace(".", "")
    return " ".join(name.split())

def match_on_line(text, candidates, names):
    target = clean_name(text)

    exact = [n for n in candidates if clean_name(names[n]) == target]
    if len(exact) == 1:
        return exact[0]

    no_brackets = [n for n in candidates if re.sub(r" \(.*\)", "", clean_name(names[n])) == target]
    if len(no_brackets) == 1:
        return no_brackets[0]

    starts = [n for n in candidates if clean_name(names[n]).startswith(target)]
    if len(starts) == 1:
        return starts[0]

    return None

def add_route_station_ids(located, routes, names):# like add_station_ids from the pilot, but against the line's full station list
    located = located.copy()
    candidates = sorted({naptan for route in routes for naptan in route})

    lookup = {}
    for text in located["station_text"].dropna().unique():
        lookup[text] = match_on_line(text, candidates, names)

    located["location_naptan"] = located["station_text"].map(lookup)
    located.loc[located["station_text"] == "PLATFORM", "location_naptan"] = located["naptan_id"]
    return located

def order_check(located, routes):# share of a train's moves from one station to the next that fit one of TfL's routes 
    at = located[(located["state"] == "AT") & located["location_naptan"].notna()]
    stops = at.groupby(["vehicle_id", "request_id"]).agg(
        tfl_time=("tfl_newest_timestamp", "first"),
        station=("location_naptan", majority)).reset_index()

    stops = stops.sort_values(["vehicle_id", "tfl_time"])
    stops = stops[stops["station"] != stops.groupby("vehicle_id")["station"].shift()]
    stops["previous"] = stops.groupby("vehicle_id")["station"].shift()
    stops["gap"] = stops.groupby("vehicle_id")["tfl_time"].diff().dt.total_seconds()
    moves = stops[stops["previous"].notna() & (stops["gap"] <= 600)] # a gap over 10 minutes is a new trip, like drop_backwards

    if len(moves) == 0:
        return None

    good = 0
    for before, after in zip(moves["previous"], moves["station"]):
        for route in routes:
            if before in route and after in route and abs(route.index(before) - route.index(after)) <= 3:
                good += 1
                break
    return round(good / len(moves), 4)