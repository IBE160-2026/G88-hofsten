---
title: 'Show the deterministic recommendation and reliable fallback'
type: 'feature'
created: '2026-12-10'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The dashboard compares the three responses but names no policy-selected scenario and gives no explanation, so the planner gets no guidance when live AI is unavailable (always, until Story 1.4).

**Approach:** Add a pure domain recommendation policy returning a typed `RecommendationResult`, and an application fallback that picks the canonical mock at exactly 720 minutes and a rule-based explanation built only from current results at 0–719. A minimal, injectable explanation port lets tests make it report failure; in 1.3 every port outcome yields the same current fallback. Render the selected scenario (from the result, never from prose) and the labelled explanation below the comparison.

## Boundaries & Constraints

**Always:** Policy per FR-6/AD-5: reference = current Keep 10 knots unrounded ETA C; eligible = ETA C ≤ reference; lowest unrounded `fuel_cost_usd`; tie → earliest unrounded ETA C. Labels verbatim: "Predefined mock — not a live AI explanation" / "Rule-based fallback — not a live AI explanation". Mock copy verbatim from `mock-12-hour.md` (typographic quotes, en dash). Rule-based numbers are only current `ScenarioResult` values rendered with the existing Story 1.2 formatters, so each matches a table cell. Scenarios are named by their exact `label` (as in the table's row header); any speed shown uses `format_speed` exactly as the table's A-B speed column ("100/11 knots (about 9.09)"); the exact `Fraction(100, 11)` stays internal, never a decimal-only, float or re-rounded form. Both explanations: time and cost trade-offs, the earlier-arriving costlier eligible option, simulated/model limitations, charter-party/laytime/demurrage/emissions as checks (not assessed risks), planner decides — all in text. Comparison stays visible. Domain stays Flask-free; dependencies presentation → application → domain.

**Never:** Live AI, provider adapter, live-explanation rendering, draft validation, SDK, API-key reading, network (Story 1.4). Differences, percentages, savings, risk scores or other derived numbers in rule-based text. Recommendation inferred from text. Persisted/cached explanation state. Changes to the calculation model, `ComparisonResult`/`ScenarioResult`, new dependencies, `uv.lock` or `.venv` edits. Operational actions.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Default / 0 | No delay or 0 | Selected Keep 10 knots; rule-based; Increase named as earlier but costlier; Reduce named as not eligible (arrives after reference). | None |
| 359 / 360 | Policy switch | 359 → Keep 10 knots; 360 → Reduce to 100/11 knots on A–B. | None |
| 6-hour | 360 | Rule-based; selected Reduce; all three eligible; Increase earlier but costlier. | None |
| Baseline | 720 | Exact canonical mock + its label; selected Reduce; no rule-based text. | None |
| 719 | Non-baseline edge | Rule-based, not mock. | None |
| Tie-break | Synthetic `ComparisonResult`, equal eligible costs | Earliest ETA C wins; ETA-C-later scenario never selected even if cheapest. | None |
| Invalid delay | As Story 1.1 | No comparison, recommendation or explanation. | 400, unchanged |
| Repeated edits | 720 → 360 → 0 → 720 | Each page shows only its own delay's explanation; final equals first. | No stale text |
| Port failure | Injected failing port; 720 and 360 | 720 → exact mock; 360 → rule-based for 360; comparison visible; same output as with no port. | Failure caught at the port call only |
| Port failure, delay change | Failing port; 720 then 360 | 360 page shows no 720 explanation text. | No stale text |
| Port returns a value | Fake port returning any object | Treated as no valid live explanation (1.3 has no draft validation) → current fallback. | None |
| Invalid delay, port set | `delay=abc` with port | Port not called; no comparison/explanation. | 400 |

### Decisions (2026-12-10, user)

- **Minimal explanation port in Story 1.3 (Option B).** Rationale: fulfil the original epic AC 5 ("the explanation port reports failure") in this story rather than move part of it to Story 1.4. Scope: one application-level port interface, injectable through `create_app`, default none. No AI, API key, external call, provider adapter or dependency. In 1.3 every outcome (no port, exception from the port, any returned value) yields the current fallback; accepting and rendering a live draft is Story 1.4.
- **Explicit TDD (Red–Green–Refactor).** For each behaviour: write the test first, run it and observe it fail for the expected reason (Red); write the minimum code to pass (Green); refactor with the suite green. Record observed results per cycle in Implementation Notes: test name(s), command, outcome (failed/errored/passed, counts, failure reason).
- **Full regression.** Run the whole suite (not a subset) after every Green and Refactor and at the end; all 46 pre-existing tests must keep passing, and an existing test is changed only where this spec names it. Record final counts.
- **Speed display consistency (approval clarification).** Speeds and scenario labels in the explanation use exactly the table's Story 1.2 formats; `Fraction(100, 11)` stays exact internally (see Always).
- **Process.** Approve and stop after spec approval; implement in a separate `bmad-build` session; after implementation and the user's manual browser test, run a separate `bmad-code-review` before `done`.

</frozen-after-approval>

## Code Map

- `src/voyageai/__init__.py` -- `create_app()`; add optional `explanation_port=None`, stored on the app (e.g. `app.extensions`) for the route. Keep Flask imported inside the factory.
- `src/voyageai/domain/scenarios.py` -- `ComparisonResult`/`ScenarioResult` (ids `keep_10`, `increase_12_5`, `reduce_100_11`). Read only.
- `src/voyageai/application/open_sample.py` -- `SampleVoyageView`/`open_sample`; add `recommendation` and `explanation`, one of each per request.
- `src/voyageai/presentation/formatting.py` -- reuse `format_time`, `format_wait`, `format_cost`; no new number formats.
- `src/voyageai/presentation/routes.py` -- passes view and formatters to the template.
- `src/voyageai/templates/dashboard.html` -- add the recommendation/explanation section inside `{% if not error %}`, after the comparison.
- `tests/web/test_dashboard.py:58` -- `assert_comparison` forbids "recommend" page-wide; narrow that one phrase to the comparison section (keep "meets window"/"on time" page-wide). The only sanctioned change to an existing assertion.
- `tests/domain/test_voyage.py:55,68` -- Flask-free checks; extend to the new domain module.
- `.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/mock-12-hour.md` -- canonical mock source (tracked).

## Tasks & Acceptance

**Execution (each task test-first per the TDD decision):**
- [ ] `src/voyageai/domain/recommendation.py` + `tests/domain/test_recommendation.py` -- frozen `RecommendationResult` (delay_minutes, selected_id, reference_id, eligible_ids) and `recommend(comparison)`; tests for 0/359/360/720, all 0–720 (0–359 Keep, 360–720 Reduce), synthetic tie-break and later-but-cheapest, immutability.
- [ ] `src/voyageai/application/explanation.py` + `tests/application/test_explanation.py` (with `__init__.py`) -- `ExplanationSource` (MOCK, RULE_BASED) with exact labels; mock text as constants; frozen `FallbackExplanation` (source, label, typed scenario references: selected, reference, earlier-but-costlier eligible, ineligible); `fallback_explanation(comparison, recommendation)` picks mock iff delay == 720 and rejects mismatched delays; tests incl. mock text equal to the file's blockquote (Markdown markers stripped).
- [ ] `src/voyageai/application/explanation.py` (port) -- `ExplanationPort` Protocol: `explain(comparison, recommendation)`; `resolve_explanation(comparison, recommendation, port)` calls the port only when set, catches exceptions from that call alone (calculation errors stay uncaught), and returns `fallback_explanation(...)` in every 1.3 case; tests with fakes that raise and that return a value.
- [ ] `src/voyageai/application/open_sample.py` -- `open_sample(delay, explanation_port=None)`; add recommendation and explanation to the view; repeated-edit test in `tests/domain/test_voyage.py`.
- [ ] `src/voyageai/__init__.py`, `routes.py`, `src/voyageai/templates/dashboard.html` + `tests/web/test_dashboard.py` -- inject port via `create_app`; route passes it only for valid delays; "Policy-selected scenario" line from `recommendation.selected_id`; explanation section with source label as text; rule-based sentences per Design Notes; web tests (Flask test client, failing fake) for matrix rows, label, comparison visibility, every rule-based number, scenario label and speed string present verbatim in the table, no stale text.
- [ ] `tests/domain/test_voyage.py` -- Flask-free checks cover `voyageai.domain.recommendation`.

**Acceptance Criteria:**
- Given any valid delay, when the page renders, then exactly one explanation appears with its exact source label, and the selected scenario shown equals `recommend(comparison).selected_id`.
- Given a rule-based explanation, when its text is read, then it contains no number absent from the current table and states time and cost trade-offs, limitations, checks and planner authority.
- Given the domain is imported without Flask, when tests call `recommend`, then `flask` is not loaded.
- Given implementation is complete, when Implementation Notes are read, then each TDD cycle shows an observed Red and Green result, and the final full-suite run passes.

## Design Notes

Rule-based golden example (delay 0; values come from the result objects):
> **Rule-based fallback — not a live AI explanation**
> **Policy-selected scenario: Keep 10 knots.** Using “Keep 10 knots” as the ETA-at-C reference (5 June 06:00), VoyageAI's predefined priority rule considers only scenarios arriving at C no later, then chooses the lowest unrounded simulated fuel cost, breaking any tie by earliest ETA at C. Keep 10 knots arrives at C at 5 June 06:00 after a berth wait at B of 0 hours, with a simulated fuel cost of USD 27,000.00. Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost of USD 37,275.00. Reduce to 100/11 knots on A–B is not eligible: it arrives at 6 June 00:00, later than the reference, although its simulated fuel cost is USD 24,176.03.
> Figures are simulated and illustrative, not commercial estimates. Charter-party speed terms, laytime and demurrage, emissions and other operational factors are not assessed; check them separately. The voyage planner makes the final decision.

Omit the "earlier" or "not eligible" sentence when it has no scenario. `FallbackExplanation` holds `ScenarioResult`s, not strings; rounding stays in presentation.

**Story 1.4 handoff (failure handling):** 1.4 keeps `ExplanationPort` and `resolve_explanation`, adds a provider adapter implementing the port, `ExplanationDraft` validation and live rendering. `fallback_explanation(comparison, recommendation)` stays unchanged and is used when the key is missing (no port wired), the request fails or times out (finite deadlines, no retries), or the draft is missing, malformed, contradictory, numeric or recommends another scenario. The comparison stays visible. 1.4 tests extend the 1.3 fakes to missing key, timeout and nonconforming output at 720 and one non-baseline delay (FR-7, AD-6).

## Verification

**Commands:**
- `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10" && uv run --locked python -m unittest discover -s tests` -- full suite; expected at the end: all pass (46 existing + new); `uv.lock`, `.venv` unchanged.
- Same export, then `uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- expected: debug off.

**Manual checks (user, before `bmad-code-review`):**
- 0, 359, 360, 720 and an invalid value: correct selection, label and explanation; none for invalid.

## Implementation Notes

## Spec Change Log

## Review Triage Log
