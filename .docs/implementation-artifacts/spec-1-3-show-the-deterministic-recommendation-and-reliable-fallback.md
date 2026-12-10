---
title: 'Show the deterministic recommendation and reliable fallback'
type: 'feature'
created: '2026-12-10'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
baseline_commit: '53194857b239d8b2ee5385f8cc23f23b9992ef05'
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
- [x] `src/voyageai/domain/recommendation.py` + `tests/domain/test_recommendation.py` -- frozen `RecommendationResult` (delay_minutes, selected_id, reference_id, eligible_ids) and `recommend(comparison)`; tests for 0/359/360/720, all 0–720 (0–359 Keep, 360–720 Reduce), synthetic tie-break and later-but-cheapest, immutability.
- [x] `src/voyageai/application/explanation.py` + `tests/application/test_explanation.py` (with `__init__.py`) -- `ExplanationSource` (MOCK, RULE_BASED) with exact labels; mock text as constants; frozen `FallbackExplanation` (source, label, typed scenario references: selected, reference, earlier-but-costlier eligible, same-time-costlier eligible, later eligible, ineligible); `fallback_explanation(comparison, recommendation)` picks mock iff delay == 720 and rejects mismatched delays; tests incl. mock text equal to the file's blockquote (Markdown markers stripped).
- [x] `src/voyageai/application/explanation.py` (port) -- `ExplanationPort` Protocol: `explain(comparison, recommendation)`; `resolve_explanation(comparison, recommendation, port)` calls the port only when set, catches exceptions from that call alone (calculation errors stay uncaught), and returns `fallback_explanation(...)` in every 1.3 case; tests with fakes that raise and that return a value.
- [x] `src/voyageai/application/open_sample.py` -- `open_sample(delay, explanation_port=None)`; add recommendation and explanation to the view; repeated-edit test in `tests/domain/test_voyage.py`.
- [x] `src/voyageai/__init__.py`, `routes.py`, `src/voyageai/templates/dashboard.html` + `tests/web/test_dashboard.py` -- inject port via `create_app`; route passes it only for valid delays; "Policy-selected scenario" line from `recommendation.selected_id`; explanation section with source label as text; rule-based sentences per Design Notes; web tests (Flask test client, failing fake) for matrix rows, label, comparison visibility, every rule-based number, scenario label and speed string present verbatim in the table, no stale text.
- [x] `tests/domain/test_voyage.py` -- Flask-free checks cover `voyageai.domain.recommendation`.

**Acceptance Criteria:**
- Given any valid delay, when the page renders, then exactly one explanation appears with its exact source label, and the selected scenario shown equals `recommend(comparison).selected_id`.
- Given a rule-based explanation, when its text is read, then it contains no number absent from the current table and states time and cost trade-offs, limitations, checks and planner authority.
- Given the domain is imported without Flask, when tests call `recommend`, then `flask` is not loaded.
- Given implementation is complete, when Implementation Notes are read, then each TDD cycle shows an observed Red and Green result, and the final full-suite run passes.

### Review Findings

Code review 2026-12-10 (`bmad-code-review`, full mode; range `53194857b239d8b2ee5385f8cc23f23b9992ef05..e22ff571f6637732fbfcf0c5cf90b438c74b9dfc`; layers: Blind Hunter, Edge Case Hunter, Verification Gap, Acceptance Auditor — none failed). Acceptance Auditor: no AC, matrix, Always or Never violation. Verification Gap: no gaps. 27 raw findings → 1 decision-needed, 2 patch, 0 defer, 24 rejected.

- [x] [Review][Decision] Rule-based sentence "considers only scenarios arriving at C no later" has no comparator — PRD FR-7 (`prd.md:193`) reads "no later than that reference"; the code matches both approved golden examples verbatim, so changing it means amending the Design Notes golden examples (0 and 360), the template sentence and `GOLDEN_0`/`GOLDEN_360` together (e.g. "… arriving at C no later than the reference, …"). Low severity; met on every rule-based page (0–719). Raised by Acceptance Auditor and the open item in `issues.md`. **Resolved 2026-12-10 (user approved option 1):** wording changed in template, both golden examples and `GOLDEN_0`/`GOLDEN_360`; developer note moved out of the 360 blockquote. See Spec Change Log.
- [x] [Review][Patch] Number-provenance check uses substring match on joined table text [tests/web/test_recommendation_view.py:213] — short or bare numbers (e.g. a derived "6" or "18") pass if they occur anywhere in any cell; compare each `NUMBER` token against the set of `NUMBER` tokens found in the table cells.
- [x] [Review][Patch] Wrong comment in `test_later_eligible_group` [tests/application/test_explanation.py] — says Reduce is "equal to reference", but the test sets Reduce 2 h earlier than the reference; and Increase (1 h earlier) is later than the selected scenario, not "later" in general. Correct the comment.

**Rejected**
- (BH-1, VG-other, AA-1) Developer note "`FallbackExplanation` holds `ScenarioResult`s …" ended up inside the 360 golden blockquote — low, real (introduced by the loop-1 Design Notes amendment); fix edits the spec under review → rejected by rule; can be corrected editorially together with the Decision above if approved.
- (BH-2) Code Map/task list omit new files — fix edits the spec under review.
- (BH-3) No closing review state; `in-review` vs `review` — false: BMAD uses spec `in-review` / sprint `review` by design; this review sets the final state.
- (BH-4) Implementation Notes heading levels / iteration-0 note outdated — fix edits the spec under review; iteration 0 is labelled reverted.
- (BH-5) "is also eligible but arrives later" sentence never rendered in a test — false: `later_eligible` is empty for every delay 0–720 (checked 721 delays); unreachable on any page.
- (BH-6) Untested validation branches / check order in `fallback_explanation` — false: inputs come from `recommend` over the same comparison; the branches are unreachable.
- (BH-8) `_Section` test parser miscounts depth on void tags — low: latent (no void tag inside parsed sections); fix adds a guard; not met in everyday use.
- (BH-10) Template re-looks-up the selected label — false (carried #23): unknown id raises in `fallback_explanation` before render.
- (BH-11) Duplicated test fixtures/constants — low (carried #26): a PRD path rename fails loudly in both files; refactor-sized fix.
- (BH-12) `test_holds_scenario_results_not_strings` skips `selected`/`reference` — false: a string there breaks `e.selected.label` and every web golden test.
- (BH-13) `.explanation` CSS duplicates `.result` — false: no named harm; independent styling is acceptable.
- (EC-14/15/16) `fallback_explanation` does not re-validate later-cheaper, ineligible ETA or `reference_id` — false (carried #19): guaranteed by `recommend`; unreachable.
- (EC-17, AA-4) Mock chosen by delay alone — false (carried #17): 720 table values equal the mock; selection at 720 is tested; spec says mock iff 720.
- (EC-18) "arrives earlier"/"higher" with identical rounded values — false: no display collision on any of 721 delays.
- (EC-19) "although its … cost is" when ineligible is not cheaper — false: every ineligible scenario is cheaper than the selected one on all 721 delays.
- (EC-20) `StopIteration` without `keep_10` — false (carried #18): unreachable.
- (EC-21/22) No timeout / no logging around `port.explain` — false (carried #20): no port wired in 1.3; finite deadlines are the Story 1.4 handoff.
- (AA-3) Selected scenario stated twice — false: both the Task line and the golden example require it.

## Design Notes

Rule-based golden example (delay 0; values come from the result objects):
> **Rule-based fallback — not a live AI explanation**
> **Policy-selected scenario: Keep 10 knots.** Using “Keep 10 knots” as the ETA-at-C reference (5 June 06:00), VoyageAI's predefined priority rule considers only scenarios arriving at C no later than the reference, then chooses the lowest unrounded simulated fuel cost, breaking any tie by earliest ETA at C. Keep 10 knots arrives at C at 5 June 06:00 after a berth wait at B of 0 hours, with a simulated fuel cost of USD 27,000.00. Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost of USD 37,275.00. Reduce to 100/11 knots on A–B is not eligible: it arrives at 6 June 00:00, later than the reference, although its simulated fuel cost is USD 24,176.03.
> Figures are simulated and illustrative, not commercial estimates. Charter-party speed terms, laytime and demurrage, emissions and other operational factors are not assessed; check them separately. The voyage planner makes the final decision.

Every eligible scenario other than the selected one is mentioned exactly once, in this order after the selected scenario's sentence (amended 2026-12-10, review loop 1):
- earlier than the selected ETA C: "<label> arrives earlier, at <ETA C>, but has a higher simulated fuel cost of <cost>." (as in the example above);
- same ETA C as the selected: "<label> arrives at the same time, at <ETA C>, but has a higher simulated fuel cost of <cost>." (`fallback_explanation` raises `ValueError` if such a scenario's unrounded cost is not strictly higher, as for the earlier group);
- later than the selected but no later than the reference: "<label> is also eligible but arrives later, at <ETA C>, with a simulated fuel cost of <cost>.";
then the "not eligible" sentence for each ineligible scenario. Omit a sentence when it has no scenario. Only values shown in the table; no derived numbers.

Rule-based golden example (delay 360):
> **Rule-based fallback — not a live AI explanation**
> **Policy-selected scenario: Reduce to 100/11 knots on A–B.** Using “Keep 10 knots” as the ETA-at-C reference (6 June 00:00), VoyageAI's predefined priority rule considers only scenarios arriving at C no later than the reference, then chooses the lowest unrounded simulated fuel cost, breaking any tie by earliest ETA at C. Reduce to 100/11 knots on A–B arrives at C at 6 June 00:00 after a berth wait at B of 6 hours, with a simulated fuel cost of USD 24,026.03. Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost of USD 37,125.00. Keep 10 knots arrives at the same time, at 6 June 00:00, but has a higher simulated fuel cost of USD 27,300.00.
> Figures are simulated and illustrative, not commercial estimates. Charter-party speed terms, laytime and demurrage, emissions and other operational factors are not assessed; check them separately. The voyage planner makes the final decision.

`FallbackExplanation` holds `ScenarioResult`s, not strings; rounding stays in presentation.

**Story 1.4 handoff (failure handling):** 1.4 keeps `ExplanationPort` and `resolve_explanation`, adds a provider adapter implementing the port, `ExplanationDraft` validation and live rendering. `fallback_explanation(comparison, recommendation)` stays unchanged and is used when the key is missing (no port wired), the request fails or times out (finite deadlines, no retries), or the draft is missing, malformed, contradictory, numeric or recommends another scenario. The comparison stays visible. 1.4 tests extend the 1.3 fakes to missing key, timeout and nonconforming output at 720 and one non-baseline delay (FR-7, AD-6).

## Verification

**Commands:**
- `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10" && uv run --locked python -m unittest discover -s tests` -- full suite; expected at the end: all pass (46 existing + new); `uv.lock`, `.venv` unchanged.
- Same export, then `uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- expected: debug off.

**Manual checks (user, before `bmad-code-review`):**
- 0, 359, 360, 720 and an invalid value: correct selection, label and explanation; none for invalid.

## Implementation Notes

### Iteration 0 (code reverted after review loop 1; see Spec Change Log)

Command for every run (abbreviated "suite" below): `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10" && uv run --locked python -m unittest discover -s tests`.

- **Baseline:** suite → 46 tests, OK.
- **Cycle 1 – domain policy** (`tests/domain/test_recommendation.py`: 0/359/360/720 oracles, every delay 0–720, cost tie → earliest ETA C, unrounded ETA and cost, later-than-reference never selected even at cost 0, immutability, determinism). Red: suite → 47 run, FAILED (errors=1), `ModuleNotFoundError: No module named 'voyageai.domain.recommendation'`. Green: `src/voyageai/domain/recommendation.py` → 56, OK.
- **Cycle 2 – Flask-free checks** (`tests/domain/test_voyage.py` covers `voyageai.domain.recommendation` in the source check and the subprocess `sys.modules` check). The module already existed, so the extended tests passed on first run (56, OK). To observe Red, a temporary `import flask` was added to `recommendation.py`: `uv run --locked python -m unittest tests.domain.test_voyage` → 12 run, FAILED (failures=2: both Flask checks). Reverted → suite 56, OK.
- **Cycle 3 – fallback explanation** (`tests/application/test_explanation.py`: exact labels, mock text equals the `mock-12-hour.md` blockquote with `**` stripped, typographic quotes/en dash, 720 → MOCK, every 0–719 → RULE_BASED, typed scenario references at 0 and 360, mismatched delay and unknown id rejected, immutability). Red: suite → 57 run, FAILED (errors=1), `ModuleNotFoundError: No module named 'voyageai.application.explanation'`. Green: `src/voyageai/application/explanation.py` → 68, OK.
- **Cycle 4 – port** (`ExplanationPort`, `resolve_explanation`; fakes that raise RuntimeError/TimeoutError/ValueError/KeyError, that return str/dict/object/None; 720 → 360 with a failing port; mismatched comparison still raises; KeyboardInterrupt propagates). Red: suite → 57 run, FAILED (errors=1), `ImportError: cannot import name 'ExplanationPort'`. Green → 75, OK.
- **Cycle 5 – `open_sample`** (`tests/domain/test_voyage.py`: repeated edits 720 → 360 → 0 → 720 with current recommendation/explanation, failing port passed through and equal to no-port view, invalid delay raises before the port is called). Red: suite → 78 run, FAILED (failures=1, errors=8): `TypeError: open_sample() got an unexpected keyword argument 'explanation_port'`, `AttributeError: 'SampleVoyageView' object has no attribute 'recommendation'`. Green → 78, OK.
- **Cycle 6 – web** (`tests/web/test_recommendation_view.py`, 17 tests; sanctioned narrowing of "recommend" to the comparison section in `tests/web/test_dashboard.py::assert_comparison`). Red: suite → 95 run, FAILED (failures=18, errors=26): `TypeError: create_app() got an unexpected keyword argument 'explanation_port'`, `ValueError: substring not found` (no explanation section), `AssertionError: 0 != 1` (no selected-scenario line/label). Green: `create_app(explanation_port=None)` stores the port in `app.extensions["voyageai.explanation_port"]`; route passes it to `open_sample` only for valid delays; template section after the comparison → 95, OK.
- **Refactor:** removed a whitespace-before-punctuation normalization from the web test helper (rendered HTML inspected; no such spacing), making the text tests stricter → 95, OK. Mutation check: adding a derived "(USD 10,275.00 more)" to the earlier-but-costlier sentence → `tests.web.test_recommendation_view` 17 run, FAILED (failures=10, incl. the number-provenance test at every non-baseline delay); reverted → suite 95, OK.
- **Final:** suite → 95 tests, OK (46 pre-existing + 49 new). `uv.lock` and `.venv` unchanged. Flask run (`--host 127.0.0.1`, port 5055 used to avoid a busy 5000): "Debug mode: off"; `?delay=720` → 200, `?delay=abc` → 400, `?delay=360` shows the rule-based label.
- **Design choices:** the page shows a separate "Policy-selected scenario: <label>" line (from `recommendation.selected_id`, with `data-scenario-id`) for both sources; the rule-based text also repeats it as its bold first sentence per the golden example. Mock copy is stored as `MOCK_HEADLINE` (rendered bold) + `MOCK_PARAGRAPHS`. "Earlier but costlier" = eligible, not selected, ETA C earlier than the selected one (the policy guarantees strictly higher cost; `fallback_explanation` raises otherwise). An eligible scenario arriving at the same time as the selected one (e.g. Keep at 360–719) is not mentioned, as the design notes define no sentence for it.

## Implementation Notes — Iteration 1

Same command ("suite") as iteration 0. Iteration 0 code was not present at start (re-derived from the amended spec and the KEEP list).

- **Baseline:** suite → 46 tests, OK. `uv.lock` MD5 `c4da42bc7f0c88f193b5fc24143f4041` (unchanged at the end).
- **Cycle 1 – domain policy** (`tests/domain/test_recommendation.py`: reference id; 0/359/360/360-all-eligible/720 oracles; every delay 0–720; cost tie → earliest ETA C; tie-break on unrounded ETA (1 µs); unrounded cost decides; later-than-reference never selected even at cost 0; ETA equal to reference is eligible; immutability; determinism). Red: suite → 47 run, FAILED (errors=1), `ModuleNotFoundError: No module named 'voyageai.domain.recommendation'`. Green: `src/voyageai/domain/recommendation.py` → 59, OK.
- **Cycle 2 – Flask-free checks** (`tests/domain/test_voyage.py`: source check and subprocess `sys.modules` check extended to `voyageai.domain.recommendation`, which now calls `recommend`). Passed on first run (59, OK) because the module already existed; Red observed by temporarily adding `import flask` to `recommendation.py`: `uv run --locked python -m unittest tests.domain.test_voyage` → 12 run, FAILED (failures=2: both Flask checks). Reverted → suite 59, OK.
- **Cycle 3 – fallback explanation** (`tests/application/test_explanation.py` + `__init__.py`: exact labels; mock text equals the `mock-12-hour.md` blockquote with `**` stripped; typographic quotes/en dash; 720 → MOCK; every 0–719 → RULE_BASED with selected = policy; mismatched delay and unknown id rejected; same-time-not-costlier and earlier-not-costlier rejected; references at 0 and 360 (360: Increase earlier-costlier, Keep same-time-costlier); synthetic later-eligible group; every eligible non-selected scenario in exactly one group and every ineligible one listed, 0–720; holds `ScenarioResult`s; immutability). Red: suite → 60 run, FAILED (errors=1), `ModuleNotFoundError: No module named 'voyageai.application.explanation'`. Green: `src/voyageai/application/explanation.py` (`ExplanationSource`, `MOCK_HEADLINE`/`MOCK_PARAGRAPHS`, `FallbackExplanation` with `earlier_costlier`/`same_time_costlier`/`later_eligible`/`ineligible`, `fallback_explanation`) → 75, OK.
- **Cycle 4 – port** (`ResolveExplanationTests`: no port; fakes raising RuntimeError/TimeoutError/ValueError/KeyError at 720 and 360, called once with the current inputs; fakes returning str/dict/object/None; failing port 720 → 360 gives the 360 fallback; mismatched inputs raise before the port is called; KeyboardInterrupt propagates). Red: suite → 60 run, FAILED (errors=1), `ImportError: cannot import name 'ExplanationPort'`. Green: `ExplanationPort` Protocol + `resolve_explanation` (fallback computed first, `except Exception` only around `port.explain`) → 81, OK.
- **Cycle 5 – `open_sample`** (`tests/domain/test_voyage.py`: repeated edits 720 → 360 → 0 → 720 with current recommendation/explanation and final view equal to first; failing port passed through, called with 720 then 360, views equal to no-port views; invalid delays raise before the port is called). Red: suite → 84 run, FAILED (failures=1, errors=11): `TypeError: open_sample() got an unexpected keyword argument 'explanation_port'`, `AttributeError: 'SampleVoyageView' object has no attribute 'recommendation'`/`'explanation'`. Green → 84, OK.
- **Cycle 6 – web** (`tests/web/test_recommendation_view.py`, 20 tests; sanctioned narrowing of "recommend" to the comparison section in `tests/web/test_dashboard.py::assert_comparison`). Red 1: suite → 85 run, FAILED (errors=1), `ImportError: cannot import name 'EXPLANATION_PORT_KEY' from 'voyageai'`. After `create_app(explanation_port=None)` + `EXPLANATION_PORT_KEY`: Red 2: suite → 104 run, FAILED (failures=41): `AssertionError: 0 != 1` (no explanation/selected-scenario section), port call lists empty (`[] != [(0, 'keep_10')]`, `[] != [(720, …), (360, …)]`), mock label missing. Green: route reads the port from `app.extensions[EXPLANATION_PORT_KEY]` and passes it to `open_sample` on valid and default delays only; template section `data-testid="recommendation"` after the comparison → 104, OK.
- **Refactor:** `{%- … %}` on the rule-based sentence loops to drop blank lines in the rendered paragraph (a sed slip also touched three existing table `endfor`s; reverted, template diff is additive only) → 104, OK.
- **Mutation check:** appending a derived "(USD 10,275.00 more)" to the earlier- and same-time-costlier sentences → `tests.web.test_recommendation_view` 20 run, FAILED (failures=11, incl. number provenance at every non-baseline delay and both golden examples); reverted → suite 104, OK.
- **Review patches from iteration 0 included:** `GET /` with no query on a recording failing port → called once with `(0, 'keep_10')`, page equal to no-port page; default-app test uses `EXPLANATION_PORT_KEY`; no `callable(port.explain)`-only test; first-party imports in `routes.py` form one group.
- **Final:** suite → 104 tests, OK (46 pre-existing + 58 new). `uv.lock` and `.venv` unchanged. Flask run on `--host 127.0.0.1` (port 5000 gave no response locally, so 5055 used): "Debug mode: off"; `/` and `?delay=0`/`359` → 200, `keep_10`, rule-based label; `?delay=360` → 200, `reduce_100_11`, rule-based; `?delay=720` → 200, `reduce_100_11`, mock label; `?delay=abc` → 400, no recommendation.
- **Design choices:** separate "Policy-selected scenario: <label>" line (label looked up from `recommendation.selected_id`, `data-scenario-id`) for both sources, and the rule-based text repeats it as its bold first sentence per the golden examples. `FallbackExplanation.label` is a property returning `source.value`. Sentence groups are in PRD order within each group. Rule-based wording lives in the template (formatters only); the mock headline is rendered bold, as in the source.

### Manual browser test (user, 2026-12-10)

All five manual checks from Verification passed, run by the user in a browser:
- 0 minutes: Keep 10 knots selected; correct rule-based fallback.
- 359 minutes: Keep 10 knots selected; correct rule-based fallback.
- 360 minutes: Reduce to 100/11 knots on A–B selected; correct rule-based fallback, including Keep 10 knots as a costlier alternative with the same arrival time.
- 720 minutes: Reduce to 100/11 knots on A–B selected; correctly labelled predefined mock.
- Invalid value (-1): clear error message; no comparison, recommendation or explanation.

The user also checked that the explanations match the table values and that the app works normally again after invalid input. No new functional defects were observed. The wording point "arriving at C no later" (missing "than the reference") is kept for the separate `bmad-code-review`. Story stays `in-review` (sprint-status `review`) until that review.

## Spec Change Log

- **2026-12-10, review loop 1 (bad_spec, user-approved).** Trigger: edge-case and blind review found that at delays 360–719 the rule-based text never mentions the eligible "Keep 10 knots" (same ETA C as the selected Reduce, higher cost, e.g. USD 27,300.00 at 360), so the main cost trade-off against the reference is unstated. Root cause: Design Notes defined sentences only for earlier-costlier and ineligible scenarios. Amended: Design Notes (every eligible non-selected scenario mentioned once; same-time and later-eligible sentence forms; 360 golden example) and the `FallbackExplanation` task (add same-time-costlier and later-eligible groups). Known-bad state avoided: a rule-based explanation that claims the lowest cost without naming an eligible costlier alternative. Frozen intent unchanged.
  **KEEP** (worked well in iteration 0; preserve on re-derivation): module layout and names (`domain/recommendation.py` with `REFERENCE_SCENARIO_ID`, frozen slotted `RecommendationResult`, `recommend` via `min(eligible, key=(fuel_cost_usd, eta_c))`; `application/explanation.py` with `ExplanationSource` enum whose value is the label, `MOCK_HEADLINE` + `MOCK_PARAGRAPHS` rendered headline-bold, `FallbackExplanation` holding `ScenarioResult`s, `fallback_explanation` raising `ValueError` on mismatched delay/unknown ids/inconsistent costs, `ExplanationPort` Protocol, `resolve_explanation` computing the fallback before calling the port and catching `Exception` only around `port.explain`); `create_app(explanation_port=None)` storing the port under `EXPLANATION_PORT_KEY = "voyageai.explanation_port"` in `app.extensions`; route reading the port and passing it only on valid/default delays; template section `data-testid="recommendation"` after the comparison with `selected-scenario` (`data-scenario-id`) and `explanation` (`data-source`, `explanation-label`) hooks; web tests that compare explanation text to the golden examples verbatim, check every number in rule-based text against the rendered table at 0, 1, 359, 360, 361, 600, 719, check the canonical mock against `mock-12-hour.md`, and compare failing/returning-port pages to no-port pages; sanctioned narrowing of "recommend" to the comparison section only; the mutation check for derived numbers; observed Red/Green per cycle in Implementation Notes.
  **Review patches to include** (from iteration 0 review, still valid): add a web test that `GET /` with no query string on `create_app(explanation_port=<recording failing port>)` calls the port once with delay 0 and renders the same page as without a port; in the default-app test use `EXPLANATION_PORT_KEY` instead of the literal key; do not add a test that only asserts `callable(port.explain)`; keep the first-party imports in `presentation/routes.py` as one group (no stray blank line).

- **2026-12-10, code review (user-approved editorial clarification; no functional requirement changed).** Trigger: `bmad-code-review` decision D1 — the rule-based sentence "considers only scenarios arriving at C no later" had no comparator, unlike PRD FR-7 ("no later than that reference"). Amended: both Design Notes golden examples (0 and 360) now read "… arriving at C no later than the reference, then chooses …"; the developer note "`FallbackExplanation` holds `ScenarioResult`s, not strings; rounding stays in presentation." moved out of the 360 blockquote (it had been appended to the quoted text by the loop-1 amendment). Code: `dashboard.html` sentence and `GOLDEN_0`/`GOLDEN_360` updated (Red: 4 failures with old template; Green: 104 OK). Review patches applied in the same change: number-provenance check compares whole number tokens; corrected comment in `test_later_eligible_group`. Frozen intent and calculation model unchanged.

## Review Triage Log

Review of iteration 0 (layers: blind-hunter, edge-case-hunter, verification-gap; none skipped).

| # | Layer | Finding | Verdict | Evidence | Route |
|---|-------|---------|---------|----------|-------|
| 1 | edge-case (×2), blind | Eligible same-ETA costlier "Keep 10 knots" never mentioned at 360–719; cost trade-off vs reference unstated | low | Verified: at 360 Keep 10 knots = 6 June 00:00 / USD 27,300.00, eligible, absent from text; code matched golden example, so the gap is in Design Notes; met on every 360–719 page | bad_spec → loop 1 (user chose amend + re-derive) |
| 2 | verification-gap | Default route (`GET /`, no delay) port forwarding untested | low | Pre-verified gap: all port route tests pass an explicit delay; dropping `explanation_port=port` on the default branch keeps the suite green | patch (carried into loop 1 KEEP) |
| 3 | blind | `test_default_app_has_no_port` hard-codes the key | low | A renamed key would make `.get(literal)` return None and pass vacuously | patch (carried) |
| 4 | blind | `test_fake_satisfies_protocol_shape` asserts only `callable` | low | Checks nothing about the Protocol; direct deletion | patch (carried) |
| 5 | blind | Stray blank line splits first-party imports in `routes.py` | low | Seen at `routes.py:19`; direct correction | patch (carried) |
| 6 | blind | Mock figures not checked against live 720 table | false | Checked: 720 table = Keep 6 June 00:00 / USD 27,150.00, Increase 5 June 06:00 / USD 37,125.00, Reduce 6 June 00:00 / USD 23,876.03 — all equal the mock; calculation model is a Never-change | reject |
| 7 | blind, edge-case | Mock could show when policy selects another scenario at 720 | false | `recommend(compare_scenarios(720))` is deterministic `reduce_100_11` (tested); spec defines mock iff delay == 720 | reject |
| 8 | blind | "arriving at C no later" lacks a comparator | low | Wording is the approved golden example; fix edits this build's spec | reject (spec edit) |
| 9 | blind | Port failure swallowed without logging | false | No port is wired in 1.3 (default none); failure handling/observability is the Story 1.4 handoff | reject |
| 10 | blind, edge-case | Synchronous port call without timeout | false | No real port in 1.3; finite deadlines are specified for Story 1.4 | reject |
| 11 | blind, edge-case | `recommend` assumes `keep_10`, unique ids; full tie falls to tuple order | false | `ComparisonResult` only comes from `compare_scenarios` with three fixed unique ids; unreachable | reject |
| 12 | edge-case | `selected_id` not in `eligible_ids` would list selected as ineligible | false | `recommend` selects from eligible by construction; unreachable | reject |
| 13 | blind | Selected scenario stated twice; template loop silent on unknown id | false | Both statements required by spec; unknown id raises in `fallback_explanation` before render | reject |
| 14 | blind | "recommend" ban narrowed without replacement rule | false | Narrowing is the spec's sanctioned change; mock "Recommendation:" is verbatim canonical copy | reject |
| 15 | blind | Application tests in `tests/domain/test_voyage.py`; route passes `ExplanationSource`/mock constants to template | false | Code Map places the repeated-edit test there; passing typed values to the template follows the existing formatter pattern; no named harm | reject |
| 16 | blind | Diff omits spec and sprint-status changes | false | Deliberate: claims go to the edge-case layer only | reject |

Review of iteration 1 (layers: blind-hunter, edge-case-hunter, verification-gap; none skipped). Verification-gap: no gaps. Carried rows #2–#5 are fixed in iteration 1 (`test_default_route_passes_port_with_delay_zero`, `EXPLANATION_PORT_KEY` in tests, no `callable` test, single import group).

| # | Layer | Finding | Verdict | Evidence | Route |
|---|-------|---------|---------|----------|-------|
| 17 | blind, edge-case | Mock chosen by delay alone; figures not checked against 720 table | false | carried #6/#7: 720 table values equal the mock; `recommend` at 720 is `reduce_100_11` (tested) | reject |
| 18 | blind, edge-case | `recommend` raises `StopIteration` without `keep_10`; duplicate ids unchecked | false | carried #11 (now `next(...)`): `ComparisonResult` only comes from `compare_scenarios` with three fixed unique ids | reject |
| 19 | blind, edge-case | `fallback_explanation` does not check later-eligible cheaper, ineligible ETA, `reference_id`, check order | false | Inputs come from `recommend` over the same comparison, which guarantees all four; unreachable | reject |
| 20 | blind, edge-case | Port call has no timeout/logging | false | carried #9/#10: no port wired in 1.3; deadlines are Story 1.4 handoff | reject |
| 21 | blind | `ExplanationPort.explain` returns `object`; no draft contract | false | Spec decision: draft type and validation (`ExplanationDraft`) are Story 1.4 | reject |
| 22 | blind | Mock text and `ExplanationSource` passed to template instead of on the explanation | false | carried #15: follows existing pattern; no named harm | reject |
| 23 | blind | Selected label re-looked-up in Jinja, empty if id mismatches | false | `fallback_explanation` raises on unknown `selected_id` before render; unreachable | reject |
| 24 | blind | Mock limitations wording differs from rule-based | false | Mock copy must be verbatim canonical (frozen Always) | reject |
| 25 | blind | Comparison-section slice in `test_dashboard.py` fragile; "recommend" unchecked elsewhere | false | carried #14 (sanctioned narrowing); comparison section has no nested `<section>` | reject |
| 26 | blind | Duplicated test helpers/constants across two test files | low | Real duplication; a PRD path rename breaks both loudly, not silently; fix is a refactor, unlikely in everyday use | reject |
| 27 | blind | Diff omits spec/sprint-status | false | carried #16 | reject |
| 28 | blind | Duplicate `.explanation` CSS; `None` in `app.extensions`; `FallbackExplanation` naming | low | Cosmetic; no user or developer harm named; KEEP list fixed the name | reject |

Code review (`bmad-code-review`, 2026-12-10, full mode; Blind Hunter, Edge Case Hunter, Verification Gap, Acceptance Auditor — none failed). Full verdicts and the rejected appendix are in Tasks & Acceptance → Review Findings.

| # | Layer | Finding | Verdict | Evidence | Route / outcome |
|---|-------|---------|---------|----------|-----------------|
| CR-1 | acceptance-auditor (+ `issues.md`) | "arriving at C no later" lacks comparator | low | PRD FR-7 says "no later than that reference"; text matched approved golden examples | decision → user chose option 1; fixed (template, golden examples, tests) |
| CR-2 | blind-hunter | Number-provenance check is a substring match | low | Verified: mutation "It compared 7 options." passed the old check (OK) and fails the new token check at all 7 non-baseline delays (failures=7); "3" is correctly accepted because "3 June" is a table value | patch → applied |
| CR-3 | blind-hunter | Wrong comment in `test_later_eligible_group` | low | Comment said Reduce "equal to reference"; test sets it 2 h earlier | patch → applied |
| CR-4 | blind-hunter, verification-gap, acceptance-auditor | Developer note inside the 360 golden blockquote | low | Introduced by loop-1 amendment; spec-only | rejected by rule (spec edit), fixed editorially with CR-1 on user approval |
| CR-5…CR-27 | all | 23 further findings | false / low | See Review Findings → Rejected | rejected |

