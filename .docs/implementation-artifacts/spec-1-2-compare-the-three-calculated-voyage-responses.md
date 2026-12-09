---
title: 'Compare the three calculated voyage responses'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '6427586ac402ec376bd04508571201923d7750fb'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The dashboard shows only the delay and affected departure; the planner cannot see how the current delay plays out for the three approved responses.

**Approach:** Add a pure domain calculator that returns one immutable `ComparisonResult` (three `ScenarioResult`s in PRD order) for the current valid delay under the approved cost model, and render all three side by side, labelled simulated, with half-up rounding only at presentation.

## Boundaries & Constraints

**Always:** Scenarios exactly "Keep 10 knots" (A–B 10), "Increase to 12.5 knots" (12.5), "Reduce to 100/11 knots on A–B" (exact `Fraction(100, 11)`); B–C 10 knots; PRD order. Fuel/day = `12 × (v/10)^3` t, prorated over 24 h; berth wait 1 t/day; USD 600/t; 12-hour stay at B before B–C. Window opening inclusive, closing exclusive; early arrival waits for opening; arrival at/after closing waits for next listed window. Per-leg 8–13 knots inclusive; out-of-range is infeasible (error), never clamped. Keep `Fraction` through calculation; round half-up only in presentation (ETA to minute, fuel 3 decimals, cost to cents). Recompute every request from the immutable fixture and current delay (AD-7 field types). Domain stays Flask-free; dependencies presentation → application → domain.

**Never:** Recommendation, explanation, AI, new/derived speeds, user-defined scenarios, window-arrival promises (no "meets window"/"on time" text for any scenario), departure-delay or port-stay fuel, port fees, demurrage, other commercial costs, persisted state, new dependencies, or edits to the existing `.venv`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Default GET | No delay | Delay 0; three scenarios (ETA B 3 June 12:00 / 3 June 00:00 / 3 June 18:00; wait 0 / 6 / 12 hours). | None |
| 6-hour oracle | 360 | Matches PRD FR-5 6-hour table incl. A–B/wait/B–C/total fuel, cost, ETA C. | None |
| 12-hour baseline | 720 | Matches FR-5 table: 45.250 t USD 27,150.00; 61.875 t USD 37,125.00; 39.793 t USD 23,876.03; ETA C 6 June 00:00 / 5 June 06:00 / 6 June 00:00. | None |
| Window boundaries | 359 / 360 / 361 (Keep 10) | ETA B 3 June 17:59 / 18:00 / 18:01; wait 0 / 12 h / 11 h 59 min. | None |
| Speed limit | Leg speed 8, 13 vs 7.99, 13.01 (direct domain call) | 8 and 13 accepted; outside raises. | Never clamped |
| Invalid delay | As Story 1.1 | Error; no comparison rendered. | 400, unchanged from 1.1 |
| Repeated edits | 720 → 360 → 0 → 720 | Final `ComparisonResult` equals the first 720 result. | No stale/cumulative values |

### Decision

The default view (no delay submitted) shows the comparison for 0 minutes, extending the approved Story 1.1 UX decision that 0 is the initial current delay.

</frozen-after-approval>

## Code Map

- `src/voyageai/domain/sample_voyage.py` -- sole fixture owner (`SAMPLE_VOYAGE`, legs 600/300 nm, B windows, `affected_departure` validates delay). Add only fixture data the model needs (12-hour stay at B); do not duplicate fixture values elsewhere.
- `src/voyageai/application/open_sample.py` -- `SampleVoyageView`/`open_sample`; extend with the comparison. Keep `sample_voyage()`.
- `src/voyageai/presentation/routes.py` -- `format_time`, `format_number` (float output; must not render `100/11` as a float); route passes view to template.
- `src/voyageai/templates/dashboard.html` -- add comparison inside the non-error result branch.
- `tests/web/test_dashboard.py:49` -- Story 1.1 asserts initial page lacks "scenario", "12.5", "9.09", "fuel"; replace with comparison assertions (keep "recommend" absent).
- `tests/domain/test_voyage.py:55` -- subprocess Flask-not-loaded check; extend to the new domain module.

## Tasks & Acceptance

**Execution:**
- [x] `src/voyageai/domain/sample_voyage.py` -- add the 12-hour B stay to the fixture -- fixture stays single-owned.
- [x] `src/voyageai/domain/scenarios.py` -- frozen `ScenarioResult` (id, label, A–B/B–C speed, ETA B/C, wait minutes `int`, A–B/B–C sailing, wait and total fuel, cost as `Fraction`) and `ComparisonResult` (delay, 3-tuple); `compare_scenarios(delay_minutes)` plus per-leg feasibility check -- pure domain model.
- [x] `src/voyageai/application/open_sample.py` -- add `comparison` to the view -- one request, one comparison.
- [x] `src/voyageai/presentation/formatting.py` (move `format_time`/`format_number` here from `routes.py`), `routes.py` -- exact half-up formatters for ETA, wait ("12 hours", "11 hours 59 minutes", singular "1 hour"/"1 minute"), fuel ("45.250 tonnes"), cost ("USD 27,150.00"), speed ("100/11 knots (about 9.09)").
- [x] `src/voyageai/templates/dashboard.html` -- one table: scenario, A–B speed, ETA B, berth wait at B, ETA C, total modelled fuel, simulated fuel cost; note B–C stays 10 knots and figures are simulated, illustrative, exclusions listed.
- [x] `tests/domain/test_scenarios.py`, `tests/web/test_formatting.py`, `tests/web/test_dashboard.py`, `tests/domain/test_voyage.py` -- cover the matrix, FR-3 0/6/12-hour boundary table, exact types, immutability, half-up rounding, 0-delay through 720 waits defined, Flask-free domain.

**Acceptance Criteria:**
- Given a valid delay, when the dashboard renders, then all three scenarios appear together in PRD order with exact labels and all six AC fields, labelled simulated.
- Given any valid delay 0–720, when compared, then every scenario has a defined wait using the two listed windows and the domain returns exact `Fraction`/`datetime`/`int` types per AD-7.
- Given the domain is imported without Flask, when tests call `compare_scenarios` directly, then results match the oracles and `flask` is not loaded.

### Review Findings

Separate code review, full mode (2026-12-09; range `6427586..79e1296`; layers: Blind Hunter, Edge Case Hunter, Verification Gap, Acceptance Auditor — none skipped or failed; Verification Gap reported no gaps; Acceptance Auditor reported no AC violations).

- [x] [Review][Patch] Comparison intro says "1 minutes" for a 1-minute delay (`low`, blind-hunter) [src/voyageai/templates/dashboard.html:84]
- [x] [Review][Patch] `_fixed` duplicates the half-up formula instead of calling the exported, tested `round_half_up` (`low`, blind-hunter) [src/voyageai/presentation/formatting.py:33]
- [x] [Review][Defer] Story 1.1 "Current delay: 1 minutes" has the same plural defect [src/voyageai/templates/dashboard.html:75] — deferred: pre-existing (Story 1.1), not introduced by this change. Resolved 2026-12-09 at the user's request together with the Story 1.2 patch (shared `format_minutes`).

**Rejected:**

- `low` BH2/AA4 — Spec `status: 'done'` vs sprint `review`: the review workflow sets both statuses at completion; the fix edits the spec under review.
- `false` BH2 (BH11 note) — Earlier triage note about spec/sprint being outside the diff; fix edits the spec under review.
- `low` BH3 — Verification command hardcodes a personal environment path and the ports differ (5057/5000); fix edits the spec under review.
- `low` BH5 — `test_every_valid_delay_has_defined_wait` accepts any B window: the 0/6/12-hour and boundary oracles pin exact waits, including second-window cases (e.g. 360 Keep → 720 min), so a wrong-window bug would fail the suite.
- `low` BH6 — Opening edge at minus one minute (Increase at 359 → 1 minute) is untested: the opening edge itself is pinned (360 Increase → 3 June 06:00, wait 0), `max(opens − eta, 0)` has no off-by-one path, and the matrix specifies only the closing-edge cases.
- `false` BH7 — 0-delay fuel and cost in the web test have no source: they follow from the approved model (spec Design Notes); fix edits the spec under review.
- `false` BH8/AA5 — Fuel breakdown not shown: the spec's table columns list only total fuel; the components are verified in the domain (`test_six_hour_oracle`).
- `false` BH9 — `stay_at_b` is named after one port: the spec specifies "12-hour stay at B" for the single fixture; no caller diverges.
- `low` BH10 — No docstrings on `ScenarioResult`/`ComparisonResult`: the typed fields and the module docstring already state exact, unrounded values; no harm named.
- `false` BH11 — "0 hours" for no wait: matches the spec matrix wording ("wait 0 / 6 / 12 hours").
- `false` BH12 — Formatters are passed one by one to `render_template`: a design preference with no named harm.
- `false` EC1 — Negative/non-int `places`: every caller passes the literal 2 or 3.
- `false` EC2 — Float into formatters: every caller passes a domain `Fraction`/`int` (already rejected as EC5 in build review).
- `false` EC3 — Non-int `format_wait`: `berth_wait_minutes` is always `int` (AD-7, tested).
- `false` EC4 — Negative half-step rounds toward +∞: no negative value is produced, and the spec defines half-up as `floor(x·10ⁿ + ½)`.
- `low` AA1 — Template restates cost-model constants: the same issue as build-review BH1, rejected for the same reason.
- `low` AA2 — Hyphen instead of en dash in the "A-B speed" header: the same issue as build-review BH10, rejected for the same reason.
- `false` AA3 — A float speed is rejected by the type check, not the range check: the behaviour is correct, and the range path is tested with `Fraction(799, 100)`.

## Implementation Notes

- Reuse the Story 1.1 environment; no `uv sync`, lock change, or dependency install is needed.
- 2026-12-09: Implemented as specified. Scenario IDs chosen: `keep_10`, `increase_12_5`, `reduce_100_11`. `format_time`/`format_number` moved to `presentation/formatting.py`; `format_number` now renders exact text (never float). Arrival after the last B window or a non-whole-minute time raises `ValueError` (unreachable for 0–720, exhaustively tested).
- Verification: `uv run --locked python -m unittest discover -s tests` with the external `UV_PROJECT_ENVIRONMENT` — 45 tests OK after review patches; `uv.lock` and `.venv` unchanged. App started on 127.0.0.1 (port 5057, debug off) for a manual check: 720 shows the FR-5 table, `delay=abc` returns 400 with no comparison.

- 2026-12-09 code review: patches applied — new `format_minutes` (singular/plural) used for both delay texts in the template; `_fixed` now rounds through `round_half_up`. The Story 1.1 test that asserted "1 minutes" was corrected. 46 tests OK in the external `UV_PROJECT_ENVIRONMENT`; `uv.lock` and `.venv` unchanged.

## Spec Change Log

## Review Triage Log

Build review, iteration 0 (2026-12-09; layers: Blind Hunter, Edge Case Hunter, Verification Gap — none skipped or failed; Verification Gap reported no gaps):

- `low` (patch) BH2 — `test_every_valid_delay_has_defined_wait` accepts any listed window, not only port B; direct test correction.
- `low` (patch) BH3 — Comparison web tests match literal template indentation; Stories 1.3/1.4 will edit this template, so whitespace-normalise the match.
- `false` EC1/BH7 — Unhandled `ValueError` → 500: unreachable for 0–720 (exhaustive `test_every_valid_delay_has_defined_wait`); loud failure on an unreachable fixture change is correct.
- `false` EC2/EC3/EC4 — Leg count ≠ 2, no B windows, overlapping windows: the immutable fixture has two legs and two disjoint B windows.
- `false` EC5 — Float into `format_number`: every caller passes fixture/domain `Fraction`/`int`.
- `false` EC6/BH6 (negative rounding) — No negative fuel, cost or wait is produced; `format_wait` guard is a defensive extra.
- `low` (rejected) BH6 (rest) — Missing tests for `format_wait(-1)`, `Fraction(1, 8)`, millions grouping; unlikely to be met, adds tests for unreachable paths.
- `false` EC7 — Shared B-C sentence reads `scenarios[0]`: B-C speed is the same fixture leg for all three by design.
- `false` EC8/BH4 — `format_number` change for Story 1.1 output: all Story 1.1 values (600, 300, 10) are integers; output unchanged (Story 1.1 tests pass).
- `low` (rejected) BH1 — Template prose restates cost-model constants; approved fixed model, fix adds template inputs.
- `false` BH5 — Sub-minute ETA rounding contradiction: all ETAs are whole minutes for the fixed speeds and integer delays.
- `false` BH8 — No C berth window exists (both windows are at B); sample-only scope is intended.
- `false` BH9 — Duplicate `affected_departure` call/delay field: both derive from the same argument in one call; no drift possible.
- `low` (rejected) BH10 — En dash only in the PRD-exact label; Story 1.1 headers keep the hyphen; cosmetic, fix touches Story 1.1 tests.
- `false` BH11 — Spec/sprint status excluded from the review diff by workflow design.

## Design Notes

ETA B = departure + A–B distance/speed; wait = 0 if open ≤ ETA B < close, else next `opens` − ETA B; ETA C = ETA B + wait + stay + B–C time. Half-up: `floor(x × 10^n + 1/2)` on the `Fraction`, never via `float`. 12-hour Reduce check: `33000/1331 + 15 = 52965/1331` t → cost USD 23,876.03.

## Verification

**Commands:**
- `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10" && uv run --locked python -m unittest discover -s tests` -- expected: all tests pass, existing `.venv` untouched.
- Same export, then `uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- expected: debug off; comparison visible.

**Manual checks:**
- Delays 0, 360, 720 and an invalid value render correct tables / no table.
