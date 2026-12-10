---
title: 'Get a live AI explanation of the selected response'
type: 'feature'
created: '2026-12-10'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '6fbdcd7002baed26568cf6e06e948a6062f6a5cb'
context:
  - '{project-root}/.docs/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The dashboard always shows the Story 1.3 mock or rule-based fallback; there is no live AI explanation of the policy-selected scenario even when an API key is configured (FR-6, AD-6).

**Approach:** Add an optional provider adapter behind the existing `ExplanationPort`, enabled only when `VOYAGEAI_AI_API_KEY` is set. The provider may return only an `ExplanationDraft` with two qualitative fields (`time_tradeoff`, `cost_tradeoff`). The application validates the draft against the current results and, if valid, renders a live-AI-labelled explanation whose selected scenario, every number and the limitations come from the application. Anything else — no key, failure, timeout, refusal, invalid or contradictory draft — yields the unchanged Story 1.3 fallback for the current delay.

## Boundaries & Constraints

**Always:** `recommend` and `compare_scenarios` decide everything; the draft never changes the selection or any number. The live page shows the selected scenario from `recommendation.selected_id`, the same application-built fact sentences as the rule-based text (every number a Story 1.2 formatter value from current `ScenarioResult`s), the two validated AI paragraphs, and the fixed limitations/planner-decides paragraph, under a live-AI source label in text. The key is read from the process environment only, passed explicitly to the client, never logged, rendered, stored or sent anywhere but provider authentication. At most one provider request per valid page request; finite connect/read deadlines; zero automatic retries. Comparison stays visible in every case. `fallback_explanation`, the 1.3 labels, mock and rule-based copy are unchanged. Domain stays Flask- and network-free; the SDK is imported only in the adapter module. The provider receives only simulated current results (no personal data).

**Never:** dotenv, `.env`/`.envrc` or any key file; a key in repo, docs, logs, templates, tests or Git history (tests use `"test-key-not-real"`); real network calls in the test suite; retries, caching or persisted explanation state; AI-authored numbers, scenario names or recommendation language accepted; a live explanation on an invalid delay; operational actions; changes to the calculation model, `ComparisonResult`/`ScenarioResult` or `RecommendationResult`; changes to existing tests except those named in this spec.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| No key | Key unset or blank; 0 / 360 / 720 | Exact 1.3 output; no client built, no call | None |
| Only `ANTHROPIC_API_KEY` set | Project key unset | Same as no key | None |
| Live success | Fake client returns a valid draft; 0, 360, 720 | Live label; selected scenario from policy; app fact sentences; both AI paragraphs; limitations; no mock or rule-based label | None |
| Timeout / connection / auth / 4xx / 5xx | Fake raises SDK error | 1.3 fallback for the current delay; called once | Caught at the port call; no retry |
| Refusal / truncated | `stop_reason` ≠ `end_turn` | Fallback | Rejected |
| Malformed | Not JSON, not an object, missing/extra key, non-string, blank, > 600 chars | Fallback | Rejected |
| Numeric | Any `isnumeric()` character or number word | Fallback | Rejected |
| Recommendation language | e.g. "should", "recommend", "instead", "better", superlatives | Fallback | Rejected |
| Contradiction | Direction claim opposite to the computed relation; unknown or absent role; negation about the selected option | Fallback | Rejected |
| Delay change | Live 720 → live 360; live 720 → failing 360 | Each page shows only its own delay's facts and text | No stale text |
| Invalid delay | `delay=abc` with key | No comparison/explanation; adapter not called | 400 |
| Key secrecy | Key set to a sentinel | Sentinel absent from every page, adapter `repr`, and captured logs | None |

### Process decisions (2026-12-10, user; carried from Story 1.3)

- Human review and approval of this spec; **Approve and stop**; implementation in a separate `bmad-build` session.
- **Explicit TDD:** per behaviour, test first, observe Red for the expected reason, minimal Green, Refactor with the suite green; record test names, command and observed counts per cycle in Implementation Notes.
- **Full regression** after every Green and Refactor and at the end: all 104 pre-existing tests pass; existing tests change only where this spec names it.
- After implementation: user's manual test, then a separate **`bmad-code-review` in full mode** before `done`.
- Frozen intent is changed only by the user.
- No new dependency is installed, nothing committed or pushed, until the user approves this spec (Approve and stop) and the implementation session starts.
- Story 1.4 stays one cohesive story (user decision, despite the size above the BMAD token guideline).

### Technology and design decisions (2026-12-10, user: 1A 2B 3A 4A 5A 6A 7A 8A 9A)

Trade-off axes: simplicity, correctness, cost, response time, security, maintainability.

1. **Provider: Anthropic Claude.** Native JSON-schema structured output and an official Python SDK with per-phase timeouts and switchable retries. Correctness/maintainability over the alternatives; OpenAI and Gemini would work but bring no advantage here, and OpenRouter adds a third-party intermediary (security, one more failure point). Cost: paid API key required.
2. **Model: `claude-sonnet-5-5`, effort `low`.** The AI writes only two short qualitative paragraphs; selection and every number are deterministic, so Opus-level reasoning adds cost ($4/$20 vs $2/$10 per million tokens) and latency without improving correctness. Haiku would be cheaper and faster but more likely to fail the strict validation, giving fallback more often. Effort `low` keeps latency within the timeout; thinking cannot be disabled on this model.
3. **SDK: official `anthropic` package, exact pin via `uv add`.** Typed errors, `Timeout`, `max_retries=0` and structured outputs without hand-written HTTP (correctness, maintainability). Cost: one direct dependency with eight transitive ones and a `uv.lock` change; accepted. Stdlib `urllib` was simpler in dependencies but has one timeout for all phases and more own code.
4. **Timeouts: connect 3 s, read/write/pool 10 s, `max_retries=0`.** Bounds the synchronous page wait to roughly 13 s in practice (response time) while leaving the model time to answer (fewer fallbacks). Per-phase, not total; see Design Notes. No retries per AD-6; this deviates from the SDK default of two retries.
5. **Key and wiring: `create_app()` reads `VOYAGEAI_AI_API_KEY` by default; key passed explicitly to the client.** One run command for both modes (simplicity, README); explicit key prevents silent use of `ANTHROPIC_API_KEY` or `ant` profiles (security); tests remove the variable so the suite stays offline.
6. **Live label:** "Live AI explanation — trade-off text by Claude (claude-sonnet-5-5); scenario selection and all figures by VoyageAI". Satisfies SM-3 in text and states authorship precisely (correctness, user experience).
7. **Contradiction handling: closed role vocabulary + direction-consistency check, conservative rejection.** Catches the checkable contradictions (wrong time or cost direction, unknown or absent role, negation about the selected option) deterministically and testably, without a second model call (cost, latency, determinism). Trade-off: stricter wording means more fallbacks; the fallback is always correct. **Limitation (kept explicit):** the validation is lexical, not semantic. It does not guarantee that all qualitative AI text is correct; vague claims without comparison terms cannot be checked mechanically. Mitigation: application facts shown before the AI text, a label naming the AI as author of the trade-off text only, and manual check M-3.
8. **No server-side refusal fallback (`fallbacks` beta) — deviation from Anthropic's default guidance.** A refusal yields the deterministic Story 1.3 fallback, which is always correct; a second model adds a beta header, cost and another output to validate (simplicity, determinism).
9. **README in this story: portable install/run/test commands for a clean machine, configuration table (`VOYAGEAI_AI_API_KEY`, optional) and safe key handling; no `.env.example`** (the architecture forbids dotenv; an example file would suggest a mechanism that does not exist). The developer-specific `UV_PROJECT_ENVIRONMENT` commands stay in this spec's local Verification only. The full README overhaul (screenshot, folder overview, links to planning and process documents) is a separate closing task after Epic 1 (recorded in `deferred-work.md`).

### Pre-approval clarifications (2026-12-10, user)

- **Secret checks** match the shape of a real key (`sk-ant-` followed by at least 20 key characters) or, while a key is set, its exact value; documented search patterns and placeholders in this spec and the README never count as findings.
- **Role phrases** are matched and masked before any other check, so words inside them ("faster", "later", "selected", "same-time") never trigger comparison or decision checks by themselves; positive and negative tests prove this.
- **Number provenance** covers the explanation body (fact sentences, AI paragraphs, limitations), not the application-owned source label, whose model id `claude-sonnet-5-5` is checked by exact equality instead.
- **Commands:** local verification commands (developer machine, existing `.venv` preserved) are kept separate from the portable README commands a reviewer runs on a clean machine.

## Traceability

| Source | Requirement | Covered by |
|---|---|---|
| Story 1.4 AC1 | Key from process env only, used for auth; send only current results + selected id; return only validated draft; key not exposed; no dotenv | Tasks 2, 3; matrix: no key, only `ANTHROPIC_API_KEY`, key secrecy; T-A* |
| Story 1.4 AC2 / FR-6 | Live label; simulated values; time and cost trade-offs; planner decides; ETA, wait and cost shown from domain; limitations as checks; AI adds no numbers | Task 4 (fact and limitations macros reused); live layout; number-provenance test on live pages |
| Story 1.4 AC3 / FR-7 / AD-6 | Missing, malformed, contradictory, alternative-recommendation, numeric → rejected → 1.3 fallback; comparison visible | Task 1 validation; matrix rows; T-V* |
| Story 1.4 AC4 / AD-6 | Failure or finite connect/read deadline exceeded → no retries, fallback | Task 2 (`max_retries=0`, `Timeout`); T-A3/T-A4 |
| Story 1.4 AC5 / FR-7 | No stale content after delay change | Matrix "Delay change"; T-W5 |
| FR-6 policy, SM-1, SM-2 | Selection and calculations unchanged | No domain change; full regression; T-W1 |
| FR-7 tests | Missing key and request failure at 720 and a non-baseline delay | T-W2, T-W3 |
| FR-8 | Planner decides; no operational action | Limitations macro; decision-word rejection |
| SM-3 | Live / mock / rule-based identified in text | Live label (decision 6); T-W4 |
| SM-C1, §4.4 explanation boundary | No invented figures or false certainty | Numeric and superlative rejection; facts from app |
| Architecture layering, `adapters/` | Ports and adapters; domain independent | Task 2 location; T-D1 |
| Configuration and secrets convention | Env only, no dotenv, no credentials in templates | Decisions 5 and 9; key-handling notes |
| Verification convention | Injected provider fake; success, missing key, failed/timed-out/nonconforming at 720 and non-baseline | Test matrix |
| Story 1.3 handoff | Keep port, `resolve_explanation`, `fallback_explanation` | Code Map |

No approved requirement is weakened. The architecture left provider, model, SDK and exact timeouts open (`ARCHITECTURE-SPINE.md` "Deferred"); this story closes that item.

## Code Map

- `src/voyageai/application/explanation.py` -- keep `ExplanationPort`, `fallback_explanation` (unchanged) and the 1.3 groups. Add `ExplanationSource.LIVE_AI`, frozen `ExplanationDraft(time_tradeoff, cost_tradeoff)`, `validate_draft(raw, fallback) -> ExplanationDraft | None` and an optional `draft` field on `FallbackExplanation` (default `None`; kept as the single explanation type to avoid churn). `resolve_explanation` returns `dataclasses.replace(fallback, source=LIVE_AI, draft=draft)` only for a valid draft.
- `src/voyageai/adapters/` (new, named in the architecture) -- `anthropic_explainer.py`: adapter, prompt, payload, response parsing; `port_from_environment(environ)`.
- `src/voyageai/__init__.py` -- `create_app(explanation_port=<sentinel>)`: default → `port_from_environment(os.environ)`; an explicit port (or `None`) wins. Keep Flask and SDK imports lazy.
- `src/voyageai/templates/dashboard.html` (explanation section) -- move the rule-based fact sentences and limitations paragraph into Jinja macros reused by the live branch; rule-based output stays byte-identical (golden tests prove it).
- `src/voyageai/presentation/routes.py` -- unchanged flow.
- `tests/web/test_recommendation_view.py` -- reuse `section`, `RecordingPort`, golden constants and number-provenance check; existing returning-port values stay invalid in 1.4.
- `tests/web/__init__.py` -- remove `VOYAGEAI_AI_API_KEY` from `os.environ` at import (sanctioned; keeps `create_app()` tests offline).
- `pyproject.toml`, `uv.lock` -- only through the approved `uv add anthropic==<latest>`; record the resolved version.

## Tasks & Acceptance

**Execution (each test-first, observed Red → Green → Refactor; full suite after each):**
- [ ] `src/voyageai/application/explanation.py` + `tests/application/test_explanation.py` -- draft type, `validate_draft` per Design Notes, `LIVE_AI`, `draft` field, `resolve_explanation`.
- [ ] `src/voyageai/adapters/__init__.py`, `src/voyageai/adapters/anthropic_explainer.py` + `tests/adapters/__init__.py`, `tests/adapters/test_anthropic_explainer.py` -- adapter with injected client; `port_from_environment`; client built with explicit key, timeout, `max_retries=0`; tests use fake clients only.
- [ ] `src/voyageai/__init__.py` + `tests/web/__init__.py` + web tests -- default wiring; suite offline.
- [ ] `src/voyageai/templates/dashboard.html` + `tests/web/test_recommendation_view.py` -- macros, live branch, label.
- [ ] `tests/domain/test_voyage.py` -- importing domain/application does not load `flask` or `anthropic`.
- [ ] `README.md` -- per decision 9 (run/test commands, configuration table, safe key handling; no full overhaul).

**Risk-based test matrix (priority 1 = highest):**

| ID | P | Level | What |
|---|---|---|---|
| T-W1 | 1 | Integration (Flask client) | With a live draft, table values, selected scenario and policy equal the no-key page for 0, 1, 359, 360, 361, 600, 719, 720 |
| T-V1 | 1 | Unit | Each rejection class: malformed, numeric, number word, decision word, superlative, unknown/absent role, wrong time direction, wrong cost direction, negation with the selected option, > 600 chars |
| T-V2 | 1 | Unit | For every delay 0–720, generated true role sentences are accepted and their direction-flipped versions rejected |
| T-V3 | 1 | Unit | Role phrases do not trigger checks by themselves. Accept: "The faster option gives the planner a different balance of time and fuel." (no comparison term); "The faster option arrives earlier but is costlier than the selected option." (true relation); the later eligible role via a synthetic comparison. Reject: "The selected option is faster." (comparison about the selected option alone); "The excluded option is faster than the selected option." (wrong direction); "The faster option is cheaper than the selected option."; a role phrase not offered at the current delay (e.g. "the same-time option" at 0) |
| T-W2 | 1 | Integration | No key / only `ANTHROPIC_API_KEY` at 720 and 360 → exact 1.3 page; adapter not built |
| T-W3 | 1 | Integration | Timeout, connection, authentication, rate-limit and server errors, refusal, `max_tokens`, non-JSON, contradictory draft at 720 and 360 → 1.3 page, port called once |
| T-A1 | 1 | Unit | `port_from_environment`: unset, blank, whitespace → `None`; key passed explicitly; `max_retries == 0`; timeout connect 3 s, read 10 s |
| T-A2 | 1 | Unit | Key sentinel absent from adapter `repr`, rendered pages and captured `logging` output |
| T-A3 | 2 | Unit | Payload holds only current display values, role relations and selected id; no key, no previous delay |
| T-A4 | 2 | Unit | Response parsing: single text block JSON; `stop_reason` handling; SDK exceptions propagate to `resolve_explanation` |
| T-W4 | 2 | Integration | Live label equals decision 6 exactly (model id included); no mock/rule-based label; AI paragraphs autoescaped; every number token in the explanation body (all text except the `explanation-label` element) is a table value |
| T-W5 | 2 | Integration | Live 720 → live 360, live 720 → failing 360 → no stale text; invalid delay with key → 400, no call |
| T-D1 | 2 | Unit | Domain/application imports load neither `flask` nor `anthropic` |
| T-R1 | 1 | Regression | All 104 existing tests pass unchanged |
| M-1…M-7 | 1 | Manual | See Verification |

**Acceptance Criteria:**
- Given a valid draft, when the page renders, then every number in the explanation body (excluding the source label) appears in the current table and the selected scenario equals `recommend(comparison).selected_id`.
- Given no key, when the suite and the app run, then behaviour equals Story 1.3 and the 104 existing tests pass.
- Given the repository and its history after implementation, when scanned with the key-shape pattern and, while a key is set, for its exact value, then nothing is found, and no `.env` file is tracked.
- Given a clean clone, when the README commands are followed without a key, then dependencies install, the tests pass and the app starts.
- Given implementation is complete, when Implementation Notes are read, then each TDD cycle shows observed Red and Green and the final full suite passes.

## Design Notes

**Validation (`validate_draft`)** — accept only a `dict` with exactly `time_tradeoff` and `cost_tradeoff`, each a `str`, stripped non-empty, ≤ 600 characters (enforced here: structured outputs do not support `maxLength`). Reject, per field and sentence (split on `.`, `!`, `?`, `;`):
- any `isnumeric()` character; number words (zero–twenty, thirty…ninety, hundred, thousand, million, billion, half, twice, double, triple, dozen, percent);
- decision words (recommend*, should, must, instead, prefer*, better, worse, best, worst, choose, opt, switch, select* outside the role phrase "the selected option") and superlatives (earliest, latest, fastest, slowest, soonest, cheapest, lowest, highest, most, least);
- the words option(s), scenario(s), alternative(s) outside an offered role phrase.

**Role phrases first.** Before any other check, match the offered role phrases (case-insensitive, whole phrase, longest first) and replace each with a role marker. Every later check — number words, decision words, superlatives, option/scenario words and comparison terms — runs on the masked text, so "faster" in "the faster option", "later" in "the later eligible option", "selected" in "the selected option" and "same-time" in "the same-time option" never count as terms by themselves. The same words outside a role phrase are checked normally.

**Contradiction rule (decision 7).** Offered role phrases come from the current `FallbackExplanation`: "the selected option"; "the faster option" (earlier-arriving eligible); "the same-time option"; "the later eligible option"; "the excluded option" (arrives after the reference). A phrase is offered only when its group has exactly one scenario. Each non-selected role has a time relation to the selected option (from its group) and a cost relation (unrounded `fuel_cost_usd`: higher, equal or lower). Approved comparison terms: time earlier {earlier, sooner, faster}, later {later, slower}, same {"at the same time"}; cost higher {costlier, "more expensive", "higher fuel cost"}, lower {cheaper, "less expensive", "lower fuel cost"}. Any other comparative (more, less, higher, lower, greater, fewer, quicker …) is rejected. A sentence with an approved term must name one or two roles; with two, one is the selected option. The first role is the subject and the other role (or the selected option) the baseline; every term must match the computed subject-vs-baseline relation. A sentence naming only the selected option may not use comparison terms. Negation words (not, no, never, n't, neither, nor, without) are rejected in any sentence that names a role. Residual risk: this is a lexical check, not semantic verification, and it is not a guarantee that the qualitative text is correct. Vague claims without these terms (e.g. "protects the schedule") cannot be checked mechanically; they are mitigated by the app facts shown first, the label naming the AI as author of the trade-off text only, and manual review (M-3). Tests and docs must not describe the validation as guaranteeing correct AI text.

**Prompt and request.** System text (fixed): explain why the already-selected option fits the given simulated results; one to three sentences per field; use only the offered role phrases and approved comparison terms, with the relations given; no digits, number words, superlatives, advice or recommendation language; JSON only. User content: JSON with the current delay as display text, each scenario's display values (ETA B, ETA C, berth wait, fuel, cost — formatter strings), role phrase and relations, selected id. `client.messages.create(model="claude-sonnet-5-5", max_tokens=4000, output_config={"effort": "low", "format": {"type": "json_schema", "schema": <two required strings, additionalProperties false>}}, …)`; no `thinking` parameter (Sonnet 5.5 cannot disable thinking; adaptive is the default). Accept only `stop_reason == "end_turn"` with exactly one text block that parses as JSON.

**Client.** `anthropic.Anthropic(api_key=key, timeout=Timeout(10.0, connect=3.0), max_retries=0)` (`Timeout` is the SDK's `httpx2.Timeout`). Passing `api_key` explicitly means the SDK never falls back to `ANTHROPIC_API_KEY` or `ant` profiles; the adapter is built only when `VOYAGEAI_AI_API_KEY` is non-blank.

**Timeout limits.** Connect ≤ 3 s; each read, write and pool wait ≤ 10 s. These are per-phase limits, not a total wall-clock limit: a non-streaming response sends no bytes until generation finishes, so the wait is about connect + generation (≤ about 13 s), but a server trickling bytes could exceed it, and DNS lookup is not guaranteed to fall under the connect limit. This meets AD-6 ("finite connect/read deadlines, no automatic retries"); a hard total cap (extra thread) is not added for simplicity. The SDK retries timeouts twice by default, so `max_retries=0` is required and tested. The page waits synchronously; Flask's development server is threaded, so other requests are not blocked.

**Live layout.** Label → existing "Policy-selected scenario" line → fact sentences (macro, identical to rule-based) → "Time trade-off (AI): …" and "Cost trade-off (AI): …" (autoescaped) → limitations paragraph (macro).

**Key handling.** Enter the key without shell history: `read -rs VOYAGEAI_AI_API_KEY && export VOYAGEAI_AI_API_KEY` (paste, Enter); never type the key itself into a command or pass it as a command-line argument; `unset VOYAGEAI_AI_API_KEY` afterwards. Use a dedicated key with a low spend limit in the Anthropic Console and revoke it after the course. The app keeps the key only inside the SDK client, never in `app.config`, logs or templates; provider exceptions are swallowed without logging or rendering their text; Flask debug stays off; do not set `ANTHROPIC_LOG`.

**Secret checks.** `KEY_SHAPE='sk-ant-[A-Za-z0-9_-]{20,}'` matches the shape of a real Anthropic key, not documented prefixes, patterns or placeholders (this pattern text itself, `sk-ant-…` and the test value `test-key-not-real` do not match). Pattern scans are a safety net, not proof: a key could have another shape, so while a key is set the exact value is also searched (`grep -F` with the variable, never the literal; skipped when the variable is empty, because an empty `grep -F` pattern matches every line). Before every commit: `git diff --cached | grep -nE "$KEY_SHAPE"` returns nothing.

**Verified against official documentation (2026-12-10).** Models overview: `claude-sonnet-5-5`, $2 / $10 per million input/output tokens, adaptive thinking, default effort `high`, thinking cannot be disabled. Structured outputs: `claude-sonnet-5-5` listed; `output_config.format` with `json_schema`; `additionalProperties: false` required; `minLength`/`maxLength` unsupported; parse not guaranteed on `refusal` or `max_tokens`. PyPI `anthropic`: latest 2.19.0, `requires_python >=3.10`, classifier Python 3.14, runtime dependencies anyio, docstring-parser, httpx2, jiter, opentelemetry-api, pydantic, sniffio, typing-extensions. Python SDK docs: `httpx2.Timeout(…, connect=…)`, default timeout 10 min, `max_retries` default 2 including timeouts, `APITimeoutError` subclasses `APIConnectionError`. The exact version is re-checked and recorded at `uv add` time.

## Verification

**Local commands (developer machine only; the separate environment preserves the existing `.venv`; not for the README):**
- `export UV_PROJECT_ENVIRONMENT="$HOME/VoyageAI-story-1-1-2026-12-09_10-12-15/python-env-3.14.10" && uv run --locked python -m unittest discover -s tests` -- expected: all pass (104 existing + new), offline.
- Same export, `uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000` -- debug off.
- `KEY_SHAPE='sk-ant-[A-Za-z0-9_-]{20,}'; git log -p --all | grep -cE "$KEY_SHAPE"; git grep -nE "$KEY_SHAPE"` -- expected `0` and no output.
- While a key is set: `[ -n "$VOYAGEAI_AI_API_KEY" ] && git log -p --all | grep -cF -- "$VOYAGEAI_AI_API_KEY"` -- expected `0`.
- `git ls-files | grep -E '(^|/)\.env'` -- expected empty.

**Portable commands (README; a clean machine with Git, uv and Python 3.14 — `uv python install 3.14` if missing):**
- `uv sync --locked` -- installs the locked dependencies into the project's `.venv`.
- `uv run --locked python -m unittest discover -s tests` -- all tests pass without a key or network.
- `uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000`, then open `http://127.0.0.1:5000/` -- works without a key; README notes that another free port can be used if 5000 is busy (macOS AirPlay Receiver).
- Optional live AI: `read -rs VOYAGEAI_AI_API_KEY && export VOYAGEAI_AI_API_KEY` before the run command; `unset VOYAGEAI_AI_API_KEY` afterwards.

**Manual checks (user, before `bmad-code-review`):**
- M-1 Without key: 0, 360, 720 and an invalid value → Story 1.3 behaviour.
- M-2 With key (entered via `read -rs`): 0, 360, 720 → live label; facts equal the table; selected scenario unchanged.
- M-3 Read the AI paragraphs at 0, 360, 720: no numbers, no advice, nothing contradicting the table.
- M-4 720 → 360 → 0 → 720 with key: no stale text.
- M-5 Invalid key: page still renders with the 1.3 fallback; no key or error text visible.
- M-6 Before `unset VOYAGEAI_AI_API_KEY`: run the exact-value check above; then unset and `history | grep -cE 'sk-ant-[A-Za-z0-9_-]{20,}'` → `0`.
- M-7 After the implementation commit: `git clone` the repository into a temporary directory and follow only the README's portable commands without a key → install, tests and app start succeed; remove the clone afterwards.

## Implementation Notes

## Spec Change Log

## Review Triage Log
