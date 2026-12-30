---
name: server-authoritative-security
description: "Plan and verify server authority for multiplayer or adversarial web games: actor/match/turn/action validation, private state, trusted randomness, replay rejection, idempotency and concurrent resolution. Use when game outcomes or resources must resist client tampering; an offline demo cannot prove server authority."
license: MIT
metadata: {version: "1.0.0"}
---

# Server Authoritative Security

> Agent Company OS unified policy: this is a specialist owned by `security-engineer` (Gate 4). The Orchestrator retains gate authority.

Contribute game-integrity controls and test cases to Core Security. Use the [shared game/web protection contract](../../../skills/security-engineer/references/game-web-protection.md); the Orchestrator coordinates and canonical owners approve. Developer implements the accepted game/API contract; do not invent rules or redesign it here.

## Inputs and controls

Require actor/match/turn/rule definitions, state/resource ownership, API/event contract, server transaction/recovery model, randomness requirements and hidden-information policy. Return missing substantive decisions to their owner.

Trace each untrusted action to server checks for authenticated player, match membership, current turn/phase, allowed action, target, payload types/ranges, resource balance and current state/version. Derive prices, rewards, outcomes and state transitions from server-owned rules; never accept a client-computed result as authority. Restrict responses/events to each actor's entitled view, including reconnect/spectator/error paths.

Keep adversarially unpredictable randomness and hidden information server-owned. Use established secure RNG/crypto libraries when required; no custom cryptography, cryptanalysis or claims of secrecy for information delivered to the client. A client seed or replay feature must follow the approved disclosure and audit policy.

Define replay/out-of-order/cross-match rejection, durable idempotency scope and expiry, atomic concurrent resolution and recovery. Repeating one logical intent must not repeat rewards/costs; distinct legitimate intents must remain executable under the approved rules. Client UI disabling alone provides no integrity guarantee.

## Mandatory QA handoff for applicable surfaces

| Case | Required observation on the exact final build |
|---|---|
| Forged actor/match/turn/target; invalid or unaffordable action | Server denies the action; authoritative state/resources remain correct; legitimate actions succeed |
| Modified client state/outcome/seed; hidden-state read | Server ignores/rejects forged authority; responses/events reveal only entitled information |
| Replayed, stale, reordered and cross-match actions | Declared version/sequence/idempotency policy holds, including reconnect and token changes |
| Concurrent retries and distinct legal intents | One logical intent has one durable effect; valid separate intents resolve under the approved atomicity/recovery contract |

Submit enforcement points, state invariants, positive/negative cases, artifact/environment identity, redacted request/event traces and before/after authoritative state. Core Security accepts the Gate 4 plan and hands cases to QA before Developer; Gate 7 requires actual server results. Offline/client-only demos cannot be certified tamper-resistant, secretly authoritative or runtime PASS. Missing server access, unresolved Critical/High or failed/missing/stale/unrun mandatory checks blocks the affected release.
