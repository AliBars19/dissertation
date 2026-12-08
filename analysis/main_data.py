import pandas

from processing.load import load_line_freshness as llf
from processing.load import load_line_predictions as llp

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

MARGIN = pandas.Timedelta(minutes=30)

