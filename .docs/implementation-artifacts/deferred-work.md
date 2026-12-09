# Deferred Work

## Deferred from: code review of spec-1-2-compare-the-three-calculated-voyage-responses.md (2026-12-09)

- Story 1.1's "Current delay" line in `src/voyageai/templates/dashboard.html:75` always says "minutes", so a delay of 1 shows "1 minutes". Pre-existing from Story 1.1; found while reviewing the matching Story 1.2 line. **Resolved 2026-12-09** at the user's request: both texts now use `format_minutes`.
