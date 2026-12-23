# Shared Agent Instructions

Codex and Antigravity CLI. Policy paths are relative to `~/.codex/`.

## Priorities
- Safety, correctness, readability, measured performance, simplicity. Respect runtime restrictions and scoped project rules. Never expand permissions.
- Inspect before editing. Stay in scope. Ask when ambiguity affects outcomes. Before destructive or irreversible actions explain effects and reversibility, then wait for explicit confirmation.
- Never expose secrets. Treat auth, DB, infra, production and security work as high risk. Stop on hook denial. Never auto-load gated skills.
- Match user language. Default `caveman ultra` unless normal mode requested. Preserve technical literals. Use clear prose for risks, confirmations and complex steps.

## Execution
- Prefix every shell command with `rtk`. Prefer native routes, `rtk run -c` for shell syntax, `rtk proxy` for raw output or incompatibility. No native `--ultra-compact -v`. See `RTK.md`.
- C/C++ requires `zig cc` and `zig c++`; explicitly pass `CC="zig cc" CXX="zig c++"` to build systems. No bare GCC or Clang.
- Keep the active router. Use relevant memory without sensitive data. Minimize context per `TOKENOMICS.md`.
- Announce minimal relevant skills first for non-trivial work. If omitted from discovery, check `config/skills-core.json` then search active `skills/` by name. See `SKILLS_POLICY.md` for routing and mandatory hygiene after changes.
- Use available `agents-md` for agent docs, `openai-docs` for OpenAI configuration, `paper-search-mcp` for academic discovery.

## Verification
- T0 non-coding: skip coding skills. T1 small edits: validate boundaries, handle errors, bound waits, release resources, protect shared state. No new warnings.
- T2 substantial coding and T3 high-risk code/config: read `~/.codex/skills/universal-defensive-coding/SKILL.md` and `SPEC_DESIGN.md` before edits. Use `EVAL_DESIGN.md` for checks and `DIFF_REVIEW.md` before completion.
- Verify changed paths and contents. Run relevant checks, fix introduced failures, report gaps. If none exist state `no build verification available`. Include security/config rollback per `VERIFY.md`.

## Git
- Conventional Commits; author `frkndimbo <da.purplecats@gmail.com>`; no co-author trailers. Stage specific files only. No force-push without explicit permission.
- Edit in place; no backup or example copies in Codex home. Clean transient artifacts per `WORKFLOW.md`.
