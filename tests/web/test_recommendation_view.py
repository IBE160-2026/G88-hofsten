import json
import os
import re
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from voyageai import EXPLANATION_PORT_KEY, create_app
from voyageai.domain.recommendation import recommend
from voyageai.domain.scenarios import compare_scenarios

# Offline guard (Story 1.4 code review D1): remove the live-AI key here too,
# because tests/web/__init__.py does not run when this module is loaded alone.
os.environ.pop("VOYAGEAI_AI_API_KEY", None)

MOCK_LABEL ="Predefined mock — not a live AI explanation"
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


# --- Story 1.4: default wiring ---------------------------------------------

KEY_VARIABLE = "VOYAGEAI_AI_API_KEY"
TEST_KEY = "test-key-not-real"


def environment_without_key(**extra):
    environ = {k: v for k, v in os.environ.items()
               if k not in (KEY_VARIABLE, "ANTHROPIC_CUSTOM_HEADERS")}
    environ.update(extra)
    return mock.patch.dict(os.environ, environ, clear=True)


class DefaultWiringTests(unittest.TestCase):
    def test_suite_runs_without_the_project_key(self):
        self.assertNotIn(KEY_VARIABLE, os.environ)

    def test_key_guard_holds_outside_the_web_package(self):
        """Code review D1: each web test module that builds the app removes the key itself.

        ``tests/web/__init__.py`` runs only when the modules are imported as
        that package. Loading every such module on its own (as a script or
        with ``discover -s tests/web`` would), and discovering ``tests/web``
        as the start directory, must also remove the key. Modules are only
        loaded, never run: no app is built and nothing is sent.
        """
        web = Path(__file__).resolve().parent
        modules = sorted(str(p) for p in web.glob("test_*.py") if "create_app(" in p.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(modules), 2)
        code = (
            "import importlib.util, json, os, sys, unittest\n"
            f"key, fake = {KEY_VARIABLE!r}, {TEST_KEY!r}\n"
            "still_set = {}\n"
            "for index, path in enumerate(sys.argv[2:]):\n"
            "    os.environ[key] = fake\n"
            "    spec = importlib.util.spec_from_file_location(f'standalone_{index}', path)\n"
            "    spec.loader.exec_module(importlib.util.module_from_spec(spec))\n"
            "    still_set[os.path.basename(path)] = key in os.environ\n"
            "os.environ[key] = fake\n"
            "unittest.TestLoader().discover(sys.argv[1])\n"
            "still_set['discover -s tests/web'] = key in os.environ\n"
            "print(json.dumps(still_set, sort_keys=True))\n"
        )
        env = {k: v for k, v in os.environ.items() if k != KEY_VARIABLE}
        result = subprocess.run([sys.executable, "-c", code, str(web), *modules],
                                capture_output=True, text=True, env=env, check=True)
        still_set = json.loads(result.stdout)
        self.assertEqual(len(still_set), len(modules) + 1)
        self.assertEqual({name for name, value in still_set.items() if value}, set())

    def test_no_key_builds_no_client(self):
        for extra in ({}, {KEY_VARIABLE: ""}, {KEY_VARIABLE: "   "}, {"ANTHROPIC_API_KEY": TEST_KEY}):
            with self.subTest(extra=extra), environment_without_key(**extra), \
                    mock.patch("voyageai.adapters.anthropic_explainer.create_client") as factory:
                self.assertIsNone(create_app().extensions[EXPLANATION_PORT_KEY])
                factory.assert_not_called()

    def test_key_builds_the_live_adapter(self):
        from voyageai.adapters.anthropic_explainer import AnthropicExplainer

        with environment_without_key(**{KEY_VARIABLE: TEST_KEY}):
            app = create_app()
        port = app.extensions[EXPLANATION_PORT_KEY]
        self.assertIsInstance(port, AnthropicExplainer)
        self.assertEqual(port._client.max_retries, 0)
        self.assertEqual(port._client.api_key, TEST_KEY)
        self.assertNotIn(TEST_KEY, repr(port))
        self.assertNotIn(TEST_KEY, repr(dict(app.config)))
        self.assertFalse(app.debug)

    def test_custom_headers_disable_live_ai(self):
        with environment_without_key(**{KEY_VARIABLE: TEST_KEY, "ANTHROPIC_CUSTOM_HEADERS": "X-Test: one"}), \
                mock.patch("voyageai.adapters.anthropic_explainer.create_client") as factory:
            app = create_app()
        self.assertIsNone(app.extensions[EXPLANATION_PORT_KEY])
        factory.assert_not_called()
        for delay in (0, 360, 720):
            with self.subTest(delay=delay):
                self.assertEqual(app.test_client().get(f"/?delay={delay}").get_data(),
                                 create_app(explanation_port=None).test_client().get(f"/?delay={delay}").get_data())

    def test_explicit_port_or_none_wins(self):
        port = RecordingPort()
        with environment_without_key(**{KEY_VARIABLE: TEST_KEY}), \
                mock.patch("voyageai.adapters.anthropic_explainer.create_client") as factory:
            self.assertIs(create_app(explanation_port=port).extensions[EXPLANATION_PORT_KEY], port)
            self.assertIsNone(create_app(explanation_port=None).extensions[EXPLANATION_PORT_KEY])
        factory.assert_not_called()

    def test_app_without_key_does_not_import_the_sdk(self):
        code = ("import sys, voyageai; app = voyageai.create_app(); "
                "app.test_client().get('/?delay=720'); "
                "print(sorted(m for m in sys.modules if m.split('.')[0] in ('anthropic', 'httpx2')))")
        env = {k: v for k, v in os.environ.items() if k != KEY_VARIABLE}
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True)
        self.assertEqual(result.stdout.strip(), "[]")


# --- Story 1.4: live explanation page --------------------------------------

LIVE_LABEL = ("Live AI explanation — trade-off text by Claude (claude-sonnet-5-5); "
              "scenario selection and all figures by VoyageAI")


LIVE_DELAYS = (0, 1, 359, 360, 361, 600, 719, 720)
TIME_TERMS = {"earlier": "arrives earlier than", "later": "arrives later than",
              "same": "arrives at the same time as"}


COST_TERMS = {"higher": "has a higher fuel cost than", "lower": "has a lower fuel cost than",
              "equal": "has the same fuel cost as"}


REASON = "The selected option has an arrival at C that depends on the berth windows at B."
PLANNER = "The planner checks laytime and demurrage terms."

FACTS_720 = (
    "Policy-selected scenario: Reduce to 100/11 knots on A–B. Using “Keep 10 knots” as the "
    "ETA-at-C reference (6 June 00:00), VoyageAI's predefined priority rule considers only "
    "scenarios arriving at C no later than the reference, then chooses the lowest unrounded simulated fuel cost, "
    "breaking any tie by earliest ETA at C. Reduce to 100/11 knots on A–B arrives at C at 6 June "
    "00:00 after a berth wait at B of 0 hours, with a simulated fuel cost of USD 23,876.03. "
    "Increase to 12.5 knots arrives earlier, at 5 June 06:00, but has a higher simulated fuel cost "
    "of USD 37,125.00. Keep 10 knots arrives at the same time, at 6 June 00:00, but has a higher "
    "simulated fuel cost of USD 27,150.00."
)


def live_draft(comparison, recommendation):
    """A valid provider draft for the current results (spec wording, true relations)."""
    from voyageai.application.explanation import (
        cost_relation,
        fallback_explanation,
        offered_roles,
        time_relation,
    )

    fallback = fallback_explanation(comparison, recommendation)
    role = offered_roles(fallback)[0]
    subject = role.phrase[0].upper() + role.phrase[1:]
    time_term = TIME_TERMS[time_relation(role.scenario, fallback.selected)]
    cost_term = COST_TERMS[cost_relation(role.scenario, fallback.selected)]
    return {"time_tradeoff": f"{subject} {time_term} the selected option. {REASON}",
            "cost_tradeoff": f"{subject} {cost_term} the selected option. {PLANNER}"}


class DraftPort:
    """Fake provider: returns a valid draft for the request it is given."""

    def __init__(self, mutate=None):
        self.mutate = mutate
        self.calls = []

    def explain(self, comparison, recommendation):
        self.calls.append(comparison.delay_minutes)
        draft = live_draft(comparison, recommendation)
        return self.mutate(draft) if self.mutate else draft


def get(app, delay):
    query = None if delay is None else {"delay": str(delay)}
    response = app.test_client().get("/", query_string=query)
    return response.status_code, response.get_data(as_text=True)


def label_text(html):
    match = re.search(r'<p data-testid="explanation-label">(.*?)</p>', html, re.S)
    return re.sub(r"<[^>]+>", "", match.group(1)).strip()


class LiveExplanationPageTests(unittest.TestCase):
    def setUp(self):
        self.plain = create_app(explanation_port=None)
        self.port = DraftPort()
        self.live = create_app(explanation_port=self.port)

    def blocks(self, html):
        parsed = section(html, "explanation")
        self.assertEqual(parsed.found, 1)
        return parsed.blocks, parsed.attrs

    def test_table_and_selection_equal_the_no_key_page(self):
        for delay in LIVE_DELAYS:
            with self.subTest(delay=delay):
                status, html = get(self.live, delay)
                _, plain = get(self.plain, delay)
                self.assertEqual(status, 200)
                self.assertEqual(section(html, "comparison").blocks, section(plain, "comparison").blocks)
                selected, plain_selected = section(html, "selected-scenario"), section(plain, "selected-scenario")
                self.assertEqual(selected.attrs["data-scenario-id"], recommend(compare_scenarios(delay)).selected_id)
                self.assertEqual(selected.attrs, plain_selected.attrs)
                self.assertEqual(selected.blocks, plain_selected.blocks)
                self.assertEqual(self.blocks(html)[1]["data-source"], "live_ai")
        self.assertEqual(self.port.calls, list(LIVE_DELAYS))

    def test_live_layout(self):
        for delay in LIVE_DELAYS:
            with self.subTest(delay=delay):
                _, html = get(self.live, delay)
                blocks, _ = self.blocks(html)
                draft = live_draft(*current(delay))
                facts = FACTS_720 if delay == 720 else self.blocks(get(self.plain, delay)[1])[0][1]
                self.assertEqual(blocks, [
                    LIVE_LABEL,
                    facts,
                    f"Time trade-off (AI): {draft['time_tradeoff']}",
                    f"Cost trade-off (AI): {draft['cost_tradeoff']}",
                    LIMITATIONS,
                ])
                self.assertEqual(label_text(html), LIVE_LABEL)
                self.assertNotIn(MOCK_LABEL, html)
                self.assertNotIn(RULE_LABEL, html)
                self.assertNotIn("Recommendation:", html)

    def test_explanation_body_numbers_come_from_the_table(self):
        for delay in LIVE_DELAYS:
            with self.subTest(delay=delay):
                _, html = get(self.live, delay)
                cells = section(html, "comparison").blocks
                table_numbers = set(NUMBER.findall(" ".join(cells)))
                body = " ".join(self.blocks(html)[0][1:])  # everything except the label
                for number in NUMBER.findall(body):
                    self.assertIn(number, table_numbers, f"{number!r} is not a number in the table")
                for pattern in VALUE_PATTERNS:
                    for value in pattern.findall(body):
                        self.assertIn(value, cells)

    def test_ai_paragraphs_are_autoescaped(self):
        from voyageai.application.explanation import ExplanationDraft

        unsafe = ExplanationDraft(time_tradeoff="<script>alert(1)</script>", cost_tradeoff="a & b")
        with mock.patch("voyageai.application.explanation.validate_draft", return_value=unsafe):
            _, html = get(self.live, 360)
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertIn("a &amp; b", html)

    def test_no_key_pages_equal_story_1_3(self):
        for extra in ({}, {"ANTHROPIC_API_KEY": TEST_KEY}):
            with environment_without_key(**extra), \
                    mock.patch("voyageai.adapters.anthropic_explainer.create_client") as factory:
                app = create_app()
            factory.assert_not_called()
            for delay in (720, 360):
                with self.subTest(extra=extra, delay=delay):
                    self.assertEqual(get(app, delay), get(self.plain, delay))

    def test_failures_render_story_1_3_page_with_one_call(self):
        import anthropic
        import httpx2

        from voyageai.adapters.anthropic_explainer import AnthropicExplainer

        request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
        errors = {
            "timeout": anthropic.APITimeoutError(request=request),
            "connection": anthropic.APIConnectionError(request=request),
            "authentication": anthropic.AuthenticationError(
                "auth", response=httpx2.Response(401, request=request), body=None),
            "rate limit": anthropic.RateLimitError("rate", response=httpx2.Response(429, request=request), body=None),
            "server": anthropic.InternalServerError(
                "server", response=httpx2.Response(500, request=request), body=None),
        }
        ports = {name: RecordingPort(error=error) for name, error in errors.items()}

        def sdk_port(text, stop_reason="end_turn"):
            response = SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=text)])
            client = SimpleNamespace(calls=[])

            def create(**kwargs):
                client.calls.append(kwargs)
                return response

            client.messages = SimpleNamespace(create=create)
            return AnthropicExplainer(client), client

        valid = json.dumps(live_draft(*current(720)))
        sdk_ports = {
            "refusal": sdk_port(valid, "refusal"),
            "max_tokens": sdk_port(valid, "max_tokens"),
            "non-JSON": sdk_port("The faster option arrives earlier."),
        }

        def contradict(draft):
            draft["time_tradeoff"] = draft["time_tradeoff"].replace("earlier", "later")
            return draft

        def numeric(draft):
            draft["cost_tradeoff"] += " The planner checks the cost of USD."
            draft["cost_tradeoff"] = draft["cost_tradeoff"].replace("USD", "USD 9")
            return draft

        for name, port in (*ports.items(), ("contradictory", DraftPort(contradict)), ("numeric", DraftPort(numeric))):
            for delay in (720, 360):
                with self.subTest(name=name, delay=delay):
                    before = len(port.calls)
                    self.assertEqual(get(create_app(explanation_port=port), delay), get(self.plain, delay))
                    self.assertEqual(len(port.calls), before + 1)
        for name, (port, client) in sdk_ports.items():
            for delay in (720, 360):
                with self.subTest(name=name, delay=delay):
                    before = len(client.calls)
                    self.assertEqual(get(create_app(explanation_port=port), delay), get(self.plain, delay))
                    self.assertEqual(len(client.calls), before + 1)

    def test_confirmed_false_sentences_render_story_1_3_page(self):
        """AC5 / T-V4 page half (code review P1): each sentence at 720, in either field.

        The sentences are read from the T-V4 unit tests (one source), loaded
        by path so this works for every way of running the suite.
        """
        import importlib.util

        path = Path(__file__).resolve().parents[1] / "application" / "test_explanation.py"
        spec = importlib.util.spec_from_file_location("t_v4_sentences", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sentences = module.CONFIRMED_FALSE_SENTENCES
        self.assertGreaterEqual(len(sentences), 26)
        story_1_3 = get(self.plain, 720)
        control = get(create_app(explanation_port=DraftPort()), 720)
        self.assertNotEqual(control, story_1_3)  # the unmodified draft is live
        for name, sentence in sentences.items():
            for key in ("time_tradeoff", "cost_tradeoff"):
                def add(draft, key=key, sentence=sentence):
                    draft[key] += f" {sentence}"
                    return draft

                port = DraftPort(add)
                with self.subTest(name=name, key=key):
                    self.assertEqual(get(create_app(explanation_port=port), 720), story_1_3)
                    self.assertEqual(port.calls, [720])

    def test_delay_change_shows_no_stale_text(self):
        _, first = get(self.live, 720)
        _, second = get(self.live, 360)
        self.assertIn("USD 23,876.03", first)
        self.assertNotIn("USD 23,876.03", second)
        self.assertNotIn("5 June 06:00", " ".join(self.blocks(second)[0]))
        self.assertEqual(self.blocks(second)[0][1], self.blocks(get(self.plain, 360)[1])[0][1])
        failing = create_app(explanation_port=RecordingPort(error=RuntimeError("down")))
        _, failed = get(failing, 360)
        self.assertEqual(failed, get(self.plain, 360)[1])
        self.assertNotIn(LIVE_LABEL, failed)
        self.assertNotIn("Time trade-off (AI)", failed)

    def test_invalid_delay_with_live_port(self):
        for raw in ("abc", "721", "-1", ""):
            with self.subTest(raw=raw):
                status, html = get(self.live, raw)
                self.assertEqual(status, 400)
                self.assertNotIn('data-testid="explanation"', html)
                self.assertNotIn('data-testid="comparison"', html)
        self.assertEqual(self.port.calls, [])


class LiveKeySecrecyPageTests(unittest.TestCase):
    """T-A2 on pages: real SDK client with a sentinel key over a mock transport."""

    SENTINEL = "test-key-not-real-sentinel-page"

    def test_sentinel_absent_from_pages_and_logs(self):
        import logging

        import httpx2

        from voyageai.adapters.anthropic_explainer import AnthropicExplainer, create_client

        body = {"id": "msg_test", "type": "message", "role": "assistant", "model": "claude-sonnet-5-5",
                "content": [{"type": "text", "text": json.dumps(live_draft(*current(720)))}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1}}
        for status in (200, 401):
            with self.subTest(status=status):
                sent = []

                def handler(request, status=status):
                    sent.append(request)
                    return httpx2.Response(status, json=body if status == 200 else {"type": "error"})

                http_client = httpx2.Client(transport=httpx2.MockTransport(handler))
                self.addCleanup(http_client.close)
                port = AnthropicExplainer(create_client(self.SENTINEL, http_client=http_client))
                app = create_app(explanation_port=port)
                names = ("", "anthropic", "httpx2", "httpcore2", "werkzeug", "flask")
                loggers = [logging.getLogger(n) for n in names]
                levels = [logger.level for logger in loggers]
                records = []
                handler_ = logging.Handler(level=logging.DEBUG)
                handler_.emit = lambda record: records.append(record.getMessage() + repr(record.args))
                for logger in loggers:
                    logger.setLevel(logging.DEBUG)
                logging.getLogger().addHandler(handler_)
                try:
                    pages = [get(app, delay)[1] for delay in (720, 360, 0)]
                finally:
                    logging.getLogger().removeHandler(handler_)
                    for logger, level in zip(loggers, levels):
                        logger.setLevel(level)
                self.assertEqual(len(sent), 3)
                self.assertIn(self.SENTINEL, sent[0].headers.get("authorization", "") + sent[0].headers.get("x-api-key", ""))
                self.assertTrue(records)
                for page in pages:
                    self.assertNotIn(self.SENTINEL, page)
                self.assertNotIn(self.SENTINEL, "\n".join(records))
                self.assertNotIn(self.SENTINEL, repr(port))
                live = LIVE_LABEL in pages[0]
                self.assertEqual(live, status == 200)


def current(delay):
    comparison = compare_scenarios(delay)
    return comparison, recommend(comparison)


# T-W6 (review 3, T6): raw HTML of the explanation section without a port, byte for
# byte. Golden strings rendered from the baseline commit (HEAD c503d0c, Story 1.3
# source) in a separate git worktree, before the Story 1.4 template change.

RAW_EXPLANATION_0 = (
    '<div class="explanation" data-testid="explanation" data-source="rule_based">\n'
    '      <p data-testid="explanation-label"><strong>Rule-based fallback — not a live AI explanation</strong></p>\n'
    '      \n'
    '      <p><strong>Policy-selected scenario: Keep 10 knots.</strong>\n'
    '        Using “Keep 10 knots” as the ETA-at-C reference (5 June 06:00),\n'
    "        VoyageAI's predefined priority rule considers only scenarios arriving at C no later than the reference,\n"
    '        then chooses the lowest unrounded simulated fuel cost, breaking any tie by earliest ETA at C.\n'
    '        Keep 10 knots arrives at C at 5 June 06:00\n'
    '        after a berth wait at B of 0 hours,\n'
    '        with a simulated fuel cost of USD 27,000.00.\n'
    '        Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost of USD 37,275.00.\n'
    '        Reduce to 100/11 knots on A–B is not eligible: it arrives at 6 June 00:00, later than the reference, although its simulated fuel cost is USD 24,176.03.\n'
    '      </p>\n'
    '      <p>Figures are simulated and illustrative, not commercial estimates.\n'
    '        Charter-party speed terms, laytime and demurrage, emissions and other operational factors are not assessed; check them separately.\n'
    '        The voyage planner makes the final decision.</p>\n'
    '      \n'
    '    </div>'
)

RAW_EXPLANATION_360 = (
    '<div class="explanation" data-testid="explanation" data-source="rule_based">\n'
    '      <p data-testid="explanation-label"><strong>Rule-based fallback — not a live AI explanation</strong></p>\n'
    '      \n'
    '      <p><strong>Policy-selected scenario: Reduce to 100/11 knots on A–B.</strong>\n'
    '        Using “Keep 10 knots” as the ETA-at-C reference (6 June 00:00),\n'
    "        VoyageAI's predefined priority rule considers only scenarios arriving at C no later than the reference,\n"
    '        then chooses the lowest unrounded simulated fuel cost, breaking any tie by earliest ETA at C.\n'
    '        Reduce to 100/11 knots on A–B arrives at C at 6 June 00:00\n'
    '        after a berth wait at B of 6 hours,\n'
    '        with a simulated fuel cost of USD 24,026.03.\n'
    '        Increase to 12.5 knots arrives earlier, at 5 June 00:00, but has a higher simulated fuel cost of USD 37,125.00.\n'
    '        Keep 10 knots arrives at the same time, at 6 June 00:00, but has a higher simulated fuel cost of USD 27,300.00.\n'
    '      </p>\n'
    '      <p>Figures are simulated and illustrative, not commercial estimates.\n'
    '        Charter-party speed terms, laytime and demurrage, emissions and other operational factors are not assessed; check them separately.\n'
    '        The voyage planner makes the final decision.</p>\n'
    '      \n'
    '    </div>'
)

RAW_EXPLANATION_720 = (
    '<div class="explanation" data-testid="explanation" data-source="mock">\n'
    '      <p data-testid="explanation-label"><strong>Predefined mock — not a live AI explanation</strong></p>\n'
    '      \n'
    '      <p><strong>Recommendation: Reduce to 100/11 knots on A–B.</strong> Using “Keep 10 knots” as the ETA-at-C reference, all three scenarios arrive at or before 6 June 00:00. This recommendation follows VoyageAI&#39;s predefined priority rule for ETA-at-C and unrounded simulated fuel cost: use “Keep 10 knots” as the reference, then choose the eligible scenario with the lowest unrounded simulated fuel cost, breaking any cost tie with the earliest ETA at C. Reducing to 100/11 knots arrives at 6 June 00:00, the same time as keeping 10 knots, and has the lowest simulated fuel cost: USD 23,876.03 versus USD 27,150.00 for keeping 10 knots. Increasing to 12.5 knots arrives 18 hours earlier, at 5 June 06:00, but has a higher simulated fuel cost of USD 37,125.00.</p>\n'
    '      \n'
    '      <p>This is a simplified comparison of simulated results, not a commercial optimization or assessment of charter-party terms, laytime, demurrage, or emissions. The voyage planner makes the final decision.</p>\n'
    '      \n'
    '      \n'
    '    </div>'
)


def raw_explanation(html):
    start = html.index('<div class="explanation"')
    end = html.index("\n    </div>\n  </section>", start) + len("\n    </div>")
    return html[start:end]


class RawGoldenExplanationTests(unittest.TestCase):
    def test_no_port_explanation_html_equals_story_1_3(self):
        app = create_app(explanation_port=None)
        for delay, golden in ((0, RAW_EXPLANATION_0), (360, RAW_EXPLANATION_360), (720, RAW_EXPLANATION_720)):
            with self.subTest(delay=delay):
                html = app.test_client().get(f"/?delay={delay}").get_data(as_text=True)
                self.assertEqual(raw_explanation(html), golden)


if __name__ == "__main__":
    unittest.main()


