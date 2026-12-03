# Epic 1 Context: Assess and compare voyage delay responses

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Enable a planner to assess how a departure delay affects one approved A-B-C sample voyage, compare three fixed responses using repeatable simulated results, and understand a deterministic recommendation without surrendering the final decision. This is a local demonstration with simulated data and unvalidated user needs, not an operational or commercial planning product.

## Stories

- Story 1.1: Open sample voyage and set departure delay
- Story 1.2: Compare the three calculated voyage responses
- Story 1.3: Show the deterministic recommendation and reliable fallback
- Story 1.4: Get a live AI explanation of the selected response

## Requirements & Constraints

- Support only the approved sample voyage and integer delay values from 0 through 720 minutes. Reject invalid input without clamping; recalculate every valid request from the original schedule so edits cannot accumulate or leave stale results.
- Show exactly three A-B responses: 10, 12.5, and exactly 100/11 knots; B-C remains at 10 knots. Compare downstream ETAs, berth wait, modelled fuel, and simulated cost. Window opening is inclusive and closing exclusive; use unrounded values for eligibility and comparisons.
- Apply the approved cubic fuel model, 24-hour day with partial-day proration, berth-wait burn, and USD 600/tonne price. Per-leg speeds must remain within inclusive 8–13-knot bounds. Exclude departure-delay and port-stay fuel, port fees, demurrage, and other commercial costs. Display rounding is half-up; figures are illustrative, not commercial estimates.
- Select the recommendation deterministically: use Keep 10 knots ETA at C as reference, consider scenarios no later than that reference, minimize unrounded simulated fuel cost, then break ties by earliest unrounded ETA at C. The same policy governs live and fallback explanations.
- Explanations must not create or alter calculated numbers or the selected scenario. Reject missing, malformed, contradictory, alternative-recommendation, or numeric provider text. With no valid live response, use the canonical mock only at 720 minutes and a current-results-only rule-based explanation at all other valid delays. Preserve the comparison and never reuse stale explanation content.
- Keep the application usable without AI. The planner makes the decision; the product must not execute or transmit operational actions. Product success and user needs are not validated.
- Verify domain calculations and policy independently of Flask and network, including 0-, 6-, and 12-hour oracles, window boundaries, speed limits, repeat edits, and recommendation tie-breaks. Exercise web/provider success and failure paths, including missing key, timeout, invalid provider output, fallback selection, labels, and comparison visibility.

## Technical Decisions

- Use one local Flask application with server-rendered Jinja pages, organized as a ports-and-adapters modular monolith. Presentation depends on application; application coordinates the domain and explanation port; domain remains independent of Flask, network, and provider code. No separate frontend/API, database, worker, queue, sessions, or persisted voyage state.
- The domain alone owns the immutable sample fixture, pure calculations, recommendation policy, and immutable typed comparison/scenario results. Recompute from the fixture and current request delay. Preserve exact rational values with `fractions.Fraction` through decision-making; round only for display. Pass recommendation identity as typed data, never infer it from AI prose.
- Live AI is an optional outbound adapter. Read `VOYAGEAI_AI_API_KEY` from the process environment only; do not load dotenv or expose the key. Use finite connect/read deadlines and no automatic retries. Provider/model/SDK and exact timeout values remain implementation choices.
- Target CPython 3.14.x and Flask 3.1.3; use uv for project tooling. Run the demonstration on `127.0.0.1` with Flask debug mode off. This is not a production deployment target.

## UX & Interaction Patterns

Present the voyage as simulated, identify the current delay and affected departure, and show all three current scenario results together. Clearly label whether an explanation is live AI, the predefined mock, or rule-based fallback; disclose model limitations and that the planner decides. Communicate these distinctions in text, not color alone. No separate visual design or UX contract is defined.

## Cross-Story Dependencies

Story 1.2 consumes the valid delay and canonical voyage established by 1.1. Story 1.3 relies on 1.2's current comparison and deterministic recommendation. Story 1.4 adds an optional explanation adapter over that same comparison and recommendation; it must not block comparison or replace the 1.3 fallback when unavailable or invalid.
