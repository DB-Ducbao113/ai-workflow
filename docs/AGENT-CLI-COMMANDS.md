# Native agent commands — Claude Code, Codex, Antigravity

Verified against official vendor documentation on **2026-12-11**. This is a
**command reference**, not another Orchestrator, new slash-command registry, or
an installation script. Commands are typed in the **respective agent's prompt**,
not in a system shell unless explicitly shown as `claude`, `codex`, or `agy`.
The `/` popup and installed version are the final authority for the commands
actually available to a user. Some commands depend on plan, build and surface.

## Key distinction: `/goal` is native in all three

| Host | Start a goal | Inspect / change / stop | Actual meaning |
| --- | --- | --- | --- |
| Claude Code | `/goal Finish the scoped change with passing required tests` | `/goal` inspects; `/goal clear` stops | Tracks a completion condition across turns, subject to host limits and permissions. |
| Codex CLI | `/goal Finish the scoped change with passing required tests` | `/goal` inspects; `/goal edit`, `/goal pause`, `/goal resume`, `/goal clear` | Attaches the goal to the current chat; the CLI documents a 4,000-character objective limit. |
| Antigravity App / CLI / IDE | `/goal Finish the scoped change with passing required tests` | Tell the agent to cancel the current goal; a new `/goal` replaces it | Goal mode intercepts premature stops and asks the agent to verify the deliverables; it does not bypass permissions. |

**Never register a custom skill or workflow called `goal`** in these hosts: it
would collide with the vendor's built-in command. A goal does not create a
durable service, authorize a release or make a failed review PASS. On
interruption, save `STATUS.md`, the loop ledger and the actual resume action;
run `scripts/execution-loop.py TASK assert-complete` before calling the OS task
complete. `CHECKPOINT` and `BLOCKED` remain unfinished even if an agent's turn
ends. Follow `workflow/EXECUTION-LOOP.md` and `workflow/WORKER-GUARDS.md`.

### A safe, testable goal

```text
/goal In the authorized task folder, complete REQ-01 through REQ-04 without
changing unrelated modules. Implement the solution, run the scoped unit and
integration tests plus the affected regression suite, and record command
outputs in the task-owned QA scope. Confirm each acceptance criterion with a
file and test receipt. Respect independent review, Gate prerequisites and
publication permissions. If a required checker or host is unavailable,
persist an explicit BLOCKED checkpoint and next action; never report COMPLETE.
```

For a long objective, put the detail in a scoped spec and reference its path
from the goal; avoid a vague objective such as `fix everything`. The
`templates/AGENT-GOAL.template.md` provides a reusable completion contract.

## Native slash-command matrix

**Legend:** `native` means a vendor-documented built-in; `surface` restricts
where it works; `—` means **no documented equivalent under this exact name**,
not proof the product lacks the capability. Examples assume an interactive
agent session. Run `/<prefix>` or `/help` to check the installed command menu.

| Intent | Claude Code | Codex CLI | Antigravity | When / caveat |
| --- | --- | --- | --- | --- |
| Persistent completion condition | `/goal <condition>` | `/goal <objective>` | `/goal <objective>` | Explicit, evidence-checkable success and scope; no approval bypass. |
| Plan before editing | `/plan <brief>` | `/plan <brief>` | `/plan <brief>` | Large refactor, architecture or uncertain design; a plan is not implementation. |
| Requirements interview | Ask directly in Plan mode | Ask directly in Plan mode | `/grill-me <brief>` | Clarify material conflicts; don't re-ask documented decisions. |
| Change model | `/model` | `/model` | `/model` | Select a model that actually appears in the installed picker. |
| Change reasoning effort | `/effort low\|medium\|high` | `/model --reasoning=high` | `/effort high` (**CLI**); App/IDE model picker | Codex has **no documented `/effort`** command; the supported levels depend on model/host. |
| Inspect current state | `/status`, `/context` | `/status` | `/context`, `/usage` (**CLI**) | Inspect active model, remaining context and limits instead of assuming. |
| Compact long context | `/compact` | `/compact` | `/compact` | Persist file-backed task checkpoint **first**, then compact. |
| Show working changes | `/diff` | `/diff` | `/diff` (**CLI**); **Review changes** (IDE/App) | Inspect staged, unstaged and new files before approval. |
| Code review | `/review` or `/code-review` | `/review` | Review changes / ask for review; `/boost` only for hard reasoning | A review request is not an independent Gate 5b result unless checker identity and evidence are real. |
| Permission policy | `/permissions` | `/permissions` | `/permissions` (**CLI**); application settings | Prefer least privilege; never force an unsafe auto-approval to unblock a Gate. |
| Parallel work | `/subtask`, `/batch` (version dependent) | `/subagents`, `/agents` | `/swarm` (all plans), `/teamwork` (eligible paid plans) | Only split independent scopes; use distinct worker receipts. |
| Deep multi-agent reasoning | `/code-review ultra` for eligible cloud review | Select a stronger model/effort, independent reviewer | `/boost` (eligible plans) | Adds cost and context, not correctness guarantees. |
| Browser verification | `/run` bundled skill where available | Explicit browser/test tools available in host | `/browser` | Do not substitute generated descriptions for actual screenshots, navigation and test logs. |
| Resume conversation | `/resume` | `/resume` | `/resume` (**CLI**) | Reconcile task ledger and host worker status before doing duplicate work. |
| Fresh conversation | `/clear` | `/clear` or `/new` | `/clear` (**CLI**) | Do not use on an unfinished task without writing checkpoint first. |
| Connect or inspect tools | `/mcp` | `/mcp` | Inspect configured tools in host UI / CLI | Tool availability differs; never assume a connection exists. |
| Learn reusable patterns | `/memory` | `/skills` | `/learn` | Reusable lessons require evidence and must not rewrite policy from an unreviewed failure. |
| Recurring work | `/schedule` for eligible cloud tasks; `/loop` while running | Use supported scheduled host automation, not a fabricated slash command | `/schedule` (App/CLI/IDE), `/automation` (App/Web) | `/goal` is not a timer. Schedule only with explicit recurrence and host support. |
| Setup / diagnostics | `/init`, `/doctor`, `/help` | `/init`, `/debug-config`, `/status` | `/antigravity-guide`, `/usage` (**CLI**) | `/init` may generate a new instruction file: inspect conflicts with AGENTS.md before accepting. |

**Surface-specific rules**

- **Claude Code:** `/goal` is built in. `/effort` can select `low`, `medium`,
  `high`, and higher supported levels. `/model opus`, `/model sonnet`, or
  `/model haiku` use provider-aware aliases. `/review high` is a review command,
  not a model selection command. Skills in `.claude/skills/<name>/SKILL.md`
  supply **custom** slash commands; do not shadow native names.
- **Codex CLI:** `/model --reasoning=<level>` changes effort. `~/.codex/config.toml`
  and trusted project `.codex/config.toml` provide optional defaults;
  `model_reasoning_effort` is a config key, not a slash command. Skills and
  installed plugins are different from native commands. The ChatGPT web
  composer is **not** the Codex CLI and may expose different `/` actions.
- **Antigravity:** `/goal`, `/plan`, `/grill-me`, `/boost`, `/swarm`, `/teamwork`
  and `/browser` are vendor commands. `/effort` is supported in Antigravity
  **CLI**; the App/IDE uses the model picker for effort. Current skills live
  under `.agents/skills/<name>/SKILL.md` (legacy `.agent/skills` still works).
  Legacy `.agents/workflows/<name>.md` is supported but is being migrated to
  skills; do not use it for a new OS command when a skill or built-in suffices.
  `/run-workflow` is a **different**, agent-generated orchestration feature,
  not the alias for a custom workflow named `run-workflow`.

### Choosing a command for the OS stage

1. **Intake / Gate 0:** use `/plan` or Antigravity `/grill-me` only for
   unresolved requirements; complete the normal Spec and routing workflow.
2. **Architecture / Gate 2 and Security / Gate 4:** use higher reasoning effort
   for tradeoffs and threats, but preserve the independent verifier boundary.
3. **Developer / Gate 5:** use `/goal` for an already-scoped implementation,
   not to skip the spec, `ACCEPT` or hidden test prerequisites.
4. **Code Review / Gate 5b and QA / Gate 7:** use host review and test tools;
   compare actual evidence and revision, report any failed control as BLOCKED.
5. **Integration / Release:** use `/diff` and read-only checks, and require
   explicit publication authorization before commit, push or deployment.

## Terminal versus agent-prompt examples

```sh
# In a system shell (only if the binaries are installed and authorized):
claude --model sonnet --effort medium
codex
agy
```

```text
# In the respective agent's interactive prompt (not the shell):
/model
/plan Complete the defined migration without changing unrelated features
/goal Complete the migration and verify all required tests and Gate evidence
```

The binaries `claude`, `codex` and `agy` were **not found on PATH in this
workspace on 2026-12-11**. The commands above are grounded in documentation,
not locally executed or account-entitlement verified. Avoid automatic installs,
authentication changes or switching a user's default model merely to validate
the manual.

## Verified references

- [Anthropic — Claude Code commands](https://code.claude.com/docs/en/commands)
- [Anthropic — Model configuration and effort](https://code.claude.com/docs/en/model-config)
- [Anthropic — Project skills](https://code.claude.com/docs/en/skills)
- [OpenAI — Codex CLI developer commands](https://developers.openai.com/codex/cli/slash-commands) (currently redirects to ChatGPT Learn's Developer commands)
- [OpenAI — Codex configuration](https://developers.openai.com/codex/config-basic)
- [Google — Antigravity slash commands](https://antigravity.google/docs/slash-commands/)
- [Google — Antigravity goal behavior](https://antigravity.google/docs/commands/goal/)
- [Google — Antigravity model selection](https://antigravity.google/docs/models/)
- [Google — Antigravity CLI effort](https://antigravity.google/docs/cli/commands/effort/)
- [Google — Skills and legacy workflow migration](https://antigravity.google/docs/migration/workflows-to-skills/)

Model and effort selection policy: [MODEL-EFFORT-ROUTING.md](../workflow/MODEL-EFFORT-ROUTING.md).
