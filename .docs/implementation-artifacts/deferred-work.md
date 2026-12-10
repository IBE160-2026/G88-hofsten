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
