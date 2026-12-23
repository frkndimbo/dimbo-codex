# Diff Review

One-line summary: final review checks whether the diff matches spec, avoids scope creep, and leaves rollback clear.

## Review Order
- User intent: every changed file must map to the requested outcome.
- Safety: no secrets, broad trust, destructive commands, or silent prod impact.
- Correctness: config keys valid, links resolvable, generated files reproducible.
- For coding, apply `universal-defensive-coding` to changed paths: failure behavior, cleanup, concurrency, new diagnostics and avoidable complexity. Do not prescribe unrelated refactors.
- Tokenomics: no bloated AGENTS text, repeated guidance, or static loading of optional resources.
- Hygiene: no `.bak`, `*.example`, `*~`, broad staging, or unrelated refactor.

## Required Output
- Changed files grouped by purpose.
- Verification commands with pass/fail.
- Known residual risk.
- Rollback path.

## Escalation
- Review auth, infra, security, agent policy, MCP and multi-file config in depth. Keep the active model and verify rollback.
- Keep small docs-only changes on the active config after checks pass.
