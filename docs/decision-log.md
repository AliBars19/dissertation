# Decision log

Every project decision, with its reasoning. IDs are permanent. A changed decision is not
edited away: it gets a new entry and the old one is marked `SUPERSEDED by D-NNN`.

Status values: `DECIDED`, `PROPOSED` (awaiting my decision or my consultant), `SUPERSEDED`.

> Provenance: D-001 to D-007 were my decisions, made before or at the start of the 2026-10-13
> session. An AI assistant drafted the write-up from my brief (see `docs/ai-use-log.md`).
> Lines marked **[AI-expanded]** are reasoning the AI added beyond what I stated, to be
> confirmed, rewritten or deleted.

---

## D-001: Data sources: TfL Unified API for predictions, TrackerNet for positions
- **Date:** 2026-10-13 · **Status:** SUPERSEDED by D-014 · **Decided by:** me
- **Context:** The study evaluates TfL's live Tube arrival predictions, so it needs (a) the
  predictions themselves and (b) an independent idea of when trains actually arrived. No
  official open source of actual Tube arrival times exists.
- **Decision:** Use the TfL Unified API (`/Line/{id}/Arrivals`) as the source of the
  predictions being evaluated. Use TrackerNet (`PredictionDetailed`, via
  `api.tfl.gov.uk/TrackerNet`, API key required) for train position descriptions ("At X",
  "Between X and Y") from which actual arrival times are inferred.
- **Reasoning:** The Unified API is what passengers and third-party apps see, so it is the
  thing worth evaluating. TrackerNet exposes per-train location text that the Unified API
  does not, which is the only open signal close to "the train is at the platform now".
- **Alternatives considered:** Using the Unified API alone and treating the last prediction
  as the actual (rejected, see D-002). Hand-timing everything (does not scale).
- **Consequences:** Two feeds must be joined per train (see risk R-01). Depends on a legacy
  feed (R-02). Needs an API key stored outside the repo.

## D-002: Ground-truth inference is a methods contribution; avoid circularity
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Context:** Without official actuals, any accuracy number depends on how "actual arrival"
  is defined. Prior work (Chan 2016, TfL buses) used "last prediction = actual", which is
  unvalidated and circular: it measures predictions against predictions.
- **Update 2026-11-05:** Darwin is dropped; the hand-timed stopwatch sample is the only validation (D-016).
- **Update 2026-11-02:** The positions now come from the Unified API's `currentLocation` field, not
  TrackerNet (D-014). The rule against using TfL's last prediction stands.
- **Decision:** Infer actual arrival times from TrackerNet position changes, never from TfL's
  own last prediction. Validate the inference against (a) a small hand-timed stopwatch sample
  and (b) Darwin (National Rail actuals) at stations where Tube and National Rail services
  share track or stations.
- **Reasoning:** Using an independent signal breaks the circularity. Validation gives the
  method a measured error bar, which turns it into a contribution in its own right rather
  than an unstated assumption.
- **Alternatives considered:** Last-prediction-as-actual (rejected: circular). Pure
  hand-timing (rejected as the main method: too few observations, but kept as validation).
- **Consequences:** Ground-truth precision is limited by poll interval (R-04). The
  stopwatch sample needs a written protocol. Darwin access needs its own registration.
  **[AI-expanded]** The Darwin check only works on lines with shared running (this affects
  pilot line choice, see `docs/pilot/`).

## D-003: No correction or ML model
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Context:** A natural extension is a model that "corrects" TfL's predictions.
- **Decision:** No correction or ML model. The project is a measurement study plus the app.
  The app may show findings-based context such as "3 min (usually ~1 min late)", driven by
  lookup tables built from the study's results.
- **Reasoning:** A model adds complexity that the research question does not need, and its
  evaluation would compete for time with the data collection that the study depends on.
- **Update 2026-11-02:** Still no model, but the lookup tables are now tested, not only displayed:
  SQ3 and H1 test whether they reduce TfL's prediction error (D-013).
- **Alternatives considered:** Regression or ML correction model (rejected: scope).
- **Consequences:** The analysis is descriptive statistics over the logged data. The app's
  "usually late" hints are simple aggregates by (line, horizon, time of day, ...).

## D-004: No human participants in the core evaluation; low-risk ethics route
- **Date:** 2026-10-13 · **Status:** PROPOSED (confirm with my consultant) · **Decided by:** me
- **Context:** City requires ethics review proportional to risk.
- **Decision:** The core evaluation uses benchmarks and logged data only, no participants, so
  the low-risk ethics route should apply.
- **Reasoning:** No personal data is collected; the feeds are public operational data.
- **Update 2026-11-02:** I now plan a commuter survey (SQ4 in `docs/research-question.md`), so "no
  human participants" no longer holds for the whole project. This stays open until my consultant
  answers F1 in `docs/consultant-questions.md`.
- **Open points:** Confirm with my consultant. **[AI-expanded]** Ask specifically whether (a) any
  later app usability test with other people, and (b) me hand-timing trains on platforms,
  change the route.

## D-005: Native Swift/SwiftUI on Fedora with xtool
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Context:** Dev machine is Fedora Linux; no Mac; test device is an iPhone 11 (see update).
- **Decision:** Build a native Swift/SwiftUI app with xtool
  (github.com/xtool-org/xtool). No simulator, no hot reload; rebuild and install over USB.
- **Reasoning:** Native SwiftUI suits a map-heavy live app, and xtool is a way to build and
  sign iOS apps without a Mac.
- **Consequences:** Slow edit-build-install loop, so UI work benefits from paper wireframes
  first. Early "hello world on my iPhone" spike de-risks the toolchain. **[AI-expanded]**
  Free Apple developer accounts limit how long an installed build stays valid; check what
  xtool needs for signing.
- **Update 2026-11-05:** The test device is an iPhone 11 on iOS 27.2, not an iPhone 15. A
  hello-world app built with xtool runs on it.

## D-006: Location stays on the device
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Decision:** User location is used only on the device and is never sent to any server.
- **Reasoning:** Privacy by design, and it keeps the project outside personal-data handling,
  which supports D-004.

## D-007: No AI in coding; AI only for early thinking stages
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Decision:** All code (app, logger, analysis, tests) is written by me, by hand. AI
  assistants are used only for the early thought-process stages (research-question
  refinement, planning, decisions, risk analysis, documentation tidy-up). The AI does
  nothing in the repo unless I ask for it, and there is no AI configuration file in the
  repo (no `CLAUDE.md`). Every AI contribution is logged in `docs/ai-use-log.md`.
- **Reasoning:** I want to understand and own every line, and the implementation is part
  of what is assessed.
- **Consequences:** **[AI-expanded]** Check City's current generative-AI policy for
  dissertations and whether a declaration of AI use is required; the AI-use log is the
  evidence for it.

## D-008: Logger written in Java (on Linux)
- **Date:** 2026-10-27 · **Status:** DECIDED · **Decided by:** me
- **Context:** I had said the project is done by hand fully in Swift, but the logger runs on
  Linux, not the phone, so the language is a separate choice from the app's (D-005).
- **Decision:** The data logger is a Java command-line program running on my Linux machine.
  The app stays Swift/SwiftUI. All code is still written by me, by hand (D-007).
- **Reasoning:** I know Java and find it easier to understand than the alternatives, and the
  logger has to run reliably unattended for weeks.
- **Alternatives considered:** Swift on Linux (would share model types with the app), Python.
  Typescript and C++ I judged to have no advantage for this job.
- **Consequences:** **[AI-expanded]** Models for the TfL JSON are written twice, once in Java and
  once in Swift. Parsing JSON in Java needs a library or hand-written parsing; any library is
  reused software that goes in `docs/licences.md` (L-08) and Appendix B. A JDK 17 is already on my
  PATH.
- **Update 2026-11-06:** The logger runs on my OVHcloud VPS, not my Linux laptop (D-019).

## D-009: Version numbering: `prot-NN` for prototypes, semantic versions after
- **Date:** 2026-10-13 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Prototypes are numbered `prot-01`, `prot-02`, `prot-03`, ... Once the project
  moves from prototype to the actual app, releases use semantic versions (`MAJOR.MINOR.PATCH`)
  starting at `0.5.0`.
- **Update 2026-11-02:** `prot-NN` applies to the app itself, starting once it is built. The logger
  and the wireframes each have their own separate version sequence (names not chosen yet).

## D-010: App concept: flat 2D map with a pull-up sheet; 2D before 3D; no accounts
- **Date:** 2026-11-02 · **Status:** DECIDED · **Decided by:** me
- **Context:** I think existing apps such as TfL Go do not feel live, and do not let you see the
  trains moving between stations. Sketches are in `docs/design/wireframes.md`.
- **Decision:** One main screen, a flat 2D map. Live data is requested only when I tap a line or a
  station, which opens a pull-up sheet with live arrivals and a 3D view. No account system for now.
  The 2D map and sheet get built and working before any 3D work starts.
- **Open points:** What the map shows before a tap. I want to use logged data matching the device's
  time; see D-012.
- **Consequences:** **[AI-expanded]** Train positions between stations are estimates, because
  the feed reports "between X and Y", so the UI labels them as estimated. The 3D view can only
  be schematic unless an open source of tunnel depth turns up.

## D-011: Whole-network coverage decided after the logger results
- **Date:** 2026-11-02 · **Status:** PROPOSED (awaiting logger results) · **Decided by:** me
- **Decision:** I lean towards covering the whole TfL map, but I make the final decision once I
  have results from the logger.
- **Alternative:** **[AI-expanded]** Draw the whole network, but show live trains and corrected
  times only on lines that pass the pilot's go / no-go, because the train join may be poor on some
  lines (R-01).

## D-012: Bundled data or a server, and the storage format, decided after measuring
- **Date:** 2026-11-02 · **Status:** DECIDED 2026-11-06 (served, see D-021) · **Decided by:** me
- **Context:** The app needs data derived from the logger. Bundling it avoids a server, but I am
  concerned about the size of 7 days of data. A server adds uptime and database fetches.
- **Decision:** I decide between bundling and a server, and between JSON, SQLite or another format,
  once I have a feel for how big the data is and how it has to be stored.
- **Alternatives:** Static files bundled in the app; a hosted server with a database.
- **Update 2026-11-02:** The app looks up one row by station, so SQLite is my preferred format. I
  will decide on bundling when the time comes, but probably will not bundle everything into the
  app.
- **Update 2026-11-06:** Decided: the data is served, not bundled. The app asks a small API on my
  VPS for the logged snapshot matching the current time and day (D-021).

## D-013: Research question v1: measure, then correct
- **Date:** 2026-11-02 · **Status:** DECIDED · **Decided by:** me
- **Decision:** v1 is in `docs/research-question.md`: measure how accurate and stable TfL's
  predictions are, then test whether a lookup-table correction reduces their error. Stability is
  measured and reported, but only accuracy is tested (H1). The survey is a fourth sub-question.
- **Reasoning:** I want to try to beat TfL, not only measure it, and "better" for me means more
  accurate and more stable. **[AI-expanded]** A lookup table can shift a time by a typical lateness
  but is not designed to stop predictions jumping around, so a stability hypothesis would need
  smoothing, which goes beyond lookup tables. The question can still be answered if the correction
  fails, and stability needs no ground truth, so it survives if the position data proves unusable.
- **Alternatives considered:** Predicting arrival times directly (reads as building a predictor,
  against D-003); correction as the only headline question; testing stability too; dropping
  stability; the survey as an objective rather than a sub-question.

## D-014: Drop TrackerNet; use only the Unified API
- **Date:** 2026-11-02 · **Status:** DECIDED · **Decided by:** me
- **Context:** I had planned to use TrackerNet for train positions (D-001). A one-off request on
  2026-11-02 to `/Line/victoria/Arrivals` returned a `currentLocation` field on all 224 records, for
  example "At Seven Sisters" and "Between Tottenham Hale and Seven Sisters".
- **Decision:** The project does not use TrackerNet. The Unified API supplies both the predictions
  and the position text used to infer actual arrivals.
- **Reasoning:** TrackerNet is an older system, so I am not going to bother with it.
  **[AI-expanded]** Predictions and positions now arrive in the same record, so there are no two
  feeds to join, and the legacy-feed risk (R-02) goes away.
- **Alternatives considered:** Keeping TrackerNet as the position source; testing both feeds and
  comparing them first.
- **Consequences:** **[AI-expanded]** I give up any extra TrackerNet fields, such as train and trip
  numbers, without having compared them. I checked `currentLocation` on one line at one moment only,
  so the pilot has to confirm it works on my chosen lines. All data now depends on one feed. Positions
  and predictions come from the same TfL source, so only the stopwatch sample is an
  independent check (Darwin was later dropped, D-016).

## D-015: Testers get the app through TestFlight, built in the cloud with EAS
- **Date:** 2026-11-02 · **Status:** DECIDED · **Decided by:** me
- **Context:** I have no Mac (D-005), and survey participants need the app on their own iPhones
  (SQ4).
- **Decision:** I use EAS to build the app in the cloud and get it onto TestFlight for testers. To
  test on my own phone I keep using xtool.
- **Consequences:** **[AI-expanded]** Needs a paid Apple Developer Program membership and an Expo
  account. Expo's docs say EAS is "designed to work for any native project", but they do not mention
  Swift Package Manager or projects with no Xcode project, which is how xtool builds, so an early
  test build has to confirm this. External testers may need Beta App Review on the first build, and
  builds expire after 90 days.
- **REVISED 2026-12-10 (after the first build reached TestFlight):** EAS no longer builds the app.
  A GitHub Actions macOS runner does (`.github/workflows/testflight.yml`, started by hand with "Run
  workflow"): XcodeGen makes an Xcode project from `waylo/project.yml`, then Apple's tools archive,
  export and upload it with an App Store Connect API key (App Manager role). EAS is used only to make
  and store the signing files: `eas credentials` created the Apple Distribution certificate and the
  App Store provisioning profile for `uk.co.waylo.app` (both valid until 10 December 2027), which I
  downloaded into `waylo/signing/` (git-ignored) and saved as GitHub secrets. Build 0.1.0 (1) uploaded
  on the first run (2 min 25 s) and installed from TestFlight on my iPhone 11 on 2026-12-10. `xtool
  dev` stays the way I install on my own phone while building. **[AI-expanded]** Why: EAS builds
  need an Expo or Xcode project and this is a Swift package (waylo README, step 3 findings), and EAS
  counts every build against 15 a month, while macOS runners are free for a public repository.
  Consequences: the certificate and profile are renewed through `eas credentials` once a year (before
  10 December 2027) and the secrets replaced; making the certificate revoked an older distribution
  certificate on the team, so Crumbify's next EAS build will ask for new credentials; Apple warns that
  from April 2027 uploads need the iOS 27 SDK (Xcode 27), so the workflow must pick Xcode 27 before
  then (done 2026-12-14: the workflow runs on GitHub's `xcode-27` runner, iOS 27.1 SDK). The workflow, `project.yml`, `ExportOptions.plist` and the icon's asset files were written by
  Claude Code at my request; the icon is a plain placeholder until I have a logo.

## D-016: Drop Darwin; validate with the stopwatch sample only
- **Date:** 2026-11-05 · **Status:** DECIDED · **Decided by:** me
- **Context:** D-002 planned two checks on inferred arrivals: a hand-timed stopwatch sample and, where
  lines overlap, Darwin (National Rail).
- **Decision:** The project does not use Darwin. The stopwatch sample is the only independent check.
- **Reasoning:** **[AI-expanded]** Darwin reports National Rail trains, and I have no evidence that it
  covers Tube trains, so a National Rail arrival says nothing about when a Tube train arrived.
- **Consequences:** **[AI-expanded]** The stopwatch sample carries SQ1 alone, so it needs a written
  protocol and enough observations across lines and times of day. My consultant answered "yes" (C2)
  to a plan that included Darwin, so I mention this change at my next meeting.

## D-017: Repo licence is MIT
- **Date:** 2026-11-05 · **Status:** DECIDED · **Decided by:** me
- **Decision:** My code is released under the MIT License.
- **Alternatives considered:** No licence until the project is marked, Apache 2.0, GPL 3.0, CC BY 4.0.
- **Consequences:** **[AI-expanded]** Anyone may reuse the code if they keep the notice, including
  while the project is being assessed. The licence does not cover TfL data or third-party material.

## D-018: Map drawn by me from TfL data
- **Date:** 2026-11-05 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The app's map is my own design, derived from Unified API data (station positions and
  stop order). I design my own icons and do not use TfL's logos, roundel or Tube map design.
- **Reasoning:** I can derive the map from the data, and I cannot use TfL's logos.


## D-019: Logger runs on my OVHcloud VPS
- **Date:** 2026-11-06 · **Status:** DECIDED · **Decided by:** me
- **Context:** The logger must run without gaps for weeks so ill run it on my server
- **Decision:** The Java logger (D-008) runs on an OVHcloud VPS that I own.
- **Alternatives considered:** My Fedora laptop left on or a raspberry pi.
- **Consequences:** **[AI-expanded]** The logger runs as a service that restarts after a crash or
  reboot. The VPS clock must stay synced (for example with chrony), because inferred arrival times
  depend on it, and all times are stored in UTC. The TfL API key lives in an environment variable or
  a config file on the VPS, never in the repo. Free disk space on the VPS limits how much raw data I
  keep (D-020).
- **Update 2026-11-19:** How it is deployed, since 2026-11-17. I build it on the VPS from the repo with
  `./gradlew installDist` and run the start script as a systemd service (`tfl-logger.service`) with
  `Restart=always` (10 seconds) and a 30-second stop timeout, so it survives logouts, crashes and
  reboots, and its shutdown hook finishes the current request before it stops. Its settings, including
  the API keys, are in `~/tfl-logger.env`, outside the repo so `git pull`
  cannot touch them. Data lives in `~/tfl-data/`. To update it: `git pull`, `./gradlew installDist`,
  `sudo systemctl restart tfl-logger`.
  During the 48-hour run the data was in `~/dissertation/data/`, inside the repo folder

## D-020: Main dataset is two full weeks of the whole network
- **Date:** 2026-11-06 · **Status:** DECIDED · **Decided by:** me
- **Context:** One request for all 11 Tube lines on 2026-11-06 returned 3,825 records and 3.6 MB
  (146 KB gzipped). At one request every 30 seconds that is about 10 GB a day raw whic is too much to store anywhere
- **Decision:** The main dataset is two consecutive full weeks of every Tube line, after the pilot.
  Raw responses are kept compressed on the VPS (about 6 GB for two weeks at 30-second requests).
  The request interval is set from the pilot.
- **Reasoning:** **[AI-expanded]** H1 needs the lookup table to be built on earlier data and tested
  on later data it has not seen. With one week, it would be built on weekdays and tested on a
  weekend, and weekend service differs. Two weeks lets me build on week 1 and test on week 2 with the
  same days of the week.
- **Consequences:** **[AI-expanded]** The raw data is too big for the GitHub repo (single files over
  100 MB are rejected), so the repo gets a sample plus derived tables, and the full raw data stays on
  the VPS and a backup. The stopwatch sample must be taken during the two logged weeks, or there are
  no inferred arrivals to check it against. The two weeks should avoid the Christmas period. This
  replaces the continuous collection from 21 December to 7 March in my PDD Gantt chart; I tell my
  consultant at the next meeting.
- **Update 2026-11-19:** The two weeks are 2026-12-07 00:00 to 2026-12-20 23:59 UTC, all 11 Tube lines,
  if the pilot's go/no-go passes (D-027). Switching to all lines is one change to `LOGGER_LINES` in
  `~/tfl-logger.env` and a restart. The stopwatch sample for this dataset is taken inside these two weeks.
- **REVISED 2026-12-04:** The two weeks are now 2026-12-05 00:00 to 2026-12-19 00:00 UTC (end not
  included), D-044. Still 14 full days with every day of the week twice.

## D-021: Logged trains are replayed through an API on my VPS
- **Date:** 2026-11-06 · **Status:** DECIDED · **Decided by:** me
- **Context:** When no line is selected, the app shows what the logger recorded at the same time and
  day of the week instead of live data. D-012 left open whether that data is bundled or served.
- **Decision:** A small API on my VPS (D-019) serves the app the saved raw response closest to the
  requested time and day. The app does not bundle the logged data.
- **Alternatives considered:** Bundling a summary of typical positions in the app; serving a summary
  instead of raw snapshots.
- **Reasoning:** **[AI-expanded]** The raw responses are kept anyway (D-022), and one full-network
  snapshot is about 146 KB gzipped, which is small enough to send to a phone.
- **Consequences:** **[AI-expanded]** This adds a third component, written by me by hand, alongside the
  logger and the app, and it has to stay up while testers use the app. A replay shows one real past
  day, including any disruption on it, so the app labels it with the date it was recorded, not as
  typical. Serving logged TfL data needs the same attribution as the app (L-01). The SQ3 lookup-table
  correction is separate and is built from the logger's database. Details are decided before prot-02.

## D-022: Logger database schema
- **Date:** 2026-11-06 · **Status:** DECIDED · **Decided by:** me
- **Context:** One full-network response on 2026-11-06 had 3,825 records. Stored with every field,
  that is about 223 bytes per record in SQLite, or about 34 GB for two weeks at one request every 30
  seconds, against 19 GB free on the VPS.
- **Decision:** `logger/schema.sql` defines seven tables:
  - `tflrequests`: one row per request, including failed ones (sent and received times, HTTP status,
    size, record count, TfL's response timestamp, error, raw file, lines requested).
  - `tflresponses`: one row per prediction, linked to its request. It keeps `vehicleId`, line,
    station (`naptanId`), platform, `direction`, destination, `towards`, `currentLocation`,
    `timeToStation` and `expectedArrival`.
  - `lines`, `stations`, `platforms`, `towards`, `locations`: lookup tables, so each repeated text
    value is stored once and predictions store only its ID.
  - Dropped fields: `stationName` and `destinationName` (kept once in `stations`), `timestamp` (the
    same for the whole response, so stored in `tflrequests`), `timeToLive`, `id`, `$type`,
    `operationType`, `modeName`, `lineName`, `bearing` and the `timing` object.
  - Raw responses are kept as compressed files on the VPS, and moved off once at the end.
  - **Update 2026-11-06:** Raw files are one gzipped JSON Lines file per UTC hour, named like
    `raw/2026-12-07/2026-12-07T08Z.jsonl.gz`. Each line is one response, starting with its
    `request_id` and `sent_at`. A new file is opened each hour and the previous one closed cleanly,
    so a crash loses at most the current hour's last write. `tflrequests.raw_file` holds the file
    name, so the replay API (D-021) can find any request.
  - **Update 2026-11-06:** Every request has a 10-second time limit. A failed, timed-out or empty
    request still gets a `tflrequests` row, so gaps show up in the data. Which failures count as gaps,
    and when TfL's data counts as stale, is decided in the analysis after the pilot.
- **Reasoning:** **[AI-expanded]** In that response, `timeToLive` equalled `expectedArrival` in every
  record, `timestamp` was the same in every record, and TfL's `id` was repeated in 352 records, so it
  cannot be a key. `direction` was empty in 576 records, and `platformName` still gave the direction
  in 544 of them. `vehicleId` is only unique within a line, so a train is identified by line and
  `vehicleId` together. `expectedArrival` equals TfL's timestamp plus `timeToStation`, so it is kept
  for convenience, not because it adds information.
- **Consequences:** **[AI-expanded]** The logger switches foreign keys on for every connection
  (`PRAGMA foreign_keys = ON`), or the links are not checked. Only predictions that changed since the
  previous request are stored; what counts as "changed", and the request interval, are set from the
  pilot. Indexes are chosen after the pilot, once the real size and queries are known. The patterns
  above come from one response, so the pilot checks that they hold.
- **Update 2026-11-19:** Storing only changed predictions is dropped: the logger stores every prediction.
  The 48-hour run measured about 47 MB a day for the Victoria line (36 MB raw files and 55 MB of
  database over 45.7 hours, about 58 bytes per prediction). Scaled to all 11 lines, about 700 MB a day,
  or 8 to 12 GB for two weeks, which fits the VPS. Keeping every prediction also keeps the analysis
  simpler, since nothing has to be reconstructed.

## D-023: Pilot line is the Victoria line
- **Date:** 2026-11-06 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The pilot (`docs/pilot/README.md`) logs the Victoria line only.
- **Reasoning:** **[AI-expanded]** It is self-contained with no branches, so every train runs the same
  route between Walthamstow Central and Brixton, which makes following one train simpler. I already
  have a sample response for it (2026-11-02 and 2026-11-06).
- **Consequences:** **[AI-expanded]** Problems that only appear on branching or shared lines (the
  Northern line's branches, trains on the District line changing destination, shared track on the
  Circle and Hammersmith & City lines) are not tested by the pilot, so they are checked when the main
  collection starts.

## D-024: `request_id` comes from SQLite, not a counter in the program
- **Date:** 2026-11-12 · **Status:** DECIDED · **Decided by:** me
- **Context:** My first version counted requests in `Main`. That counter starts again at 1 every time
  the logger restarts, so after a restart its IDs would clash with rows already in `tflrequests`.
- **Decision:** SQLite assigns `request_id` (`INTEGER PRIMARY KEY`), and `insertRequest` returns it with
  `INSERT ... RETURNING request_id`. The request row is inserted first, and the raw file line is written
  with that ID.
- **Alternatives considered:** Keeping my counter and setting it from `SELECT MAX(request_id)` at start-up.
- **Reasoning:** **[AI-expanded]** One source of truth that survives restarts, with no extra code. Tested
  on 2026-11-13: IDs carried on after a restart, and matched the raw file.

## D-025: Every request is recorded, and any 2xx status counts as success
- **Date:** 2026-11-13 · **Status:** DECIDED · **Decided by:** me
- **Decision:** A response with a 2xx status and a usable body (an array with no line breaks) is
  saved. Everything else still gets a `tflrequests` row, through one method (`recordFailure`), with
  the error: `HTTP <status>`, `Bad body`, or the exception type (for example `HttpTimeoutException`).
  Failures never stop the logger. After more than 10 failures in a row it logs a warning, and it logs
  when it recovers.
- **Reasoning:** **[AI-expanded]** Gaps must show up in the data, not as silent holes (R-03), so the
  analysis can tell "no trains" from "logger could not see them".

## D-026: Repeated and stale responses are kept and handled in the analysis
- **Date:** 2026-11-19 · **Status:** DECIDED · **Decided by:** me
- **Context:** In a 10-minute test on 2026-11-10, 7 of 21 responses repeated an earlier TfL timestamp,
  once a later request returned older data, and TfL's data was about 49 seconds old when it arrived.
- **Decision:** The logger saves every response as it arrives, including repeats. The analysis orders
  observations by TfL's timestamp (`tfl_newest_timestamp`), not by `sent_at`, and drops exact repeats.
- **Consequences:** **[AI-expanded]** Repeats cost some disk space but nothing is lost. The age of the
  data and TfL's update interval, not my 30-second requests, limit how precisely an arrival can be
  timed (R-04). The pilot measures both.

## D-027: Pilot from 19 November to 2 December, analysed once at the end
- **Date:** 2026-11-19 · **Status:** DECIDED · **Decided by:** me
- **Context:** The logger was finished and running on the VPS by 2026-11-17, ahead of the pilot planned
  for 7 to 20 December.
- **Decision:** The Victoria line pilot runs from 2026-11-19 00:00 to 2026-12-02 23:59 UTC. Its go/no-go
  criteria are fixed today in `docs/pilot/README.md`. I build the analysis pipeline on the 48-hour run
  before the pilot (development data), then run it once on the pilot data when the pilot ends. The
  stopwatch sample is taken inside the pilot window. The iOS app is built after the go/no-go, with the
  scope the results support.
- **Reasoning:** **[AI-expanded]** Fixing the criteria before looking at the pilot data, and tuning only on
  separate data, stops me moving the goalposts. Starting about 2.5 weeks early leaves slack before
  Christmas and lets the main collection start in early January.
- **Consequences:** **[AI-expanded]** This changes the dates in my PDD Gantt chart; I tell my consultant at
  the next meeting. The app now comes after the pilot and the main collection planning, so it must still
  reach testers in time for the survey, after full ethics approval (final ethics materials due 21 February
  2027).

## D-028: The analysis is written in Python
- **Date:** 2026-11-19 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The analysis pipeline (following trains, inferring arrivals, prediction errors,
  stability, the lookup-table correction and the report's charts) is written by me, by hand, in Python
  with pandas and matplotlib, reading `logger.db` directly (D-007).
- **Alternatives considered:** Java, the same language as the logger; plain SQL queries.
- **Reasoning:** **[AI-expanded]** pandas reads SQLite directly and suits exploring time-ordered data, and
  matplotlib produces the report's figures. Each library gets a licence row with its version when I
  install it.

## D-029: The published timetable is a third baseline, saved daily from the main collection
- **Date:** 2026-11-20 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The main study compares four times for each station and moment: the published
  timetable, TfL's live prediction, my lookup-table correction, and the inferred actual arrival. Each
  estimate answers the same question at the same moment: when is the next train due at this station?
  The timetable is fetched from the Unified API (`/Line/{id}/Timetable/{stopId}`, both ends of each
  line) once a day by a small script of my own, separate from the logger, from 2026-12-07 for all 11
  lines. No timetables are saved for the pilot.
- **Last trains and closures:** the timetable labels observations; it never removes them. Each station
  gets its own timetabled last time (the last departure from the terminus plus the minutes to that
  station), so the line quietens down station by station until it is fully shut. Observations after
  that time are labelled "after timetable" and reported separately. A run of empty responses outside
  timetabled hours is a scheduled closure; one inside timetabled hours is flagged and looked into.
- **Alternatives considered:** a line-wide cut-off at the last departure, treating anything later as no
  trains; finding closures from the timetable instead of the data; starting the daily snapshots during
  the pilot.
- **Reasoning:** **[AI-expanded]** Without a timetable baseline a reader cannot tell how much TfL's live
  predictions add over the published plan. A line-wide cut-off would delete real trains: on
  2026-11-18 the last departure from Brixton was 00:28, but the trip to Walthamstow Central takes 31
  minutes, and a train was still being predicted from 00:38 to 00:43. A timetable only shows what was
  planned, so engineering works, strikes and late running are found from the data. A separate script
  keeps the logger unchanged. The timetable is to the minute and trains run every 90 seconds at peak,
  so its error is reported by time of day.
- **Effect on the research question:** adds SQ5 (`docs/research-question.md`); H1 is unchanged. This is
  a change since the PDD, so I tell my consultant.
- **Licence:** TfL Unified API data, already covered by L-01.

## D-030: Position text becomes one of four states, in the order a train moves
- **Date:** 2026-11-24 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Each `currentLocation` text is turned into a state and a station. Between two
  stations a train goes through four states in order: **AT** the station, **DEPARTED** from it,
  **BETWEEN** the two, **ARRIVING** at the next, then **AT** the next station.

  | TfL text | State | Station |
  |---|---|---|
  | `At X`, `At X Platform N`, `Departing X` | AT | X |
  | `At Platform` | AT | the station the prediction is for |
  | `Departed X`, `Left X` | DEPARTED | X |
  | `Between X and Y` | BETWEEN | Y (X kept as the station before) |
  | `Approaching X` | ARRIVING | X |

  Depots and sidings (`Brixton Area`, `Victoria Siding`, `At Brixton Sidings` and similar) and the
  text `0` are not parsed and not used to follow trains. They are counted and reported, not silently
  dropped.
- **What the states are not:** the four states are TfL's own labels put in order. They are not
  measured positions, so DEPARTED, BETWEEN and ARRIVING are not equal thirds of the distance or
  time between stations.
- **Alternatives considered:** keeping TfL's seven wordings as they are; `Departing X` as its own
  state (it means the train is still at the platform, so it counts as AT); parsing depots as a state.
- **Reasoning:** **[AI-expanded]** An ordered cycle makes following a train and inferring an arrival
  simple: an arrival at S is the change from BETWEEN or ARRIVING towards S to AT S. Counting
  `Departing X` as AT stops arrivals being missed when a train is only seen as it is about to leave
  (5,610 rows in the development data). Depots and `0` say nothing about a train in service (3,500
  rows, 0.7%).
- **Still open, decided at step 8:** whether an arrival can also be inferred when AT S is never seen
  (for example ARRIVING S followed by DEPARTED S), with a wider bracket and a flag.

## D-031: One position per train per update, by majority vote
- **Date:** 2026-11-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** A train has one prediction per station ahead of it, and each carries its own
  position text. For each train (`line_id` plus `vehicle_id`) in each new response, the position
  (state plus station, D-030) is the one most of its predictions give. Each train-update also gets a
  `disagreed` flag, true when its predictions gave more than one position, so these can be checked
  separately later.
- **Alternatives considered:** the position furthest along the route; the position from the
  prediction for the nearest station; leaving out train-updates whose predictions disagree.
- **Reasoning:** **[AI-expanded]** In the development data 5,696 of 57,211 train-updates (10%)
  disagree, almost always between neighbouring states. In the example checked (train 210 at
  20:35:46 on 2026-11-17, six predictions "Between Oxford Circus and Green Park" and one "At Oxford
  Circus"), the single odd one out was left over from the previous update, so the majority was
  right. Leaving out disagreeing updates would lose 10% of observations.
- **Ties and consistency (decided 2026-11-26):** every position gets a progress score, how far along
  its journey the train is: the station's place in the line's order in the direction of travel, times
  four, plus the state's rank (BETWEEN towards it 1, ARRIVING 2, AT 3, DEPARTED 4). Three rules:
  1. Ties (441 train-updates, 0.8%) are left to the plain vote for now. Settling them by the higher
     progress changes only 231 train-updates (0.4%), almost all between neighbouring states such as
     DEPARTED and BETWEEN for the same pair of stations, so it is revisited after the main collection
     and added only if the all-lines data shows it matters (decided 2026-11-26).
  2. Within a trip, progress cannot go down. A trip ends when the train's direction changes or when
     it has not been seen for more than 10 minutes (the same limit as pilot criterion 5; a full
     Victoria line trip takes about 32 minutes). An update further back than the best progress so far
     in its trip is treated as a leftover, dropped and counted. In the development data this gives
     1,483 trips and 199 dropped updates (0.35%), mostly one state or one station back. Without the
     10-minute rule, the 122 trains that left service and came back in the same direction would look
     like 4,375 backwards updates (7.65%) (decided 2026-11-26).
  3. Skipped states are allowed (for example AT one station straight to AT the next); they are not
     filled in, and the arrival rule at step 8 brackets them.
- **Station order and direction:** stations are numbered north to south, or east to west on lines that
  run that way. The direction of travel is TfL's own `direction` field, voted per
  train-update like the position, ignoring blanks. On the Victoria line `inbound` is always
  southbound and `outbound` always northbound (178,850 and 148,604 predictions, none contradicting
  the train's movement). The field is blank on 21% of predictions, almost all at the two termini;
  2,923 train-updates (5%) have no value at all and take the direction of the train's previous update,
  which agrees with the train's movement in 99.7% of the cases that can be checked, leaving 5 with
  none. The platform name was rejected: at the termini it names the platform a train will leave
  from, so 19% of predictions gave the opposite direction to their own train. Which of `inbound` and
  `outbound` runs along the station order is checked for each line before the main collection. Branching lines (Northern, District and others) and the Circle line, a loop, need
  their own treatment before the main collection.
- **Evidence for the tie rule:** **[AI-expanded]** across the 441 ties, taking the position that
  changed since the train's previous update matched its next position 50% of the time, against 27%
  for an arbitrary pick, which fits the odd one out usually being a leftover from the update before.

## D-032: The main collection polls every 10 seconds
- **Date:** 2026-11-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** From the main collection (2026-12-07), the logger requests TfL every 10 seconds
  instead of every 30. The pilot keeps running at 30 seconds until 2026-12-02, so its go/no-go
  criteria are judged on 30-second data. The change to the logger is made during the go/no-go window
  (2026-12-03 to 12-06).
- **Alternatives considered:** keeping 30 seconds; 15 seconds.
- **Reasoning:** **[AI-expanded]** A separate one-hour test on 2026-11-26 (Victoria line, 20:36 to
  21:36 UTC, `docs/pilot/README.md`) showed TfL's data sometimes changes within 10 seconds. Compared
  with 30-second polling in the same hour, 10-second polling saw a train AT the station for 82.6% of
  arrivals instead of 69.8%, and the median arrival bracket fell from 60.2 s to 40.3 s, so every
  inferred arrival is about ±20 s instead of ±30 s.
- **Still to settle before 2026-12-07 (storage):** storing every response at 10 seconds would be about
  24 to 36 GB for two weeks of all 11 lines, against about 19 GB free on the VPS. Storing only the
  responses with a newer TfL timestamp (about a third of them at 10 seconds) would keep storage close
  to the current projection, but changes D-022 (store everything). Decided at go/no-go.

## D-033: Arrivals are bracketed by progress, and criterion 1 needs a bracket of 90 s or less
- **Date:** 2026-11-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** An inferred arrival at station S is the first update in a trip whose progress score
  (D-031) reaches S's AT value; the bracket is that update and the one before it, and the arrival time
  is the midpoint. Arrivals where no update said "At S" (missed-AT arrivals) count, flagged
  `seen_at = False`. Pilot criterion 1 becomes the share of expected stops with an inferred arrival
  whose bracket is 90 s or less, passing at 80%. Recorded as a dated revision in
  `docs/pilot/README.md`, made before any pilot data was analysed.
- **Alternatives considered:** keeping the original wording (only arrivals where "At S" was seen);
  counting every arrival with no bracket limit; a limit of 120 s; a limit of 30 s.
- **Reasoning:** **[AI-expanded]** On the development data, 19,981 arrivals were found, 14,455 (72.3%)
  with "At S" seen. Missed-AT arrivals happen at every station, about 1 in 4, and are as precise as
  the others (median bracket 60.7 s against 59.9 s), so leaving them out would fail criterion 1
  (72.3% against 80%) on good data. With no limit the measure is 100% by construction. 90 s passes on
  the development data (86.6%) and in the 30-second version of the 2026-11-26 test hour (93.3%), and
  means at most two missed updates in a row; 120 s (99.5%) was judged too loose, and 30 s (16.4%)
  cannot be met at 30-second polling. The main study sets its own bracket limit on the 10-second data.

## D-034: The station where a train turns round is an expected stop, termini included
- **Date:** 2026-11-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** A trip's expected stops are every station between where it was first seen and the
  station where the train turns round, including that station. Usually that is a terminus, but a
  train that turns round early (for example at Seven Sisters) has that station as its last expected
  stop, and the stations beyond it are not expected. The arrival at the turning station is bracketed
  by the last update of the trip and the first update of the same train's next trip, when that next
  trip runs the other way, starts within 10 minutes and starts AT a station.
- **Alternatives considered:** leaving the two termini out of the pilot's expected stops.
- **Reasoning:** **[AI-expanded]** When a train reaches a terminus, TfL's predictions switch straight to
  its next trip, so the arrival shows up as the start of the next trip, not as part of this one (only
  14 and 5 terminus arrivals were found within trips). Linking each trip to the next recovers 1,222
  turning-station arrivals in the development data (Walthamstow Central and Brixton almost all of
  them), with a median bracket of 84.8 s; 785 are 90 s or less. Including them (and the 19 terminus arrivals
  found inside trips, none counted twice), criterion 1 is 85.3% (21,203 expected stops) and criterion
  2 is 60.011 s. Leaving the termini out would hide early
  turn-rounds and part of each trip.
- **Criterion 2 note:** on the development data the median bracket is 60.002 s without the termini
  and 60.011 s with them, just over the 60 s pass mark, because the median falls on two TfL updates
  about 60 s apart. The pass mark is not changed. If the pilot lands just over too, the outcome is
  "Partial", with 10-second polling for the main collection (D-032) as the fix already evidenced
  (median bracket 40.3 s in the 2026-11-26 test hour).

## D-035: Arrival brackets are measured in whole seconds for the criteria
- **Date:** 2026-11-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** When criteria 1 and 2 are worked out, each arrival bracket is rounded to the nearest
  whole second. The pass marks (bracket of 90 s or less for at least 80% of expected stops; median
  bracket of 60 s or less) do not change.
- **Alternatives considered:** keeping exact times to the millisecond; moving the limits between the
  clusters described below.
- **How it was noticed:** the step 9 hand count of one trip (train 210, Walthamstow Central to
  Brixton, 2026-11-17 20:15 to 20:46, 15 expected stops) had three brackets of 90.029, 90.057 and
  90.337 s that failed the 90 s limit by fractions of a second.
- **Reasoning:** **[AI-expanded]** A bracket is always about one, two, three or four TfL updates wide,
  so brackets cluster around 30, 60, 90 and 120 s, each spread by a few hundred milliseconds of jitter
  in TfL's timestamps (development data, to the nearest second: 5,841 brackets from 29 to 31 s, 7,434
  from 59 to 61 s, 5,348 from 89 to 91 s, 120 at 120 s). Both pass marks fall in the middle of a
  cluster, so with exact times the result flips on milliseconds of clock noise: 2,303 brackets lie
  between 90.0 and 91.0 s, and the median is 60.011 s. TfL's own predictions (`expectedArrival`) are
  in whole seconds, so whole seconds is the precision of the thing being judged. On the development
  data: criterion 1 is 95.0% (85.3% with exact times) and criterion 2 is 60 s (60.011 s), so both pass.
  Decided on the development data before any pilot data was analysed.

## D-036: How stopwatch timings are matched to inferred arrivals (criterion 3)
- **Date:** 2026-11-27 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Each stopwatch timing is matched to the inferred arrival at the same station, in the
  same direction (Southbound platform = `inbound`, Northbound = `outbound` on the Victoria line),
  closest in time. If no inferred arrival is within 180 s, the timing is unmatched and listed in the
  results, not dropped. Every matched difference counts in the median, however large. The difference
  is the inferred arrival minus the stopwatch time, so a positive value means the method places the
  arrival too late.
- **Alternatives considered:** a tight cap (for example 30 s); no cap at all.
- **Reasoning:** **[AI-expanded]** On the development data, southbound trains reach Oxford Circus a
  median of 120 s apart, and only 1 gap in 10 is under 60 s. Matching to the nearest arrival
  therefore picks the right train whenever the method is off by less than about half that gap (about
  60 s), which is well above criterion 3's 30 s pass mark, so wrong-train matches cannot produce a
  false pass. A tight cap would turn every large error into "unmatched" and leave only the good
  timings in the median, so criterion 3 would pass by construction. With no cap, a timing taken while
  the logger or TfL had nothing (for example during an outage) would be matched to a train far away:
  a made-up timing at Oxford Circus at 03:00 on 2026-11-18, when the line was closed, is 9,241 s from
  the nearest inferred arrival. 180 s only catches that case. Decided on the development data before
  any pilot data was analysed, and before any stopwatch timings were taken.

## D-037: The main map is Apple's MapKit, with my own lines, stations and trains on top
- **Date:** 2026-11-30 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The app's main screen (D-010) is a MapKit map, with Apple's own colours and points of
  interest muted. The Tube lines, stations and trains drawn on it are mine, placed at each station's
  real latitude and longitude from the Unified API (D-018). When a line is tapped, the sheet shows my
  own drawn straight strip of that line with its trains between stations (prototype C in
  `docs/design/wireframes.md`). The 3D view stays a later stretch goal.
- **Alternatives considered:** a blank background with a schematic map I lay out and draw myself.
- **Reasoning:** **[AI-expanded]** A self-drawn schematic of about 270 stations is a large design job
  that is not part of the research, and it would also mean writing panning, pinch-zoom, tap detection
  and the location dot by hand. MapKit gives all of these, and the station positions come straight
  from TfL's data, so the time goes into what the project is about: live trains and the corrected
  ("Likely") arrival times. Geographic positions also suit trains that are only known to be "between
  X and Y", because they move along the real route. The cost is crowding in central London until the
  map is zoomed in. The line strip keeps a place for my own drawing, where one line's stations can be
  spaced evenly, and it matches the station order and positions used in the analysis (D-030, D-031).
  The location dot stays on the device (D-006).
- **REVISED 2026-12-26 (D-062):** the straight strip is dropped. Picking a direction in the sheet zooms
  the map to that line instead.

## D-038: The app talks only to my VPS API, which does all the data work
- **Date:** 2026-11-30 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The app never calls TfL. It calls my API on the VPS, which calls TfL with my key,
  caches the responses, parses the position text into a state and station (D-030), places each train
  along its line, applies the lookup-table correction (SQ3) and serves logged replays (D-021). The app
  receives clean JSON in shapes I define for it, and only decodes and draws it. The static network
  data (station positions and the shape of each line) is bundled in the app, because it does not
  change.
- **Alternatives considered:** the phone calling TfL directly; a shared logic package written in
  Swift inside the app ("WayloCore"), or in Objective-C or C.
- **Reasoning:** **[AI-expanded]** My API key must never ship inside the app, where anyone can pull it
  out (L-03). With every phone going through one server, testers share one cache, so TfL's limit of
  500 calls a minute (L-01) is not used up per phone. Putting the logic on the server means it is
  written once, in Java, which I know, next to the logger's own TfL code and the logged data, and it
  is tested with JUnit on Fedora (L-18 to L-21) without a phone. A bug in the parsing or the
  correction can be fixed on the server without a new TestFlight build, which matters while the
  survey runs. Java cannot run inside an iOS app in any practical way, and Objective-C or C would mean
  a second language in the app that cannot be tested on Fedora either. The cost is that the app shows
  nothing live when the server is down, which D-021 already accepted for the replay.

## D-039: The VPS API is written in Java, as a separate service from the logger
- **Date:** 2026-11-30 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The API (D-021, D-038) is a Java program on the VPS, run as its own service next to the
  logger, served over HTTPS with a domain name and a certificate. It reads the logger's database
  read-only for replays and never writes to it.
- **Reasoning:** **[AI-expanded]** I already write the logger in Java with Gradle and JUnit, and the
  API can reuse its code for calling TfL and its position data. Keeping it a separate service means a
  crash or a deploy of the API can never stop data collection. iOS blocks plain `http` by default
  (App Transport Security), so HTTPS is required.

## D-040: Stopwatch times are read as the middle of the minute, and matched by train number
- **Date:** 2026-12-03 · **Status:** DECIDED · **Decided by:** me
- **Decision:** My 28 stopwatch timings (`data/stopwatch.csv`) were written to the minute, not the
  second, so each one is read as 30 s after the minute I wrote down. The file keeps the minute as I
  wrote it; the 30 s is added when the timings are loaded. Each timing is matched to the inferred
  arrival at the same station, in the same direction, of the **same train** (my train number against
  TfL's `vehicleId`), nearest in time, within 180 s. If no arrival of that train is within 180 s, the
  timing falls back to the D-036 rule (nearest train of any number) and is flagged. The results also
  report how often the D-036 rule alone would have picked the same train. This revises D-036.
- **Alternatives considered:** keeping the minute as written (`:00`); matching by time alone (D-036).
- **Reasoning:** **[AI-expanded]** A phone clock shows 18:48 from 18:48:00 to 18:48:59, so with `:00`
  every timing would be 0 to 59 s early and the typical error from rounding alone would be about
  30 s, the same as criterion 3's pass mark. Reading it as the middle of the minute makes the
  rounding error -30 to +30 s, typically about 15 s; I also timed each train roughly in the middle of
  its minute. With up to 30 s of uncertainty, matching by time alone can pick the wrong train when
  two trains arrive in neighbouring minutes, as at Euston at 16:15 and 16:16 on 1 December. My train
  numbers fall in the same range as TfL's `vehicleId` (201 to 277), so matching on them removes that
  risk. Decided before any pilot data was analysed.
- **Update 2026-12-09 (the main study's timings):** my main-study timings go in a new file,
  `data/stopwatch-main.csv`, with a `line` column (`arrival_utc, line, station, direction,
  train_number, notes`), because train numbers repeat across lines and stations such as Green Park
  serve three lines. The direction is written as the platform sign says it (Northbound, Eastbound,
  Inner Rail) and is matched to the start of TfL's `platformName` for that train at that station,
  which is right on every line, where the pilot only knew the Victoria's Southbound and Northbound.
  Everything else stays as above: the middle of the minute, the same train within 180 s, else the
  nearest train, flagged. Criteria 3 is unchanged (median within 30 s on at least 20 timings over at
  least 2 days).
- **Update 2026-12-22 (timings with seconds):** my 20 main-study timings (10 on 18 December at
  Tottenham Court Road, 10 on 19 December at King's Cross) were written to the second as the doors
  opened, so nothing is added to them. The 30 s stays for the pilot file, which only has minutes.
  Written before any data from those two days was analysed. One timing (19 December, 13:05:12) has no
  train number, so it can only match the nearest train, and one (18 December, 19:58:30) is noted as
  slightly mistimed; both are kept. Westbound Circle trains at King's Cross are entered as
  Hammersmith & City, because that is how TfL's data labels them.

## D-041: Stops I made to the logger myself are not gaps for criteria 5
- **Date:** 2026-12-03 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Criteria 5 measures whether the logger is reliable, so the gap test only counts gaps
  the logger caused. Two gaps in the pilot window were caused by me on 19 November and are left out:
  709 s from 12:36:44 to 12:48:32 UTC, when I stopped the service (`systemctl stop tfl-logger`) to
  move the database from `~/dissertation/data/` to `~/tfl-data/`, and 324 s from 06:08:37 to
  06:14:01 UTC, when the VPS rebooted, which is the restart check in `logger/README.md` step 13.
  Both are listed in the results with their cause. Any future gap is only left out if I record the
  stop at the time it happens.
- **Alternatives considered:** counting every gap, which reports criteria 5 as failed because of the
  move.
- **Reasoning:** **[AI-expanded]** A gap while the service is stopped on purpose says nothing about
  whether the logger keeps running on its own. The move is recorded in my AI-use session log at the
  time (the steps at 12:36, the restart at 12:48), and the pilot copy shows the last request before
  and the first after. Without these two, the longest gap between successful requests in the pilot
  window is 90 s, and 73 of 40,288 requests failed (0.18%). This rule was made on 2026-12-03, after
  I saw the gaps in the pilot copy, and the write-up says so. For the main collection, no planned
  stops are made between 7 and 20 December; logger changes are deployed before it starts.

## D-042: Criteria 1 and 2 are also reported without the 26 to 27 November strike
- **Date:** 2026-12-03 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Criteria 1 and 2 are judged on the whole pilot window. Next to them, the results show
  a second table with the same two numbers computed without 26 November 10:00 to 28 November 00:00
  UTC. The go/no-go uses the whole window.
- **Reasoning:** **[AI-expanded]** An RMT Tube drivers' strike ran from 12:00 on 26 November to
  11:59 on 27 November (Time Out, 27 November 2026; no source names the Victoria line). In my data,
  from about 10:00 on 26 November to about 23:00 on 27 November, only about 16 to 20 trains showed at
  once against 28 to 36 on other weekdays, and every train had a vehicle ID outside 201 to 277. The
  pilot criteria test whether arrivals can be seen, not whether trains are on time, so a strike only
  matters through the data it leaves (fewer trains, IDs that change). The period holds 8.5% of the
  pilot's "At" observations, so even if every stop in it failed, criteria 1 would fall by at most
  about 8.5 points. Decided before criteria 1 and 2 were computed on the pilot data, so the second
  table cannot be chosen after seeing which way it goes. It also shows how the method holds up under
  disruption, which the main study needs.

## D-043: The main collection stores every response, in the database and as raw files
- **Date:** 2026-12-03 · **Status:** DECIDED · **Decided by:** me
- **Decision:** From 7 to 20 December the logger stores every prediction of every response for all
  11 lines in the database, and every response as raw files, as in the pilot. The VPS disk was
  upgraded to 42 GB free for this. TfL's newest timestamp is stored once per line per request in a
  small table, not on every prediction. Free space is checked every day of the collection, and the
  smoke run before 7 December measures the real growth per hour.
- **Alternatives considered:** storing only line responses with newer data than the last one for
  that line, in the database only (about 20.6 GB) or in both (about 11.7 GB).
- **Reasoning:** **[AI-expanded]** The all-lines test on 2026-12-03 (`docs/pilot/results.md`) puts
  two weeks of everything at about 33.9 GB (database about 20.3 GB, raw about 13.6 GB), 81% of the
  disk, assuming a whole day averages 72% of an evening half hour, as on the Victoria line in the
  pilot. Storing everything keeps the logger the same as in the pilot, with no new filtering code to
  go wrong days before a collection that cannot be repeated, and keeps every repeated and older
  response for measuring how TfL serves its data. The risk is the estimate: if a day averages about
  30% more than assumed, the total is about 44 GB and the disk fills before 20 December. If the smoke
  run's measured growth projects past about 38 GB, I switch to storing only new data before 7
  December; if free space falls below 3 GB during the collection, raw files stop first and the
  database keeps going. One timestamp row per line instead of a column on every prediction, because a
  response holds at most 2 distinct TfL timestamps, so a column would add about 50% to the database.

## D-044: The main collection runs from 5 to 19 December, on a logger already running
- **Date:** 2026-12-04 · **Status:** DECIDED · **Decided by:** me
- **REVISED 2026-12-07:** withdrawn before it took effect. The window did not start on 5 December,
  because the status and timetable saving (D-045) was not built in time; see D-046.
- **Context:** I deployed the main-collection build to the VPS on 4 December at about 16:39 UTC as
  the smoke run (D-043). The first checks passed: requests exactly 10 s apart, HTTP 200, a raw file
  for each request, 11 `line_timestamps` rows per request adding up to the request's prediction count.
- **Decision:** I leave the logger running and the main dataset is the window 2026-12-05 00:00 to
  2026-12-19 00:00 UTC (end not included), instead of wiping the smoke-run data and starting again on
  7 December. Data logged before 5 December stays in the database and is left out by the window, the
  same way the pilot window started on 19 November with the logger already running since 17 November.
  The dates for no planned stops (D-041) and for storing everything (D-043) move with the window.
- **Alternatives considered:** wiping the smoke run and restarting on 6 December evening for a
  7 December start (the old plan); starting the window on 6 December 00:00 for a day of buffer.
- **Reasoning:** No stop, wipe and restart just before a collection that cannot be repeated, the
  build that starts the collection is the one already checked running, and the collection ends two
  days earlier. **[AI-expanded]** 14 full days from a Saturday still give every day of the week
  twice, which is what D-020 needs to build on week 1 and test on week 2. The cost is disk: with
  about 7.35 hours before the window, the disk holds about 343 hours by 19 December instead of 336,
  so the smoke-run pass mark from D-043 tightens from 113 to about 111 MB an hour
  (38,000 MB / 343 h). Anything that needs a restart (a pending reboot, or switching to storing new
  data only if the smoke run fails) has to happen before 5 December 00:00.
- **Consequences:** The analysis window for the main study is `2026-12-05T00:00:00Z` to
  `2026-12-19T00:00:00Z`. The daily timetable saver (D-029) is not built yet, so the first days of
  the window may have no saved timetable; those days are labelled, not dropped.

## D-045: Service status is logged every minute, alongside the daily timetable
- **Date:** 2026-12-04 · **Status:** DECIDED · **Decided by:** me
- **Context:** SQ2 asks how prediction error varies with service status, but nothing was collecting
  it, and TfL's `/Line/Mode/tube/Status` only gives the status at the moment it is asked, with no
  history. The timetable saver (D-029) was also not built yet, and the window now starts on
  5 December (D-044).
- **Decision:** Helper methods in `logger/app/src/main/java/logger/Timetable.java`, called from the
  logger's `Main` the way it calls `Database` and `Parser`, on a second scheduler thread of their own
  so they never delay the 10-second polling. Each helper catches its own errors. Every minute it saves the Tube service status
  (`/Line/Mode/tube/Status`) to hourly files in `~/tfl-data/status/`. Once a day (from logger start) it
  saves each line's route list (`/Line/{id}/Route`) and the timetable from every station where a
  regular route starts (`/Line/{id}/Timetable/{stopId}`) to `~/tfl-data/timetables/{date}/`. Both
  start on 4 December, before the window. Responses are saved as sent; parsing is analysis work.
- **Alternatives considered:** inferring disruption from my own data (fewer trains, changed vehicle
  IDs, as in the strike); dropping service status from SQ2; a hand-written list of two ends per line
  (D-029's 22 requests).
- **Reasoning:** **[AI-expanded]** Status cannot be fetched afterwards, so any day not logged is lost
  for SQ2. Inferring it from my own data would measure disruption with the same data whose accuracy
  it is meant to explain. Every minute is 1,440 requests a day against a limit of 500 a minute, and
  roughly 100 to 200 MB over two weeks. Taking the starting stations from TfL's route list covers
  branches and short routes (Northern, District, Metropolitan) without a list I could get wrong.
  Java inside the logger rather than a separate Python script, so the collection code is in one
  language and one program, reusing `Main`'s date formats, HTTP client and gzip decoding. The cost:
  any later fix to these helpers needs a logger restart, so it is deployed with a restart before
  5 December 00:00, and a fix after that would be a planned stop inside the window (D-041).
- **Consequences:** Answers the open item "service status: which source, and at what granularity?"
  in `docs/research-question.md`. Replaces D-029's start date of 7 December and its "both ends"
  request list.

## D-046: The main collection starts only once status and timetable saving runs
- **Date:** 2026-12-07 · **Status:** DECIDED · **Decided by:** me
- **Context:** The status and timetable helpers (D-045) were not finished on 4 December, so the
  5 December start (D-044) did not happen. The logger has kept running on all 11 lines since
  4 December about 16:39 UTC.
- **Decision:** The 14-day window starts at the first 00:00 UTC after the build with `Timetable.java`
  is deployed and checked on the VPS, and ends 14 days later (end not included). The exact dates are
  added here when it starts. The data logged since 4 December is outside the window.
- **Dates (2026-12-07):** deployed on 7 December, logger restarted 16:01 UTC with a fresh database;
  the first timetable run saved 36 files with 0 failures. The window is **2026-12-08 00:00 to
  2026-12-22 00:00 UTC** (end not included); analysis window `2026-12-08T00:00:00Z` to
  `2026-12-22T00:00:00Z`. The data from 4 to 7 December was deleted before it was measured, so the
  storage check (D-043) uses the first hours of the new build instead: at most about 110 MB an hour
  (38,000 MB over the 344 hours from the restart to 22 December).
- **Reasoning:** SQ2 needs service status and SQ5 needs the timetable for every day of the window;
  status cannot be fetched afterwards. **[AI-expanded]** Deploying the helpers needs a logger
  restart anyway (D-045), so the reason in D-044 for not restarting no longer holds. The data since
  4 December is measured for storage (D-043) and then deleted at the restart, because 2.5 days of it
  (about 6 GB at the estimated 101 MB an hour) plus 14 days (about 34 GB) would pass the 39 GB at
  which the 3 GB raw-file guard starts. Starting on 8 December ends on 22 December, which reaches into
  the school Christmas holidays in week 2; train services are normal until about 24 December, but
  demand and crowding differ, which I note as a limit when comparing week 1 with week 2 (D-020).

## D-047: How prediction error, horizon and stability are measured in the main study
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** **Error:** for each prediction from a line response with new TfL data, the predicted
  arrival (`expectedArrival`) minus the inferred arrival of that train at that station (the bracket
  midpoint, D-033), in seconds; reported as the median absolute error and the median signed error.
  **Horizon:** `timeToStation` when the prediction was made, in bins 0-1, 1-2, 2-4, 4-8, 8-15, 15-30
  and over 30 minutes; predictions over 30 minutes out are kept and shown. **Stability:** for each
  train and station, the change in `expectedArrival` from one fresh prediction to the next; reported
  as the median absolute change per horizon bin and the share of changes over 60 s.
- **Alternatives considered:** means instead of medians; leaving out predictions over 30 minutes.
- **Reasoning:** **[AI-expanded]** A few wrong matches between a prediction and an arrival give
  errors of many minutes, which would pull a mean far more than a median. Long-horizon predictions
  are few but show how far ahead TfL's numbers can be trusted, so they are kept in their own bin.
- **Effect on the research question:** answers the open items "accurate", "stable" and "prediction
  horizon" in `docs/research-question.md`.

## D-048: The Circle line gets one exception: Edgware Road twice in one trip
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Circle line trains run Hammersmith to Edgware Road, round the loop and back to
  Edgware Road, or the reverse, so one trip passes Edgware Road twice. The "cannot go backwards"
  rule (D-032) allows this one repeat on the Circle line and nowhere else. Step 18 still counts the
  share of Circle trips on day 1 that follow this pattern, to report it and to see what the others are.
- **Alternatives considered:** treating the Circle line as a closed loop; deciding only after the
  day-1 count.
- **Reasoning:** This is how the Circle line has run since December 2009, and the timetable saver
  found exactly its two ends (Edgware Road and Hammersmith). **[AI-expanded]** If TfL's `direction`
  field flips at Edgware Road, the existing rule that a direction change starts a new trip already
  splits the run there; the count in step 18 shows which.
- **Update 2026-12-08:** On day 1, one Circle train's predictions in the same response disagree on
  its direction in 50.7% of cases, so TfL's `direction` field cannot place a Circle train on its
  station order or split its trips. Step 18 works the Circle line's order out from its run of
  stations and its destination instead.

## D-049: The correction table uses every factor known when a prediction is made
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The H1 correction is the week-1 median signed error for each cell, subtracted from
  each week-2 prediction in the same cell. A cell is every factor known at the moment the prediction
  is made that can change the error: line, station, direction, destination, horizon bin (D-047),
  time band (05-07, 07-10, 10-16, 16-19, 19-24, night), day type (weekday or weekend) and the line's
  service status (D-045). A cell needs at least 30 week-1 errors. If it has fewer, the prediction
  falls back one level at a time: without destination, then without status, then without day type,
  then without station and direction (line, horizon bin and time band only), then no correction.
  The results report how many week-2 predictions were corrected at each level. H1 holds if the
  corrected median absolute error on week 2 is lower than TfL's, with a confidence interval from
  resampling whole train-days, since predictions from one train are linked.
- **Alternatives considered:** fewer factors (line, station, direction, horizon, time band only); a
  statistical model instead of a table.
- **Reasoning:** **[AI-expanded]** More factors fit TfL's habits more closely but split week 1 into
  more, smaller cells (about 23,000 cells with the five basic factors, several hundred thousand with
  all of them), and a median of a handful of errors is mostly luck. The fallback keeps every factor
  where there is enough data and drops the rarest-making ones first. Only factors known when the
  prediction is made are allowed; anything from later (the actual arrival, later updates) would
  leak the answer. Weather, crowding and events would also change the error but were not collected.
  Week 1 holds only one Saturday and one Sunday, so weekend cells are thin and will often fall back.
  The test on week 2, which the table never saw, shows honestly whether the extra detail helps.
- **REVISED 2026-12-09 (before any correction code was written):** three details settled by me.
  (1) **H1 is judged on the median absolute error**, like every other result (D-047); the mean
  absolute error is reported beside it. `docs/research-question.md` said "mean" and has a dated note.
  (2) **The status in the cell is the prediction's own station status** (step 22), not the line's, so
  a "Part Suspended" line does not put working stations in the same cell as closed ones. (3)
  **Direction is TfL's `platformName`** (for example "Westbound - Platform 1"), published with each
  prediction, because TfL's `direction` field is blank or wrong on the Circle and Waterloo & City
  (found in step 23), and the inbound/outbound of the trip's route is worked out from later positions,
  which would leak a little of the answer. **The verdict is pooled:** H1 is answered once on all
  week-2 predictions, with a 95% interval from 1,000 resamples of whole train-days (line, train ID
  and day); each line's result is shown but is not the test. **[AI-expanded]** Eleven separate tests
  at 95% would give about one false pass by chance, and the Waterloo & City has too few errors for a
  verdict of its own.

## D-050: The analysis runs on my laptop, one line and one day at a time
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The VPS only collects. The code is built now on copies of the database on my laptop,
  and the final run happens on my laptop once, after the collection ends on 22 December. The
  pipeline reads one line and one day at a time (30 minutes either side), keeps only line responses
  with new TfL data, and saves each piece's results to `data/derived/` (git-ignored), combined at the
  end.
- **Alternatives considered:** running the analysis on the VPS; loading the whole window at once.
- **Reasoning:** **[AI-expanded]** 14 days at about 3,800 predictions every 10 seconds is about 460
  million rows, against 27 GB of memory on the laptop. The VPS is the smallest plan: running pandas
  there could use up its memory, and Linux would then kill the largest process, likely the logger,
  leaving a gap in data that cannot be collected again.

## D-051: Prediction errors are measured only against arrivals bracketed to 60 s or less
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** In the main study, an inferred arrival (D-033) is used as the yardstick for prediction
  error and stability (D-047) only if its bracket is 60 s or less. Arrivals with wider brackets still
  count as followed (the main study's version of criteria 1), and the share left out of the error
  measures is reported per line. This is the main study's own bracket limit that D-033 left open.
- **Alternatives considered:** 90 s, as in pilot criteria 1; no limit.
- **Reasoning:** **[AI-expanded]** The arrival time is the bracket's midpoint, so a bracket of 60 s
  means the true arrival is at most 30 s either side, and any prediction error measured against it
  carries that uncertainty. At 10-second polling most brackets should be well under 60 s (median
  40.3 s in the 10-second test hour), so the limit removes the worst cases without losing much data.
  Step 19 checks the share left out on day-1 data.

## D-052: Trains on the four shared lines are given their real line
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Context:** On day 1, the same train (same ID, response and position text) appears under two
  line labels in TfL's data: 58.6% of Circle train-moments also appear under the Hammersmith & City,
  21.8% of Hammersmith & City ones under the District, and 23.9% of Metropolitan ones under the
  Hammersmith & City. Between the Circle and the Hammersmith & City the predictions are split (each
  station's prediction appears under one label only; Royal Oak and Hammersmith only ever appear as
  Hammersmith & City). Between the Hammersmith & City and the District or Metropolitan many are
  copied, usually with slightly different times because each line's data is of a different age.
- **Decision:** For the Circle, District, Hammersmith & City and Metropolitan, predictions are loaded
  together per day. A train shown under several labels at once goes to the Circle if it appears in
  the Circle data, otherwise to the one label whose routes start or finish at its destination,
  otherwise TfL's label stays. A copied prediction (same train, response, station and platform) is
  kept once, from the newer TfL data. TfL's label is kept in a `tfl_label` column.
- **Alternatives considered:** keeping TfL's labels and removing only the copies; giving each train
  the label it appears under most often in the hour (tried on day 1: it sent Circle trains to the
  Hammersmith & City, because they appear in that data for most of their trip).
- **Reasoning:** **[AI-expanded]** Each prediction's error is right whatever its label, since the
  position text is the same, but per-line results, network totals and the "line" factor in the
  correction table (D-049) need each prediction counted once under the train's real line. TfL's
  Circle data holds only trains going to Edgware Road (Circle) or Hammersmith, so a train in it is a
  Circle train. On day 1 this moves 21.3% of the Circle's predictions in from other labels, drops
  23,117 copies (3.4%), and raises the Hammersmith & City station match from 83.7% to 94.4%.

## D-053: One ID used by two trains at once is split by direction while it lasts
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Context:** On day 1, Bakerloo ID 236 was used by two trains at once between about 08:25 and
  09:03, one going to Elephant & Castle (inbound) and one to Queen's Park (outbound); both appear in
  61 of the 179 responses that hold the ID. Ten of the Bakerloo's eleven order-check failures in
  step 18 come from it. One ID showing two positions and two destinations in the same response
  happens in 0.0% of train-moments on every line except the Metropolitan (1.3%).
- **Decision:** A clash is one ID, in one response, with two positions and two destinations. From the
  ID's first clashing response to its last, it is treated as two trains, told apart by direction.
  Outside that window it stays one train, so a train turning round at a terminus is not split.
  Clashes are counted per line, and clashes where both trains go the same way are counted
  separately; those cannot be told apart, and a meaningful number of them over the 14 days would be
  reported as a limitation.
- **Alternatives considered:** dropping the ID's data from 10 minutes before to 10 minutes after the
  clash (the AI's suggestion); splitting by destination for the whole day.
- **Reasoning:** Splitting keeps the data, and the two trains in the case seen go opposite ways.
  **[AI-expanded]** Splitting only inside the clash window avoids cutting ordinary trips, since a
  train's direction and destination change legitimately when it turns round.

## D-054: Trips are split by destination, and impossible jumps are ignored
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** In the main study a trip ends when the train's destination changes or it is unseen for
  over 10 minutes, instead of when its direction changes. Each trip takes the route that holds its
  destination and most of its stations in order. A station on the route twice (Edgware Road on the
  Circle, D-048) counts at the visit nearest the train's last place. An update more than 3 stations
  ahead of the last one, plus one station a minute, is ignored as a wrong match. The terminus rule
  of the pilot uses a change of destination for the turn.
- **Alternatives considered:** the pilot's direction-based trips; no limit on jumps.
- **Reasoning:** I agree these are the only versions that work on every line. **[AI-expanded]** On
  day 1 the Circle's direction disagrees within a train 50.7% of the time and the Waterloo & City has
  no direction 95.6% of the time, while a destination is missing no more often than a direction on
  any line. Without the jump limit, "Departed Paddington" on the Circle was read as the other
  Paddington station, 27 stations on, and 16.8% of Circle updates were dropped as backwards; with it,
  1.8%. The limit still allows 12 stations after a 9-minute gap.


## D-055: Predictions without a destination ("Check Front of Train") are kept apart
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Context:** Some TfL predictions name no destination and show "Check Front of Train" instead.
  Step 20 linked them to the train's current trip, but on the District, Hammersmith & City and
  Metropolitan most of them are for the train's next trip, after it turns round.
- **Decision:** A prediction counts for a trip, in prediction error (step 20) and stability (step 21),
  only if it names that trip's destination. The rest are counted per line as their own category
  (`check_front`) and reported, not measured. What the app shows for them is decided later.
- **Alternatives considered:** linking them to the current trip (the first version of step 20);
  linking them to the same train's next trip.
- **Reasoning:** **[AI-expanded]** Measured by the AI on day 1 (2026-12-08, 00:00 to 10:05): share of
  predictions with no destination is Metropolitan 25.7%, District 11.2%, Bakerloo 10.9%, Hammersmith &
  City 4.7%, Piccadilly 1.6%, Circle 1.0%, the other five lines 0.6% or less. On the District they had a
  median absolute error of 798 s against 43 s for the rest, and caused 98% of its errors over 15
  minutes (4,490 of 4,587). Linking them to the next trip instead only half-works: District 49% linked
  with a median of 79 s at a typical 21 minutes ahead (close to its normal 82 s at 15 to 30 minutes),
  Metropolitan 20% at 230 s, Hammersmith & City 24% at 1,231 s, Bakerloo 2% at 20,374 s. On the
  Bakerloo none of these trains show a destination anywhere in the same response: they are in sidings
  or entering service, not about to turn round. No rule works on every line, and choosing between trips
  by how close the arrival was would use the outcome to pick the link.
- **Consequences:** District median absolute error 46.7 to 43.2 s and errors over 15 minutes 2.77% to
  0.06%; Metropolitan 62.5 to 57.8 s; the other lines change by 0.7 s or less. **[AI-expanded]** For
  the app, every one of these predictions has a platform name such as "Westbound - Platform 1", so
  the app could say "Westbound train" without guessing; a destination from the timetable (step 23)
  would have to be marked as a guess.

## D-056: Predictions made while TfL calls the line closed are left out
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** A prediction made while its line's status is "Service Closed" is kept in the saved
  files but left out of every result (error, stability, status, correction table). Ghost trains found
  this way are reported in the write-up.
- **Reasoning:** Nobody is waiting for a train when the line is closed. **[AI-expanded]** On day 1,
  Bakerloo train 221 stood near Stonebridge Park overnight while TfL showed it 3 to 5 minutes away at
  Kensal Green and Willesden Junction from about 01:15 to 05:30: 1,083 predictions, each wrong by 1 to
  4 hours. Across all lines 1,273 usable errors (0.1%) were made under "Service Closed"; leaving them
  out moves the Bakerloo median from 70.0 to 67.2 s and its errors over 15 minutes from 3.89% to
  1.29%, and the other lines by 0.1 s or less.
- **Update 2026-12-22 ("Planned Closure"):** predictions made while the line's status is "Planned
  Closure" are left out in the same way. The Waterloo & City does not run at weekends, and TfL then
  shows "Planned Closure" instead of "Service Closed". **[AI-expanded]** Over the two weeks no other
  line's worst status was "Planned Closure". On 12 December it covered 233 prediction changes on the
  Waterloo & City, from trains that were not in service, against about 3,500 changes on a weekday
  (measured by the AI before my code ran). Decided before the two-week run.

## D-057: Service status per prediction: the line's status now, then the stretch named in TfL's text
- **Date:** 2026-12-08 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Each prediction takes the latest status snapshot at or before the moment TfL made it,
  no more than 5 minutes old. Step 22a gives every prediction its line's worst status (TfL's lowest
  severity). Step 22b reads the status text: stations between the two named stations of a stretch
  ("No service between Queen's Park and Harrow & Wealdstone") get that stretch's status, the other
  stations get the status given for "the rest of the line", and a station named as the cause ("a
  points failure at Neasden") is kept in its own column. A text that cannot be read falls back to the
  line's status and is listed with a count, the same way as unparsed locations in step 16.
- **Alternatives considered:** the line's worst status only; TfL's own `affectedStops` and
  `affectedRoutes` fields.
- **Reasoning:** Delays often start at one place and only part of the line is affected.
  **[AI-expanded]** TfL's `affectedStops` and `affectedRoutes` are empty in all 4,241 disrupted
  statuses saved up to 8 December 19:53, so the stretch is only in the text. 39% of disrupted
  line-snapshots name a stretch ("between"), 19% only name a cause station and mean the whole line,
  42% name neither. With the line's status alone, 98% of the Bakerloo predictions labelled "Part
  Suspended" on day 1 (17,496 of 17,913) were at stations where trains ran with severe delays, such as
  Paddington and Baker Street. Station closures come from a different TfL feed
  (`/StopPoint/.../Disruption`) that the logger does not save, so they cannot be added afterwards.
- **Update 2026-12-08 (how the text is read) [AI-expanded]:** each status phrase ("No service",
  "Severe delays", "Minor delays", "Reduced service", "GOOD SERVICE") covers the text up to the next
  one. "between A and B" (B may be "X / Y" or "X via Y") covers the stations between them on any route
  holding both, including A and B for delays but not for "No service", because trains still turn at
  the two ends (on day 1, 211 Bakerloo predictions at Queen's Park fell inside the suspended stretch
  otherwise). "westbound only" and similar are matched to the first word of the platform name. When a
  stretch is named and the text says nothing about the rest of the line, the rest is taken as Good
  Service. Known limits: "clockwise" and "anticlockwise" on the Circle are not matched to platforms and
  count for the whole line; "Heathrow Terminals" matches Terminals 2 & 3 only. On day 1 every text
  was read, and the station's status differed from the line's for Bakerloo 44.1% of usable errors,
  Metropolitan 32.1%, District 12.2%, Central 2.8%, Jubilee 1.2%. 702 usable errors (Bakerloo 220,
  Jubilee 374, Metropolitan 108) were at stations inside a "No service" stretch, so TfL was still
  showing trains there.
- **Update 2026-12-09 (a "No service" stretch at the end of the line) [AI-expanded]:** a named end
  of a "No service" stretch is left out because trains still turn there, unless it is the end of the
  line, where no train can turn beyond it; then it has no service too. On day 2 the Bakerloo text "No
  service between Elephant & Castle and Lambeth North while we respond to a fire alert. GOOD SERVICE on
  the rest of the line." named two neighbouring stations, so with both ends left out nothing was
  covered, the text counted as unread, and 4,723 usable errors took the line's "Part Suspended". Now
  Elephant & Castle has no service and the rest of the line takes what the text says for it (Good
  Service here; Severe Delays when the text says "SEVERE DELAYS on the rest of the line"). Day 1 is
  unchanged: no usable errors were made at Harrow & Wealdstone while it was suspended.

## D-058: The timetable baseline uses every station's own timetable, fetched daily
- **Date:** 2026-12-09 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The published timetable for SQ5 (D-029) is each station's own timetable
  (`/Line/{id}/Timetable/{stopId}?direction=inbound` and `outbound`) for every station on every line,
  fetched once a day on the VPS by a small script run by cron, separate from the logger, from
  9 December. The end-of-line timetables that `Timetable.java` saves every day (D-045) are kept, to show
  when TfL changes a timetable. Day 1 (8 December) has no station timetables and is left out of SQ5
  only, leaving 13 of the 14 days.
  - **Schedules:** each date takes the schedule whose name covers its weekday (Monday - Thursday,
    Monday - Friday, Friday, Saturday (also Good Friday), Saturdays and Public Holidays, Sunday, and
    Tuesdays, Wednesdays and Thursdays on the Piccadilly); a name not on the list is counted and
    reported. Hours past 24 belong to the next morning (a schedule runs from about 03:00 to 03:00).
  - **Next train:** at each moment (each new TfL response), for each station and direction, three
    answers to "when does the next train arrive?": TfL's soonest prediction for a train that has not
    arrived yet (only predictions naming their trip's destination, D-055); the first timetabled train
    at or after the moment, taking the published minute as it is; and the first inferred arrival after
    the moment, which is the real answer. A moment is kept if that arrival's bracket is 60 s or less
    (D-051) and it comes within 30 minutes. The direction is the one of the route the train's trip
    follows, because TfL's direction field fails on the Circle and the Waterloo & City (step 17).
    Errors are reported by line and time band (D-049).
  - **After timetable (D-029):** a train arriving after its station's last timetabled train of the
    day, and before 10 minutes ahead of the next day's first, is labelled "after timetable"; these are
    reported separately and left out of the SQ5 table.
- **Alternatives considered:** the timetable built from the two ends of each line (the plan in D-029)
  with a note that some lines are incomplete; the ends plus every station where trains start (turn-back
  stations and depots); every station once, then again only when an end file changes; reading each
  published minute as its midpoint (+30 s);
  counting a train timetabled for the current minute as still due; using the 9 December station
  timetables for 8 December as well.
- **Reasoning:** **[AI-expanded]** A timetable fetched at a line's end lists only trains that start
  there, so every train that starts part-way along the line is missing. Measured by the AI on day 1
  (07:00 to 10:00): on the Central line the end timetables give 3,300 train calls at its stations, the
  stations' own timetables 4,790, and 4,107 arrivals were inferred; at Notting Hill Gate eastbound
  between 07:00 and 08:00 the end timetables give 12 trains, the station's own 25, and 23 were
  inferred. On the Victoria and Northern lines the two sources agree within 2%. Comparing end
  timetables with inferred arrivals on all lines points to the same gap on the Hammersmith & City (50%
  more trains seen than timetabled), Central (24%) and Piccadilly (16%). The station timetables give
  the time at the station itself, so nothing has to be added up from journey times. The fetch is 768
  requests a day (384 stations, two directions), about 9 MB a day compressed. A terminus has no
  timetable for the direction its trains arrive in, so arrivals at a terminus have no timetable answer.
  On the prototype (8 December 00:00 to 10:05 with the 9 December station timetables, Victoria,
  Central and Northern), the timetable's median absolute error is 38.1, 84.4 and 61.8 s taking the
  minute as published, against 41.5, 76.9 and 53.2 s with +30 s and 68.2, 103.2 and 73.4 s counting
  the current minute as due. The choice moves the result by up to 30 s; taking the minute as published
  adds no assumption of my own, and the +30 s version is reported as a check. A train at the platform
  keeps a prediction of 0 seconds until it leaves; comparing that with the following train would
  charge TfL a whole gap between trains, so TfL's answer is its soonest train still to arrive. Some
  first trains reach a station up to 10 minutes before its first timetabled time (Central), which is
  why the after-timetable label stops 10 minutes before the first train. Ends plus turn-back stations
  would need about 100 to 150 requests a day instead of 768, but day 1 (a Tuesday morning) shows 55
  stations outside the ends where 3 or more trips started, a mix of real turn-backs (Queen's Park 39,
  Kennington 20, White City 15), depots (Northfields 14) and gaps in tracking (Leicester Square, Green
  Park); it has no evenings or weekends, and disruptions add false ones. A station's timetable also
  lists every train leaving it, not only those starting there, so trains passing a turn-back station
  would have to be matched by time and removed, where the end files were already a minute out. A
  missed start point loses trains without warning. Every station a day costs about 120 MB over 13
  days, about 0.5% of the collection (the database grows about 70 MB an hour), so I chose it as the
  safer option (2026-12-09). The 8 December data can only
  be compared with a timetable fetched a day later, which would assume nothing changed overnight;
  between 7 and 8 December the District and Piccadilly end timetables did change.
- **Effect on the research question:** none; SQ5 is answered on 13 days instead of 14.
- **Update 2026-12-22 (missing files and "Mondays"):** four station timetable files hold a TfL
  "Service Unavailable" web page instead of a timetable: Golders Green inbound (Northern) and
  Hammersmith inbound (Piccadilly) on 15 December, Waterloo inbound (Bakerloo) on 16 December, and Barons
  Court outbound (District) on 21 December. They are skipped, so that station and
  direction has no timetable answer that day; borrowing the day before's file would assume nothing
  changed overnight. "Mondays" (Piccadilly, 14 and 21 December) is added to the schedule names.
  **[AI-expanded]** Four files is about 0.04% of roughly 10,000. Without "Mondays", 99.4% of the
  Piccadilly's next-train moments on 14 December were labelled "after timetable" and would have been
  left out of SQ5 (measured by the AI on the files from my first, unfinished run).
- **Licence:** TfL Unified API data, already covered by L-01.

## D-059: The final copy is taken after the logger is stopped, straight from its database
- **Date:** 2026-12-09 · **Status:** DECIDED · **Decided by:** me
- **Decision:** After the window ends (22 December 00:00 UTC) I stop the logger, then run
  `bash data/pull.sh final`, which checks that the logger is stopped and that no unfinished save is
  left (`logger.db-journal`), and copies `logger.db` itself to `data/main.db`. Pulls during the
  collection keep the backup method (option B).
- **Alternatives considered:** also copying the raw files to the laptop each pull and deleting the
  copied days on the VPS; leaving it until 22 December.
- **Reasoning:** **[AI-expanded]** Measured on 9 December, about 44 hours in: 37.1 GB free of 49.7 GB,
  the database at 3.4 GB growing about 1.9 GB a day, raw files at 2.3 GB growing about 1.2 GB a day.
  At that rate raw files stop at 3 GB free (D-043) around 20 December, and the database fills the
  rest around 22 December 09:00, about 9 hours after the window ends. A backup copy needs the
  database's size free again (about 26 GB at the end), so the backup method stops working once free
  space falls below the database plus 5 GB, around 15 December. With the logger stopped nothing
  writes to the database, so a plain copy is safe and needs no space on the VPS.
- **Effect on the research question:** none.

## D-060: The track on the map comes from OpenStreetMap, with real curves
- **Date:** 2026-12-15 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The app draws each line, and places each train, on OpenStreetMap's track. Stations,
  their order and the list of stretches still come from TfL. A script cuts the track into one curve
  per stretch and direction, and the result is bundled in the app as one file for all 11 lines.
- **Alternatives considered:** TfL's own line shapes now, with real curves added after step 14 (Claude
  Code's suggestion, as less work before prot-01).
- **Reasoning:** The app shows trains moving through the tunnels, so the tunnels should be in the right
  place. **[AI-expanded]** Measured by the AI before my code ran: TfL's shapes are straight lines from
  station to station on all 11 lines, so trains would cut corners. OpenStreetMap has every line in both
  directions. Of the 754 stretches TfL lists (each direction counted), 750 have their own curve and 2
  (Central, Oxford Circus to Marble Arch) use the other direction's. The last 2 are the Metropolitan
  line through Willesden Green, which TfL lists on one route in one direction only; they are left out,
  and the direct Wembley Park to Finchley Road curve is there. Dropping points that move a curve by
  less than 2 m leaves about 8,200 points, about 212 KB.
- **Limits:** volunteers drew the tunnels, so their exact position is not guaranteed. Each station dot
  is the average of its stopping points on the track, so it can differ from TfL's station position.
- **Effect on the research question:** none; the track is only used for drawing.
- **Licence:** ODbL, L-25 in `docs/licences.md`.

## D-061: Lines that share track are drawn side by side, from their own file in the app
- **Date:** 2026-12-19 · **Status:** DECIDED · **Decided by:** me
- **Decision:** Where lines share track, the app draws them next to each other instead of on top of
  each other. A Python script works out the shifted lines once, for about 5 zoom levels, and saves
  them in their own JSON file bundled in the app, separate from `waylo/Resources/network.json`. The
  file holds only the shared stretches. It is made after step 12 (trains on the map), as part of
  step 14.
- **Alternatives considered:** putting the shifted lines inside `network.json` (Claude Code's first
  suggestion); sending them from the API.
- **Reasoning:** Seen on my iPhone, some lines looked completely missing, because the line drawn last
  covers the others. The zoom levels never change, so the shifted lines can be worked out once and
  shipped with the app; the API has nothing to do for them and only sends live trains and arrivals.
  **[AI-expanded]** A separate file keeps `network.json` as the real track, which is what train
  positions are worked out from (D-060), so `TubeNetwork.swift` and its tests do not change. More
  than one zoom level is needed because a gap that looks right on screen is a different number of
  metres at each zoom. Measured by the AI before my code ran: the Circle shares 34 of its 36
  stretches with other lines.
- **Consequences:** a train on a shared stretch has to be drawn on the shifted line too, or it would
  sit beside its own line. The new file is made from OpenStreetMap's track, so it has the same ODbL
  credit inside it (L-25).
- **Effect on the research question:** none; it only changes drawing.

## D-062: The station sheet has one card per line, and picking a direction zooms the map
- **Date:** 2026-12-26 · **Status:** DECIDED · **Decided by:** me
- **Decision:** This is the final design of the station sheet, made as a clickable mock-up before the
  code (link in `docs/design/wireframes.md`).
  - **The sheet:** one card per line at the station, with a border and header in the line's colour.
    Each card is split by direction, with the note and the next two trains, and the "TfL says" and
    "Likely" columns.
  - **Picking a direction:** the map zooms so that three stops either side of the station fit. The
    whole line stays bright and the other lines fade. Only those three stops either side have names
    and trains. Trains that have passed the station are fainter, and the sheet lists only the trains
    still coming, with where each one is. If none is within three stops, the next one is still listed.
  - **Tapping a train:** the sheet shows where it is going, where it is now (marked as estimated) and
    its next stops with both times (D-063).
  - **The straight strip (D-037) is dropped.**
- **Alternatives considered:** keeping the strip as well as the zoom; one coloured border around the
  whole sheet (does not work where a station has several lines: Oxford Circus has three and King's
  Cross six); highlighting only the seven stops, which made the line look as if it ended there.
- **Reasoning:** The zoomed map shows what the strip would have shown, where the trains are, so
  building both is the same thing twice, with prot-01 due on 10 January. I settled the final look now
  so that the sheet is built once. **[AI-expanded]** The cost is that stops close together in central
  London are more cramped than on an evenly spaced strip.
- **Consequences:** the sheet needs the platform table (`/v1/platforms`) to know the directions, so
  prot-01 has a fake one; a platform with no direction in its text shows the platform's name. Building
  order: cards, picking a direction, trains, tapping a train, which comes last because the app works
  without it. How three stops either side works where a line branches is decided in step 14.
- **Effect on the research question:** none; the two times are still shown side by side.
- **REVISED 2026-12-30:** the note ("usually about 1 min late") is not shown on the sheet. The "TfL says"
  and "Likely" columns already show the difference, so it was extra text on an already full card. `n`
  stays optional in the API contract, but the API does not need to send it.

## D-063: The trains route also sends each train's later stops
- **Date:** 2026-12-26 · **Status:** DECIDED · **Decided by:** me (suggested by Claude Code)
- **Decision:** In `GET /v1/lines/{line}/trains`, each train also has `nx`, the stops after its next
  one, up to five, each with the station and the time.
- **Alternatives considered:** the app asking for the arrivals of each later station and picking out the
  train by its number, which is up to five more requests for one tap.
- **Reasoning:** The card for a tapped train (D-062) shows when it reaches each stop, but the contract
  only had the next one. **[AI-expanded]** TfL's line arrivals already hold every station's predictions,
  so the API can fill `nx` from the copy it keeps, with no more calls to TfL. It is cheaper to add
  before the API is built.
- **Consequences:** `nx` is added to `map.json` when the trains are built. The payload gets bigger, so
  the "about 2 KB" in rule R4 is measured again once the route exists.
- **Effect on the research question:** none.


## D-064: The app always uses light mode
- **Date:** 2026-12-30 · **Status:** DECIDED · **Decided by:** me
- **Decision:** The map and the sheet are always light, whatever mode the phone is in. It is set once for
  the whole app (`UIUserInterfaceStyle` in `Info.plist` and `project.yml`).
- **Alternatives considered:** following the phone's setting, which is what I had until now.
- **Reasoning:** TfL's line colours are made for a white background. On the dark sheet the Northern line
  (black) and the Piccadilly line (dark blue) were nearly invisible as borders. **[AI-expanded]** Their
  contrast was 1.2 to 1 and 1.4 to 1 on the dark sheet, against 21 to 1 and 12.3 to 1 on white
  (measured by the AI from my colour values; 1 is invisible, 21 is the most possible). It also means
  every tester sees the same app, and there is one look to check instead of two.
- **Consequences:** the app is bright at night, even for people who use dark mode.
- **Effect on the research question:** none.

## D-065: Only interchanges get the big circle
- **Date:** 2027-01-01 · **Status:** DECIDED · **Decided by:** me (the problem was mine, the options were
  suggested by Claude Code)
- **Decision:** A station on two or more lines keeps the big white circle with a black ring. A station on
  one line gets a dot about half the size, with a ring in the line's colour. The tap area is the same
  for both.
- **Alternatives considered:** a notch like the one on TfL's map, and a plain white dot with no ring. I
  compared all three on a mock-up of my real tracks, at three zooms.
- **Reasoning:** Every station had the same big circle, so the map did not show where you can change
  line. **[AI-expanded]** 191 of the 272 stations (70%) are on one line (counted by the AI from my
  `network.json`). A notch has to be turned to match the track, and mine are real curves instead of
  TfL's straight lines. Zoomed out, the notches made the lines look spiky, and the plain dot looked like
  a gap in the line.
- **Consequences:** stations where two lines share the track, like Ruislip Manor, count as interchanges,
  because you can change there.
- **Effect on the research question:** none.
