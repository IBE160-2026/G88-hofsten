"""Explanation of the policy-selected scenario when no live AI is available.

The fallback never creates or alters numbers or the selected scenario: it
holds typed ``ScenarioResult`` references taken from the current comparison
and the selected id from the current ``RecommendationResult``. Wording and
rounding are a presentation concern. Nothing is cached or stored.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass
from typing import Protocol

from voyageai.domain.recommendation import RecommendationResult
from voyageai.domain.scenarios import ComparisonResult, ScenarioResult

__all__ = [
    "BASELINE_MOCK_DELAY_MINUTES",
    "MOCK_HEADLINE",
    "MOCK_PARAGRAPHS",
    "ExplanationPort",
    "ExplanationSource",
    "FallbackExplanation",
    "fallback_explanation",
    "resolve_explanation",
]

BASELINE_MOCK_DELAY_MINUTES = 720


class ExplanationSource(enum.Enum):
    """Where the explanation comes from; the value is its exact display label."""

    MOCK = "Predefined mock — not a live AI explanation"
    RULE_BASED = "Rule-based fallback — not a live AI explanation"


# Canonical copy from mock-12-hour.md (approved 2026-11-19), Markdown stripped.
# The headline is rendered bold, followed by the rest of its paragraph.
MOCK_HEADLINE = "Recommendation: Reduce to 100/11 knots on A–B."
MOCK_PARAGRAPHS: tuple[str, ...] = (
    "Using “Keep 10 knots” as the ETA-at-C reference, all three scenarios arrive at or before "
    "6 June 00:00. This recommendation follows VoyageAI's predefined priority rule for ETA-at-C "
    "and unrounded simulated fuel cost: use “Keep 10 knots” as the reference, then choose the "
    "eligible scenario with the lowest unrounded simulated fuel cost, breaking any cost tie with "
    "the earliest ETA at C. Reducing to 100/11 knots arrives at 6 June 00:00, the same time as "
    "keeping 10 knots, and has the lowest simulated fuel cost: USD 23,876.03 versus USD 27,150.00 "
    "for keeping 10 knots. Increasing to 12.5 knots arrives 18 hours earlier, at 5 June 06:00, "
    "but has a higher simulated fuel cost of USD 37,125.00.",
    "This is a simplified comparison of simulated results, not a commercial optimization or "
    "assessment of charter-party terms, laytime, demurrage, or emissions. The voyage planner "
    "makes the final decision.",
)


@dataclass(frozen=True, slots=True)
class FallbackExplanation:
    """Typed fallback explanation for one comparison and its recommendation.

    Eligible non-selected scenarios are grouped by ETA at C relative to the
    selected one (earlier, same time, later); each group keeps PRD order.
    """

    source: ExplanationSource
    selected: ScenarioResult
    reference: ScenarioResult
    earlier_costlier: tuple[ScenarioResult, ...]
    same_time_costlier: tuple[ScenarioResult, ...]
    later_eligible: tuple[ScenarioResult, ...]
    ineligible: tuple[ScenarioResult, ...]

    @property
    def label(self) -> str:
        return self.source.value


def _by_id(comparison: ComparisonResult, scenario_id: str) -> ScenarioResult:
    for scenario in comparison.scenarios:
        if scenario.id == scenario_id:
            return scenario
    raise ValueError(f"unknown scenario id {scenario_id!r}")


def fallback_explanation(
    comparison: ComparisonResult, recommendation: RecommendationResult
) -> FallbackExplanation:
    """Canonical mock at exactly 720 minutes; rule-based at every other delay.

    Raises ``ValueError`` if the recommendation does not belong to this
    comparison or the grouped scenarios contradict the policy.
    """
    if recommendation.delay_minutes != comparison.delay_minutes:
        raise ValueError("recommendation and comparison are for different delays")
    selected = _by_id(comparison, recommendation.selected_id)
    reference = _by_id(comparison, recommendation.reference_id)
    for scenario_id in recommendation.eligible_ids:
        _by_id(comparison, scenario_id)

    others = tuple(
        s for s in comparison.scenarios
        if s.id in recommendation.eligible_ids and s.id != selected.id
    )
    earlier = tuple(s for s in others if s.eta_c < selected.eta_c)
    same_time = tuple(s for s in others if s.eta_c == selected.eta_c)
    later = tuple(s for s in others if s.eta_c > selected.eta_c)
    if any(s.fuel_cost_usd <= selected.fuel_cost_usd for s in earlier + same_time):
        raise ValueError("an eligible scenario arriving no later is not costlier than the selected one")
    if selected.id not in recommendation.eligible_ids:
        raise ValueError("selected scenario is not eligible")

    source = (
        ExplanationSource.MOCK
        if comparison.delay_minutes == BASELINE_MOCK_DELAY_MINUTES
        else ExplanationSource.RULE_BASED
    )
    return FallbackExplanation(
        source=source,
        selected=selected,
        reference=reference,
        earlier_costlier=earlier,
        same_time_costlier=same_time,
        later_eligible=later,
        ineligible=tuple(s for s in comparison.scenarios if s.id not in recommendation.eligible_ids),
    )


class ExplanationPort(Protocol):
    """Optional outbound port for a live explanation (adapter added in Story 1.4)."""

    def explain(self, comparison: ComparisonResult, recommendation: RecommendationResult) -> object: ...


def resolve_explanation(
    comparison: ComparisonResult,
    recommendation: RecommendationResult,
    port: ExplanationPort | None = None,
) -> FallbackExplanation:
    """Return the explanation to show for the current request.

    The fallback is computed first, so calculation and consistency errors
    are never swallowed. The port is called only when one is set; any
    ``Exception`` from that call alone is caught. Story 1.3 has no draft
    validation, so every port outcome (none, failure, any returned value)
    yields the current fallback.
    """
    fallback = fallback_explanation(comparison, recommendation)
    if port is not None:
        try:
            port.explain(comparison, recommendation)
        except Exception:
            pass  # No valid live explanation: use the current fallback.
    return fallback
