---
name: voltagent-subagent-profiles
description: Validate and selectively install eight pinned, permissions-scoped Claude Code subagent profiles adapted from VoltAgent, under existing Orchestrator, architecture, development, security and QA gates. Use when choosing delegated context, test, security, performance, incident, network or Flutter workers for a scoped AI agent workflow.
---

# VoltAgent Subagent Profiles

A supporting specialist owned by **solution-architect** (Gate 2), delegated under the one canonical `orchestrator-intake`. This is a library of **eight Claude Code subagent profiles**, not eight new gate owners or a second agent orchestration system.

## Read before using

- [Adapter guide](references/README.md), [pinned manifest](references/manifest.json), [selected upstream sources](references/vendor) and [scoped profiles](profiles).
- Origin: VoltAgent/awesome-claude-code-subagents at `d58092ecba03def44ffe690bd7deeecef6f01a07`, MIT. Use the bundled script to verify source SHA-256, allowlisted profiles and tool permissions.
- From a core checkout with this AI Research pack installed, run `python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py verify` and `... list`. To install only approved Claude Code agents into an existing project, use `... install --target /path/to/project --agents context-manager security-auditor --dry-run` followed by the same command without `--dry-run` after reviewing paths.

## Rules and output

1. Record the actual work item, owner, gate, file boundaries and model/host support before dispatch.
2. Use the Orchestrator to assign one named subagent with the minimum tools. Keep the existing QA, security, architecture and code-review gates.
3. Verify and retain source pin, checksum, scope, input/output, independent checker and test evidence.
4. Do not copy profiles to an unrelated host as if that host supports Claude Code discovery. Do not invoke upstream installers or create another global coordinator.
5. Report actual host activation separately from integrity-only tests. Without a running Claude Code invocation, runtime behavior is NOT_RUN.
