import pandas

from pathlib import Path

#constant imports

from processing.pilot.trails import VICTORIA_NORTH_TO_SOUTH as VNS
from processing.pilot.trails import VICTORIA_SOUTH_TO_NORTH as VSN

#processing imports

from processing.pilot.load import load_requests as llr
from processing.pilot.load import load_predictions as llp

from processing.pilot.health import failure_rate as hfr
from processing.pilot.health import longest_gap as hlg
from processing.pilot.health import empty_runs as her

from processing.common.freshness import label_freshness as flf
from processing.common.freshness import update_interval as fui
from processing.common.freshness import fresh_predictions as ffp

from processing.common.locations import list_locations as lll
from processing.common.locations import add_states as las
from processing.pilot.stations import add_station_ids as lasi

from processing.pilot.trails import build_trails as tbt
from processing.pilot.trails import drop_backwards as tdb

from processing.pilot.arrivals import infer_arrivals as aia
from processing.pilot.arrivals import terminus_arrivals as ata

from processing.common.criteria import criteria_1_and_2 as cc1a2
from processing.common.criteria import criteria3 as sc3
from processing.common.criteria import without_period as cwp
from processing.common.criteria import STRIKE_PERIOD

from processing.pilot.stopwatch import load_stopwatch as sls
from processing.pilot.stopwatch import match_stopwatch as sms


#presenting imports

from presenting.report import results_table as rrt

from presenting.charts import bracket_historgram as cbh
from presenting.charts import bracket_cumulative as cbc

from presenting.charts import missed_at_by_station as cmabs

from presenting.charts import track_single_trip as ctst


start = "2026-11-19T00:00:00Z"
end = "2026-12-03T00:00:00Z"

db_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/vps-2-week-pilot1.db"
stopwatch_csv = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/stopwatch.csv"

requests = llr(db_path, start , end)
print ("requests parsed")
predictions = llp(db_path, start, end)
print("predictions parsed")
health = hfr(requests)
print("health parsed")
longest = hlg(requests)
print("longest parsed")
empty = her(requests)
print("empty parsed")
freshness = flf(requests)
print("freshness parsed")
update = fui(freshness)
print("update parsed")
freshpredic = ffp(predictions,freshness)
print("freshpredic parsed")
parsing = las(freshpredic)
print("parsing parsed")
located = lasi(parsing)
print("located parsed")
trails = tbt(located)
print("trails parsed")
clean_trials,dropped = tdb(trails)
print("clean trials parsed")
arrivals = aia(clean_trials)
print("arrivals parsed")
terminus = ata(clean_trials)
print("terminus parsed")
criteria = cc1a2(arrivals,terminus)
print("criteria parsed")
criteria_no_strike = cc1a2(cwp(arrivals,STRIKE_PERIOD), cwp(terminus,STRIKE_PERIOD))

expected = pandas.concat([arrivals,terminus])



brackets_histogram_png= (Path(__file__).parent / "output" / "brackets_histogram.png")
brackets_cumulative_png= (Path(__file__).parent / "output" / "brackets_cumulative.png")
missesd_at_by_station_png= (Path(__file__).parent / "output" / "missed_at_by_station.png")
track_single_trip_png= (Path(__file__).parent / "output" / "track_single_train.png")
print("analysis image paths created")

station_names = dict(zip(located["naptan_id"], located["station_name"].str.removesuffix(" Underground Station")))

cbh(expected,brackets_histogram_png)
cbc(expected,brackets_cumulative_png)
print("brackets parsed")

cmabs(expected, station_names,missesd_at_by_station_png )
print("missed AT parsed")
ctst(clean_trials, expected, 171, station_names, track_single_trip_png)
print("track single parsed")

timings = sls(stopwatch_csv)
matches = sms(timings,expected,clean_trials,station_names)
crit3 = sc3(matches)
matches.to_csv(Path(__file__).parent / "output" / "stopwatch_matches.csv", index=False)

results = rrt(health,longest,update,criteria,crit3,criteria_no_strike)
csv = Path(__file__).parent/"output"/"pilot_results.csv"
results.to_csv(csv, index=False)

print("well done u did it")
'''
print(critera)


print(len(terminus))


print(len(arrivals))
print(arrivals["seen_at"].sum())
print(arrivals["bracket_s"].median())


print (dropped)
print(len(dropped))
print(dropped["trip"].nunique())


locations=lll(freshpredic)
csv=Path(__file__).parent/"output"/"locations.csv"
locations.to_csv(csv)

print(len(requests))
print(requests.head())

print(len(predictions))
print(predictions.head())

print (health)

print(longest)

print(empty)

print(freshness["label"].value_counts())

print(update)

print(freshpredic)
'''
