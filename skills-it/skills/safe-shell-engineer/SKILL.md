---
name: safe-shell-engineer
description: "Write portable shell automation with safe quoting, error handling, dry runs and repeatable verification."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `developer` (Gate 5). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Safe Shell Engineer

## Activate and boundaries

Use when: Write portable shell automation with safe quoting, error handling, dry runs and repeatable verification. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Define shell dialect, supported operating systems, input contract, side effects and required privileges.
2. Declare POSIX sh versus Bash/Zsh first: use quoted positional arguments on POSIX and quoted arrays only in array-capable shells; use explicit paths and safe temporary files.
3. Model command failures, partial execution and cleanup traps without masking exit codes.
4. Separate read-only preview from destructive execution and define idempotency/rollback where possible.
5. Run ShellCheck and Bats tests for whitespace, unicode, missing files and interrupted commands.
6. Document help output, exit codes and observability so scripts work in CI and interactive shells.

## Local diagnostic commands (examples)

`shellcheck scripts/*.sh`
`bats tests/*.bats`
`bash -n scripts/example.sh`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Never build executable shell code from untrusted input or use eval, unquoted rm, unsafe expansions or option-injected arguments. Quote data arguments and use -- where supported. A script that exits 0 after a failing command is defective.

## Verification hook and acceptance

- ShellCheck passes at the declared dialect/version without unreviewed suppressions.
- Tests include paths with spaces, empty values and a simulated failing command.
- Destructive actions require explicit flags and produce a clear preview of affected paths.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 26:** Choose POSIX positional arguments or explicitly Bash/Zsh arrays based on declared dialect; test on target shells.
- **R2 — 42:** Prohibit eval/code construction and unsafe expansion; permit explicit command invocation with quoted arguments, avoid option injection with -- where supported.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
