# Diff review

Review the actual diff before completion.

- Scope: map edits to requested outcomes. Preserve unrelated work.
- Safety: check authorization, sensitive data, trust changes, production effects and rollback. Review T3 changes in depth on the active runtime.
- Correctness: validate configuration, references and reproducibility. Apply defensive coding to changed behavior, including failure handling, concurrency, cleanup, diagnostics and complexity.
- Context: avoid duplicated policy, irrelevant skills and unconditional loading.
- Hygiene: reject stray artifacts, backup copies or broad staging. Verify the staged diff separately before publishing.

Report changes by purpose, check results, outstanding risks and recovery steps.
