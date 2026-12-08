PLACEHOLDER_IDS=["000"]

def drop_placeholder_ids(located):
    return located[~located["vehicle_id"].isin(PLACEHOLDER_IDS)]


def id_checks(located):# CHECKS whether predictions disagree on the direction of the train
    known = located[located["state"].notna()]
    groups = known.groupby(["vehicle_id", "request_id"]).agg(
        positions=("current_location", "nunique"),
        directions=("direction", "nunique"))
    return {
        "letter_ids": round((~located["vehicle_id"].str.fullmatch(r"\d+")).mean(), 4),
        "two_positions": round((groups["positions"] > 1).mean(), 4),
        "two_directions": round((groups["directions"] > 1).mean(), 4)}