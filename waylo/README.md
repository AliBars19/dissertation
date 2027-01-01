# waylo/

Waylo, my iOS app (objective O4), written by hand in Swift and SwiftUI and built on Fedora with xtool
(D-005, D-007). It shows London Underground trains live on a map, and next to each of TfL's
predicted arrival times it shows my corrected "Likely" time from the study's lookup table (SQ3). Commuters
try it for the survey (SQ4).

This file is the build plan for the app and for the API on my VPS that feeds it, in the same form as
`analysis/README.md`: numbered steps, each ending with a check that must pass before I start the next
one.

## What the app is (decisions it follows)
- **One main screen:** a MapKit map, muted, with my own lines, stations and trains drawn on it (D-010,
  D-018, D-037). Tapping a station opens a pull-up sheet with one card per line; picking a direction
  zooms the map to that line with its trains; tapping a train shows its next stops (D-062, revised
  2026-12-26: this replaces the straight strip).
- **Before a tap:** the map shows the trains the logger recorded at the same time and day of the week,
  labelled with the date they were recorded (D-021).
- **Live data only after a tap** (D-010). Train positions between stations are labelled as estimated.
- **The app talks only to my API**, never to TfL; the API does all the data work (D-038, D-039).
- **Location stays on the device** (D-006). **No accounts** (D-010).
- **Attribution:** "Powered by TfL Open Data" on screen; no roundel, TfL logos or Tube map design
  (D-018, L-01, R-05).
- **Versions:** `prot-01`, `prot-02`, then `0.5.0` for the tester build (D-009).
- **3D view:** a stretch goal, only once the 2D app is finished (D-010).

## How it is built
| Part | Language | What it does | Where it runs | How it is tested |
|---|---|---|---|---|
| **The API** | Java (D-039) | Calls TfL with my key and caches; parses the position text into a state and station (D-030); decides which two stations each train is between, its state and its time to the next station, never letting either go backwards; applies the lookup-table correction; serves logged replays (D-021) | My VPS, as its own service next to the logger, over HTTPS | JUnit on Fedora; `curl` against the running API |
| **WayloCore** | Swift, Foundation only | Reads the API's payload and works out where each train is along the track (see "How a train is placed on the map"); no SwiftUI or MapKit, so it builds on Linux | A second target in the app's package (`Sources/WayloCore/`, tests in `Tests/WayloCoreTests/`), chosen over a separate package on 2026-11-30 because it is simpler | On Fedora: plain `swift test` fails because it builds the app target, which imports SwiftUI; `swift build --target WayloCoreTests-test-runner` then `swift test --skip-build` builds and runs only the WayloCore tests (checked 2026-12-01, Swift 6.4.2) |
| **The app** | Swift and SwiftUI | Draws what WayloCore works out: map, stations, trains, sheet | iPhone 11, installed with xtool | By hand on the phone, against the check for each step |
| **Static network data** | JSON files | Station positions and the shape of each line, from TfL's route endpoint, bundled in the app because they do not change | Inside the app | Checked once by hand per line |

**Split of the work (decided 2026-12-10):** the API decides *where in the network* a train is (the
stretch `f` to `t`, its state, `a` and `r`); WayloCore decides *where on the screen* it is (the fraction
along the stretch, then a point on the track shape). Neither does the other's job.

**The API contract** is the set of JSON shapes the API sends and the app reads. It is written down in
step 2, before either side is built. prot-01 draws fake data that is already in exactly these shapes,
so in prot-02 the only thing that changes in the app is where the data comes from.

**[AI-expanded]** Keeping the logic on the server means it is written once, in a language I know, is
tested on Fedora in seconds instead of by installing on the phone (D-005), and can be fixed during the
survey without a new TestFlight build.

## API contract, v1 (decided 2026-12-01)
Every response is gzip-compressed (iOS unpacks it automatically). Keys are short in the payload and
mapped to full names in Swift with `CodingKeys`. A key with no value is left out rather than sent as
`null`.

**Shared rules**
- **Stations** are the last three letters of their NaPTAN ID (`940GZZLUOXC` is `OXC`). The server cuts
  the prefix only when it is exactly `940GZZLU`. Checked for clashes on the all-lines test data.
- **Lines** are numbers, in TfL's alphabetical order: 1 bakerloo, 2 central, 3 circle, 4 district,
  5 hammersmith-city, 6 jubilee, 7 metropolitan, 8 northern, 9 piccadilly, 10 victoria,
  11 waterloo-city. The same table lives in the API and in WayloCore, each with a test. URLs keep the
  names.
- **Times:** `ts` is TfL's timestamp for the data, sent once per response (ISO 8601, UTC, whole
  seconds, for example `2026-12-12T08:09:52Z`). Every other
  time is a whole number of seconds after `ts` (TfL's `timeToStation`), so it never goes stale: the
  arrival is `ts + a`.
- **Platforms** are numbers too. Each platform TfL reports gets a number, and the table of numbers to
  platform text (`{"11": "Southbound - Platform 4", ...}`) is made once by the server from TfL's data
  and served at `GET /v1/platforms`; the app downloads and keeps it, so the server and the app can never
  hold different tables. A number missing from the app's copy makes it download the table again.
- **Errors:** an HTTP status and `{"e": "<code>"}`, with codes `tfl_unavailable`, `unknown_line`,
  `unknown_station` and `no_replay`.

**Route 1: trains on a line.** `GET /v1/lines/victoria/trains`
```json
{"ts": "2026-12-08T08:30:42Z", "l": 10,
 "tr": [{"v": "210", "s": 1, "f": "WRR", "t": "OXC", "a": 58, "r": 90, "d": "BXN"}]}
```
`tr` trains; `v` vehicle, as text; `s` state as a number, the analysis ranking (D-030, D-031): 1
BETWEEN, 2 ARRIVING, 3 AT, 4 DEPARTED; `f` the station it
last left or is at, `t` the next station (the server fills both from the station order, even when TfL
only says "Approaching X"); `a` seconds after `ts` until it reaches `t`; `r` the usual run time from `f`
to `t`; `t` is left out at a terminus; `a` and `r` are left out when unknown; `d` destination (left
out when TfL gives none; a full ID if it is not a `940GZZLU` station); `k` the "Likely" time until `t` (seconds after
`ts`), left out until 0.5.0. The map has a toggle between TfL's time and the "Likely" time for placing
trains (decided 2026-12-01); TfL's time is the default until the correction exists.

**Added 2026-12-26 (D-063):** `nx`, the stops after `t`, in order, up to five, for the card of a tapped
train: `"nx": [{"t": "WRR", "a": 148}, {"t": "EUS", "a": 232}]`. `t` is the station, `a` TfL's time in
seconds after `ts`, and `k` the "Likely" time, left out until 0.5.0. Left out when TfL gives no later
stops.

**Where each state is drawn (decided 2026-12-01).** AT is drawn on `f`. The other states each own a
third of the stretch from `f` to `t`: DEPARTED 0 to 1/3, BETWEEN 1/3 to 2/3, ARRIVING 2/3 to 1. With
`a` and `r`, the fraction from the times is kept inside the state's third; without them, the train
is drawn in the middle of its third. Trains in depots or sidings, or at position `0`, are left out.

**The shared codes file.** The short keys (each one means the same thing wherever it appears), the
line numbers and the state numbers are written once in `map.json` at the top of the repository (the
"universal map"). WayloCore and the API each hold them in their own code (in Swift, `CodingKeys` for
the keys and enums with whole-number raw values for lines and states), and each side has a test that
reads `map.json` and fails if its table differs. The example payloads are also golden files:
WayloCore's tests decode every one and check that no field is lost, and the API's tests check that
what it sends has the same shape. Station codes come from the bundled static data and platform
numbers from `/v1/platforms`, so neither needs a copy.

**Route 2: arrivals at a station.** `GET /v1/stations/OXC/arrivals`
```json
{"ts": "2026-12-08T08:30:42Z", "st": "OXC",
 "ar": [{"v": "210", "l": 10, "p": 11, "d": "BXN", "a": 58, "k": 64,
         "n": "usually about 1 min late"}]}
```
`ar` arrivals; `p` the platform number (see Platforms); `a` TfL's time (seconds after `ts`); `k` the
"Likely" time from the correction (SQ3) and `n` its note, both left out until 0.5.0. The sheet shows
both times side by side.

**Route 3: replay (D-021).** `GET /v1/replay`
```json
{"ts": "2026-12-09T08:30:42Z", "ln": [{"l": 10, "tr": [ ...as route 1... ]}]}
```
The whole network in one response (about 500 trains, about 4.5 KB gzipped). Here `ts` is the moment
that was recorded, shown in the app as the recording date; positions are worked out as if `ts` were
now.

## How a train is placed on the map (draft, 2026-11-30)
**[AI-expanded]** Two separate problems: where along the track the train is, and how big it is drawn.

**Where it is.** The API sends times, not positions. For each train: the station it left, the station
it is heading to, when it is expected there (TfL's time, later the "Likely" time) and the usual run
time between the two. The app then works out the position itself, every frame:
1. **Distance along the line.** The track shape is a list of points; adding up the gaps between them
   gives each point, and each station, a distance from the start of the line (prefix sums), worked
   out once from the static data.
2. **Fraction of the way between the two stations,** from time: `1 - (seconds until arrival / usual
   run time)`, kept between 0 and 1. AT puts it on the station, DEPARTED just past it.
3. **From fraction to a point on the map:** the distance is `start station + fraction x (next station -
   start station)`; the gap of the track shape that holds that distance is found by binary search
   over the prefix sums, and the point is placed in a straight line within that gap. Over a few
   kilometres, flat coordinates are accurate enough for straight-line placement; WayloCore does that
   flattening itself (a short formula) rather than with MapKit's `MKMapPoint`, so it stays testable
   on Linux.
4. **Smooth movement:** because the app knows the expected arrival time, it moves the train
   continuously between refreshes instead of jumping every 10 to 30 s, and never moves it backwards
   (the same idea as D-031). The fraction is clamped to 0 to 1, so a train slower than the usual run
   time waits at the station it left, and a late one waits at the next station, instead of being
   drawn behind or beyond them.
5. **Catching up (idea, 2026-11-30, for later):** when fresh data shows a train is further along than
   it is drawn (for example after waiting at 0 because it was slower than usual), it is not snapped to
   the new spot: it moves faster than usual until it reaches it, then carries on at the normal rate.

**Rules for movement and refreshing (decided 2026-12-10).** The problem they solve: a train held at a
red signal in a tunnel stays "Between X and Y" while TfL's time to the next station stops falling or
goes up, so the fraction from the times goes down and the train would slide backwards.
- **R1, server: forward only between stations.** The stretch and state of a train never go backwards
  (the majority vote, D-031). The API also keeps the newest `ts` it has seen for each line and ignores
  any TfL reply older than that: in the main data about 34% of TfL's responses were older than one
  already seen (the "older" share, 0.33 to 0.34 on every line), and passing them on would move a third
  of refreshes backwards. The app also ignores a reply older than the last one it drew.
- **R2, app: forward only within a stretch.** For each train (`v` on line `l`), the drawn fraction is
  the larger of the last drawn one and the new one from the times; it resets only when `f` and `t`
  change. A held train therefore stops, as it really does. It can be drawn ahead of where it is while
  held, but never past the end of its state's third (a BETWEEN train stays below 2/3 until TfL says
  ARRIVING), so the error is at most a third of the stretch, and the train is marked as estimated.
- **R3, app: catching up.** When the fraction from the times is well ahead of the drawn one, the
  train moves at up to twice its normal rate until it reaches it (point 5 above), instead of jumping.
- **R4, app: refresh every 10 s, only while a sheet or line is open.** TfL's content changes on about
  1 in 3 of 10-second polls (the "new" share, 0.33 to 0.34), so new data appears about every 30 s;
  with the app asking every 10 s and the API caching for 10 s, it reaches the phone on average about
  10 s after TfL publishes it (about 30 s if both were 30 s). About 2 KB gzipped per request, 6 a
  minute: about 0.7 MB an hour with a sheet open.
- **R5, server: one TfL call per line per 10 s, shared by every phone.** The API keeps one cached
  copy per line; every phone asking within 10 s gets that copy, and station sheets are served from
  the same copy (TfL's line arrivals hold every station's predictions). The worst case is 11 lines x 6
  calls a minute = 66 a minute, about 13% of TfL's limit of 500 a minute, whatever the number of
  phones.
- **R6, no change: times.** The arrival is `ts + a` (contract v1), compared with the phone's clock,
  which iOS keeps synced to well under a second; this also allows for how old the data was when it
  arrived.

The usual run times come from my own inferred arrivals (on the development data, southbound medians
from 90 s, Warren Street to Oxford Circus, to 223 s, Seven Sisters to Finsbury Park). Each depends on
two brackets, so it is only as precise as the polling; 10-second polling in the main collection
(D-032) tightens it.

**How big it is drawn.** A train's real length (a Victoria line train is about 130 m) divided by the
map's metres per screen point gives its true size on screen; it is drawn at that size or a minimum
marker size, whichever is bigger. Zoomed in, it is to scale; zoomed out, it stays visible. It appears
to move slower when zoomed out with no extra work, because each screen point covers more metres.

**To check at step 7:** how detailed TfL's `lineStrings` are. If they are only straight lines from
station to station, trains will cut corners on curves; a more detailed track shape would then be a
later improvement (for example OpenStreetMap, which needs its own attribution).
**REVISED 2026-12-15:** they are only straight lines, so the app uses OpenStreetMap's track from the
start (D-060).

## Timeline
From my PDD Gantt chart (Appendix B), with the hours I planned. The pilot and the main collection
moved earlier after the PDD (D-020, D-027), which leaves the app's dates unchanged.

| Phase | Dates | Planned hours | Output |
|---|---|---|---|
| A. Setup, contract and toolchain | now to 6 Dec 2026 | 10 (Gantt: hello world and EAS test build) | Clean project, API contract, tester build route proven |
| B. prot-01: map and sheet with fake data | 7 Dec 2026 to 10 Jan 2027 | 32 | `prot-01` |
| C. prot-02: the API and live data | 11 Jan to 7 Feb 2027 | 30 | `prot-02` |
| D. 0.5.0: correction in the app, tester build | 8 Feb to 28 Feb 2027 | 20 | `0.5.0` on TestFlight |
| E. Survey running | 1 to 14 Mar 2027 | (survey hours are separate) | Fixes only |
| F. 3D view (stretch) | 1 to 21 Mar 2027 | 0 (only if time is left) | 3D view |
| Unit tests | alongside every phase | 14 | Test suite and results |

**Gates from outside the app:** the survey needs full ethics approval first (final ethics materials
due 21 Feb 2027), and the "Likely" time needs the lookup table from the main study (section D of
`analysis/README.md`). The API must never disturb the logger during the main collection (7 to 20
December). Christmas falls inside phase B.

## Mini steps and break points (added 2026-12-26)
The build plan below split into pieces small enough for one sitting. The numbers match its steps, and
the build plan keeps the full checks. **Break** marks a good place to stop: everything works, it is
committed, and nothing is half finished.

### Where the station sheet's data goes
```
arrivals-OXC.json ---> list of trains ---+
                                         +---> cards ---> the sheet
platforms.json ------> directions -------+
```
From 20 on, the two files are replaced by the API and everything to the right stays the same.

### Already done
| Step | What I have |
|---|---|
| 1 | A clean project, with WayloCore tested on Fedora |
| 2 | The API contract and `map.json` |
| 3 | A TestFlight build that installs on my iPhone |
| 4 | The Swift basics |
| 5 and 6 | A muted map centred on London |
| 7 | The network file: stations and real track for all 11 lines |
| 8 | All 11 lines drawn in their colours |
| 9 | 272 station dots that can be tapped and change size with the zoom |

### prot-01: the map and sheet with fake data (to 10 Jan 2027)
| Mini step | What I get | Status |
|---|---|---|
| **10. The sheet** | | |
| 10.1 | An empty sheet opens when a station is tapped | done |
| 10.2 | The fake arrivals are read, sorted and listed | done |
| 10.3 | Seconds become "3 min" (`arrivalText`) | done |
| 10.4 | The platform table is read, and a platform becomes a direction (`platformDirection`) | done |
| 10.5 | One line's trains split by direction (`splitDirections`) | done |
| 10.6 | All the trains split into one card per line (`lineCards`), with a test. **Break** | done |
| 10.7 | The phone loads the platform table, and the sheet shows plain cards: line, direction, times. **Break** | done |
| 10.8 | Destination names instead of codes, and line names | done |
| 10.9 | The final look: colours, border, "TfL says" and "Likely", scrolling. Step 10 done. **Break** | done |
| **11. Picking a direction** | | |
| 11.1 | WayloCore finds the three stops either side of a station on a line, with a test. **Break** | done |
| 11.2 | Tapping a direction is remembered, the sheet shows only that card, and a back button undoes it | done |
| 11.3 | The map moves to a station when it is tapped, and to its nearby stops when a direction is picked, above the sheet. **Break** | done |
| 11.4 | The chosen line stays bright, the others fade, and the seven stops have names | now |
| 11.5 | Stops on one line become small dots ringed in the line's colour, and interchanges keep the big circle (D-065), with a test | |
| 11.6 | Smooth on my iPhone. Step 11 done. **Break** | |
| **12. Trains on the map** | | |
| 12.1 | A fake file of trains on a line, read and tested | |
| 12.2 | WayloCore finds the point a given fraction of the way along a stretch of track, with a test. **Break** | |
| 12.3 | One train drawn in the right place | |
| 12.4 | Every train within three stops, pointing the right way, faded once past the station. **Break** | |
| 12.5 | Trains move between updates and never go backwards (R2, R3), with tests. **Break** | |
| 12.6 | Tapping a train shows its next stops (`nx`, D-063). Can wait if time is short. Step 12 done. **Break** | |
| **13. First launch** | | |
| 13.1 | "Powered by TfL Open Data" on the map | |
| 13.2 | The warning, shown once and remembered. Step 13 done. **Break** | |
| **14. All lines** | | |
| 14.1 | Decide what three stops either side means where a line splits, then build it. **Break** | |
| 14.2 | A Python script makes the side-by-side lines (D-061), checked on a plot. **Break** | |
| 14.3 | The app draws them for each zoom level, and trains follow them. Step 14 done. **Break** | |
| **15. prot-01** | | |
| 15.1 | The JSON files added to `project.yml`, and a TestFlight build | |
| 15.2 | My friend installs it, screen recording, tag `prot-01`. **Break** | |

**If time runs out before 10 January,** these wait, in this order: 14.2 and 14.3, then 12.6. The app
still works without them.

### prot-02: the API and live data (11 Jan to 7 Feb 2027)
| Mini step | What I get | Status |
|---|---|---|
| **16. API skeleton** | | |
| 16.1 | The two open choices settled: the domain, and how the Java server is built. **Break** | |
| 16.2 | A server on my laptop answers one address with a fixed arrivals file. **Break** | |
| 16.3 | The same server running on the VPS next to the logger, restarting by itself | |
| 16.4 | The domain and HTTPS, so `curl https://...` works from anywhere. Step 16 done. **Break** | |
| **17. Position text parser** | | |
| 17.1 | The simple texts ("At X", "Approaching X", "Left X", "Departed X") become a state and station, with tests | |
| 17.2 | "Between X and Y", "At Platform", depots and `0`. **Break** | |
| 17.3 | All 82 texts in `locations.csv` give the same answer as my Python. Step 17 done. **Break** | |
| **18. Live arrivals at a station** | | |
| 18.1 | The API calls TfL with my key and reads the reply | |
| 18.2 | The reply sent on in my contract shape: short keys, line numbers, station codes. **Break** | |
| 18.3 | The platform table, and its address `/v1/platforms`. **Break** | |
| 18.4 | One TfL call per 10 s, however many phones ask (R5) | |
| 18.5 | Replies older than the last one are ignored (R1). Step 18 done. **Break** | |
| **19. Live trains on a line** | | |
| 19.1 | TfL's predictions grouped into trains, with one position each by majority vote (D-031). **Break** | |
| 19.2 | Each train gets its last station, next station, time and usual run time. **Break** | |
| 19.3 | Each train's later stops (`nx`, D-063) | |
| 19.4 | Trains never go backwards, tested on saved replies in the wrong order (R1). Step 19 done. **Break** | |
| **20. The app on live data** | | |
| 20.1 | The app downloads one file from the API, and I learn `async`/`await`. **Break** | |
| 20.2 | The sheet shows live arrivals, the next two trains per direction. **Break** | |
| 20.3 | The platform table is downloaded and kept | |
| 20.4 | The map shows live trains. **Break** | |
| 20.5 | Checked against the countdown at a real platform. Step 20 done. **Break** | |
| **21. Refreshing** | | |
| 21.1 | The data refreshes every 10 s while the sheet is open (R4) | |
| 21.2 | It stops when the sheet closes or the app goes to the background. Step 21 done. **Break** | |
| **22. Replay** | | |
| 22.1 | The API finds the recorded reply closest to the same time and weekday | |
| 22.2 | Its address `/v1/replay` returns the whole network. **Break** | |
| 22.3 | The map shows those trains faded, with the recording date, before any tap. Step 22 done. **Break** | |
| **23. Errors and no signal** | | |
| 23.1 | The API sends its error codes | |
| 23.2 | The app shows a clear message in flight mode and with the API stopped | |
| 23.3 | Old data is never shown as live. Step 23 done. **Break** | |
| **24. prot-02** | | |
| 24.1 | TestFlight build and the tag `prot-02`. **Break** | |

### 0.5.0: the correction and the tester build (8 to 28 Feb 2027)
| Mini step | What I get | Status |
|---|---|---|
| **25. Correction on the server** | | |
| 25.1 | The correction table from the main study saved as a file the API can read | |
| 25.2 | The API adds the "Likely" time, with worked examples from the analysis as tests. Step 25 done. **Break** | |
| **26. "Likely" in the app** | | |
| 26.1 | The sheet shows real "Likely" times | |
| 26.2 | The map can switch between TfL's time and "Likely" for placing trains. Step 26 done. **Break** | |
| **27. About screen** | | |
| 27.1 | The text: what the app is, how "Likely" works, the data dates, the warning, location | |
| 27.2 | The screen, reachable in two taps. Step 27 done. **Break** | |
| **28. 0.5.0 on TestFlight** | | |
| 28.1 | The real app icon | |
| 28.2 | The "What to test" note, and the build sent to Beta App Review. **Break** | |
| 28.3 | Installed on a second person's iPhone before 1 March. Step 28 done. **Break** | |

### The survey and the 3D view (1 to 21 Mar 2027)
| Mini step | What I get | Status |
|---|---|---|
| **29. While the survey runs** | | |
| 29.1 | A daily check that the API is up | |
| 29.2 | Fixes only, each one logged with its version. Step 29 done on 14 March | |
| **30. 3D view (only if 1 to 29 are done)** | | |
| 30.1 | What it shows for one station, sketched and decided. **Break** | |
| 30.2 | One station in 3D. **Break** | |
| 30.3 | Opened from the sheet. Step 30 done. **Break** | |

## Build plan

### A. Setup, contract and toolchain (now to 6 Dec 2026)
1. **Clean project.** `practice.swift` moved out of `Sources/` (loose top-level code does not build
   next to `@main`); the app's display name and icon set. A WayloCore target (`Sources/WayloCore/`)
   and its test target (`Tests/WayloCoreTests/`) in the app's `Package.swift`, with one function and
   its tests, used by the app.
   *Check:* the app builds with xtool and opens on my iPhone 11; the app calls the WayloCore function
   and shows its result; I find out whether the WayloCore tests can run on Fedora (see the table
   above).
   *Progress (2026-12-01):* `practice.swift` moved to `practice/`; WayloCore's first function,
   `fraction` (step 2 of placing a train), with 7 tests (normal, both ends, slower than usual, late,
   no average time, NaN), all passing on Fedora. `ContentView` shows the result and `Info.plist`
   (via `infoPath` in `xtool.yml`) sets the name to "Waylo"; `xtool dev` builds with no errors.
   Checked on my iPhone 11 on 2026-12-01: the number shows on screen and "Waylo" is under the icon.
   Step 1 DONE.
2. **API contract.** Written in this folder as example JSON, one file per route: the trains on a line
   (each with its state, station or pair of stations, direction and whether the position is
   estimated), the arrivals at a station (TfL's time, later the "Likely" time and a short note), and a
   replay (the same as the line's trains, plus the date it was recorded).
   *Check:* every field the screens in `docs/design/wireframes.md` need is in a file, with nothing
   the app would have to work out itself.
   *Progress (2026-12-01):* contract v1 decided (see "API contract, v1" above). The four example
   files (in `waylo/example-payloads/`) and `map.json` at the top of the repository were filled in
   with fake data by Claude Code at my request (see `docs/ai-use-log.md`). Screen check (2026-12-01):
   every value on wireframes A to C has a source. Station and destination names come from the bundled
   static data (code to name), "TfL says" from `a`, "Likely" from `k`, "usually ~1 min late" from
   `n`, the direction heading from the platform text, freshness and the replay date from `ts`, and
   errors from `e`. Still to add later: each line's display name ("Hammersmith & City", not
   `hammersmith-city`) and colour, which go into `map.json` next to the line numbers. Step 2 DONE.
3. **Tester build route (D-015).** This was due on 29 Nov in the Gantt chart (done 10 Dec). A
   build of this project reaches TestFlight through EAS. D-015 already notes that EAS does not say it
   supports a project with no Xcode project, so this is the first thing to prove.
   *Check:* the build installs from TestFlight on my iPhone. If it cannot be done, I record the
   fallback as a decision before phase B ends (for example a macOS build in CI), because the survey
   depends on it.
   *Findings (2026-12-01, research from EAS's docs and xtool's repository):* EAS's normal iOS build
   expects an Xcode project, which this project does not have, and nothing in its docs confirms it can
   sign and submit a build made by custom steps. xtool's own TestFlight support exists only in open,
   unmerged pull requests (#326 distribution signing, #327 `xtool upload`). The standard route, planned
   for later: a GitHub Actions macOS runner that generates an Xcode project from a small XcodeGen file,
   archives and exports with Apple's tools, and uploads with an App Store Connect API key, with the
   distribution certificate and provisioning profile for `uk.co.waylo.app` kept as GitHub secrets
   (to check: macOS runners are free for public repositories). `xtool dev` stays the way I install on
   my own phone. If the first build reaches TestFlight, D-015 is revised.
   *Progress (2026-12-10):* built the route above, with EAS used only to make the signing files
   (`eas credentials`; certificate and profile valid until 10 December 2027, kept in the git-ignored
   `waylo/signing/` and as eight GitHub secrets). The workflow, `waylo/project.yml`,
   `waylo/ExportOptions.plist` and the icon's asset files were written by Claude Code at my request;
   the icon is a plain placeholder. The first run built, signed and uploaded build 0.1.0 (1) in
   2 min 25 s with no errors, and it installed from TestFlight on my iPhone 11 and showed the
   `fraction` number. D-015 is revised. Before the next build: pick Xcode 27 on the runner (Apple
   requires the iOS 27 SDK from April 2027) and move `actions/checkout` to v5. Step 3 DONE.
   *Update (2026-12-14):* both done. The workflow now runs on GitHub's separate `xcode-27` runner
   (`macos-latest` only has Xcode 26), with Xcode 27.1 and the iOS 27.1 SDK, the same SDK xtool uses on
   my laptop, so local and TestFlight builds match; a first step prints the versions. Build 0.1.0 (3)
   uploaded with no errors and no SDK warning. The edit was made by Claude Code at my request.
4. **Swift basics, outside `Sources/`.** Structs, optionals, arrays and dictionaries, `Codable`,
   `async`/`await`, and SwiftUI state (`@State`, `@Observable`).
   *Check:* I can decode one of my contract files from step 2 into structs and print it.
   *Time box (decided 2026-12-10):* about 3 to 4 hours; stop when the decode works, because step 7
   uses the same skills on TfL's route data. Swift 6 is strict about concurrency, so `async`/`await`
   and `@Observable` give errors that Swift 5 tutorials do not mention.
   *Progress (2026-12-10):* `practice/main.swift` decodes `example-payloads/line-trains.json` into
   `LineTrains` and `Train` structs (short keys mapped with `CodingKeys`, the four keys the contract
   may leave out as optionals, the state as an `Int` enum, `ts` as a `Date`), prints each train's
   fraction with WayloCore's own `fraction`, and counts trains per state in a `[TrainState: Int]`
   dictionary (2 BETWEEN, 1 ARRIVING, 2 AT, 1 DEPARTED, as in the file). Two things learnt: a loose
   script cannot `import WayloCore`, because only targets inside the package can find the module, so
   the script is compiled together with `Placement.swift` (`swiftc -swift-version 6
   Sources/WayloCore/Placement.swift practice/main.swift -o /tmp/decode`, which needs the file to be
   called `main.swift`); and `swift file.swift` runs in Swift 5 mode unless given `-swift-version 6`.
   `async`/`await` and SwiftUI state are left for steps 10, 20 and 21, where they are first needed.
   Step 4 DONE.
   *Swift concepts still to learn (2026-12-10), each before the step that first needs it:* protocols
   (`View`, `Identifiable`, `Hashable`), structs against classes and closures (step 5); SwiftUI state,
   `@State`, `@Binding`, `@Observable` (steps 9 and 10); `guard let` (step 7); `public` access and a
   `public init` when the structs move into WayloCore, and extensions (step 12); `do`/`try`/`catch`
   (steps 20 and 23); `async`/`await`, `Task` and `@MainActor` under Swift 6 (steps 20 and 21); enums
   with associated values and `switch` (step 23).
   *Progress (2026-12-14):* protocols (`practice/protocols.swift`) and structs against classes
   (`practice/values.swift`) learnt. **How the screens use closures (decided 2026-12-14):** all real
   logic goes in named functions (testable, and in WayloCore where it is not about the screen);
   closures are only one-line glue that SwiftUI needs, calling those functions, for example
   `Button("Close") { closeSheet() }` or `ForEach(stations) { station in ... .onTapGesture {
   select(station) } }`. SwiftUI's own content blocks (`VStack { }`, `Map { }`) are closures by syntax
   and are written as they are. No `$0`, `reduce` or functions of my own that take closures unless a
   step needs them.
   *Note for step 12:* the practice structs use my own names for three keys; the WayloCore structs
   must use the full names in `map.json` (`ts` is `tflTimestamp`, `r` is `runSeconds`, `k` is
   `likelySecondsToArrival`), because WayloCore's test compares its table with that file.

### B. prot-01: map and sheet with fake data (7 Dec 2026 to 10 Jan 2027)
The Victoria line first, as in the pilot, then the other lines.
**Priority (decided 2026-12-10):** the stopwatch day (before 21 December), the final analysis run
(after 22 December) and Christmas all fall in this phase: 32 hours from 10 December to 10 January is
about 7.2 hours a week. Step 12 (trains on the map) is the must-have; step 14 (all lines) may slip
into the first week of phase C.

5. **Map on screen.** A `Map` centred on London.
   *Check:* on the phone, I can pan and zoom.
   *Progress (2026-12-14):* `ContentView` shows `Map(initialPosition: .region(...))` on a 30 km square
   around Charing Cross (51.5073, -0.1276), built with an `init()` because `startRegion` is made from
   `london`; `import WayloCore` and the `fraction` text removed until step 12. Builds with `xtool dev`.
   Checked on my iPhone 11 (2026-12-14, TestFlight build): opens on London, pans and zooms. Step 5 DONE.
6. **Muted map style.** `.mapStyle(...)` with Apple's points of interest and transit lines hidden or
   faint.
   *Check:* no shops or Apple transit lines competing with mine.
   *Progress (2026-12-15):* `.mapStyle(.standard(...))` with a flat, muted map, no points of interest
   and no traffic. Installed with `xtool dev` and checked on my iPhone. `xtool` now logs in with my App
   Store Connect API key (the paid team): the free team's profile had expired after 7 days. Step 6 DONE.
7. **Static network data.** TfL's route endpoint (`/Line/{line}/Route/Sequence/{direction}`) saved
   once as JSON into the app's resources: stations in order with lat/lon, and `lineStrings` (the shape
   of the track). It is public data, so no API key goes into the app.
   *Check:* the app reads the Victoria line as 16 stations, Walthamstow Central first. **The order of
   each coordinate is checked by hand**: `lineStrings` points are probably longitude first, while
   MapKit wants latitude first.
   *Findings (2026-12-15, checked by Claude Code on the files in `data/sequences/`):* `lineStrings`
   points are longitude first, as expected, and the field is text holding JSON, so it needs decoding
   twice. On all 11 lines, in both directions, every point is a station position: TfL's shape is
   straight lines from station to station, with no curves.
   **REVISED 2026-12-15 (D-060):** the track comes from OpenStreetMap instead, so trains follow the
   real tunnels. `analysis/track_curves.py` cuts it into one curve per stretch and direction and saves
   all 11 lines, with their stations, in one file, `waylo/Resources/network.json`. `l`, `f` and `t`
   mean the same as in `map.json`; everything else has its full name (`code`, `name`, `points`),
   because `n` and `p` already mean note and platform there. Points are latitude first. The check
   stays the same (Victoria: 16 stations, Walthamstow Central first).
   *Progress (2026-12-18):* `TubeNetwork.swift` decodes the file (4 new WayloCore tests, 11 in total),
   `xtool.yml` copies it into the app, and `loadTubeNetwork()` returns `nil` if it is missing or broken,
   so the screen can show an error instead of an empty map. Checked on my iPhone: "16 stations",
   Walthamstow Central first. The map also has limits now (`MapCameraBounds`): the centre stays inside
   the box around the network, and the zoom stops at both ends. `project.yml` still needs the file
   before the next TestFlight build. Step 7 DONE.
8. **The line on the map.** `MapPolyline` through the track shape.
   *Check:* one line from Walthamstow to Brixton, on the real route, not in the sea; "© OpenStreetMap"
   shows in a corner of the map and opens openstreetmap.org/copyright (L-25).
   *Progress (2026-12-19):* all 11 lines are drawn, not only the Victoria, in TfL's colours. The track
   points are converted once, when the screen is created, so moving the map does not repeat the work;
   it is smooth on my iPhone. The colours are in `PaintLines.swift`, not in `map.json` as step 2
   planned, because only the app uses them. The "© OpenStreetMap" link is in the bottom left, just
   above Apple's "Legal" link, and a message shows if there are no lines to draw. Lines that share track
   still cover each other, which is fixed in step 14 (D-061). Step 8 DONE.
9. **Stations.** A dot at each station with `Annotation`, and tapping one selects it.
   *Check:* 16 dots; tapping each one selects the right station.
   *Progress (2026-12-25):* one dot per station on all 11 lines, so 272 dots and not the 16 in the
   check: `network.json` has 384 entries because a station is listed once per line, and
   `uniqueStations` joins the ones with the same code at their average position. Tapping a dot shows
   its name at the top of the screen for now. Dots and their tap areas change size over 10 zoom levels
   (`ZoomLevel.swift`), and at the furthest level tapping is off. The first version was very laggy,
   because every change of level ran the whole map again; the level now lives in its own object
   (`ZoomState`) that only the dots read, and it is smooth on my iPhone. The side-by-side lines in
   step 14 can use the same levels, 10 instead of the "about 5" planned. Step 9 DONE.
10. **The pull-up sheet.** It opens when a station is selected and shows a fake station-arrivals
    file from the contract, in the layout of wireframe C ("TfL says" and "Likely" columns), using
    `presentationDetents`.
    *Check:* opens, drags between heights, closes, and shows the selected station's fake arrivals.
    *Progress (2026-12-26):* the sheet opens at two heights and lists the fake arrivals for Oxford
    Circus and King's Cross, soonest first; every other station says there are none.
    **REVISED 2026-12-26 (D-062):** the layout is the hi-fi design in `docs/design/wireframes.md`: one
    card per line in its colour, split by direction, with the next two trains each. The directions
    come from a fake platform table in the shape of `/v1/platforms`.
    *Check:* Oxford Circus has three cards, each with its directions and both columns.
    *Progress (2026-12-30):* done. Each line has its own card in its colour, with every train's
    destination, TfL's time and the "Likely" time, and the sheet scrolls. The map stays usable while
    the sheet is at half height, which steps 11 and 12 need. The app is always in light mode (D-064).
    The cards show every train for now; the limit of two per direction comes with live data (step
    20.2), because the fake files never have more than two. Step 10 DONE.
11. **Picking a direction.** **REVISED 2026-12-26 (D-062):** this replaces the line strip. Tapping a
    direction zooms the map to three stops either side of the station, keeps the whole line bright,
    fades the others and names those stops; a back button returns to all the cards.
    *Check:* each direction at Oxford Circus shows the right seven stops above the sheet, the line
    carries on past them, and it stays smooth on my iPhone.
12. **Trains on the map.** A fake line file drawn on the map, each train placed on the track shape
    between its stations by its state (AT on a station, the other three in their own third), marked as
    estimated. **Added 2026-12-26 (D-062):** only trains within three stops of the station are drawn.
    Done last: tapping a train shows its next stops with both times (`nx`, D-063).
    *Check:* each fake train sits on the line between the right two stations, and rules R2 and R3
   hold: a fake train whose time to the next station goes up stops instead of moving back (WayloCore
   tests on Fedora).
13. **First-launch warning and attribution.** Wireframe A ("Research prototype. Times may be
    wrong..."), shown once and remembered; "Powered by TfL Open Data" always visible (R-05).
    *Check:* the warning shows on first launch only; attribution is on the map.
14. **All lines.** Static data for every line that the main study covers (D-011). Lines with
    branches (Northern, District, Central, Metropolitan) and the Circle line have more than one
    route; what "three stops either side" shows where a line branches is decided here (D-062).
    *Check:* every line draws on the map in the right place; picking a direction works at a station
    next to a branch.
    **Added 2026-12-19 (D-061):** lines that share track are drawn side by side. A Python script makes
    the shifted lines once, for about 5 zoom levels, in their own file in `waylo/Resources/`, separate
    from `network.json`; the app switches between them as the zoom changes and uses `network.json` for
    everything else. Done after step 12, because trains on a shared stretch must follow the shifted
    line too.
    *Check:* at each zoom level every line on a shared stretch can be seen, and a fake train on one
    sits on its own line.
15. **prot-01 done.** Tagged `prot-01`, with a short screen recording for the demo video.
    **External tester early (decided 2026-12-10):** `prot-01` also goes to one friend as an external
    TestFlight tester, so Apple's first Beta App Review happens in January and not the week before the
    survey.
    *Check:* the friend's iPhone installs `prot-01` from TestFlight.

### C. prot-02: the API and live data (11 Jan to 7 Feb 2027)
16. **API skeleton.** A Java service on the VPS, separate from the logger (D-039), behind my domain
    with HTTPS, with one route that returns a fixed contract file.
    *Check:* `curl https://...` returns the file; the logger keeps running untouched.
17. **Position text parser in Java.** "At X", "At Platform", "Approaching X", "Between X and Y",
    "Left X", "Departed X", depots and `0`, turned into the four states (D-030), by the same rules as
    the analysis.
    *Check:* JUnit tests over all 82 position texts in `analysis/output/locations.csv` give the same
    state and station as the Python pipeline.
18. **Live station arrivals route.** Calls TfL with my key on the server, caches for a few seconds,
    returns the contract shape.
    *Check:* matches TfL's own response for the same moment; my key appears nowhere in the response;
   two requests within 10 s cause one TfL call (R5, API log); a TfL reply older than the cached one is
   ignored (R1).
19. **Live line route.** The trains on a line, one position per train by majority vote (D-031), in
    the contract shape.
    *Check:* trains never jump backwards along the line between refreshes (R1, D-031), shown by JUnit
   tests on saved TfL responses, including ones that arrive out of order.
20. **The app on live data.** The fake files replaced by calls to the API with `URLSession` and
    `async`/`await`. Nothing else in the app changes, because the shapes are the same.
    *Check:* the sheet matches the platform countdown at a real station (a quick check while out
    timing trains is enough).
21. **Refreshing.** While the sheet is open the data refreshes on a timer; it stops when the sheet
    closes or the app goes to the background.
    *Check:* one request every 10 s while open (R4) and none while the sheet is closed (API log).
22. **Replay route (D-021).** The logged response closest to the same time and day of the week, read
    from the logger's database read-only, in the line shape plus the recorded date; the map shows
    those trains faded before any tap.
    *Check:* at a known time, the replayed trains match what the logger stored.
23. **Errors and no signal.** Underground there is often no signal, and the API or TfL can be down
    (R-03). The app says so plainly and never shows old or replayed data as live.
    *Check:* in flight mode, and with the API stopped, each screen shows a clear message.
24. **prot-02 done.** Tagged `prot-02`.

### D. 0.5.0: correction in the app, tester build (8 Feb to 28 Feb 2027)
25. **Correction on the server.** The lookup table built in the main study (SQ3) copied to the VPS;
    the arrivals route adds the "Likely" time and a plain note such as "usually about 1 min late".
    *Check:* JUnit tests with worked examples from the analysis give the same corrections.
26. **"Likely" in the sheet.** The app shows the new fields (D-062).
    *Check:* the worked examples appear correctly on the phone.
27. **About screen.** What the app is, how "Likely" is worked out, the data dates, the research
    prototype warning, attribution, and that location never leaves the phone (D-006).
    *Check:* everything a survey participant needs to know is reachable in two taps.
28. **0.5.0 on TestFlight.** Built by the route proven in step 3, with Beta App Review allowed for.
    Before it (added 2026-12-10): the real app icon in place of the placeholder; a "What to test" note
    for testers. (Xcode 27 on the runner and `actions/checkout` v5 were done on 2026-12-14, step 3.)
    *Check:* installs on a second person's iPhone before 1 March.

### E. While the survey runs (1 to 14 Mar 2027)
29. **Feature freeze.** App fixes only, each as a new TestFlight build with a version number; server
    fixes go straight to the API. The API is checked for downtime every day, because testers depend
    on it (D-021).
    *Check:* every change is logged with its version.

### F. 3D view (stretch, 1 to 21 Mar 2027)
30. **Schematic 3D view** of a station's lines from the sheet (wireframe D), only if steps 1 to 29
    are done. Not real depth (D-010).

## Unit tests (alongside every phase)
The logic lives in the API, so most tests are JUnit tests run on Fedora: the position text parser
(step 17), the majority vote and the forward-only rules R1 and R5 (steps 18 and 19), picking the replay (step 22) and the
correction (step 25), with saved real TfL responses as fixtures. On the app side, WayloCore's placement
(the fraction, R2 and R3, and the point on the track) is tested on Fedora; each screen's check is
done by hand on the phone and recorded. Results go in the report's testing section.

## Open decisions
| Question | Options | My pick so far | Decide by |
|---|---|---|---|
| Three stops either side where a line branches (D-062) | Show every branch, or only the one the next train takes | Decide on the Northern line | step 14 |
| Which lines appear at all | Every line in the main study, or only those where arrivals could be inferred (D-011) | Follows the main study | step 14 |
| Domain name for the API | Any cheap domain pointed at the VPS | | step 16 |
| How the API is built in Java | The JDK's built-in HTTP server, or a small framework | | step 16 |
