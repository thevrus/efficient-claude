# Claude Code mechanics and session hygiene

Reference detail behind the core rules in SKILL.md: versions, settings, env
vars and per-provider differences. Load it when configuring Claude Code,
debugging why a dispatch ran on the wrong model, or chasing a cache miss.
Checked 23 December 2026 against Claude Code v2.1.354.

## Claude Code mechanics

- Always pass `model` and `effort` when dispatching; the Agent tool takes a
  per-call `effort` from v2.1.292 (it overrides frontmatter, persists across
  resumes, and loses only to `CLAUDE_CODE_EFFORT_LEVEL`). Model resolution
  order (v2.1.251+):
  per-invocation `model` > agent frontmatter `model` >
  `CLAUDE_CODE_SUBAGENT_MODEL` env > session model. Before v2.1.251 the env var
  came first and overrode everything.
- An omitted `model` inherits the session model, and `default` is Opus 5.6 from
  v2.1.354 on every plan except Enterprise (Opus 5.5 until an admin allows 5.6), on the
  API, and on Claude Platform on AWS, Bedrock and Google Cloud (both
  Google's Agent Platform, formerly Vertex AI, and Anthropic-managed Claude
  Models on Google Cloud). Microsoft Foundry defaults to Sonnet
  5.6. "Inherit" is never the cheap option.
  A subagent launched with no model keeps the model it started on when
  resumed, even after `/model` (v2.1.327).
- Aliases: `haiku`, `sonnet`, `opus` (Opus 5.6 from v2.1.354, Opus 5.5 before),
  `fable` (Fable 5.2 from v2.1.321), `best` (the same model as `opus` from
  v2.1.321; Fable before that), `opusplan`, `default`. A per-call `model` on
  the Agent tool takes an alias, not a full ID or `inherit`. Pin full IDs such as `claude-opus-5-6` only when reproducibility
  matters. Run `claude update` if `opus` still resolves to Opus 5.5.
- Aliases resolve per provider. From v2.1.354 `opus` is Opus 5.6 and `sonnet`
  Sonnet 5.6 on Claude Platform on AWS, Bedrock, Google Cloud and Foundry.
  Some Bedrock regions keep an older version, and the docs table and the
  changelog disagree on Mantle. A Claude apps gateway sets its own. `haiku` is Haiku 4.5
  on all of them; `/model` lists Haiku 5.5 on Bedrock, Vertex and Foundry
  from v2.1.339, but the alias does not move to it. Scan is weaker off the Anthropic API;
  check before trusting it.
- Opus 5.6 needs 30-day data retention unless the organization has confirmed
  zero data retention. To stay on 5.5, set `ANTHROPIC_DEFAULT_OPUS_MODEL`.
- Effort values: `low`, `medium`, `high`, `xhigh`, `max` on Fable 5.2/5.1/5, Opus
  5.6/5.5/5/4.8/4.7, Sonnet 5.6/5.5/5, Haiku 5.5. Opus 4.6 and Sonnet 4.6 take only
  low, medium, high, max; an unsupported level falls back to the highest
  supported one below it. Levels are calibrated per model, so `medium` on
  Opus 5.6 is not `medium` on Sonnet 5.6 or on Opus 5.5. Effort in agent frontmatter
  overrides the session `/effort` while that agent runs, but not
  `CLAUDE_CODE_EFFORT_LEVEL`. A top-level `effortLevel` in user settings is
  ignored for Opus 5.5+, Sonnet 5.5+, Haiku 5.5, Fable 5.2 and newer; set
  per-model levels under `modelSettings`. `max` is not accepted in either
  key. `CLAUDE_CODE_SUBAGENT_EFFORT` (v2.1.315+) sets a default effort for
  subagents and workflow agents that carry none; it does not apply to forks,
  forked skills or teammates.
- Thinking is always on for Opus 5.5+, Sonnet 5.5+, Haiku 5.5 and the Fable
  models; effort is the only dial. Haiku 4.5 (still the `haiku` target on
  Bedrock, Vertex and Foundry) has no effort dial; do not set `effort` on a
  Haiku agent there, and drop `effort: low` from the bundled `scan` and
  `Explore` agents on those providers.
- Built-in `Explore` runs on the session model. Only when the session is on
  Fable, and only on a subscription, Console account or `ANTHROPIC_BASE_URL`
  gateway, does it drop to the `opus` alias; on Bedrock, Vertex, Foundry,
  Claude Platform on AWS and a Claude apps gateway it stays on Fable. A user
  or project agent named `Explore` replaces it and keeps its own `model`;
  define one with `model: haiku`, `effort: low`. A plugin agent cannot:
  plugin agents sit lowest in precedence and are namespaced, so the bundled
  one is `model-router:Explore` and the built-in stays. The plugin's
  PreToolUse hook covers this by rewriting bare `Explore` calls to
  `model: haiku` and bare `Plan` calls to `model: opus` (`updatedInput`). The hook leaves alone any agent
  whose definition pins a `model` (this plugin, project or user scope), other
  plugins' agents (it does not read their definitions, so an unpinned one
  still inherits the session model) and built-ins that run on their own model
  (`claude-code-guide`, `statusline-setup`, `web-fetch`). It fills the rest: `opus` when the prompt matches its risk words, else `sonnet`. Setting
  `CLAUDE_CODE_SUBAGENT_MODEL` alone does not move the built-in Explore or
  Plan agents; either define the override agent, or also set
  `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (which flattens every tier).
- Workflow agents inherit the session model unless told otherwise. Set
  `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL=sonnet` (v2.1.296+), or plan on Fable,
  then `/model sonnet` before launching the build. Start a dynamic workflow on
  a scoped task; they fan out fast.
- Safety nets: `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` catches subagents with no
  model set. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+) pins every subagent to
  it regardless of frontmatter or invocation; use only for a cost-locked session,
  since it also flattens the tiers above.
- Nesting is on by default: a subagent can spawn its own, up to three layers
  below the main conversation, and a nested subagent runs on its spawner's
  model. The one-level rule in SKILL.md is not enforced unless you set
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`, or leave `Agent` out of an
  agent's `tools`.
- Agent frontmatter also takes `maxTurns` (hard cap per dispatch, output comes
  back marked partial and can be resumed), `isolation: worktree` (parallel
  edits without collisions), `skills` (preload so the agent does not spend
  turns discovering them), and `tools` (read-only sets for Scan tier).
- A fork (`context: fork` skill, or a forked subagent) reuses the parent's
  prompt cache; a fresh subagent pays for its context again. For a task that
  needs the same context the parent already has, fork. Forks are on by
  default from v2.1.302, and in the interactive terminal from v2.1.232
  (`CLAUDE_CODE_FORK_SUBAGENT=0` turns them off). A fork cannot spawn
  further forks.
- Subagents get a five-minute cache even on a subscription. A Build agent
  that waits on tests or long tool calls re-writes its cache every gap; set
  `subagentPromptCacheTtl: "1h"` (or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`)
  when its turns are routinely more than five minutes apart.
- A skill with `model:` in its frontmatter that differs from the session model
  is a model switch for that turn and drops the cache. Put the model on a
  forked agent instead. From v2.1.330 such a skill (not a `context: fork`
  one) no longer moves subagents, forks or compaction off the session's
  model.
- `/advisor fable|opus|sonnet` pairs the session model with a stronger one
  that Claude consults at key moments. It gets Fable judgment on an Opus
  session without a model switch and its cache reset. A Fable advisor bills
  usage credits on plans where Fable does. Experimental; Anthropic API,
  Claude Platform on AWS and Claude Models on Google Cloud only.
- Safety classifiers can re-run a flagged Fable or Opus 5.5+ request
  (cybersecurity, biology) on a fallback model. That is a model switch and a
  cache reset; expect it on security work.
- Scheduled routines: monitors and digests are Scan; drafting a message for
  the user is Build; anything touching money, and research with judgment, is
  Reason.
- Browser work on a known flow is Build. Interpreting a page never seen before
  is Reason.
- Keep installed skills few and CLAUDE.md under 200 lines. Both are resent on
  every turn of every session.

## Session hygiene

- Pick `/model` once at session start; a model switch reads the whole
  conversation uncached, and Fable 5.2's thinking blocks are readable only by
  Fable 5.2 and Mythos 5.2, so leaving Fable drops its reasoning. Fable 5.2 on the API defaults to `high`. For long unattended Fable runs
  (about +30% output tokens) brief: "do not stop while owed work remains; work
  through ordinary errors and timeouts, stop only at a deliberate blocker or a
  risky action". Effort can move
  mid-session on Opus 5.5+, Fable 5.1 and later (v2.1.260+), Sonnet 5.5+ and
  Haiku 5.5 without a cache miss (API key or subscription; on Bedrock,
  Google Cloud and a Claude apps gateway only from v2.1.347; not in HIPAA
  orgs). On every
  other model an effort change is a cache miss.
- The cache lives one hour on a subscription, five minutes on an API key or
  once usage credits kick in; pin it with `promptCacheTtl` or
  `CLAUDE_CODE_PROMPT_CACHE_TTL` (`5m` or `1h`). A six-minute break on the API
  turns the next cache read into a full cache write.
- Idle compaction (setting from v2.1.290; terminal, VS Code chat panel and
  the desktop Code tab) compacts a 200K+ token session after about an hour
  idle, just before the hour-long cache expires, so
  resuming pays for the summary, not the whole history. Leave it on; tune the
  threshold with `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS`. On the API's
  five-minute cache it fires too late, so compact by hand before a break
  there.
- `/clear` between unrelated tasks; it is free. `/compact` costs about one
  request (roughly $0.25 at 150K context on Opus 5.6) and pays back in about
  ten turns, so never compact right before finishing. `/rewind` truncates to an
  already-cached prefix. Auto-compact now defaults to about 400K tokens on
  most 1M-context models (v2.1.334, rolling out); `/autocompact 1M` opts out.
- Usage limits: session and weekly limits are shared across models. "You've
  hit your Opus limit" is family-specific; switch to Sonnet or Haiku with
  `/model` and keep working (the switch itself is a cache miss).
- Fast mode (`/fast`) runs on Fable 5.2, Opus 5.5 and Opus 5 (Opus 4.8 was
  removed on 30 November 2026), up to 2.5x faster at $16/$80 per MTok on
  Fable 5.2 and $8/$40 on Opus 5.5, billed to usage credits on a
  subscription and per token on Console; not offered on Bedrock, Foundry or
  Claude Platform on AWS, and on Vertex for Fable 5.2 only, with conditions.
  Opus 5.6 has it only on Google Cloud; on the
  Anthropic API `/fast` uses Opus 5.5. It keeps a separate cache from standard speed. Skip it unless latency
  matters more than money.
- Agent teams run each teammate as a separate Claude instance with its own
  context, roughly 7x the tokens of a normal session when teammates run in
  plan mode. Prefer one level of subagents.
- Context bands (measured against the auto-compact window, as `/context`
  shows it): under 70% full, carry on. 70-80%, finish what is open and
  prefer batched dispatches over new inline reads. Over 80%, start nothing
  new: commit verified work, write the handoff, then `/compact` with a note on
  what to keep.
- After a model release, run `/doctor prompt-audit` on CLAUDE.md, skills and agents. Instructions written for an
  older model make the new one write more and repeat tool calls; Anthropic's
  own migration example cut cost 18% by moving to Opus 5.5 at low and a
  further 9% by removing stale rituals.
