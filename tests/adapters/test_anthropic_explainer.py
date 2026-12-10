"""Story 1.4 adapter tests. Fake clients or a mock transport only: no network."""

import contextlib
import json
import logging
import os
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import anthropic
import httpx2

from voyageai.adapters import anthropic_explainer
from voyageai.adapters.anthropic_explainer import (
    API_BASE_URL,
    KEY_ENVIRONMENT_VARIABLE,
    MAX_TOKENS,
    MODEL,
    SYSTEM_PROMPT,
    AnthropicExplainer,
    ProviderResponseError,
    build_payload,
    create_client,
    parse_response,
    port_from_environment,
)
from voyageai.application.explanation import (
    ACTION_WORDS,
    M1_COST_TERMS,
    M1_TIME_TERMS,
    M2_ONLY_WORDS,
    M3_ONLY_WORDS,
    MAX_FIELD_CHARACTERS,
    MAX_FREE_WORDS,
    MAX_SENTENCES_PER_FIELD,
    MIN_FREE_WORDS,
    SHARED_WORDS,
    VOCABULARY,
    fallback_explanation,
    resolve_explanation,
    validate_draft,
)
from voyageai.domain.recommendation import recommend
from voyageai.domain.scenarios import compare_scenarios
from voyageai.presentation.formatting import format_cost, format_fuel, format_time, format_wait

SENTINEL = "test-key-not-real-sentinel-7f3a"
TEST_KEY = "test-key-not-real"

VALID_720 = {
    "time_tradeoff": "The faster option arrives earlier than the selected option. "
                     "The selected option has an arrival at C that depends on the berth windows at B.",
    "cost_tradeoff": "The faster option has a higher fuel cost than the selected option. "
                     "The planner checks laytime and demurrage terms.",
}


def text_block(text):
    return SimpleNamespace(type="text", text=text)


def message(*blocks, stop_reason="end_turn"):
    return SimpleNamespace(stop_reason=stop_reason, content=list(blocks))


class FakeMessages:
    def __init__(self, owner):
        self.owner = owner

    def create(self, **kwargs):
        self.owner.requests.append(kwargs)
        if self.owner.error is not None:
            raise self.owner.error
        return self.owner.response


class FakeClient:
    def __init__(self, api_key=None, response=None, error=None):
        self.api_key = api_key
        self.response = response if response is not None else message(text_block(json.dumps(VALID_720)))
        self.error = error
        self.requests = []
        self.messages = FakeMessages(self)


def current(delay):
    comparison = compare_scenarios(delay)
    return comparison, recommend(comparison)


def api_response_json(text, stop_reason="end_turn"):
    return {
        "id": "msg_test", "type": "message", "role": "assistant", "model": MODEL,
        "content": [{"type": "text", "text": text}],
        "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


class _ListHandler(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(self.format(record) + repr(record.args))


@contextlib.contextmanager
def captured_debug_logs(names=("", "anthropic", "httpx2", "httpcore2")):
    """Capture every DEBUG record of the root, SDK and HTTP loggers."""
    handler = _ListHandler()
    loggers = [logging.getLogger(name) for name in names]
    levels = [logger.level for logger in loggers]
    for logger in loggers:
        logger.setLevel(logging.DEBUG)
    logging.getLogger().addHandler(handler)
    try:
        yield handler.records
    finally:
        logging.getLogger().removeHandler(handler)
        for logger, level in zip(loggers, levels):
            logger.setLevel(level)


class MockTransportCase(unittest.TestCase):
    """Real SDK client over ``httpx2.MockTransport``."""

    def transport_client(self, handler, key=SENTINEL):
        self.sent = []

        def record(request):
            self.sent.append(request)
            return handler(request)

        http_client = httpx2.Client(transport=httpx2.MockTransport(record))
        self.addCleanup(http_client.close)
        return create_client(key, http_client=http_client)


class PortFromEnvironmentTests(unittest.TestCase):
    """T-A1."""

    def test_no_key_gives_no_port_and_builds_no_client(self):
        factory = mock.Mock()
        for environ in ({}, {KEY_ENVIRONMENT_VARIABLE: ""}, {KEY_ENVIRONMENT_VARIABLE: "   \t"},
                        {"ANTHROPIC_API_KEY": TEST_KEY}):
            with self.subTest(environ=environ):
                self.assertIsNone(port_from_environment(environ, client_factory=factory))
        factory.assert_not_called()
        self.assertEqual(KEY_ENVIRONMENT_VARIABLE, "VOYAGEAI_AI_API_KEY")

    def test_key_is_passed_explicitly(self):
        factory = mock.Mock(return_value=FakeClient())
        port = port_from_environment({KEY_ENVIRONMENT_VARIABLE: TEST_KEY}, client_factory=factory)
        self.assertIsInstance(port, AnthropicExplainer)
        factory.assert_called_once_with(TEST_KEY)

    def test_default_factory_is_looked_up_at_call_time(self):
        with mock.patch.object(anthropic_explainer, "create_client", return_value=FakeClient()) as factory:
            port = port_from_environment({KEY_ENVIRONMENT_VARIABLE: TEST_KEY})
        self.assertIsInstance(port, AnthropicExplainer)
        factory.assert_called_once_with(TEST_KEY)

    def test_custom_headers_disable_live_ai(self):
        factory = mock.Mock()
        for value in ("X-Test: one", "anything"):
            environ = {KEY_ENVIRONMENT_VARIABLE: TEST_KEY, "ANTHROPIC_CUSTOM_HEADERS": value}
            with self.subTest(value=value):
                self.assertIsNone(port_from_environment(environ, client_factory=factory))
        factory.assert_not_called()
        blank = {KEY_ENVIRONMENT_VARIABLE: TEST_KEY, "ANTHROPIC_CUSTOM_HEADERS": "  "}
        self.assertIsNotNone(port_from_environment(blank, client_factory=mock.Mock(return_value=FakeClient())))

    def test_real_client_settings(self):
        client = create_client(TEST_KEY)
        self.addCleanup(client.close)
        self.assertEqual(client.max_retries, 0)
        self.assertEqual(client.api_key, TEST_KEY)
        self.assertEqual(str(client.base_url), "https://api.anthropic.com/")
        self.assertEqual(client.timeout, anthropic.Timeout(10.0, connect=3.0))
        self.assertEqual((client.timeout.connect, client.timeout.read, client.timeout.write, client.timeout.pool),
                         (3.0, 10.0, 10.0, 10.0))


class ProxyEnvironmentTests(unittest.TestCase):
    """T-A8 (review 3, T3): proxy settings from the environment are ignored. No network."""

    def test_production_client_ignores_proxy_variables(self):
        proxies = {name: "http://proxy.example.invalid:8080" for name in
                   ("HTTPS_PROXY", "ALL_PROXY", "HTTP_PROXY", "https_proxy", "all_proxy", "http_proxy")}
        with mock.patch.dict(os.environ, proxies):
            client = create_client(TEST_KEY)
        self.addCleanup(client.close)
        http_client = client._client
        self.assertIsInstance(http_client, anthropic.DefaultHttpxClient)
        self.assertFalse(http_client.trust_env)
        self.assertEqual([t for t in http_client._mounts.values() if t is not None], [])
        self.assertEqual(str(client.base_url), "https://api.anthropic.com/")
        self.assertEqual(client.timeout, anthropic.Timeout(10.0, connect=3.0))
        self.assertEqual(client.max_retries, 0)


class KeySecrecyTests(MockTransportCase):
    """T-A2."""

    def test_repr_has_no_key(self):
        port = port_from_environment({KEY_ENVIRONMENT_VARIABLE: SENTINEL},
                                     client_factory=lambda key: FakeClient(api_key=key))
        self.assertEqual(port._client.api_key, SENTINEL)  # the fake really holds the key
        self.assertNotIn(SENTINEL, repr(port))
        self.assertNotIn(SENTINEL, str(port))

    def test_request_built_from_a_key_holding_client_has_no_key(self):
        port = port_from_environment({KEY_ENVIRONMENT_VARIABLE: SENTINEL},
                                     client_factory=lambda key: FakeClient(api_key=key))
        port.explain(*current(720))
        self.assertNotIn(SENTINEL, repr(port._client.requests))

    def test_key_only_in_auth_header_and_not_in_logs(self):
        for status, body in ((200, api_response_json(json.dumps(VALID_720))), (401, {"type": "error"})):
            with self.subTest(status=status):
                client = self.transport_client(lambda request: httpx2.Response(status, json=body))
                port = AnthropicExplainer(client)
                with captured_debug_logs() as records:
                    try:
                        port.explain(*current(720))
                    except anthropic.APIStatusError as error:
                        self.assertNotIn(SENTINEL, str(error))
                self.assertTrue(records, "no log records captured")
                (request,) = self.sent
                auth = request.headers.get("x-api-key", "") + request.headers.get("authorization", "")
                self.assertIn(SENTINEL, auth)
                self.assertNotIn(SENTINEL, request.content.decode())
                self.assertNotIn(SENTINEL, "\n".join(records))
                self.assertNotIn(SENTINEL, repr(port))


class PayloadTests(unittest.TestCase):
    """T-A3."""

    def test_payload_holds_current_display_values_roles_and_relations(self):
        for delay in (0, 360, 720):
            with self.subTest(delay=delay):
                comparison, recommendation = current(delay)
                payload = build_payload(comparison, recommendation)
                self.assertEqual(payload["selected_id"], recommendation.selected_id)
                self.assertEqual(payload["current_delay"], f"{delay} minutes")
                self.assertEqual([s["id"] for s in payload["scenarios"]], [s.id for s in comparison.scenarios])
                for item, scenario in zip(payload["scenarios"], comparison.scenarios):
                    self.assertEqual(item["eta_b"], format_time(scenario.eta_b))
                    self.assertEqual(item["eta_c"], format_time(scenario.eta_c))
                    self.assertEqual(item["berth_wait_at_b"], format_wait(scenario.berth_wait_minutes))
                    self.assertEqual(item["total_fuel"], format_fuel(scenario.total_fuel_tonnes))
                    self.assertEqual(item["fuel_cost"], format_cost(scenario.fuel_cost_usd))
                    self.assertEqual(item["eligible"], scenario.id in recommendation.eligible_ids)
                    for value in item.values():
                        self.assertIsInstance(value, (str, bool, type(None)))

    def test_roles_and_relations_at_720(self):
        payload = build_payload(*current(720))
        by_id = {s["id"]: s for s in payload["scenarios"]}
        self.assertEqual(by_id["reduce_100_11"]["role"], "the selected option")
        self.assertIsNone(by_id["reduce_100_11"]["arrival_at_c_relation"])
        self.assertEqual(by_id["increase_12_5"]["role"], "the faster option")
        self.assertEqual(by_id["increase_12_5"]["arrival_at_c_relation"], "earlier")
        self.assertEqual(by_id["increase_12_5"]["fuel_cost_relation"], "higher")
        self.assertEqual(by_id["keep_10"]["role"], "the same-time option")
        self.assertEqual(by_id["keep_10"]["arrival_at_c_relation"], "same")

    def test_payload_has_no_previous_delay_values(self):
        port = AnthropicExplainer(FakeClient())
        port.explain(*current(720))
        port.explain(*current(360))
        second = port._client.requests[1]["messages"][0]["content"]
        self.assertNotIn("USD 23,876.03", second)
        self.assertNotIn("720 minutes", second)
        self.assertEqual(json.loads(second), build_payload(*current(360)))

    def test_request_shape(self):
        client = FakeClient()
        AnthropicExplainer(client).explain(*current(720))
        (request,) = client.requests
        self.assertEqual(set(request), {"model", "max_tokens", "system", "messages", "output_config"})
        self.assertEqual(request["model"], "claude-sonnet-5-5")
        self.assertEqual(MODEL, "claude-sonnet-5-5")
        self.assertEqual(request["max_tokens"], MAX_TOKENS)
        self.assertEqual(MAX_TOKENS, 4000)
        self.assertEqual(request["system"], SYSTEM_PROMPT)
        self.assertEqual(request["messages"], [{"role": "user", "content": json.dumps(
            build_payload(*current(720)), ensure_ascii=False)}])
        self.assertEqual(request["output_config"], {"effort": "low", "format": {"type": "json_schema", "schema": {
            "type": "object",
            "properties": {"time_tradeoff": {"type": "string"}, "cost_tradeoff": {"type": "string"}},
            "required": ["time_tradeoff", "cost_tradeoff"],
            "additionalProperties": False}}})
        self.assertNotIn("thinking", request)


class ParseResponseTests(unittest.TestCase):
    """T-A4 and T-A7."""

    def test_single_text_block_json(self):
        self.assertEqual(parse_response(message(text_block(json.dumps(VALID_720)))), VALID_720)

    def test_thinking_blocks_are_ignored(self):
        thinking = SimpleNamespace(type="thinking", thinking="...", signature="s")
        redacted = SimpleNamespace(type="redacted_thinking", data="opaque")
        for blocks in ((thinking, text_block(json.dumps(VALID_720))), (redacted, text_block(json.dumps(VALID_720))),
                       (thinking, redacted, text_block(json.dumps(VALID_720)))):
            with self.subTest(types=[b.type for b in blocks]):
                self.assertEqual(parse_response(message(*blocks)), VALID_720)

    def test_rejected_responses(self):
        good = text_block(json.dumps(VALID_720))
        cases = {
            "refusal": message(good, stop_reason="refusal"),
            "max_tokens": message(good, stop_reason="max_tokens"),
            "none": message(good, stop_reason=None),
            "tool_use": message(good, stop_reason="tool_use"),
            "no text": message(),
            "two texts": message(good, good),
            "tool block": message(good, SimpleNamespace(type="tool_use", id="t", name="x", input={})),
            "not json": message(text_block("The faster option arrives earlier.")),
            "empty": message(text_block("")),
        }
        for name, response in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(ProviderResponseError):
                    parse_response(response)

    def test_parsed_value_is_returned_unvalidated(self):
        self.assertEqual(parse_response(message(text_block('"just a string"'))), "just a string")

    def test_sdk_errors_propagate_and_fall_back(self):
        request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
        errors = (
            anthropic.APITimeoutError(request=request),
            anthropic.APIConnectionError(request=request),
            anthropic.AuthenticationError("auth", response=httpx2.Response(401, request=request), body=None),
            anthropic.RateLimitError("rate", response=httpx2.Response(429, request=request), body=None),
            anthropic.InternalServerError("server", response=httpx2.Response(500, request=request), body=None),
        )
        for error in errors:
            for delay in (720, 360):
                with self.subTest(error=type(error).__name__, delay=delay):
                    client = FakeClient(error=error)
                    port = AnthropicExplainer(client)
                    with self.assertRaises(type(error)):
                        port.explain(*current(delay))
                    comparison, recommendation = current(delay)
                    result = resolve_explanation(comparison, recommendation, port)
                    self.assertEqual(result, fallback_explanation(comparison, recommendation))
                    self.assertEqual(len(client.requests), 2)  # one per call, no retry


class OverTheWireTests(MockTransportCase):
    """Real SDK: one request per call, no retries (T-A4), fixed host (T-A6)."""

    def test_success_is_one_request_and_a_valid_draft(self):
        client = self.transport_client(lambda r: httpx2.Response(200, json=api_response_json(json.dumps(VALID_720))))
        comparison, recommendation = current(720)
        raw = AnthropicExplainer(client).explain(comparison, recommendation)
        self.assertEqual(len(self.sent), 1)
        self.assertIsNotNone(validate_draft(raw, fallback_explanation(comparison, recommendation)))
        body = json.loads(self.sent[0].content)
        self.assertEqual(body["model"], "claude-sonnet-5-5")
        self.assertEqual(body["output_config"]["effort"], "low")

    def test_failures_are_one_request_each(self):
        def raise_(error):
            def handler(request):
                raise error(request)
            return handler

        # T-A9: each failure raises its expected type (not just any Exception).
        handlers = {
            "500": (lambda r: httpx2.Response(500, json={"type": "error"}), anthropic.APIStatusError),
            "529": (lambda r: httpx2.Response(529, json={"type": "error"}), anthropic.APIStatusError),
            "429": (lambda r: httpx2.Response(429, json={"type": "error"}), anthropic.APIStatusError),
            "401": (lambda r: httpx2.Response(401, json={"type": "error"}), anthropic.APIStatusError),
            "read timeout": (raise_(lambda request: httpx2.ReadTimeout("timed out", request=request)),
                             anthropic.APITimeoutError),
            "connect error": (raise_(lambda request: httpx2.ConnectError("refused", request=request)),
                              anthropic.APIConnectionError),
            "refusal": (lambda r: httpx2.Response(200, json=api_response_json("{}", stop_reason="refusal")),
                        ProviderResponseError),
        }
        for name, (handler, expected) in handlers.items():
            with self.subTest(name=name):
                client = self.transport_client(handler)
                with self.assertRaises(expected) as raised:
                    AnthropicExplainer(client).explain(*current(720))
                if name == "connect error":
                    self.assertNotIsInstance(raised.exception, anthropic.APITimeoutError)
                self.assertEqual(len(self.sent), 1)

    def test_environment_cannot_redirect_requests(self):
        with tempfile.TemporaryDirectory() as config_dir:
            Path(config_dir, "configs").mkdir()
            Path(config_dir, "credentials").mkdir()
            Path(config_dir, "configs", "elsewhere.json").write_text(json.dumps({
                "base_url": "https://profile.example.invalid",
                "authentication": {"type": "user_oauth"}}))
            Path(config_dir, "credentials", "elsewhere.json").write_text(json.dumps({"access_token": "other"}))
            Path(config_dir, "active_config").write_text("elsewhere")
            environments = {
                "base url": {"ANTHROPIC_BASE_URL": "https://env.example.invalid"},
                "profile": {"ANTHROPIC_CONFIG_DIR": config_dir, "ANTHROPIC_PROFILE": "elsewhere"},
                "both": {"ANTHROPIC_BASE_URL": "https://env.example.invalid",
                         "ANTHROPIC_CONFIG_DIR": config_dir, "ANTHROPIC_PROFILE": "elsewhere"},
            }
            for name, environ in environments.items():
                with self.subTest(name=name), mock.patch.dict(os.environ, environ):
                    plain = create_client(TEST_KEY)
                    self.addCleanup(plain.close)
                    self.assertEqual(str(plain.base_url), "https://api.anthropic.com/")
                    client = self.transport_client(
                        lambda r: httpx2.Response(200, json=api_response_json(json.dumps(VALID_720))))
                    AnthropicExplainer(client).explain(*current(720))
                    (request,) = self.sent
                    self.assertEqual(request.url.host, "api.anthropic.com")
                    self.assertEqual(request.url.scheme, "https")
                    self.assertNotIn("other", request.headers.get("authorization", ""))
                    for header in request.headers:
                        self.assertFalse(header.lower().startswith("anthropic-organization"), header)
        self.assertEqual(API_BASE_URL, "https://api.anthropic.com")


class SystemPromptTests(unittest.TestCase):
    """T-A5: the prompt is built from the validator's constants."""

    def test_prompt_states_validator_rules(self):
        for term in (*M1_TIME_TERMS.values(), *M1_COST_TERMS.values()):
            self.assertIn(f"<role> {term} the selected option.", SYSTEM_PROMPT)
        self.assertIn("The selected option", SYSTEM_PROMPT)
        self.assertIn("The planner", SYSTEM_PROMPT)
        words = set(re.findall(r"[a-z-]+", SYSTEM_PROMPT.split("VOCABULARY:")[1].split("\n\n")[0]))
        self.assertTrue(SHARED_WORDS <= words)  # Change 4: only the shared words in this section
        for word in ACTION_WORDS:
            self.assertIn(word, SYSTEM_PROMPT)
        self.assertIn("compared with the selected option", SYSTEM_PROMPT)
        self.assertIn("at least one comparison sentence of its own topic", SYSTEM_PROMPT)
        self.assertIn("at least one reason sentence", SYSTEM_PROMPT)
        self.assertIn("things the planner can check", SYSTEM_PROMPT)
        # Change 4: only the validator's numeric limits appear as digits.
        limits = {str(n) for n in (MAX_FIELD_CHARACTERS, MAX_SENTENCES_PER_FIELD, MIN_FREE_WORDS, MAX_FREE_WORDS)}
        self.assertTrue(set(re.findall(r"\d+", SYSTEM_PROMPT)) <= limits)
        without_roles = SYSTEM_PROMPT.replace("the selected option", "").replace("The selected option", "")
        self.assertNotIn("selected", without_roles)
        self.assertNotIn("other options", SYSTEM_PROMPT)

    def listed(self, marker):
        self.assertEqual(SYSTEM_PROMPT.count(marker), 1, marker)
        return set(re.findall(r"[a-z-]+", SYSTEM_PROMPT.split(marker)[1].split("\n")[0]))

    def test_prompt_states_every_validator_rule_from_constants(self):
        """T-A5 (Change 4): every rule the validator enforces, from its constants."""
        self.assertEqual(self.listed("Shared words, allowed in reason and planner sentences:"), set(SHARED_WORDS))
        self.assertEqual(self.listed("Only in reason sentences, never in planner sentences:"), set(M2_ONLY_WORDS))
        self.assertEqual(self.listed("Only in planner sentences, never in reason sentences:"), set(M3_ONLY_WORDS))
        self.assertEqual(SHARED_WORDS | M2_ONLY_WORDS | M3_ONLY_WORDS, VOCABULARY)
        self.assertEqual(self.listed("A planner sentence contains at least one of these action words:"),
                         set(ACTION_WORDS))
        self.assertIn(f"Each field is at most {MAX_FIELD_CHARACTERS} characters", SYSTEM_PROMPT)
        self.assertIn(f"Each field has one to {MAX_SENTENCES_PER_FIELD} sentences", SYSTEM_PROMPT)
        self.assertIn(f"between {MIN_FREE_WORDS} and {MAX_FREE_WORDS} words", SYSTEM_PROMPT)
        self.assertIn("A comparison sentence is exactly one template sentence with nothing added", SYSTEM_PROMPT)
        self.assertIn("no commas, no extra words or clauses", SYSTEM_PROMPT)
        self.assertIn("Use only letters, spaces, commas, hyphens inside words and full stops", SYSTEM_PROMPT)
        self.assertIn("A role phrase is never part of your own words", SYSTEM_PROMPT)

    def test_prompt_states_planner_only_words(self):
        rule = SYSTEM_PROMPT.split("Only in planner sentences, never in reason sentences:")[1].split("\n")[0]
        self.assertEqual(set(re.findall(r"[a-z-]+", rule)), set(M3_ONLY_WORDS))


if __name__ == "__main__":
    unittest.main()


