import dataclasses
import unittest
from datetime import datetime, timedelta
from fractions import Fraction

from voyageai.domain.recommendation import (
    REFERENCE_SCENARIO_ID,
    RecommendationResult,
    recommend,
)
from voyageai.domain.scenarios import ComparisonResult, compare_scenarios

KEEP, INCREASE, REDUCE = "keep_10", "increase_12_5", "reduce_100_11"


def synthetic(delay, *rows):
    """Comparison with chosen ETA C / cost; other fields copied from a real result."""
    base = compare_scenarios(0).scenarios
    scenarios = tuple(
        dataclasses.replace(template, id=sid, eta_c=eta_c, fuel_cost_usd=cost)
        for template, (sid, eta_c, cost) in zip(base, rows)
    )
    return ComparisonResult(delay_minutes=delay, scenarios=scenarios)


T0 = datetime(2026, 6, 6, 0, 0)


class RecommendationOracleTests(unittest.TestCase):
    def test_reference_is_keep_10(self):
        self.assertEqual(REFERENCE_SCENARIO_ID, KEEP)

    def test_zero_hour(self):
        result = recommend(compare_scenarios(0))
        self.assertEqual(result, RecommendationResult(
            delay_minutes=0, selected_id=KEEP, reference_id=KEEP, eligible_ids=(KEEP, INCREASE)))

    def test_359_and_360_switch(self):
        self.assertEqual(recommend(compare_scenarios(359)).selected_id, KEEP)
        self.assertEqual(recommend(compare_scenarios(360)).selected_id, REDUCE)

    def test_six_hour_all_eligible(self):
        result = recommend(compare_scenarios(360))
        self.assertEqual(result.eligible_ids, (KEEP, INCREASE, REDUCE))
        self.assertEqual(result.selected_id, REDUCE)
        self.assertEqual(result.delay_minutes, 360)

    def test_twelve_hour(self):
        result = recommend(compare_scenarios(720))
        self.assertEqual(result.selected_id, REDUCE)
        self.assertEqual(result.reference_id, KEEP)
        self.assertEqual(result.eligible_ids, (KEEP, INCREASE, REDUCE))

    def test_every_valid_delay(self):
        for delay in range(0, 721):
            with self.subTest(delay=delay):
                expected = KEEP if delay < 360 else REDUCE
                self.assertEqual(recommend(compare_scenarios(delay)).selected_id, expected)

    def test_deterministic(self):
        comparison = compare_scenarios(500)
        self.assertEqual(recommend(comparison), recommend(comparison))


class RecommendationPolicyTests(unittest.TestCase):
    def test_cost_tie_breaks_to_earliest_eta_c(self):
        comparison = synthetic(
            0,
            (KEEP, T0, Fraction(300)),
            (INCREASE, T0 - timedelta(hours=1), Fraction(100)),
            (REDUCE, T0 - timedelta(hours=2), Fraction(100)),
        )
        self.assertEqual(recommend(comparison).selected_id, REDUCE)

    def test_tie_break_uses_unrounded_eta(self):
        comparison = synthetic(
            0,
            (KEEP, T0, Fraction(100)),
            (INCREASE, T0 - timedelta(microseconds=1), Fraction(100)),
            (REDUCE, T0, Fraction(200)),
        )
        self.assertEqual(recommend(comparison).selected_id, INCREASE)

    def test_unrounded_cost_decides(self):
        comparison = synthetic(
            0,
            (KEEP, T0, Fraction(100) + Fraction(1, 1000)),
            (INCREASE, T0, Fraction(100)),
            (REDUCE, T0 - timedelta(hours=1), Fraction(100) + Fraction(1, 1000)),
        )
        self.assertEqual(recommend(comparison).selected_id, INCREASE)

    def test_later_than_reference_never_selected_even_if_cheapest(self):
        comparison = synthetic(
            0,
            (KEEP, T0, Fraction(500)),
            (INCREASE, T0 - timedelta(hours=1), Fraction(900)),
            (REDUCE, T0 + timedelta(microseconds=1), Fraction(0)),
        )
        result = recommend(comparison)
        self.assertEqual(result.selected_id, KEEP)
        self.assertEqual(result.eligible_ids, (KEEP, INCREASE))

    def test_equal_to_reference_is_eligible(self):
        comparison = synthetic(
            0,
            (KEEP, T0, Fraction(500)),
            (INCREASE, T0 + timedelta(hours=1), Fraction(1)),
            (REDUCE, T0, Fraction(400)),
        )
        result = recommend(comparison)
        self.assertEqual(result.selected_id, REDUCE)
        self.assertEqual(result.eligible_ids, (KEEP, REDUCE))

    def test_result_is_immutable(self):
        result = recommend(compare_scenarios(0))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.selected_id = REDUCE
        self.assertIsInstance(result.eligible_ids, tuple)


if __name__ == "__main__":
    unittest.main()
