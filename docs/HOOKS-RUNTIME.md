# Agent Company OS lifecycle hooks

## Scope and guarantees

The authoritative contract remains Step 9 of
`skills/orchestrator-intake/SKILL.md` and `workflow/EXECUTION-LOOP.md`.
Lifecycle hooks reinforce it on hosts that support synchronous event handlers.
**Only an explicitly bound task and exact prime session are guarded**; other
sessions are unaffected. Hooks do not launch workers, mark gate PASS, change a
spec, or perform any authorized product operation.

The handler is `skills/orchestrator-intake/scripts/lifecycle_hook.py`.
It uses Python's standard library and reads the existing
`scripts/execution-loop.py` queue. Persistent session bindings are kept in
`~/.agent-company-os/hooks/sessions.sqlite3` (override for test isolation with
`ACO_HOOK_STATE_DIR`). Every bound event also updates one task-local,
atomic, minimal diagnostic checkpoint at `TASK/.hook-runtime/<session-hash>.json`.
The hook stores a queue summary, selected next actions, and a ledger checksum.
It does not store prompts, tool results, transcripts, credentials, or raw
worker reports. `loop-state.json`, `STATUS.md`, and gate evidence remain
authoritative.

## Install: Claude Code as the unified plugin

The Orchestrator skill contains `hooks:` in its YAML frontmatter. Claude Code
registers those hooks **after the skill has been invoked** for the current
conversation. The commands use `${CLAUDE_PLUGIN_ROOT}`, which is available for
plugin-installed skills. A loose/standalone SKILL.md does not automatically
provide the plugin root or the entire execution-loop controller: install the
unified plugin for real hook execution, or use a separately reviewed,
project-level configuration pointing to the full checkout.

Inspect the installed hooks with `/hooks`. Plugin runtime activation, workspace
trust and all host tool permissions still apply. When the skill is loaded after
SessionStart, no earlier SessionStart event is replayed. Explicitly bind the
active prime and continue from the actual task ledger in that case.

## Install: Codex as the unified plugin

The portable ZIP includes:

- `.codex-plugin/plugin.json` with `"hooks": "./hooks/codex-hooks.json"`.
- `hooks/codex-hooks.json` with the same supported lifecycle events.
- `skills/orchestrator-intake/scripts/lifecycle_hook.py` and
  `scripts/execution-loop.py`.

The non-default hook filename avoids Claude Code double-loading plugin hooks
in addition to skill-frontmatter hooks. Do not copy those definitions into
project `.codex/hooks.json` when the plugin is already providing them, or
the same event may be handled more than once.

Codex requires review and trust of non-managed hooks. In the CLI run `/hooks`,
or in its desktop app review hooks from Settings > Hooks. Review the concrete
command and installed script after every plugin update before trusting it.
The hook handler uses `${CLAUDE_PLUGIN_ROOT}` supplied for plugin compatibility
by Codex. No global `~/.codex/hooks.json` mutation is needed.

## Bind the right task/session

The hook intentionally does nothing until a task is associated with an actual
prime session ID. Start with an existing task folder containing
`dispatch-plan.json`, `loop-plan.json`, and the initialized
`loop-state.json`. If intake is still building those, bind now and complete
the initialization before the next Stop.

From the full checkout or unpacked unified plugin:

```sh
python3 skills/orchestrator-intake/scripts/lifecycle_hook.py bind \
  --task /absolute/path/to/tasks/active-task \
  --workspace /absolute/path/to/project \
  --session-id ACTUAL_PRIME_SESSION_ID
```

For Claude Code, the actual session ID can be referenced as
`${CLAUDE_SESSION_ID}` in a skill command. If the Codex session ID is not
visible from a command shell, **arm one session** in the workspace instead:

```sh
python3 skills/orchestrator-intake/scripts/lifecycle_hook.py arm \
  --task /absolute/path/to/tasks/active-task \
  --workspace /absolute/path/to/project
```

The first supported lifecycle event with a session ID and `cwd` inside that
workspace claims the armed task, once. An arm expires after 24 hours. Do not
arm a shared workspace simultaneously for unrelated tasks. Concurrent sessions
are separated by exact session ID. The workspace is checked when initially
claiming an armed task; an already bound prime keeps its task association if it
changes working directory or enters a worktree. A bound session cannot
silently switch tasks.

When switching or completing a task:

```sh
python3 skills/orchestrator-intake/scripts/lifecycle_hook.py unbind \
  --session-id ACTUAL_PRIME_SESSION_ID
```

Unbinding removes the hook session association. It does **not** cancel a task
or change the task ledger. For a legitimately completed task, first run the
normal final audit and `execution-loop.py TASK assert-complete`.

**Post-acceptance cleanup is separate from unbinding.** An unbind, Stop, or
SessionEnd event NEVER deletes QA evidence. After the user actually accepts a
completed task and a different next task is opened, invoke the guarded
`execution-loop.py NEW_TASK init --previous-task OLD_TASK --cleanup-confirmed` path (or the manual
`task-artifact-cleanup.py transition --apply --confirm-user-approval` route) from
`workflow/ARTIFACT-LIFECYCLE.md`. This prevents a session timeout, a tool
failure, or a mistaken STOP from purging evidence while it is still needed.

## Event-by-event behavior

| Event | Engine action | Model-facing effect |
| --- | --- | --- |
| `SessionStart` | Reconcile current queue, snapshot it | Restore task path and next-action context |
| `Stop` with `CONTINUE` | Snapshot; compare progress fingerprint | Block early stop and request the exact next action |
| `Stop` with `CHECKPOINT` | Snapshot held nodes and resume actions | Allow turn to end with an explicit **INCOMPLETE** notice |
| `Stop` with `COMPLETE` | Confirm queue structurally complete | Allow stop; canonical final evidence is still required |
| `Stop` with ledger error | Snapshot ERROR, never call it PASS | Block until resolved, subject to repetition guard |
| `PreCompact` | Snapshot queue and checksum | Feed compact-safe resume instructions in Claude Code |
| `PostCompact` | Refresh snapshot and emit selective skill-reload directive | Re-read orchestrator, selection policy and only task-selected SKILL.md files from disk before resuming |
| `SubagentStop` | Snapshot without accepting worker output | Ask prime to correlate worker receipt and verify deliverable |
| `SessionEnd` | Snapshot current work state | No blocking, no background relaunch |
| `StopFailure` (Claude Code only) | Snapshot failed turn | No retry or lifecycle override |

The Stop handler caps **three consecutive identical queue decisions** per
session. If no evidence or ledger transition occurs after repeated continuation,
it emits an INCOMPLETE warning and allows the turn to end instead of spinning
forever. Any material change to the queue fingerprint resets the count.
Claude Code itself also has a runtime cap on repeated Stop continuations.
Neither cap is proof of task completion.

## Normal operator and Orchestrator protocol

1. At intake, capture every requirement and build the approved dependency graph.
2. Initialize `execution-loop.py TASK init` once and record the first next action.
3. Bind the actual prime session, or arm the next event if necessary.
4. After every operation, record real evidence and run `execution-loop.py TASK next`.
5. When a worker fails, reconcile and isolate it before dispatching a replacement.
6. If an unrelated independent branch is ready, continue that branch.
7. When input or evidence changes, invalidate and rerun affected checks.
8. If context ends or the host cannot continue, store the observed blocker,
   owner, `resumeStage` and exact `nextAction`; leave the task INCOMPLETE.
9. Before marking the parent COMPLETE, audit all requirement IDs and applicable
   gate evidence, then run `execution-loop.py TASK assert-complete` and require
   exit 0. The hook's allowed-stop decision alone cannot certify final quality.

## Verification and troubleshooting

Run:

```sh
python3 -m unittest discover -s scripts/tests -v
python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
```

Inspect `TASK/.hook-runtime/<session-hash>.json` for the last recognized event
and next action. If no checkpoint exists: confirm plugin installation, hook
trust, invocation of the Orchestrator skill (Claude Code), session binding,
matching workspace/cwd and host support. Run `/hooks` in Codex or Claude Code
to check registration. Do not infer hook activation from a valid JSON file.

An invalid or stale ledger produces ERROR; restore the plan and state rather
than fabricating PASS. A Stop Hook cannot prevent user cancellation, host
shutdown, exhausted quota, permission denial, context limits or session
termination imposed by the runtime. The skill + persisted ledger can resume
when a later invocation occurs; automatic cross-session restart requires an
actual supported scheduler or durable host adapter.

## References

- Claude Code official hooks: https://code.claude.com/docs/en/hooks
- Claude Code official skills: https://code.claude.com/docs/en/skills
- Codex official hooks: https://learn.chatgpt.com/docs/hooks
