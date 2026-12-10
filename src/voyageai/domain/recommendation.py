"""Deterministic recommendation policy over one current comparison.

Pure domain code: no Flask, network or provider code. The policy (FR-6/AD-5)
uses only unrounded values:

1. The reference is the current "Keep 10 knots" ETA at C.
2. Eligible scenarios arrive at C no later than the reference.
3. Among them, choose the lowest unrounded simulated fuel cost.
4. Break a cost tie by the earliest unrounded ETA at C.

The selected scenario is returned as typed data and is never inferred from text.
"""

from __future__ import annotations

from dataclasses import dataclass

from voyageai.domain.scenarios import ComparisonResult

__all__ = ["REFERENCE_SCENARIO_ID", "RecommendationResult", "recommend"]

REFERENCE_SCENARIO_ID = "keep_10"


@dataclass(frozen=True, slots=True)
class RecommendationResult:
    delay_minutes: int
    selected_id: str
    reference_id: str
    eligible_ids: tuple[str, ...]


def recommend(comparison: ComparisonResult) -> RecommendationResult:
    """Select the policy scenario for ``comparison`` (deterministic, pure)."""
    reference = next(s for s in comparison.scenarios if s.id == REFERENCE_SCENARIO_ID)
    eligible = tuple(s for s in comparison.scenarios if s.eta_c <= reference.eta_c)
    selected = min(eligible, key=lambda s: (s.fuel_cost_usd, s.eta_c))
    return RecommendationResult(
        delay_minutes=comparison.delay_minutes,
        selected_id=selected.id,
        reference_id=reference.id,
        eligible_ids=tuple(s.id for s in eligible),
    )
