import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

from voyageai import EXPLANATION_PORT_KEY, create_app
from voyageai.domain.recommendation import recommend
from voyageai.domain.scenarios import compare_scenarios

MOCK_LABEL = "Predefined mock — not a live AI explanation"
RULE_LABEL = "Rule-based fallback — not a live AI explanation"

MOCK_FILE = (Path(__file__).resolve().parents[2] / ".docs" / "planning-artifacts" / "prds"
             / "prd-VoyageAI-2026-11-18" / "mock-12-hour.md")

LIMITATIONS = (
    "Figures are simulated and illustrative, not commercial estimates. Charter-party speed terms, "
    "laytime and demurrage, emissions and other operational factors are not assessed; check them "
    "separately. The voyage planner makes the final decision."
)

GOLDEN_0 = [
    RULE_LABEL,
    "Policy-selected scenario: Keep 10 knots. Using “Keep 10 knots” as the ETA-at-C reference "
    "(5 June 06:00), VoyageAI's predefined priority rule considers only scenarios arriving at C no "
    "later than the reference, then chooses the lowest unrounded simulated fuel cost, breaking any "
    "tie by earliest ETA at C. Keep 10 knots arrives at C at 5 June 06:00 after a berth wait at B of 0 hours, with a "
    "simulated fuel cost of USD 27,000.00. Increase to 12.5 knots arrives earlier, at 5 June 00:00, "
    "but has a higher simulated fuel cost of USD 37,275.00. Reduce to 100/11 knots on A–B is not "
    "eligible: it arrives at 6 June 00:00, later than the reference, although its simulated fuel "
    "cost is USD 24,176.03.",
    LIMITATIONS,
]

GOLDEN_360 = [
    RULE_LABEL,
    "Policy-selected scenario: Reduce to 100/11 knots on A–B. Using “Keep 10 knots” as the "
    "ETA-at-C reference (6 June 00:00), VoyageAI's predefined priority rule considers only "
    "scenarios arriving at C no later than the reference, then chooses the lowest unrounded simulated fuel cost, "
    "breaking any tie by earliest ETA at C. Reduce to 100/11 knots on A–B arrives at C at 6 June "
    "00:00 after a berth wait at B of 6 hours, with a simulated fuel cost of USD 24,026.03. "
    "Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost "
    "of USD 37,125.00. Keep 10 knots arrives at the same time, at 6 June 00:00, but has a higher "
    "simulated fuel cost of USD 27,300.00.",
    LIMITATIONS,
]

NON_BASELINE_DELAYS = (0, 1, 359, 360, 361, 600, 719)

# Formatted values that may appear in rule-based text; each must be a table cell.
VALUE_PATTERNS = (
    re.compile(r"\d{1,2} June \d{2}:\d{2}"),
    re.compile(r"USD [\d,]+\.\d{2}"),
    re.compile(r"\d+ hours?(?: \d+ minutes?)?|\d+ minutes?"),
)
NUMBER = re.compile(r"\d+(?:[.,:/]\d+)*")


def canonical_mock_paragraphs():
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


class _Section(HTMLParser):
    """Collect the text of each <p>, <th> and <td> inside the element with a data-testid."""

    def __init__(self, testid):
        super().__init__()
        self.testid = testid
        self.depth = 0
        self.found = 0
        self.blocks = []
        self.current = None
        self.attrs = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.depth:
            self.depth += 1
        elif attrs.get("data-testid") == self.testid:
            self.depth = 1
            self.found += 1
            self.attrs = attrs
            return
        if self.depth and tag in ("p", "th", "td"):
            self.current = []

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag in ("p", "th", "td") and self.current is not None:
            self.blocks.append(" ".join("".join(self.current).split()))
            self.current = None
        self.depth -= 1

    def handle_data(self, data):
        if self.depth and self.current is not None:
            self.current.append(data)


def section(html, testid):
    parser = _Section(testid)
    parser.feed(html)
    return parser


class RecordingPort:
    def __init__(self, error=None, value=None):
        self.error = error
        self.value = value
        self.calls = []

    def explain(self, comparison, recommendation):
        self.calls.append((comparison.delay_minutes, recommendation.selected_id))
        if self.error is not None:
            raise self.error
        return self.value


class RecommendationViewTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def page(self, delay=None, client=None):
        client = client or self.client
        query = None if delay is None else {"delay": str(delay)}
        response = client.get("/", query_string=query)
        return response.status_code, response.get_data(as_text=True)

    def explanation(self, html):
        parsed = section(html, "explanation")
        self.assertEqual(parsed.found, 1)
        return parsed.blocks, parsed.attrs

    def test_golden_zero_hour(self):
        status, html = self.page(0)
        self.assertEqual(status, 200)
        blocks, attrs = self.explanation(html)
        self.assertEqual(blocks, GOLDEN_0)
        self.assertEqual(attrs["data-source"], "rule_based")

    def test_default_page_is_zero_hour(self):
        _, html = self.page()
        self.assertEqual(self.explanation(html)[0], GOLDEN_0)

    def test_golden_six_hour(self):
        blocks, attrs = self.explanation(self.page(360)[1])
        self.assertEqual(blocks, GOLDEN_360)
        self.assertEqual(attrs["data-source"], "rule_based")

    def test_baseline_is_exact_canonical_mock(self):
        _, html = self.page(720)
        blocks, attrs = self.explanation(html)
        self.assertEqual(blocks, canonical_mock_paragraphs())
        self.assertEqual(blocks[0], MOCK_LABEL)
        self.assertEqual(attrs["data-source"], "mock")
        self.assertNotIn(RULE_LABEL, html)
        self.assertNotIn("Policy-selected scenario: Reduce", " ".join(blocks))

    def test_719_is_rule_based_not_mock(self):
        _, html = self.page(719)
        blocks, attrs = self.explanation(html)
        self.assertEqual(blocks[0], RULE_LABEL)
        self.assertEqual(attrs["data-source"], "rule_based")
        self.assertNotIn(MOCK_LABEL, html)
        self.assertNotIn("Recommendation:", html)

    def test_selected_scenario_from_recommendation(self):
        expected = {0: ("keep_10", "Keep 10 knots"), 359: ("keep_10", "Keep 10 knots"),
                    360: ("reduce_100_11", "Reduce to 100/11 knots on A–B"),
                    720: ("reduce_100_11", "Reduce to 100/11 knots on A–B")}
        for delay in (*NON_BASELINE_DELAYS, 720):
            with self.subTest(delay=delay):
                _, html = self.page(delay)
                selected = section(html, "selected-scenario")
                self.assertEqual(selected.found, 1)
                scenario_id = recommend(compare_scenarios(delay)).selected_id
                self.assertEqual(selected.attrs["data-scenario-id"], scenario_id)
                label = next(s.label for s in compare_scenarios(delay).scenarios if s.id == scenario_id)
                self.assertIn(f"Policy-selected scenario: <strong>{label}</strong>", html)
                if delay in expected:
                    self.assertEqual((scenario_id, label), expected[delay])

    def test_exactly_one_explanation_and_label_after_comparison(self):
        for delay in (*NON_BASELINE_DELAYS, 720):
            with self.subTest(delay=delay):
                _, html = self.page(delay)
                self.assertEqual(html.count('data-testid="explanation"'), 1)
                self.assertEqual(html.count('data-testid="explanation-label"'), 1)
                self.assertEqual(html.count(MOCK_LABEL) + html.count(RULE_LABEL), 1)
                self.assertEqual(html.count('data-testid="scenario-'), 3)
                self.assertLess(html.index('data-testid="comparison"'), html.index('data-testid="recommendation"'))

    def test_rule_based_numbers_come_from_the_table(self):
        for delay in NON_BASELINE_DELAYS:
            with self.subTest(delay=delay):
                _, html = self.page(delay)
                cells = section(html, "comparison").blocks
                text = " ".join(self.explanation(html)[0])
                table_numbers = set(NUMBER.findall(" ".join(cells)))
                for number in NUMBER.findall(text):
                    self.assertIn(number, table_numbers, f"{number!r} is not a number in the table")
                for pattern in VALUE_PATTERNS:
                    for value in pattern.findall(text):
                        self.assertIn(value, cells, f"{value!r} is not a table cell")
                for scenario in compare_scenarios(delay).scenarios:
                    self.assertIn(scenario.label, cells)
                    self.assertIn(scenario.label, text)
                self.assertNotIn("%", text)
                self.assertNotIn("9.09", text)

    def test_rule_based_content(self):
        for delay in NON_BASELINE_DELAYS:
            with self.subTest(delay=delay):
                blocks = self.explanation(self.page(delay)[1])[0]
                text = " ".join(blocks)
                self.assertIn("Increase to 12.5 knots arrives earlier", text)
                self.assertIn("higher simulated fuel cost", text)
                self.assertIn("simulated fuel cost of USD", text)
                self.assertEqual(blocks[-1], LIMITATIONS)
                for word in ("savings", "saves", "risk", "percent", "more than", "less than", "cheaper by"):
                    self.assertNotIn(word, text.lower())

    def test_zero_hour_eligibility_statements(self):
        text = " ".join(self.explanation(self.page(0)[1])[0])
        self.assertIn("Reduce to 100/11 knots on A–B is not eligible", text)
        self.assertIn("later than the reference", text)

    def test_mock_content(self):
        text = " ".join(self.explanation(self.page(720)[1])[0])
        self.assertIn("charter-party terms, laytime, demurrage, or emissions", text)
        self.assertIn("The voyage planner makes the final decision.", text)

    def test_invalid_delay_has_no_recommendation_or_explanation(self):
        for raw in ("abc", "721", "-1", ""):
            with self.subTest(raw=raw):
                status, html = self.page(raw)
                self.assertEqual(status, 400)
                self.assertNotIn('data-testid="recommendation"', html)
                self.assertNotIn('data-testid="explanation"', html)
                self.assertNotIn(MOCK_LABEL, html)
                self.assertNotIn(RULE_LABEL, html)
                self.assertNotIn("Policy-selected", html)

    def test_repeated_edits_show_no_stale_explanation(self):
        first = self.page(720)[1]
        six = self.page(360)[1]
        zero = self.page(0)[1]
        final = self.page(720)[1]
        self.assertEqual(self.explanation(six)[0], GOLDEN_360)
        self.assertEqual(self.explanation(zero)[0], GOLDEN_0)
        for html in (six, zero):
            self.assertNotIn(MOCK_LABEL, html)
            self.assertNotIn("USD 23,876.03", html)
        self.assertNotIn("USD 24,026.03", zero)
        self.assertEqual(final, first)


class ExplanationPortWebTests(unittest.TestCase):
    def page(self, app, delay=None):
        query = None if delay is None else {"delay": str(delay)}
        response = app.test_client().get("/", query_string=query)
        return response.status_code, response.get_data(as_text=True)

    def test_default_app_has_no_port(self):
        self.assertIsNone(create_app().extensions.get(EXPLANATION_PORT_KEY))

    def test_port_is_stored_on_app(self):
        port = RecordingPort()
        self.assertIs(create_app(explanation_port=port).extensions[EXPLANATION_PORT_KEY], port)

    def test_failing_port_renders_same_page_as_no_port(self):
        plain = create_app()
        for error in (RuntimeError("down"), TimeoutError()):
            port = RecordingPort(error=error)
            app = create_app(explanation_port=port)
            for delay in (720, 360):
                with self.subTest(error=type(error).__name__, delay=delay):
                    self.assertEqual(self.page(app, delay), self.page(plain, delay))
            self.assertEqual(port.calls, [(720, "reduce_100_11"), (360, "reduce_100_11")])

    def test_returning_port_is_not_a_live_explanation(self):
        plain = create_app()
        for value in ("Live AI says: choose Increase to 12.5 knots.", {"selected": "increase_12_5"}, None):
            app = create_app(explanation_port=RecordingPort(value=value))
            for delay in (720, 360, 0):
                with self.subTest(value=value, delay=delay):
                    status, html = self.page(app, delay)
                    self.assertEqual((status, html), self.page(plain, delay))
                    self.assertNotIn("Live AI says", html)

    def test_failing_port_delay_change_has_no_stale_text(self):
        app = create_app(explanation_port=RecordingPort(error=RuntimeError("down")))
        _, first = self.page(app, 720)
        _, second = self.page(app, 360)
        self.assertIn(MOCK_LABEL, first)
        self.assertNotIn(MOCK_LABEL, second)
        self.assertNotIn("USD 23,876.03", second)
        self.assertNotIn("Recommendation:", second)
        self.assertIn(RULE_LABEL, second)
        self.assertIn('data-testid="comparison"', second)

    def test_default_route_passes_port_with_delay_zero(self):
        port = RecordingPort(error=RuntimeError("down"))
        app = create_app(explanation_port=port)
        self.assertEqual(self.page(app), self.page(create_app()))
        self.assertEqual(port.calls, [(0, "keep_10")])

    def test_invalid_delay_does_not_call_port(self):
        port = RecordingPort(error=RuntimeError("down"))
        app = create_app(explanation_port=port)
        for raw in ("abc", "721", "1.5"):
            with self.subTest(raw=raw):
                status, html = self.page(app, raw)
                self.assertEqual(status, 400)
                self.assertNotIn('data-testid="comparison"', html)
                self.assertNotIn('data-testid="explanation"', html)
        self.assertEqual(port.calls, [])


if __name__ == "__main__":
    unittest.main()
