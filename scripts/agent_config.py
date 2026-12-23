#!/usr/bin/env python3
"""Manage Codex and Antigravity policy without exporting runtime state."""

import argparse
import json
import os
import re
import shutil
import sys
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
from agent_files import Change, commit, fingerprint, preview, read, require, rollback

SOURCE = Path(__file__).resolve().parents[1]
USER = Path.home().resolve()
HOME = Path(os.environ.get("CODEX_HOME") or USER / ".codex").expanduser().absolute()
AGY = USER / ".gemini/config"
CONFIG = HOME / "config.toml"
FROZEN = HOME / "config/config.frozen.toml"
RULES = HOME / "rules/default.rules"
GRAPHIFY = AGY / "rules/rtk-graphify.md"
LEGACY_RTK_GRAPHIFY = "d62a9b5941c11593b097a3646b3b60af7a876b111647cd20eaddce9d8b50f717"
TEMPLATE = "config/config.toml.template"
SKILL_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def unique_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def parse_config(content, name):
    require(content is not None, f"missing {name}")
    try:
        return tomllib.loads(content.decode())
    except ValueError as error:
        raise ValueError(f"invalid TOML: {name}") from error


def validate_skill(name):
    require(isinstance(name, str) and SKILL_ID.fullmatch(name) and len(name) <= 64,
            "invalid skill directory name")
    relative = f"skills/{name}/SKILL.md"
    content = read(SOURCE / relative)
    require(content, f"missing {relative}")
    lines = content.decode().splitlines()
    require(lines[0] == "---" and "---" in lines[1:], f"missing frontmatter: {name}")
    header = lines[1:lines.index("---", 1)]
    for field in ("name", "description"):
        values = [line.split(":", 1)[1].strip() for line in header if line.startswith(field + ":")]
        require(len(values) == 1 and values[0] and not values[0].startswith("#"),
                f"invalid {field}: {name}")
        if field == "name":
            require(values[0] == name, f"skill name mismatch: {name}")
    return relative


def manifest():
    config = parse_config(read(SOURCE / "config/agents.toml"), "agents.toml")
    require(config["version"] == 1, "unsupported manifest version")
    adapter = config["antigravity"]
    require(adapter == {"rule": "rules/codex-shared.md", "skills": "skills.json",
                        "catalog": "~/.codex/skills"}, "unexpected adapter destinations")
    names = json.loads(read(SOURCE / "config/skills-core.json") or b"null")
    require(isinstance(names, list) and "universal-defensive-coding" in names,
            "missing defensive coding skill")
    files = list(config["install"]["files"])
    for relative in files:
        require(re.fullmatch(r"(?:AGENTS|RTK|SPEC_DESIGN|WORKFLOW|VERIFY|EVAL_DESIGN|DIFF_REVIEW|SKILLS_POLICY|TOKENOMICS)\.md|"
                             r"config/(agents\.toml|skills-core\.json|config\.toml\.template)|"
                             r"scripts/(agent_config\.py|agent_files\.py|check_skill_hygiene\.py|config_guard\.sh|install\.sh|install\.ps1)|"
                             r"adapters/antigravity/shared\.md|skills/idea-refine/(examples\.md|frameworks\.md|"
                             r"refinement-criteria\.md|scripts/idea-refine\.sh)", relative),
                "unexpected install path")
        require(read(SOURCE / relative), f"missing distribution file: {relative}")
    files.extend(validate_skill(name) for name in names)
    require(len(files) == len(set(files)), "duplicate install file or skill")
    require({"AGENTS.md", "config/agents.toml", "config/skills-core.json", TEMPLATE,
             "scripts/agent_config.py", "scripts/agent_files.py", "adapters/antigravity/shared.md"}
            <= set(files), "incomplete distribution")
    template = parse_config(read(SOURCE / TEMPLATE), TEMPLATE)
    require(template.get("approval_policy") == "on-request" and
            template.get("sandbox_mode") == "workspace-write", "unsafe template defaults")
    return adapter, names, files


def install(files, args):
    if HOME.resolve() == SOURCE:
        require(not args.force_config, "refusing in-place config replacement")
        print("source is CODEX_HOME; nothing copied")
        return
    require(not SOURCE.is_relative_to(HOME) and not HOME.is_relative_to(SOURCE),
            "overlapping source and destination")
    changes = []
    for relative in files:
        target = HOME / relative
        mode = 0o700 if relative.endswith(".sh") else 0o600
        changes.append(Change(target, read(target), read(SOURCE / relative), mode))
    active = read(CONFIG)
    if active is None or args.force_config:
        changes.append(Change(CONFIG, active, read(SOURCE / TEMPLATE)))
    else:
        print("config.toml preserved")
    preview(changes)
    if not args.dry_run:
        commit(HOME, changes, "install")


def confirm(changes, args, operation):
    token = preview(changes)
    if not any(item.before != item.after for item in changes):
        print("up to date")
        return
    if not getattr(args, "apply", False):
        print("preview only; use --apply --expect", token)
        return
    expected = args.expect
    if not expected and sys.stdin.isatty():
        expected = input("Type preview ID to apply: ").strip()
    require(expected == token, "missing or stale preview ID; preview again")
    commit(HOME, changes, operation)


def guard(args):
    active = read(CONFIG)
    frozen = read(FROZEN)
    if args.restore:
        parse_config(frozen, "frozen config")
        return confirm([Change(CONFIG, active, frozen)], args, "guard")
    parsed = parse_config(active, "config.toml")
    print("config.toml valid; baseline:", "absent" if frozen is None else
          "unchanged" if frozen == active else "different")
    if frozen is not None:
        baseline = parse_config(frozen, "frozen config")
        changed = sum(parsed.get(key) != baseline.get(key) for key in parsed.keys() | baseline.keys())
        print("changed top-level fields:", changed)
    if args.snapshot:
        confirm([Change(FROZEN, frozen, active)], args, "guard")


def render_rule(target):
    template = read(SOURCE / "adapters/antigravity/shared.md").decode()
    require(template.count("{{policy}}") == 1 and "trigger: always_on" in template,
            "invalid Antigravity template")
    policy = read(SOURCE / "AGENTS.md").decode().strip()
    body = template.replace("{{policy}}", policy).encode()
    rendered = body + f"\n<!-- generated-sha256: {fingerprint(body)} -->\n".encode()
    require(len(rendered) <= 24000, "Antigravity rule exceeds file limit")
    previous = read(target)
    if previous is not None:
        old, delimiter, signature = previous.rpartition(b"\n<!-- generated-sha256: ")
        require(delimiter and b"<!-- managed:codex-shared -->" in old and
                signature == f"{fingerprint(old)} -->\n".encode(),
                "unmanaged or locally edited shared rule; resolve before syncing")
    return Change(target, previous, rendered)


def consolidate_graphify():
    original = read(GRAPHIFY)
    if fingerprint(original) != LEGACY_RTK_GRAPHIFY:
        return []
    print("consolidate known RTK duplicate; keep Graphify for complex code navigation")
    return [Change(GRAPHIFY, original, b"""---
trigger: always_on
description: Graphify navigation for complex architecture and dependency questions.
---

For complex repository exploration, prefer Graphify query, path or explain when a current graphify-out/graph.json exists. Do not generate a graph for routine lookups. Follow the shared host shell policy.
""")]


def merge_skills(target, catalog, names):
    previous = read(target)
    data = {} if previous is None else json.loads(previous, object_pairs_hook=unique_keys)
    require(isinstance(data, dict), "skills.json must be an object")
    entries = data.setdefault("entries", [])
    require(isinstance(entries, list) and all(isinstance(entry, dict) and
            isinstance(entry.get("path"), str) for entry in entries), "invalid skill entries")
    matches = [entry for entry in entries if entry["path"].rstrip("/") in
               (catalog, str(HOME / "skills"))]
    require(len(matches) <= 1, "multiple catalog entries; resolve manually")
    if not matches:
        entries.append({"path": catalog, "include_only": []})
    entry = matches[0] if matches else entries[-1]
    selected = entry.get("include_only")
    require(isinstance(selected, list) and all(isinstance(name, str) for name in selected),
            "catalog needs an explicit include_only list; refusing to narrow local access")
    excluded = entry.get("exclude", [])
    require(isinstance(excluded, list) and all(isinstance(name, str) for name in excluded),
            "invalid local exclusions")
    require(not any(value.rstrip("/").split("/")[-1] in names for value in excluded),
            "core skill excluded locally; resolve manually")
    additions = [name for name in names if name not in selected]
    if additions:
        print("register:", ", ".join(additions))
        selected.extend(additions)
        updated = (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    else:
        updated = previous
    return Change(target, previous, updated)


def permissions(args):
    previous = read(RULES)
    if not previous:
        print("no local prefix rules")
        return
    kept = []
    for number, line in enumerate(previous.splitlines(keepends=True), 1):
        match = re.fullmatch(rb'prefix_rule\(pattern=(\[.*\]), decision="allow"\)', line.strip())
        if match and json.loads(match[1])[:1] == ["rtk"]:
            print(f"revoke persistent RTK allow: line {number}")
        else:
            kept.append(line)
    confirm([Change(RULES, previous, b"".join(kept))], args, "permissions")


def diagnostics():
    for tool in ("codex", "agy", "rtk", "zig"):
        print(tool, "available" if shutil.which(tool) else "not found")
    for path in (USER / "AGENTS.md", USER / "GEMINI.md", USER / ".gemini/GEMINI.md", GRAPHIFY):
        if path.is_file():
            text = path.read_text(errors="replace")
            markers = [label for label, pattern in (("pinned RTK", r"(?i)rtk.{0,24}\d+\.\d+\.\d+"),
                       ("static skill count", r"\d+\+? skills"), ("overlapping RTK policy", r"rtk "),
                       ("legacy precedence", r"AGENTS.md` wins")) if re.search(pattern, text)]
            if markers:
                print(f"review local {path}: {', '.join(markers)}")
    if read(CONFIG) is not None:
        guard(argparse.Namespace(snapshot=False, restore=False))
    print("local allow rules:", (read(RULES) or b"").count(b'decision="allow"'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("status", "doctor", "validate", "diff"):
        commands.add_parser(command)
    for command in ("guard", "permissions", "sync"):
        sub = commands.add_parser(command)
        sub.add_argument("--apply", action="store_true")
        sub.add_argument("--expect")
        if command == "guard":
            action = sub.add_mutually_exclusive_group()
            action.add_argument("--restore", action="store_true")
            action.add_argument("--snapshot", action="store_true")
    setup = commands.add_parser("install")
    setup.add_argument("--dry-run", action="store_true")
    setup.add_argument("--force-config", action="store_true")
    commands.add_parser("rollback").add_argument("id")
    args = parser.parse_args()
    if args.command == "guard":
        return guard(args)
    if args.command == "permissions":
        return permissions(args)
    adapter, names, files = manifest()
    if args.command == "install":
        return install(files, args)
    rule = AGY / adapter["rule"]
    registry = AGY / adapter["skills"]
    if args.command == "rollback":
        return rollback(HOME, args.id, {"sync": {rule, registry, GRAPHIFY}, "guard": {CONFIG, FROZEN},
                        "permissions": {RULES}, "install": {HOME / name for name in files} | {CONFIG}})
    print(f"manifest valid: {len(names)} core skills, {len(files)} files")
    if args.command == "validate":
        return
    if args.command in ("status", "doctor"):
        diagnostics()
    if args.command == "sync":
        require(SOURCE == HOME == USER / ".codex", "sync must run from installed ~/.codex")
    changes = [render_rule(rule), merge_skills(registry, adapter["catalog"], names)]
    changes.extend(consolidate_graphify())
    if args.command in ("diff", "sync"):
        confirm(changes, args, "sync")
    else:
        print("Antigravity pending files:", sum(item.before != item.after for item in changes))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, TypeError, UnicodeError, json.JSONDecodeError):
        sys.exit("invalid configuration structure or encoding; inspect locally")
    except (OSError, ValueError, EOFError) as error:
        sys.exit(str(error))
