import pandas

from processing.main.correction import add_cell_factors
from processing.main.status import line_open
from processing.main.timetable import timetable_table

def load_days(derived, kind, line, days, columns):# one line's saved frames for every day, only the columns a table needs
    frames = [line_open(pandas.read_pickle(f"{derived}/{kind}_{line}_{day.date()}.pkl.gz")) for day in days]
    return add_cell_factors(pandas.concat(frames))[columns]

def error_by(errors, factor):# SQ2: median absolute and signed error by line and one factor
    errors = errors.assign(abs_error_s=errors["error_s"].abs())
    return errors.groupby(["line_id", factor], observed=True).agg(predictions=("error_s", "size"),
        median_abs_s=("abs_error_s", "median"), median_signed_s=("error_s", "median")).reset_index()

def change_by(changes, factor):# SQ2: median size of a change and the share over 60 s by line and one factor
    changes = changes.assign(abs_change_s=changes["change_s"].abs(), over_60s=changes["change_s"].abs() > 60)
    return changes.groupby(["line_id", factor], observed=True).agg(changes=("change_s", "size"),
        median_abs_change_s=("abs_change_s", "median"), share_over_60s=("over_60s", "mean")).reset_index()

def results_tables(derived, lines, days, sq5_days):# every SQ2 table, pooled over all days (medians of all rows, never of daily medians)
    tables = {"error_horizon": [], "error_band": [], "error_status": [], "change_horizon": [], "change_band": [], "change_status": [], "timetable_band": []}
    for line in lines:
        errors = load_days(derived, "errors", line, days, ["line_id", "horizon", "band", "station_status", "error_s"])
        changes = load_days(derived, "changes", line, days, ["line_id", "horizon", "band", "status", "change_s"])
        for factor in ["horizon", "band"]:
            tables[f"error_{factor}"].append(error_by(errors, factor))
            tables[f"change_{factor}"].append(change_by(changes, factor))
        tables["error_status"].append(error_by(errors, "station_status"))
        tables["change_status"].append(change_by(changes, "status"))
        trains = load_days(derived, "trains", line, sq5_days, ["line_id", "tfl_newest_timestamp", "due", "after_timetable", "tfl_error_s", "timetable_error_s"])
        tables["timetable_band"].append(timetable_table(trains))# SQ5 on every day with station timetables (D-058), the correction only exists on week 2
    return {name: pandas.concat(parts, ignore_index=True) for name, parts in tables.items()}