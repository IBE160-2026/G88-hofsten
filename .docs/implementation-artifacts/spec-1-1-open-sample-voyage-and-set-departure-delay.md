---
title: 'Open sample voyage and set departure delay'
type: 'feature'
created: '2026-12-03'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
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
- [ ] `pyproject.toml`, `.python-version`, `uv.lock` -- define the CPython 3.14.x/Flask 3.1.3 app and reproducible test environment.
- [ ] `src/voyageai/domain/sample_voyage.py` -- solely own the immutable 600/300-nm A-B-C sample (10 knots; 1 June 00:00; B windows 3/4 June, 06:00-18:00) and pure current-delay departure calculation; no scenario calculations.
- [ ] `src/voyageai/__init__.py`, `src/voyageai/application/open_sample.py` -- expose the app factory and coordinate the current sample request.
- [ ] `src/voyageai/presentation/routes.py`, `src/voyageai/templates/dashboard.html` -- render the dashboard and validate/render current request or error without stored state.
- [ ] `tests/domain/test_voyage.py`, `tests/web/test_dashboard.py` -- cover fixture, labels, I/O matrix, repeated edits, and Flask requests.

**Acceptance Criteria:**
- Given the demo is started, when its dashboard is served, then Flask/Jinja runs at `127.0.0.1:5000`, debug is off, and no login is required.
- Given no delay has been submitted, when the dashboard first opens, then the approved route and planned legs/speeds, B windows, 0-minute delay and original departure appear with explicit simulated/not-live and unvalidated-needs labels.
- Given a valid delay is submitted, when the response is rendered, then both the current delay in minutes and affected departure at A are clearly identifiable.
- Given CPython 3.14.x and a clean checkout, when `uv sync --locked` and the Architecture Spine run command are used, then the app starts on loopback with debug off.

## Implementation Notes

## Spec Change Log

- 2026-12-03 — Applied the four user-approved spec-review revisions; Story 1.1 scope unchanged.

## Review Triage Log

- `medium` R1 — FR-2 display gap fixed in matrix/AC.
- `intent_gap` R2 — User approved initial 0 and baseline departure; submitted blank remains invalid.
- `low` R3/R4 — Named domain module; made PRD and AD-1/2/3 constraints explicit.
- `low` re-review — Specified clone inputs and local excludes; original tree stays untouched.
- `false` final re-review — Login-free access is already required by the first system AC (`no login is required`), matching Story 1.1's `without an account or login` criterion; no change needed.

## Prerequisites & Change Safety

Local: uv 0.13.8; system and `.venv` Python 3.9.6; uv-managed Python 3.9.6 and 3.15.2. Required CPython 3.14.x (`>=3.14,<3.15`) is absent; architecture recommends uv 0.13.9. Do not install/update anything during preparation. Startup verification requires the runtime and approval to install dependencies.

BMAD/Git: `render_skill.py` requires `_bmad/` and skill sources, then renders root-relative paths. These BMAD files are untracked; Step 03/04 include untracked files. After approval, use a separate clone from current `HEAD`, copy `_bmad/`, `.claude/skills/bmad-build/`, and approved spec/context, rerender, and exclude `_bmad/` plus `.claude/skills/bmad-build/` in clone-local `.git/info/exclude`. Verify only approved docs/code enter the diff. A plain worktree lacks setup; linked worktrees share Git metadata. The original tree remains untouched. Nothing is created.

## Verification

**Commands:**
- `uv sync --locked` -- expected: locked application environment installs successfully; run only after dependency-install authorization and CPython 3.14.x is available.
- `uv run --locked python -m unittest discover -s tests` -- expected: domain and dashboard tests pass.
- `uv run --python 3.14 flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- expected: local dashboard starts with debug mode off; requires the approved runtime and dependencies.

**Manual checks:**
- Verify initial/default view, valid and invalid inputs, displayed delay/departure, and repeated edits without stale results.
