# Evaluation design

Choose checks before edits; follow `VERIFY.md` for commands and reporting.

- Test success and the most consequential applicable failure: invalid input, interruption, cleanup, stale writes, timeouts or cancellation.
- Shared configuration: preview, verify idempotence and test rollback in isolation on supported CLIs.
- Codex: check version and filter `rtk proxy codex mcp list` and `rtk proxy codex debug prompt-input` locally. Report presence and counts, never raw data.
- Check `rtk git status --short` and skill hygiene when relevant.
- After two similar failures, revisit assumptions per `WORKFLOW.md`. Report partial success accurately; name missing variables only.
