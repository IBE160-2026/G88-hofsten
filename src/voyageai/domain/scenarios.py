"""Compare the three approved A-B speed responses for the current delay.

Pure domain model: no Flask, network or provider code. Every call recomputes
from the immutable ``SAMPLE_VOYAGE`` and the given delay; nothing is cached or
stored. Values stay exact (``Fraction``/``datetime``/``int``); rounding is a
presentation concern only. All figures are simulated and illustrative.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction

from voyageai.domain.sample_voyage import (
    SAMPLE_VOYAGE,
    BerthWindow,
    SampleVoyage,
    affected_departure,
)

__all__ = [
    "BERTH_WAIT_FUEL_TONNES_PER_DAY",
    "FUEL_PRICE_USD_PER_TONNE",
    "MAX_LEG_SPEED_KNOTS",
    "MIN_LEG_SPEED_KNOTS",
    "REFERENCE_FUEL_TONNES_PER_DAY",
    "REFERENCE_SPEED_KNOTS",
    "SCENARIOS",
    "ComparisonResult",
    "Scenario",
    "ScenarioResult",
    "check_leg_speed",
    "compare_scenarios",
]

# Approved simulated cost model.
REFERENCE_SPEED_KNOTS = Fraction(10)
REFERENCE_FUEL_TONNES_PER_DAY = Fraction(12)
BERTH_WAIT_FUEL_TONNES_PER_DAY = Fraction(1)
FUEL_PRICE_USD_PER_TONNE = Fraction(600)
MIN_LEG_SPEED_KNOTS = Fraction(8)
MAX_LEG_SPEED_KNOTS = Fraction(13)

_MINUTES_PER_DAY = Fraction(24 * 60)


@dataclass(frozen=True, slots=True)
class Scenario:
    """One approved response: a fixed A-B speed; B-C keeps its planned speed."""

    id: str
    label: str
    ab_speed_knots: Fraction


# PRD order. These are the only scenarios; no speeds are derived.
SCENARIOS: tuple[Scenario, ...] = (
    Scenario("keep_10", "Keep 10 knots", Fraction(10)),
    Scenario("increase_12_5", "Increase to 12.5 knots", Fraction(25, 2)),
    Scenario("reduce_100_11", "Reduce to 100/11 knots on A–B", Fraction(100, 11)),
)


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    id: str
    label: str
    ab_speed_knots: Fraction
    bc_speed_knots: Fraction
    eta_b: datetime
    eta_c: datetime
    berth_wait_minutes: int
    ab_fuel_tonnes: Fraction
    bc_fuel_tonnes: Fraction
    wait_fuel_tonnes: Fraction
    total_fuel_tonnes: Fraction
    fuel_cost_usd: Fraction


@dataclass(frozen=True, slots=True)
class ComparisonResult:
    delay_minutes: int
    scenarios: tuple[ScenarioResult, ScenarioResult, ScenarioResult]


def check_leg_speed(speed_knots: Fraction | int) -> Fraction:
    """Return the speed as a ``Fraction`` if it is within 8-13 knots inclusive.

    A speed outside the bounds is infeasible and raises ``ValueError``; it is
    never clamped.
    """
    if isinstance(speed_knots, bool) or not isinstance(speed_knots, (int, Fraction)):
        raise ValueError("leg speed must be an exact int or Fraction")
    speed = Fraction(speed_knots)
    if not MIN_LEG_SPEED_KNOTS <= speed <= MAX_LEG_SPEED_KNOTS:
        raise ValueError(
            f"leg speed {speed} knots is infeasible: outside "
            f"{MIN_LEG_SPEED_KNOTS}-{MAX_LEG_SPEED_KNOTS} knots"
        )
    return speed


def _daily_fuel(speed: Fraction) -> Fraction:
    return REFERENCE_FUEL_TONNES_PER_DAY * (speed / REFERENCE_SPEED_KNOTS) ** 3


def _sailing_minutes(distance_nm: Fraction, speed: Fraction) -> Fraction:
    return distance_nm / speed * 60


def _exact_timedelta(minutes: Fraction) -> timedelta:
    """Convert exact minutes to ``timedelta`` without float rounding."""
    microseconds = minutes * 60 * 1_000_000
    if microseconds.denominator != 1:
        raise ValueError("elapsed time is not exactly representable")
    return timedelta(microseconds=int(microseconds))


def _berth_wait(eta: datetime, windows: tuple[BerthWindow, ...]) -> timedelta:
    """Opening inclusive, closing exclusive; early arrivals wait for opening.

    Arrival at or after closing waits for the next listed window. Arrival
    after the last listed window is undefined and raises ``ValueError``.
    """
    for window in sorted(windows, key=lambda w: w.opens):
        if eta < window.closes:
            return max(window.opens - eta, timedelta(0))
    raise ValueError("arrival is after the last listed berth window")


def _calculate(scenario: Scenario, departure: datetime, voyage: SampleVoyage) -> ScenarioResult:
    ab_leg, bc_leg = voyage.legs
    ab_speed = check_leg_speed(scenario.ab_speed_knots)
    bc_speed = check_leg_speed(bc_leg.planned_speed_knots)

    ab_minutes = _sailing_minutes(ab_leg.distance_nm, ab_speed)
    bc_minutes = _sailing_minutes(bc_leg.distance_nm, bc_speed)

    eta_b = departure + _exact_timedelta(ab_minutes)
    windows_b = tuple(w for w in voyage.berth_windows if w.port == ab_leg.destination)
    wait = _berth_wait(eta_b, windows_b)
    wait_minutes = Fraction(wait // timedelta(microseconds=1), 60 * 1_000_000)
    if wait_minutes.denominator != 1:
        raise ValueError("berth wait is not a whole number of minutes")
    eta_c = eta_b + wait + voyage.stay_at_b + _exact_timedelta(bc_minutes)

    ab_fuel = _daily_fuel(ab_speed) * ab_minutes / _MINUTES_PER_DAY
    bc_fuel = _daily_fuel(bc_speed) * bc_minutes / _MINUTES_PER_DAY
    wait_fuel = BERTH_WAIT_FUEL_TONNES_PER_DAY * wait_minutes / _MINUTES_PER_DAY
    total_fuel = ab_fuel + wait_fuel + bc_fuel

    return ScenarioResult(
        id=scenario.id,
        label=scenario.label,
        ab_speed_knots=ab_speed,
        bc_speed_knots=bc_speed,
        eta_b=eta_b,
        eta_c=eta_c,
        berth_wait_minutes=int(wait_minutes),
        ab_fuel_tonnes=ab_fuel,
        bc_fuel_tonnes=bc_fuel,
        wait_fuel_tonnes=wait_fuel,
        total_fuel_tonnes=total_fuel,
        fuel_cost_usd=total_fuel * FUEL_PRICE_USD_PER_TONNE,
    )


def compare_scenarios(delay_minutes: int) -> ComparisonResult:
    """Calculate the three approved responses for the current delay.

    Invalid delays raise ``ValueError`` (validated by ``affected_departure``).
    """
    departure = affected_departure(delay_minutes)
    keep, increase, reduce = (_calculate(s, departure, SAMPLE_VOYAGE) for s in SCENARIOS)
    return ComparisonResult(delay_minutes=delay_minutes, scenarios=(keep, increase, reduce))
