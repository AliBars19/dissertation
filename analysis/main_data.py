import pandas

from processing.main.windows import fresh_share as wfs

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

start = "2026-12-09T00:00:00Z"
end = "2026-12-10T00:00:00Z" #will be 22.12 later 

db_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/day2.db"
sq_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/sequences"

derived = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/derived"

status_folder = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/status"
stations_folder = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/timetables/stations"

MARGIN = pandas.Timedelta(minutes=30)

share,unparsed,horizons,stabilities,statuses,unread,timetables = wfs(db_path, sq_path, derived, status_folder, stations_folder,LINES, start, end, MARGIN)
print("share parsed")
print(share.to_string())

print(unparsed)

print(horizons.pivot(index="line_id", columns="horizon", values="median_abs_s").round(1).to_string())
print(horizons.pivot(index="line_id", columns="horizon", values="median_signed_s").round(1).to_string())

print(stabilities.pivot(index="line_id", columns="horizon", values="median_abs_change_s").to_string())
print(stabilities.pivot(index="line_id", columns="horizon", values="share_over_60s").round(3).to_string())

print(statuses.round(1).to_string())
print(unread)

print(timetables.pivot(index="line_id", columns="band", values="tfl_median_abs_s").round(1).to_string())
print(timetables.pivot(index="line_id", columns="band", values="timetable_median_abs_s").round(1).to_string())
print(timetables.pivot(index="line_id", columns="band", values="timetable_median_signed_s").round(1).to_string())