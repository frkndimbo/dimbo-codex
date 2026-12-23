---
trigger: always_on
description: Shared host policy for Antigravity CLI and IDE, maintained by agent_config.py.
---

<!-- managed:codex-shared -->
{{policy}}

## Antigravity
- Resolve shared policy documents under `~/.codex/`, not the current project.
- Use native project rules and local tools within runtime permissions. For skills outside the core list, read only the relevant `~/.codex/skills/<name>/SKILL.md` if accessible.
- Do not assume Codex tools, providers, hooks, permissions, or memory are available here.
