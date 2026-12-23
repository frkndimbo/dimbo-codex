# Tokenomics Policy

Use only the context and verification justified by the task risk.

## Routing
- T0: questions, inspections and non-coding tasks. Skip coding skills unless reviewing code.
- T1: small low-risk edits. Use focused checks and inline principles.
- T2: features, external integrations, complex debugging or refactoring. Use spec, evaluation and diff review.
- T3: auth, DB, infrastructure, permissions or agent configuration. Also check failure recovery and rollback, even for one file.
- Keep the active router. Delegate only if authorized and useful. Read `universal-defensive-coding` once when applicable, not the entire skill catalog.

## Context Compression
- Every instruction doc starts with a one-line summary.
- Keep focused docs below 1,000 words.
- Use linked docs from `AGENTS.md` instead of embedding long procedures.
- Use `inbox/` for active state and bulky notes; load only active notes.

## MCP And Tool Output
- Keep JSON for protocol calls and machine validation.
- Use compact Markdown, TOON, or table summaries only for large homogeneous result sets after tool execution.
- If accuracy matters more than token count, prefer canonical JSON plus short summary.

## Waste Patterns To Cut
- Repeated tree scans after file targets are known.
- Repeated tool descriptions from irrelevant skills.
- Broad subagent chatter without acceptance criteria.
- Verification started only after implementation.
- Full log dumps instead of grouped failures.
