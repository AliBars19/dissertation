import pandas

from processing.main.load import load_line_freshness
from processing.main.load import load_line_predictions
from processing.main.load import load_station_names

from processing.common.locations import add_states

from processing.main.vehicles import drop_placeholder_ids
from processing.main.vehicles import id_checks

from processing.main.routes import load_routes
from processing.main.routes import add_route_station_ids
from processing.main.routes import order_check

from processing.main.shared import SHARED_LINES
from processing.main.shared import route_ends
from processing.main.shared import real_lines

from processing.main.trips import split_clashes
from processing.main.trips import train_moments
from processing.main.trips import add_trips
from processing.main.trips import add_progress
from processing.main.trips import drop_backwards_trips
from processing.main.trips import route_arrivals
from processing.main.trips import route_terminus_arrivals

from processing.common.criteria import criteria_1_and_2

from processing.main.errors import link_predictions
from processing.main.errors import usable_errors
from processing.main.errors import horizon_table

from processing.main.stability import prediction_changes
from processing.main.stability import stability_table

from processing.main.status import load_status
from processing.main.status import add_status
from processing.main.status import line_open
from processing.main.status import status_table

from processing.main.errors import trip_predictions

from processing.main.stretches import add_station_status

from processing.main.timetable import load_station_timetable
from processing.main.timetable import route_directions
from processing.main.timetable import trip_directions
from processing.main.timetable import next_trains
from processing.main.timetable import add_timetable_hours
from processing.main.timetable import timetable_table

from processing.main.stopwatch import day_arrivals

def day_windows(start, end, margin):# this locks in the window that were gna analyse but i added 30 mins either side so trains that cross over midnight arent left hanging or cut midway.
    days = pandas.date_range(pandas.Timestamp(start), pandas.Timestamp(end), freq="D", inclusive="left")
    return [(day, day - margin, day + pandas.Timedelta(days=1) + margin) for day in days]

def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def fresh_share(db_path,sequences, derived, status_folder, stations_folder,lines, start, end, margin):#hiys function analyses if data recieeved is new repeat or older data. hopefully it isnt too much odl
    rows = []
    unparsed = []
    horizons = []
    stabilities = []
    statuses=[]
    unread=[]
    timetables=[]

    names = load_station_names(db_path)

    ends = route_ends(sequences)

    status = load_status(status_folder)

    for day, read_from, read_to in day_windows(start, end, margin):
        shared = []

        for line in SHARED_LINES:# the four shared lines are loaded together so each train can go to its real line
            freshness = load_line_freshness(db_path, line, iso(read_from), iso(read_to))
            new_ids = freshness.loc[freshness["label"] == "new", "request_id"]
            shared.append(load_line_predictions(db_path, line, new_ids))
        
        shared = real_lines(pandas.concat(shared), ends)

        for line in lines:

            freshness = load_line_freshness(db_path, line, iso(read_from), iso(read_to))
            new_ids = freshness.loc[freshness["label"] == "new", "request_id"]

            if line in SHARED_LINES:
                predictions = shared[(shared["line_id"] == line) & ~shared["copy"]].copy()
                moved_in = round((predictions["tfl_label"] != line).mean(), 4)
                copies = int((shared["copy"] & (shared["line_id"] == line)).sum())
            else:
                predictions = load_line_predictions(db_path, line, new_ids)
                moved_in = 0.0
                copies = 0
            
            labels = freshness["label"].value_counts(normalize=True)

            located = add_states(predictions)
            states = located["state"].fillna("NO POSITION")
            unparsed.append(located.loc[states == "UNPARSED", "current_location"])

            followed = drop_placeholder_ids(located)
            ids = id_checks(followed)

            routes = load_routes(sequences, line)
            matched = add_route_station_ids(followed, routes, names)
            placed = matched[matched["state"].notna()]

            split, clashes = split_clashes(matched)
            moments = add_trips(train_moments(split))
            progressed, chosen = add_progress(moments, routes)
            trails, backwards = drop_backwards_trips(progressed)
            arrivals = route_arrivals(trails, chosen)
            terminus = route_terminus_arrivals(trails)
            criteria = criteria_1_and_2(arrivals, terminus)
            brackets = pandas.concat([arrivals, terminus])["bracket_s"].round()

            on_trip, check_front = trip_predictions(split, moments)
            linked = link_predictions(on_trip, arrivals, terminus)
            day_arrivals(arrivals, terminus, linked, line, day).to_pickle(f"{derived}/arrivals_{line}_{day.date()}.pkl.gz")
            timetable, unknown = load_station_timetable(stations_folder, line, day)
            trip_dirs = trip_directions(chosen, route_directions(sequences, line))
            errors = add_station_status(add_status(usable_errors(linked, day), status), routes, names)
            errors = add_timetable_hours(errors, timetable)       
            errors.to_pickle(f"{derived}/errors_{line}_{day.date()}.pkl.gz")
            counted = line_open(errors)
            horizons.append(horizon_table(counted).assign(day=day.date()))
            statuses.append(status_table(counted).assign(day=day.date()))

            unread.append(counted.loc[~counted["text_read"], "reason"])

            changes = add_status(prediction_changes(on_trip, day), status)
            changes.to_pickle(f"{derived}/changes_{line}_{day.date()}.pkl.gz")
            counted_changes = line_open(changes)
            stabilities.append(stability_table(counted_changes).assign(day=day.date()))

            trains, trains_left_out = next_trains(linked, arrivals, terminus, timetable, trip_dirs, day)
            trains = add_timetable_hours(add_station_status(add_status(trains, status), routes, names), timetable)
            trains.to_pickle(f"{derived}/trains_{line}_{day.date()}.pkl.gz")
            counted_trains = line_open(trains)
            in_timetable = counted_trains[counted_trains["due"].notna() & ~counted_trains["after_timetable"]]
            timetables.append(timetable_table(counted_trains).assign(day=day.date()))

            rows.append({
                "day": day.date(),
                "line": line,
                "responses": len(freshness),
                "new": round(labels.get("new", 0), 3),
                "repeat": round(labels.get("repeat", 0), 3),
                "older": round(labels.get("older", 0), 3),
                "fresh_predictions": len(predictions),
                "station": round((~states.isin(["NO POSITION", "UNPARSED"])).mean(), 4),
                "no_position": round((states == "NO POSITION").mean(), 4),
                "unparsed": round((states == "UNPARSED").mean(), 4),
                "id_000": round(1 - len(followed) / len(located), 4),
                "letter_ids": ids["letter_ids"],
                "two_positions": ids["two_positions"],
                "two_directions": ids["two_directions"],
                "matched": round(placed["location_naptan"].notna().mean(), 4),
                "order_ok": order_check(matched, routes),
                "moved_in": moved_in,
                "copies_dropped": copies,
                "trips": len(chosen),
                "backwards": round(backwards / len(progressed), 4),
                "arrivals": criteria["expected_stops"],
                "seen_at": round(arrivals["seen_at"].mean(), 3),
                "criteria1": round(criteria["criteria1"], 4),
                "criteria2": criteria["criteria2"],
                "over_60s": round((brackets > 60).mean(), 4),
                "clashes": clashes["clashes"],
                "same_direction": clashes["same_direction"],
                "linked": round(len(linked) / len(predictions), 3),
                "usable": round(len(errors) / len(predictions), 3),
                "median_abs_s": round(errors["error_s"].abs().median(), 1),
                "median_signed_s": round(errors["error_s"].median(), 1),
                "median_change_s": changes["change_s"].abs().median(),
                "changes_over_60s": round((changes["change_s"].abs() > 60).mean(), 4),
                "check_front": check_front,
                "service_closed": round(1 - len(counted) / max(len(errors), 1), 4),
                "with_status": round(errors["status"].notna().mean(), 4),
                "median_abs_s": round(counted["error_s"].abs().median(), 1),
                "median_signed_s": round(counted["error_s"].median(), 1),
                "median_change_s": counted_changes["change_s"].abs().median(),
                "changes_over_60s": round((counted_changes["change_s"].abs() > 60).mean(), 4),
                "text_read": round(counted["text_read"].mean(), 4),
                "relabelled": round((counted["station_status"] != counted["status"]).mean(), 4),
                "timetabled_stops": timetable["naptan_id"].nunique(),
                "unknown_schedules": unknown,
                "after_timetable": round(counted["after_timetable"].mean(), 4),
                "after_timetable_abs_s": round(counted.loc[counted["after_timetable"], "error_s"].abs().median(), 1),
                "trains_left_out": trains_left_out,
                "no_timetable": round(counted_trains["due"].isna().mean(), 4),
                "tfl_next_abs_s": round(in_timetable["tfl_error_s"].abs().median(), 1),
                "timetable_next_abs_s": round(in_timetable["timetable_error_s"].abs().median(), 1)
                })

    return pandas.DataFrame(rows), pandas.concat(unparsed).value_counts(), pandas.concat(horizons), pandas.concat(stabilities), pandas.concat(statuses), pandas.concat(unread).value_counts(), pandas.concat(timetables)