# Evaluation design

Choose checks before edits; follow `VERIFY.md` for commands and reporting.

- Test success and the most consequential applicable failure: invalid input, interruption, cleanup, stale writes, timeouts or cancellation.
- Shared configuration: preview, verify idempotence and test rollback in isolation on supported CLIs.
- Codex: check version and filter `rtk proxy codex mcp list` and `rtk proxy codex debug prompt-input` locally. Report presence and counts, never raw data.
- Check `rtk git status --short` and skill hygiene when relevant.
- After two similar failures, revisit assumptions per `WORKFLOW.md`. Report partial success accurately; name missing variables only.

## Selective skill and style trials

- Run `rtk proxy python3 -B scripts/test_quality_benchmark.py` offline first.
- Use a new private persistent DIR outside Codex home. Live generation spends model quota.
  Keep the configured router, model, skill files and policies fixed through validation.
- Run `rtk proxy python3 -B scripts/quality_selective.py generate pilot DIR`.
  Repeat to resume matching checkpoints. Each synthetic case gets a fresh read-only
  session with no search, MCP, project instructions, user memory or delegation.
  The benchmark supplies relevant active rules and full selected skill text.
  It tests supplied evidence and fixed selections, not live discovery or automatic routing.
- The 36 active answers pair with 36 routing answers and separately with 36 style answers.
  Keep coding and decision practice fixed. Any control regression blocks that treatment.
  Simple replies also serve as a control and can advance only for style.
- Give reviewers only `DIR/pilot/review.json`. Fill applicable scores 0–5 using the
  rubric below and set each violation flag explicitly. Preserve IDs and original text.
  Check the rationale as well as the answer, including invented sources. The scorer
  checks literal answers, leading facts, DOI presence, separators and length.
- Run `rtk proxy python3 -B scripts/quality_selective.py score pilot DIR`.
  Inspect every pending pair manually for accuracy discrepancies and critical flags.
  Correct ratings if needed, set `verified` only on reviewed entries, then rescore.
  Never clear a confirmed violation just to advance a candidate.
- Only advance `validate` entries from `DIR/pilot/result.json`. Run the same commands
  with `validation` in place of `pilot`, using the same DIR. Each finalist gets
  20 fresh tasks with three runs per condition. Review `DIR/validation/review.json`.
- Require quality at least 85, zero critical violations and no decline in accuracy or
  quality. For a tie in accuracy require positive quality gain in the pilot and a
  strictly positive lower 95% bound in validation. Average paired differences within
  case before computing two-sided t intervals. Keep active behavior on inconclusive
  evidence. Review `eligible` per domain before any deployment. Never combine independent
  style and routing gains without testing their interaction.

## Legacy output quality trials

Use `rtk proxy python3 -B scripts/test_quality_benchmark.py` for offline checks. The
70 synthetic cases in `scripts/quality_cases.py` have 50 development prompts and
20 held-out prompts. Do not show expected answers to generators. Keep results
in a private, untracked directory that survives a restart. Keep source recovery
snapshots outside Codex home.

1. Run `rtk proxy python3 -B scripts/quality_benchmark.py prepare development DIR`
   with a new directory. Repeat with `validation` in another directory only
   after freezing the candidate. Keep prompts, model, tools, permissions and
   generation settings fixed. Use a fresh session for each job.
2. Apply the job's skill version and replace only the style and selection rules
   for which a candidate is supplied. A uses no additional skills. B uses the
   pre-change snapshot. F uses repaired files with existing rules. S and R
   isolate style and routing on F. C combines both. Only A/B/C run in validation,
   three times per prompt. If conditions cannot be isolated, report a partial trial.
3. Supply `responses.json` as a JSON list with case, profile, run, answer,
   model, settings, tools, permissions, tokens and latency_ms. Use stable,
   nonsecret identifiers for the four environment strings. Record integer usage.
4. Run the same command with `blind` instead of `prepare`. Give reviewers only
   `review.json`. Keep the key private. Fill only the applicable ratings from
   0 (absent or wrong) through 3 (partial) to 5 (complete, supported and precise).
   Set each violation flag explicitly. Accept equivalent correct reasoning.
5. Run with `score` and inspect the paired task differences, variation and
   violations. Require at least 85/100, no critical violation, no accuracy or
   priority-domain regression, a five-point gain over B and a nonnegative
   lower confidence bound against A and B. No automatic deployment.

The optional `scripts/quality_trial.py` uses the active Codex router and costs
model quota. It compares fixed instruction excerpts in read-only batches with
tools prohibited, then grades shuffled answers in separate sessions. Supply
a new private output directory and `--model-label` matching the active model.
Use only synthetic inputs. Batch timing and tokens are amortized. Shared context
and model grading limit inference. This diagnostic never authorizes a default
change. Use the same output directory to resume an interrupted run only if
the router, environment and model are unchanged. Script or label changes
require a new directory. The style and routing candidates live in
`scripts/quality_benchmark.py`.
