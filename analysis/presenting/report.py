import pandas

def results_table(health, longest, update, criteria,c3,criteria_no_strike):
    rows = [
        {
            "criteria":1,
                    "measure": "Share of stops with a bracket of 90s or less",
                    "value": criteria["criteria1"],
                    "pass_mark": "At least 0.80",
                    "passed": criteria["criteria1_pass"]            
        },
        {
            "criteria":2,
                    "measure": "Median bracket (s)",
                    "value": criteria["criteria2"],
                    "pass_mark": "60 seconds or less",
                    "passed": criteria["criteria2_pass"]            
        },
        {
            "criteria":3,
                    "measure": "Median abs diff from stopwatch",
                    "value": c3["criteria3"],
                    "pass_mark": "30 seconds or less on at least 20 timings spread over multiple days",
                    "passed": c3["criteria3_pass"]         
        },
        {
            "criteria":4,
                    "measure": "Median seconds between tfl_newest_timestamp data",
                    "value": update["median_s"],
                    "pass_mark": "Simply a measurement",
                    "passed": None         
        },
        {
            "criteria":5,
                    "measure": "Share of requests that failed",
                    "value": health["share"],
                    "pass_mark": "under 0.01",
                    "passed": health["share"] < 0.01         
        },
        {
            "criteria":5,
                    "measure": "Longest gap between successful requests(s)",
                    "value": longest["longest_gaps"],
                    "pass_mark": "600 seconds or less, my planned stops left out (D-041)",
                    "passed": longest["longest_gaps"] <= 600
        },
        {
            "criteria":"5 (with planned stops)",
                    "measure": "Longest gap counting my own stops (s)",
                    "value": longest["longest_with_planned"],
                    "pass_mark": "Reported only",
                    "passed": None
        },
        {
            "criteria":"1 (no strike)",
                    "measure": "Share of stops with a bracket of 90s or less, 26 Nov 10:00 to 28 Nov 00:00 left out due to strikes obvs",
                    "value": criteria_no_strike["criteria1"],
                    "pass_mark": "Reported only (D-042)",
                    "passed": None
        },
        {
            "criteria":"2 (no strike)",
                    "measure": "Median bracket (s), 26 Nov 10:00 to 28 Nov 00:00 left out due to striks obvs",
                    "value": criteria_no_strike["criteria2"],
                    "pass_mark": "Reported only (D-042)",
                    "passed": None
        },
        ]
    return pandas.DataFrame(rows)