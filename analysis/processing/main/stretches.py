import re

from processing.main.routes import match_on_line

STATUS_WORDS = {
    "no service": "No Service",
    "severe delays": "Severe Delays",
    "minor delays": "Minor Delays",
    "reduced service": "Reduced Service",
    "good service": "Good Service",
}
DIRECTIONS = ["northbound", "southbound", "eastbound", "westbound"]
SCOPE_ENDS = r" due to| while |\.|,| on the rest"


def stretch_stations(start, end, ends_count, routes, stations, names):# every station between two named stations
    first = match_on_line(start, stations, names)
    found = set()
    for branch in end.split("/"):
        last, _, via = branch.strip().partition(" via ")
        last = match_on_line(last, stations, names)
        via = match_on_line(via, stations, names) if via else None
        for route in routes:
            if first in route and last in route and (via is None or via in route):
                i, j = sorted([route.index(first), route.index(last)])
                found.update(route[i:j + 1] if ends_count else route[i + 1:j])
                if not ends_count and i == 0:
                    found.add(route[i])
                if not ends_count and j == len(route) - 1:
                    found.add(route[j])  
    return found


def read_status_text(text, routes, stations, names):# pieces of (stations or None for the whole line, directions or None, status)
    
    phrases = list(re.finditer("|".join(STATUS_WORDS), text, re.IGNORECASE))
    pieces, rest, read = [], None, len(phrases) > 0
    
    for k, phrase in enumerate(phrases):
        
        status = STATUS_WORDS[phrase.group().lower()]
        scope = text[phrase.end(): phrases[k + 1].start() if k + 1 < len(phrases) else len(text)]
        
        if scope.lower().startswith(" on the rest of the line"):
            rest = status
            continue
        
        scope = re.split(SCOPE_ENDS, scope, maxsplit=1, flags=re.IGNORECASE)[0]
        directions = [d for d in DIRECTIONS if d in scope.lower()] or None
        
        for d in DIRECTIONS + ["only"]:
            scope = re.sub(rf"\s*/?\s*\b{d}\b", "", scope, flags=re.IGNORECASE)
        
        scope = re.sub(r"\s+and\s*$", "", scope.strip())
        pairs = re.findall(r"between (.+?) and (.+?)(?= and between |$)", scope)
        
        if not pairs:
            pieces.append((None, directions, status))
            continue
        covered = set()
        
        for start, end in pairs:
            found = stretch_stations(start, end, status != "No Service", routes, stations, names)
            read = read and len(found) > 0
            covered.update(found)
        pieces.append((covered, directions, status))
    
    cause = re.search(r"(?:due to|while we)[^.]*?\bat ([A-Z][^.,]*?)(?=\.|,| while | and |$)", text)
    cause = match_on_line(cause.group(1), stations, names) if cause else None
    
    if rest is None and any(p[0] is not None for p in pieces):
        rest = "Good Service"
    
    return pieces, rest, cause, read


def station_status(pieces, rest, line_status, naptan, platform):# the first piece that covers this station and platform direction
    heading = str(platform).lower()
    
    for stations, directions, status in pieces:
        
        if stations is not None and naptan not in stations:
            continue
        
        if directions is not None and not any(d in heading for d in directions):
            continue
        
        return status
    
    return rest if rest is not None else line_status


def add_station_status(frame, routes, names):# the status at each prediction's own station
    
    stations = sorted({naptan for route in routes for naptan in route})
    readings = {text: read_status_text(text, routes, stations, names) for text in frame["reason"].dropna().unique()}
    statuses, causes, read = [], [], []
    
    for text, line_status, naptan, platform in zip(frame["reason"], frame["status"], frame["naptan_id"], frame["platform_name"]):
        
        if text not in readings:
            statuses.append(line_status)
            causes.append(None)
            read.append(True)
            continue
        
        pieces, rest, cause, ok = readings[text]
        statuses.append(station_status(pieces, rest, line_status, naptan, platform) if ok else line_status)
        causes.append(cause)
        read.append(ok)
    
    return frame.assign(station_status=statuses, cause_station=causes, text_read=read)