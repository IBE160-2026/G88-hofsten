---
title: 'Open sample voyage and set departure delay'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '65b3c07d226f39e3c3b3c01ce38fe2f9e14b5d0a'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** A planner cannot yet open VoyageAI's approved sample voyage or enter a departure delay because the application has not been scaffolded. The approved voyage is simulated and the planner need has not been validated.

**Approach:** Create a local, server-rendered Flask dashboard that presents the approved A-B-C voyage and accepts a valid integer delay from 0 to 720 minutes. Show the affected departure from the original schedule for the current valid request; reject invalid input without displaying results as though it were valid.

## Boundaries & Constraints

**Always:** One Flask/Jinja app on loopback, debug off; no separate frontend/API, worker, database, or queue. Dependencies point presentation → application → domain; the domain owns the immutable sample and stays independent of Flask/network. Apply each valid delay to the original schedule; persist no voyage/delay and use no sessions/storage. Label data simulated, illustrative, not live; disclose unvalidated needs.

**Never:** Add accounts, sessions, browser storage, database, separate API/frontend, worker, message queue, live data, user voyages, AI, scenario calculations/comparisons, or operational actions. Never clamp or silently change invalid input. Do not install runtimes or dependencies without user approval.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Initial GET | No delay submitted | Show 0 minutes, departure A at 1 June 00:00, A-B/B-C planned speeds, B windows, required labels; no scenarios. | No error; default is not an empty submission. |
| Valid | Submit integer 0-720 | Show accepted delay in minutes and departure A = scheduled 1 June 00:00 + current delay. | None. |
| Invalid | Submit empty, non-numeric/non-finite, fractional, negative, or >720 | Clear error; no result for rejected value. | Do not clamp/change; submitted blank is invalid. |
| Repeated edits | 720 → 360 → 0 → 720 | Final delay and departure match first 720 result. | No cumulative shift or stale result. |

### Approved UX Decision

On first dashboard open, show a default delay of 0 minutes and the original departure time. Clearing the field and submitting it remains invalid. Approved by the user on 2026-12-03.

</frozen-after-approval>

## Code Map

- `.docs/implementation-artifacts/epic-1-context.md`, `.docs/planning-artifacts/epics.md` -- scope/criteria; Architecture Spine and cost-model spec -- architecture/sample.
- No app/scaffold exists; new source and test paths are listed under Execution. Leave existing local files untouched.

## Tasks & Acceptance

**Execution:**
- [x] `pyproject.toml`, `.python-version`, `uv.lock` -- define the CPython 3.14.x/Flask 3.1.3 app and reproducible test environment.
- [x] `src/voyageai/domain/sample_voyage.py` -- solely own the immutable 600/300-nm A-B-C sample (10 knots; 1 June 00:00; B windows 3/4 June, 06:00-18:00) and pure current-delay departure calculation; no scenario calculations.
- [x] `src/voyageai/__init__.py`, `src/voyageai/application/open_sample.py` -- expose the app factory and coordinate the current sample request.
- [x] `src/voyageai/presentation/routes.py`, `src/voyageai/templates/dashboard.html` -- render the dashboard and validate/render current request or error without stored state.
- [x] `tests/domain/test_voyage.py`, `tests/web/test_dashboard.py` -- cover fixture, labels, I/O matrix, repeated edits, and Flask requests.

**Acceptance Criteria:**
- Given the demo is started, when its dashboard is served, then Flask/Jinja runs at `127.0.0.1:5000`, debug is off, and no login is required.
- Given no delay has been submitted, when the dashboard first opens, then the approved route and planned legs/speeds, B windows, 0-minute delay and original departure appear with explicit simulated/not-live and unvalidated-needs labels.
- Given a valid delay is submitted, when the response is rendered, then both the current delay in minutes and affected departure at A are clearly identifiable.
- Given CPython 3.14.x and a clean checkout, when `uv sync --locked` and the Architecture Spine run command are used, then the app starts on loopback with debug off.

### Review Findings

Code review 2026-12-09 (`bmad-code-review`, full mode, diff `65b3c07..b0c142a`; layers: Blind Hunter, Edge Case Hunter, Verification Gap, Acceptance Auditor; none failed).

- [x] [Review][Patch] `medium` Domain is not independent of Flask: `voyageai/__init__.py` imports Flask at module level, so `import voyageai.domain.sample_voyage` loads Flask (verified: `'flask' in sys.modules` is `True`); `test_domain_does_not_import_flask` checks only source text and cannot detect it [src/voyageai/__init__.py:5, tests/domain/test_voyage.py:45]
- [x] [Review][Patch] `low` Zero-padded valid delays (`0720`, `0007`) are accepted by `parse_delay` but no test pins that behavior [tests/web/test_dashboard.py:55]
- [x] [Review][Patch] `low` Dashboard has no `<main>` landmark [src/voyageai/templates/dashboard.html:16]

Rejected:

- `low` EC1 — Repeated `delay` params use the first value; reachable only by hand-crafted URLs, fix adds a branch (same as build triage EC1).
- `low` EC2/BH4 — `FLASK_DEBUG=1` can enable debug via the Flask CLI; a factory guard would not hold (build triage EC2). Host/port come from the approved run command.
- `false` EC3 — Locale-dependent month names: Python `strftime` uses the C locale unless `setlocale` is called; verified `LC_ALL=nb_NO.UTF-8` still renders `1 June 00:00`.
- `low` (fix edits spec) EC4/BH1/AA3 — Spec `done` vs sprint `review`; resolved by this review's status sync.
- `false` AA2/BH8 — Domain repeated-edit test can fail: a stateful `open_sample`/`affected_departure` would make the final 720 differ from the first; the web test also covers it. Test placement under `tests/domain` has no named harm.
- `low` (fix edits spec) AA4/BH3 — AC1/AC4 runtime and test-run evidence not recorded in the spec; `uv run --locked python -m unittest discover -s tests` passed (19 tests) during this review.
- `false` AA5 — `-0` rejection is conservative and tested; `0007` → 7 was triaged `false` in build review (valid input, not changed invalid input).
- `low` (fix edits spec) BH2 — Build triage log does not mark VG1/BH10 as applied; code shows both applied.
- `low` (fix edits spec) BH5 — Verification run command lacks `--locked`.
- `false` BH7 — `721` and `-1` are fully covered (400, alert, no result) by `test_invalid_delays_show_error_and_no_result`; the separate test only checks the echo.
- `false` BH9 — Two ways to pass the voyage: both read the same `SAMPLE_VOYAGE`, no diverging caller (build triage BH6).
- `false` BH10 (rest) — Range hint is in the `<label>`, so it is the input's accessible name; `aria-live` on a full page load is inert, not misleading.
- `low` (fix edits spec) BH11 — Implementation Note wording "created before dispatch" vs. baseline.

## Implementation Notes

- `pyproject.toml` (Flask 3.1.3, `uv_build` backend), `.python-version` and `uv.lock` were created before dispatch. On 2026-12-09, after reviewing the lockfile, the user approved the locked versions (flask 3.1.3, werkzeug 3.1.9, jinja2 3.1.6, markupsafe 3.0.4, itsdangerous 2.2.0, click 8.5.1, blinker 1.9.0) and the `uv_build>=0.13.8,<0.14` build backend; do not re-resolve or add dependencies. Run every `uv` command with `UV_PROJECT_ENVIRONMENT` exported in the same shell invocation (see Verification) so uv never touches the existing `.venv`.

## Spec Change Log

- 2026-12-03 — Applied the four user-approved spec-review revisions; Story 1.1 scope unchanged.

## Review Triage Log

- `medium` R1 — FR-2 display gap fixed in matrix/AC.
- `intent_gap` R2 — User approved initial 0 and baseline departure; submitted blank remains invalid.
- `low` R3/R4 — Named domain module; made PRD and AD-1/2/3 constraints explicit.
- `low` re-review — Specified clone inputs and local excludes; original tree stays untouched.
- `false` final re-review — Login-free access is already required by the first system AC (`no login is required`), matching Story 1.1's `without an account or login` criterion; no change needed.

Build review, iteration 0 (2026-12-09):

- `low` (patch) VG1 — Valid non-default delay echo in the input (`value="360"`) is not asserted; `test_valid_delays`/`test_repeated_edits` only read result spans. Add the assertion to the shared result helper.
- `low` (patch) BH10 — `DELAY_ERROR` says "larger values" without a reference point; first sentence states 0–720, but direct wording fix ("values above 720") is trivial.
- `low` (rejected) EC1/BH5 — `?delay=360&delay=abc` uses the first value. Only reachable by hand-crafted URLs (the form submits one field); fix adds a branch.
- `low` (rejected) EC2/BH3 — `FLASK_DEBUG=1` would enable debug. Flask CLI `load_app` overrides `app.debug` from the environment (flask/cli.py:369), so a factory guard would not hold; the approved run command was verified with "Debug mode: off". README run docs are not required by this spec.
- `false` BH1 — Spec `in-review` vs sprint `in-progress` is the workflow's intended sequence; Step 05 syncs sprint status to `review`.
- `false` BH2 — Recording test runs in the spec is not a defect in the change; fix would edit this build's spec.
- `false` BH4 — `0007` is a valid integer (7), not invalid input; the no-silent-change rule applies to invalid input only.
- `false` BH5 (rest) — `"360\n"` and full-width digits are rejected by `re.fullmatch(r"[0-9]+")`; unrelated params without `delay` take the default branch.
- `false` BH6 — Range check uses the shared domain constants, so the layers cannot diverge; no named harm from the unused `view.voyage` field.
- `low` (rejected) BH7 — Locale-dependent `%B`: nothing in the app calls `setlocale`; fix adds a month table.
- `false` BH8 — `format_number` float branch is unreachable with the immutable integer fixture.
- `false` BH9 — `open_sample.py` imports only the domain (no Flask/presentation); no violated dependency direction exists.

## Prerequisites & Change Safety

Original project at preparation: uv 0.13.8; the existing `.venv` uses Python 3.9.6 and must be preserved, not replaced or used for this story. CPython 3.14.10 is installed in the user's uv environment and verified in the separate environment below; the supported project range is `>=3.14,<3.15`. Architecture recommends uv 0.13.9. Before `uv sync --locked`, obtain approval for dependency installation; the story's manifest and lockfile must also exist.

BMAD/Git: Work from the original project after human confirmation. Preserve existing local files and the separate clone as a reserve. Protected files are recorded in the private `~/VoyageAI-story-1-1-2026-12-09_10-12-15/protected-original-ready.json` manifest; story spec/status and session documents are intentionally mutable, and Git internals are excluded except `.git/info/exclude`. The 269 approved local excludes are exact, root-anchored paths for existing files, not broad patterns or new story paths. Do not omit untracked changes required by BMAD. Exclude compatibility with the actual Build diff remains unverified.

Before implementation, verify the agreed original-project `HEAD`, clean staging, protected-file manifest, approved excludes, and visibility of planned story files. Step 03 records that full `HEAD` as `baseline_commit`; preserve it. After the implementation handoff, inspect the actual Step 03 diff, including untracked story files, and compare protected files against the manifest. Before launching Step 04 reviewers, inspect the rewritten review diff and verify protected files again. If unrelated files changed, a required story change is missing, or exclude handling cannot satisfy BMAD's untracked-file requirement, stop without review, rollback, or commit and ask the human. Do not use the separately scoped `bmad-code-review` as a substitute for Build review.

Before Step 05, inspect the complete working tree and staged diff; commit only explicitly approved story code, tests, and necessary spec/status documentation. Verify the commit contents. Do not push automatically or alter protected local files.

## Verification

**Commands:**
- `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10"` -- select the approved separate CPython 3.14.10 environment before running `uv` project commands; preserve the existing `.venv`.
- `uv sync --locked` -- expected: locked application environment installs successfully; run only after dependency-install authorization and CPython 3.14.x is available.
- `uv run --locked python -m unittest discover -s tests` -- expected: domain and dashboard tests pass.
- `uv run --python 3.14 flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- expected: local dashboard starts with debug mode off; requires the approved runtime and dependencies.

**Manual checks:**
- Verify initial/default view, valid and invalid inputs, displayed delay/departure, and repeated edits without stale results.
