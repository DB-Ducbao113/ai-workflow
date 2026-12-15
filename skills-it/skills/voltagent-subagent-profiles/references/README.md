# VoltAgent subagents for AI Workflow

This integration adapts **eight selected Claude Code subagents** from
[`VoltAgent/awesome-claude-code-subagents`](https://github.com/VoltAgent/awesome-claude-code-subagents).
The source project advertises 161+ agents in ten groups. This adapter does not
activate the upstream marketplace, remote installer, shell scripts or orchestration agents.

**Pin:** `d58092ecba03def44ffe690bd7deeecef6f01a07` (2026-12-15 checkout).
The original selected Markdown files and VoltAgent's MIT license are preserved under
[`vendor/`](vendor/).
[`manifest.json`](manifest.json) contains the exact source paths, SHA-256 checksums,
canonical gate owners and adapted Claude Code profile locations.

## Usage

Running Claude Code **in this AI Workflow checkout** makes the namespaced
`profiles/aiwf-volt-*.md` templates inside this skill. Install selected profiles
into the project using the verified adapter before Claude Code can discover them. The canonical `orchestrator-intake` selects a specialist after
the relevant task scope, authorization, gate and write boundaries have been recorded.
The profiles remain delegated Claude Code subagents. This package adds one skill adapter, not eight new canonical role skills.

To copy only selected agents into **another existing project**:

```bash
python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py verify
python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py list
python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py install --target /path/to/project --agents context-manager security-auditor --dry-run
python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py install --target /path/to/project --agents context-manager security-auditor
```

The installer accepts only curated identifiers, rejects existing modified files
or symlink destinations, and never executes upstream scripts. An explicit
`--all` installs all eight; it does not launch or dispatch them. To use an
installed profile, ask Claude Code's canonical task owner to delegate a scoped
subtask with input file paths, permitted edits and independent verification.
Reload project agent discovery if the host does not see newly installed profiles.

| Subagent | Gate owner | Tools | Intended contribution |
| --- | --- | --- | --- |
| `aiwf-volt-context-manager` | Orchestrator 0 | Read-only | Source-of-truth and checkpoint audit |
| `aiwf-volt-multi-agent-coordinator` | Orchestrator 0 | Read-only | Dependency and file-handoff plan |
| `aiwf-volt-test-automator` | QA 7 / Developer 5 | Scoped edit + test commands | Automated regression tests |
| `aiwf-volt-security-auditor` | Security 4 | Read-only | Control and vulnerability findings |
| `aiwf-volt-performance-engineer` | QA 7 | Read-only | Baseline and bottleneck analysis |
| `aiwf-volt-production-debugger` | QA 7 | Read-only | Incident source/trace correlation |
| `aiwf-volt-network-engineer` | Architect 2 | Read-only | Topology and network diagnostics |
| `aiwf-volt-flutter-expert` | Developer 5 | Scoped edit + test commands | Flutter implementation and validation |

## Routing and compatibility

These are **Claude Code subagent profiles**, not `SKILL.md` entries. Do not add
them to `skills-index/SKILL-REGISTRY.json` or to the plugin's `skills` array.
They provide delegated advice or implementation under existing roles and gates;
they cannot replace Gate 5b independent code review, Gate 7 independent QA,
worker verification or a user publication decision. Their `model: inherit` uses
the host's selected model, with no assumption of paid model access.

For Codex, ChatGPT or other hosts, use the same profiles as **reviewed task briefs**
only after translating the host's worker/tool permissions and checking that agent
discovery is supported. Copying Claude Code Markdown does not install a runtime
subagent in those tools.

## Deliberately not imported

Upstream `agent-organizer`, `workflow-orchestrator`,
`codebase-orchestrator` and other coordinator profiles duplicate the canonical
Orchestrator. Upstream `code-reviewer`, `frontend-developer` and
`devops-engineer` overlap existing gate owners. The selected eight add
scoped technical techniques without a competing authority chain. Original
source is **third-party guidance**, not permission to run external commands,
acquire credentials, weaken verification or publish work.

**Verification:**
`python3 skills-it/skills/voltagent-subagent-profiles/scripts/voltagent_agents.py verify`;
`python3 -m unittest scripts.tests.test_voltagent_agents -v`.
This checks file integrity and the installer. It does not claim a live
Claude Code marketplace install, full end-to-end model behavior or real app QA.
