# Game and web resource protection

## Ownership and selective routing

A web game release or resource-protection request activates existing `security-engineer`: Gate 4 planning/mandatory QA handoff and Gate 7 final-artifact security recheck. The Orchestrator remains the sole coordinator and gate-state owner; QA independently tests; `release-devops` retains Gate 8 publication. Specialists contribute evidence, including `secure-release-gate`; no new core or approval authority is created.

Resolve candidate IDs against the live registry and verify their local SKILL.md before dispatch. The four IDs below are optional specialists distributed by the pinned security pack; a core-only checkout does not install them. Select only distinct applicable deliverables, never the whole pack by default.

| Concern | Contributor and bounded output |
|---|---|
| Images, textures, 3D, audio; private masters vs runtime derivatives; protected origin/CDN and rights | `web-asset-protection`: classification, delivery controls and retrieval/rights tests |
| Adversarial player actions, match/turn/rules/resources, hidden state and randomness | `server-authoritative-security`: server enforcement/integrity map and tampering/replay/concurrency cases |
| Scraping, bandwidth/cost exhaustion and traffic fairness | `anti-scraping-abuse`: measured identity/global budgets and legitimate-traffic tests |
| Exact final artifact, leakage/rights/configuration and current independent evidence | `secure-release-gate`: readiness reconciliation for canonical owners |
| Proprietary source, repository exposure, credentials, maps and source scanning | Existing `source-code-protection-specialist` under Core Security; read [source-code-protection.md](source-code-protection.md) |

The existing source specialist is also distributed by the security pack. Keep its scope distinct and resolve its current registry entry and local file before each dispatch; a required missing capability is BLOCKED. Do not silently install a pack, copy a replacement or claim that catalog presence means availability. The published `web-asset-security-specialist` overlaps asset review: choose one asset reviewer for the same deliverable and record the boundary; do not assign it alongside `web-asset-protection` for duplicate work. A source-only concern does not activate asset/game/abuse contributors.

## Before code and after implementation

1. **Gate 4:** map actual actors/data/trust boundaries, classify assets and source, trace permissions and game integrity to server enforcement points, and write sourced SEC-REQs plus mandatory QA cases. Include positive, boundary and negative cases for actual surfaces. Independently accept planning and QA handoff before scoped Developer work. No future build is required to PASS planning.
2. **Developer:** implement the accepted requirements under the existing architecture/rule contract. Do not change authorization, rights or test criteria unilaterally. Freeze accepted Gate 4 artifacts; reopen formally if requirements change.
3. **Gate 7:** Core Security and independent QA execute/reconcile applicable cases against the actual final artifact/build and effective configuration. Record digests/revision, environment, timestamp, actors, commands, redacted requests/responses/state and findings in `07-security-recheck.md`. Integration PASS is required only when routed. Missing target/access is BLOCKED; changed build/configuration makes affected evidence stale and requires rerun. Instructions, fixtures and static scans alone do not prove runtime enforcement.
4. **Release handoff:** reconcile every mandatory case and unresolved finding. Block release for Critical/High or failed, missing, blocked, unrun or stale mandatory security checks. Gate 8 authority stays with Release/DevOps; user risk acceptance is separate from technical PASS and distribution rights.

## Runtime test coverage to plan, where applicable

| Surface | Required case families |
|---|---|
| Asset delivery | Anonymous/cross-user/direct-origin full and range retrieval; expiry/revocation/logout/account switch; CDN/cache hit/miss/partial responses; private-master exclusion and licensed derivative inventory |
| Game authority | Forged actor/match/turn/action/target, rule/resource validation, hidden-state exposure and server-owned randomness; stale/out-of-order/replayed/cross-match actions; one intent retried vs distinct legal intents; atomic concurrency and recovery |
| Abuse controls | Measured account/session/token/IP and global byte/cost/concurrency budgets; trusted proxy identity, rotation/revocation, range/bulk/cache/origin paths, distributed counters and failure/recovery, 429/retry; legitimate bursts and shared NAT |
| Final release | Exact built/served artifact and configuration identity; source/master/secret/map leakage; entitlement/cache/CDN controls; current independent security cases and complete provenance/distribution-rights manifest |

Use authorized bounded environments and approved test load; do not invent endpoints, run unapproved load tests or test third parties. Absent surfaces receive explicit scope rationale, not fabricated runtime PASS. Use established secure RNG/crypto libraries when needed; no custom crypto or cryptanalytic work.

## Copying and rights boundary

Bytes delivered to the browser/client can be copied. Keep private editable masters, confidential algorithms and secrets outside public derivatives and enforce access/state rules on the server. CORS, hotlink restrictions, robots.txt, disabled right-click, watermarks, obfuscation and client-side encryption cannot provide confidentiality for delivered content or substitute for authorization.

King of Tokyo `check:distribution` stays BLOCKED while asset rights remain unconfirmed. Possession, security scans, build success, encryption, watermarking and user risk acceptance cannot establish rights. Only genuine rights evidence plus required verification by the proper owner can support re-evaluation; these local workflow instructions change no game/distribution state.
