import numpy
import pandas

from processing.main.errors import time_band
from processing.main.status import line_open

MIN_ERRORS = 30
LEVELS = [
    ["line_id", "naptan_id", "platform_name", "horizon", "band", "day_type", "station_status", "destination_naptan_id"],
    ["line_id", "naptan_id", "platform_name", "horizon", "band", "day_type", "station_status"],
    ["line_id", "naptan_id", "platform_name", "horizon", "band", "day_type"],
    ["line_id", "naptan_id", "platform_name", "horizon", "band"],
    ["line_id", "horizon", "band"]]
RESAMPLES = 1000
SEED = 2026

def add_cell_factors(frame):
    weekend = frame["tfl_newest_timestamp"].dt.dayofweek >= 5
    return frame.assign(band=time_band(frame["tfl_newest_timestamp"]), day_type=numpy.where(weekend, "weekend", "weekday"))

def load_errors(derived, line, days):
    frames = [pandas.read_pickle(f"{derived}/errors_{line}_{day.date()}.pkl.gz") for day in days]
    return add_cell_factors(line_open(pandas.concat(frames)))

def build_tables(build):
    
    tables = []
    
    for factors in LEVELS:
        cells = build.groupby(factors, observed=True, dropna=False)["error_s"].agg(correction_s="median", errors="size").reset_index()
        tables.append(cells[cells["errors"] >= MIN_ERRORS].drop(columns="errors"))
    
    return tables

def add_correction(frame, tables):# each prediction takes the most detailed cell that has enough errors
    
    correction = numpy.full(len(frame), numpy.nan)
    level = numpy.full(len(frame), len(LEVELS))
    
    for number, (factors, table) in enumerate(zip(LEVELS, tables)):
        found = frame[factors].merge(table, on=factors, how="left")["correction_s"].to_numpy()
        use = numpy.isnan(correction) & ~numpy.isnan(found)
        correction[use] = found[use]
        level[use] = number
    
    return frame.assign(correction_s=numpy.nan_to_num(correction), level=level)

def weighted_median(values, weights):# values sorted; weights say how often each was drawn
    total = numpy.cumsum(weights)
    return values[numpy.searchsorted(total, total[-1] / 2)]

def h1_interval(tested):# 95% interval of the gain in median absolute error, resampling whole train-days
    train_days = tested.groupby(["line_id", "train", tested["tfl_newest_timestamp"].dt.date]).ngroup().to_numpy()
    tfl = numpy.abs(tested["error_s"].to_numpy())
    corrected = numpy.abs(tested["corrected_error_s"].to_numpy())
    tfl_order, corrected_order = numpy.argsort(tfl), numpy.argsort(corrected)
    count = train_days.max() + 1
    draw = numpy.random.default_rng(SEED)
    gains = []
    
    for _ in range(RESAMPLES):
        weights = numpy.bincount(draw.integers(0, count, count), minlength=count)[train_days]
        gains.append(weighted_median(tfl[tfl_order], weights[tfl_order]) - weighted_median(corrected[corrected_order], weights[corrected_order]))
    
    return numpy.percentile(gains, [2.5, 97.5])

def correction_results(derived, lines, build_days, test_days):
    
    tested, levels, trains = [], [], []
    
    for line in lines:
        tables = build_tables(load_errors(derived, line, build_days))
        test = add_correction(load_errors(derived, line, test_days), tables)
        test["corrected_error_s"] = test["error_s"] - test["correction_s"]
        tested.append(test[["line_id", "train", "tfl_newest_timestamp", "error_s", "corrected_error_s", "level"]].astype({"line_id": "category", "train": "category"}))
        levels.append(test["level"].value_counts(normalize=True).rename(line))
    
        for day in test_days:
            next_trains = pandas.read_pickle(f"{derived}/trains_{line}_{day.date()}.pkl.gz")
            if next_trains.empty:
                continue
            next_trains = add_correction(add_cell_factors(line_open(next_trains)), tables)
            next_trains["corrected_next_s"] = next_trains["tfl_error_s"] - next_trains["correction_s"]
            trains.append(next_trains[["line_id", "band", "due", "after_timetable", "tfl_error_s", "timetable_error_s", "corrected_next_s"]])
    
    tested = pandas.concat(tested)
    return tested, pandas.concat(levels, axis=1).T.sort_index(axis=1).round(3), pandas.concat(trains), h1_interval(tested)

def h1_table(tested):# TfL against the correction on week 2, per line and pooled
    tested = tested.assign(tfl_abs_s=tested["error_s"].abs(), corrected_abs_s=tested["corrected_error_s"].abs())
    
    per_line = tested.groupby("line_id").agg(predictions=("error_s", "size"),
        tfl_median_abs_s=("tfl_abs_s", "median"), corrected_median_abs_s=("corrected_abs_s", "median"),
        tfl_mean_abs_s=("tfl_abs_s", "mean"), corrected_mean_abs_s=("corrected_abs_s", "mean"),
        corrected_median_signed_s=("corrected_error_s", "median"))
    
    per_line.loc["all lines"] = [len(tested), tested["tfl_abs_s"].median(), tested["corrected_abs_s"].median(),
        tested["tfl_abs_s"].mean(), tested["corrected_abs_s"].mean(), tested["corrected_error_s"].median()]
    
    return per_line.round(1)

def next_train_table(trains, by):# SQ5: the timetable, TfL and the correction against the real next train, by line (and time band)
    trains = trains[trains["due"].notna() & ~trains["after_timetable"]]
    trains = trains.assign(tfl_abs_s=trains["tfl_error_s"].abs(), timetable_abs_s=trains["timetable_error_s"].abs(), corrected_abs_s=trains["corrected_next_s"].abs())
    
    return trains.groupby(by, observed=True).agg(moments=("tfl_error_s", "size"),
        timetable_median_abs_s=("timetable_abs_s", "median"), tfl_median_abs_s=("tfl_abs_s", "median"),
        corrected_median_abs_s=("corrected_abs_s", "median")).reset_index()