# Model and effort routing — host-aware recommendations

Verified on **2026-12-11** against the vendor documents linked below. This is
an **advisory execution policy**, not an automatic provider switch, entitlement
grant, cost authorization or new Orchestrator. Follow `AGENTS.md` and the
accepted task spec first. A recommendation must not alter a user's saved model
or reasoning-effort preference without an actual host-supported selection.

## Selection algorithm

1. Identify the **actual host and surface** (Claude Code terminal, Codex CLI,
   Antigravity App/CLI/IDE, or another chat integration). Do not apply commands
   from one host to another.
2. Inspect available models with `/model` and actual config/limits with the
   host's `/status` or `/usage`. Account access, provider and active CLI version
   override this snapshot; never invent a model ID or silently substitute one.
3. Classify the work by **verification risk and scope**, not input length alone.
   Start at `medium` for ordinary engineering. Increase to `high` for multi-file
   dependency reasoning, security, subtle defects or architectural tradeoffs;
   reserve `xhigh`/`max` for demonstrably difficult, supported work.
4. Keep simple execution on a responsive model. For expensive reasoning,
   separate planning, implementation, and **independent** challenge; use a
   cheaper executor where the host supports an explicit planner/executor pair.
5. At every model change, retain the same accepted spec, task ledger, evidence
   and gate contract. A higher tier improves capacity, not independent proof.
   A blocked real host worker is a blocker, not permission to write fake PASS.

## Recommended profiles (if available)

| Task class / example | Claude Code | Codex CLI | Antigravity | Required verification |
| --- | --- | --- | --- | --- |
| **Quick:** explain a function, find docs, small formatting change | `haiku`, `low` | **GPT-6.2 Sol**, `low` | **Gemini 4 Hydrogen**, `low` | Verify facts; run the affected quick check if modifying code. |
| **Standard:** isolated feature, CRUD, normal tests | `sonnet`, `medium` | **GPT-6.2 Sol**, `medium` | **Gemini 4 Hydrogen**, `medium` | Unit tests + affected integration tests + diff review. |
| **Multi-file:** refactor, CI integration, broad codebase navigation | `opus`, `high` for design; `sonnet`, `medium` for bounded edits | **GPT-6.2 Astra**, `high` for design; **Sol**, `medium` for edits | **Orchestrator** where eligible: **Neon** planner (`high`) + **Hydrogen** executor (`medium`); otherwise **Neon**, `high`, if available | Regression, contracts, independent review and source-revision evidence. |
| **High-risk:** security boundary, authorization, concurrency, algorithm correctness | `opus`, `high`; `xhigh` only if supported and justified | **GPT-6.2 Astra**, `high`; `xhigh` only if supported and justified | **Neon**, `high`/`Extra` if eligible, or **Carbon** `high`; Orchestrator when useful | Negative controls, adversarial tests, distinct checker, Gate 4 / Gate 7. |
| **Long goal:** task-wide implementation with checkpoints | `opus`, `high` at planning; `sonnet`, `medium` for scoped execution | **Astra**, `high` for complex planning; **Sol**, `medium` for execution | **Orchestrator** (planner + executor), if available; otherwise **Hydrogen**, `medium` with explicit escalation | File-backed status and receipts; `/goal` does not guarantee survival after host stop. |
| **Independent QA / review:** challenge an existing implementation | `opus`, `high` (or a distinct capable reviewer host) | **Astra**, `high` | **Neon** or **Orchestrator**, `high` where adjustable | Reviewer must be distinct and actually run; don't assign a model a fictitious reviewer identity. |

These are *starting configurations*, not benchmark rankings, available model
guarantees, or claims that the most expensive model always produces better
engineering. For a precise task with robust tests, a medium model plus strong
validation often beats an unverified high-effort answer. On a limited plan,
use the strongest available model that satisfies the acceptance checks rather
than bypassing them. Do not automatically pay for a higher tier, API, or
increased credits.

## How to set the profile on each host

### Claude Code

```text
/model sonnet
/effort medium

# Switch to deeper reasoning when the actual task requires it:
/model opus
/effort high

# Inspect current effective effort:
/effort status
```

Use model aliases (`haiku`, `sonnet`, `opus`) rather than pinning a specific
version without necessity. As of this review, Anthropic's direct-API aliases
resolve to Haiku 5.5, Sonnet 5.5 and Opus 5.5; a managed provider, policy or
older CLI may resolve differently. Claude also provides `opusplan` for an
Opus planning phase followed by Sonnet execution. The supported level set is
model dependent (`low`, `medium`, `high`, optional `xhigh`/`max`). Avoid
persisting `max` as a universal default.

### Codex CLI

```text
/model
# Pick an actually listed GPT-6.2 Sol or Astra model, then:
/model --reasoning=medium
/status

# Only for the hardest justified reasoning:
/model --reasoning=high
```

Codex uses `/model --reasoning=<level>` in the CLI rather than a native
`/effort` command. For user/project defaults, the supported `model` and
`model_reasoning_effort` configuration keys live in `config.toml`; project
config under `.codex/config.toml` is read only for trusted projects. Do not
commit an opinionated default model that overrides a teammate's choice. Use
the exact model slug displayed by `/model` when setting configuration.

### Antigravity

```text
/model
# Choose Gemini 4 Hydrogen / Neon / Orchestrator where available.

# Antigravity CLI only:
/effort medium
/effort high
```

For the **App and IDE**, adjust thinking in the model selector. Most eligible
models expose `Low`, `Medium` and `High`; Gemini 4 Neon and Hydrogen can offer
`Extra` (`xhigh`) in supported configurations. The **Orchestrator** selector
pairs planner and executor models and may have a **fixed** effort in CLI,
where `/effort` cannot change it. Google documents Gemini 4 Hydrogen as the
default on Free / Plus and ordinary Pro trials, with Neon and advanced
Orchestrator choices tied to eligible paid plans; do not infer the owner's
Google AI plan from this repository.

## Escalation triggers and fallback

- Escalate from `medium` to `high` after a specific failed reasoning-heavy
  attempt, conflicting requirements, complex dependency graph, or verified
  security/algorithm ambiguity. Record the reason and affected test cases.
- Use `xhigh` only when the actual model supports it and the narrower,
  evidence-backed path is insufficient. Do not escalate because a network
  request or CLI binary is unavailable: those are **host** problems.
- Prefer a **separate** high-capability reviewer rather than reusing the
  implementer's self-assessment when independent Gate review is required.
- A failed model-switch request is a capability gap. Inspect `/model`, keep
  existing authorizations and task state, choose the next eligible supported
  tier or record BLOCKED if the acceptance contract requires the unavailable
  capability. Never silently fall back to a weaker independent-checker claim.
- Use Graphify to narrow source scope before increasing context, and compact
  only after persisting task state. Read `workflow/EXECUTION-LOOP.md` for
  resumability and `docs/AGENT-CLI-COMMANDS.md` for per-host syntax.

## Sources

- [Claude Code commands](https://code.claude.com/docs/en/commands) and [model configuration](https://code.claude.com/docs/en/model-config)
- [Codex CLI commands and model/effort controls](https://developers.openai.com/codex/cli/slash-commands) and [configuration](https://developers.openai.com/codex/config-basic)
- [Antigravity model selector and availability](https://antigravity.google/docs/models/), [CLI effort](https://antigravity.google/docs/cli/commands/effort/), and [command overview](https://antigravity.google/docs/slash-commands/)

This policy is dated and must be rechecked when vendors or installed CLIs
change. Source pages, not a file's stale model table, are authoritative.
