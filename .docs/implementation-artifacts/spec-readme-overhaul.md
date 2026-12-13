---
title: 'README overhaul after Epic 1 (decision 9A, retrospective A1 and A3)'
type: 'chore'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'c63472356b3cee2d4ca4ee736e2dd4e186bbea44'
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `README.md` covers only run/test commands and AI configuration (decision 9A, 2026-12-10). It lacks what IBE160 assessment criterion 6 asks for: a description, a screenshot, versioned prerequisites, test data and usage, a folder overview, links to planning and process documents, and a configuration example file. Retrospective A3 (how S1, S3, S4 and the deferred prompt improvement are presented) is also undecided.

**Approach:** Rewrite `README.md` in Norwegian against the ten points in the user's instruction (2026-12-12), checking every technical claim against the code at `c63472356b3cee2d4ca4ee736e2dd4e186bbea44`. Add a safe configuration example file and one real screenshot. No production code, dependency or configuration-architecture change.

## Boundaries & Constraints

**Always:**
- Keep every existing security rule in the README (key only from the process environment, read once at start-up, `read -rs`, no key in files or commands, `unset`, no `ANTHROPIC_LOG`, fixed base URL, proxies ignored, `ANTHROPIC_CUSTOM_HEADERS` disables live AI).
- Separate clearly: VoyageAI calculates and selects (deterministic); AI only words the trade-offs (optional, validated, with fallback); the planner decides.
- Label data as simulated and the app as a local student prototype, not an operational decision system; state that the user need is unvalidated.
- Commands must be portable: no local paths, no `UV_PROJECT_ENVIRONMENT`, no dependence on the separate environment.
- Link only to files tracked in Git (they will be on GitHub); relative links.
- State the test count as 196 automated tests at the last review (2026-12-12), offline, no key.

**Never:**
- Change `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `.gitignore`, BMAD system files, the project `.venv`, done specs, the retrospective or Epic 1 status.
- Introduce dotenv or imply the app reads `.env` files.
- Make API calls or create keys.
- Link to ignored or locally excluded files (`course-guidance/`, `.docs/planning-artifacts/briefs/`, `reconcile-*.md`) or to `.docs/planning-artifacts/architecture/technology.md` (it describes another project).
- Run the final delivery check (A2); it is a separate task.
- Make API calls, use a key, or start the app on any port other than 5055.

## Decisions (user, 2026-12-12)

- **D1 (Q1 = A):** Add `.env.example` in the root with an empty `VOYAGEAI_AI_API_KEY=` and a clear header: the application never reads this file (no dotenv); the key is set in the process environment with `read -rs`; never put a real key in any file. The configuration architecture is unchanged.
- **D2 (Q2 = A):** One representative screenshot of the current implementation at delay 720 (predefined mock), no API key, readable resolution, no private data or local paths (the browser chrome and address bar are not captured). Taken headless with Chrome from the app started temporarily on `127.0.0.1:5055` in the separate environment, stopped afterwards. Saved as `.docs/images/voyageai-dashboard-720.png`.
- **D3 (Q3 = A, settles retrospective A3):** README has a short, precise "Kjente begrensninger" section presenting S1, S3, S4 and the deferred prompt improvement as accepted known limitations of the lexical validation, with a link to `deferred-work.md`. `deferred-work.md` and the retrospective are not changed.
- **D4 (Q4 = A):** `technology.md` is not linked. It is registered in `.logs/victoria-hofsten/issues.md` as a concrete open point to be investigated and settled in the delivery check before submission.
- **D5 (Q5):** The spec is kept as one coherent spec of about 1,950 tokens at the time of the decision (about 2,100 after D1–D6 were recorded), above the recommended 1,600. Reason: one user-facing goal (a README that meets criterion 6); the example file and screenshot exist only to serve README points 2 and 5, and splitting them off would give pieces that cannot be reviewed against the criterion on their own.
- **D6:** Review subagents are allowed. Every agent runs commands only with `UV_PROJECT_ENVIRONMENT` set to the separate environment and never modifies the project `.venv`.

</frozen-after-approval>

## Code Map

- `README.md` -- full rewrite; keep the members section and the verified security and cost text (re-checked).
- `src/voyageai/__init__.py` -- `create_app`; port built from the environment once.
- `src/voyageai/domain/sample_voyage.py` -- A–B–C sample: 600 + 300 nm, 10 knots, departure 1 June 00:00, windows at B 3 and 4 June 06:00–18:00, 12 h stay; delay 0–720 min.
- `src/voyageai/domain/scenarios.py` -- three scenarios (10, 12.5, 100/11 knots on A–B), fuel = 12 × (v/10)³ t/day, 1 t/day berth wait, USD 600/t, limits 8–13 knots.
- `src/voyageai/domain/recommendation.py` -- policy: reference Keep 10 knots; eligible if ETA C ≤ reference; lowest unrounded cost; tie → earliest ETA C.
- `src/voyageai/application/explanation.py` -- mock at exactly 720, rule-based otherwise; live draft only if `validate_draft` passes; labels in `ExplanationSource`.
- `src/voyageai/adapters/anthropic_explainer.py` -- `VOYAGEAI_AI_API_KEY`, `claude-sonnet-5-5`, `MAX_TOKENS = 4000`, timeouts 3 s / 10 s, no retries, `trust_env=False`.
- `src/voyageai/presentation/routes.py`, `templates/dashboard.html` -- `GET /?delay=…`, error and HTTP 400 for invalid input.
- `tests/{domain,application,adapters,web}/` -- 196 offline tests; manual tests in spec 1.3 (Manual browser test) and spec 1.4 (Manual acceptance tests M-1–M-7).
- Linkable process documents (tracked): `product-brief.md`, `tilbakemelding-product-brief.md`, PRD folder (`prd.md`, `mock-12-hour.md`, `validation-report.md`), `ARCHITECTURE-SPINE.md` and `reviews/`, `epics.md`, `sprint-status.yaml`, `spec-voyageai-cost-model.md`, `spec-1-1`…`spec-1-4`, `deferred-work.md`, `epic-1-retro-2026-12-12.md`, `KI-logg.md`, `.logs/victoria-hofsten/` and `issues.md`.

## Tasks & Acceptance

**Execution:**
- [x] `README.md` -- rewrite with: description (problem, target user, simulated data, unvalidated need); screenshot; prerequisites (Git, uv 0.13.x tested with 0.13.8, CPython 3.14.x installed with `uv python install 3.14`, browser; macOS/Linux shell); clone → `uv sync --locked` → tests → start; configuration with/without key and the example file; included test data and a short walkthrough (delays 0, 360, 720, invalid value) with expected selected scenario and source label; scenarios, model assumptions and the policy; role split calculation/AI/planner; tests (command, layers, 196, offline); known limitations; folder and module overview; documentation links -- criterion 6.
- [x] `.env.example` -- create per D1 -- point 5.
- [x] `.docs/images/voyageai-dashboard-720.png` -- create per D2; view the image before use -- point 2.
- [x] `.logs/victoria-hofsten/issues.md` -- add the open point per D4 -- delivery check.

**Acceptance Criteria:**
- Given a reader without knowledge of the author's environment, when they follow the README, then every command is copyable, uses no local path, and matches `pyproject.toml`, `.python-version` and the code.
- Given every relative link in the README, when it is resolved against `git ls-files` plus the files added by this change, then each target exists and is not ignored (`git check-ignore` empty).
- Given any figure, name or limit stated in the README, when checked against `src/`, then it matches (e.g. 720 mock, model id, timeouts, 8–13 knots, cost model).
- Given the README and the example file, when searched, then they contain no key-shaped value, no local path and no claim that `.env` is read.

## Verification

**Commands (separate environment, never the project `.venv`):**
- `UV_PROJECT_ENVIRONMENT=$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10 uv run --locked python -m unittest discover -s tests` -- expected: 196 tests OK (no code change, so a regression check only).
- A link check script over README links against `git ls-files` -- expected: no missing targets.
- `git status --short` -- expected: only `README.md`, `.env.example`, the image, `issues.md` and this spec; the project `.venv` untouched.

**Manual checks:**
- The screenshot shows the current dashboard (source label and table) and no key or local path.

## Implementation Notes

- 2026-12-12: implemented by a fresh subagent from this spec; 196 tests OK in the separate environment; screenshot 1280×2050 taken headless at `/?delay=720` on 127.0.0.1:5055, server stopped afterwards (port 5055 free, verified). The old server on port 5000 (started 2026-12-10, older code) was stopped first with user approval (SIGINT to 79626, then 79627; AirPlay Receiver untouched).
- Orchestrator correction before review: "Live-forklaringer faller ofte tilbake" replaced by the documented observation (3 of 12 drafts in a small sample, not a measured rate), as in the retrospective.
- 2026-12-12: review patches (BH1/EC1, BH2/EC2, BH5–BH9) applied by the same implementation subagent; verification re-run: 196 tests OK (separate environment), 0 broken or ignored README links, no key-shaped value, local path, `UV_PROJECT_ENVIRONMENT`, `technology.md`, `course-guidance` or addendum reference in the README.
- 2026-12-13 (user approval): the remaining "ofte" in "Reserveforklaringen kan vises ofte også med nøkkel satt" (carried from the Story 1.4 README) removed, since no general fallback rate is established. BH11 fixed in the session-log step (the `issues.md` entry now links the session log).

## Spec Change Log

## Review Triage Log

Review pass 1 (2026-12-12): Blind Hunter (BH), Edge Case Hunter (EC), Verification Gap (VG).

| ID | Finding | Verdict | Evidence / route |
|---|---|---|---|
| VG | No verification gaps | — | Static text only; dotenv absent from `uv.lock`; `.env.example` not ignored. |
| BH1, EC1 | `reflection-report.md` missing from tree and links | low | Tracked root file (template). Patch: add to tree and link as a working document. |
| BH2, EC2 | Folder tree omits tracked files (`tilbakemelding-product-brief.md`, `CLAUDE.md`, `.gitignore`, `.claude/skills/sesjonslogg/`); tooling sentence names no paths | low | `git ls-files` confirms. Patch. |
| BH3 | `technology.md` not addressed in README | false | Out of scope by intent: D4 (user) keeps it unlinked and registers it in `issues.md` for the delivery check. |
| BH4 | `.env.example` has an assignment line that invites a filled-in copy | false | D1 (user) explicitly decides an empty `VOYAGEAI_AI_API_KEY=` with a header; the header and README forbid copying. |
| BH5 | uv version vague; first `uv sync`/`uv python install` needs network | low | Version text is accurate ("testet med 0.13.8"; the build backend is fetched by uv). The network point is real: "ingen nettverk" applies only to tests. Patch: one sentence. |
| BH6 | No Windows guidance | low | README only states a Unix shell; a Windows grader gets no hint. Patch: say Windows is not tested and a Unix shell (e.g. WSL) is needed; no untested commands. |
| BH7 | Limitations skip S2 without reason | low | S2 was fixed in Change 5 (retrospective, spec 1.4). Patch: one clause. |
| BH8 | Walkthrough covers only the no-key case | low | Spec 1.4 M-2: live label, possible fallback, live text replaces the mock at 720. Patch: one sentence. |
| BH9 | "reserveforklaringen fra Story 1.3" is project jargon | low | README lines 61 and 80 (carried from the old README). Patch: describe it inline. |
| BH10, EC3 | Untracked files must be committed with README | false | No defect in the content; all link targets exist and are not ignored. Commit procedure: the image, `.env.example` and the spec are added in the same commit (after user approval). |
| BH11 | New `issues.md` entry links the spec, not a session log | low | Convention: leading link is a session log. Patch at session-log time (the log file does not exist yet). |
| BH12 | Test count may go stale | false | Already dated ("Ved siste gjennomgang (2026-12-12)"), as the spec's Always rule requires. |

**Reconciliation (2026-12-13, at the user's request).** 15 reviewer findings: VG 0, BH 12 (BH1–BH12), EC 3 (EC1–EC3). Rows above group findings with the same root cause, so rows and findings differ. Patched: 9 findings in 7 rows (BH1, EC1, BH2, EC2, BH5, BH6, BH7, BH8, BH9). Rejected as false: 5 findings in 4 rows (BH3, BH4, BH10, EC3, BH12). Fixed at session-log time: 1 (BH11). 9 + 5 + 1 = 15. The earlier summary to the user ("7 fixed") counted rows, not findings. Nothing deferred to `deferred-work.md`; no spec change (no intent_gap or bad_spec).
