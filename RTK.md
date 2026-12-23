# RTK shell policy

Use `rtk <command>` for every shell command. Verify installed capabilities via `rtk --version` and `rtk run --help`.

- Prefer native read, grep, ls, find, git, curl and wc routes.
- Use `rtk run -c "command1 && command2"` for operators, redirects and globs. Pass untrusted values as literal arguments outside command strings.
- Use `rtk proxy <command>` for raw output, protocols or unsupported routes, including complex find predicates.
- No implicit shell detection or native `--ultra-compact -v`. Report missing capabilities; wrappers never bypass sandbox or approval requirements.
