#!/usr/bin/env python3
"""NGH Invention Relay 1.0. Python 3.9+, standard library only, offline."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Repeated JSON field: " + k)
        result[k] = v
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


BRIEFS = read(ROOT / "briefs.json")
WORLD = read(ROOT / "observations.json")
ITEM = {c: f for f in BRIEFS["families"] for c in f["cases"]}


def response(rule, samples):
    """Return a binary signal at the end of a 16-sample observation window."""
    if len(samples) != 16:
        raise ValueError("Expected 16 samples")
    if rule in ("cw", "ccw"):
        if set(samples) - set("0+-"):
            raise ValueError("Invalid dial trace")
        net = samples.count("+") - samples.count("-")
        return net >= 3 if rule == "cw" else net <= -3
    if set(samples) - set("01"):
        raise ValueError("Invalid binary trace")
    active = [m.span() for m in re.finditer("11+", samples)]
    if rule == "single":
        return len(active) == 1
    if rule == "double":
        return len(active) == 2 and active[1][0] - active[0][1] <= 4
    if rule in ("tap", "hold"):
        if len(active) != 1:
            return False
        duration = active[0][1] - active[0][0]
        return duration <= 4 if rule == "tap" else duration >= 7
    if rule == "live":
        return samples.endswith("11")
    if rule == "memory":
        return bool(active)
    raise ValueError("Unknown rule: " + str(rule))


def evaluate(cid, plan):
    f, w = ITEM[cid], WORLD[cid]
    if not isinstance(plan, dict) or set(plan) != {"mount", "rule"}:
        raise ValueError(cid + " needs exactly mount and rule")
    m, r = plan["mount"], plan["rule"]
    if not (type(m) is str and type(r) is str and m in f["mounts"] and r in f["rules"]):
        raise ValueError(cid + " contains a choice outside its brief")
    a, b = f["mounts"][m]
    lo, hi = w["interval_mm"]
    fits = a <= lo <= hi <= b
    trials = f["trials"]
    if len(w["expected"]) != len(trials):
        raise ValueError("Missing labels for " + cid)
    errors = []
    for trial, target in zip(trials, w["expected"]):
        actual = int(response(r, trial["samples"]))
        if actual != target:
            errors.append(dict(event=trial["event"], samples=trial["samples"],
                               expected=target, got=actual))
    return dict(case=cid, mount=m, rule=r, interval_mm=[lo, hi], capacity_mm=[a, b],
                fit=fits, behavior=not errors, passed=fits and not errors,
                traces=len(trials), errors=errors)


def relay_record(cid, inherited, chosen):
    """Reconstruct the simulation with the same owner's labels on both designs."""
    def review(plan):
        r = evaluate(cid, plan)
        return dict(design=dict(plan), capacity_mm=r["capacity_mm"], fit=r["fit"],
                    checks=r["traces"], hits=r["traces"] - len(r["errors"]),
                    mismatches=r["errors"])

    case = WORLD[cid]
    return {"schema": "ngh-relay/1.0", "case": cid, "synthetic": True,
            "owner_reply": case["reply"], "interval_mm": case["interval_mm"],
            "inherited": review(inherited), "chosen": review(chosen)}


def verify_record(record):
    cid = record.get("case")
    if type(cid) is not str or cid not in ITEM:
        raise ValueError("Unknown case in exported record")
    try:
        base = record["inherited"]["design"]
        plan = record["chosen"]["design"]
    except (KeyError, TypeError) as err:
        raise ValueError("Record needs inherited and chosen designs") from err
    reconstructed = relay_record(cid, base, plan)
    if json.dumps(record, sort_keys=True) != json.dumps(reconstructed, sort_keys=True):
        raise ValueError("Record does not match the simulation. Rescore edited choices as a plain submission.")
    return cid, plan


def score(plans, single=None):
    if not isinstance(plans, dict):
        raise ValueError("A submission must be a JSON object")
    if "schema" in plans:
        cid, design = verify_record(plans)
        if single and single != cid:
            raise ValueError("Expected case " + single + ", received " + cid)
        plans, single = {cid: design}, cid
    want = {single} if single else set(ITEM)
    if set(plans) != want:
        raise ValueError("Expected case IDs " + ", ".join(sorted(want)))
    rows = [evaluate(cid, plans[cid]) for cid in ITEM if cid in plans]
    counts = {k: sum(x[k] for x in rows) for k in ("fit", "behavior", "passed")}
    counts["cases"] = len(rows)
    counts["trace_checks"] = sum(x["traces"] for x in rows)
    counts["signal_errors"] = sum(len(x["errors"]) for x in rows)
    counts["all_four"] = sum(all(x["passed"] for x in rows if x["case"] in f["cases"])
                              for f in BRIEFS["families"] if set(f["cases"]) <= want)
    return dict(summary=counts, results=rows)


def compare():
    old, worked = read(ROOT / "unchanged.json"), read(ROOT / "worked.json")
    runs = {}
    for name, change in (("Unchanged", ()), ("Mount only", ("mount",)),
                         ("Rule only", ("rule",)), ("Worked example", ("mount", "rule"))):
        p = {cid: {key: (worked if key in change else old)[cid][key]
                   for key in ("mount", "rule")} for cid in ITEM}
        runs[name] = score(p)["summary"]
    return runs


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="command")
    for k in ("brief", "ask", "measure", "example"):
        opt = subs.add_parser(k)
        opt.add_argument("case", choices=sorted(ITEM))
    opt = subs.add_parser("score")
    opt.add_argument("file", type=Path, help="Candidate JSON or exported browser design")
    opt.add_argument("--case", choices=sorted(ITEM), help="Expect just one case in the file")
    opt.add_argument("--json", action="store_true", help="Include every conflicting trace")
    subs.add_parser("compare")
    args = cli.parse_args()
    if args.command in (None, "compare"):
        print("NGH Invention Relay 1.0  |  Synthetic fixtures  |  No model or hardware")
        print(f"{'Condition':18} {'Fit':>6} {'Rule':>6} {'Both':>6} {'Full families':>16}")
        for name, c in compare().items():
            print(f"{name:18} {c['fit']:>6} {c['behavior']:>6} {c['passed']:>6}"
                  f" {c['all_four']:>16}")
        print("Out of 16 cases in 4 families. Each case has 8 signal checks.")
        print("Worked choices are hand-authored with access to the answers.")
    elif args.command == "score":
        report = score(read(args.file), args.case)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            for r in report["results"]:
                m, w = r["capacity_mm"], r["interval_mm"]
                notes = [] if r["fit"] else [f"mount {m} misses {w} mm"]
                if r["errors"]:
                    e = r["errors"][0]
                    notes.append(f"{e['event']}: expected {e['expected']}, got {e['got']}")
                print(r["case"], "PASS" if r["passed"] else "FAIL", " | ".join(notes))
            print(json.dumps(report["summary"]))
        return 0 if all(r["passed"] for r in report["results"]) else 1
    else:
        cid = args.case
        f, w = ITEM[cid], WORLD[cid]
        if args.command == "ask":
            print(f["question"], "\n" + w["reply"])
        elif args.command == "example":
            plan = read(ROOT / "worked.json")[cid]
            print(json.dumps(relay_record(cid, f["parent"], plan), indent=2))
        elif args.command == "measure":
            print(f["dimension"], w["interval_mm"], "mm inclusive")
        else:
            print(json.dumps({"case": cid, **{k: v for k, v in f.items() if k != "cases"}},
                             indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as err:
        print("Input error:", err, file=sys.stderr)
        sys.exit(2)

