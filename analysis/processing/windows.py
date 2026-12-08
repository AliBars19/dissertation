import pandas

from processing.load import load_line_freshness
from processing.load import load_line_predictions
from processing.load import load_station_names

from processing.locations import add_states

from processing.vehicles import drop_placeholder_ids
from processing.vehicles import id_checks

from processing.routes import load_routes
from processing.routes import add_route_station_ids
from processing.routes import order_check

from processing.shared import SHARED_LINES
from processing.shared import route_ends
from processing.shared import real_lines

def day_windows(start, end, margin):# this locks in the window that were gna analyse but i added 30 mins either side so trains that cross over midnight arent left hanging or cut midway.
    days = pandas.date_range(pandas.Timestamp(start), pandas.Timestamp(end), freq="D", inclusive="left")
    return [(day, day - margin, day + pandas.Timedelta(days=1) + margin) for day in days]

def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def fresh_share(db_path,sequences, lines, start, end, margin):#hiys function analyses if data recieeved is new repeat or older data. hopefully it isnt too much odl
    rows = []
    unparsed = []

    names = load_station_names(db_path)

    ends = route_ends(sequences)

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
                "copies_dropped": copies
                })

    return pandas.DataFrame(rows), pandas.concat(unparsed).value_counts()