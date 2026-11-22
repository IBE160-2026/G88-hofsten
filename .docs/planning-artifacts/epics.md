---
stepsCompleted:
  - step-01-validate-prerequisites
  - step-02-design-epics
  - step-03-create-stories
  - step-04-final-validation
inputDocuments:
  - .docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/prd.md
  - .docs/planning-artifacts/architecture/architecture-VoyageAI-2026-11-20/ARCHITECTURE-SPINE.md
  - .docs/implementation-artifacts/spec-voyageai-cost-model.md
  - .docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/mock-12-hour.md
  - product-brief.md
---

# VoyageAI - Epic Breakdown

## Overview

This document inventories approved V1 requirements for review before epic design. The approved PRD and final architecture spine are authoritative. The cost-model specification and canonical mock are included as calculation and fallback references. The Product Brief is background only and does not expand the approved PRD scope. No separate UX design contract was found.

### Source Clarifications

- PRD section 0's stale draft wording was replaced with an approval statement dated 2026-11-19. FR-6 and SM-1 now state that deterministic policy selects the scenario and live AI explains the policy-selected result, aligned with the Architecture Spine and user-approved decision.

## Requirements Inventory

### Functional Requirements

FR-1: Open the single approved A-B-C sample voyage and identify its voyage data as simulated, not live operational data.

FR-2: Accept an integer departure delay at A from 0 through 720 minutes inclusive. Reject empty, non-numeric, non-finite, fractional, negative, and over-limit values without clamping. Recalculate each valid edit from the original schedule and current delay, not from previously shifted results.

FR-3: Show downstream ETAs and modelled berth waiting for the current delay. Use start-inclusive, end-exclusive windows and the approved 0-, 6-, and 12-hour oracles, including the 5:59, 6:00, and 6:01 boundary at the first window close.

FR-4: Compare exactly three fixed responses side by side: Keep 10 knots, Increase to 12.5 knots, and Reduce to 100/11 knots on A-B. B-C remains at 10 knots. Do not generalize these fixture speeds into user-defined scenarios or an optimizer.

FR-5: Calculate sailing and berth-wait fuel and simulated cost using the approved model: daily fuel `12 * (v / 10)^3` tonnes, 24-hour days with linear partial-day proration, 1 tonne/day berth-wait fuel, and USD 600/tonne. Enforce inclusive 8-13-knot limits per leg; out-of-range speeds are infeasible, not clamped. Exclude departure-delay fuel, port-stay fuel, port fees, demurrage, and other commercial/contractual costs. Use the specified timezone-naive clock, exact 100/11 speed, and half-up display rounding from the source specification.

FR-6: A deterministic policy selects the recommended scenario: use Keep 10 knots ETA at C as reference; consider scenarios with unrounded ETA no later than the reference; select the eligible scenario with the lowest unrounded simulated fuel cost; break cost ties by earliest unrounded ETA at C. When available, live AI explains why the policy-selected scenario fits the calculated results and trade-offs; it does not select or change the scenario.

FR-7: If live AI is unavailable because its key is missing or a request fails, preserve the scenario comparison. At exactly 720 minutes show the canonical approved mock verbatim. At every other valid delay from 0 through 719 minutes show a clearly labelled rule-based explanation using only current calculated results and the same recommendation policy. Do not show unsupported numeric claims or stale explanation content.

FR-8: Keep the planner in control. VoyageAI does not execute, transmit, or make an operational decision.

### NonFunctional Requirements

The PRD has no separately numbered NFR catalog. The following quality requirements are derived only from its cross-cutting requirements, FR acceptance criteria, success metrics, and counter-metric:

NFR-1: Calculation consistency and repeatability: equal sample inputs produce equal ETA, wait, fuel, and cost results; repeated delay edits do not accumulate shifts; comparisons use unrounded values.

NFR-2: Numeric fidelity: AI and fallback explanations introduce no calculated numbers; displayed rounded values do not change policy selection; simulated costs are not represented as real commercial estimates.

NFR-3: Availability without AI: all deterministic calculations and scenario comparisons remain usable when no AI key is configured or a provider request fails.

NFR-4: User-visible decision clarity: text identifies simulated values, live-AI/mock/rule-based explanation source, and planner decision authority. These distinctions do not depend on color alone.

### Additional Requirements

- Use a ports-and-adapters modular monolith in one deployable Flask process with server-rendered Jinja pages. Keep module boundaries in-process; no separate frontend/API service, database, worker, or queue is needed for V1.
- Keep dependencies inward: presentation depends on application; application coordinates domain and the explanation port; domain does not depend on Flask, network, or provider code.
- The domain package is the sole owner of the immutable approved sample. Recompute from it and the current delay on every valid request; persist no voyage, delay, session, or planner-decision state.
- Share immutable typed `ComparisonResult` and `ScenarioResult` values across calculation, recommendation, explanation coordination, and rendering. Preserve exact rational quantities with `fractions.Fraction` until presentation formatting.
- Return recommendation identity as a typed domain result. Do not infer the selected scenario by parsing provider prose.
- Treat provider output as untrusted. It may contain only validated qualitative explanation fields; the application supplies recommendation identity and numeric facts. Reject missing, malformed, contradictory, or numeric provider text and select the defined fallback.
- Live AI is optional and isolated behind an outbound adapter. Calls have finite connect/read deadlines and no automatic retries in V1; exact timeout values and provider/model/SDK remain implementation choices.
- Read `VOYAGEAI_AI_API_KEY` from process environment only. Do not add dotenv loading. V1 uses no Flask sessions and requires no session signing key.
- Run locally for development/demo only, bound to `127.0.0.1`; Flask debug mode is off by default. No production hosting, authentication, telemetry, database, or live voyage-data integration.
- Proposed scaffold baseline: CPython 3.14.x (3.14.10 seed; `>=3.14,<3.15`), Flask 3.1.3, and uv 0.13.9 as separate project tooling. Later Python minor versions require compatibility validation.
- Unit-test domain calculation and recommendation independently of Flask/network. Cover the approved 0-, 6-, and 12-hour cases, window boundaries, speed limits, repeated edits, and recommendation tie-breaks. Use Flask's test client and injected provider fakes for live, missing-key, failed, timed-out, and nonconforming provider paths at baseline and non-baseline delays.
- Project-process criterion SP-1 requires documenting AI-assisted development in project records; it is not an application feature. Product needs remain unvalidated and must not be presented as validated.

### UX Design Requirements

No separate UX `DESIGN.md`/`EXPERIENCE.md` or other UX contract was found. Implement the dashboard and interaction states required by FR-1 through FR-8 and NFR-4; do not infer additional visual or interaction requirements from the Product Brief.

### FR Coverage Map

FR-1: Epic 1 - Open the approved simulated A-B-C sample voyage.
FR-2: Epic 1 - Enter and validate the departure delay, then recalculate from original inputs.
FR-3: Epic 1 - View downstream ETAs and berth waiting for the current delay.
FR-4: Epic 1 - Compare the three fixed-speed responses.
FR-5: Epic 1 - Calculate the approved simulated fuel and cost model.
FR-6: Epic 1 - Select the recommendation deterministically and explain it.
FR-7: Epic 1 - Show the correct labelled mock or rule-based fallback when AI is unavailable.
FR-8: Epic 1 - Keep the planner in control of the final decision.

## Epic List

### Epic 1: Assess and compare voyage delay responses

A planner can adjust the delay for the approved sample voyage, compare the three calculated responses, and understand the deterministic recommendation and its limits while keeping the final decision.

**FRs covered:** FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8

## Epic 1: Assess and compare voyage delay responses

A planner can adjust the delay for the approved sample voyage, compare the three calculated responses, and understand the deterministic recommendation and its limits while keeping the final decision.

### Story 1.1: Open sample voyage and set departure delay

As a voyage planner,
I want to open the approved simulated voyage and set its departure delay,
So that I can prepare a valid delay assessment.

**Requirements:** FR-1, FR-2

**Acceptance Criteria:**

**Given** the local demo is open
**When** I open the sample voyage
**Then** I see the approved A-B-C route, planned legs, speeds, and berth windows
**And** the voyage data is clearly labelled as simulated, and the interface states that planner needs have not been validated.

**Given** the local demo is started
**When** the application serves the dashboard
**Then** one Flask application renders server-side Jinja pages on `127.0.0.1:5000` with debug mode off
**And** the sample voyage can be opened without an account or login, and V1 does not require a separate frontend/API, worker, database, or message queue.

**Given** a clean checkout with CPython 3.14.x available
**When** dependencies are installed with `uv sync --locked` and the local run command from the Architecture Spine is executed
**Then** the locked environment uses Flask 3.1.3 and the Flask/Jinja application starts successfully on loopback with debug mode off.

**Given** the sample voyage is open
**When** I submit an integer delay from 0 through 720 minutes inclusive
**Then** the delay is accepted and identifiable in the results
**And** the affected departure from A reflects that delay, with 0 meaning no delay.

**Given** I submit an empty, non-numeric, non-finite, fractional, negative, or greater-than-720 value
**When** validation runs
**Then** I see a clear error
**And** the value is not clamped or silently changed, and no results are presented as matching it.

**Given** I change a valid delay
**When** the affected departure at A is shown
**Then** it is calculated from the scheduled baseline and current delay
**And** it is not calculated from a previously shifted departure.

**Given** I enter 720, then 360, then 0, then 720 minutes
**When** the final delay and affected departure at A are shown
**Then** they match the first 720-minute entry

**Given** a delay is submitted
**When** the request is processed
**Then** the current request's delay is applied to the immutable sample
**And** V1 uses no Flask session or browser storage, persists no voyage or delay state, and recalculates from the immutable sample and delay in the current request.

### Story 1.2: Compare the three calculated voyage responses

As a voyage planner,
I want to compare the downstream schedule and simulated fuel cost for the three approved responses,
So that I can understand the time-and-cost consequences of my current delay.

**Requirements:** FR-3, FR-4, FR-5

**Acceptance Criteria:**

**Given** a valid delay and the approved sample
**When** results are shown
**Then** all three fixed scenarios appear together with their A–B speed, ETA at B, berth wait, ETA at C, modelled fuel, and simulated cost.

**Given** the approved sample inputs
**When** the three scenarios are calculated
**Then** the displayed scenario names are exactly “Keep 10 knots,” “Increase to 12.5 knots,” and “Reduce to 100/11 knots on A–B”
**And** A–B speeds are 10, 12.5, and exactly 100/11 knots, B–C stays at 10 knots, and no new speeds are derived
**And** the reduced-speed scenario does not promise a berth-window arrival except for the approved 720-minute baseline.

**Given** the 10-knot scenario and departure-delay values of 5 hours 59 minutes, 6 hours, and 6 hours 1 minute
**When** ETA at B and berth waiting are calculated
**Then** ETA at B is respectively 3 June 17:59, 3 June 18:00, and 3 June 18:01
**And** berth waiting is respectively 0, 12 hours, and 11 hours 59 minutes.

**Given** a berth-window arrival
**When** it is before opening, at opening, during the window, or at/after closing
**Then** waiting follows the approved rules: opening is inclusive, closing exclusive, and the 12-hour stay may end after closing.

**Given** any scenario
**When** fuel and cost are calculated
**Then** the implementation follows the approved cubic fuel formula, 24-hour day, partial-day proration, berth-wait burn, and USD 600/tonne price
**And** the per-leg 8–13-knot limit is inclusive and out-of-range speeds are infeasible, never clamped.

**Given** the baseline and 6-hour test fixtures
**When** results are calculated
**Then** ETA, waiting, fuel, and cost match the PRD FR-5 oracles
**And** departure-delay fuel, port-stay fuel, port fees, demurrage, and other commercial/contractual costs remain excluded.

**Given** calculated values
**When** they are compared or formatted
**Then** calculations and eligibility use exact/unrounded values, including exact 100/11, preserving rational values with `fractions.Fraction` until presentation
**And** PRD half-up rounding occurs only for display, and displayed values are labelled simulated.

**Given** the delay sequence 720 → 360 → 0 → 720 minutes
**When** the final comparison is calculated
**Then** its complete scenario results match the first 720-minute comparison, without cumulative shifts.

**Given** the immutable approved sample and a valid current delay
**When** the domain calculator is tested directly without Flask, network, or provider dependencies
**Then** the domain module is the sole owner of the voyage fixture and returns one immutable `ComparisonResult` containing the current delay and exactly three `ScenarioResult` values in PRD order
**And** each scenario result exposes its ID and label, leg speeds, ETAs at B and C, berth wait, sailing/wait/total fuel, and simulated cost with the units and exact types specified in the Architecture Spine
**And** other modules use that fixture without duplicating or redefining its data.

### Story 1.3: Show the deterministic recommendation and reliable fallback

As a voyage planner,
I want to see the policy-selected scenario and a clear explanation even when live AI is unavailable,
So that I can understand the comparison without relying on an AI service.

**Requirements:** FR-6, FR-7, FR-8

**Acceptance Criteria:**

**Given** a valid `ComparisonResult`
**When** the recommendation policy runs
**Then** it uses the unrounded Keep 10 knots ETA at C as its reference and considers only scenarios whose unrounded ETA at C is no later
**And** it selects the eligible scenario with the lowest unrounded simulated fuel cost, breaks cost ties by earliest unrounded ETA at C
**And** the selected scenario ID is returned as data.

**Given** the current delay is exactly 720 minutes and no live explanation is available
**When** the comparison is displayed
**Then** the canonical mock appears verbatim with the label “Predefined mock — not a live AI explanation”
**And** the scenario comparison remains visible.

**Given** the current delay is valid and from 0 through 719 minutes, and no live explanation is available
**When** the comparison is displayed
**Then** the rule-based fallback uses only current scenario results and the policy-selected scenario
**And** it has the label “Rule-based fallback — not a live AI explanation,” introduces no additional numeric claims, and explains both time and cost trade-offs, including an eligible but more expensive earlier-arriving option.

**Given** either fallback is displayed
**When** its explanation is read
**Then** it identifies values as simulated, states the model’s relevant limitations, presents contractual/emissions/operational factors as items to check rather than assessed risks, and makes clear that the planner decides
**And** these distinctions are conveyed in text, not color alone.

**Given** the delay changes or the explanation port reports failure
**When** the page is rendered
**Then** the fallback corresponds to the current valid delay and results, with no text retained from a previous delay
**And** invalid input shows neither comparison nor fallback as if valid.

### Story 1.4: Get a live AI explanation of the selected response

As a voyage planner,
I want an optional live AI explanation of the deterministically selected response,
So that I can understand its time/cost trade-offs without letting AI choose or execute the decision.

**Requirements:** FR-6, FR-7, FR-8

**Acceptance Criteria:**

**Given** `VOYAGEAI_AI_API_KEY` is set in the process environment and the current comparison and recommendation exist
**When** the explanation adapter is called
**Then** the adapter reads the key from the process environment only, uses it for provider authentication, and sends only the current calculated results and selected scenario identity as explanation input
**And** it may return only a validated `ExplanationDraft` with qualitative time- and cost-trade-off fields, without numbers, calculations, or a scenario recommendation.
**And** the key is not exposed to the browser, templates, request content, logs, or persisted state, and no dotenv loading is used.

**Given** a valid explanation draft is returned
**When** the application composes and renders the explanation
**Then** it labels the source as live AI, identifies values as simulated, and explains the time and cost trade-offs while leaving the final decision with the planner
**And** it explicitly shows the displayed ETA(s), berth wait, and simulated fuel costs that support the recommendation, with the recommendation and every numeric fact supplied by the application from deterministic domain results
**And** it states that charter-party terms, laytime/demurrage, emissions, and other unmodelled operational factors are not assessed and must be checked
**And** AI-generated text does not introduce or alter numbers.

**Given** the provider returns a missing, malformed, contradictory, alternative-recommendation, or numeric response
**When** output validation runs
**Then** the response is rejected and the Story 1.3 fallback for the current delay is displayed
**And** the comparison remains visible.

**Given** a provider request fails or exceeds its finite connect/read deadline
**When** the request ends
**Then** there are no automatic retries and calculated comparison results remain available
**And** the Story 1.3 fallback is used.

**Given** the delay changes after a live explanation was displayed
**When** the next response is rendered
**Then** its recommendation, numbers, and explanation correspond only to the new comparison
**And** no stale content from the previous delay is shown.