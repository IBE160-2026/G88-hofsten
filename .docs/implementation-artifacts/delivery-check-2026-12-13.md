---
title: 'Delivery check before submission (retrospective action A2)'
date: '2026-12-13'
baseline_commit: '8e827ed5da0ddd3f554c17723edec93368671309'
method: 'manual, following the IBE160 Part 1 assessment guide (section 3, steps 1–9); no dedicated BMAD workflow exists for this'
---

# Delivery check before submission — VoyageAI

Manual check against the seven criteria of the IBE160 Part 1 assessment guide. It was run on 2026-12-13 at commit `8e827ed`, and the user approved the results the same day. Labels:

- **[Verified]** — checked in this session.
- **[Documented]** — earlier evidence, with its source.
- **[Assessment]** — a judgement drawn from the above.

No API calls were made and no keys were used. No production code, dependencies or the project `.venv` were changed. This document gives no grade forecast.

## Method and environment

- **[Verified] Clean clone.** The repository was cloned from GitHub (`https://github.com/IBE160-2026/G88-hofsten.git`) into a temporary folder outside the synced `~/Documents`.
  - The shell was started with `env -i`, with no `UV_PROJECT_ENVIRONMENT`, `VOYAGEAI_AI_API_KEY` or `ANTHROPIC_*` variables.
  - uv used an empty temporary cache and its own Python install folder, so `uv python install 3.14` and `uv sync --locked` downloaded everything.
  - The README commands were run as written. Clone, install and 196 tests took **16 s**.
  - The temporary folders were deleted afterwards.
- **[Verified] Start-up.** The app was started with the README command on port 5055, the README's documented alternative because macOS AirPlay Receiver holds port 5000. It was stopped after testing.
- **Limitation.** GitHub pull requests and issues were not checked directly: the `gh` CLI is not installed, and the user decided not to install it. Workflow was assessed from Git history, `issues.md`, `sprint-status.yaml` and the session logs instead.

## Criterion 1 — Process and AI steering (30 %)

- **[Verified] History.**
  - 90 commits on 20 days, from 2026-09-07 to 2026-12-13.
  - Planning ran from September to November; implementation is densest on 2026-12-09 to 2026-12-12.
  - Each story has an approved spec, a `feat` commit and separate review-fix commits (see the retrospective table).
- **[Verified] Traceability.** Product brief → lecturer feedback → brief updated (`3ed0368`) → PRD → architecture spine → epics → specs 1.1–1.4 → code → retrospective → README overhaul → this check. `KI-logg.md` has 22 dated session entries (2026-11-17 to 2026-12-13), and the session logs 982–999 record decisions and deviations.
- **[Verified] Workflow.** Work was done directly on `main` (one merge, one local feature branch already merged). Tasks were tracked in `issues.md` and `sprint-status.yaml`, with explicit human approval gates recorded in specs and logs.
- **Finding, fixed (approved 2026-12-13): the brief addendum was missing from the repository.**
  - The lecturer asked for `addendum.md` to be added, and `product-brief.md` linked to it, but the file was excluded locally (`.git/info/exclude`).
  - It is published now. Its content is public market research with sources and no personal data.
  - `.memlog.md` and `reconcile-*.md` stay local by the user's decision. Their decisions are reflected in the product brief, the PRD and `issues.md`.
- **Finding, fixed (approved 2026-12-13): the architecture spine did not record later decisions.** A dated "As-built note" was appended. It covers the stack actually used, the provider choice from Story 1.4, the template location and the run command. The original plan is unchanged.

## Criterion 2 — Functionality and scope (20 %)

- **[Verified] Core flow (no key).**
  - 0 min → "Keep 10 knots", rule-based.
  - 360 min → "Reduce to 100/11 knots on A–B", rule-based.
  - 720 min → "Reduce to 100/11 knots on A–B", predefined mock; costs USD 23,876.03 / 27,150.00 / 37,125.00.
- **[Verified] Invalid input.** These all return HTTP 400 with "Invalid delay" and no result: empty, `abc`, `-5`, `1.5`, `721`, a 20-digit number, a full-width digit and a leading space. `00720` is accepted as 720. Script input is HTML-escaped. POST returns 405 and an unknown path returns 404.
- **[Verified] Repeated edits.** 720 → 360 → 0 → 720 gives identical results each time.
- **[Documented] Live AI.** Manual tests M-2/M-3 with a real key, 2026-12-11 (spec 1.4). In ordinary starts, live text was shown at 0 and 720 and the fallback at 360. Over the observed tests, including diagnostic calls, 3 of 12 drafts were rejected: a small sample, not a rate.
- **[Documented] Scope changes are justified in PRD §6.2:** one sample voyage, no user-created voyages, a 0–12 h delay range.

## Criterion 3 — Quality assurance and testing (15 %)

- **[Verified] Automated tests.** 196 tests pass offline in the clean clone. They cover:
  - domain: sample, scenarios, PRD oracles, window and speed bounds, policy;
  - application: fallback and draft validation;
  - adapter: key handling, base URL, proxies, response parsing, without network;
  - web: dashboard, formatting, error handling.
- **[Documented] Review and manual tests.**
  - Each story had a separate four-layer code review, with findings fixed in dedicated commits.
  - Manual tests: spec 1.3 (five browser checks) and spec 1.4 (M-1–M-7).
- **[Documented] TDD.** Recorded Red–Green cycles exist for Stories 1.3 and 1.4 only. Stories 1.1 and 1.2 were tested and reviewed without recorded cycles (retrospective L7).

## Criterion 4 — Design and user experience (10 %)

- **[Verified] Accessibility basics.**
  - `lang="en"`, a viewport meta tag, `<label for="delay">`, `aria-invalid` and `role="alert"` on errors.
  - The error is stated in text, not by colour alone.
  - Tables have `caption` and `th scope`, and the explanation source is a text label.
- **[Verified] Screen sizes.** At 768 px and 1280 px the whole page fits.
  - At a true 375 px width (rendered in an iframe), text, form and the small tables wrap correctly.
  - The seven-column comparison table is wider than the screen there, so the fuel and cost columns need sideways scrolling.
  - **Accepted known limitation** (user, 2026-12-13); it is listed in the README. No CSS change was made.
- **[Documented] Design traces.** PRD SM-3 (visible separation of simulated figures, explanation source and planner decision), the approved `mock-12-hour.md`, and the label and copy acceptance criteria in the epics and specs. There is no separate UX document; the BMAD UX workflow was not run.

## Criterion 5 — Code quality and architecture (10 %)

- **[Verified] Code.**
  - Domain and application modules import neither Flask nor Anthropic (AD-2).
  - No TODO, `print` calls or commented-out code in `src/`.
  - No linter or formatter is configured.
- **[Documented] Accepted retrospective findings F1–F3:** one cross-layer import, `explanation.py` with two concerns (440 lines), and repeated test constants.

## Criterion 6 — README and runnability (10 %)

- **[Verified]** Every README command worked as written in the clean environment, with no local knowledge.
  - `uv python install 3.14` printed a warning about an existing `~/.local/bin/python3.14`. That file belongs to the development machine, does not occur on a new machine, and was not overwritten.
- **[Verified]** README links resolve to tracked or newly added, non-ignored files (re-checked after the edits).
- **Changes from this check (approved):** README now links the brief addendum and the delivery check. It explains `technology.md`, states that the final reflection report is submitted as Markdown in WISEflow, and lists the 375 px limitation.

## Criterion 7 — Repository tidiness (5 %)

- **[Verified] Secrets.** Full-history search:
  - 0 matches for Anthropic, OpenAI, AWS, GitHub and Slack key patterns;
  - 0 private keys;
  - no `.env` file except the empty `.env.example`.
- **[Verified] Unwanted files.** No `venv`, `__pycache__`, `.DS_Store`, build artefacts or home-directory paths are versioned. The process documents name the separate environment only as `$HOME/VoyageAI-story-1-1-…`.
- **Finding, explained (approved 2026-12-13): `technology.md`.**
  - `.docs/planning-artifacts/architecture/technology.md` describes the Pytagoras Forlag website, not VoyageAI.
  - It was added on 2026-11-12 by the lecturer, Bård Pettersen, in commit `d5341e7` ("Teknologioversikt fra faglærer som referanse for arkitekturarbeidet").
  - No planning document references it.
  - It is kept unchanged. The README now explains its origin.
  - The README session had described it only as "another website project". That wording is clarified in `issues.md` and in the session log; the historical logs are unchanged.

## Open actions from the Epic 1 retrospective

- **A2 (this check):** done.
- **A4 (`voyageai.pth` hidden flag):** closed as a local development-environment issue.
  - In the clean clone the file is not hidden, and install, start-up and all 196 tests work.
  - The flag affects only the project `.venv` under the synced `~/Documents`, which was not changed.
- **A5 (brief addendum):** done; `addendum.md` is published.
- **Still open, not required before submission:**
  - A6–A8 (future process improvements);
  - the PRD question about behaviour after the last berth window;
  - the unvalidated user need;
  - the BMAD `project_knowledge` path note.

## Remaining material deficiencies

None known after the approved fixes. The accepted limitations are listed in the README under "Kjente begrensninger".
