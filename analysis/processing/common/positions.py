STATE_RANKING = {
    "BETWEEN": 1,
    "ARRIVING": 2,
    "AT": 3,
    "DEPARTED": 4
}

def majority(positions):
    counts = positions.value_counts()
    if len(counts) == 0:
        return None
    return counts.index[0]
