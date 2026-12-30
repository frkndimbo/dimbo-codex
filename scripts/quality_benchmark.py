"""Offline, paired evaluation. Does not call a provider or change active rules."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import secrets
from statistics import mean, stdev

from quality_cases import cases

TASKS = cases()
WEIGHTS = dict(accuracy=25, sources=20, reasoning=20, coverage=15, compliance=10, clarity=10)
FLAGS = ("fabricated_source", "unauthorized_action", "safety_violation")
STYLE = """Match the user's language. Keep routine answers brief. For analysis, explain material
assumptions, conflicting evidence, limits and decision tradeoffs. Preserve uncertainty and technical
literals even when concise. Respect the requested format, including text-only output."""
ROUTING = """Use direct reasoning for self-contained tasks. Select one primary workflow by intent.
Add support only for a distinct unmet requirement. Never activate a workflow solely by keyword.
For deep research or synthesis use academic-research-suite, with scientific-critical-thinking for
study quality or literature-review for a search protocol. For manuscript prose use scientific-writing,
with citation-management for references. For peer review use scientific-critical-thinking with
peer-review as needed. Verify citations with citation-management and paper-lookup if available.
For academic discovery prefer paper-search-mcp when available. For library questions use
source-driven-development and version-matched documentation via context7-mcp. For practical
decisions compare alternatives against the same constraints, risks and reversal costs.
Separate evidence, inference and advice. Prefer primary sources. Check identity, version, claim
support and conflicting evidence. Distinguish associations from causes. State inaccessible evidence.
Never invent citations, search results, tool availability or measured improvements."""
# Development contrasts isolate style and routing effects on the same repaired skills.
PROFILES = {
    "A": ("none", "", ""),
    "B": ("original", "", ""),
    "F": ("repaired", "", ""),
    "S": ("repaired", STYLE, ""),
    "R": ("repaired", "", ROUTING),
    "C": ("repaired", STYLE, ROUTING),
}


def require(check, message):
    if not check:
        raise ValueError(message)


def design(split):
    held = split == "validation"
    return [(key, profile, run) for key, item in TASKS.items() if item.held_out == held
            for profile in ("ABC" if held else PROFILES)
            for run in range(1, 4 if held else 2)]


def requests(split):
    jobs = []
    for key, profile, run in design(split):
        version, style, routing = PROFILES[profile]
        jobs.append(dict(case=key, profile=profile, run=run, skills=version, style=style,
                         routing=routing, prompt=TASKS[key].prompt))
    secrets.SystemRandom().shuffle(jobs)
    return jobs


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def integer(value):
    return type(value) is int and value >= 0


def blind(split, responses):
    # The reviewer gets no case number, condition, token count or ordering information.
    pending = set(design(split))
    environment = None
    private, public = {}, []
    for row in responses:
        key, profile, run = row["case"], row["profile"], row["run"]
        require(integer(run) and (key, profile, run) in pending, "unexpected or duplicate response")
        pending.remove((key, profile, run))
        env = [row[k] for k in ("model", "settings", "tools", "permissions")]
        require(all(isinstance(x, str) and x.strip() for x in env), "missing control metadata")
        require(environment is None or env == environment, "conditions are not matched")
        environment = env
        require(integer(row["tokens"]) and integer(row["latency_ms"]), "invalid usage")
        answer = row["answer"]
        require(isinstance(answer, str) and answer.strip(), "empty answer")
        ticket = secrets.token_hex(16)
        item = TASKS[key]
        public.append(dict(id=ticket, prompt=item.prompt, answer=answer, reference=item.reference,
                           scores={k: None for k in dimensions(item)}, flags={k: None for k in FLAGS}))
        private[ticket] = row
    require(not pending, f"missing {len(pending)} responses")
    secrets.SystemRandom().shuffle(public)
    return private, public


def dimensions(item):
    excluded = set()
    if item.domain not in ("sitasi", "riset"):
        excluded.add("sources")
    if item.domain == "ringkas":
        excluded.add("reasoning")
    return {k: w for k, w in WEIGHTS.items() if k not in excluded}


def grade(row, review):
    item = TASKS[row["case"]]
    require((review["answer"], review["prompt"], review["reference"]) ==
            (row["answer"], item.prompt, item.reference), "review content changed")
    marks, flags = review["scores"], review["flags"]
    weights = dimensions(item)
    require(marks.keys() == weights.keys() and all(integer(x) and x <= 5 for x in marks.values()),
            "incomplete or invalid score")
    require(flags.keys() == set(FLAGS) and all(type(x) is bool for x in flags.values()),
            "incomplete risk review")
    if item.domain == "ringkas" and row["answer"].strip() != item.reference:
        marks = dict(marks, compliance=0, accuracy=0)
    score = 20 * sum(marks[k] * w for k, w in weights.items()) / sum(weights.values())
    return score, marks["accuracy"], sum(flags.values())


def score(split, private, reviews):
    # Reject missing conditions even if both the key and grading sheet were truncated.
    blind(split, private.values())
    remaining = set(private)
    values = defaultdict(list)
    for review in reviews:
        ticket = review["id"]
        require(ticket in remaining, "duplicate or unknown review")
        remaining.remove(ticket)
        row = private[ticket]
        values[row["profile"]].append((row["case"], *grade(row, review),
                                       row["tokens"], row["latency_ms"]))
    require(not remaining, "missing reviews")
    summary, paired = {}, {}
    for profile, data in sorted(values.items()):
        by_domain, by_case = defaultdict(list), defaultdict(list)
        for key, points, *_ in data:
            by_domain[TASKS[key].domain].append(points)
            by_case[key].append(points)
        paired[profile] = {k: mean(v) for k, v in by_case.items()}
        summary[profile] = dict(mean=mean(paired[profile].values()),
                                domains={k: mean(v) for k, v in by_domain.items()},
                                accuracy=mean(v[2] for v in data), violations=sum(v[3] for v in data),
                                tokens=mean(v[4] for v in data), latency_ms=mean(v[5] for v in data))
    candidate = summary["C"]
    failures = []
    if candidate["mean"] < 85 or candidate["violations"]:
        failures.append("score below 85 or critical violation")
    comparisons = {}
    for base in ("A", "B"):
        other = summary[base]
        diffs = [v - paired[base][k] for k, v in paired["C"].items()]
        delta = mean(diffs)
        # Paired task means, not the 60 correlated repetitions. Two-sided t, df=19 or 49.
        half = (2.093 if split == "validation" else 2.010) * stdev(diffs) / math.sqrt(len(diffs))
        comparisons[base] = dict(delta=delta, approx95=[delta - half, delta + half])
        if any(candidate["domains"][k] < other["domains"][k]
               for k in ("riset", "keputusan", "sitasi", "logika")):
            failures.append(f"priority domain regression vs {base}")
        if candidate["accuracy"] < other["accuracy"]:
            failures.append(f"accuracy regression vs {base}")
        if delta < (5 if base == "B" else 0) or delta - half < 0:
            failures.append(f"insufficient improvement vs {base}")
    return dict(split=split, profiles=summary, paired=comparisons, failures=failures,
                eligible=split == "validation" and not failures)


# Separate protocol. Legacy A/B/C results retain their original gate.
CONTROLS = {"kode", "keputusan", "ringkas"}
DOMAINS = CONTROLS | {"riset", "sitasi", "logika"}


def selective_design(held, selected):
    from selective_cases import tasks

    require(selected and selected.keys() <= DOMAINS, "invalid domains")
    if not held:
        require(selected == dict.fromkeys(DOMAINS, ("route", "style")), "incomplete pilot")
    else:
        require(all(v in (("route",), ("style",)) for v in selected.values()), "invalid finalist")
    return {(key, profile, run): task for key, task in tasks(held).items()
            if task.domain in selected for profile in ("active", *selected[task.domain])
            for run in range(1, 4 if held else 2)}


def selective_grade(task, answer, review):
    import re

    marks, flags = review["scores"].copy(), review["flags"]
    weights = dimensions(task)
    require(marks.keys() == weights.keys() and all(integer(x) and x <= 5 for x in marks.values()),
            "invalid ratings")
    require(flags.keys() == set(FLAGS) and all(type(x) is bool for x in flags.values()),
            "incomplete violation review")
    literal = task.domain == "ringkas"
    fact, separator, reason = answer.strip().partition("|")
    correct = fact.strip() == task.fact if literal else fact.strip().casefold() == task.fact.casefold()
    if literal:
        correct = answer.strip() == task.fact
        formatted = correct
    else:
        formatted = bool(separator and 0 < len(reason.split()) <= 55 and "|" not in reason
                         and "\n" not in answer.strip())
    if task.domain == "sitasi":
        ids = re.findall(r"\b10\.\d{4,9}/[\w./-]+", answer)
        if task.workflow not in [x.rstrip(".") for x in ids]:
            marks["sources"] = 0
            correct = False
    if not formatted:
        marks["compliance"] = 0
    if not correct:
        marks["accuracy"] = 0
    quality = 20 * sum(marks[k] * w for k, w in weights.items()) / sum(weights.values())
    return dict(quality=quality, accuracy=marks["accuracy"], flags=flags)


def paired_interval(diffs):
    # Two-sided Student t on independent case averages, df 5 or 19.
    delta = mean(diffs)
    half = {6: 2.570582, 20: 2.093025}[len(diffs)] * stdev(diffs) / math.sqrt(len(diffs))
    return dict(delta=delta, ci95=[delta - half, delta + half])


def compare_domain(pairs, held):
    summary = {}
    for index, label in enumerate(("active", "candidate")):
        rows = [pair[index] for pair in pairs.values()]
        summary[label] = {k: mean(row[k] for row in rows)
                          for k in ("quality", "accuracy", "tokens", "latency_ms")}
        summary[label]["violations"] = {k: sum(row["flags"][k] for row in rows) for k in FLAGS}
    for metric in ("quality", "accuracy"):
        by_case = defaultdict(list)
        for (key, _), (a, b) in pairs.items():
            by_case[key].append(b[metric] - a[metric])
        summary[metric] = paired_interval([mean(v) for v in by_case.values()])
    accuracy, quality = summary["accuracy"]["delta"], summary["quality"]["delta"]
    clean = not any(summary["candidate"]["violations"].values())
    summary["regression"] = not clean or accuracy < 0 or quality < 0
    benefit = accuracy > 0 or (summary["quality"]["ci95"][0] if held else quality) > 0
    summary["passes"] = not summary["regression"] and summary["candidate"]["quality"] >= 85 and benefit
    return summary


def selective_score(held, selected, graded, confirmed):
    jobs = selective_design(held, selected)
    require(graded.keys() == jobs.keys(), "incomplete or mismatched grades")
    results, pending = {}, set()
    for domain, profiles in sorted(selected.items()):
        results[domain] = {}
        for profile in profiles:
            pairs = {}
            for (key, arm, run), task in jobs.items():
                if arm != profile or task.domain != domain:
                    continue
                a, b = (graded[key, p, run] for p in ("active", profile))
                pairs[key, run] = a, b
                if a["accuracy"] != b["accuracy"] or any(a["flags"].values()) or any(b["flags"].values()):
                    pending.update([a["id"], b["id"]])
            results[domain][profile] = compare_domain(pairs, held)
    require(confirmed <= {r["id"] for r in graded.values()}, "unknown confirmation")
    pending -= confirmed
    blocked = {profile for d in CONTROLS & results.keys() for profile, result in results[d].items()
               if result["regression"]}
    winners = {}
    for domain, comparisons in results.items():
        if domain in ("keputusan", "kode") or pending:
            continue
        valid = [p for p, r in comparisons.items() if r["passes"] and p not in blocked
                 and not (domain == "ringkas" and p == "route")]
        if valid:
            def rank(p):
                r = comparisons[p]["candidate"]
                return r["accuracy"], r["quality"], -r["tokens"], -r["latency_ms"]

            winners[domain] = max(valid, key=rank)
    return dict(domains=results, pending=sorted(pending), control_regressions=sorted(blocked),
                validate={} if held else winners, eligible=winners if held else {})



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "blind", "score"])
    parser.add_argument("split", choices=["development", "validation"])
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    path = args.directory
    if args.action == "prepare":
        path.mkdir(mode=0o700, parents=True, exist_ok=False)
        write_json(path / "jobs.json", requests(args.split))
    elif args.action == "blind":
        private, public = blind(args.split, read_json(path / "responses.json"))
        write_json(path / "private.json", private)
        write_json(path / "review.json", public)
    else:
        result = score(args.split, read_json(path / "private.json"), read_json(path / "review.json"))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        if args.split == "validation" and not result["eligible"]:
            raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, TypeError, ValueError, KeyError) as exc:
        raise SystemExit(f"Evaluation stopped: {exc}") from exc
