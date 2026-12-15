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
  <img src="assets/evals.svg" alt="Eval results: 30 of 30 runs routed to the right model with efficient-claude, 4 of 30 without." width="600">
</picture>

## How to use it

Work as usual. When Claude hands work to a helper, it picks the model and says why:

```
> add a CSV export to the reports page

Routing to scan/haiku: find where report rows are built and the existing PDF export code.
Routing to build/sonnet: add the CSV export button and handler following the PDF export.
Routing to reason/opus: read-only review of the diff by an agent that never saw the build.
```

To steer it, call it by name: `/efficient-claude refactor auth, use subagents for search and tests`. Say "do it right" and the core work goes to Fable.

## How it routes

| Job | Model | Effort |
| --- | --- | --- |
| Search, logs, summaries | Haiku | low |
| Edits and tests from a clear plan | Sonnet | medium |
| Debugging, refactors, reviews | Opus | medium |
| Must be right the first time | Fable | medium |

- Security and money never go below Opus.
- When a cheaper model misses, the task climbs one tier at a time.
- A reviewer that never saw the work checks anything you ship.
- A hook blocks any helper started without a model, so nothing slips through on the expensive default.

**Do you need it?** If you rarely use subagents, set `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` instead. The plugin pays off when you run many subagents on an Opus or Fable session.

<details>
<summary><b>The savings math</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/prices-dark.svg">
  <img src="assets/prices.svg" alt="Price per million tokens, input/output: Fable 5.2 $8/$40, Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50 (40x cheaper than Opus)." width="600">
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

Each test sends Claude a real request 3 times with the plugin and 3 times without, then checks which model actually ran (`modelUsage`), not the one Claude named. Opus 5.5 session, Claude Code 2.1.347, about $10 a run:

```bash
claude plugin eval . --model opus -j 6   # then: python3 evals/chart.py
python3 -m unittest discover hooks        # hook unit tests
```

The tests check routing, not cost. Each is one tiny request, so the skill's overhead outweighs the saving, and some route up on purpose: $2.05 a round with the plugin, $1.41 without.

</details>

<details>
<summary><b>Model aliases and providers</b></summary>

Routing uses aliases (`haiku`, `sonnet`, `opus`, `fable`), which follow the newest model on the Anthropic API. Elsewhere `haiku` is still Haiku 4.5, and `sonnet` is older on Bedrock and Claude Platform on AWS. Prices checked 15 Dec 2026; re-check tiers on your own tasks after a model release. Full rules: [SKILL.md](skills/efficient-claude/SKILL.md). Sources: [rationale.md](skills/efficient-claude/references/rationale.md).

</details>

If it saves you tokens, a star helps others find it. [![skills.sh](https://skills.sh/b/thevrus/efficient-claude)](https://skills.sh/thevrus/efficient-claude) · MIT
