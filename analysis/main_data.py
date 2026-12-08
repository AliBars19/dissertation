import pandas

from processing.windows import fresh_share as wfs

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
end = "2026-12-09T00:00:00Z" #will be 22.12 later 

db_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/day1.db"
sq_path = "/home/alibars/Downloads/UNI/Year 3/dissertation/data/sequences"

MARGIN = pandas.Timedelta(minutes=30)

share,unparsed = wfs(db_path, sq_path,LINES, start, end, MARGIN)
print("share parsed")
print(share.to_string())
print(unparsed)

