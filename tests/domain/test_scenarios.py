import dataclasses
import unittest
from datetime import datetime, timedelta
from fractions import Fraction

from voyageai.domain.sample_voyage import SAMPLE_VOYAGE
from voyageai.domain.scenarios import (
    SCENARIOS,
    ComparisonResult,
    ScenarioResult,
    check_leg_speed,
    compare_scenarios,
)

LABELS = ("Keep 10 knots", "Increase to 12.5 knots", "Reduce to 100/11 knots on A–B")


def june(day, hour, minute=0):
    return SAMPLE_VOYAGE.scheduled_departure.replace(day=day, hour=hour, minute=minute)


class ComparisonShapeTests(unittest.TestCase):
    def test_three_scenarios_in_prd_order_with_exact_speeds(self):
        result = compare_scenarios(0)
        self.assertIsInstance(result, ComparisonResult)
        self.assertIsInstance(result.scenarios, tuple)
        self.assertEqual(tuple(s.label for s in result.scenarios), LABELS)
        self.assertEqual(
            tuple(s.ab_speed_knots for s in result.scenarios),
            (Fraction(10), Fraction(25, 2), Fraction(100, 11)),
        )
        for s in result.scenarios:
            self.assertEqual(s.bc_speed_knots, Fraction(10))
        self.assertEqual(len({s.id for s in result.scenarios}), 3)
        self.assertEqual(tuple(s.label for s in SCENARIOS), LABELS)

    def test_field_types_follow_ad7(self):
        for delay in (0, 1, 359, 360, 361, 719, 720):
            result = compare_scenarios(delay)
            self.assertIs(type(result.delay_minutes), int)
            self.assertEqual(result.delay_minutes, delay)
            for s in result.scenarios:
                with self.subTest(delay=delay, scenario=s.id):
                    self.assertIsInstance(s, ScenarioResult)
                    for name in ("ab_speed_knots", "bc_speed_knots", "ab_fuel_tonnes", "bc_fuel_tonnes",
                                 "wait_fuel_tonnes", "total_fuel_tonnes", "fuel_cost_usd"):
                        self.assertIs(type(getattr(s, name)), Fraction, name)
                    for name in ("eta_b", "eta_c"):
                        self.assertIs(type(getattr(s, name)), datetime, name)
                        self.assertIsNone(getattr(s, name).tzinfo)
                    self.assertIs(type(s.berth_wait_minutes), int)
                    self.assertIs(type(s.id), str)
                    self.assertIs(type(s.label), str)

    def test_results_are_immutable(self):
        result = compare_scenarios(720)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.delay_minutes = 0
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.scenarios[0].fuel_cost_usd = Fraction(0)
        with self.assertRaises(TypeError):
            result.scenarios[0] = result.scenarios[1]


class OracleTests(unittest.TestCase):
    def assert_row(self, s, eta_b, wait_minutes, eta_c, ab_fuel, wait_fuel, bc_fuel, total, cost):
        self.assertEqual(s.eta_b, eta_b)
        self.assertEqual(s.berth_wait_minutes, wait_minutes)
        self.assertEqual(s.eta_c, eta_c)
        self.assertEqual(s.ab_fuel_tonnes, ab_fuel)
        self.assertEqual(s.wait_fuel_tonnes, wait_fuel)
        self.assertEqual(s.bc_fuel_tonnes, bc_fuel)
        self.assertEqual(s.total_fuel_tonnes, total)
        self.assertEqual(s.total_fuel_tonnes, s.ab_fuel_tonnes + s.wait_fuel_tonnes + s.bc_fuel_tonnes)
        self.assertEqual(s.fuel_cost_usd, cost)
        self.assertEqual(s.fuel_cost_usd, s.total_fuel_tonnes * 600)

    def test_twelve_hour_baseline(self):
        keep, increase, reduce = compare_scenarios(720).scenarios
        self.assert_row(keep, june(4, 0), 360, june(6, 0), Fraction(30), Fraction(1, 4), Fraction(15),
                        Fraction(181, 4), Fraction(27150))
        self.assert_row(increase, june(3, 12), 0, june(5, 6), Fraction(375, 8), Fraction(0), Fraction(15),
                        Fraction(495, 8), Fraction(37125))
        self.assert_row(reduce, june(4, 6), 0, june(6, 0), Fraction(33000, 1331), Fraction(0), Fraction(15),
                        Fraction(52965, 1331), Fraction(2889000, 121))

    def test_six_hour_oracle(self):
        keep, increase, reduce = compare_scenarios(360).scenarios
        self.assert_row(keep, june(3, 18), 720, june(6, 0), Fraction(30), Fraction(1, 2), Fraction(15),
                        Fraction(91, 2), Fraction(27300))
        self.assert_row(increase, june(3, 6), 0, june(5, 0), Fraction(375, 8), Fraction(0), Fraction(15),
                        Fraction(495, 8), Fraction(37125))
        self.assert_row(reduce, june(4, 0), 360, june(6, 0), Fraction(33000, 1331), Fraction(1, 4), Fraction(15),
                        Fraction(213191, 5324), Fraction(213191, 5324) * 600)

    def test_zero_delay(self):
        keep, increase, reduce = compare_scenarios(0).scenarios
        self.assertEqual((keep.eta_b, keep.berth_wait_minutes), (june(3, 12), 0))
        self.assertEqual((increase.eta_b, increase.berth_wait_minutes), (june(3, 0), 360))
        self.assertEqual((reduce.eta_b, reduce.berth_wait_minutes), (june(3, 18), 720))

    def test_fr3_boundary_table(self):
        table = {
            0: ((june(3, 12), 0), (june(3, 0), 360), (june(3, 18), 720)),
            360: ((june(3, 18), 720), (june(3, 6), 0), (june(4, 0), 360)),
            720: ((june(4, 0), 360), (june(3, 12), 0), (june(4, 6), 0)),
        }
        for delay, expected in table.items():
            with self.subTest(delay=delay):
                actual = tuple((s.eta_b, s.berth_wait_minutes) for s in compare_scenarios(delay).scenarios)
                self.assertEqual(actual, expected)

    def test_window_boundaries_keep_10(self):
        cases = {359: (june(3, 17, 59), 0), 360: (june(3, 18), 720), 361: (june(3, 18, 1), 719)}
        for delay, (eta_b, wait) in cases.items():
            with self.subTest(delay=delay):
                keep = compare_scenarios(delay).scenarios[0]
                self.assertEqual(keep.eta_b, eta_b)
                self.assertEqual(keep.berth_wait_minutes, wait)

    def test_every_valid_delay_has_defined_wait(self):
        port_b = SAMPLE_VOYAGE.legs[0].destination
        windows = tuple(w for w in SAMPLE_VOYAGE.berth_windows if w.port == port_b)
        self.assertTrue(windows)
        for delay in range(0, 721):
            for s in compare_scenarios(delay).scenarios:
                wait = timedelta(minutes=s.berth_wait_minutes)
                start = s.eta_b + wait
                self.assertGreaterEqual(s.berth_wait_minutes, 0)
                self.assertTrue(any(w.opens <= start < w.closes for w in windows), (delay, s.id))
                self.assertEqual(s.eta_c, start + SAMPLE_VOYAGE.stay_at_b + timedelta(hours=30))

    def test_repeated_edits_do_not_accumulate(self):
        first = compare_scenarios(720)
        for delay in (360, 0):
            compare_scenarios(delay)
        self.assertEqual(compare_scenarios(720), first)

    def test_invalid_delay_raises(self):
        for bad in (-1, 721, 1.5, "360", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    compare_scenarios(bad)


class SpeedLimitTests(unittest.TestCase):
    def test_bounds_are_inclusive(self):
        self.assertEqual(check_leg_speed(8), Fraction(8))
        self.assertEqual(check_leg_speed(Fraction(13)), Fraction(13))
        self.assertEqual(check_leg_speed(Fraction(100, 11)), Fraction(100, 11))

    def test_outside_bounds_raise_and_are_not_clamped(self):
        for bad in (Fraction(799, 100), Fraction(1301, 100), 0, -10, 14):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    check_leg_speed(bad)

    def test_non_exact_speed_rejected(self):
        for bad in (10.0, "10", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    check_leg_speed(bad)


if __name__ == "__main__":
    unittest.main()
