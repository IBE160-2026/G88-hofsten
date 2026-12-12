import dataclasses
import unittest
from datetime import timedelta
from unittest import mock
from fractions import Fraction
from pathlib import Path

from voyageai.application.explanation import (
    LIVE_AI_MODEL,
    MOCK_HEADLINE,
    MOCK_PARAGRAPHS,
    ExplanationSource,
    ExplanationPort,
    ExplanationDraft,
    FallbackExplanation,
    VOCABULARY,
    M2_ONLY_WORDS,
    M3_ONLY_WORDS,
    OfferedRole,
    cost_relation,
    fallback_explanation,
    offered_roles,
    resolve_explanation,
    time_relation,
    validate_draft,
)
from voyageai.domain.recommendation import recommend
from voyageai.domain.scenarios import ComparisonResult, compare_scenarios

MOCK_FILE = (Path(__file__).resolve().parents[2] / ".docs" / "planning-artifacts" / "prds"
             / "prd-VoyageAI-2026-11-18" / "mock-12-hour.md")

MOCK_LABEL = "Predefined mock — not a live AI explanation"
RULE_LABEL = "Rule-based fallback — not a live AI explanation"


def mock_blockquote_paragraphs():
    """Paragraphs of the canonical blockquote with Markdown markers stripped."""
    paragraphs, current = [], []
    for line in MOCK_FILE.read_text(encoding="utf-8").splitlines():
        if not line.startswith(">"):
            continue
        text = line[1:].strip()
        if text:
            current.append(text.replace("**", ""))
        elif current:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))
    return paragraphs


def explain(delay):
    comparison = compare_scenarios(delay)
    return comparison, fallback_explanation(comparison, recommend(comparison))


def ids(results):
    return tuple(s.id for s in results)


class SourceAndMockTests(unittest.TestCase):
    def test_labels_are_exact(self):
        self.assertEqual(ExplanationSource.MOCK.value, MOCK_LABEL)
        self.assertEqual(ExplanationSource.RULE_BASED.value, RULE_LABEL)

    def test_mock_text_equals_canonical_blockquote(self):
        label, first, second = mock_blockquote_paragraphs()
        self.assertEqual(label, MOCK_LABEL)
        self.assertEqual(f"{MOCK_HEADLINE} {MOCK_PARAGRAPHS[0]}", first)
        self.assertEqual(MOCK_PARAGRAPHS[1], second)
        self.assertEqual(len(MOCK_PARAGRAPHS), 2)

    def test_mock_uses_typographic_quotes_and_en_dash(self):
        text = " ".join((MOCK_HEADLINE, *MOCK_PARAGRAPHS))
        self.assertIn("“Keep 10 knots”", text)
        self.assertIn("A–B", text)
        self.assertNotIn('"', text)


class FallbackSelectionTests(unittest.TestCase):
    def test_720_is_mock(self):
        _, explanation = explain(720)
        self.assertIs(explanation.source, ExplanationSource.MOCK)
        self.assertEqual(explanation.label, MOCK_LABEL)
        self.assertEqual(explanation.selected.id, "reduce_100_11")

    def test_every_non_baseline_delay_is_rule_based(self):
        for delay in range(0, 720):
            with self.subTest(delay=delay):
                comparison, explanation = explain(delay)
                self.assertIs(explanation.source, ExplanationSource.RULE_BASED)
                self.assertEqual(explanation.label, RULE_LABEL)
                self.assertEqual(explanation.selected.id, recommend(comparison).selected_id)

    def test_719_is_rule_based(self):
        self.assertIs(explain(719)[1].source, ExplanationSource.RULE_BASED)

    def test_rejects_mismatched_delay(self):
        with self.assertRaises(ValueError):
            fallback_explanation(compare_scenarios(360), recommend(compare_scenarios(720)))
        with self.assertRaises(ValueError):
            fallback_explanation(compare_scenarios(720), recommend(compare_scenarios(360)))

    def test_rejects_unknown_selected_id(self):
        comparison = compare_scenarios(0)
        bad = dataclasses.replace(recommend(comparison), selected_id="unknown")
        with self.assertRaises(ValueError):
            fallback_explanation(comparison, bad)

    def test_rejects_same_time_not_costlier(self):
        base = compare_scenarios(360)
        keep, increase, reduce = base.scenarios
        keep = dataclasses.replace(keep, fuel_cost_usd=reduce.fuel_cost_usd)
        comparison = ComparisonResult(360, (keep, increase, reduce))
        recommendation = dataclasses.replace(recommend(base), selected_id="reduce_100_11")
        with self.assertRaises(ValueError):
            fallback_explanation(comparison, recommendation)

    def test_rejects_earlier_not_costlier(self):
        base = compare_scenarios(0)
        keep, increase, reduce = base.scenarios
        increase = dataclasses.replace(increase, fuel_cost_usd=keep.fuel_cost_usd - 1)
        comparison = ComparisonResult(0, (keep, increase, reduce))
        recommendation = recommend(base)  # still names keep_10
        with self.assertRaises(ValueError):
            fallback_explanation(comparison, recommendation)


class ScenarioReferenceTests(unittest.TestCase):
    def test_zero_hour_references(self):
        comparison, explanation = explain(0)
        keep, increase, reduce = comparison.scenarios
        self.assertIs(explanation.selected, keep)
        self.assertIs(explanation.reference, keep)
        self.assertEqual(explanation.earlier_costlier, (increase,))
        self.assertEqual(explanation.same_time_costlier, ())
        self.assertEqual(explanation.later_eligible, ())
        self.assertEqual(explanation.ineligible, (reduce,))

    def test_six_hour_references(self):
        comparison, explanation = explain(360)
        keep, increase, reduce = comparison.scenarios
        self.assertIs(explanation.selected, reduce)
        self.assertIs(explanation.reference, keep)
        self.assertEqual(explanation.earlier_costlier, (increase,))
        self.assertEqual(explanation.same_time_costlier, (keep,))
        self.assertEqual(explanation.later_eligible, ())
        self.assertEqual(explanation.ineligible, ())

    def test_later_eligible_group(self):
        base = compare_scenarios(0)
        keep, increase, reduce = base.scenarios
        # Reduce: eligible (2 h earlier than the reference), cheapest -> selected.
        # Increase (1 h before the reference) and Keep (the reference) are eligible
        # but arrive later than the selected scenario.
        reduce = dataclasses.replace(reduce, eta_c=keep.eta_c - timedelta(hours=2), fuel_cost_usd=Fraction(1))
        increase = dataclasses.replace(increase, eta_c=keep.eta_c - timedelta(hours=1))
        comparison = ComparisonResult(0, (keep, increase, reduce))
        explanation = fallback_explanation(comparison, recommend(comparison))
        self.assertIs(explanation.selected, reduce)
        self.assertEqual(ids(explanation.earlier_costlier), ())
        self.assertEqual(ids(explanation.same_time_costlier), ())
        self.assertEqual(ids(explanation.later_eligible), ("keep_10", "increase_12_5"))
        self.assertEqual(explanation.ineligible, ())

    def test_every_eligible_non_selected_mentioned_once(self):
        for delay in range(0, 721):
            with self.subTest(delay=delay):
                comparison, explanation = explain(delay)
                recommendation = recommend(comparison)
                others = (explanation.earlier_costlier + explanation.same_time_costlier
                          + explanation.later_eligible)
                self.assertEqual(
                    sorted(ids(others)),
                    sorted(i for i in recommendation.eligible_ids if i != recommendation.selected_id))
                self.assertEqual(
                    sorted(ids(explanation.ineligible)),
                    sorted(s.id for s in comparison.scenarios if s.id not in recommendation.eligible_ids))

    def test_holds_scenario_results_not_strings(self):
        comparison, explanation = explain(360)
        for field in dataclasses.fields(FallbackExplanation):
            value = getattr(explanation, field.name)
            if isinstance(value, tuple):
                for item in value:
                    self.assertIn(item, comparison.scenarios)

    def test_immutable(self):
        _, explanation = explain(0)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            explanation.source = ExplanationSource.MOCK
        self.assertIsInstance(explanation.ineligible, tuple)


class RaisingPort:
    def __init__(self, error):
        self.error = error
        self.calls = []

    def explain(self, comparison, recommendation):
        self.calls.append((comparison, recommendation))
        raise self.error


class ReturningPort:
    def __init__(self, value):
        self.value = value
        self.calls = []

    def explain(self, comparison, recommendation):
        self.calls.append((comparison, recommendation))
        return self.value


def resolve(delay, port: ExplanationPort | None):
    comparison = compare_scenarios(delay)
    recommendation = recommend(comparison)
    return comparison, recommendation, resolve_explanation(comparison, recommendation, port)


class ResolveExplanationTests(unittest.TestCase):
    def test_no_port_is_fallback(self):
        for delay in (0, 360, 719, 720):
            with self.subTest(delay=delay):
                comparison, recommendation, result = resolve(delay, None)
                self.assertEqual(result, fallback_explanation(comparison, recommendation))

    def test_failing_port_falls_back(self):
        for error in (RuntimeError("down"), TimeoutError(), ValueError("bad"), KeyError("k")):
            for delay, source in ((720, ExplanationSource.MOCK), (360, ExplanationSource.RULE_BASED)):
                with self.subTest(error=type(error).__name__, delay=delay):
                    port = RaisingPort(error)
                    comparison, recommendation, result = resolve(delay, port)
                    self.assertEqual(port.calls, [(comparison, recommendation)])
                    self.assertIs(result.source, source)
                    self.assertEqual(result, fallback_explanation(comparison, recommendation))

    def test_returned_value_is_not_a_valid_live_explanation(self):
        for value in ("Live text: choose Increase.", {"selected": "increase_12_5"}, object(), None):
            for delay in (720, 360):
                with self.subTest(value=type(value).__name__, delay=delay):
                    port = ReturningPort(value)
                    comparison, recommendation, result = resolve(delay, port)
                    self.assertEqual(len(port.calls), 1)
                    self.assertIsInstance(result, FallbackExplanation)
                    self.assertEqual(result, fallback_explanation(comparison, recommendation))

    def test_failing_port_delay_change_has_no_stale_explanation(self):
        port = RaisingPort(RuntimeError("down"))
        _, _, first = resolve(720, port)
        comparison, recommendation, second = resolve(360, port)
        self.assertIs(first.source, ExplanationSource.MOCK)
        self.assertIs(second.source, ExplanationSource.RULE_BASED)
        self.assertEqual(second, fallback_explanation(comparison, recommendation))
        self.assertIn(second.selected, comparison.scenarios)

    def test_mismatched_input_raises_without_calling_port(self):
        port = RaisingPort(RuntimeError("down"))
        with self.assertRaises(ValueError):
            resolve_explanation(compare_scenarios(360), recommend(compare_scenarios(720)), port)
        self.assertEqual(port.calls, [])

    def test_base_exceptions_propagate(self):
        port = RaisingPort(KeyboardInterrupt())
        with self.assertRaises(KeyboardInterrupt):
            resolve(360, port)


# --- Story 1.4: draft validation -------------------------------------------


def fallback_at(delay):
    comparison = compare_scenarios(delay)
    return fallback_explanation(comparison, recommend(comparison))


TIME_720 = ("The faster option arrives earlier than the selected option. "
            "The selected option has an arrival at C that depends on the berth windows at B.")


COST_720 = ("The faster option has a higher fuel cost than the selected option. "
            "The planner checks laytime and demurrage terms.")


VALID_720 = {"time_tradeoff": TIME_720, "cost_tradeoff": COST_720}


def draft_720(**fields):
    return {**VALID_720, **fields}


class ValidateDraftStructureTests(unittest.TestCase):
    """T-V1 (malformed part) and T-V6: shape, characters and length."""

    def setUp(self):
        self.fallback = fallback_at(720)

    def check(self, raw):
        return validate_draft(raw, self.fallback)

    def test_valid_draft_is_accepted_as_typed_draft(self):
        draft = self.check(VALID_720)
        self.assertIsInstance(draft, ExplanationDraft)
        self.assertEqual(draft, ExplanationDraft(time_tradeoff=TIME_720, cost_tradeoff=COST_720))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            draft.time_tradeoff = "x"

    def test_not_an_object_or_wrong_keys(self):
        for raw in (None, "text", [TIME_720, COST_720], 42, object(),
                    {"time_tradeoff": TIME_720},
                    {"cost_tradeoff": COST_720},
                    {**VALID_720, "selected": "increase_12_5"},
                    {"time": TIME_720, "cost": COST_720}):
            with self.subTest(raw=raw):
                self.assertIsNone(self.check(raw))

    def test_non_string_or_blank_values(self):
        for value in (None, 1, ["a"], {"a": "b"}, "", "   ", "\n\t"):
            for key in ("time_tradeoff", "cost_tradeoff"):
                with self.subTest(key=key, value=value):
                    self.assertIsNone(self.check(draft_720(**{key: value})))

    def test_sentence_count_and_full_stops(self):
        four = TIME_720 + " The planner checks the weather. The planner reviews the schedule."
        for text in (four,
                     TIME_720[:-1],  # missing final full stop
                     TIME_720 + " .",  # empty sentence
                     TIME_720.replace(". The", ".. The"),
                     "."):
            with self.subTest(text=text):
                self.assertIsNone(self.check(draft_720(time_tradeoff=text)))

    def test_forbidden_characters(self):
        base = "The planner checks the weather"
        for ch in ("\ue000", "\ue001", "\uf8ff",  # Co
                   "\u200b", "\u200d", "\ufeff",  # Cf
                   "\ud800",  # Cs
                   "\uff34", "\uff0e", "\uff61",  # fullwidth / halfwidth forms
                   "\u0301", "\ufb01", "\u00a0",
                   "!", "?", ";", ":", "\u2014", "'", "\u2019", "\"", "(", "%", "/", "&"):
            for key in ("time_tradeoff", "cost_tradeoff"):
                with self.subTest(ch=hex(ord(ch)), key=key):
                    field = VALID_720[key] + f" {base}{ch}."
                    self.assertIsNone(self.check(draft_720(**{key: field})))

    def test_numeric_characters(self):
        for ch in ("1", "0", "\u00bd", "\u2167", "\u0663", "\u4e09"):
            with self.subTest(ch=hex(ord(ch))):
                field = f"The planner checks the weather at C{ch}. " + COST_720
                self.assertIsNone(self.check(draft_720(cost_tradeoff=field)))

    def test_hyphen_only_inside_a_word(self):
        for text in ("The planner checks the - weather.", "The planner checks -weather.",
                     "The planner checks weather- terms."):
            with self.subTest(text=text):
                self.assertIsNone(self.check(draft_720(time_tradeoff=TIME_720 + " " + text)))
        accepted = self.check(draft_720(cost_tradeoff=COST_720.replace("laytime and demurrage terms",
                                                                         "charter-party terms")))
        self.assertIsNotNone(accepted)

    def test_whitespace_is_normalised(self):
        draft = self.check(draft_720(time_tradeoff="  " + TIME_720.replace(" ", "  \n") + "\t "))
        self.assertIsNotNone(draft)
        self.assertEqual(draft.time_tradeoff, TIME_720)

    def test_length_measured_after_stripping(self):
        exact = exact_length_field(600)
        over = exact_length_field(601)
        self.assertEqual((len(exact), len(over)), (600, 601))
        self.assertIsNotNone(self.check(draft_720(time_tradeoff="   " + exact + "  \n ")))
        self.assertIsNone(self.check(draft_720(time_tradeoff=over)))


_WORD_BY_LENGTH = {1: "c", 2: "at", 3: "the", 4: "fuel", 5: "speed", 6: "berths", 7: "arrival",
                   8: "schedule", 9: "simulated", 10: "comparison", 11: "consumption",
                   12: "illustrative"}


_LONGEST = max(_WORD_BY_LENGTH)


def exact_length_field(length):
    """A valid time field (M1, M2, M3) of exactly ``length`` characters."""
    head = "The faster option arrives earlier than the selected option."
    openings = ("The selected option", "The planner checks")
    budget = length - len(head)
    sentences = []
    for index, opening in enumerate(openings):
        share = budget // 2 if index == 0 else budget
        free_budget = share - len(opening) - 2  # leading space and final full stop
        words = []
        while free_budget > 0:
            room = free_budget - 1  # the space before the word
            word = _WORD_BY_LENGTH[min(_LONGEST, room)] if room - _LONGEST != 1 else _WORD_BY_LENGTH[_LONGEST - 2]
            words.append(word)
            free_budget -= len(word) + 1
        sentence = " " + opening + "".join(" " + w for w in words) + "."
        sentences.append(sentence)
        budget -= len(sentence)
    return head + "".join(sentences)


# Spec wording, written out independently of the implementation constants.
TIME_TERMS = {"earlier": "arrives earlier than", "later": "arrives later than",
              "same": "arrives at the same time as"}


COST_TERMS = {"higher": "has a higher fuel cost than", "lower": "has a lower fuel cost than",
              "equal": "has the same fuel cost as"}


M2 = "The selected option has an arrival at C that depends on the berth windows at B."
M3 = "The planner checks laytime and demurrage terms."
DRAFT_KEYS = ("time_tradeoff", "cost_tradeoff")

SPEC_VOCABULARY = """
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
""".split()


def m1(phrase, term):
    return f"{phrase[0].upper()}{phrase[1:]} {term} the selected option."


def true_time(role, fallback):
    return m1(role.phrase, TIME_TERMS[time_relation(role.scenario, fallback.selected)])


def true_cost(role, fallback):
    return m1(role.phrase, COST_TERMS[cost_relation(role.scenario, fallback.selected)])


def valid_draft(fallback):
    """A valid draft for any delay: the first offered role, true relations, M2 and M3."""
    role = offered_roles(fallback)[0]
    return {"time_tradeoff": f"{true_time(role, fallback)} {M2}",
            "cost_tradeoff": f"{true_cost(role, fallback)} {M3}"}


class OfferedRoleTests(unittest.TestCase):
    def test_roles_at_real_delays(self):
        self.assertEqual([(r.phrase, r.scenario.id) for r in offered_roles(fallback_at(0))],
                         [("the faster option", "increase_12_5"), ("the excluded option", "reduce_100_11")])
        for delay in (360, 720):
            with self.subTest(delay=delay):
                self.assertEqual([(r.phrase, r.scenario.id) for r in offered_roles(fallback_at(delay))],
                                 [("the faster option", "increase_12_5"), ("the same-time option", "keep_10")])

    def test_role_offered_only_for_a_single_scenario_group(self):
        fallback = fallback_at(720)
        keep, increase, _ = compare_scenarios(720).scenarios
        crowded = dataclasses.replace(fallback, earlier_costlier=(increase, keep), same_time_costlier=())
        self.assertEqual(offered_roles(crowded), ())
        later = dataclasses.replace(fallback, earlier_costlier=(), same_time_costlier=(), later_eligible=(keep,))
        self.assertEqual(offered_roles(later), (OfferedRole("the later eligible option", keep),))

    def test_relations_use_unrounded_values(self):
        _, increase, reduce = compare_scenarios(720).scenarios
        self.assertEqual(time_relation(increase, reduce), "earlier")
        self.assertEqual(time_relation(reduce, increase), "later")
        self.assertEqual(time_relation(reduce, reduce), "same")
        self.assertEqual(cost_relation(increase, reduce), "higher")
        self.assertEqual(cost_relation(reduce, increase), "lower")
        self.assertEqual(cost_relation(reduce, reduce), "equal")
        nearly = dataclasses.replace(reduce, fuel_cost_usd=reduce.fuel_cost_usd + Fraction(1, 10**9),
                                     eta_c=reduce.eta_c + timedelta(microseconds=1))
        self.assertEqual(cost_relation(nearly, reduce), "higher")
        self.assertEqual(time_relation(nearly, reduce), "later")


class ValidateDraftTemplateTests(unittest.TestCase):
    """T-V1 (templates), T-V3 and T-V7."""

    def setUp(self):
        self.fallback = fallback_at(720)

    def check(self, raw, fallback=None):
        return validate_draft(raw, fallback or self.fallback)

    def time_with(self, sentence):
        return self.check({"time_tradeoff": f"The faster option arrives earlier than the selected option. {sentence}",
                           "cost_tradeoff": COST_720 + " " + M2})

    def test_valid_drafts_at_real_delays(self):
        for delay in (0, 360, 720):
            with self.subTest(delay=delay):
                fallback = fallback_at(delay)
                self.assertIsNotNone(self.check(valid_draft(fallback), fallback))

    def test_role_words_inside_role_phrases_do_not_trigger_checks(self):
        self.assertIsNotNone(self.check({
            "time_tradeoff": "The faster option arrives earlier than the selected option. "
                             "The same-time option arrives at the same time as the selected option.",
            "cost_tradeoff": "The faster option has a higher fuel cost than the selected option. " + M2}))

    def test_rejected_sentences_at_720(self):
        for sentence in (
            "The selected option arrives earlier than the selected option.",
            "The faster option arrives later than the selected option.",
            "The same-time option arrives earlier than the selected option.",
            "The slower option arrives later than the selected option.",
            "The option arrives later than the selected option.",
            "The excluded option arrives later than the selected option.",  # not offered at 720
            "The later eligible option arrives later than the selected option.",
            "The faster option arrives earlier than the same-time option.",
            "The faster option arrives earlier than the selected option, and it is costlier.",
            "The faster option arrives earlier than the reference.",
            "The faster option does not arrive later than the selected option.",
            "The selected option keeps the faster arrival.",
            "The selected option keeps the faster option at B.",
            "The selected option keeps the same-time option at B.",
            "The planner checks the selected terms.",
            "The planner keeps the schedule.",  # M3 without an action word
            "The selected option keeps C.",  # fewer than three free words
            "The selected option " + " ".join(["keeps the"] * 13) + " schedule.",  # more than 25
            "The planner checks the same-time option terms.",
            "Planner checks the weather.",
            "The planners check the weather.",
            "The selected option.",
        ):
            with self.subTest(sentence=sentence):
                self.assertIsNone(self.time_with(sentence))

    def test_accepted_sentences_at_720(self):
        for sentence in (
            "The same-time option arrives at the same time as the selected option.",
            M2,
            M3,
            "The planner checks the charter-party terms, laytime and demurrage.",
            "THE SELECTED OPTION has an arrival at C that depends on the berth windows at B.",
            "The selected option " + " ".join(["keeps the"] * 12) + " schedule.",  # exactly 25
        ):
            with self.subTest(sentence=sentence):
                self.assertIsNotNone(self.time_with(sentence))

    def test_cost_relations_at_720(self):
        cost = "The faster option has a lower fuel cost than the selected option. " + M2
        self.assertIsNone(self.check({"time_tradeoff": TIME_720, "cost_tradeoff": cost}))
        same = "The same-time option has the same fuel cost as the selected option. " + M2
        self.assertIsNone(self.check({"time_tradeoff": TIME_720, "cost_tradeoff": same}))
        higher = "The same-time option has a higher fuel cost than the selected option. " + M2
        self.assertIsNotNone(self.check({"time_tradeoff": TIME_720, "cost_tradeoff": higher}))

    def test_role_not_offered_at_zero(self):
        fallback = fallback_at(0)
        draft = valid_draft(fallback)
        same_time = "The same-time option arrives at the same time as the selected option."
        self.assertIsNone(self.check({**draft, "time_tradeoff": draft["time_tradeoff"] + " " + same_time}, fallback))
        excluded = "The excluded option arrives later than the selected option."
        self.assertIsNotNone(self.check({**draft, "time_tradeoff": draft["time_tradeoff"] + " " + excluded}, fallback))

    def test_wrong_topic(self):
        cost_m1 = "The faster option has a higher fuel cost than the selected option."
        time_m1 = "The faster option arrives earlier than the selected option."
        self.assertIsNone(self.check({"time_tradeoff": f"{time_m1} {cost_m1} {M2}", "cost_tradeoff": COST_720}))
        self.assertIsNone(self.check({"time_tradeoff": TIME_720, "cost_tradeoff": f"{cost_m1} {time_m1}"}))
        self.assertIsNone(self.check({"time_tradeoff": f"{cost_m1} {M2}", "cost_tradeoff": f"{time_m1} {M3}"}))

    def test_field_needs_own_topic_comparison_when_a_role_is_offered(self):
        self.assertIsNone(self.check({"time_tradeoff": f"{M2} {M3}", "cost_tradeoff": COST_720}))
        self.assertIsNone(self.check({"time_tradeoff": TIME_720, "cost_tradeoff": f"{M2} {M3}"}))

    def test_no_comparison_needed_when_no_role_is_offered(self):
        keep, increase, _ = compare_scenarios(720).scenarios
        crowded = dataclasses.replace(self.fallback, earlier_costlier=(increase, keep), same_time_costlier=())
        self.assertIsNotNone(self.check({"time_tradeoff": M2, "cost_tradeoff": M3}, crowded))
        self.assertIsNone(self.check(VALID_720, crowded))  # the faster option is not offered there

    def test_draft_needs_a_reason_sentence(self):
        time_field = "The faster option arrives earlier than the selected option. " + M3
        self.assertIsNone(self.check({"time_tradeoff": time_field, "cost_tradeoff": COST_720}))
        self.assertIsNotNone(self.check({"time_tradeoff": time_field, "cost_tradeoff": COST_720 + " " + M2}))


class ValidateDraftRelationTests(unittest.TestCase):
    """T-V2: every delay, every offered role, every relation, both topics."""

    def test_only_the_true_relation_is_accepted(self):
        for delay in range(0, 721):
            fallback = fallback_at(delay)
            roles = offered_roles(fallback)
            self.assertTrue(roles)
            for role in roles:
                true_t, true_c = true_time(role, fallback), true_cost(role, fallback)
                for relation, term in TIME_TERMS.items():
                    expected = relation == time_relation(role.scenario, fallback.selected)
                    raw = {"time_tradeoff": f"{m1(role.phrase, term)} {M2}", "cost_tradeoff": true_c}
                    with self.subTest(delay=delay, role=role.phrase, relation=relation):
                        self.assertEqual(validate_draft(raw, fallback) is not None, expected)
                for relation, term in COST_TERMS.items():
                    expected = relation == cost_relation(role.scenario, fallback.selected)
                    raw = {"time_tradeoff": true_t, "cost_tradeoff": f"{m1(role.phrase, term)} {M2}"}
                    with self.subTest(delay=delay, role=role.phrase, relation=relation):
                        self.assertEqual(validate_draft(raw, fallback) is not None, expected)

    def test_same_time_and_equal_cost_cases(self):
        fallback = fallback_at(720)
        keep = compare_scenarios(720).scenarios[0]
        equal = dataclasses.replace(fallback, same_time_costlier=(
            dataclasses.replace(keep, fuel_cost_usd=fallback.selected.fuel_cost_usd),))
        raw = {"time_tradeoff": TIME_720,
               "cost_tradeoff": "The same-time option has the same fuel cost as the selected option. "
                                "The faster option has a higher fuel cost than the selected option."}
        self.assertIsNotNone(validate_draft(raw, equal))
        self.assertIsNone(validate_draft(raw, fallback))
        same_time = {"time_tradeoff": "The same-time option arrives at the same time as the selected option. " + M2,
                     "cost_tradeoff": COST_720}
        self.assertIsNotNone(validate_draft(same_time, fallback))


# T-V4: every sentence confirmed as wrongly accepted in review iterations 1 and 2.
CONFIRMED_FALSE_SENTENCES = {
    "R1 fronted baseline": "Unlike the selected option, the faster option is cheaper.",
    "R1 compared with": "Compared with the faster option, the selected option arrives earlier.",
    "R1 clause switch": "The faster option arrives earlier, and the selected option is costlier.",
    "R1 relative clause": "The selected option arrives later than the faster option, which is cheaper.",
    "R3 quarter": "The faster option arrives a quarter earlier than the selected option.",
    "R3 second": "The selected option comes second in arrival order.",
    "R4 quickest": "The faster option is the quickest.",
    "R6 private use": " arrives earlier.",
    "R7 zero width": "The faster option arrives earlier, so the planner sho​uld wait.",
    "S1 cheap": "The faster option is cheap.",
    "S1 late": "The faster option arrives late.",
    "S1 expensive": "The selected option is expensive.",
    "S2 non-role baseline": "The faster option arrives earlier than planned.",
    "S3 implicit negation": "The faster option fails to arrive earlier than the selected option.",
    "S4 identity": "The selected option is the faster option.",
    "S4 eligibility": "The faster option is excluded.",
    "S5 as much as": "The faster option costs as much as the selected option.",
    "S6 firstly": "Firstly, the planner keeps the reference.",
    "S6 twofold": "The faster option has a twofold fuel cost.",
    "S9 same fuel cost": "The faster option has the same fuel cost as the selected option.",
    "S9 same": "The planner checks the same terms.",
    "S9 equal": "The planner checks equal terms.",
    "S9 equally": "The planner checks the terms equally.",
    "S9 identical": "The planner checks identical terms.",
    "S15 combining mark": "The planner shóuld check the weather.",
    "S15 ligature": "The planner checks the ﬁrst window.",
}


class ValidateDraftConfirmedRegressionTests(unittest.TestCase):
    """T-V4: named regressions from review iterations 1 and 2, at delay 720."""

    TIME_M1 = "The faster option arrives earlier than the selected option."
    COST_M1 = "The faster option has a higher fuel cost than the selected option."

    def setUp(self):
        self.fallback = fallback_at(720)

    def with_sentence(self, key, sentence):
        time_field = self.TIME_M1 + (f" {sentence}" if key == "time_tradeoff" else f" {M2}")
        cost_field = self.COST_M1 + (f" {sentence}" if key == "cost_tradeoff" else f" {M2}")
        return {"time_tradeoff": time_field, "cost_tradeoff": cost_field}

    def test_control_with_a_valid_sentence_is_accepted(self):
        for key in DRAFT_KEYS:
            with self.subTest(key=key):
                self.assertIsNotNone(validate_draft(self.with_sentence(key, M3), self.fallback))

    def test_confirmed_false_sentences_are_rejected_in_both_fields(self):
        for name, sentence in CONFIRMED_FALSE_SENTENCES.items():
            for key in DRAFT_KEYS:
                with self.subTest(name=name, key=key):
                    self.assertIsNone(validate_draft(self.with_sentence(key, sentence), self.fallback))

    def test_generated_r1_forms_are_rejected_at_every_delay(self):
        # Both directions are generated, so the forms contradicting the
        # computed relations are always among them.
        for delay in range(0, 721):
            fallback = fallback_at(delay)
            for role in offered_roles(fallback):
                for cost_word, time_word in (("cheaper", "earlier"), ("costlier", "later")):
                    for sentence in (
                        f"Unlike the selected option, {role.phrase} is {cost_word}.",
                        f"Compared with {role.phrase}, the selected option arrives {time_word}.",
                        f"{role.phrase.capitalize()} arrives {time_word}, and the selected option is {cost_word}.",
                        f"The selected option arrives {time_word} than {role.phrase}, which is {cost_word}.",
                    ):
                        draft = valid_draft(fallback)
                        draft["time_tradeoff"] += f" {sentence}"
                        with self.subTest(delay=delay, sentence=sentence):
                            self.assertIsNone(validate_draft(draft, fallback))


class ValidateDraftVocabularyTests(unittest.TestCase):
    """T-V5: the closed vocabulary for M2 and M3."""

    def setUp(self):
        self.fallback = fallback_at(720)

    def with_sentence(self, sentence):
        return validate_draft({"time_tradeoff": TIME_720 + " " + sentence, "cost_tradeoff": COST_720},
                              self.fallback)

    def test_vocabulary_equals_the_spec(self):
        self.assertEqual(set(VOCABULARY), set(SPEC_VOCABULARY))

    def test_every_vocabulary_word_is_accepted(self):
        for word in SPEC_VOCABULARY:
            sentences = []
            if word not in SPEC_M2_ONLY_WORDS_CHANGE_4:  # Change 4: M2-only words only in M2
                sentences.append(f"The planner checks the {word} terms.")
            if word not in SPEC_M3_ONLY_WORDS_CHANGE_5:  # Change 3/4/5: M3-only words only in M3
                sentences.append(f"The selected option keeps the {word} data.")
            for sentence in sentences:
                with self.subTest(sentence=sentence):
                    self.assertIsNotNone(self.with_sentence(sentence))

    def test_excluded_words_are_rejected(self):
        for word in ("one", "two", "twelve", "hundred", "dozen", "half", "first", "second", "third", "firstly",
                     "twice", "double", "quarter", "pair", "couple", "single", "once", "several", "many", "few",
                     "more", "less", "most", "least", "faster", "slower", "cheaper", "costlier", "higher", "lower",
                     "earlier", "later", "longer", "shorter", "best", "worst", "quickest", "fastest", "cheapest",
                     "lowest", "optimal", "ideal", "cheap", "expensive", "costly", "late", "early", "fast", "slow",
                     "quick", "ahead", "behind", "before", "after", "good", "bad", "efficient", "not", "no", "never",
                     "cannot", "fails", "lacks", "none", "nothing", "eligible", "excluded", "ineligible", "should",
                     "must", "recommend", "recommended", "prefer", "choose", "advise", "suggest", "instead", "better",
                     "than", "same", "equal", "equally", "identical", "selected", "option", "met", "fulfilled",
                     "satisfied", "verified", "confirmed", "assessed", "compliant", "guaranteed", "safe"):
            with self.subTest(word=word):
                self.assertIsNone(self.with_sentence(f"The planner checks the {word} terms."))
                self.assertIsNone(self.with_sentence(f"The selected option keeps the {word} data."))

    def test_m3_needs_an_action_word(self):
        self.assertIsNone(self.with_sentence("The planner keeps the schedule."))
        for action in ("check", "checks", "review", "reviews", "consider", "considers", "weigh", "weighs",
                       "verify", "verifies", "confirm", "confirms", "assess", "assesses"):
            with self.subTest(action=action):
                self.assertIsNotNone(self.with_sentence(f"The planner {action} the laytime terms."))


# T-V8 (review 3): words that are valid only in planner sentences (M3).
SPEC_M3_ONLY_WORDS = """
charter-party term terms laytime demurrage emissions weather cargo contract contracts owner owners
charterer charterers conditions availability
""".split()


class ValidateDraftReviewThreeRegressionTests(unittest.TestCase):
    """T-V8: named regressions from review iteration 3, at delays 0, 360 and 720."""

    DELAYS = (0, 360, 720)

    def with_sentence(self, delay, sentence):
        fallback = fallback_at(delay)
        draft = valid_draft(fallback)
        draft["time_tradeoff"] += f" {sentence}"
        return validate_draft(draft, fallback)

    def test_t1_contractual_matters_in_a_reason_sentence_are_rejected(self):
        sentences = ["The selected option meets the charter-party terms and laytime."]
        sentences += [f"The selected option keeps the {word} data." for word in SPEC_M3_ONLY_WORDS]
        for delay in self.DELAYS:
            for sentence in sentences:
                with self.subTest(delay=delay, sentence=sentence):
                    self.assertIsNone(self.with_sentence(delay, sentence))

    def test_t2_reference_and_under_are_rejected(self):
        for delay in self.DELAYS:
            for sentence in ("The selected option is the reference.",
                             "The selected option still has the fuel cost of the reference.",
                             "The selected option keeps fuel cost under the reference.",
                             "The planner checks the reference terms.",
                             "The planner checks the terms under the contract."):
                with self.subTest(delay=delay, sentence=sentence):
                    self.assertIsNone(self.with_sentence(delay, sentence))

    def test_t1_the_same_words_are_accepted_in_a_planner_sentence(self):
        sentences = ["The planner checks the charter-party terms and laytime."]
        sentences += [f"The planner checks the {word} data." for word in SPEC_M3_ONLY_WORDS]
        for delay in self.DELAYS:
            for sentence in sentences:
                with self.subTest(delay=delay, sentence=sentence):
                    self.assertIsNotNone(self.with_sentence(delay, sentence))


# T-V9 (review 4): separate word lists for M2 and M3 (Design Notes, Change 4).
SPEC_M3_ONLY_WORDS_CHANGE_4 = SPEC_M3_ONLY_WORDS + """
contractual commercial operational operations terminal
check checks review reviews consider considers weigh weighs verify verifies confirm confirms assess assesses
""".split()
SPEC_M2_ONLY_WORDS_CHANGE_4 = """
meets meet fits fit matches match holds hold covers cover keeps keep reaches reach remains remain stays stay
""".split()


class ValidateDraftReviewFourRegressionTests(unittest.TestCase):
    """T-V9: named regressions from review iteration 4, at delay 720."""

    def setUp(self):
        self.fallback = fallback_at(720)

    def with_sentence(self, sentence):
        draft = valid_draft(self.fallback)
        draft["time_tradeoff"] += f" {sentence}"
        return validate_draft(draft, self.fallback)

    def test_confirmed_false_sentences_are_rejected(self):
        for name, sentence in (
            ("U1 contractual", "The selected option meets the contractual and commercial needs."),
            ("U1 terminal", "The selected option meets the terminal schedule at B."),
            ("U2 confirms", "The selected option confirms the berth window at B."),
            ("U2 verifies", "The selected option verifies the operational data."),
            ("U3 contract meets", "The planner checks the cargo, and the contract meets the laytime terms."),
        ):
            with self.subTest(name=name):
                self.assertIsNone(self.with_sentence(sentence))

    def test_m3_only_words_are_rejected_in_m2(self):
        for word in SPEC_M3_ONLY_WORDS_CHANGE_4:
            with self.subTest(word=word):
                self.assertIsNone(self.with_sentence(f"The selected option has the {word} data."))

    def test_m2_only_words_are_rejected_in_m3(self):
        for word in SPEC_M2_ONLY_WORDS_CHANGE_4:
            with self.subTest(word=word):
                self.assertIsNone(self.with_sentence(f"The planner checks the {word} data."))

    def test_positive_sentences_are_accepted(self):
        for sentence in ("The planner checks the charter-party terms and laytime.",
                         "The selected option has an arrival at C that depends on the berth windows at B."):
            with self.subTest(sentence=sentence):
                self.assertIsNotNone(self.with_sentence(sentence))

    def test_every_shared_word_is_accepted_in_both_sentence_types(self):
        shared = [w for w in SPEC_VOCABULARY
                  if w not in SPEC_M2_ONLY_WORDS_CHANGE_4 and w not in SPEC_M3_ONLY_WORDS_CHANGE_5]  # Change 5
        for word in shared:
            for sentence in (f"The selected option has the {word} data.", f"The planner checks the {word} data."):
                with self.subTest(sentence=sentence):
                    self.assertIsNotNone(self.with_sentence(sentence))


# T-V10 (code review, Change 5): decision and planner words only in planner
# sentences, so a reason sentence cannot present the policy selection as the
# planner's decision or as a decision at all.
SPEC_DECISION_WORDS_CHANGE_5 = "planner plan decision decisions decide decides".split()
SPEC_M3_ONLY_WORDS_CHANGE_5 = SPEC_M3_ONLY_WORDS_CHANGE_4 + SPEC_DECISION_WORDS_CHANGE_5


class ValidateDraftReviewFiveRegressionTests(unittest.TestCase):
    """T-V10: named regressions from the Story 1.4 code review (S2), at delays 0, 360 and 720."""

    DELAYS = (0, 360, 720)

    def with_sentence(self, delay, sentence):
        fallback = fallback_at(delay)
        draft = valid_draft(fallback)
        draft["time_tradeoff"] += f" {sentence}"
        return validate_draft(draft, fallback)

    def test_confirmed_false_sentences_are_rejected(self):
        for name, sentence in (
            ("S2 planner decision", "The selected option is the planner decision."),
            ("S2 policy decision of the planner", "The selected option is the policy decision of the planner."),
            ("S2 decides the plan", "The selected option decides the plan for the planner."),
            ("S2 is the plan", "The selected option is the plan for the voyage."),
        ):
            for delay in self.DELAYS:
                with self.subTest(name=name, delay=delay):
                    self.assertIsNone(self.with_sentence(delay, sentence))

    def test_decision_words_are_rejected_in_m2(self):
        for word in SPEC_DECISION_WORDS_CHANGE_5:
            for delay in self.DELAYS:
                with self.subTest(word=word, delay=delay):
                    self.assertIsNone(self.with_sentence(delay, f"The selected option has the {word} data."))

    def test_decision_words_are_accepted_in_m3(self):
        sentences = [f"The planner checks the {word} data." for word in SPEC_DECISION_WORDS_CHANGE_5]
        sentences += ["The planner weighs the trade-off and decides the plan.",
                      "The planner reviews the simulated results for the decision."]
        for sentence in sentences:
            for delay in self.DELAYS:
                with self.subTest(sentence=sentence, delay=delay):
                    self.assertIsNotNone(self.with_sentence(delay, sentence))

    def test_valid_reason_sentences_are_still_accepted(self):
        for sentence in ("The selected option has an arrival at C that depends on the berth windows at B.",
                         "The selected option follows the policy for the simulated results."):
            for delay in self.DELAYS:
                with self.subTest(sentence=sentence, delay=delay):
                    self.assertIsNotNone(self.with_sentence(delay, sentence))

    def test_partition_equals_the_spec(self):
        self.assertEqual(set(M3_ONLY_WORDS), set(SPEC_M3_ONLY_WORDS_CHANGE_5))
        self.assertEqual(set(M2_ONLY_WORDS), set(SPEC_M2_ONLY_WORDS_CHANGE_4))
        self.assertEqual(set(VOCABULARY), set(SPEC_VOCABULARY))  # vocabulary unchanged, only partitioned


LIVE_LABEL = ("Live AI explanation — trade-off text by Claude (claude-sonnet-5-5); "
              "scenario selection and all figures by VoyageAI")


class LiveSourceTests(unittest.TestCase):
    def test_live_label_is_exact(self):
        self.assertEqual(ExplanationSource.LIVE_AI.value, LIVE_LABEL)
        self.assertEqual(LIVE_AI_MODEL, "claude-sonnet-5-5")

    def test_fallback_has_no_draft(self):
        for delay in (0, 360, 720):
            with self.subTest(delay=delay):
                self.assertIsNone(fallback_at(delay).draft)


class ResolveLiveTests(unittest.TestCase):
    def test_valid_draft_gives_live_explanation(self):
        for delay in (0, 360, 720):
            with self.subTest(delay=delay):
                comparison = compare_scenarios(delay)
                recommendation = recommend(comparison)
                fallback = fallback_explanation(comparison, recommendation)
                raw = valid_draft(fallback)
                port = ReturningPort(raw)
                result = resolve_explanation(comparison, recommendation, port)
                self.assertEqual(len(port.calls), 1)
                self.assertIs(result.source, ExplanationSource.LIVE_AI)
                self.assertEqual(result.label, LIVE_LABEL)
                self.assertEqual(result.draft, validate_draft(raw, fallback))
                self.assertEqual(dataclasses.replace(result, source=fallback.source, draft=None), fallback)
                self.assertEqual(result.selected.id, recommendation.selected_id)

    def test_invalid_draft_gives_unchanged_fallback(self):
        for delay in (360, 720):
            fallback = fallback_at(delay)
            bad = valid_draft(fallback)
            bad["time_tradeoff"] += " The planner should wait."
            for raw in (bad, {**valid_draft(fallback), "extra": "x"}, "text", None):
                with self.subTest(delay=delay, raw=raw):
                    comparison, recommendation, result = resolve(delay, ReturningPort(raw))
                    self.assertEqual(result, fallback_explanation(comparison, recommendation))
                    self.assertIsNone(result.draft)

    def test_validation_runs_outside_the_port_error_handling(self):
        port = ReturningPort(VALID_720)
        with mock.patch("voyageai.application.explanation.validate_draft", side_effect=RuntimeError("bug")):
            with self.assertRaises(RuntimeError):
                resolve(720, port)
        self.assertEqual(len(port.calls), 1)


if __name__ == "__main__":
    unittest.main()


