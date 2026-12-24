# analysis/

The analysis pipeline written in Python with pandas and matplotlib (D-028). It reads the
logger's SQLite database, follows each train through its `currentLocation` text, infers when it
arrived at each station, and produces the numbers and charts for the pilot's go/no-go decision
(`docs/pilot/README.md`) and, later, the main study.

## Data windows
The pipeline only ever reads the rows inside one time window, set in one place at the top of the
code, so the development/test split cannot be broken by accident.

| Window | From (UTC) | To (UTC) | Use |
|---|---|---|---|
| Development | 2026-11-17 14:45 | 2026-11-18 23:59 | Building and tuning every step |
| Pilot | 2026-11-19 00:00 | 2026-12-02 23:59 | Analysed once, when the pilot ends (D-027) |
| Main collection | 2026-12-08 00:00 | 2026-12-22 00:00 (not included) | Main study, all 11 lines (D-020, dates from D-046, revised 2026-12-08) |

The copy of the database used for development (`data/vps-2026-11-19.db`) also holds about 15 hours
of pilot data and one setup request from 13:43 on 17 November. Both are outside the development
window and are cut off by the loader.

## How it is built
Plain `.py` files run by one script, with the window as a setting, rather than notebooks: running
once on the pilot is then one changed setting, changes show clearly in git, and there is no hidden
state from cells run out of order. A notebook is only used for looking around, never as the
pipeline.

## Build plan
Each step ends with a check that must pass before I start the next one.

### A. Setup
1. **Environment.** (DONE 2026-11-19) A virtual environment in `analysis/.venv` (git-ignored) with
   pandas and matplotlib; exact versions pinned in `requirements.txt`. Python 3.14.10, pandas 3.1.1,
   matplotlib 3.11.2 (L-22 to L-24).
   *Check:* the import prints those versions.
2. **Development copy.** (DONE 2026-11-19) A snapshot of the VPS database taken with SQLite's
   `.backup` (safe while the logger is writing), copied to `data/vps-2026-11-19.db`.
   *Check:* `PRAGMA integrity_check` returns `ok`; 5,764 requests from 2026-11-17 13:43 to
   2026-11-19 15:02 UTC and 1,062,459 predictions. Inside the development window: 3,990 requests.

### B. Build (development data only)
3. **Load.** (FINISHED) The predictions, joined to their lookup tables, in one DataFrame, and the requests in a
   second, both cut to the window, with times turned into UTC datetimes.
   *Check:* the number of prediction rows equals `SUM(record_count)` from an SQL query over the same
   window.
   *Result:* (DONE 2026-11-20) 3,990 requests; `received_at` missing for the 8 failures,
   `tfl_newest_timestamp` missing for 554 (the 8 failures and 546 empty responses while the line was
   closed). 787,251 predictions, equal to `SUM(record_count)`; 16 stations; `destination_name`
   missing for 52 predictions (kept by the `LEFT JOIN`). All times are UTC datetimes cut to the
   millisecond. For every prediction, `expected_arrival` minus `tfl_newest_timestamp` is within one
   second of `time_to_station` (TfL cuts `expected_arrival` to whole seconds), which confirms D-022
   on the whole development window.
4. **Logger health (criterion 5) and line closures.** Failed requests as a share of all requests,
   and the longest gap between successful requests. A successful request with no predictions for a
   line (TfL returns `[]`) is not a failure and not a gap: it means that line was closed. Closed
   periods are found from the data, not from a timetable, because Night Tube nights and engineering
   works differ from the normal hours. For the main collection, one request covers all 11 lines, so a
   closure is found per line from the predictions, not from `record_count`. In the main collection,
   each empty run is labelled against that day's timetable: outside timetabled hours is a scheduled
   closure, inside is flagged and looked into (D-029). No timetables are saved for the pilot, so its
   empty runs are listed without labels.
   *Check:* the same numbers as an SQL query. The development window has two runs of empty
   responses on 2026-11-18: 7 from 00:34:37 to 00:37:37 and 539 from 00:43:37 to 05:12:37 UTC.
   *Progress:* 4.1 (failure rate) and 4.2 (longest gap) done 2026-11-20: 8 of 3,990 requests failed
   (0.20%; 6 `HttpTimeoutException`, 2 `IOException`); the longest gap between successful requests
   is 60.001 s, ending at 2026-11-18 17:23:07 UTC. All 8 gaps of about 60 s are single failed
   requests. Criterion 5 passes on the development data. 4.3 (`empty_runs`) done 2026-11-23: two runs
   of empty responses, requests 1181 to 1187 (7) and 1199 to 1737 (539), matching the SQL check.
   Step 4 DONE.
5. **TfL update rate (criterion 4) and repeats (D-026).** Distinct TfL timestamps per hour, counted
   only while the line is open; responses that repeat or go back to an older TfL timestamp are
   dropped.
   *Check:* the share of repeated responses is close to the 10-minute test (7 of 21). STEP 5 DONE
6. **Position text.** Every distinct form of `currentLocation` listed ("At X", "Approaching X",
   "Between X and Y" and any others), then parsed into a state (AT, DEPARTED, BETWEEN, ARRIVING) and
   station (D-030). Depots, sidings and `0` are counted but not parsed. Station text is matched to
   the `stations` table by a rule (same cleaning on both sides, prefix match for text TfL cut off at
   50 characters, only stations on the train's own line), with a small exceptions file only for what
   the rule cannot match.
   *Check:* at least 99% of the rows that are not depots or `0` get a state and a station; the rest
   are listed.
   *Progress:* 6.1 done 2026-11-24: 82 distinct texts in the 480,711 fresh predictions, saved to
   `analysis/output/locations.csv`. 6.3 (`parse_location`, `add_states`) done 2026-11-24: BETWEEN 210,137,
   AT 194,160, ARRIVING 46,324, DEPARTED 26,590, depots and `0` 3,500, unparsed 0. 19 distinct station
   texts: the 16 stations, two cut off at 50 characters (`Kings Cross St. P`, `Highbury & Isl`) and Step 6 DONE.
7. **Train trails.** One row per train per TfL timestamp, where a train is `lineId` plus `vehicleId`
   (D-022; `vehicleId` is only unique within a line).
   *Check:* one train's trail over an hour reads as a journey along the line.
   *Progress:* 7.1 (`build_trails`, one position per train per update by majority vote, D-031) and
   7.2 (direction from TfL's `direction` field, voted and carried forward) done 2026-11-26: 57,211
   train-updates, 5,696 disagreeing (10%), 44 trains; direction `inbound` 29,551, `outbound` 27,655,
   none 5. The platform name was rejected for direction (wrong at the termini).
   7.3 (`progress`, D-031) and 7.5 (`drop_backwards`) done 2026-11-26: progress runs from 1 to 63; a
   trip ends when the direction changes or the train is unseen for more than 10 minutes, giving 1,483
   trips; 199 updates (0.35%) went backwards and were dropped, leaving 57,012. Train 210's trail from
   20:28 to 20:46 on 2026-11-17 keeps all 20 updates and its progress never goes down. Ties (7.4) are
   left to the plain vote until after the main collection (D-031). Step 7 DONE.
8. **Inferred arrivals**, by the rule in `docs/pilot/README.md` (revised 2026-11-26, D-033): the first
   update in a trip whose progress reaches a station's AT value, bracketed by the update before it,
   with the midpoint as the arrival time and a `seen_at` flag.
   *Check:* 10 inferred arrivals checked by hand against their trails.
   *Progress:* `infer_arrivals` done 2026-11-26: 19,981 arrivals, 14,455 with "At S" seen (72.3%),
   median bracket 60.0 s; train 210's Green Park (28 s, seen) and Vauxhall (60 s, missed-AT) arrivals
   match the worked example. Hand check (10 arrivals drawn with `sample(10, random_state=1)`, checked
   against their trails on 2026-11-26): the station, the bracket, the midpoint and `seen_at` are right
   in all 10 (7 seen, 3 missed-AT). One is physically doubtful: train 267 on 2026-11-18 is "At Pimlico"
   at 19:28:14 and "At Vauxhall" at 19:28:40, 26 s later, although the two stations are about a
   minute apart, so the "At Pimlico" was probably a late position from TfL and the bracket is too
   narrow. The stopwatch sample (criterion 3) is what tests whether TfL's positions run late.
   Step 8 DONE.
9. **Criteria 1 and 2.** Share of expected stops with an inferred arrival whose bracket is 90 s or
   less (D-033), and the median bracket. Expected stops include the station where each train turns
   round, termini included, with that arrival bracketed across the reversal (D-034). Brackets are rounded to
   whole seconds for both criteria (D-035).
   *Progress:* `terminus_arrivals` and `criteria_1_and_2` written 2026-11-26: 19,981 arrivals inside
   trips plus 1,222 turn-round arrivals gives 21,203 expected stops (4 false turn-rounds from trips
   with no direction were found and removed). Hand count, train 210's trip from Walthamstow Central at
   20:15 to Brixton at 20:46 on 2026-11-17: 15 expected stops, brackets from 28.6 to 90.3 s, all 15
   within 90 s in whole seconds (12 with exact times). Exact times give criterion 1 85.3% and criterion
   2 60.011 s; whole seconds give 95.0% and 60 s.
   Step 9 DONE (2026-11-26): `criteria_1_and_2` gives 21,203 expected stops, criterion 1 95.0%
   (pass), criterion 2 60 s (pass), on the development data.
   *Check:* a hand count for one trip matches.
10. **Results table and charts**, written to `analysis/output/`.
    *Check:* running it twice gives identical numbers.
    *Progress:* done 2026-11-27. `presenting/report.py` writes `pilot_results.csv` (criteria 1, 2, 4
    and 5); `presenting/charts.py` draws four charts: the bracket histogram (clusters at 30, 60 and
    90 s), the cumulative bracket chart (95.0% within 90 s against the 80% pass mark), missed-AT
    arrivals by station (Finsbury Park 56% highest, Victoria 17% lowest of the middle stations; the
    termini are near 0% because a turn-round arrival is always seen AT, so they are drawn grey), and
    train 210's trip 171 (15 stops, 13 seen AT, 2 missed-AT, all within 90 s). Two consecutive runs
    gave byte-identical files for all four PNGs and the CSV. Step 10 DONE.
11. **Stopwatch matching (criterion 3).** My timings read from a CSV and matched to inferred arrivals
    at the same station and platform.
    *Check:* every timing is matched or listed as unmatched.
    *Rule (D-036, 2026-11-27):* nearest inferred arrival at the same station and direction; unmatched
    if none is within 180 s. Tested first on four made-up timings inside the development window
    (`data/stopwatch_test.csv`): Oxford Circus 20:35:05, Victoria 20:39:00 and Vauxhall 20:43:20
    southbound on 2026-11-17 should match train 210 at -7.3, -2.3 and -7.4 s, and Oxford Circus at
    03:00 on 2026-11-18 (line closed) should be unmatched.
    *Progress:* code done 2026-11-27 (`processing/stopwatch.py`: `load_stopwatch`, `match_stopwatch`,
    `criteria3`; criterion 3 row added to the results table; matches written to
    `output/stopwatch_matches.csv`). On the four made-up timings: -7.28, -2.25 and -7.39 s (train
    210, `seen_at` True, True, False) and one unmatched, so a median of 7.28 s and criterion 3 False,
    because 3 timings on 1 day is under the minimum of 20 on 2 days. Waiting on my real timings
    (`data/stopwatch.csv`) for the pilot run.

### C. Pilot
12. **One run on the pilot window** after 2 December, then the go/no-go write-up in `docs/pilot/`.
    *Copy (2026-12-03):* `data/vps-2-week-pilot1.db` (461 MB, git-ignored), taken with `.backup`;
    `PRAGMA integrity_check` returns `ok`. 46,014 requests from 2026-11-17 13:43 to 2026-12-03 14:27
    UTC. Inside the pilot window: 40,288 requests (32 short of 14 full days, all on 19 November), 73
    failed, 6,781,596 predictions.
    *Found while checking the copy, for the run to confirm:*
    - Longest gap between requests: 709 s, from 12:36:44 to 12:48:32 on 19 November, the day the
      database was moved to `~/tfl-data/`. Next longest: 324 s, 06:08 the same day (VPS reboot).
      Both were stops I made, so they are left out of criteria 5 (D-041); after them the longest
      gap between successful requests is 90 s.
    - 9.1% of predictions (710,515) use 31 vehicle IDs outside 201 to 277 (`000` to `024`, `627`).
      Almost all are from about 10:00 on 26 November to midnight on 27 November, and part of
      21 November: in those hours every train had such an ID, and only about 18 to 21 trains showed
      at once against about 29 normally. Weekday trains visible per response on 26 and 27 November
      were about 16 to 20, against 28 to 36 on the other weekdays. This matches an RMT Tube drivers'
      24-hour strike from 12:00 on 26 November to 11:59 on 27 November, with disruption reported on
      all lines until about 18:00 on 27 November (Time Out, 27 November 2026; no source names the
      Victoria line, TfL's own status history not checked). In my data the drop starts at about
      10:00 on 26 November and lasts until about 23:00 on 27 November. The 21 November switch
      (18:00 to 23:00) had a normal number of trains, and the only strike that day was on the
      Piccadilly line, so it looks like an ID change only.
    - Overnight closures are rarely fully empty: 535 empty responses in the pilot window, against
      546 in one night of the development data. On 3 of the 10 weeknight mornings, no response was
      empty (at least 1 or 2 predictions every time).
    - Two position texts not seen in the development window: an empty text `''` (359 predictions,
      7 trains, 32 requests, all around 05:50 to 06:00, trains entering service) and "Between
      Northumberland Park Depot and Seven Sisters" (669, parsed as BETWEEN Seven Sisters). The empty
      text crashed `progress` on the first run (`list.index(x): x not in list`): it parsed as
      UNPARSED with no station, so trains whose only row in a request had it got no position. It
      is now treated like `0`: counted, not parsed (D-030).
    - *Run (2026-12-03), `output/pilot_results.csv`:* criteria 1 93.8% (pass), criteria 2 60 s
      (pass, on the mark), criteria 3 17.3 s over 28 timings on 2 days (pass), criteria 4 median
      37.1 s between TfL updates, criteria 5 0.18% failed and a longest gap of 90 s with my two
      stops left out, 708.7 s with them (pass, D-041). Without the strike (D-042): 93.7% and 60 s.
      Stopwatch: all 28 matched by train number; time alone would have picked a different train for
      3 of 28 (235, 211, 213). Signed median difference +0.2 s (no lean either way); median absolute
      15.0 s at Green Park, 18.9 s at Euston; 21 of 28 (75%) within 30 s; seen-AT arrivals median
      -3.8 s (18), missed-AT +21.0 s (10). The first run matched every Euston timing to the wrong
      train because I had written them as northbound; corrected to southbound (see
      `docs/pilot/README.md`) before this run.
    - All 28 stopwatch train numbers, 214 included, appear in TfL's data at that station within
      5 minutes of the timing, so they are TfL's `vehicleId` (3-character text).

### D. Main study (after the main collection)
Prediction error against inferred arrivals, prediction stability, and the lookup-table correction
(H1: week 1 builds the table, week 2 tests it). The published timetable is a third baseline (SQ5,
D-029): at each moment, the timetable's next train, TfL's prediction and my correction are each
compared with the inferred arrival, and the timetable's error is reported by time of day. Each
station gets its own timetabled last time; observations after it are labelled "after timetable" and
reported separately, not removed.

**Detailed plan (written 2026-12-08, day 1 of the collection).** The full results need the whole
window (H1 builds on week 1, 8 to 15 December, and tests on week 2, 15 to 22 December), so the
target is that **all the code is written and checked on day-1 data while the collection runs**, and
22 December is one final run. Steps carry on from the pilot's numbering. Each step ends with a check
that must pass before I start the next one.

13. **Decisions.** (DONE 2026-12-08) Error, horizon and stability (D-047); the Circle line exception
    (D-048); the correction table (D-049); the analysis on my laptop, one line and one day at a time
    (D-050).
14. **Copy and window.** A `.backup` copy of the database on 8 December (day 1 so far) to build on,
    and a second copy after 9 December 00:00 for the whole of day 1. Check: integrity `ok`; one
    request every 10 s since 00:00 (8,640 for the whole day).
15. **Loader per line and day, freshness per line.** Freshness from `line_timestamps`, not the
    request's single timestamp, because lines sometimes differ (31 of 180 responses in the test on
    3 December). Each day read with 30 minutes either side, so trains crossing midnight are not cut.
    Check: fresh share per line close to the one-third seen on 3 December. **(DONE 2026-12-08)** Day 1
    to 10:05: new 33.5% to 33.8% on all 11 lines. About 34% of line responses carry data *older* than
    data already received for that line, which hardly happened in the pilot; only new data is used.
16. **Position text on all lines.** Every distinct text on day 1 listed per line; the parser extended
    for the new forms (Leaving, Arriving At, Around, North/South of, "X Platform 3", Kennington Loop
    and Reversing). Check: 99% or more of predictions parsed; the rest listed.
    **(DONE 2026-12-08)** Unparsed 0.00% on all 11 lines with the extended parser.
    **Day 1 (2026-12-08, 00:00 to 10:05):** 79 kinds of text were not parsed by the pilot parser
    (1.3% of predictions). With the extended parser, the unparsed share is 0.00% on 10 lines and 0.11%
    on the Circle line before the lowercase "sidings" fix, which covers that last text. "Leaving X" is
    read as at X, like "Departing X" in the pilot; "North of", "South of", "Around", "Near", depots,
    crossovers, junctions, loops and reversing sidings are read as no usable position, like sidings in
    the pilot. The 84 position texts in the pilot database parse exactly as before. Separately, 6.6%
    of day-1 predictions had a parsed station name that the pilot's matching could not tie to a station
    (for example "Heathrow Terminal 2,3", "St James's Park" against "St. James's Park", and Royal Oak,
    which TfL lists only under the Hammersmith & City line); matching moves to step 18, against each
    line's full station list.
17. **Vehicle IDs.** `000` left out as a placeholder; a check that an ID stays with one train on each
    line (D-022). Check: share of predictions left out, per line.
    **(DONE 2026-12-08)** My run of step 17's check gave the same numbers as below.
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** predictions from
    trains with ID `000`: Metropolitan 38.6% (about a third of those in sidings), Jubilee 19.9% (82% of
    them between 06:00 and 08:00, so TfL lost the Jubilee IDs for about two hours), Hammersmith & City
    1.3% (mostly Barking Sidings), District 0.2%, all other lines 0%. Bakerloo has IDs with letters
    (5D68, 3S01 and others, 7.7% of its predictions, mostly at Willesden Junction and further north,
    where it shares track with National Rail); kept as their own trains. One train's predictions in the
    same response disagree on its position in 1% to 23% of cases, which the majority rule from the
    pilot settles. On the Circle line, one train's predictions disagree on its **direction** in 50.7% of
    cases (2.6% or less elsewhere), so the Circle line cannot use TfL's direction field (step 18).
17b. **The four shared lines (D-052).** Circle, District, Hammersmith & City and Metropolitan
    predictions are loaded together per day. A train shown under two or more of these labels in the
    same response (same ID and position text) goes to its real line: the Circle if it appears in the
    Circle data, otherwise the one label whose routes start or finish at its destination, otherwise
    TfL's label stays. A prediction copied under two labels (same train, response, station and
    platform) is kept once, from the newer TfL data. Check: per line, the share of predictions moved
    in and the number of copies dropped; the Hammersmith & City station match (step 18) should rise.
    **(DONE 2026-12-08)** My run gave the same numbers as below.
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** the Circle goes
    from 75,165 to 95,502 predictions (21.3% moved in, mostly from the Hammersmith & City), 23,117
    copies (3.4% of the four lines' predictions) are dropped, and the Hammersmith & City station match
    rises from 83.7% to 94.4%, with the Circle's order check unchanged at 99.9%.
18. **Station order per branch, and the Circle line check.** Station order from TfL's
    `/Line/{id}/Route/Sequence/{inbound|outbound}`, fetched once and kept as small static files. Parsed
    station names are matched against the line's full station list from these files rather than the
    stations seen in that line's predictions (see step 16), with "&" read as "and" and full stops
    ignored. For the Circle line, every train's run of stations on day 1 is compared with the expected pattern
    (Hammersmith to Edgware Road, round the loop, back to Edgware Road, and the reverse), and the one
    exception for passing Edgware Road twice is built in (D-048). Check: the share of Circle trips
    that follow the pattern, reported, and what the others look like.
    **(DONE 2026-12-08)** My run gave the same numbers as below. The 10 failed Bakerloo moves are all
    one ID (236) used by two trains at once between 08:30 and 09:03; the Circle and Victoria failures
    are 7 to 9.5 minutes with no update while the train ran 4 or 5 stations.
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** the 22 files (2.1 MB,
    fetched 2026-12-08 11:31) hold 1 to 16 routes per line. TfL's own Circle route is the expected
    pattern, with Edgware Road twice (D-048). Positions matched to a station on the line: 95.8% to
    100% on every line except Hammersmith & City (83.7%). Moves from one station to the next that fit
    a route (at most 3 stations apart): 97.2% (Metropolitan) to 100%, Circle 99.9%. What stays
    unmatched is mostly real: trains passing stations they do not stop at (Neasden on the
    Metropolitan, Ravenscourt Park and Stamford Brook on the Piccadilly), junctions, and "At Dagenham"
    on the District, which could be either Dagenham station. The Hammersmith & City gap is a finding:
    TfL lists predictions at the stations the Circle and Hammersmith & City share west of Edgware
    Road under the Hammersmith & City only, so all 19 Circle trains on day 1 also appear in the
    Hammersmith & City data, including while they are on the loop (Tower Hill, Monument and others,
    6.7% of its predictions).
19. **Trails and arrivals on every line.** Progress measured along the branch sequence that holds the
    train's stations. Check: criteria 1 and 2 per line on day 1; a line under 80% is flagged and
    looked into before going on (R-01 per line); the share of arrivals with a bracket over 60 s,
    which are left out of the error measures (D-051), per line.
    **(DONE 2026-12-08)** My run gave the same numbers as below; the method changes are D-054.
    **Method notes (2026-12-08) [AI-expanded]:** a trip ends when the train's destination changes or
    it is unseen for over 10 minutes; the pilot used `direction`, which the Circle (50.7% disagreeing)
    and the Waterloo & City (missing 95.6% of the time) cannot support, while a destination is missing
    no more often than a direction on any line. Each trip takes the route that holds its destination
    and most of its stations in order. A station on the route twice (Edgware Road on the Circle,
    D-048) counts at the visit nearest the train's last place. An update more than 3 stations ahead of
    the last one, plus one station a minute, is ignored as a wrong match; without this rule, "Departed
    Paddington" on the Circle was read as the other Paddington station and 16.8% of Circle updates
    were dropped as backwards (1.8% with it).
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** criteria 1 (bracket
    90 s or less) 91.1% (District) to 99.0% (Circle) on 10 lines, median bracket (criteria 2) 40 to
    41 s; arrivals with a bracket over 60 s (left out of the error measures) 9.8% (Jubilee) to 19.9%
    (Bakerloo). **The Waterloo & City fails:** 30.4% and a 240 s median, because its trains are shown
    "Between Waterloo and Bank" for most of the 4-minute run; its arrivals mostly fall out of the
    error measures through D-051. Updates dropped as backwards: 0.1% (Victoria) to 5.3%
    (Metropolitan). Clashes (D-053): Metropolitan 154, Jubilee 95, Bakerloo 86, others 10 or fewer;
    the same-direction ones (Metropolitan 57, Bakerloo 34, Jubilee 23) look like one train being
    re-routed (for example Stanmore and Wembley Park, both ahead of it on the same route), and stay
    one train because splitting is by direction.
20. **Prediction error** (D-047), against arrivals bracketed to 60 s or less (D-051). Check: a few predictions traced by hand against the trail.
    **(DONE 2026-12-08)** My run gave the same numbers as below.
    **Method (2026-12-08) [AI-expanded]:** a prediction is linked to the arrival of the same train, in
    the same trip, at the station it predicted, taking the first such arrival from 90 s before the
    prediction was made (so Edgware Road on the Circle links to the visit still to come). Error is
    `expected_arrival` minus the arrival: positive means TfL said later than the train came. Only
    predictions made on the day itself are kept, so the 30 minutes either side are not counted twice.
    Each line-day's errors are saved to `data/derived/errors_{line}_{day}.pkl.gz`, about 2 MB each.
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** median absolute
    error 39 to 70 s by line (Waterloo & City 20 s on 170 errors), median signed error -55 to +16 s (TfL mostly
    says earlier than the train comes; the Central and Jubilee are the exceptions). Errors grow with the
    horizon: 16 to 25 s at 0 to 1 minute, 58 to 232 s at 15 to 30 minutes. The 30+ minute bin holds
    only 0 to 33 predictions per line, because so few predictions reach that far within one trip.
    Linked share is lowest on the Metropolitan (28%: 39% of its predictions have ID `000`) and the
    Bakerloo (40%: trains in Queen's Park sidings). Traced by hand: Victoria train 221 at Oxford
    Circus, arrival 07:19:33 (bracket 49.5 s); its predictions from 07:08 to 07:18 were between 51 s
    early and 51 s late.
    **REVISED 2026-12-08 (D-055, D-056):** predictions that name no destination ("Check Front of
    Train") are no longer linked, and predictions made under "Service Closed" are left out. Day-1
    medians, measured by the AI before my code ran: District 43.2 s (was 46.7), Metropolitan 57.8 s
    (was 62.5), Bakerloo 67.2 s (was 70.2), Hammersmith & City 38.5 s (was 39.2); the other lines are
    unchanged. The District's 30+ minute bin falls from 1,327 s to 75 s.
21. **Stability** (D-047).
    **(DONE 2026-12-08)** My run gave the same numbers as below.
    **Method (2026-12-08) [AI-expanded]:** a change is the difference in TfL's expected time for the
    same train, in the same trip, at the same station, from one fresh update to the next (one
    prediction per train, station and update). Positive means TfL now says later. Only changes made on
    the day itself are kept; each line-day's changes are saved to
    `data/derived/changes_{line}_{day}.pkl.gz`.
    **Day 1 (2026-12-08, 00:00 to 10:05), measured by the AI before my code ran:** median size of a
    change 5 to 14 s on 10 lines, Bakerloo 24 s; changes over 60 s 2.5% (Hammersmith & City) to 11.9%
    (Metropolitan); about a third of updates leave the expected time unchanged. Changes are smaller
    under 4 minutes ahead (3 to 8 s on most lines) than from 4 minutes on (8 to 26 s).
    **REVISED 2026-12-08 (D-055, D-056):** same two rules as step 20. Median change Bakerloo 17 s
    (was 24), Metropolitan 9 s (was 14), District 7 s (was 8); changes over 60 s Metropolitan 9.1%
    (was 11.9%).
22. **Service status (SQ2, D-045).** Each prediction gets its line's status at that moment (the latest
    snapshot before it). Check: share of predictions with a status, and the status values seen.
    **Method (2026-12-08, D-057) [AI-expanded]:** 22a gives each prediction its line's worst status
    from the latest snapshot no more than 5 minutes before it; 22b reads TfL's text for the stretch
    and the cause station. Status files: `data/status/{date}/{date}T{HH}Z.jsonl.gz` from the VPS.
    **Day 1, measured by the AI before my code ran:** 1,672 snapshots from 7 Dec 16:00 to 8 Dec
    19:53, all HTTP 200, one missed minute. 100% of usable errors have a status (oldest 101 s).
    Statuses seen: Good Service, Minor Delays, Severe Delays, Part Suspended, Service Closed; 3.2% of
    line-snapshots carry two statuses. Usable errors made during a disruption: Metropolitan 98%,
    Jubilee 82%, Central 59%, Bakerloo 54%, District 12%, the other six lines none. TfL's
    `affectedStops` and `affectedRoutes` are always empty (hence 22b).
    **22a (DONE 2026-12-08)** My run gave the same numbers as the AI's prototype.
    **22b (DONE 2026-12-08)** My run gave the same numbers as below.
    **22b, day 1, measured by the AI before my code ran:** every status text read. The station's
    status differs from the line's for Bakerloo 44.1% of usable errors, Metropolitan 32.1%, District
    12.2%, Central 2.8%, Jubilee 1.2%. With it, the Bakerloo's "Part Suspended" errors split into
    Severe Delays 14,227 (78.3 s), Minor Delays 8,077 (75.8 s) and No Service 220 (61.3 s), against
    Good Service 18,056 (57.3 s). Causes named: Neasden (Jubilee, Metropolitan) and Wembley Central
    (Bakerloo). 702 usable errors were at stations inside a "No service" stretch (D-057 update).
23. **Timetable baseline (SQ5, D-029).** (DONE 2026-12-09) First check whether TfL splits the saved timetables by day
    type (Monday to Thursday, Friday, Saturday, Sunday). Then each station's next timetabled train
    at each moment against the inferred arrival, error by time of day, and each station's
    timetabled last time for the "after timetable" label.
    **23a, day types, checked by the AI on 2026-12-09:** yes. The 36 end-of-line files hold 9 schedule
    names: Monday - Thursday, Monday - Friday, Friday, Saturday (also Good Friday), Saturdays and
    Public Holidays, Sunday, and, on the Piccadilly only, Tuesdays, Wednesdays and Thursdays (a
    temporary timetable with no Monday, Friday or weekend schedule in the 8 December files). The
    Waterloo & City has Monday - Friday only. Each schedule runs from about 03:00 to 03:00, with hours
    past 24 (up to 26:59 on Night Tube nights). Times are whole minutes. Between 7 and 8 December the
    District and Piccadilly files changed and the other nine lines' did not.
    **REVISED 2026-12-09 (D-058):** the end-of-line files miss every train that starts
    part-way along a line (Central: 3,300 timetabled calls against 4,107 inferred arrivals, 07:00 to
    10:00 on day 1), so the baseline uses each station's own timetable, fetched daily on the VPS from
    9 December by a script outside the logger. Day 1 is left out of SQ5.
    **Method (D-058) [AI-expanded]:** at each new TfL response, for each station and direction (from
    the route the trip follows): TfL's soonest train still to arrive, the first timetabled train at or
    after the moment, and the first inferred arrival after it (bracket 60 s or less, within 30
    minutes). Errors by line and time band. Arrivals after a station's last timetabled train, until 10
    minutes before the next first train, are labelled "after timetable" (usable errors too) and kept
    out of the SQ5 table. Outputs `trains_{line}_{day}.pkl.gz` in `data/derived/`.
    **Prototype, measured by the AI before my code ran** (8 December 00:00 to 10:05, with the
    9 December station timetables, Victoria, Central and Northern only): 19% to 21% of moments left out
    (mostly brackets over 60 s); median absolute error of the next train, TfL against timetable:
    Victoria 28.3 against 38.1 s, Central 28.3 against 84.4 s, Northern 30.0 against 61.8 s. Usable
    errors after timetable: 0.6% to 0.7%. Check on my run: day 2, all 11 lines.
    **Day 2 so far (9 December 00:00 to 13:31, `data/main.db` from `data/pull.sh`), measured by the AI
    before my code ran:** the station fetch gave 733 timetables and 35 empty answers (line ends in
    their arriving direction). Median absolute error of the next train, TfL against timetable:
    Bakerloo 40.4 / 67.0 s, Central 30.9 / 87.9, Circle 48.0 / 122.9, District 31.9 / 94.0, Hammersmith
    & City 36.1 / 128.0, Jubilee 29.9 / 58.1, Metropolitan 37.9 / 107.7, Northern 30.1 / 66.9,
    Piccadilly 32.4 / 73.1, Victoria 28.6 / 38.0. The timetable is mostly early (trains later than
    planned); its one win is the Victoria line from 05:00 to 07:00 (22.4 s against TfL's 30.5 s).
    Moments left out: 17% to 27% (mostly brackets over 60 s). Usable errors after timetable: 0% to
    0.96%, Metropolitan 2.26% (median 241 s). The Waterloo & City cannot be compared: both stations are
    termini, so the next train is always an arriving one, which has no timetable (88.5% of moments).
    **Found on day 2 and settled (2026-12-09):** a bare position text "Uxbridge" (32 predictions,
    Metropolitan and Hammersmith & City, 05:39 to 06:06) stopped the run with a `KeyError` in
    `train_moments`, because an unparsed text kept its station; only the four states now follow a
    train, as D-030 says, and unparsed texts stay counted (step 16). A Bakerloo text "No service between
    Elephant & Castle and Lambeth North" names two neighbouring stations, so with both ends excluded
    nothing was covered and 4,723 errors fell back to the line's "Part Suspended"; a named end that is
    the end of the line now counts as having no service (D-057 update). `unknown_schedules` counted a
    Circle route that only runs on Sundays; it now counts only schedule names the code does not know.
    Day 1 is unchanged by all three. With them, day 2 so far (measured by the AI before my run) has
    `unknown_schedules` 0 on every line and the Bakerloo's status split into Good Service 103,689
    errors (61.7 s) and No Service 154 (118.3 s), with no "Part Suspended" left; every other number
    above is unchanged. Pulls use `data/pull.sh` (option B: one logger save failed during
    the 12-second copy on 9 December, about 0.01% of a day; the count is printed on every pull).

    **My run (2026-12-09, day 2 to 13:31):** every number matched the AI's measurement above, line by
    line, including the Bakerloo and Piccadilly status splits (Piccadilly: Good Service 364,137, No
    Service 475 at 106.8 s, also changed by the end-of-line rule). One text is still unread: "Severe
    delays between High Barnet and Finchley Central and Mill Hill East" (1,677 Northern errors, 0.32%
    of its day), which falls back to the line's status and is reported, not fixed.

**Where I am (2026-12-10):** steps 13 to 26 done. Only the final run (step 27) is left.

| Step | What is left | Needs | When |
|---|---|---|---|
| 27 | Final run on 8 to 22 December | `bash data/pull.sh` after 22 Dec 00:00, stopwatch timings | After 22 Dec |
| - | 20+ stopwatch timings, including a branching line and the Circle | A day on the Tube | Before 21 Dec |
| - | Watch `unknown_schedules` on Friday to Monday (Piccadilly has only Tuesday to Thursday schedules) | Daily station fetch (cron, 03:30 UTC) | Each pull |
24. **Correction table and test (H1, D-049).** (DONE 2026-12-09 on the dry-run split) Built on week 1 with every factor known at prediction
    time and the fallback levels, tested on week 2. Check: the share of week-2 predictions corrected
    at each level.
    **Settled 2026-12-09 (D-049 REVISED):** H1 judged on the median absolute error with the mean shown;
    the cell uses the station's own status and TfL's `platformName` for direction; one pooled verdict
    with a 95% interval from 1,000 resamples of whole train-days. **Method [AI-expanded]:** five
    tables, one per level (all eight factors; without destination; without status; without day type;
    line, horizon and time band only), each keeping cells with at least 30 build errors; a test
    prediction takes the most detailed cell it finds and subtracts that cell's median signed error;
    with no cell it is left as TfL gave it. The same correction is applied to TfL's next train in the
    SQ5 comparison, so the next-train frame now carries the prediction's platform, destination,
    horizon and station status.
    **Dry run, measured by the AI before my code ran (build 8 December, all of it from the 9 December
    copy; test 9 December to 13:31):** median absolute error over all lines 58.2 s for TfL, 38.8 s
    corrected (mean 91.0 s and 66.8 s); gain 18.7 to 20.3 s (95% interval). Every line improves except
    the Waterloo & City (21.7 s to 24.5 s on 172 errors, 45% of them with no cell). Per line, TfL then
    corrected: Bakerloo 61.8 / 45.7, Central 53.6 / 39.2, Circle 70.9 / 39.8, District 65.6 / 38.8,
    Hammersmith & City 61.9 / 38.1, Jubilee 64.1 / 35.6, Metropolitan 63.6 / 39.0, Northern 56.0 / 39.1,
    Piccadilly 59.5 / 42.6, Victoria 42.7 / 30.9. Share corrected at the most detailed level: 4.5%
    (Jubilee) to 98% (Victoria); the Bakerloo and Jubilee mostly fall back to "without status" because
    8 December had delays on those lines and 9 December did not. Next train (SQ5), timetable / TfL /
    corrected: for example Circle 122.9 / 48.0 / 30.1, Victoria 38.0 / 28.6 / 22.8. A Monday building
    a Tuesday is the easiest case; week 1 to week 2, with its weekend and different disruptions, is the
    real test.
    **My run (2026-12-09):** every number above matched, line by line, including the interval and the
    share at each level.
25. **Results tables and charts** in `analysis/output/main/`, including predictions over 30 minutes
    out (D-047). (DONE 2026-12-09 on the dry-run days) Every table is pooled over all days from the
    saved per-day files, so medians are of all rows, never of daily medians: error and changes by
    horizon, time band and status, the SQ5 timetable table over the days with station timetables,
    the H1 table, the share corrected at each level and the next-train table, as CSVs, plus six
    charts (four heatmaps, the H1 dumbbell, the next-train dots). **My run (2026-12-09):** all nine
    CSVs the AI also made were identical, byte for byte, to the AI's dry run. Worth noting for the
    write-up: errors over 30 minutes out are few and wild (Metropolitan median 489 s), and the error
    nearly triples from under a minute out (18 to 26 s) to 8 to 15 minutes out (54 to 86 s).
26. **Dry run on days 1 and 2**, with day 1 standing in for week 1 and day 2 for week 2, so every step
    runs end to end before 22 December.
    **Run by the AI on 2026-12-09 on a scratch copy, before my code:** steps 13 to 25 end to end on 8
    December (whole day) and 9 December (to 13:31) with no errors. Processing one whole day of all 11
    lines took about 20 minutes, steps 24 and 25 about 2.5 minutes. Fourteen days in one go would take
    about 4.5 hours. I keep one script and run the final run overnight (decided 2026-12-09); the
    pulled copy stays `data/main.db` so each pull only sends what changed.
    **My run (DONE 2026-12-10, whole of 8 and 9 December):** ran end to end with no errors. Every 8
    December row matched the dry run (for example Bakerloo 61.8 s, Victoria 44.7 s), and the stopwatch
    matches were identical to the AI's test. With the whole of 9 December as the test day: median
    absolute error over all lines 58.8 s for TfL, 39.6 s corrected, a gain of 19.2 s (33%); mean 90.6 s
    and 65.7 s (gain 24.9 s, 27%); gain 18.5 to 19.9 s (95% interval), close to the dry run's 18.7 to
    20.3 s. Every line improves except the Waterloo & City (19.1 s to 21.2 s on 436 predictions).
    Share corrected at the most detailed level: 35% (Jubilee) to 97% (Hammersmith & City). Next train
    (SQ5), timetable / TfL / corrected: TfL beats the timetable on all 11 lines and the correction
    beats TfL on 10 (the Waterloo & City is 12.5 s against 14.6 s on only 20 moments); for example
    Circle 118.0 / 48.8 / 30.8, Victoria 42.2 / 27.4 / 21.9. The whole day brought three new unread
    status texts, all on the Piccadilly on 9 December ("No service between Hatton Cross and Heathrow
    Terminals and MINOR DELAYS ...", twice, and "No service between Rayners Lane and Uxbridge for the
    rest of the day ..."): 31,171 Piccadilly errors, 0.43% of its day, which fall back to the line's
    "Part Suspended" and are reported, not fixed. To check at step 27: how often these texts come back
    over the 14 days.
27. **Final run once** on the whole window after 22 December 00:00, plus the stopwatch check on the
    main data (my re-timed trains, D-040).
    **Prepared 2026-12-09:** the stopwatch check for the main data (D-040 update): each day's inferred
    arrivals are saved with the platform TfL named for that train (`arrivals_{line}_{day}.pkl.gz`),
    and my timings in `data/stopwatch-main.csv` are matched on line, station, platform direction and
    train number. **Tested by the AI before my code, on six made-up timings on 9 December**
    (`data/stopwatch-main-test.csv`): Green Park northbound trains 223 and 276 matched at +28.4 s and
    -11.9 s; a wrong train number fell back to the nearest train (236, -1.8 s, flagged); at Camden
    Town, where trains 132 and 060 arrived northbound at the same moment, the train number picked
    132 (+23.3 s) where the nearest-train rule alone would have picked 060; Blackfriars eastbound on
    the Circle matched 211 at -16.7 s; 02:30 with the line closed was unmatched. The final copy is
    taken with the logger stopped (D-059): `bash data/pull.sh final`. **Steps for 22 December:**
    stop the logger, pull with `final`, set `start`/`end` to 8 and 22 December, `BUILD_DAYS` 8 to 14,
    `TEST_DAYS` 15 to 21, `SQ5_DAYS` 9 to 21 and the real stopwatch file, then run overnight.
    **Final run (DONE 2026-12-23, 8 to 21 December, all 11 lines):** my own two runs stopped, one on a
    timetable file that was a TfL error page (D-058 update), one when the laptop ran out of memory.
    The AI then ran `main_data.py` at my request, through a temporary script that did each day in its
    own process and used a copy of `correction.py` with two memory-saving lines; the copy gave
    identical results to my file on three lines and five days. The other analysis code was mine
    unchanged. 2.45 million inferred stops, 75.0 million usable errors.
    - **Criteria 1 and 2:** 10 of 11 lines pass both on every day (criteria 1 from 87.1% on the
      Hammersmith & City to 99.2% on the Circle; highest daily median 50 s). The Waterloo & City fails
      (45.4%), for the reason in step 19.
    - **Criteria 3:** passes. All 20 timings matched over 2 days, 19 by train number, median 17.2 s.
    - **H1 holds:** on 39.3 million week-2 predictions the median absolute error falls from 55.9 s to
      39.8 s, a gain of 16.1 s (29%), 95% interval 15.8 to 16.4 s; mean 84.4 s to 61.1 s (28%). All 11
      lines improve, from 5.4 s (Waterloo & City) to 28.6 s (Jubilee).
    - **SQ2:** the median error grows from 21 to 26 s under a minute out to 53 to 81 s at 8 to 15
      minutes (no Waterloo & City figures that far out). It is worst from 16:00 to 19:00 on 9 of 11
      lines. Severe Delays change it little (at most 18 s more than Good Service, on the Piccadilly).
      5.1% of prediction changes are over 60 s.
    - **SQ5 (week 2):** TfL beats the timetable and the correction beats TfL on all 11 lines; for
      example Hammersmith & City 117.4 / 32.7 / 29.2 s and Victoria
      45.4 / 30.1 / 24.1 s (timetable / TfL / corrected). Over 9 to 21 December TfL beats the timetable in
      every time band, except one each on the Victoria and the Waterloo & City.
    - **Unread status texts:** 0.64% of usable errors fall back to the line's status, most on the
      Piccadilly (2.2% of its errors, 10 texts).
