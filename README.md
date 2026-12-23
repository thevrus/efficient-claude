<p align="center">
  <img src="assets/icon.png" alt="efficient-claude" width="160">
</p>

# efficient-claude

### Stop paying Opus prices for grep.

Claude Code subagents run on your session's model, so every search and log read burns Opus-rate usage from your plan. efficient-claude sends each one to the cheapest model that still does the job, so your limits last longer.

```bash
claude plugin install model-router --marketplace thevrus/efficient-claude
```

Needs Claude Code 2.1.292+. Codex, Cursor, OpenCode: `npx skills add thevrus/efficient-claude -g` (skill only, no hook).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/savings-dark.svg">
  <img src="assets/savings.svg" alt="Illustrative cost of 10 subagent tasks: $3.84 all on Opus, $1.19 routed, 69% less." width="600">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/evals-dark.svg">
  <img src="assets/evals.svg" alt="Eval results: 30 of 30 runs routed to the right model with efficient-claude, 7 of 30 without." width="600">
</picture>

## How to use it

Work as usual. When Claude hands work to a helper, it picks the model and says why:

```
> add a CSV export to the reports page

Routing to scan/haiku: find where report rows are built and the existing PDF export code.
Routing to build/sonnet: add the CSV export button and handler following the PDF export.
Routing to reason/opus: read-only review of the diff by an agent that never saw the build.
```

To steer it, call it by name: `/efficient-claude refactor auth, use subagents for search and tests`. Say "do it right" and the core work goes to Fable; otherwise Fable is used only after Opus misses twice.

## How it routes

| Job | Model | Effort |
| --- | --- | --- |
| Search, logs, summaries | Haiku | low |
| Edits and tests from a clear plan | Sonnet | medium |
| Debugging, refactors, reviews | Opus | medium |
| You say "do it right", or Opus missed twice | Fable | medium |

- Security, auth, money and data never go below Opus, and go to Fable only if you ask or Opus missed twice.
- Logs, big files and wide searches go to Haiku, so Opus reads a 30-line summary instead.
- When a cheaper model misses, the task climbs one tier at a time.
- A reviewer that never saw the work checks anything you ship.
- A hook fills in a model for a helper started without one (Sonnet, or Opus on risky prompts), so it does not inherit the expensive default. Agents that pin their own model, and other plugins' agents, are left alone. Built-in `Explore` searches always run on Haiku.

**Do you need it?** On 8 small test tasks the plugin cut total session cost 18%, most of it on one log task; 23 of 24 runs passed, against 24 of 24 without. On Opus 5.5, setting `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` instead saved about the same; it has not been rerun on 5.6. Pick the plugin for the risk floor (security work stays on Opus), Haiku for bulk reading, and the route line on every delegation; pick the env var if you just want cheaper helpers.

<details>
<summary><b>The savings math</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/prices-dark.svg">
  <img src="assets/prices.svg" alt="Price per million tokens, input/output: Fable 5.2 $8/$40, Opus 5.6 $4/$20, Sonnet 5.6 $2/$10, Haiku 5.5 $0.10/$0.50 (40x cheaper than Opus)." width="600">
</picture>

One session, 10 subagent tasks, list prices (an assumed mix, [not a benchmark](docs/comparison.md)):

| Task | Count | All on Opus | Routed |
| --- | --- | --- | --- |
| Search / logs | 6 | $2.16 | $0.05 (Haiku) |
| Edits from a plan | 3 | $1.08 | $0.54 (Sonnet) |
| Debug unknown cause | 1 | $0.60 | $0.60 (Opus) |
| **Total** | 10 | **$3.84** | **$1.19** (-69%) |

Only subagent spend changes; your main session is billed as before.

</details>

<details>
<summary><b>How it was tested</b></summary>

Each test sends Claude a real request 3 times with the plugin and 3 times without, then grades it. Six of the ten cases check which model actually ran (`modelUsage`); the rest check the dispatch or the answer. Opus 5.6 session, Claude Code 2.1.354, about $9 a run:

```bash
claude plugin eval . --model opus -j 4   # then: python3 evals/chart.py
python3 -m unittest discover hooks        # hook unit tests
```

These check routing, not cost or answer quality. A second suite checks both:

```bash
claude plugin eval . --eval-dir evals-quality --model opus --judge-model sonnet \
  --scaffold --keep-temp --allow-tools Write Edit -j 5
python3 evals-quality/compare.py   # run right away: it reads the kept temp dirs
```

8 tasks with known answers and planted traps (decoy files, a red-herring log error, a misleading code comment, a second injection point), graded by regex, a Sonnet judge with written ground truth, and for the coding task 37 hidden tests. Opus 5.6 session, Claude Code 2.1.354, 3 runs each, 23 Dec 2026:

| Setup | Runs passed | Total cost (8 tasks) |
| --- | --- | --- |
| No plugin | 24/24 | $6.64 |
| efficient-claude 2.0 | 23/24 | $5.46 (-18%) |

The one miss found the right line, fix and second affected caller; the judge split 1-2 because it also called a 60-second cache a small, separate factor. About three quarters of the saving is one task, finding a root cause in a log (-70%); the other seven together saved about 5%, and the security review cost 19% more. In the three large-input tasks that did not ask for a subagent, Claude did the reading itself on Opus, so the plugin saved little there.

On Opus 5.5 two days earlier the plugin scored 24/24 at -19%, and `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` with no plugin 24/24 at about -17%. The env var has not been rerun on 5.6.

The saving is smaller than the illustration above because the Opus main session is most of a real session's cost, and these tasks are small; it grows with how much reading and editing goes to helpers.

</details>

<details>
<summary><b>Model aliases and providers</b></summary>

Routing uses aliases (`haiku`, `sonnet`, `opus`, `fable`), which follow the newest model on the Anthropic API. `opus` and `sonnet` are Opus 5.6 and Sonnet 5.6 from Claude Code 2.1.354 (Enterprise admins must enable them). Off the Anthropic API `haiku` is still Haiku 4.5. Prices checked 23 Dec 2026; re-check tiers on your own tasks after a model release. Full rules: [SKILL.md](skills/efficient-claude/SKILL.md). Sources: [rationale.md](skills/efficient-claude/references/rationale.md).

</details>

If it saves you tokens, a star helps others find it. [![skills.sh](https://skills.sh/b/thevrus/efficient-claude)](https://skills.sh/thevrus/efficient-claude) · MIT
