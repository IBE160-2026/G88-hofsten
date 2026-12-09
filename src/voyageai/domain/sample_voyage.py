"""The approved, immutable A-B-C sample voyage and current-delay departure.

This module is the sole owner of the sample fixture. It is pure Python and
must not depend on Flask, the network, or any provider code. All values are
simulated and illustrative; they are not live voyage data.

Timestamps use one timezone-naive simulated clock. A fixed year is needed by
``datetime`` but is not part of the model and is never displayed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction

MIN_DELAY_MINUTES = 0
MAX_DELAY_MINUTES = 720

_SIMULATED_YEAR = 2026


@dataclass(frozen=True, slots=True)
class Leg:
    origin: str
    destination: str
    distance_nm: Fraction
    planned_speed_knots: Fraction


@dataclass(frozen=True, slots=True)
class BerthWindow:
    """A berth window at a port: opening inclusive, closing exclusive."""

    port: str
    opens: datetime
    closes: datetime


@dataclass(frozen=True, slots=True)
class SampleVoyage:
    route: tuple[str, ...]
    legs: tuple[Leg, ...]
    scheduled_departure: datetime
    berth_windows: tuple[BerthWindow, ...]
    stay_at_b: timedelta


SAMPLE_VOYAGE = SampleVoyage(
    route=("A", "B", "C"),
    legs=(
        Leg("A", "B", Fraction(600), Fraction(10)),
        Leg("B", "C", Fraction(300), Fraction(10)),
    ),
    scheduled_departure=datetime(_SIMULATED_YEAR, 6, 1, 0, 0),
    berth_windows=(
        BerthWindow(
            "B",
            datetime(_SIMULATED_YEAR, 6, 3, 6, 0),
            datetime(_SIMULATED_YEAR, 6, 3, 18, 0),
        ),
        BerthWindow(
            "B",
            datetime(_SIMULATED_YEAR, 6, 4, 6, 0),
            datetime(_SIMULATED_YEAR, 6, 4, 18, 0),
        ),
    ),
    stay_at_b=timedelta(hours=12),
)


def affected_departure(delay_minutes: int, voyage: SampleVoyage = SAMPLE_VOYAGE) -> datetime:
    """Return the departure from A for the current delay.

    Always computed from the original scheduled departure, never from a
    previously shifted value. Invalid delays raise ``ValueError``; they are
    never clamped.
    """
    if isinstance(delay_minutes, bool) or not isinstance(delay_minutes, int):
        raise ValueError("delay must be an integer number of minutes")
    if not MIN_DELAY_MINUTES <= delay_minutes <= MAX_DELAY_MINUTES:
        raise ValueError(
            f"delay must be between {MIN_DELAY_MINUTES} and {MAX_DELAY_MINUTES} minutes"
        )
    return voyage.scheduled_departure + timedelta(minutes=delay_minutes)
