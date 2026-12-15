# VoltAgent subagent integration review — 2026-12-15

## Objective and verified source

- Target repository: `DB-Ducbao113/ai-workflow`; `origin/main` at integration start: `a9f6e7a5c9e29866a6ab7d879fb69a979a5649ad`.
- Source: [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents), pinned Git revision `d58092ecba03def44ffe690bd7deeecef6f01a07`.
- Source inventory: 10 category directories, 172 files with agent-name frontmatter in the checked-out revision; the project README advertises 161+ agents. MIT license, copyright 2025 VoltAgent.
- User-requested brand `ai-workflow` was already canonical for GitHub remote, README, marketplace and plugin in the current `origin/main`. The old working directory `agent-company-os` is a separate, dirty local checkout and was left untouched.

## Design decision

The upstream collection provides role prompts in Claude Code's `.claude/agents/*.md` format, not the `SKILL.md` files recognized by AI Workflow's skill registry. Registering all 172 as new skills would bypass the core's selective-routing model and duplicate existing authority. Instead, eight audited references were vendored under `vendor/voltagent-subagents/`, with SHA-256 checksums in `integrations/voltagent/manifest.json`, and eight **namespaced, adapted** project profiles were added under `.claude/agents/`.

| Source agent | Existing owner / gate | Adaptation |
| --- | --- | --- |
| context-manager | orchestrator-intake / 0 | Canonical sources, context and checkpoint gaps; read-only |
| multi-agent-coordinator | orchestrator-intake / 0 | Dependency graph and handoffs; read-only planning |
| test-automator | qa-tester / 7, developer / 5 | Scoped test implementation; edit/test tools |
| security-auditor | security-engineer / 4 | Evidence-backed security audit; read-only |
| performance-engineer | qa-tester / 7 | Baseline and bottleneck analysis; read-only |
| production-debugger | qa-tester / 7 | Trace/release correlation; read-only |
| network-engineer | solution-architect / 2 | Network topology and diagnostic review; read-only |
| flutter-expert | developer / 5 | Scoped Flutter coding and tests; edit/test tools |

Upstream agents that create competing orchestrators, duplicate existing code reviewers, or assume unrestricted tools were excluded. Source files are preserved as attribution and verified review material; they are **not** live delegated workers. The new profiles inherit the existing authorization, evidence, independent review and publication boundaries.

## Verification

| Check | Evidence | Result |
| --- | --- | --- |
| Upstream pin and license | `git rev-parse HEAD` in source checkout; MIT `LICENSE`; manifest SHA-256 | PASS |
| Agent install/list/verify | `python3 scripts/voltagent_agents.py verify`; `list` | PASS |
| Installer edge cases | 6 new unit tests: selective install, dry-run, idempotence, collision preflight, symlink refusal, source-hash mutation | PASS (6/6) |
| Entire core regression suite | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts/tests -v` | PASS (109/109) |
| Core and registry | `python3 scripts/validate-repo.py`; `python3 scripts/validate-skill-registry.py` | PASS (10 core, 9 tools) |
| Relative links | `python3 scripts/validate-core-links.py` | PASS (91 targets, 0 broken) |
| README visual contracts | `python3 scripts/validate-readme-visuals.py` | PASS (34 tables, 11 diagrams/banners) |
| Diff whitespace | `git diff --check` | PASS |

## Limitations and remaining release gate

- A Claude Code executable/session was not available in this test host; real Claude project-agent discovery, model execution and host-side tool permission behavior are **NOT_RUN**. The new file structure follows Claude Code's project agent convention.
- No target Flutter/network/web application was changed or tested. Those profiles need real task-scoped tests and independent review when used.
- No upstream installer, marketplace package, downloaded script, cloud credential or paid model was executed or installed.
- Changes were prepared in a dedicated feature worktree. Merging into `main` requires user authorization and a review of the final branch diff.
