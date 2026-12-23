# Verification

Choose relevant project checks before editing. Start narrow; expand with risk.

- Prefer existing scripts. Examples: `rtk bun test`, `rtk npm run lint`, `rtk go test ./...`, `rtk cargo test` and configured Clippy. Use the existing Python environment and runner.
- Compare lint, build and type results to baseline. Fix introduced failures and warnings; never weaken checks or refactor unrelated code.
- Exercise normal behavior and the most consequential failure. Check cleanup, bounded waits and recovery when applicable. For UI changes inspect rendered layout and responsiveness.
- Confirm targets and permissions before writes. Use `apply_patch` for source edits. Verify changed paths and content. Preview configuration transactions and preserve recoverable prior state.
- For T3, test rollback in isolation. Keep security work authorized and defensive. Redact credentials, private prompts and configuration values.
- Research: verify version-sensitive claims against current official docs. Use academic discovery tools for papers. Cite sources.

Report what changed, checks run, skipped checks and why, pre-existing versus introduced failures, assumptions and residual risks. Include recovery steps for sensitive changes. Never present partial verification as a pass.
