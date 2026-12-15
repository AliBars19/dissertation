import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOLERANCE_M = 2
OSM_NAMES = {"hammersmith-city": "Hammersmith & City", "waterloo-city": "Waterloo & City"}


def metres(a, b):
    x = (b[1] - a[1]) * 111_320 * math.cos(math.radians(51.5))
    y = (b[0] - a[0]) * 111_320
    return math.hypot(x, y)


def off_line(p, a, b):
    base, c, d = metres(a, b), metres(a, p), metres(p, b)
    if base == 0:
        return c
    s = (base + c + d) / 2
    return 2 * math.sqrt(max(0, s * (s - base) * (s - c) * (s - d))) / base


def simplify(points):
    if len(points) < 3:
        return points
    gaps = [off_line(p, points[0], points[-1]) for p in points[1:-1]]
    if max(gaps) <= TOLERANCE_M:
        return [points[0], points[-1]]
    k = gaps.index(max(gaps)) + 1
    return simplify(points[:k + 1])[:-1] + simplify(points[k:])


def join_track(pieces):
    track = list(pieces[0])
    if track[0] in (pieces[1][0], pieces[1][-1]):
        track.reverse()
    for piece in pieces[1:]:
        if piece[0] != track[-1]:
            piece = piece[::-1]
        if piece[0] != track[-1]:
            raise ValueError("gap in the track")
        track += piece[1:]
    return track


def read_tfl(line):
    stations, stretches = {}, []
    for direction in ("inbound", "outbound"):
        data = json.loads((ROOT / f"data/sequences/{line}_{direction}.json").read_text())
        found = {s["id"]: s for seq in data["stopPointSequences"] for s in seq["stopPoint"]}
        for route in data["orderedLineRoutes"]:
            codes = [i[-3:] for i in route["naptanIds"]]
            for i in route["naptanIds"]:
                name = found[i]["name"].replace(" Underground Station", "")
                stations.setdefault(i[-3:], (name, found[i]["lat"], found[i]["lon"]))
            stretches += [s for s in zip(codes, codes[1:]) if s not in stretches]
    return stations, stretches


def cut_route(route, stations, curves, platforms):
    members = [m for m in route["members"] if not m["role"].startswith("platform")]
    pieces = [[(p["lat"], p["lon"]) for p in m["geometry"]] for m in members if m["type"] == "way"]
    stops = [(m["lat"], m["lon"]) for m in members if m["type"] == "node" and m["role"].startswith("stop")]
    if not stops:         # sidings, not a train route
        return
    track = join_track(pieces)
    last_code, last_at = None, 0
    for stop in stops:
        at = min(range(last_at, len(track)), key=lambda i: metres(track[i], stop))
        code = min(stations, key=lambda c: metres(stations[c][1:], stop))
        platforms.setdefault(code, []).append(stop)
        if last_code:
            curves.setdefault((last_code, code), track[last_at:at + 1])
        last_code, last_at = code, at


def main():
    osm = json.loads((ROOT / "data/osm/tube-routes.json").read_text())
    numbers = json.loads((ROOT / "map.json").read_text())["lines"]
    network = {"source": "Track: OpenStreetMap (ODbL), www.openstreetmap.org/copyright. "
                         "Licence: opendatacommons.org/licenses/odbl. Stations: TfL.",
               "osmDate": osm["osm3s"]["timestamp_osm_base"], "lines": []}
    for number, line in sorted((int(n), name) for n, name in numbers.items()):
        stations, stretches = read_tfl(line)
        curves, platforms = {}, {}
        for route in osm["elements"]:
            if route["tags"].get("ref") == OSM_NAMES.get(line, line.capitalize()):
                cut_route(route, stations, curves, platforms)
        rows, borrowed, skipped = [], [], []
        for f, t in stretches:
            if (f, t) not in curves and (t, f) in curves:    # use the other direction's track, backwards
                borrowed.append(f"{f}>{t}")
                curves[(f, t)] = curves[(t, f)][::-1]
            if (f, t) not in curves:
                skipped.append(f"{f}>{t}")
                continue
            points = simplify(curves[(f, t)])
            rows.append({"f": f, "t": t, "points": [[round(x, 5), round(y, 5)] for x, y in points]})
        dots = []
        for code, (name, lat, lon) in stations.items():
            spots = platforms.get(code, [(lat, lon)])
            dots.append({"code": code, "name": name,
                         "lat": round(sum(s[0] for s in spots) / len(spots), 5),
                         "lon": round(sum(s[1] for s in spots) / len(spots), 5)})
        network["lines"].append({"l": number, "id": line, "stations": dots, "stretches": rows})
        print(f"{line:17} {len(dots):3} stations {len(rows):4} stretches "
              f"{sum(len(r['points']) for r in rows):5} points  borrowed {borrowed} skipped {skipped}")
    out = ROOT / "waylo/Resources/network.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(network, separators=(",", ":"), ensure_ascii=False))
    print(f"saved {out.relative_to(ROOT)}, {out.stat().st_size / 1000:.0f} KB")


if __name__ == "__main__":
    main()