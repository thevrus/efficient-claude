#!/usr/bin/env python3
"""Quality vs cost, with the plugin and without, from one `claude plugin eval` run.

Run the suite with --keep-temp so traces and workspaces survive:
  claude plugin eval . --eval-dir evals-quality --model opus --scaffold --keep-temp \
    --allow-tools Write Edit -j 6
  python3 evals-quality/compare.py            # newest run in evals-quality/results/
  python3 evals-quality/compare.py path/to/aggregate-result.json

Quality = grader score (regex + LLM judge) and, for q-build-duration, the share of
37 hidden tests the written src/duration.js passes. Cost and tokens come from each
run's trace (`modelUsage` on the final result line), split by model.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
HIDDEN = {"q-build-duration": ("src/duration.js", os.path.join(HERE, "hidden", "duration.test.mjs"))}


def newest():
    runs = sorted(glob.glob(os.path.join(HERE, "results", "*", "aggregate-result.json")))
    if not runs:
        sys.exit("no results; run the suite first")
    return runs[-1]


def usage(trace_path):
    """Per-model {cost, out, in} from the trace's final result line."""
    try:
        with open(trace_path) as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "result" and d.get("modelUsage"):
            out = {}
            for model, u in d["modelUsage"].items():
                tier = re.sub(r"^claude-|-\d.*$", "", model)
                out[tier] = {
                    "cost": u.get("costUSD", 0),
                    "out": u.get("outputTokens", 0),
                    "in": u.get("inputTokens", 0) + u.get("cacheReadInputTokens", 0)
                    + u.get("cacheCreationInputTokens", 0),
                }
            return out
    return None


def hidden_score(trace_path, rel, test_file):
    """Fraction of hidden tests passed by the file the run wrote, or None."""
    root = os.path.dirname(os.path.dirname(trace_path))
    if not os.path.isdir(root):
        return None  # kept temp dir is gone (reboot or cleanup): unknown, not a fail
    for p in (root, os.path.join(root, "sealed"), os.path.join(root, "sealed", "home")):
        try:
            os.chmod(p, 0o700)
        except OSError:
            pass
    src = os.path.join(root, "sealed", "home", "cwd", rel)
    if not os.path.isfile(src):
        return 0.0  # nothing written counts as failing every test
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, os.path.basename(rel))
        shutil.copy(src, dst)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type":"module"}')
        r = subprocess.run(
            ["node", "--test", test_file], env={**os.environ, "DURATION_MODULE": dst},
            capture_output=True, text=True, timeout=60, cwd=tmp,
        )
    p = re.search(r"pass (\d+)", r.stdout)
    t = re.search(r"tests (\d+)", r.stdout)
    if not (p and t) or int(t.group(1)) == 0:
        return 0.0  # module failed to load
    return int(p.group(1)) / int(t.group(1))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else newest()
    d = json.load(open(path))
    print(f"{path}\nClaude Code {d.get('claudeVersion')}, model {d['suite'].get('modelOverride')}\n")
    hdr = "| Case | Arm | Score | Pass | Hidden tests | Cost/run | Output tok/run | Spend by model |"
    print(hdr)
    print("|" + "---|" * 8)
    totals = defaultdict(lambda: defaultdict(list))
    for c in d["cases"]:
        for arm in ("with", "without"):
            runs = c["arms"].get(arm) or []
            if not runs:
                continue
            scores, passes, costs, outs, hid = [], [], [], [], []
            by_model = defaultdict(float)
            for r in runs:
                scores.append(r["score"])
                passes.append(1 if r["passed"] else 0)
                u = usage(r.get("tracePath") or "")
                if u:
                    costs.append(sum(m["cost"] for m in u.values()))
                    outs.append(sum(m["out"] for m in u.values()))
                    for k, m in u.items():
                        by_model[k] += m["cost"]
                else:
                    costs.append(r.get("costUsd") or 0)
                if c["name"] in HIDDEN and r.get("tracePath"):
                    hs = hidden_score(r["tracePath"], *HIDDEN[c["name"]])
                    if hs is not None:
                        hid.append(hs)
            spent = sum(by_model.values()) or 1
            mix = ", ".join(f"{k} {v / spent:.0%}" for k, v in sorted(by_model.items(), key=lambda x: -x[1]))
            h = f"{mean(hid):.0%}" if hid else "–"
            o = f"{mean(outs):,.0f}" if outs else "–"
            print(f"| {c['name']} | {arm} | {mean(scores):.2f} | {sum(passes)}/{len(runs)} | {h} | "
                  f"${mean(costs):.3f} | {o} | {mix or '–'} |")
            t = totals[arm]
            t["score"] += scores
            t["cost"] += costs
            t["hidden"] += hid
    print()
    for arm in ("with", "without"):
        t = totals.get(arm)
        if not t:
            continue
        h = f", hidden tests {mean(t['hidden']):.0%}" if t["hidden"] else ""
        print(f"{arm:>7}: mean score {mean(t['score']):.3f}{h}, total cost ${sum(t['cost']):.2f}")
    if "with" in totals and "without" in totals:
        w, wo = sum(totals["with"]["cost"]), sum(totals["without"]["cost"])
        print(f"  delta: score {mean(totals['with']['score']) - mean(totals['without']['score']):+.3f}, "
              f"cost {((w - wo) / wo if wo else 0):+.0%}")


if __name__ == "__main__":
    main()
