import glob
import gzip
import json
import pandas


MAX_STATUS_AGE = pandas.Timedelta(minutes=5)# the logger saves one a minute so an older snapshot means a gap
CLOSED = ["Service Closed", "Planned Closure"]#i decided that if its service closed we ignore it doesnt matter what train is on it


def load_status(folder):# every saved minute of Tube status one row per line per snapshot
    rows = []
    for path in sorted(glob.glob(f"{folder}/*/*.jsonl.gz")):
        with gzip.open(path, "rt") as file:
            for text in file:
                if not text.strip():
                    continue
                snapshot = json.loads(text)
                if snapshot["http_status"] != 200:
                    continue
                for line in snapshot["response_body"]:
                    worst = min(line["lineStatuses"], key=lambda status: status["statusSeverity"])
                    rows.append({
                        "fetched_at": snapshot["fetched_at"],
                        "line_id": line["id"],
                        "statuses": len(line["lineStatuses"]),
                        "severity": worst["statusSeverity"],
                        "status": worst["statusSeverityDescription"],
                        "reason": worst.get("reason")})
    status = pandas.DataFrame(rows)
    status["fetched_at"] = pandas.to_datetime(status["fetched_at"], utc=True, format="ISO8601").dt.floor("ms")
    return status.sort_values("fetched_at")


def add_status(frame, status):
    frame = frame.sort_values("tfl_newest_timestamp")
    return pandas.merge_asof(frame, status, left_on="tfl_newest_timestamp", right_on="fetched_at", by="line_id",
                             direction="backward", tolerance=MAX_STATUS_AGE)


def line_open(frame):
    return frame[~frame["status"].isin(CLOSED)]


def status_table(errors):
    errors = errors.assign(abs_error_s=errors["error_s"].abs())
    return errors.groupby(["line_id", "station_status"]).agg(
        predictions=("error_s", "size"),
        median_abs_s=("abs_error_s", "median"),
        median_signed_s=("error_s", "median")).reset_index()