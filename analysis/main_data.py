import pandas
from pathlib import Path

from processing.main.windows import fresh_share as wfs

from processing.main.correction import correction_results
from processing.main.correction import h1_table
from processing.main.correction import next_train_table

from processing.main.results import results_tables

from presenting.main_charts import heatmap
from presenting.main_charts import h1_chart
from presenting.main_charts import next_train_chart

from processing.main.load import load_station_names
from processing.main.stopwatch import match_main_stopwatch
from processing.pilot.stopwatch import load_stopwatch
from processing.common.criteria import criteria3

LINES = [
    "bakerloo",
    "central",
    "circle",
    "district",
    "hammersmith-city",
    "jubilee",
    "metropolitan",
    "northern",
    "piccadilly",
    "victoria",
    "waterloo-city"]

start = "2026-12-08T00:00:00Z"
end = "2026-12-22T00:00:00Z"

db_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/main.db"
sq_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/sequences"

derived = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/derived"

status_folder = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/status"
stations_folder = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/timetables/stations"

stopwatch_csv = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/stopwatch-main.csv"

out = Path(__file__).parent / "output" / "main"
out.mkdir(parents=True, exist_ok=True)

MARGIN = pandas.Timedelta(minutes=30)

BUILD_DAYS = list(pandas.date_range("2026-12-08", "2026-12-14", tz="UTC"))
TEST_DAYS = list(pandas.date_range("2026-12-15", "2026-12-21", tz="UTC"))
SQ5_DAYS = list(pandas.date_range("2026-12-09", "2026-12-21", tz="UTC"))

share,unparsed,horizons,stabilities,statuses,unread,timetables = wfs(db_path, sq_path, derived, status_folder, stations_folder,LINES, start, end, MARGIN)
print("share parsed")
print(share.to_string())
print(unparsed)
print(unread)

tested, levels, next_trains, interval = correction_results(derived, LINES, BUILD_DAYS, TEST_DAYS)
h1 = h1_table(tested)
next_by_line = next_train_table(next_trains, ["line_id"])
next_by_band = next_train_table(next_trains, ["line_id", "band"])

print(h1.to_string())
print("gain in median absolute error, 95% interval:", interval.round(1))
print(levels.to_string())
print(next_by_line.round(1).to_string())

tables = results_tables(derived, LINES, BUILD_DAYS + TEST_DAYS, SQ5_DAYS)

print(tables["error_horizon"].pivot(index="line_id", columns="horizon", values="median_abs_s").round(1).to_string())
print(tables["error_band"].pivot(index="line_id", columns="band", values="median_abs_s").round(1).to_string())
print(tables["error_status"].round(1).to_string())
print(tables["change_horizon"].pivot(index="line_id", columns="horizon", values="share_over_60s").round(3).to_string())
print(tables["timetable_band"].pivot(index="line_id", columns="band", values="timetable_median_abs_s").round(1).to_string())

tables["error_horizon"].to_csv(out / "error_horizon.csv", index=False)
tables["error_band"].to_csv(out / "error_band.csv", index=False)
tables["error_status"].to_csv(out / "error_status.csv", index=False)
tables["change_horizon"].to_csv(out / "change_horizon.csv", index=False)
tables["change_band"].to_csv(out / "change_band.csv", index=False)
tables["change_status"].to_csv(out / "change_status.csv", index=False)
tables["change_band"].to_csv(out / "change_band.csv", index=False)
tables["change_status"].to_csv(out / "change_status.csv", index=False)
tables["timetable_band"].to_csv(out / "timetable_band.csv", index=False)
h1.to_csv(out / "h1.csv")
levels.to_csv(out / "correction_levels.csv")
next_by_band.to_csv(out / "next_train.csv", index=False)

heatmap(tables["error_horizon"], "horizon", "median_abs_s", "Median absolute error (s) by how far ahead the prediction was (minutes)", out / "error_horizon.png")
heatmap(tables["error_band"], "band", "median_abs_s", "Median absolute error (s) by time of day", out / "error_band.png")
heatmap(tables["error_status"], "station_status", "median_abs_s", "Median absolute error (s) by service status at the station", out / "error_status.png")
heatmap(tables["change_horizon"], "horizon", "share_over_60s", "Share of prediction changes over 60 s by how far ahead (minutes)", out / "change_horizon.png", percent=True)
h1_chart(h1, interval, out / "h1.png")
next_train_chart(next_by_line, out / "next_train.png")

names = load_station_names(db_path)
matches = match_main_stopwatch(load_stopwatch(stopwatch_csv, 0), derived, sq_path, names)
print(matches.to_string())
print(criteria3(matches))
matches.to_csv(out / "stopwatch_matches.csv", index=False)