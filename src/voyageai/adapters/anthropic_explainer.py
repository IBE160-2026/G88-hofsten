"""Optional live-explanation adapter for Anthropic Claude (Story 1.4).

The adapter sends only simulated current results (display values, role
phrases, relations and the selected id) and returns the provider's parsed
JSON unvalidated; ``application.explanation.validate_draft`` decides whether
it is used. The SDK is imported lazily, only here.

The API key is read by ``port_from_environment`` from the mapping it is
given and passed explicitly to the client; it is kept only inside the SDK
client, never logged, rendered or stored elsewhere. The client uses the
fixed official base URL, ignores proxy settings from the environment, and
has a finite per-phase timeout and no retries.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from voyageai.application.explanation import (
    ACTION_WORDS,
    DRAFT_FIELDS,
    LIVE_AI_MODEL,
    M1_COST_TERMS,
    M1_TIME_TERMS,
    M2_OPENING,
    M2_ONLY_WORDS,
    M3_ONLY_WORDS,
    M3_OPENING,
    MAX_FIELD_CHARACTERS,
    MAX_FREE_WORDS,
    MAX_SENTENCES_PER_FIELD,
    MIN_FREE_WORDS,
    SHARED_WORDS,
    SELECTED_ROLE,
    cost_relation,
    fallback_explanation,
    offered_roles,
    time_relation,
)
from voyageai.presentation.formatting import (
    format_cost,
    format_fuel,
    format_minutes,
    format_time,
    format_wait,
)

if TYPE_CHECKING:
    from voyageai.domain.recommendation import RecommendationResult
    from voyageai.domain.scenarios import ComparisonResult

__all__ = [
    "API_BASE_URL",
    "CONNECT_TIMEOUT_SECONDS",
    "KEY_ENVIRONMENT_VARIABLE",
    "MAX_TOKENS",
    "MODEL",
    "OUTPUT_SCHEMA",
    "READ_TIMEOUT_SECONDS",
    "SYSTEM_PROMPT",
    "AnthropicExplainer",
    "ProviderResponseError",
    "build_payload",
    "create_client",
    "parse_response",
    "port_from_environment",
]

KEY_ENVIRONMENT_VARIABLE = "VOYAGEAI_AI_API_KEY"
CUSTOM_HEADERS_VARIABLE = "ANTHROPIC_CUSTOM_HEADERS"
API_BASE_URL = "https://api.anthropic.com"
MODEL = LIVE_AI_MODEL
MAX_TOKENS = 4000
EFFORT = "low"
CONNECT_TIMEOUT_SECONDS = 3.0
READ_TIMEOUT_SECONDS = 10.0  # also write and pool

OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {name: {"type": "string"} for name in DRAFT_FIELDS},
    "required": list(DRAFT_FIELDS),
    "additionalProperties": False,
}


def _bullets(lines: list[str]) -> str:
    return "\n".join(f"  {line}" for line in lines)


SYSTEM_PROMPT = f"""You write two short paragraphs for a voyage planner. The input is JSON with \
simulated, illustrative results for three speed responses on a sample voyage A-B-C. VoyageAI has \
already decided which response the planner is shown first; the input calls it {SELECTED_ROLE}. \
Explain why {SELECTED_ROLE} fits the given simulated results. Do not change or question that \
decision, do not give advice, and do not add any numbers.

Return JSON only, with exactly two string fields:
- time_tradeoff: the arrival-time trade-off of the other roles compared with the selected option.
- cost_tradeoff: the fuel-cost trade-off of the other roles compared with the selected option.

ROLES: each scenario in the input has a role phrase, or none. Use only role phrases given in the \
input. A role phrase is never part of your own words.

Each field has one to {MAX_SENTENCES_PER_FIELD} sentences. Each field is at most {MAX_FIELD_CHARACTERS} characters \
long. Every sentence is exactly one of these three forms.

Comparison form. Copy the wording exactly, replacing <role> with a role phrase from the input \
other than {SELECTED_ROLE}, and use only the relation the input gives for that role \
(arrival_at_c_relation or fuel_cost_relation, each stated relative to \
{SELECTED_ROLE}).
In time_tradeoff only:
{_bullets([f"<role> {term} {SELECTED_ROLE}." for term in M1_TIME_TERMS.values()])}
In cost_tradeoff only:
{_bullets([f"<role> {term} {SELECTED_ROLE}." for term in M1_COST_TERMS.values()])}
A comparison sentence is exactly one template sentence with nothing added: no commas, no extra words or clauses.

Reason form: "{M2_OPENING} ..." followed by your own words about why it fits the results. \
Only in reason sentences, never in planner sentences: {", ".join(sorted(M2_ONLY_WORDS))}

Planner form: "{M3_OPENING} ..." followed by your own words. Present operational \
and contractual matters as things the planner can check, never as verified, met or fulfilled. A planner \
sentence contains at least one of these action words: {", ".join(sorted(ACTION_WORDS))}
Only in planner sentences, never in reason sentences: {", ".join(sorted(M3_ONLY_WORDS))}

RULES:
- Each field contains at least one comparison sentence of its own topic (comparison form) whenever the input \
gives any role other than {SELECTED_ROLE}. Never put a time comparison in cost_tradeoff or a cost \
comparison in time_tradeoff.
- The two fields together contain at least one reason sentence (reason form).
- Your own words in reason and planner sentences are between {MIN_FREE_WORDS} and {MAX_FREE_WORDS} words, and \
every one of them comes from the VOCABULARY list below or from the list for its sentence type. No other words: no numbers or number words, no ordinals or \
quantities, no comparatives or superlatives, no direction or evaluative words such as cheap, \
expensive, early, late, before or after, no negations, no advice words.
- Contractual, commercial and operational matters, and every action word, belong only in planner \
sentences, as things the planner can check. Words that state an outcome belong only in reason sentences.
- Use only letters, spaces, commas, hyphens inside words and full stops. End every sentence with a \
full stop.

VOCABULARY:
Shared words, allowed in reason and planner sentences: {" ".join(sorted(SHARED_WORDS))}

Answer with the JSON object only."""


class ProviderResponseError(Exception):
    """The provider's response is not one complete JSON text answer."""


def _role_by_id(comparison: ComparisonResult, recommendation: RecommendationResult) -> dict[str, str]:
    fallback = fallback_explanation(comparison, recommendation)
    roles = {role.scenario.id: role.phrase for role in offered_roles(fallback)}
    roles[recommendation.selected_id] = SELECTED_ROLE
    return roles


def build_payload(comparison: ComparisonResult, recommendation: RecommendationResult) -> dict[str, Any]:
    """Only current simulated display values, role phrases, relations and the selected id."""
    roles = _role_by_id(comparison, recommendation)
    selected = next(s for s in comparison.scenarios if s.id == recommendation.selected_id)
    scenarios = []
    for scenario in comparison.scenarios:
        is_selected = scenario.id == selected.id
        scenarios.append({
            "id": scenario.id,
            "label": scenario.label,
            "role": roles.get(scenario.id),
            "eligible": scenario.id in recommendation.eligible_ids,
            "eta_b": format_time(scenario.eta_b),
            "eta_c": format_time(scenario.eta_c),
            "berth_wait_at_b": format_wait(scenario.berth_wait_minutes),
            "total_fuel": format_fuel(scenario.total_fuel_tonnes),
            "fuel_cost": format_cost(scenario.fuel_cost_usd),
            "arrival_at_c_relation":
                None if is_selected else time_relation(scenario, selected),
            "fuel_cost_relation":
                None if is_selected else cost_relation(scenario, selected),
        })
    return {
        "current_delay": format_minutes(comparison.delay_minutes),
        "selected_id": recommendation.selected_id,
        "scenarios": scenarios,
    }


def parse_response(response: Any) -> object:
    """Parsed JSON of exactly one text block after ``end_turn``.

    ``thinking`` and ``redacted_thinking`` blocks are ignored (adaptive
    thinking cannot be disabled on the model). Anything else raises
    ``ProviderResponseError``; the result is not validated here.
    """
    if getattr(response, "stop_reason", None) != "end_turn":
        raise ProviderResponseError("response did not end normally")
    texts = []
    for block in getattr(response, "content", None) or ():
        kind = getattr(block, "type", None)
        if kind == "text":
            texts.append(block.text)
        elif kind not in ("thinking", "redacted_thinking"):
            raise ProviderResponseError("unexpected content block")
    if len(texts) != 1:
        raise ProviderResponseError("expected exactly one text block")
    try:
        return json.loads(texts[0])
    except (TypeError, ValueError):
        raise ProviderResponseError("text block is not JSON") from None


class AnthropicExplainer:
    """``ExplanationPort`` over an injected Anthropic client: one request per call."""

    __slots__ = ("_client",)

    def __init__(self, client: Any) -> None:
        self._client = client

    def __repr__(self) -> str:
        return f"AnthropicExplainer(model={MODEL!r})"

    def explain(self, comparison: ComparisonResult, recommendation: RecommendationResult) -> object:
        payload = build_payload(comparison, recommendation)
        response = self._client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
            output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA}},
        )
        return parse_response(response)


def create_client(api_key: str, *, http_client: Any = None) -> Any:
    """Anthropic client with explicit key, fixed base URL, timeouts and no retries.

    Passing ``api_key`` and ``base_url`` explicitly stops the SDK from using
    ``ANTHROPIC_API_KEY``, ``ANTHROPIC_BASE_URL`` or ``ant`` profiles. The
    default HTTP client does not trust the environment (no proxies from
    ``HTTPS_PROXY`` etc.). ``http_client`` exists for tests over a mock transport.
    """
    import anthropic

    if http_client is None:
        # trust_env=False: proxy and other network settings from the
        # environment (HTTPS_PROXY, ALL_PROXY, ...) are ignored (Change 3, T3).
        http_client = anthropic.DefaultHttpxClient(trust_env=False)
    return anthropic.Anthropic(
        api_key=api_key,
        base_url=f"{API_BASE_URL}/",
        timeout=anthropic.Timeout(READ_TIMEOUT_SECONDS, connect=CONNECT_TIMEOUT_SECONDS),
        max_retries=0,
        http_client=http_client,
    )


def port_from_environment(
    environ: Mapping[str, str], client_factory: Any = None
) -> AnthropicExplainer | None:
    """Live-explanation port if ``VOYAGEAI_AI_API_KEY`` is set (non-blank), else ``None``.

    Returns ``None`` without building a client while ``ANTHROPIC_CUSTOM_HEADERS``
    is set, because the SDK would add those headers to every request.
    ``create_client`` is looked up at call time so tests can replace it.
    """
    key = environ.get(KEY_ENVIRONMENT_VARIABLE, "").strip()
    if not key:
        return None
    if environ.get(CUSTOM_HEADERS_VARIABLE, "").strip():
        return None
    factory = client_factory if client_factory is not None else create_client
    return AnthropicExplainer(factory(key))
