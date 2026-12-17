---
name: karpathy-guidelines
description: "Apply a lightweight, evidence-driven coding discipline inspired by Andrej Karpathy: examine assumptions, choose minimal solutions, edit surgically, and verify against explicit outcomes. Use for implementation, refactoring and code review where agent overengineering, scope drift or untested claims are risks, under the canonical Developer and independent QA gates."
---

> Agent Company OS: this is a specialist owned by `developer` (Gate 5). It is optional task guidance under the canonical workflow and cannot replace the Orchestrator, security requirements, code review or QA gates. See [UNIFIED-SKILLS.md](../../../workflow/UNIFIED-SKILLS.md).

# Karpathy guidelines — disciplined software changes

Adapted from the community-maintained [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills). The original `karpathy-guidelines` skill was written by that repository's maintainers, based on public remarks from Andrej Karpathy; do **not** imply the repository or this integration was authored or endorsed by Andrej Karpathy. Read the [upstream text](references/upstream-SKILL.md) and [provenance](references/SOURCE.md).

## When to activate

Select when planning a potentially ambiguous coding change, fixing a bug, pruning accidental complexity, reviewing a diff, or deciding whether a new abstraction is justified. For clear, small edits, these are concise checkpoints rather than a lengthy procedure.

## Four practices

1. **Understand before writing.** Read the current implementation and any approved design/spec. Separate facts from assumptions, inspect existing conventions and state the material tradeoffs. Resolve technical questions from code, tests and allowed tools. Ask the user only for truly missing user-reserved decisions.
2. **Solve the required problem, not a speculative one.** Prefer the smallest coherent design that fulfills acceptance criteria; do not add architecture, feature toggles, dependencies, hooks, configuration or unrelated error handling without a demonstrated need. Preserve existing required safeguards, backward compatibility and reliability controls.
3. **Change only authorized scope.** Keep diffs narrow. Avoid unrelated cleanup, unsolicited format changes, deleting other workers' files, or rewriting a design that the owner already approved. Remove only newly introduced unused code, with evidence and tests. Do not treat a refactoring opportunity as permission.
4. **Measure completion.** Convert a request into observable acceptance tests. Reproduce a defect before repair when practical; run relevant tests and regressions after. Validate functional behavior and document commands, output and remaining gaps. Do not equate compilation or a self-assessment with independent verification.

## Conflict resolution and handoff

The upstream skill sometimes asks to stop and clarify unknowns. Under Agent Company OS, first use available evidence, existing authorization and internal technical reasoning; a genuinely reserved scope or risk decision still belongs to the user. Simplicity does not mean skipping security, accessibility, negative cases, production checks or mandatory gates. The specialist should assist `developer` and independent `code-review`; it cannot self-approve a change. Handoff: concise assumptions, selected minimal approach, affected files, tests and remaining uncertainties.
