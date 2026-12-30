---
name: secure-release-gate
description: "Reconcile security readiness of an exact web/game release artifact: source/master/secret/map exposure, asset rights, environment/CDN controls and independent final-build tests. Use before release handoff; this specialist contributes evidence and cannot approve gates or publish."
license: MIT
metadata: {version: "1.0.0"}
---

# Secure Release Evidence

> Agent Company OS unified policy: this is a specialist owned by `security-engineer` (Gate 4). The Orchestrator retains gate authority.

Despite its ID, this is a contributor, not a gate owner. Core Security owns Gate 4 security planning and Gate 7 security recheck; QA independently tests; Release/DevOps retains Gate 8 publication. Apply the [shared game/web protection contract](../../../skills/security-engineer/references/game-web-protection.md). This skill grants no release authority.

## Inputs and verification

Require the accepted frozen Gate 4 plan/test handoff, exact final built artifact and source identity, effective environment/CDN configuration, asset provenance/rights manifest, independent QA results and finding ledger. Missing inputs are BLOCKED; a successful build or scan alone cannot establish readiness.

At Gate 4, define leakage, configuration and release tests before Developer. At Gate 7, bind each result to the actual final build digest, tested revision, effective configuration, environment, timestamp and actor permissions. A source-only or fixture review cannot substitute for applicable runtime checks. Changes to artifact/configuration invalidate affected evidence and require rerun; record findings in `07-security-recheck.md` rather than rewriting accepted planning.

Inspect shipped and actually served files for private source/editable masters, credentials, debug payloads, unintended source maps and restricted assets. Reconcile full/partial/CDN responses and cache/session boundaries with the accepted asset policy. Route distinct source/repository/secrets/map work through the existing source specialist after live registry/local-file resolution; do not duplicate that owner or silently install an absent pack.

Reconcile every mandatory security case and authorized environment control with independent evidence, including applicable server authorization/state integrity, protected origin/cache/expiry and measured abuse limits. Record case IDs, expected/actual observations, artifact identity, reproducible commands and redacted outputs; classify each PASS/FAIL/BLOCKED/NOT_RUN and assign finding severity/owner/remediation.

## Stop conditions and handoff

Block release for unresolved Critical/High or any failed, missing, stale, blocked or unrun mandatory check. User risk acceptance does not turn a failed/unrun technical check into PASS. Missing required specialist capability also blocks its work; ask the Orchestrator to resolve scope/capability without implicit installation.

Require genuine rights evidence for every distributed asset. Technical scans, watermarks, encryption, possession or a passing build do not confer distribution rights. Keep King of Tokyo `check:distribution` BLOCKED while rights remain unconfirmed; only proper-owner review of genuine rights evidence and required verification can support re-evaluation.

Submit the artifact/rights inventory, evidence reconciliation table, invalidated checks, unresolved findings and precise recommendation to Core Security/QA and the Orchestrator. State untested surfaces and copying limits: client-delivered bytes remain copyable; obfuscation or client-side encryption cannot establish confidentiality. Never claim a local instruction change publishes a pack, secures a game or deploys enforcement.
