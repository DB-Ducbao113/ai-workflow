# Codex skill profiles

The lean default keeps the ten registered core roles in the known custom discovery set. Installed specialists, Spec Kit stages and occasional host tools remain at their paths and are selected when needed. Built-in system skills stay host-managed. Unknown user entries and explicit manual skill decisions are preserved.

Native Codex supports per-skill path settings through skills.config with enabled=false. This helper owns one marked block in an explicitly selected config.toml. It does not move/delete sources, rewrite arbitrary TOML, install packs or change model, effort, permissions, authentication or MCP settings. The project-only export-codex-skills.py keeps its separate purpose.

## Commands

Run from the workflow repository. The default target uses the current CODEX_HOME (or ~/.codex); default user roots are ~/.agents/skills and ~/.codex/skills. Override --config explicitly for a different existing home. No model call is needed.

```bash
python3 scripts/configure-codex-skills.py plan --config /path/to/config.toml
python3 scripts/configure-codex-skills.py apply --config /path/to/config.toml --expected-fingerprint FINGERPRINT_FROM_PLAN --backup-root /private/external/backup-directory
python3 scripts/configure-codex-skills.py restore --config /path/to/config.toml --receipt /private/external/backup-directory/lean-skills-ID/receipt.json
```

The fingerprint binds existence, mode and exact input bytes. Apply returns the actual receipt path; store it for recovery. Reapply uses a fresh plan/fingerprint and returns changed=false with no new backup when identical. A private backup directory must be user-owned with mode0700 and outside repositories, including resolved symlink aliases. Use --skills-root repeatedly only when deliberately selecting other installed user roots. Planning or an explicit config path never authorizes an unrelated installation.

## On-demand use

A disabled skill is absent from native discovery; a $name mention does not promise automatic enablement. The Orchestrator honors a named installed specialist by resolving its exact SKILL-REGISTRY.json path, reading that SKILL.md and applying normal owner/risk rules. Missing required source is a blocker; a catalog entry is not installation evidence.

Known host-only tools are outside the repo registry: codex-with-chatgpt and img2threejs normally live under ~/.codex/skills; orca-cli and orca-computer-use under ~/.agents/skills. Resolve the actual installed path first. Retired orchestration stays off by default; use orca-cli for host orchestration tooling. Sources and external references remain intact.

## Planning, application and recovery

Use scripts/configure-codex-skills.py --help for plan/apply/restore syntax. Planning is read-only. Inspect target, optional set, manual/unknown exceptions and observed fingerprint. Each home is an explicit operation. Raw backups containing original settings stay in a private external directory (0700; backup/receipt0600), never project evidence or source control.

The managed block preserves outside bytes and unrelated semantics. Identical reapplication is a no-op. Restore requires the actual receipt, matching target and intact backup/current fingerprints; later user edits cause a refusal, not overwrite. Reconcile conflicts without forcing an older whole config over new settings. Two-home operations are verified separately, not a cross-file transaction.

Observe effects in a fresh native diagnostic/session. The current conversation retains already-read context; catalog/entrypoint size alone does not prove latency or token savings. Policy text alone is not runtime enforcement.

## Workflow effort

The [entrypoint](../skills/orchestrator-intake/SKILL.md) classifies before loading its [full Standard procedure](../skills/orchestrator-intake/standard-intake.md). [Proportionate execution](../workflow/PROPORTIONATE-EXECUTION.md) gives informational answers no scaffolding and eligible FAST changes one concise record. Standard/Deep, independent review, actual UI evidence and risk/release controls remain required.

Official setting contract: https://developers.openai.com/codex/skills
