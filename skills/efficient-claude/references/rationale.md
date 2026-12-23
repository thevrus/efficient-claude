# Why the routing table looks like this

Last checked: 23 December 2026 (Claude Code v2.1.354). Opus 5.6 and Sonnet 5.6
(21 December) have their own section near the end; the notes naming 5.5 were
written before them, and the 5.6 prices are the same. Three kinds of evidence are
mixed here and labeled so you know which to trust after the next release.

## Documented by Anthropic

Quotes below naming Fable 5.1 are verbatim from before 5.2 shipped; the
model guide now says the same sentence with "Fable 5.2".

- Pricing per MTok (input / output / cache read): Fable 5.2 $8 / $40 / $0.20
  (fast mode $16 / $80); Fable 5.1 $10 / $50 / $0.25;
  Opus 5.5 $4 / $20 / $0.20; Opus 5 $5 / $25 / $0.50 (legacy); Sonnet 5.5 $2 /
  $10 / $0.10 (cache read halved from $0.20 on 7 October 2026); Haiku 5.5 $0.10 /
  $0.50 / $0.01 up to 100K context, $0.50 / $2.50 / $0.05 above; Sonnet 5
  $2 / $10 / $0.20; Haiku 4.5 $1 / $5 / $0.10. Cache reads are 2.5% of input
  on Fable 5.1 and 5.2, 5% on Opus 5.5 and Sonnet 5.5, 10% on the older models. Agent
  sessions are mostly cache reads, so a cached token on Sonnet 5.5 costs half
  what it does on Opus 5.5. Batch is 50% off. Haiku 5.5's 100K tier counts
  cache reads and writes toward prompt length; it is the only current model
  without flat 1M-context pricing.
  https://platform.claude.com/docs/en/about-claude/pricing
- Opus 5.5, Sonnet 5.5, Haiku 5.5 and (in Claude Code) Fable 5.2 default to
  `medium` effort in Claude Code; Opus 4.7 to `xhigh`; the rest to `high`.
  On the API Fable 5.2 and Sonnet 5.5 default to `high`, Opus 5.5 and Haiku
  5.5 to `medium`. Anthropic's model guide: "start
  with Claude Opus 5.5 for most workloads. Use Claude Fable 5.1 for demanding
  reasoning and long-horizon agentic work, or when your evals on Claude Opus
  5.5 at higher effort still fall short."
  https://platform.claude.com/docs/en/about-claude/models/overview
- Claude Code effort ladder as Anthropic states it: medium for well-scoped
  daily work, high when medium stalls, low for mechanical edits; "if high
  hits the same problem twice, switch to Fable 5.1." Three models a day: a
  small one for lookups, Opus 5.5 for supervised work, Fable for the hardest.
  Keep code edits on Opus 5.5; send search and log reading down to Sonnet or
  Haiku. Effort math: high adds ~20K thinking tokens, about $0.40 on Opus
  5.5, roughly one ten-turn retry loop at 100K context.
  https://claude.com/blog/what-a-task-costs-on-opus-5-5
- Anthropic's escalation heuristic ("did it not know enough, or not try hard
  enough") and its advice to check context and tools before turning either
  dial. https://claude.com/blog/claude-model-and-effort-level-in-claude-code
- `default` is Opus 5.5 on Pro, Max, Team, Enterprise, the API, Claude
  Platform on AWS, Bedrock and both Google Cloud providers from v2.1.280 (Pro
  and Team Standard were Sonnet 5 before).
  `opus` resolves to Opus 5.5 from v2.1.280. Effort levels per model and the
  per-model saved-effort rule. No Fable model is the default anywhere.
  https://code.claude.com/docs/en/model-config
- Effort changes keep the cache on Opus 5.5 and Fable 5.1 with an API key or
  subscription (v2.1.260+ for Fable), and on Sonnet 5.5 and Haiku 5.5; a
  model switch never does. Forks reuse
  the parent's cache; fresh subagents do not. Cache lifetime is one hour on a
  subscription, five minutes on the API or on usage credits, and five minutes
  for subagents even on a subscription unless `subagentPromptCacheTtl` is set.
  Both are settable (`promptCacheTtl`, v2.1.242+). Idle compaction compacts a
  200K+ token session idle about an hour (the v2.1.299 changelog entry said 54 minutes; the caching
  page says the setting needs v2.1.290+).
  https://code.claude.com/docs/en/prompt-caching
- Claude Code v2.1.281-2.1.302: Sonnet 5.5 (2.1.284), per-call Agent `effort`
  (2.1.292), Haiku 5.5 (2.1.293), `autoCompactWindow` frontmatter and
  `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` (2.1.296), idle compaction (2.1.299),
  `fable`/`best` falling back once to the previous Fable (2.1.301), forks on by
  default outside the terminal (2.1.302).
  https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md
- Fable on plans: up to 50% of the weekly limit on Max, Ultra (per a
  summarised read of the page, not a verbatim quote), Team Premium and
  Enterprise premium seats, drawn from the same limit. Not included on Pro,
  Team Standard or Enterprise standard seats; usage credits only. The Fable 5
  promotion for those plans ended 19 July 2026 and never covered Fable 5.1
  or 5.2.
  https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan
- "You've hit your Opus limit" is a family-specific limit; session and weekly
  limits are shared across models. https://code.claude.com/docs/en/errors
- Subagent model resolution order, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`
  (v2.1.257+), Explore running on the session model (dropped to `opus` only
  under a Fable session on subscription/Console), frontmatter `effort` overriding
  session effort, `maxTurns` partial output.
  https://code.claude.com/docs/en/sub-agents
- Fast mode: Fable 5.2 at $16 / $80, Opus 5.5 at $8 / $40, Opus 5 at $10 /
  $50, up to 2.5x faster, usage credits only on a subscription. Opus 4.8
  fast mode was removed 30 November 2026.
  https://code.claude.com/docs/en/fast-mode
- Cost guide: Sonnet handles most coding tasks; `model: haiku` for simple
  subagents; agent teams cost roughly 7x a standard session when teammates
  run in plan mode; CLAUDE.md under 200 lines.
  https://code.claude.com/docs/en/costs
- Claude Code v2.1.323-2.1.337: resumed subagents keep their starting model
  (2.1.327); skills with `model:` leave subagents, forks and compaction on
  the session model (2.1.330); `sonnet` is Sonnet 5.5 on Vertex and Foundry,
  Foundry `opus` and default move to 5.5 (2.1.332); auto-compact near 400K
  on 1M models (2.1.334); `/claude-api harness-audit` (2.1.335). `best` has
  resolved to `opus` since 2.1.321. Subagents nest three layers deep by
  default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`), and
  `CLAUDE_CODE_SUBAGENT_EFFORT` (2.1.315+) sets their default effort.
  https://code.claude.com/docs/en/sub-agents
  https://code.claude.com/docs/en/model-config
- Claude Code v2.1.338-2.1.347: Claude is "less likely to pick a costlier
  model than your session's without being asked" (2.1.339), so unpinned
  subagents drift up less, but they still inherit the session model;
  `/model` lists Haiku 5.5 on Bedrock, Vertex and Foundry while the `haiku`
  alias stays Haiku 4.5 there (2.1.339); tool, permission and Stop hooks
  receive `model` and `context_window.context_window_size` (2.1.345);
  changing effort keeps the prompt cache on Bedrock, Google Cloud and the
  Claude apps gateway with newer models (2.1.347). Google Cloud has two
  Claude providers: Agent Platform (formerly Vertex AI) and Anthropic-managed
  Claude Models on Google Cloud (per the docs, not a changelog entry). No
  model or price change since 4 December.
  https://code.claude.com/docs/en/google-vertex-ai
  https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md

## Anthropic launch-day benchmarks (vendor-run, re-verify)

- "Performs at the level of Claude Fable 5.1 on most work and costs 40% less
  to run than Opus 5." CursorBench 4.0: Opus 5.5 at medium 52.5% vs Fable 5.1
  at max 51.8% vs Opus 5 at max 46.6%. HAProxy C-to-Rust rewrite: Opus 5.5
  finished in 9.5 hours vs 12 for Fable 5.1 at 51% less cost. Output more
  than 30% faster than Opus 5. https://www.anthropic.com/news/claude-opus-5-5
- Customer quotes in the same post: Opus 5.5 at lowest effort beat Opus 5 at
  high on Deloitte code review (72% vs 56% of known bugs) and on Rogo's
  finance bench with ~60% fewer output tokens; Optiver saw Opus 5 quality in
  about half the turns and tokens.
- Migration example: Opus 4.8 default effort to Opus 5.5 at low cut a
  44-ticket support benchmark 18%; `/claude-api prompt-audit` (now `/doctor
  prompt-audit`, alias `/checkup`) cut a further 9%.
  https://claude.com/blog/what-a-task-costs-on-opus-5-5
- Sonnet 5.5: "over 30% faster, up to 30% cheaper" than Sonnet 5, about 30%
  more tasks done in Claude Code. Haiku 5.5: about 75% cheaper than Haiku 4.5
  (Anthropic's blended figure; list input price is 10x lower).
  https://www.anthropic.com/news (28 September, 7 October 2026)

## Claude Code team on X (official accounts, 20 Sept - 19 Oct 2026)

- Boris Cherny: medium for most work, low for speed, xhigh for more thinking.
  https://x.com/bcherny/status/2102541628154286553
- Thariq: low when staying in the loop; max only for zero-input runs or
  security hunting, where burning tokens is the point.
  https://x.com/trq212/status/2103577115010687067
- Lydia Hallie: per-subagent effort; a subagent whose cache expires re-caches
  only its own small context. Haiku 5.5 under Opus or Sonnet for summaries
  and queries, kept under 100K tokens.
  https://x.com/lydiahallie/status/2107625236430798909
- Usage spikes are "most often a runaway loop or really inefficient skill";
  `/usage` shows which. https://x.com/bcherny/status/2106864506894970959
- Workflow build agents inherit the session model: plan on Fable, then `/model
  sonnet` before the workflow.
  https://x.com/adocomplete/status/2111265014829224106

## Third-party and practitioner reports (re-verify)

- Sonnet 5.5 at xhigh matched Opus 5.5 at xhigh on 105 seeded bugs (36
  found each) for $19.85 vs $34.98. One run, one author.
  https://x.com/PawelHuryn/status/2108090906381328482
- One user measured 14% of a five-hour window spent resuming a long Opus 5.5
  medium session; idle compaction targets exactly this. n=1.
  https://x.com/Im_IrushiK/status/2110733197462151650

Pre-Opus 5.5:

- Effort moves cost more than model choice: Fable 5.1 spans roughly 11x output
  tokens from low to max, Opus 5 about 8x, while model price gaps are 2.5-5x.
- Snorkel matched runs: Fable 5.1 used 58% fewer output tokens and 36% less
  wall-clock than Opus 5. Superseded for routing purposes by Opus 5.5.
- Several independent practitioners report Sonnet at medium matching or
  beating Opus 5 on "execute this plan" work. One production fleet pins 17 of
  18 subagents to `effort: medium`. Not yet re-measured against Opus 5.5.
- Most "Fable burned my limits" reports trace to running high or max by
  default; several users drained a 5-hour Max window in under an hour.
- One user went from roughly 250 installed skills to under 25 and reported
  measurably better agent behavior and more headroom on limits.

## Why Reason moved from Fable low to Opus 5.5 medium

(History. Since 2.0 Fable runs only on request or after two Opus misses.)

Fable 5.1 at low was the Reason tier because its cache reads ($0.25) were
close to Sonnet's and it out-scored Opus 5. Opus 5.5 now matches Fable 5.1 on
the vendor's own coding benchmarks at $20 output instead of $50 and $0.20
cache reads, is included in every paid plan instead of capped at 50% or
billed to credits, and defaults to medium. Fable keeps the Frontier row for
the cases Anthropic itself names: unsupervised long runs, no pattern in the
codebase, many coordinated subagents, or Opus at high failing twice.

## Why unsupervised runs with a verifier moved to Opus

(History. Since 2.0 unverified long runs start on Opus at high too.)

The HAProxy rewrite above is a long unsupervised run against an existing
test suite, and Opus 5.5 at medium beat Fable 5.1 on time and cost.
Anthropic's model guide still names "long-horizon agentic work" for Fable,
so the override keeps Fable for long runs with nothing to fail loudly, and
promotes a verified run only after it stalls.

## How to re-rank

Keep 5-10 tasks you know the right answer to, one per tier. When a model
ships, run each at the tier the table prescribes and one tier below. Move the
tier boundary only when the cheaper run fails the same way twice. Sonnet 5.6
and Haiku 5.5 have shipped and are not yet re-ranked here; Sonnet 5.6 at
high for read-only review is the first candidate to test.

## Fable 5.2 (9 November 2026), documented, not yet re-ranked

- Default effort `high`; Anthropic says start there, and that low/medium make
  it more likely to end long multistep turns early (a "finish the work" prompt
  halved unfinished sessions at about +30% output tokens). Low suits
  well-specified tasks and fast subagents. "Answer directly" lines no longer
  stop it thinking at medium and above. Subagents can be a large share of a
  session's cost, so check the model they run on.
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
- API server-side fallback targets for 5.2 are Opus 4.8 and Opus 5 (Claude
  Code's `fable`/`best` fallback is a separate mechanism). Thinking-block
  binding is in mechanics.md.
- No Fable 5.2 vs Opus 5.5 benchmark found; the Reason-tier decision above
  still rests on Fable 5.1 numbers. Re-test one task per tier before moving it.
- Seen in other routers (READMEs only, unverified): hooks cannot see forks;
  a stale "inherit" rule let Fable subagents reach 73% of subagent spend.
- Addy Osmani, claude.dev, 9 Nov 2026: start on Opus 5.5 medium; Fable 5.2 at
  medium then high for major refactors, architecture and leading many
  subagents. Run low and re-run only failures at high: on a SWE-bench Pro
  subset about 97% pass at ~$0.17/task vs 95.3% at ~$0.29 with all at high
  (needs automatic checks). Vendor-adjacent, one subset.
  https://claude.dev/blog/which-claude-model-should-you-build-with/

## Opus 5.6 and Sonnet 5.6 (21 December 2026), both suites rerun

- Same prices as 5.5: Opus $4 / $20 / $0.20, Sonnet $2 / $10 / $0.10. Default
  effort `medium` for both; Anthropic says to re-test levels, since a level is
  not the same amount of thinking as on 5.5.
  https://platform.claude.com/docs/en/about-claude/pricing
- Vendor-run: Opus 5.6 beats Fable 5.2 on FrontierCode 2.0 (57.6% vs 50.2%,
  Opus 5.5 47.3%), Terminal-Bench 4.1 (73.0 / 68.0 / 69.2) and the AA
  Intelligence Index (65 / 62 / 55). Cost per task "similar or lower" than 5.5
  at default effort. Sonnet 5.6 costs about 10% more than 5.5 in Claude Code.
  https://www.anthropic.com/news/claude-opus-5-6
- Independent cost results conflict: 1.1-2.9x more per job in one five-job
  test, 44% less in another (search summaries, pages not read in full).
  https://contextbolt.com/blog/opus-5-6-vs-opus-5-5/
  https://computingforgeeks.com/claude-opus-5-6-sonnet-5-6-released-features-benchmarks/
- Our rerun, 3 runs a case: routing 30/30 with the plugin, 7/30 without.
  Quality 23/24 with, 24/24 without, cost -18% ($5.46 vs $6.64); about three
  quarters of that is one log task.
- Effect on the table: none. It strengthens Opus as the default for security
  and money, with Fable on request. Not tested: one tier below on each row.

## X, 10 November - 4 December 2026 (individual posts, re-verify)

- No new model or effort guidance from Claude Code staff in this window.
- Fable as orchestrator over Opus or Sonnet subagents is a common setup;
  one post warns subagents "copy Fable" unless their model is set.
  https://x.com/lennox_saint/status/2128256809458635250
- The top complaint is the weekly Fable limit gone in under two days,
  mostly from running Fable as the main model on file reads. One user at
  max effort reported 11.4M tokens and 5% of a weekly limit on one simple
  task. https://x.com/shownotover/status/2128510776277340450
- Medium effort is the consensus; one user reports Fable 5.2 at medium
  answering in a quarter to a third the length of Opus 5.5 at high.
  https://x.com/deweytn/status/2128899427301576904
- Nothing here moves a tier boundary.
