import os
import re
import unittest

from voyageai import create_app

# Offline guard (Story 1.4 code review D1): remove the live-AI key here too,
# because tests/web/__init__.py does not run when this module is loaded alone.
os.environ.pop("VOYAGEAI_AI_API_KEY", None)

SIMULATED_LABEL = "simulated, illustrative sample. It is not live voyage data."
UNVALIDATED_LABEL = "planner needs have not been validated"


def compact_html(html):
    """Drop whitespace between tags so tests don't depend on template indentation."""
    return re.sub(r">\s+<", "><", html)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def get(self, query=None):
        return self.client.get("/", query_string=query)

    def assert_result(self, html, minutes, departure):
        unit = "minute" if minutes == 1 else "minutes"
        self.assertIn(f'data-testid="current-delay">{minutes} {unit}<', html)
        self.assertIn(f"departure delay of <strong>{minutes} {unit}</strong>", html)
        self.assertIn(f'data-testid="affected-departure">{departure}<', html)
        self.assertIn(f'value="{minutes}"', html)
        self.assertNotIn("Invalid delay", html)

    def assert_no_result(self, html):
        self.assertNotIn('data-testid="current-delay"', html)
        self.assertNotIn('data-testid="affected-departure"', html)
        self.assertNotIn('data-testid="comparison"', html)
        self.assertNotIn('data-testid="scenario-', html)

    def assert_comparison(self, html, rows):
        self.assertIn('data-testid="comparison"', html)
        compact = compact_html(html)
        positions = []
        for label, speed, eta_b, wait, eta_c, fuel, cost in rows:
            row = (f'<th scope="row">{label}</th><td>{speed}</td><td>{eta_b}</td>'
                   f'<td>{wait}</td><td>{eta_c}</td><td>{fuel}</td><td>{cost}</td>')
            self.assertIn(row, compact)
            positions.append(compact.index(row))
        self.assertEqual(positions, sorted(positions), "scenarios not in PRD order")
        self.assertEqual(html.count('data-testid="scenario-'), 3)
        self.assertIn("Simulated comparison", html)
        self.assertIn("B-C stays at 10 knots", html)
        self.assertIn("not commercial estimates", html)
        self.assertIn("fuel during the departure delay and port stays, port fees, demurrage", html)
        lowered = html.lower()
        for phrase in ("meets window", "meets the window", "on time"):
            self.assertNotIn(phrase, lowered)
        # Story 1.3: the recommendation section may say "recommend"; the comparison may not.
        start = html.index('data-testid="comparison"')
        comparison_section = html[start:html.index("</section>", start)]
        self.assertNotIn("recommend", comparison_section.lower())

    def test_debug_off_and_no_login(self):
        self.assertFalse(self.app.debug)
        response = self.get()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("login", response.get_data(as_text=True).lower())

    def test_initial_get_shows_sample_and_default(self):
        response = self.get()
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("A → B → C", html)
        self.assertIn("<td>A-B</td>", html)
        self.assertIn("<td>600</td>", html)
        self.assertIn("<td>B-C</td>", html)
        self.assertIn("<td>300</td>", html)
        self.assertEqual(html.count("<td>10</td>"), 2)
        self.assertIn("<td>3 June 06:00</td>", html)
        self.assertIn("<td>3 June 18:00</td>", html)
        self.assertIn("<td>4 June 06:00</td>", html)
        self.assertIn("<td>4 June 18:00</td>", html)
        self.assertIn(SIMULATED_LABEL, html)
        self.assertIn(UNVALIDATED_LABEL, html)
        self.assert_result(html, 0, "1 June 00:00")
        self.assertIn('value="0"', html)
        self.assert_comparison(html, [
            ("Keep 10 knots", "10 knots", "3 June 12:00", "0 hours", "5 June 06:00", "45.000 tonnes", "USD 27,000.00"),
            ("Increase to 12.5 knots", "12.5 knots", "3 June 00:00", "6 hours", "5 June 00:00", "62.125 tonnes", "USD 37,275.00"),
            ("Reduce to 100/11 knots on A–B", "100/11 knots (about 9.09)", "3 June 18:00", "12 hours", "6 June 00:00",
             "40.293 tonnes", "USD 24,176.03"),
        ])

    def test_valid_delays(self):
        cases = {
            "0": (0, "1 June 00:00"),
            "1": (1, "1 June 00:01"),
            "360": (360, "1 June 06:00"),
            "719": (719, "1 June 11:59"),
            "720": (720, "1 June 12:00"),
            # Zero-padded integers are valid and normalized (build triage BH4).
            "0007": (7, "1 June 00:07"),
            "0720": (720, "1 June 12:00"),
        }
        for raw, (minutes, departure) in cases.items():
            with self.subTest(raw=raw):
                response = self.get({"delay": raw})
                html = response.get_data(as_text=True)
                self.assertEqual(response.status_code, 200)
                self.assert_result(html, minutes, departure)
                self.assertIn(SIMULATED_LABEL, html)
                self.assertIn(UNVALIDATED_LABEL, html)

    def test_invalid_delays_show_error_and_no_result(self):
        for raw in ("", " ", "abc", "inf", "-inf", "nan", "Infinity", "1.5", "360.0", "1e2",
                    "-1", "-0", "+5", "721", "1000", "9" * 5000, "٣", "1 0"):
            with self.subTest(raw=raw[:20]):
                response = self.get({"delay": raw})
                html = response.get_data(as_text=True)
                self.assertEqual(response.status_code, 400)
                self.assertIn("Invalid delay", html)
                self.assertIn('role="alert"', html)
                self.assert_no_result(html)
                # Labels and sample remain visible.
                self.assertIn(SIMULATED_LABEL, html)
                self.assertIn("A → B → C", html)

    def test_invalid_value_is_not_clamped_or_changed(self):
        html = self.get({"delay": "721"}).get_data(as_text=True)
        self.assertIn('value="721"', html)
        self.assertNotIn("1 June 12:00", html)
        html = self.get({"delay": "-5"}).get_data(as_text=True)
        self.assertIn('value="-5"', html)

    def test_submitted_value_is_escaped(self):
        html = self.get({"delay": '"><script>x</script>'}).get_data(as_text=True)
        self.assertNotIn("<script>x</script>", html)

    def test_repeated_edits(self):
        first = self.get({"delay": "720"}).get_data(as_text=True)
        self.assert_result(first, 720, "1 June 12:00")
        self.assert_result(self.get({"delay": "360"}).get_data(as_text=True), 360, "1 June 06:00")
        self.assert_result(self.get({"delay": "0"}).get_data(as_text=True), 0, "1 June 00:00")
        final = self.get({"delay": "720"}).get_data(as_text=True)
        self.assert_result(final, 720, "1 June 12:00")
        self.assertEqual(first, final)

    def test_six_hour_comparison(self):
        html = self.get({"delay": "360"}).get_data(as_text=True)
        self.assert_comparison(html, [
            ("Keep 10 knots", "10 knots", "3 June 18:00", "12 hours", "6 June 00:00", "45.500 tonnes", "USD 27,300.00"),
            ("Increase to 12.5 knots", "12.5 knots", "3 June 06:00", "0 hours", "5 June 00:00", "61.875 tonnes", "USD 37,125.00"),
            ("Reduce to 100/11 knots on A–B", "100/11 knots (about 9.09)", "4 June 00:00", "6 hours", "6 June 00:00",
             "40.043 tonnes", "USD 24,026.03"),
        ])

    def test_twelve_hour_comparison(self):
        html = self.get({"delay": "720"}).get_data(as_text=True)
        self.assert_comparison(html, [
            ("Keep 10 knots", "10 knots", "4 June 00:00", "6 hours", "6 June 00:00", "45.250 tonnes", "USD 27,150.00"),
            ("Increase to 12.5 knots", "12.5 knots", "3 June 12:00", "0 hours", "5 June 06:00", "61.875 tonnes", "USD 37,125.00"),
            ("Reduce to 100/11 knots on A–B", "100/11 knots (about 9.09)", "4 June 06:00", "0 hours", "6 June 00:00",
             "39.793 tonnes", "USD 23,876.03"),
        ])

    def test_window_boundary_waits_rendered(self):
        for raw, eta_b, wait in (("359", "3 June 17:59", "0 hours"), ("360", "3 June 18:00", "12 hours"),
                                 ("361", "3 June 18:01", "11 hours 59 minutes")):
            with self.subTest(raw=raw):
                html = self.get({"delay": raw}).get_data(as_text=True)
                self.assertIn(f'<th scope="row">Keep 10 knots</th><td>10 knots</td>'
                              f'<td>{eta_b}</td><td>{wait}</td>', compact_html(html))

    def test_invalid_after_valid_shows_no_stale_result(self):
        self.get({"delay": "360"})
        html = self.get({"delay": "abc"}).get_data(as_text=True)
        self.assert_no_result(html)
        self.assertNotIn("1 June 06:00", html)

    def test_no_session_or_cookies(self):
        for query in (None, {"delay": "360"}, {"delay": "bad"}):
            with self.subTest(query=query):
                response = self.get(query)
                self.assertNotIn("Set-Cookie", response.headers)


if __name__ == "__main__":
    unittest.main()
