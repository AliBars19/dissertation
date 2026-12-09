# Research question

This file keeps every version of the research question and the reason it changed.

## v0 (2026-10-13 draft)
> How accurate and how stable are TfL's live Tube arrival predictions, how does their error
> vary with prediction horizon, line, time of day and service status, and how reliably can
> actual arrivals be inferred from open data?


## v1 (2026-11-02)
> How accurate and stable are TfL's live Tube arrival predictions, and can a lookup-table
> correction built from logged open data reduce their error?

Wording drafted with Claude Code from my ideas, and I chose it from options (see
`docs/ai-use-log.md` and D-013).

### Sub-questions
- SQ1: How reliably can actual Tube arrival times be inferred from the position text in TfL's Unified API, when
  checked against hand-timed observations?
- SQ2: How do the error and stability of TfL's predictions vary with line, time
  of day and service status?
- SQ3: Does a lookup-table correction built from earlier logged data reduce prediction error on
  later held-out data, compared with TfL's original predictions?
- SQ4: How do London commuters who try the app rate its usefulness, and how far do they trust
  corrected times shown alongside TfL's?
- SQ5: How much more accurate are TfL's live predictions, and my correction, than the published
  timetable, at the same moments? (Added 2026-11-20, D-029.)

### Change since first writing v1
SQ1 originally named TrackerNet as the position source. Changed the same day after I dropped it (D-014).

SQ1 also named Darwin as a second check. Removed on 2026-11-05 (D-016).

SQ5 added on 2026-11-20, after the PDD, to compare against the published timetable (D-029). It is
numbered last so that SQ1 to SQ4 keep the numbers they have in the PDD.

### Hypothesis
- H1 (for SQ3): The correction reduces mean absolute error on held-out data, compared with TfL's
  original predictions.
  **REVISED 2026-12-09:** judged on the median absolute error, with the mean reported beside it, so
  that H1 is measured the same way as every other result (D-047, D-049).

## Definitions to pin down (each one becomes a decision in the log)
- [x] "Accurate": which error measure? Signed or absolute? Per prediction or per train? Median absolute
  and median signed error per prediction (D-047).
- [x] "Stable": how is wobble measured between successive predictions for the same train? Median change
  between fresh predictions, and the share over 60 s (D-047).
- [x] "Prediction horizon": minutes-to-arrival at the time the prediction was made? Yes, in bins up to
  over 30 minutes (D-047).
- [x] "Actual arrival": the inferred event from `currentLocation` (D-002, D-014), with what precision?
  The bracket midpoint (D-033); errors are measured only against brackets of 60 s or less (D-051).
  Pilot precision: median bracket 60 s at 30-second polling, 17.3 s from my stopwatch timings.
- [x] "Service status": which source, and at what granularity? TfL's `/Line/Mode/tube/Status`, saved
  every minute from 4 December 2026 (D-045).
