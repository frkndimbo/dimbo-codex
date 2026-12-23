# Eval Design

One-line summary: verification must be chosen before edits and tied to user-visible success criteria.

## Eval Ladder
- Follow `VERIFY.md` for check order, project commands and reporting.
- For `universal-defensive-coding`, select observable success and failure cases before edits: invalid input, cleanup, partial writes, competing updates, deadlines or cancellation as applicable.
- For shared configuration, preview drift, check idempotence and exercise rollback in isolation. Verify each available runtime separately.

## Required For Codex Config
- `rtk proxy codex --version`
- Inspect `rtk proxy codex mcp list` and `rtk proxy codex debug prompt-input` through a local filter. Report counts or presence only, not raw configuration or prompt data.
- `rtk git status --short`
- Skill changes: `rtk proxy python scripts/check_skill_hygiene.py` when available.

## Failure Policy
- If the same approach fails twice, stop and write root cause, attempts, wrong assumptions, new strategy, confidence.
- Do not report partial pass as full pass.
- If a check fails from missing env secret, state required variable name only.

## Token Rules
- Run narrow checks first.
- Summarize repeated failures instead of pasting full logs.
- Store bulky evidence in `inbox/` only when future turns need it.
