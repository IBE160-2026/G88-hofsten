"""Display formatting for simulated values.

Rounding happens only here, at the presentation boundary, and is always
half-up on the exact ``Fraction`` (``floor(x * 10^n + 1/2)``), never via
``float``.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from fractions import Fraction

__all__ = [
    "format_cost",
    "format_fuel",
    "format_minutes",
    "format_number",
    "format_speed",
    "format_time",
    "format_wait",
    "round_half_up",
]


def round_half_up(value: Fraction | int, places: int) -> Fraction:
    """Round half-up to ``places`` decimals, exactly."""
    scale = 10**places
    return Fraction(math.floor(Fraction(value) * scale + Fraction(1, 2)), scale)


def _fixed(value: Fraction | int, places: int, *, group: bool = False) -> str:
    """Render ``value`` rounded half-up with exactly ``places`` decimals."""
    scaled = int(round_half_up(value, places) * 10**places)
    sign = "-" if scaled < 0 else ""
    whole, frac = divmod(abs(scaled), 10**places)
    whole_text = f"{whole:,}" if group else str(whole)
    if places == 0:
        return f"{sign}{whole_text}"
    return f"{sign}{whole_text}.{frac:0{places}d}"


def _terminating_decimal(value: Fraction) -> str | None:
    """Exact decimal text if ``value`` has a finite decimal expansion."""
    denominator = value.denominator
    twos = fives = 0
    while denominator % 2 == 0:
        denominator //= 2
        twos += 1
    while denominator % 5 == 0:
        denominator //= 5
        fives += 1
    if denominator != 1:
        return None
    return _fixed(value, max(twos, fives))


def format_time(moment: datetime) -> str:
    """Simulated clock, rounded half-up to the minute, e.g. '1 June 00:00'.

    No year and no timezone are shown.
    """
    remainder = timedelta(seconds=moment.second, microseconds=moment.microsecond)
    moment = moment - remainder
    if remainder >= timedelta(seconds=30):
        moment += timedelta(minutes=1)
    return f"{moment.day} {moment.strftime('%B')} {moment.strftime('%H:%M')}"


def format_number(value: Fraction | int) -> str:
    """Exact number: integer, finite decimal, or 'n/d' (never a float)."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    exact = _terminating_decimal(value)
    if exact is not None:
        return exact
    return f"{value.numerator}/{value.denominator}"


def format_speed(knots: Fraction | int) -> str:
    """E.g. '10 knots', '12.5 knots', '100/11 knots (about 9.09)'."""
    knots = Fraction(knots)
    text = format_number(knots)
    if "/" in text:
        return f"{text} knots (about {_fixed(knots, 2)})"
    return f"{text} knots"


def _plural(count: int, unit: str) -> str:
    return f"{count} {unit}" if count == 1 else f"{count} {unit}s"


def format_minutes(minutes: int) -> str:
    """Whole minutes with correct singular/plural, e.g. '1 minute', '360 minutes'."""
    return _plural(minutes, "minute")


def format_wait(minutes: int) -> str:
    """E.g. '0 hours', '1 hour', '12 hours', '11 hours 59 minutes', '1 minute'."""
    if minutes < 0:
        raise ValueError("wait cannot be negative")
    hours, rest = divmod(minutes, 60)
    if rest == 0:
        return _plural(hours, "hour")
    if hours == 0:
        return _plural(rest, "minute")
    return f"{_plural(hours, 'hour')} {_plural(rest, 'minute')}"


def format_fuel(tonnes: Fraction | int) -> str:
    """Half-up to three decimals, e.g. '45.250 tonnes'."""
    return f"{_fixed(tonnes, 3, group=True)} tonnes"


def format_cost(usd: Fraction | int) -> str:
    """Half-up to cents, e.g. 'USD 27,150.00'."""
    return f"USD {_fixed(usd, 2, group=True)}"
