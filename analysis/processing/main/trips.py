import pandas

from processing.common.positions import majority
from processing.common.positions import STATE_RANKING

def split_clashes(matched):# d53 is utilised where one id used by two trains at once is split by direction while the clash lasts
    matched = matched.copy()
    matched["train"] = matched["vehicle_id"]

    per = matched.groupby(["vehicle_id", "request_id"]).agg(
        positions=("current_location", "nunique"),
        destinations=("destination_naptan_id", "nunique"),
        directions=("direction", "nunique")).reset_index()
    clashes = per[(per["positions"] > 1) & (per["destinations"] > 1)]

    windows = clashes.groupby("vehicle_id")["request_id"].agg(["min", "max"])
    for vehicle, first, last in zip(windows.index, windows["min"], windows["max"]):
        inside = (matched["vehicle_id"] == vehicle) & matched["request_id"].between(first, last)
        side = matched.loc[inside, "direction"].fillna(matched.loc[inside, "destination_naptan_id"])
        matched.loc[inside, "train"] = vehicle + "|" + side.fillna("unknown")

    counts = {"clashes": len(clashes), "same_direction": int((clashes["directions"] <= 1).sum())}
    return matched, counts

def train_moments(matched):# one row per train per response
    rows = matched[matched["state"].isin(STATE_RANKING.keys()) & matched["location_naptan"].notna()].copy()
    rows["pos"] = rows["state"] + " " + rows["location_naptan"]

    moments = rows.groupby(["train", "request_id"]).agg(
        vehicle_id=("vehicle_id", "first"),
        tfl_time=("tfl_newest_timestamp", "first"),
        position=("pos", majority),
        destination=("destination_naptan_id", majority)).reset_index()

    split_string = moments["position"].str.split(" ")
    moments["state"] = split_string.str[0]
    moments["station"] = split_string.str[1]
    return moments

def add_trips(moments):# a new trip when the destination changes or the train vanishes for over 10 minutes this is cos the victoria line pilot only used direction which the circle and waterloo n city lines are missed out on
    moments = moments.sort_values(["train", "tfl_time"]).copy()
    moments["destination"] = moments.groupby("train")["destination"].ffill().fillna("unknown")

    changed = moments["destination"] != moments.groupby("train")["destination"].shift()
    gap = moments.groupby("train")["tfl_time"].diff().dt.total_seconds()
    moments["trip"] = (changed | (gap > 600)).cumsum()
    return moments

def choose_route(stations, destination, routes):# the route that holds the trip's destination and its stations in the right order
    best = None
    best_score = (0, 0)
    for route in routes:
        if destination != "unknown" and destination not in route:
            continue
        places = [route.index(s) for s in stations if s in route]
        forwards = sum(after > before for before, after in zip(places, places[1:]))
        score = (len(places), forwards)
        if score > best_score:
            best = route
            best_score = score
    return best

def trip_progress(stations, states, times, route):# 4 per station along the route, like the pilot
    progress = []
    last_place = None
    last_time = None

    for station, state, time in zip(stations, states, times):
        places = [i for i, s in enumerate(route) if s == station]
        
        if len(places) == 0:
            progress.append(None)
            continue
        
        if last_place is None:
            place = places[0]
        
        else:
            place = min(places, key=lambda i: abs(i - last_place))
            allowed = 3 + (time - last_time).total_seconds() / 60
            if place - last_place > allowed:
                progress.append(None)
                continue
        
        last_place = place
        last_time = time
        
        progress.append(4 * place + STATE_RANKING[state])
    
    return progress

def add_progress(moments, routes):# picks each trips route and measures how far along it each update is
    chosen = {}
    pieces = []

    for trip, g in moments.groupby("trip"):
        route = choose_route(g["station"], g["destination"].iloc[0], routes)
        
        if route is None:
            continue
        chosen[trip] = route
        
        pieces.append(pandas.Series(trip_progress(g["station"], g["state"], g["tfl_time"], route), index=g.index, dtype="float"))
    
    if len(pieces) == 0:#strikes or christmas or wtv
        return moments.assign(progress=pandas.Series(dtype="float")).iloc[0:0], chosen
    
    moments = moments.assign(progress=pandas.concat(pieces))
    return moments[moments["progress"].notna()], chosen

def drop_backwards_trips(moments):#
    
    best_before = moments.groupby("trip")["progress"].cummax().groupby(moments["trip"]).shift()
    backwards = moments["progress"] < best_before
    
    return moments[~backwards], int(backwards.sum())

def route_arrivals(trails, chosen):# horror time complexity but it works ig
    found = []

    for trip, g in trails.groupby("trip"):
        route = chosen[trip]
        updates = list(zip(g["tfl_time"], g["progress"], g["train"]))
        
        for (time1, progress1, train), (time2, progress2, _) in zip(updates, updates[1:]):
            
            for place in range(len(route)):
                at_value = 4 * place + 3
                
                if progress1 < at_value <= progress2:
                    found.append({
                        "trip": trip,
                        "train": train,
                        "station": route[place],
                        "before": time1,
                        "after": time2,
                        "bracket_s": (time2 - time1).total_seconds(),
                        "arrival": time1 + (time2 - time1) / 2,
                        "seen_at": progress2 == at_value})
                    
    return pandas.DataFrame(found, columns=["trip", "train", "station", "before", "after", "bracket_s", "arrival", "seen_at"]).astype({"arrival": "datetime64[ns, UTC]", "bracket_s": "float64", "seen_at": "bool"})

def route_terminus_arrivals(trails):
    trips = trails.groupby("trip").agg(
        train=("train", "first"),
        destination=("destination", "first"),
        start=("tfl_time", "first"),
        end=("tfl_time", "last"),
        first_state=("state", "first"),
        first_station=("station", "first")).reset_index().sort_values(["train", "start"])

    for col in ["destination", "start", "first_state", "first_station"]:
        trips["next_" + col] = trips.groupby("train")[col].shift(-1)

    gap = (trips["next_start"] - trips["end"]).dt.total_seconds()
    turns = trips[(trips["next_destination"] != trips["destination"]) & trips["next_destination"].notna() & (gap <= 600) & (trips["next_first_state"] == "AT")]

    return pandas.DataFrame({
        "trip": turns["trip"],
        "train": turns["train"],
        "station": turns["next_first_station"],
        "before": turns["end"],
        "after": turns["next_start"],
        "bracket_s": (turns["next_start"] - turns["end"]).dt.total_seconds(),
        "arrival": turns["end"] + (turns["next_start"] - turns["end"]) / 2,
        "seen_at": True
        })