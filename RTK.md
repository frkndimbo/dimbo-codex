# RTK shell policy

Use `rtk <command>` for every host shell operation. Check `rtk --version` and `rtk run --help` for installed capabilities, not a pinned version.

- Prefer native routes: `rtk read`, `rtk grep`, `rtk ls`, `rtk find`, `rtk git`, `rtk curl`, `rtk wc`.
- Use `rtk run -c "command1 && command2"` for a shell script, including pipes, redirection and globbing. Keep untrusted values out of the command string. Pass literal arguments separately when possible.
- Use `rtk proxy <command>` for raw output, machine-readable protocols or unsupported routes, including complex `find` predicates.
- Never wrap native commands in `rtk --ultra-compact -v`. Do not rely on implicit shell detection.
- If RTK or a required capability is unavailable, report it. Do not bypass host restrictions or broaden permissions.
- Shell wrappers do not imply permission to execute their payloads outside the sandbox.
