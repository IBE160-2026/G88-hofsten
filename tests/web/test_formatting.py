import unittest
from datetime import datetime
from fractions import Fraction

from voyageai.presentation.formatting import (
    format_cost,
    format_fuel,
    format_minutes,
    format_number,
    format_speed,
    format_time,
    format_wait,
    round_half_up,
)


class FormattingTests(unittest.TestCase):
    def test_round_half_up_is_exact(self):
        self.assertEqual(round_half_up(Fraction(5, 1000), 2), Fraction(1, 100))
        self.assertEqual(round_half_up(Fraction(4999, 1000000), 2), Fraction(0))
        self.assertEqual(round_half_up(Fraction(25, 10), 0), 3)  # not banker's rounding
        self.assertEqual(round_half_up(Fraction(35, 10), 0), 4)

    def test_time(self):
        self.assertEqual(format_time(datetime(2026, 6, 3, 18, 0)), "3 June 18:00")
        self.assertEqual(format_time(datetime(2026, 6, 3, 17, 59, 29, 999999)), "3 June 17:59")
        self.assertEqual(format_time(datetime(2026, 6, 3, 17, 59, 30)), "3 June 18:00")
        self.assertEqual(format_time(datetime(2026, 6, 3, 23, 59, 30)), "4 June 00:00")

    def test_minutes_singular_and_plural(self):
        self.assertEqual(format_minutes(0), "0 minutes")
        self.assertEqual(format_minutes(1), "1 minute")
        self.assertEqual(format_minutes(2), "2 minutes")
        self.assertEqual(format_minutes(720), "720 minutes")

    def test_wait(self):
        self.assertEqual(format_wait(0), "0 hours")
        self.assertEqual(format_wait(1), "1 minute")
        self.assertEqual(format_wait(30), "30 minutes")
        self.assertEqual(format_wait(60), "1 hour")
        self.assertEqual(format_wait(61), "1 hour 1 minute")
        self.assertEqual(format_wait(360), "6 hours")
        self.assertEqual(format_wait(719), "11 hours 59 minutes")
        self.assertEqual(format_wait(720), "12 hours")

    def test_fuel(self):
        self.assertEqual(format_fuel(Fraction(181, 4)), "45.250 tonnes")
        self.assertEqual(format_fuel(Fraction(495, 8)), "61.875 tonnes")
        self.assertEqual(format_fuel(Fraction(52965, 1331)), "39.793 tonnes")
        self.assertEqual(format_fuel(Fraction(213191, 5324)), "40.043 tonnes")
        self.assertEqual(format_fuel(Fraction(0)), "0.000 tonnes")
        self.assertEqual(format_fuel(Fraction(12345, 1000) + Fraction(5, 10000)), "12.346 tonnes")

    def test_cost(self):
        self.assertEqual(format_cost(Fraction(27150)), "USD 27,150.00")
        self.assertEqual(format_cost(Fraction(37125)), "USD 37,125.00")
        self.assertEqual(format_cost(Fraction(2889000, 121)), "USD 23,876.03")
        self.assertEqual(format_cost(Fraction(213191, 5324) * 600), "USD 24,026.03")
        self.assertEqual(format_cost(Fraction(1005, 1000)), "USD 1.01")

    def test_speed(self):
        self.assertEqual(format_speed(Fraction(10)), "10 knots")
        self.assertEqual(format_speed(Fraction(25, 2)), "12.5 knots")
        self.assertEqual(format_speed(Fraction(100, 11)), "100/11 knots (about 9.09)")

    def test_number_never_float(self):
        self.assertEqual(format_number(Fraction(600)), "600")
        self.assertEqual(format_number(Fraction(25, 2)), "12.5")
        self.assertEqual(format_number(Fraction(100, 11)), "100/11")


if __name__ == "__main__":
    unittest.main()
