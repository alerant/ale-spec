# drift-01 — Framework errors use the problem format with generic codes

**State:** applied
**Document:** spec
**Created by:** 07-validate · 2026-12-10
**Reason category:** missed
**Affected documents:** spec · plan · tasks
**DoD weakening:** none
**Approved by:** non-interactive validation run, all steps approved in advance · 2026-12-10

## Justification

The spec says every error answer is `application/problem+json` with `status`, `code` and `detail` (section "Error response", FT-05), but it names only the three domain codes. Round 1 of the validation found that the answers of the framework itself (an unsupported method, an unknown path, an unreadable body, an unexpected failure) kept Spring's default body without a `code` (`MF-01`, `round-01/code-review.md`). The fix made them problem answers, so the codes of these cases had to be chosen; the review of round 2 (`MF-03`, `round-02/code-review.md`) asked that the rule be written into the spec. No `DoD-NN` changes; the rule only makes the already approved sentence "every error answer" precise.

## Items

| # | place | what changes | old | new | affected identifiers |
|---|---|---|---|---|---|
| 1 | Assumptions, after `FT-05` | a new assumption `FT-10`: an error answered by the framework (unsupported method, unknown path, unreadable body, unsupported media type) has the HTTP status name as `code` in upper case with underscores (`NOT_FOUND`, `METHOD_NOT_ALLOWED`, `UNSUPPORTED_MEDIA_TYPE`); an unexpected failure is `500` with code `INTERNAL_ERROR` and a fixed `detail` that carries no internal text; `status` and `code` are the contract, the `detail` wording is not | not named | `FT-10` | FT-10 |
