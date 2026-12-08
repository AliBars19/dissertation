import re 


#Can i just say the amount of dumb typos tfl have in their payload is embarrasing LMFAO
NO_POSITION_WORDS = [
    "Depot", 
    "Crossover", 
    "crossover", 
    "Reversing", 
    "Loop", 
    "Junction",
    "North of", 
    "South of", 
    "Around", 
    "Near ", 
    "vicinity"
]

TEXT_FIXES = {
    "Elephant and Castle": "Elephant & Castle",          
    "Heathrow Terminal 2,3": "Heathrow Terminals 2 & 3",  
    "Approachihng": "Approaching",                        
    "In between ": "Between ",
    "Arriving At ": "Approaching ",
    "Paddington (Suburban)": "Paddington (H&C Line)"
}

def tidy(station):
    station = station.split(",")[0]                              # "East Finchley, Platform 1" and "Angel, heading towards Kings Cross"
    station = station.split(" on the ")[0]                       # "Finchley Central on the Southbound road"LIKE BRUDDA WHAT 
    station = re.sub(r"\s+([Pp]lat?form|P\d).*$", "", station)   # " Platform 1", " Plaform 1", " platform", " P7" cheekt regex
    return " ".join(station.split())

def list_locations(fresh):
    counts = fresh["current_location"].value_counts()
    return counts

def parse_location(text):
    if text in ("0", "") or "siding" in text.lower() or text.lower().endswith("area") or re.fullmatch(r"[A-Z]{3} RD\d+", text):
        return (None,None)

    for wrong, right in TEXT_FIXES.items():
        text = text.replace(wrong, right)

    if text == "At Platform":
        return("AT","PLATFORM")

    if text.startswith("At ") or text.startswith("Departing ") or text.startswith("Leaving "):
        station = text.removeprefix("At ").removeprefix("Departing ").removeprefix("Leaving ")
        return ("AT", tidy(station))

    if text.startswith("Departed ") or text.startswith("Left "):
        station = text.removeprefix("Departed ").removeprefix("Left ")
        return ("DEPARTED", tidy(station))

    if text.startswith("Between "):
        station = text.removeprefix("Between ")
        station = station.split(" and ")[-1]
        return("BETWEEN", tidy(station))

    if text.startswith("Approaching "):
        station = text.removeprefix("Approaching ")
        return("ARRIVING", tidy(station))

    for word in NO_POSITION_WORDS:
        if word in text:
            return (None, None)

    if re.search(r" [Pp]lat?form \d+$", text):# "Finchley Central Platform 3"
        return ("AT", tidy(text))

    return ("UNPARSED", text)

def add_states(fresh):
    parsed = fresh["current_location"].map(parse_location)
    fresh["state"] = parsed.str[0]
    fresh["station_text"] = parsed.str[1]

    return fresh 

def clean (name):#cleaning/unifying the text so we dont have different strings for the same piece of text 
    name = name.lower()
    name = name.removesuffix(" underground station")
    name = name.replace("'", "")
    return name

def match_station(line, text, stations):

    on_line = stations[stations["line_id"] == line]

    target = clean(text)

    for naptan, name in zip(on_line["naptan_id"],on_line["station_name"]):
        if clean(name) == target:
            return naptan

    candidates =[]
    for naptan, name in zip(on_line["naptan_id"],on_line["station_name"]):
        if clean(name).startswith(target):
            candidates.append(naptan)

    if len(candidates) == 1:
        return candidates[0]

    return None

def add_station_ids(fresh):

    stations = fresh[["line_id","naptan_id","station_name"]].drop_duplicates()

    pairs = fresh[["line_id","station_text"]].dropna().drop_duplicates()

    lookup = {}
    for line, text in zip (pairs["line_id"],pairs["station_text"]):
        lookup[(line,text)] = match_station(line,text,stations)

    ids = []
    for line,text in zip (fresh["line_id"],fresh["station_text"]):
        ids.append(lookup.get((line,text)))

    fresh["location_naptan"] = ids

    fresh.loc[ fresh["station_text"] == "PLATFORM", "location_naptan"] = fresh["naptan_id"]
        
    return fresh