# Spec design

Before T2/T3 edits, define the smallest testable change. Skip routine lookups.

- State the intended outcome, affected systems, exclusions and verified inputs.
- Identify interface changes, trust boundaries, resource ownership, invariants and partial-failure behavior.
- Check authorization, impact on production, secret exposure and data loss.
- Define observable acceptance criteria and rollback before implementation.
- Keep the active router. Delegate bounded evidence gathering only when permitted, never final decisions.
- Cite relevant paths and lines instead of copying files. Use `inbox/` only for bulky state needed later.
