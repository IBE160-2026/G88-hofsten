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
