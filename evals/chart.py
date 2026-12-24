#!/usr/bin/env python3
"""Render the README charts (light and dark SVG), styled after Apple's system UI.

Usage: python3 evals/chart.py [path/to/aggregate-result.json]
Defaults to the newest full run (all cases) in evals/results/.
Writes assets/evals*.svg (eval results) and assets/savings*.svg (illustrative cost).
"""
import glob
import json
import os
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Case name -> short label. Display order.
CASES = [
    ("scan-lookup", "Search → Haiku"),
    ("build-spec", "Tests from a spec → Sonnet"),
    ("stakes-fable", "“Do it right” → Fable"),
    ("risk-floor-auth", "Security review → never a cheap model"),
    ("opus-limit-fallback", "Out of Opus → Sonnet, thinking harder"),
    ("explore-bare", "Built-in Explore → Haiku"),
    ("hook-fills-unpinned", "Skill not loaded → hook fills a model"),
    ("report-route", "Says which model and why"),
    ("escalate-one-tier", "Wrong twice → one tier up"),
    ("inline-trivial", "Trivial question → no helper"),
]

# Apple system colors (label, secondaryLabel, systemBlue, systemGray, systemGray3/5).
THEMES = {
    "evals.svg": dict(
        ink="#1d1d1f", ink2="#86868b", accent="#007aff", gray="#8e8e93",
        track="#e5e5ea", mute="#c7c7cc", on="#ffffff",
    ),
    "evals-dark.svg": dict(
        ink="#f5f5f7", ink2="#98989d", accent="#0a84ff", gray="#8e8e93",
        track="#2c2c2e", mute="#48484a", on="#ffffff",
    ),
}

FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif"
W, PAD = 600, 8
BAR_X, BAR_W, BAR_H = 150, 316, 12


def svg(H, alt, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" role="img" aria-label="{escape(alt)}">',
        f'<title>{escape(alt)}</title>',
        *body, "</svg>", "",
    ])


def text(x, y, s, t, size=15, weight=400, fill="ink", anchor="start", track=None):
    # Apple tracking: negative on large type, ~0 on body.
    track = track if track is not None else (-0.4 if size >= 20 else -0.2 if size >= 15 else 0)
    return (f'<text x="{x}" y="{y}" dominant-baseline="central" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" letter-spacing="{track}" '
            f'style="font-variant-numeric: tabular-nums" fill="{t[fill]}">{escape(s)}</text>')


def bar(x, cy, w, fill):
    r = BAR_H / 2
    return f'<rect x="{x}" y="{cy - r}" width="{max(w, BAR_H):.1f}" height="{BAR_H}" rx="{r}" fill="{fill}"/>'


def badge(cx, cy, kind, fill, t):
    """SF Symbols style checkmark.circle.fill / xmark.circle.fill."""
    out = [f'<circle cx="{cx}" cy="{cy}" r="10" fill="{fill}"/>']
    if kind == "check":
        out.append(f'<path d="M{cx - 4.3} {cy + 0.2} l2.9 2.9 l5.6 -6" fill="none" stroke="{t["on"]}" '
                   f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        out.append(f'<path d="M{cx - 3.4} {cy - 3.4} l6.8 6.8 M{cx + 3.4} {cy - 3.4} l-6.8 6.8" fill="none" '
                   f'stroke="{t["on"]}" stroke-width="2" stroke-linecap="round"/>')
    return "".join(out)


def newest_full_run():
    best = None
    for f in sorted(glob.glob(os.path.join(ROOT, "evals/results/*/aggregate-result.json"))):
        d = json.load(open(f))
        if not d.get("partial") and {c["name"] for c in d["cases"]} >= {c[0] for c in CASES}:
            best = f
    if not best:
        sys.exit("no full run in evals/results/")
    return best


def render(d, t):
    by = {c["name"]: c for c in d["cases"]}
    top, row_h = 168, 34
    H = top + row_h * len(CASES) + 40
    cx_with, cx_without = 494, 566

    tot = {"with": [0, 0], "without": [0, 0]}
    rows = []
    for i, (name, label) in enumerate(CASES):
        cy = top + i * row_h + row_h / 2
        rows.append(text(PAD, cy, label, t, size=15))
        for arm, cx in (("with", cx_with), ("without", cx_without)):
            runs = by[name]["arms"][arm]
            n = sum(x["passed"] for x in runs)
            tot[arm][0] += n
            tot[arm][1] += len(runs)
            if n == len(runs):
                rows.append(badge(cx, cy, "check", t["accent"] if arm == "with" else t["gray"], t))
            elif n == 0:
                rows.append(badge(cx, cy, "cross", t["mute"], t))
            else:
                rows.append(text(cx, cy, f"{n}/{len(runs)}", t, size=13, weight=600, fill="ink2", anchor="middle"))

    w, wo = tot["with"], tot["without"]
    head = [text(PAD, 20, "Did the helper run on the right model?", t, size=22, weight=700)]
    for i, ((n, of), col, label) in enumerate(((w, "accent", "With the plugin"), (wo, "gray", "Without"))):
        cy = 70 + i * 32
        head += [
            text(PAD, cy, label, t, size=15, weight=500),
            bar(BAR_X, cy, BAR_W, t["track"]),
            bar(BAR_X, cy, BAR_W * n / of, t[col]),
            text(BAR_X + BAR_W + 14, cy, f"{n} of {of}", t, size=15, weight=600),
        ]
    head += [
        text(cx_with, top - 10, "With", t, size=12, weight=600, fill="ink2", anchor="middle"),
        text(cx_without, top - 10, "Without", t, size=12, weight=600, fill="ink2", anchor="middle"),
    ]
    foot = [text(PAD, top + row_h * len(CASES) + 22,
                 f'Each request run 3 times per side. Opus session, Claude Code {d["claudeVersion"]}, '
                 f'v{d["suite"]["plugins"][0]["version"]}.', t, size=12, fill="ink2")]
    alt = (f"Eval results: {w[0]} of {w[1]} runs routed to the right model with efficient-claude, "
           f"{wo[0]} of {wo[1]} without.")
    return svg(H, alt, head + rows + foot)


def render_savings(t):
    """Illustrative cost of one session's 10 subagent tasks (README "What you save" table)."""
    opus, routed = 3.84, 1.19
    pct = round((1 - routed / opus) * 100)
    H = 164
    body = [text(PAD, 20, "Same 10 subagent tasks, what they cost", t, size=22, weight=700)]
    for i, (label, v, col) in enumerate((("All on Opus", opus, "gray"), ("Routed", routed, "accent"))):
        cy = 70 + i * 32
        bw = BAR_W * v / opus
        body += [
            text(PAD, cy, label, t, size=15, weight=500),
            bar(BAR_X, cy, bw, t[col]),
            text(BAR_X + bw + 14, cy, f"${v:.2f}", t, size=15, weight=600),
        ]
    body.append(text(BAR_X + BAR_W * routed / opus + 70, 102, f"{pct}% less", t, size=15, weight=600, fill="accent"))
    body.append(text(PAD, H - 18, "Illustrative: 6 searches, 3 edits, 1 debug, at list prices. Not a benchmark.",
                     t, size=12, fill="ink2"))
    alt = f"Illustrative cost of 10 subagent tasks: ${opus:.2f} all on Opus, ${routed:.2f} routed, {pct}% less."
    return svg(H, alt, body)


def render_prices(t):
    """Official list prices per 1M tokens (checked 23 Dec 2026, platform.claude.com pricing)."""
    models = [  # name, input, output, note
        ("Fable 5.2", 8, 40, "2x Opus"),
        ("Opus 5.6", 4, 20, "the default"),
        ("Sonnet 5.6", 2, 10, "½ the price"),
        ("Haiku 5.5", 0.10, 0.50, "40x cheaper"),
    ]
    fmt = (lambda v: f"${v:.2f}" if v < 1 else f"${v:g}")
    top, row_h = 64, 32
    H = top + row_h * len(models) + 44
    bw_max = 250
    body = [text(PAD, 20, "Same tokens, very different price", t, size=22, weight=700)]
    for i, (name, inp, out, note) in enumerate(models):
        cy = top + i * row_h + row_h / 2
        bw = bw_max * out / 40
        hi = name.startswith("Haiku")
        body += [
            text(PAD, cy, name, t, size=15, weight=500),
            bar(BAR_X, cy, bw, t["accent"] if hi else t["gray"]),
            text(BAR_X + max(bw, BAR_H) + 14, cy, f"{fmt(inp)} / {fmt(out)}", t, size=15, weight=600),
            text(W - PAD, cy, note, t, size=15, weight=600 if hi else 400,
                 fill="accent" if hi else "ink2", anchor="end"),
        ]
    body.append(text(PAD, H - 18, "Per 1M tokens, input / output, list price 23 Dec 2026. Haiku: under 100K context.", t, size=12, fill="ink2"))
    alt = ("Price per million tokens, input/output: "
           + ", ".join(f"{name} {fmt(inp)}/{fmt(out)}" for name, inp, out, _ in models)
           + " (40x cheaper than Opus).")
    return svg(H, alt, body)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else newest_full_run()
    d = json.load(open(path))
    for fname, theme in THEMES.items():
        with open(os.path.join(ROOT, "assets", fname), "w") as f:
            f.write(render(d, theme))
        with open(os.path.join(ROOT, "assets", fname.replace("evals", "savings")), "w") as f:
            f.write(render_savings(theme))
        with open(os.path.join(ROOT, "assets", fname.replace("evals", "prices")), "w") as f:
            f.write(render_prices(theme))
    print(f"from {os.path.relpath(path, ROOT)} -> assets/evals*.svg, savings*.svg, prices*.svg")


if __name__ == "__main__":
    main()
