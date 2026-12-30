# Skill routing

Use the smallest relevant set, normally 1–3 skills. Announce names before non-trivial work. Honor explicitly requested skills within runtime and authorization limits.

## Discovery
- Codex lists a limited catalog in prompts. Missing metadata does not imply missing files. Check `~/.codex/config/skills-core.json` first, then search active `~/.codex/skills/` by directory name. Read only the relevant `SKILL.md` and necessary references.
- Antigravity CLI uses the same core index through native registration. Keep local selections; do not bulk-register the catalog.
- If unavailable, report the gap and use a suitable local alternative. Never invent capabilities. Never auto-load gated content or execute skill scripts merely because they exist.

## Selection
- T2/T3 code: start with `universal-defensive-coding`. Add a domain skill only for distinct requirements. Do not stack review, simplification and hardening by default.
- Agent instructions: `agents-md`. OpenAI: `.system/openai-docs`. Architecture and APIs: `api-and-interface-design`. Debugging: `debugging-and-error-recovery`. Host operations: `linux-host-ops`.
- For framework, cloud, testing, Git, performance or marketing work, select by primary risk. Verify version-sensitive claims via current official docs or Context7.
- For academic research, start with `academic-research-suite`. Add `scientific-critical-thinking` for methods, `literature-review` for evidence synthesis, `scientific-writing` for manuscript prose, or `peer-review` for manuscript review. Prioritize primary evidence, study quality, conflicting findings and limitations. Separate findings from inference.
- Academic IT/CS or ML: use `paper-search-mcp` for discovery, not Context7. Include Zotero metadata and citation workflows when relevant.
- For authorized defensive security, prefer the most specific active defensive skill. Respect scope and runtime restrictions.
- Use Graphify for complex navigation with a relevant current graph, not routine searches.

## Maintenance
- Preserve protected academic, fullstack and Linux packs. No bulk installs, symlinking, pruning or moves to review without explicit scope. Permanent deletion requires a count/hash manifest and explicit confirmation.
- Keep the active catalog in Codex home. Do not install to the legacy agents directory. Leave system and gated folders outside the shared index.
- After changes run `rtk proxy python3 scripts/check_skill_hygiene.py` and `rtk proxy python3 scripts/agent_config.py validate` from Codex home. Inspect integration reports only when diagnosing conflicts.
