# Per-task skill, command, model and effort recommendations

Scope follows [proportionate execution](PROPORTIONATE-EXECUTION.md). Informational answers create no recommendation artifact. Eligible FAST needs at most an inline useful recommendation in its existing record; do not query model pickers, suggest commands or create a file by habit. The standalone artifact below is the Standard/Deep form. No lane authorizes changing the user's model, effort, permissions or installations.

Apply this short assessment to **each new task** during Gate 0 routing, and
revisit it on a **follow-up** only if the task's scope, host or available tools
materially changes. It is an advisory step inside the single Orchestrator,
not a separate role, gate, dispatch slot or external installation workflow.

## Procedure

1. **Identify the actual task and host.** Determine the task type, its owning
   project, active agent (Claude Code, Codex CLI, Antigravity or other), surface,
   risk and expected finish line. If the host is unknown, provide a
   host-neutral recommendation instead of pretending a given slash command
   works there.
2. **Check the skill registry, not your intuition alone.** Run
   `python3 scripts/validate-skill-registry.py`; inspect the registered
   `SKILL.md` and applicable routing rules. List useful **already installed**
   repository skills with their canonical IDs, owning roles and paths. Check
   actual host installation separately: being present in this repository
   does not mean a skill is active in every user account or IDE.
   For role coverage first inspect [the role capability map](ROLE-CAPABILITY-COVERAGE.md)
   and, when available, run `python3 scripts/role-capabilities.py --role developer`
   or the relevant owning core role; do not label an existing specialized
   FE/BE/database/3D capability as missing because its owner has a generic title.
3. **Look for a real gap.** Suggest a missing external skill or integration
   only when an acceptance criterion cannot reasonably be met with existing
   registered capabilities. Confirm the candidate's source, permissions,
   security, overlap and compatibility before calling it `NOT_INSTALLED`;
   otherwise mark its state `NOT_VERIFIED` or `availability unknown`. If an
   existing skill covers the requirement, explicitly record **no new skill**
   rather than recommending duplicates. **Do not install** a skill, connect an
   account or activate a paid tool merely because it was recommended.
4. **Choose native commands, if useful.** Read
   [agent CLI commands](../docs/AGENT-CLI-COMMANDS.md). For a bounded,
   multi-step finish line suggest the real host's `/goal` with a concrete
   objective and verification condition. Suggest `/plan` for substantial
   design or uncertainty, `/review` for supported code review and `/compact`
   only after persisting a checkpoint. Simple explanations or minor edits
   frequently need **no extra command**. Never invent slash-command syntax or
   shadow an existing built-in with a new skill.
5. **Choose model and effort.** Follow
   [model and effort policy](MODEL-EFFORT-ROUTING.md) using the actual host
   picker and observed entitlements where available. Recommend `medium` for
   ordinary engineering, `high` when dependency/security/algorithm reasoning
   justifies it, and higher only when supported and necessary. Include why;
   mark model availability `NOT_VERIFIED` until observed. Do not silently
   change the user's model, default effort or billable plan.
6. **Prioritize, record, and continue.** Produce a short task-specific
   recommendation using
   [TASK-TOOL-RECOMMENDATIONS.template.md](../templates/TASK-TOOL-RECOMMENDATIONS.template.md)
   at `tasks/<task-id>/TASK-TOOL-RECOMMENDATIONS.md`. Distinguish **use now**,
   **optional later**, **not needed**, **NOT_INSTALLED**, and **NOT_VERIFIED**.
   Show at most 1–3 materially useful native commands and only the smallest
   relevant skills; if none would help, explicitly say **No recommendation**.
   Give one sentence of reason per meaningful choice. Present a concise
   recommendation with the initial task assessment; then execute authorized
   work without waiting for confirmation. Do not repeat the full recommendations
   on every progress update or unchanged follow-up.

## Classification and authority

| Finding | Recording | Next action |
| --- | --- | --- |
| Registered skill needed for the task | `AVAILABLE` in repo, host status independently recorded | Route through the existing selected role and dependency graph; do not create another skill. |
| Current skill covers the request | `No recommendation` for extra skills | Execute the normal task. |
| Unverified host installation or command | `NOT_VERIFIED` / `availability unknown` | Consult the actual installed host or use a supported alternative; avoid calling it missing. |
| Verified capability genuinely absent | `NOT_INSTALLED` with source and impact | Recommend it as optional or blocked if strictly required; obtain explicit permission before third-party installation. |
| Native command adds measurable value | Exact host/surface and invocation | Recommend once, tied to the task outcome; never bypass gate evidence. |
| Native command adds no value | `No recommendation` | Do not add a `/goal` or `/plan` just for ceremony. |

**Important:** This is a suggestion check, not automatic installation or
dispatch. `SKILL.md` files are skills; `/goal`, `/plan` and `/review` are
**native commands** for specific hosts. Model and effort are run settings,
not skills. An optional future skill cannot be silently added to a validated
dispatch plan. Update the plan only after the actual scope requires it, then
apply worker guards and independent validation. No recommendation permits
publishing, destructive changes, bypassing security, or certifying an
unobserved host reviewer.

## User-visible format (keep it compact)

```text
Task setup recommendations
- Skills: <1–3 matching existing registry IDs>; additional skills: none / <verified gap>.
- Native command: <host-specific command + what it accomplishes>, or none.
- Model / effort: <actual available model or conditional tier>, <low|medium|high>; reason.
- Missing / unverified: <exact tool and evidence>, or none.
```

When the request is small, compress this to one sentence. Do not present
unrequested catalogs, install suggestions with no task relevance, or a
recommendation box that displaces the task outcome. A **follow-up** that only
changes an acceptance criterion updates the existing task record; it does not
start another intake or repeat previously rejected suggestions.

## Examples

**Multi-module refactor:** use the existing `developer`, `code-review` and
relevant `graphify-codebase` capability when registered and applicable; suggest
`/plan` before modifying architecture and `/goal` for the already agreed
completion condition. Start `medium` for bounded edits; use `high` for the
dependency audit. Do not add an external code-map skill if Graphify already
covers the requirement.

**Small documentation correction:** use existing editing capabilities;
**no new skill**, **no extra command**, default model/effort. Run targeted
checks. Proposing `/goal` for a typo adds overhead but no useful control.

**Unverified IDE host:** if Antigravity is requested but its app is not
accessible through this session, recommend only documented host commands
with a `NOT_VERIFIED` note. Do not conclude that a command or skill is absent
solely because a terminal binary is missing.
