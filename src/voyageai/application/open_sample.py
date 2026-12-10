"""Coordinate the current request for the approved sample voyage."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from voyageai.application.explanation import (
    ExplanationPort,
    FallbackExplanation,
    resolve_explanation,
)
from voyageai.domain.recommendation import RecommendationResult, recommend
from voyageai.domain.sample_voyage import (
    MAX_DELAY_MINUTES,
    MIN_DELAY_MINUTES,
    SAMPLE_VOYAGE,
    SampleVoyage,
    affected_departure,
)
from voyageai.domain.scenarios import ComparisonResult, compare_scenarios

__all__ = [
    "DEFAULT_DELAY_MINUTES",
    "MAX_DELAY_MINUTES",
    "MIN_DELAY_MINUTES",
    "SampleVoyageView",
    "open_sample",
    "sample_voyage",
]

DEFAULT_DELAY_MINUTES = 0


@dataclass(frozen=True, slots=True)
class SampleVoyageView:
    voyage: SampleVoyage
    delay_minutes: int
    departure_from_a: datetime
    comparison: ComparisonResult
    recommendation: RecommendationResult
    explanation: FallbackExplanation


def open_sample(
    delay_minutes: int = DEFAULT_DELAY_MINUTES,
    explanation_port: ExplanationPort | None = None,
) -> SampleVoyageView:
    """Apply the current request's delay to the immutable sample.

    No state is kept between calls; every call starts from the original
    schedule and computes exactly one comparison of the three responses,
    one recommendation and one explanation. An invalid delay raises
    ``ValueError`` before the optional explanation port is called.
    """
    departure = affected_departure(delay_minutes)
    comparison = compare_scenarios(delay_minutes)
    recommendation = recommend(comparison)
    return SampleVoyageView(
        voyage=SAMPLE_VOYAGE,
        delay_minutes=delay_minutes,
        departure_from_a=departure,
        comparison=comparison,
        recommendation=recommendation,
        explanation=resolve_explanation(comparison, recommendation, explanation_port),
    )


def sample_voyage() -> SampleVoyage:
    """Return the immutable sample for views that have no valid delay."""
    return SAMPLE_VOYAGE
