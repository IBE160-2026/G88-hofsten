import dataclasses
from pathlib import Path
import subprocess
import sys
import unittest
from datetime import datetime, timedelta
from fractions import Fraction

from voyageai.application.explanation import ExplanationSource, fallback_explanation
from voyageai.application.open_sample import open_sample
from voyageai.domain.recommendation import recommend
from voyageai.domain.sample_voyage import (
    MAX_DELAY_MINUTES,
    MIN_DELAY_MINUTES,
    SAMPLE_VOYAGE,
    affected_departure,
)


class SampleFixtureTests(unittest.TestCase):
    def test_route_and_legs(self):
        self.assertEqual(SAMPLE_VOYAGE.route, ("A", "B", "C"))
        ab, bc = SAMPLE_VOYAGE.legs
        self.assertEqual((ab.origin, ab.destination), ("A", "B"))
        self.assertEqual(ab.distance_nm, Fraction(600))
        self.assertEqual(ab.planned_speed_knots, Fraction(10))
        self.assertEqual((bc.origin, bc.destination), ("B", "C"))
        self.assertEqual(bc.distance_nm, Fraction(300))
        self.assertEqual(bc.planned_speed_knots, Fraction(10))

    def test_schedule_and_windows(self):
        departure = SAMPLE_VOYAGE.scheduled_departure
        self.assertEqual((departure.month, departure.day, departure.hour, departure.minute), (6, 1, 0, 0))
        self.assertIsNone(departure.tzinfo)
        windows = [
            (w.port, w.opens.month, w.opens.day, w.opens.hour, w.closes.day, w.closes.hour)
            for w in SAMPLE_VOYAGE.berth_windows
        ]
        self.assertEqual(windows, [("B", 6, 3, 6, 3, 18), ("B", 6, 4, 6, 4, 18)])

    def test_fixture_is_immutable(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            SAMPLE_VOYAGE.scheduled_departure = datetime(2026, 6, 2)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            SAMPLE_VOYAGE.legs[0].planned_speed_knots = Fraction(12)
        self.assertIsInstance(SAMPLE_VOYAGE.legs, tuple)
        self.assertIsInstance(SAMPLE_VOYAGE.berth_windows, tuple)

    def test_domain_does_not_import_flask(self):
        import voyageai.domain.sample_voyage as sample_module
        import voyageai.domain.recommendation as recommendation_module
        import voyageai.domain.scenarios as scenarios_module

        for module in (sample_module, scenarios_module, recommendation_module):
            with self.subTest(module=module.__name__):
                self.assertNotIn("flask", vars(module))
                source = Path(module.__file__).read_text(encoding="utf-8")
                self.assertNotIn("import flask", source.lower())
                self.assertNotIn("from flask", source.lower())

    def test_domain_and_application_do_not_load_flask(self):
        code = (
            "import sys\n"
            "import voyageai.domain.sample_voyage\n"
            "import voyageai.domain.scenarios\n"
            "import voyageai.domain.recommendation\n"
            "import voyageai.application.open_sample\n"
            "voyageai.domain.recommendation.recommend(voyageai.domain.scenarios.compare_scenarios(720))\n"
            "voyageai.application.open_sample.open_sample(360)\n"
            "assert 'flask' not in sys.modules, sorted(m for m in sys.modules if m.startswith('flask'))\n"
        )
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


class ImportIsolationTests(unittest.TestCase):
    """T-D1 (Story 1.4): domain and application load neither Flask nor the provider SDK."""

    def test_domain_and_application_load_neither_flask_nor_anthropic(self):
        code = (
            "import sys\n"
            "import voyageai.domain.sample_voyage\n"
            "import voyageai.domain.scenarios\n"
            "import voyageai.domain.recommendation\n"
            "import voyageai.application.explanation as explanation\n"
            "import voyageai.application.open_sample\n"
            "comparison = voyageai.domain.scenarios.compare_scenarios(720)\n"
            "recommendation = voyageai.domain.recommendation.recommend(comparison)\n"
            "fallback = explanation.fallback_explanation(comparison, recommendation)\n"
            "explanation.validate_draft({'time_tradeoff': 'x.', 'cost_tradeoff': 'y.'}, fallback)\n"
            "voyageai.application.open_sample.open_sample(360)\n"
            "loaded = sorted(m for m in sys.modules if m.split('.')[0] in ('flask', 'anthropic', 'httpx2'))\n"
            "assert not loaded, loaded\n"
        )
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


class AffectedDepartureTests(unittest.TestCase):
    def test_zero_delay_is_original_departure(self):
        self.assertEqual(affected_departure(0), SAMPLE_VOYAGE.scheduled_departure)

    def test_valid_delays(self):
        base = SAMPLE_VOYAGE.scheduled_departure
        self.assertEqual(affected_departure(1), base.replace(minute=1))
        self.assertEqual(affected_departure(360), base.replace(hour=6))
        self.assertEqual(affected_departure(720), base.replace(hour=12))

    def test_bounds(self):
        self.assertEqual(MIN_DELAY_MINUTES, 0)
        self.assertEqual(MAX_DELAY_MINUTES, 720)

    def test_invalid_delays_raise_and_are_not_clamped(self):
        for bad in (-1, 721, 10_000, 1.5, 360.0, float("inf"), float("nan"), "360", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    affected_departure(bad)

    def test_repeated_edits_do_not_accumulate(self):
        first = open_sample(720)
        for delay in (360, 0):
            open_sample(delay)
        final = open_sample(720)
        self.assertEqual(final.delay_minutes, first.delay_minutes)
        self.assertEqual(final.departure_from_a, first.departure_from_a)
        self.assertEqual(final.comparison, first.comparison)
        self.assertEqual(SAMPLE_VOYAGE.scheduled_departure.hour, 0)

    def test_open_sample_default_is_zero(self):
        view = open_sample()
        self.assertEqual(view.delay_minutes, 0)
        self.assertEqual(view.departure_from_a, SAMPLE_VOYAGE.scheduled_departure)
        self.assertIs(view.voyage, SAMPLE_VOYAGE)
        self.assertEqual(view.comparison.delay_minutes, 0)

    def test_repeated_edits_show_current_recommendation_and_explanation(self):
        first = open_sample(720)
        views = [first] + [open_sample(delay) for delay in (360, 0, 720)]
        for view, delay in zip(views, (720, 360, 0, 720)):
            with self.subTest(delay=delay):
                self.assertEqual(view.recommendation, recommend(view.comparison))
                self.assertEqual(view.recommendation.delay_minutes, delay)
                self.assertEqual(view.explanation, fallback_explanation(view.comparison, view.recommendation))
                self.assertIn(view.explanation.selected, view.comparison.scenarios)
        self.assertIs(views[0].explanation.source, ExplanationSource.MOCK)
        self.assertIs(views[1].explanation.source, ExplanationSource.RULE_BASED)
        self.assertIs(views[2].explanation.source, ExplanationSource.RULE_BASED)
        self.assertEqual(views[3], first)

    def test_failing_port_is_passed_through_and_falls_back(self):
        calls = []

        class FailingPort:
            def explain(self, comparison, recommendation):
                calls.append(comparison.delay_minutes)
                raise RuntimeError("unavailable")

        for delay in (720, 360):
            with self.subTest(delay=delay):
                self.assertEqual(open_sample(delay, explanation_port=FailingPort()), open_sample(delay))
        self.assertEqual(calls, [720, 360])

    def test_invalid_delay_raises_before_port_is_called(self):
        calls = []

        class RecordingPort:
            def explain(self, comparison, recommendation):
                calls.append(comparison)

        for bad in (-1, 721, "abc", 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    open_sample(bad, explanation_port=RecordingPort())
        self.assertEqual(calls, [])

    def test_stay_at_b_is_twelve_hours(self):
        self.assertEqual(SAMPLE_VOYAGE.stay_at_b, timedelta(hours=12))


if __name__ == "__main__":
    unittest.main()
