---
name: universal-defensive-coding
description: Apply language-agnostic defensive coding principles when implementing, modifying, debugging, refactoring, or reviewing code. Prioritize safety, correctness, readability, and measured performance without unnecessary complexity.
---

# Universal defensive coding

Apply to changed behavior, not unrelated code. Follow the language, project contracts and existing tools. For a small edit, check only relevant failure paths. For non-coding work, skip this skill.

## Before editing

Identify the input boundary, owned resources, observable failure behavior and state that must remain valid. Choose the smallest change and a check that would catch the original failure.

## Implementation and review

1. Handle fallible calls idiomatically. Check status codes, propagate failures or catch specific recoverable errors. Preserve context without secrets. Never silently convert an unexpected error into success.
2. Validate external data at trust boundaries. Recheck when ownership, trust or state changes; avoid repeated checks of unchanged invariants in hot loops.
3. Introduce no new warnings under existing build, lint and type checks. Compare with the baseline; do not change global flags, suppress diagnostics or fix unrelated code to obtain a clean report.
4. Keep one coherent responsibility per function. Around 60 logical lines, review cohesion rather than counting lines. Preserve a clear linear flow over single-use fragments.
5. Keep lifetimes short. Prefer immutable values, local ownership and the narrowest practical scope.
6. Return useful errors for invalid input. Reserve assertions for internal invariants; never rely on optional assertions for authorization, validation or recovery. Keep required checks in production.
7. Prefer guard clauses and predictable branching. Bound recursive depth or use iteration for untrusted depth. Prefer idiomatic cleanup over rigid control-flow bans.
8. Bound external waits with deadlines and cancellable operations. Limit retries to transient failures when replay is safe or deduplicated. A retry count cannot bound a blocking call. Long-running services need shutdown and cancellation, not arbitrary lifetime caps.
9. Release files, connections, locks and tasks on success, failure and cancellation. Use the native lifetime or cleanup construct; do not mask the original failure.
10. Protect shared mutations with ownership, synchronization or transactions as appropriate. Detect stale writes, prevent partial publication and make recovery explicit when atomicity spans resources.
11. Avoid redundant work and allocations on measured hot paths. Compare equivalent workloads before claiming a speedup. Never drop a correctness check for speculative performance.
12. Keep the solution proportional. Add abstractions, dependencies or concurrency only for a concrete requirement. Respect the local toolchain, including mandatory Zig for C/C++ on this host.

## Evidence

Check normal behavior and the most consequential applicable edge case: invalid input, failure after acquisition, interrupted write, concurrent update, timeout or cancellation. Report new diagnostics separately from pre-existing ones. State untested cases without printing a full checklist for routine work.
