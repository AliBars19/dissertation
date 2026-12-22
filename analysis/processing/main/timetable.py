import glob
import gzip
import json
import pandas

from processing.main.errors import time_band

SCHEDULE_DAYS = {# this may be the most yucky part of the entire dataset. so because there is a diff amount of service on diff days tfl publishes diff timetables for different PERIODS of the days. not like monday tuesday. they got some for monday-friday some are monday-wednesday its js so weird makes sense but ew
    "Monday - Thursday": [0, 1, 2, 3],
    "Monday - Friday": [0, 1, 2, 3, 4],
    "Friday": [4],
    "Saturday (also Good Friday)": [5],
    "Saturdays and Public Holidays": [5],
    "Sunday": [6],
    "Mondays": [0],
    "Tuesdays": [1],
    "Wednesdays": [2],
    "Thursdays": [3]}
MAX_WAIT = pandas.Timedelta(minutes=30)
EARLY_FIRST_TRAIN = pandas.Timedelta(minutes=10)

def pick_schedule(schedules, date):
    for schedule in schedules:
        if date.day_of_week in SCHEDULE_DAYS.get(schedule["name"], []):
            return schedule
    return None

def load_station_timetable(folder, line, day):# every station's own timetable, for the day before, the day and the day after
    rows = []
    unknown = set()

    for path in glob.glob(f"{folder}/{day.date()}/{line}_*.json.gz"):
        with gzip.open(path) as file:
            text = file.read()
        if text.startswith(b"<"):# TfL sent a web error page instead of the timetable
            print("no timetable in", path)
            continue
        data = json.loads(text)
        if "timetable" not in data:
            continue
        for route in data["timetable"]["routes"]:
            unknown.update(schedule["name"] for schedule in route["schedules"] if schedule["name"] not in SCHEDULE_DAYS)
            for date in [day - pandas.Timedelta(days=1), day, day + pandas.Timedelta(days=1)]:
                schedule = pick_schedule(route["schedules"], date)
                if schedule is None:
                    continue
                for journey in schedule["knownJourneys"]:
                    rows.append({
                        "naptan_id": data["timetable"]["departureStopId"],
                        "direction": data["direction"],
                        "schedule_day": date,
                        "due": date + pandas.Timedelta(hours=int(journey["hour"]), minutes=int(journey["minute"]))})
    timetable = pandas.DataFrame(rows, columns=["naptan_id", "direction", "schedule_day", "due"])
    timetable = timetable.astype({"naptan_id": "str", "direction": "str", "due": "datetime64[ns, UTC]"})
    return timetable.sort_values("due"), len(unknown)

def route_directions(folder, line):
    directions = {}
    for direction in ["inbound", "outbound"]:
        with open(f"{folder}/{line}_{direction}.json") as file:
            data = json.load(file)
        for route in data["orderedLineRoutes"]:
            directions[tuple(route["naptanIds"])] = direction
    return directions

def trip_directions(chosen, directions):
    return pandas.Series({trip: directions[tuple(route)] for trip, route in chosen.items()}, name="route_direction", dtype="str")

def next_trains(linked, arrivals, terminus, timetable, trip_dirs, day):
    coming = linked[linked["arrival"] > linked["tfl_newest_timestamp"]].join(trip_dirs, on="trip")
    soonest = coming.sort_values("time_to_station").drop_duplicates(["request_id", "naptan_id", "route_direction"])
    soonest = soonest[["line_id", "tfl_newest_timestamp", "naptan_id", "platform_name", "destination_naptan_id", "route_direction", "expected_arrival", "time_to_station", "horizon"]]
    soonest = soonest.rename(columns={"route_direction": "direction"})
    soonest = soonest.astype({"naptan_id": "str", "expected_arrival": "datetime64[ns, UTC]"}).sort_values("tfl_newest_timestamp")

    actual = pandas.concat([arrivals, terminus]).join(trip_dirs, on="trip")
    actual = actual[["station", "route_direction", "arrival", "bracket_s"]].rename(columns={"station": "naptan_id", "route_direction": "direction"})
    actual = actual.astype({"naptan_id": "str"}).sort_values("arrival")

    trains = pandas.merge_asof(soonest, actual, left_on="tfl_newest_timestamp", right_on="arrival", by=["naptan_id", "direction"], direction="forward", allow_exact_matches=False)
    trains = pandas.merge_asof(trains, timetable[["naptan_id", "direction", "due"]], left_on="tfl_newest_timestamp", right_on="due", by=["naptan_id", "direction"], direction="forward")

    on_day = (trains["tfl_newest_timestamp"] >= day) & (trains["tfl_newest_timestamp"] < day + pandas.Timedelta(days=1))
    usable = (trains["bracket_s"] <= 60) & (trains["arrival"] - trains["tfl_newest_timestamp"] <= MAX_WAIT)
    trains = trains[on_day & usable].copy()
    trains["tfl_error_s"] = (trains["expected_arrival"] - trains["arrival"]).dt.total_seconds()
    trains["timetable_error_s"] = (trains["due"] - trains["arrival"]).dt.total_seconds()
    return trains, round(1 - len(trains) / on_day.sum(), 4)

def add_timetable_hours(frame, timetable):# D-029: a train arriving after its station's last timetabled train, until the next first one, is "after timetable"
    days = timetable.groupby(["naptan_id", "schedule_day"])["due"].agg(first_due="min", last_due="max").reset_index()
    days = days[["naptan_id", "first_due", "last_due"]].sort_values("first_due")
    frame = frame.astype({"naptan_id": "str"})
    frame["early"] = frame["arrival"] + EARLY_FIRST_TRAIN# a first train may run a few minutes early
    labelled = pandas.merge_asof(frame.sort_values("early"), days, left_on="early", right_on="first_due", by="naptan_id", direction="backward")
    labelled["after_timetable"] = labelled["arrival"] > labelled["last_due"]
    return labelled.drop(columns=["early", "first_due", "last_due"])

def timetable_table(trains):
    trains = trains[trains["due"].notna() & ~trains["after_timetable"]]
    trains = trains.assign(band=time_band(trains["tfl_newest_timestamp"]), tfl_abs_s=trains["tfl_error_s"].abs(), timetable_abs_s=trains["timetable_error_s"].abs())
    return trains.groupby(["line_id", "band"], observed=True).agg(
        moments=("tfl_error_s", "size"), tfl_median_abs_s=("tfl_abs_s", "median"),
        timetable_median_abs_s=("timetable_abs_s", "median"), timetable_median_signed_s=("timetable_error_s", "median")).reset_index()