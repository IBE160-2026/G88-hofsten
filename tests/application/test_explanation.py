import dataclasses
import unittest
from datetime import timedelta
from fractions import Fraction
from pathlib import Path

from voyageai.application.explanation import (
    MOCK_HEADLINE,
    MOCK_PARAGRAPHS,
    ExplanationSource,
    ExplanationPort,
    FallbackExplanation,
    fallback_explanation,
    resolve_explanation,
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


if __name__ == "__main__":
    unittest.main()
