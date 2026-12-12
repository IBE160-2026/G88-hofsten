"""Explanation of the policy-selected scenario: live AI draft or fallback.

The explanation never creates or alters numbers or the selected scenario: it
holds typed ``ScenarioResult`` references taken from the current comparison
and the selected id from the current ``RecommendationResult``. A live
provider may contribute only an ``ExplanationDraft`` (two qualitative
fields), accepted only if ``validate_draft`` passes for the current results.
Wording and rounding are a presentation concern. Nothing is cached or stored.
"""

from __future__ import annotations

import dataclasses
import enum
import re
import unicodedata
from dataclasses import dataclass
from typing import Protocol

from voyageai.domain.recommendation import RecommendationResult
from voyageai.domain.scenarios import ComparisonResult, ScenarioResult

__all__ = [
    "ACTION_WORDS",
    "BASELINE_MOCK_DELAY_MINUTES",
    "M1_COST_TERMS",
    "M1_TIME_TERMS",
    "M2_OPENING",
    "M2_ONLY_WORDS",
    "M3_ONLY_WORDS",
    "M3_OPENING",
    "MOCK_HEADLINE",
    "MOCK_PARAGRAPHS",
    "SELECTED_ROLE",
    "SHARED_WORDS",
    "VOCABULARY",
    "ExplanationDraft",
    "ExplanationPort",
    "ExplanationSource",
    "FallbackExplanation",
    "LIVE_AI_MODEL",
    "OfferedRole",
    "cost_relation",
    "fallback_explanation",
    "offered_roles",
    "resolve_explanation",
    "time_relation",
    "validate_draft",
]

BASELINE_MOCK_DELAY_MINUTES = 720
LIVE_AI_MODEL = "claude-sonnet-5-5"


class ExplanationSource(enum.Enum):
    """Where the explanation comes from; the value is its exact display label."""

    MOCK = "Predefined mock — not a live AI explanation"
    RULE_BASED = "Rule-based fallback — not a live AI explanation"
    LIVE_AI = (
        f"Live AI explanation — trade-off text by Claude ({LIVE_AI_MODEL}); "
        "scenario selection and all figures by VoyageAI"
    )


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
    ``draft`` is set only for a live explanation (source ``LIVE_AI``): it
    adds the two validated AI paragraphs and changes nothing else.
    """

    source: ExplanationSource
    selected: ScenarioResult
    reference: ScenarioResult
    earlier_costlier: tuple[ScenarioResult, ...]
    same_time_costlier: tuple[ScenarioResult, ...]
    later_eligible: tuple[ScenarioResult, ...]
    ineligible: tuple[ScenarioResult, ...]
    draft: ExplanationDraft | None = None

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
    """Optional outbound port for a live explanation.

    Returns the provider's raw draft; the application validates it.
    """

    def explain(self, comparison: ComparisonResult, recommendation: RecommendationResult) -> object: ...


def resolve_explanation(
    comparison: ComparisonResult,
    recommendation: RecommendationResult,
    port: ExplanationPort | None = None,
) -> FallbackExplanation:
    """Return the explanation to show for the current request.

    The fallback is computed first, so calculation and consistency errors
    are never swallowed. The port is called at most once, only when one is
    set; any ``Exception`` from that call alone is caught (no retry, nothing
    logged). The returned draft is validated outside that ``try``; only a
    valid draft gives a live explanation, every other outcome the current
    fallback.
    """
    fallback = fallback_explanation(comparison, recommendation)
    if port is None:
        return fallback
    try:
        raw = port.explain(comparison, recommendation)
    except Exception:
        return fallback  # No valid live explanation: use the current fallback.
    draft = validate_draft(raw, fallback)
    if draft is None:
        return fallback
    return dataclasses.replace(fallback, source=ExplanationSource.LIVE_AI, draft=draft)


# --- Story 1.4: validation of a live explanation draft ---------------------

MAX_FIELD_CHARACTERS = 600
MAX_SENTENCES_PER_FIELD = 3
DRAFT_FIELDS = ("time_tradeoff", "cost_tradeoff")

_ALLOWED_CHARACTERS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ,.-")
_WHITESPACE = frozenset(" \t\n\r")
_LOOSE_HYPHEN = re.compile(r"(?<![A-Za-z])-|-(?![A-Za-z])")


@dataclass(frozen=True, slots=True)
class ExplanationDraft:
    """The only thing a live provider may contribute: two qualitative fields.

    Both are validated text written by the model (``validate_draft``); the
    selected scenario, every number and the limitations come from the
    application.
    """

    time_tradeoff: str
    cost_tradeoff: str


# Role phrases name scenarios by their relation to the selected one; each is
# offered only when its group holds exactly one scenario.
SELECTED_ROLE = "the selected option"
FASTER_ROLE = "the faster option"
SAME_TIME_ROLE = "the same-time option"
LATER_ELIGIBLE_ROLE = "the later eligible option"
EXCLUDED_ROLE = "the excluded option"

# Closed vocabulary for the free words of M2 and M3 sentences (Design Notes).
# "reference" and "under" were removed in Change 3 (T2): they let M2 name an
# unchecked baseline or role identity.
VOCABULARY: frozenset[str] = frozenset("""
a an the and or but while so also both each either its it this that these those their there of to
for with at in on by from into within through across against between about as when where
which whether how what if can may might will is are be been has have does do still
voyage leg legs port ports call calls berth berths window windows wait waiting arrival arrivals
schedule timing time fuel cost costs price speed speeds consumption delay trade-off
trade-offs balance planner plan decision decisions charter-party term terms laytime demurrage
emissions weather cargo operations factor factors result results figure figures comparison policy
data conditions availability contract contracts owner owners charterer charterers terminal route
passage sea eta b c
keeps keep meets meet reaches reach uses use burns burn balances weighs weigh check checks review
reviews consider considers verify verifies confirm confirms assess assesses reflects reflect
follows follow fits fit matches match holds hold depends depend decides decide remains remain
stays stay affects affect applies apply covers cover includes include needs need shows show gives
give takes take
simulated illustrative operational contractual commercial current planned relevant unmodelled
available applicable possible local actual given shown modelled
""".split())


# M1 comparison terms, keyed by the relation they state. The sentence is
# "<role> <term> the selected option."; each topic only in its own field.
M1_TIME_TERMS: dict[str, str] = {
    "earlier": "arrives earlier than",
    "later": "arrives later than",
    "same": "arrives at the same time as",
}
M1_COST_TERMS: dict[str, str] = {
    "higher": "has a higher fuel cost than",
    "lower": "has a lower fuel cost than",
    "equal": "has the same fuel cost as",
}
M2_OPENING = "The selected option"
M3_OPENING = "The planner"
# An M3 sentence frames matters as factors the planner can examine.
ACTION_WORDS: frozenset[str] = frozenset(
    "check checks review reviews consider considers weigh weighs "
    "verify verifies confirm confirms assess assesses".split()
)
# The vocabulary is partitioned (Change 3 T1, Change 4 U1-U3): M3-only words
# (contractual, commercial and operational matters, and every action word) are
# never allowed in M2, so a reason sentence can neither name such a matter nor
# present a check as done; M2-only outcome words are never allowed in M3, so a
# planner sentence cannot state that a term or matter is met. The rest is shared.
# Change 5 (code review S2): planner and decision words are M3-only, so a
# reason sentence cannot present VoyageAI's policy selection as the planner's
# decision or as a decision at all; the planner makes the final decision.
M3_ONLY_WORDS: frozenset[str] = frozenset("""
charter-party term terms laytime demurrage emissions weather cargo contract contracts owner owners
charterer charterers conditions availability contractual commercial operational operations terminal
planner plan decision decisions decide decides
""".split()) | ACTION_WORDS
M2_ONLY_WORDS: frozenset[str] = frozenset("""
meets meet fits fit matches match holds hold covers cover keeps keep reaches reach remains remain stays stay
""".split())
SHARED_WORDS: frozenset[str] = VOCABULARY - M2_ONLY_WORDS - M3_ONLY_WORDS
MIN_FREE_WORDS = 3
MAX_FREE_WORDS = 25


@dataclass(frozen=True, slots=True)
class OfferedRole:
    """A role phrase the provider may use for one non-selected scenario."""

    phrase: str
    scenario: ScenarioResult


def offered_roles(fallback: FallbackExplanation) -> tuple[OfferedRole, ...]:
    """Role phrases offered for the current results, in a fixed order."""
    groups = (
        (FASTER_ROLE, fallback.earlier_costlier),
        (SAME_TIME_ROLE, fallback.same_time_costlier),
        (LATER_ELIGIBLE_ROLE, fallback.later_eligible),
        (EXCLUDED_ROLE, fallback.ineligible),
    )
    return tuple(OfferedRole(phrase, group[0]) for phrase, group in groups if len(group) == 1)


def time_relation(scenario: ScenarioResult, selected: ScenarioResult) -> str:
    """Unrounded ETA at C of ``scenario`` relative to ``selected``."""
    if scenario.eta_c < selected.eta_c:
        return "earlier"
    if scenario.eta_c == selected.eta_c:
        return "same"
    return "later"


def cost_relation(scenario: ScenarioResult, selected: ScenarioResult) -> str:
    """Unrounded simulated fuel cost of ``scenario`` relative to ``selected``."""
    if scenario.fuel_cost_usd > selected.fuel_cost_usd:
        return "higher"
    if scenario.fuel_cost_usd == selected.fuel_cost_usd:
        return "equal"
    return "lower"


def _forbidden_character(character: str) -> bool:
    if character in _WHITESPACE:
        return False
    if unicodedata.category(character) in ("Cf", "Co", "Cs"):
        return True
    if "\uff00" <= character <= "\uffef" or character.isnumeric():
        return True
    return character not in _ALLOWED_CHARACTERS


def _sentences(text: str) -> list[str] | None:
    """Split a checked, normalised field into one to three sentences, or ``None``."""
    if _LOOSE_HYPHEN.search(text):
        return None
    if not text.endswith("."):
        return None
    pieces = [piece.strip() for piece in text[:-1].split(".")]
    if any(not piece for piece in pieces) or len(pieces) > MAX_SENTENCES_PER_FIELD:
        return None
    return pieces


_SELECTED_MARK = "<s>"
_FREE_SPLIT = re.compile(r"[ ,]+")


def _mask_roles(sentence: str, roles: tuple[OfferedRole, ...]) -> str:
    """Replace offered role phrases (longest first) with marks ``<s>``, ``<0>``, ...

    Matching is whole-phrase and case-insensitive on a lower-cased,
    normalised sentence. Each word is escaped separately. A role phrase that
    is not offered is left as words and then fails the vocabulary. The marks
    cannot come from the provider: ``<`` and ``>`` are forbidden characters.
    """
    phrases = [(SELECTED_ROLE, _SELECTED_MARK)]
    phrases += [(role.phrase, f"<{index}>") for index, role in enumerate(roles)]
    for phrase, mark in sorted(phrases, key=lambda item: -len(item[0])):
        pattern = r"(?<![a-z-])" + " ".join(re.escape(word) for word in phrase.split()) + r"(?![a-z-])"
        sentence = re.sub(pattern, mark, sentence)
    return sentence


def _free_words_ok(free: str, *, needs_action: bool) -> bool:
    """M3 (``needs_action``) needs an action word and no M2-only word; M2 no M3-only word."""
    if "<" in free:
        return False  # a role phrase in free text
    words = [word for word in _FREE_SPLIT.split(free) if word]
    if not MIN_FREE_WORDS <= len(words) <= MAX_FREE_WORDS:
        return False
    if any(word not in VOCABULARY for word in words):
        return False
    if needs_action:
        return any(word in ACTION_WORDS for word in words) and not any(word in M2_ONLY_WORDS for word in words)
    return not any(word in M3_ONLY_WORDS for word in words)


def _sentence_kind(
    sentence: str, field: str, fallback: FallbackExplanation, roles: tuple[OfferedRole, ...]
) -> str | None:
    """``"M1"``, ``"M2"`` or ``"M3"`` if the sentence matches a template, else ``None``."""
    masked = _mask_roles(sentence.lower(), roles)
    if field == "time_tradeoff":
        terms, relation = M1_TIME_TERMS, time_relation
    else:
        terms, relation = M1_COST_TERMS, cost_relation
    for index, role in enumerate(roles):
        for stated, term in terms.items():
            if masked == f"<{index}> {term} {_SELECTED_MARK}":
                return "M1" if stated == relation(role.scenario, fallback.selected) else None
    if masked.startswith(_SELECTED_MARK + " "):
        free = masked[len(_SELECTED_MARK) + 1:]
        return "M2" if _free_words_ok(free, needs_action=False) else None
    opening = M3_OPENING.lower() + " "
    if masked.startswith(opening):
        return "M3" if _free_words_ok(masked[len(opening):], needs_action=True) else None
    return None


def validate_draft(raw: object, fallback: FallbackExplanation) -> ExplanationDraft | None:
    """Return a validated draft for the current results, or ``None``.

    Total over any input: never raises for provider data. The validation is
    lexical and structural, not semantic; it does not guarantee that the
    qualitative text is correct.
    """
    if not isinstance(raw, dict) or set(raw) != set(DRAFT_FIELDS):
        return None
    roles = offered_roles(fallback)
    has_reason = False
    fields: dict[str, str] = {}
    for name in DRAFT_FIELDS:
        value = raw[name]
        if not isinstance(value, str):
            return None
        stripped = value.strip()
        if not stripped or len(stripped) > MAX_FIELD_CHARACTERS:
            return None
        # Characters are checked before whitespace is normalised, because
        # str.split() would turn Unicode spaces (e.g. U+00A0) into spaces.
        if any(_forbidden_character(c) for c in stripped):
            return None
        text = " ".join(stripped.split())
        sentences = _sentences(text)
        if sentences is None:
            return None
        kinds = [_sentence_kind(sentence, name, fallback, roles) for sentence in sentences]
        if None in kinds:
            return None
        if roles and "M1" not in kinds:
            return None  # no comparison of the field's own topic
        has_reason = has_reason or "M2" in kinds
        fields[name] = text
    if not has_reason:
        return None
    return ExplanationDraft(**fields)
