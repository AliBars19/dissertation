# Pilot results and go/no-go decision

**Date:** 2026-12-03 · **Decision: GO** · **Decided by:** me

The pilot logged the Victoria line every 30 seconds from 19 November to 2 December 2026 (D-027) and
was analysed once, on 3 December, with the pipeline in `analysis/` (step 12), against the criteria in
`README.md` that I fixed before any pilot data was analysed. All five criteria pass, so the main
collection goes ahead on all 11 lines from 7 to 20 December (D-020), polling every 10 seconds (D-032).
**Update 2026-12-04:** the window moved to 5 December 00:00 to 19 December 00:00 UTC (D-044).

## Data
- **Copy:** `data/vps-2-week-pilot1.db`, taken on 2026-12-03 with SQLite's `.backup` while the logger
  kept running; `PRAGMA integrity_check` returns `ok`.
- **Pilot window:** 40,288 requests (32 short of 14 full days, all on 19 November), 73 failed,
  6,781,596 predictions. The database grew about 29 MB a day.
- **Through the pipeline:** 4,123,315 predictions (60.8%) from responses with new TfL data; 494,472
  train-updates, of which 10.6% had predictions disagreeing about the train's position (settled by
  majority vote, D-031) and 0.49% went backwards and were dropped; 13,793 trips; 177,345 expected
  stops (167,949 inside trips and 9,396 where a train turned round). "At S" was seen for 72.1% of
  arrivals inside trips.
- **Stopwatch:** 28 timings of doors opening, written to the minute, with the train number: 10
  northbound at Green Park on 29 November and 18 southbound at Euston on 1 December
  (`data/stopwatch.csv`).

## Results

| # | Question | Result | Pass mark | |
|---|---|---|---|---|
| 1 | Can a train be followed? | 93.8% of expected stops have an inferred arrival with a bracket of 90 s or less | at least 80% | pass |
| 2 | How precise is an inferred arrival? | median bracket 60 s | 60 s or less | pass |
| 3 | Do inferred arrivals match reality? | median absolute difference 17.3 s, 28 timings on 2 days | 30 s or less, at least 20 timings on at least 2 days | pass |
| 4 | How often does TfL's data change? | median 37.1 s between new TfL timestamps | measured only | |
| 5 | Is the logger reliable? | 0.18% of requests failed; longest gap 90 s | under 1%, no gap over 10 minutes | pass |

Reported alongside, as decided before they were computed:
- **Without the strike period** (26 November 10:00 to 28 November 00:00 UTC, D-042): criteria 1 is
  93.7% and criteria 2 is 60 s.
- **Counting my own stops of the logger** (D-041): the longest gap is 708.7 s, when I stopped the
  service on 19 November to move the database, and the next is 324 s, a VPS reboot the same morning.

## Stopwatch matching (criteria 3)
Every timing was read as the middle of its minute and matched to the same train by its number
(D-040). All 28 matched by train number.

| | Timings | Median absolute difference | Median signed difference |
|---|---|---|---|
| All | 28 | 17.3 s | +0.2 s |
| Green Park, 29 Nov | 10 | 15.0 s | |
| Euston, 1 Dec | 18 | 18.9 s | |
| "At S" seen by an update | 18 | 17.0 s | -3.8 s |
| Train came and went between updates (missed-AT) | 10 | 21.0 s | +21.0 s |

21 of 28 timings (75%) are within 30 s. Matching by time alone (D-036) would have picked a different
train for 3 of the 28 (trains 235, 211 and 213).

## What the results mean
**[AI-expanded]**
- **The method works.** Nineteen in twenty expected stops can be pinned down to within a minute and a
  half, and against what I saw on the platform the inferred arrivals are a median of 17 s out, with
  no lean either way (+0.2 s signed). That is the question the pilot was for: whether actual arrival
  times can be inferred from the position text at all (R-01). They can.
- **Most of the remaining error is the polling interval, not the method.** Where an update caught
  the train "At S", the inferred arrival is a median of 3.8 s before the doors opened, which fits doors
  opening a few seconds after the train stops, although the minute rounding is larger than that. Where the train arrived and left between two
  updates, the midpoint of the bracket lands a median of 21 s late. Polling every 10 seconds in the
  main collection makes those brackets narrower: in the separate one-hour 10-second test, the median
  bracket fell from 60.2 s to 40.3 s and arrivals with "At S" seen rose from 69.8% to 82.6%.
- **Criteria 2 passes with no margin.** At 30-second polling a bracket can only be about 30, 60 or
  90 s (one to three updates), so the median lands on 60 s. This is the reason for 10-second polling,
  not a weakness of the method.
- **The strike did not hurt the method.** During the RMT drivers' strike only about 16 to 20 trains
  showed at once against about 29, and every train had a vehicle ID outside the usual 201 to 277 range,
  yet criteria 1 without the strike period is slightly lower (93.7% against 93.8%). Disruption is
  exactly when predictions are expected to be worst, so the main study reports disrupted periods
  separately rather than dropping them.

## Limits of this pilot
**[AI-expanded]**
- **Stopwatch times were written to the minute** (D-040), so each one carries up to 30 s of rounding,
  the same size as criteria 3's pass mark. Reading them as the middle of the minute makes the typical
  rounding error about 15 s. I re-time at least 20 trains to the second during the main collection.
- **I timed doors opening**, not the train stopping, which makes my times a few seconds late against
  the arrival the protocol describes.
- **One Euston error on my side, corrected before the final run:** I wrote the Euston timings
  down as northbound, but I was on the southbound platform. TfL's data showed all 18 trains going from
  King's Cross St. Pancras to Euston to Warren Street. The first run therefore matched every Euston
  timing to a different train; I confirmed the platform and changed the 18 rows to southbound.
- **One line, two stations, two evenings.** Both stopwatch sessions were in the late afternoon or
  evening, on the Victoria line, which has no branches. The main study needs its own checks on
  branching lines and the Circle line.
- **The criteria 5 rule about my own stops (D-041) was made after I saw the gaps.** Both stops are
  shown in my session log at the time, and from 20 November onwards no two successful requests were
  more than 90 s apart.

## Found in the pilot data, for the main collection
- **Two position texts not seen before:** an empty text (359 predictions, trains entering service at
  about 05:50 to 06:00) now counts as no position, like `0`; "Between Northumberland Park Depot and
  Seven Sisters" (669) parses as between stations.
- **Vehicle ID scheme changes:** 9.1% of predictions used IDs outside 201 to 277, almost all during the
  strike and on the evening of 21 November. Whether such an ID stays with one train needs checking on
  all lines.
- **Overnight closures are rarely fully empty:** 535 empty responses in the pilot against 546 in one
  development night; on 3 of 10 weeknight mornings no response was empty. Closures are found from
  the data per line, not from empty responses alone.
- **Train numbers on the trains are TfL's `vehicleId`:** all 28 I wrote down appear in TfL's data at
  that station within 5 minutes.

## Before the main collection
1. Logger on all 11 lines, polling every 10 s, asking for gzip, storing TfL's timestamp per
   prediction, and a storage plan that fits the VPS; deployed and checked before 7 December.
   Done 2026-12-04: deployed at about 16:39 UTC and checked (D-044).
2. No planned stops of the logger from 7 to 20 December (D-041); now 5 to 19 December (D-044).
3. Re-time 20 or more trains to the second during the collection.

## All-lines test before the main collection (2026-12-03)
A one-off run outside the logger, from my laptop with the secondary key: 180 requests for all 11
lines in one call, every 10 s, from 19:33:40 to 20:03:30 UTC, asking for gzip. All 180 returned 200.

- **gzip works:** a median of 164 KB on the wire against 3.72 MB unpacked (22.7 times smaller).
  At 10 s that is about 1.4 GB downloaded a day instead of about 32 GB.
- **Size:** a median of 3,954 predictions per response (3,717 to 4,096), from 4 (Waterloo & City)
  to 853 (Northern).
- **Speed:** fetch median 0.13 s (95th percentile 1.34 s), JSON parse 0.03 s; well inside 10 s.
- **How often the data changes:** 62 new TfL timestamps in 30 minutes; gaps between new data of 10 s
  (10 times), 20 s (14), 30 s (17), 40 s (11), 50 s (8), 60 s (1). 50 of 179 responses were exact
  repeats of the one before. Only 34.5% of the predictions came in a line's response with newer data
  than any earlier response for that line.
- **One clock for the whole network, mostly:** a response holds at most 2 distinct TfL timestamps
  (median 1), and in 149 of 180 responses every line had the same newest timestamp. In the other 31
  the lines differed, so freshness is stored and judged per line.
- **Position text:** 1,760 distinct texts on 11 lines (84 on the Victoria line). The pilot parser
  gives AT 42.3%, BETWEEN 37.4%, ARRIVING 9.3%, DEPARTED 8.4%, no position 1.5% (sidings, `0`, empty)
  and unparsed 1.2% (57 texts). New forms: "Leaving X", "Arriving At X", "Around X", "North of X",
  "South of X", "X Platform 3" without "At", "Kennington Loop", "Kennington Reversing". The logger
  stores the text as sent, so this is analysis work, not a logger change.
- **Station codes:** 271 stations; 269 IDs start `940GZZLU`, and the other two are Battersea Power
  Station (`940GZZBPSUST`) and Nine Elms (`940GZZNEUGST`). The last three letters are unique across
  all 271, so the API's 3-letter codes work; those two keep their full ID under the contract's rule.
- **Vehicle IDs repeat across lines** (for example `201` on the Bakerloo, Circle, Waterloo & City and
  Victoria lines), which confirms a train is line plus vehicle (D-022). `000` appears on the Circle,
  District, Jubilee and Metropolitan lines and is probably a placeholder, not one train.

**Storage estimate for 7 to 20 December** (assumption: a whole day averages 72% of this evening half
hour, the ratio seen on the Victoria line in the pilot; about 59 bytes per stored prediction, from
the pilot database):

| What is stored | Database | Raw files | Total for 14 days | Share of 17 GB free |
|---|---|---|---|---|
| Everything | about 20.3 GB | about 13.6 GB | about 33.9 GB | about 200% |
| Only line responses with new data | about 7.0 GB | about 4.7 GB | about 11.7 GB | about 69% |
| Only new data, no raw files | about 7.0 GB | 0 | about 7.0 GB | about 41% |
