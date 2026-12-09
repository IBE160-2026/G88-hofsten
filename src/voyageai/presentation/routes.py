"""Dashboard route: validate the current request and render it.

No Flask session, cookies, or stored state are used; each request is
recalculated from the immutable sample and the delay in that request.
"""

from __future__ import annotations

import re
from datetime import datetime
from fractions import Fraction

from flask import Blueprint, render_template, request

from voyageai.application.open_sample import (
    DEFAULT_DELAY_MINUTES,
    MAX_DELAY_MINUTES,
    MIN_DELAY_MINUTES,
    open_sample,
    sample_voyage,
)

bp = Blueprint("dashboard", __name__)

_DIGITS = re.compile(r"[0-9]+")

DELAY_ERROR = (
    f"Enter a whole number of minutes from {MIN_DELAY_MINUTES} to {MAX_DELAY_MINUTES}. "
    f"Empty, non-numeric, fractional and negative values, and values above {MAX_DELAY_MINUTES}, are not accepted."
)


def parse_delay(raw: str) -> int | None:
    """Return the delay in minutes, or ``None`` if the value is invalid.

    Only plain ASCII digits are accepted; nothing is clamped or rounded.
    """
    if not _DIGITS.fullmatch(raw):
        return None
    significant = raw.lstrip("0") or "0"
    if len(significant) > len(str(MAX_DELAY_MINUTES)):
        return None
    value = int(significant)
    if not MIN_DELAY_MINUTES <= value <= MAX_DELAY_MINUTES:
        return None
    return value


def format_time(moment: datetime) -> str:
    """Simulated clock display, e.g. '1 June 00:00' (no year, no timezone)."""
    return f"{moment.day} {moment.strftime('%B')} {moment.strftime('%H:%M')}"


def format_number(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return str(float(value))


@bp.get("/")
def dashboard():
    error = None
    submitted = None
    view = None

    if "delay" in request.args:
        submitted = request.args["delay"]
        delay = parse_delay(submitted)
        if delay is None:
            error = DELAY_ERROR
        else:
            view = open_sample(delay)
    else:
        view = open_sample(DEFAULT_DELAY_MINUTES)

    status = 400 if error else 200
    return (
        render_template(
            "dashboard.html",
            voyage=sample_voyage(),
            view=view,
            error=error,
            field_value=submitted if error else view.delay_minutes,
            min_delay=MIN_DELAY_MINUTES,
            max_delay=MAX_DELAY_MINUTES,
            format_time=format_time,
            format_number=format_number,
        ),
        status,
    )
