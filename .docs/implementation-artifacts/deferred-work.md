# Deferred Work

## Deferred from: code review of spec-1-2-compare-the-three-calculated-voyage-responses.md (2026-12-09)

- Story 1.1's "Current delay" line in `src/voyageai/templates/dashboard.html:75` always says "minutes", so a delay of 1 shows "1 minutes". Pre-existing from Story 1.1; found while reviewing the matching Story 1.2 line. **Resolved 2026-12-09** at the user's request: both texts now use `format_minutes`.

## Deferred from: spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md (2026-12-10)

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: Full README overhaul after Epic 1 (description and screenshot, prerequisites, folder overview, links to planning and process documents, test instructions).
  evidence: User decision 9A (2026-12-10) keeps Story 1.4 to run/test commands and AI configuration; the full review is a closing task after Epic 1 (IBE160 assessment criterion 6).

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: `MAX_TOKENS = 4000` with non-disableable adaptive thinking might, on a slow response, exceed the 10 s per-phase read limit and fall back silently (review iteration 2, finding S13; unverified, would be medium).
  evidence: Depends on real generation time at effort `low`; settle by timing live requests during manual check M-2 and, if fallbacks occur from read timeouts, lower `MAX_TOKENS` or revisit the read limit with the user.

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: Possible future quality improvement (not a defect): reduce live-explanation fallbacks by telling the model in `SYSTEM_PROMPT`, under "Reason form", that reason sentences never compare (no lower, less, higher, more, fewer, faster, slower, cheaper, earlier, later or other comparison words; differences only in comparison sentences), with the approved example "The selected option has an arrival at C that depends on the berth windows at B." Validation rules unchanged.
  evidence: Manual checks M-2/M-3 (2026-12-11): of 7 live drafts with a valid key, 3 fell back; both with a known cause (diagnostic runs at 360 and 540) were rejected only for comparatives ("lower", "less") in an M2 reason sentence, which the approved validator correctly rejects. The prompt already says "no comparatives". Not prioritised now (user decision 2026-12-11): fallback is permitted and safe under the approved spec and documented in the README; the change is a quality improvement, not a requirement breach; its effect can only be confirmed with paid calls and would need TDD, regression and review. Would change only `SYSTEM_PROMPT` and the non-frozen "Prompt and request" note, with a test that every word of the example is in the vocabulary.

## Deferred from: code review of spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md (2026-12-12)

The live-explanation validation is lexical and structural (fixed sentence templates, a closed vocabulary, comparisons checked against the computed relations). It is not a complete semantic check: neutral vocabulary words can still form a misleading statement (decision 7, Design Notes). The three items below are concrete cases of that limitation. The user deferred them on 2026-12-12 instead of renegotiating the vocabulary again. Reasons: every further word removal makes valid text rarer and fallbacks more frequent; the fallback is always correct; the application facts are shown before the AI text, and the label names the AI as author of the trade-off text only; S2 (the most serious case, the decision responsibility) was fixed in Change 5. Any change would need a spec change, TDD, full regression and a new review.

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: S1 — planner sentences (M3) can still state an outcome through shared words, e.g. "The planner checks the cargo, and the contract applies to the voyage." and "The planner checks that the laytime terms are given." (both accepted at 720; verified 2026-12-12). The Change 4 split blocks only the listed outcome verbs (meets, holds, …); a second clause after "and"/"that" with shared words such as applies, apply, given, actual or available can still present a contractual or operational matter as settled.
  evidence: Consequence: a live explanation may suggest that a contract or laytime matter is settled, against the prompt rule "never as verified, met or fulfilled". The fixed limitations paragraph still says these matters are not assessed and must be checked separately. Possible fix: move those words to the M2-only list, or allow only one clause in M3 (no second subject). Settle with named regression tests like T-V9.

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: S3 — words that act as an unchecked baseline or a quantity remain shared: "planned", "actual", "current", "both", "each", "either". E.g. "The selected option keeps the planned arrival at C." is accepted (verified 2026-12-12). This is the same kind of problem that removed "reference" and "under" in Change 3 and the S2 sentence "… earlier than planned" in review 2, and the prompt forbids "quantities".
  evidence: Consequence: a reason sentence may refer to a baseline (a "planned" arrival) that the application does not model or check. No number or direction word can be added, so the effect is limited to an unchecked qualitative claim. Possible fix: remove or move these words; check the effect on fallback frequency first.

- source_spec: `.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md`
  summary: S4 — there is no diagnostic of why a live explanation fell back. A wrong or revoked key (401), rate limits, timeouts, refusals and rejected drafts all give the same fallback page; nothing is logged (the spec requires provider exceptions to be swallowed without logging or rendering their text).
  evidence: Consequence: troubleshooting needs separate diagnostic scripts, as during M-2 on 2026-12-11 (fallbacks were traced only with `diag_call.py`/`diag_app.py` outside the project). Possible fix: log only a fixed reason code (exception class or rejection category, never the message, key or draft text), behind an explicit debug setting. This is a new feature and needs a spec decision on key safety and logging.
