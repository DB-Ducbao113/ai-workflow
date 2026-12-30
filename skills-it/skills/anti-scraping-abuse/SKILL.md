---
name: anti-scraping-abuse
description: "Plan and verify abuse controls for web/game APIs and asset delivery using measured account/session/token/IP and global byte, cost and concurrency budgets. Use for scraping, bulk/range downloads, resource exhaustion and fair rate limits, including shared-NAT legitimate traffic."
license: MIT
metadata: {version: "1.0.0"}
---

# Anti-Scraping and Abuse

> Agent Company OS unified policy: this is a specialist owned by `security-engineer` (Gate 4). The Orchestrator retains gate authority.

Provide bounded abuse controls and QA evidence to Core Security under the [shared game/web protection contract](../../../skills/security-engineer/references/game-web-protection.md). This skill gives no gate, deployment or live-load-test authority.

## Inputs and controls

Require the protected endpoints/assets, legitimate traffic measurements, approved service/cost budgets, identity/proxy architecture, cache/origin paths and test environment/load authorization. Define the abusive behavior and acceptable user experience before choosing thresholds. Unmeasured thresholds are proposals, not proven protection.

Apply layered per-account/session/token/IP and global request, byte, cost and concurrency budgets where appropriate. Derive client identity only through trusted proxy configuration; reject spoofed forwarded identity and do not trust User-Agent alone. Avoid treating an IP as a person. Cover token rotation/revocation, anonymous and authenticated paths, range/partial responses, bulk downloads, cache hits/misses and origin bypass.

Specify distributed counter consistency, atomicity, bounded storage/expiry, enforcement failure/recovery policy, concurrency cancellation and telemetry redaction. Define 429/retry behavior and recovery windows. Measure false positives for ordinary bursts, reconnects, accessibility clients and shared-NAT users; preserve authorized traffic while limiting resource consumption. robots.txt or CORS cannot enforce authorization or prevent copying delivered assets.

## Mandatory QA handoff for applicable surfaces

| Case | Required observation in an authorized bounded environment |
|---|---|
| Below/at/above each approved budget and reset boundary | Measured requests/bytes/cost/concurrency match limits and documented 429/retry/recovery behavior |
| Rotating sessions/tokens; revoked identity; spoofed forwarding headers | Layered/global budgets remain effective; revocation and trusted-proxy rules hold |
| Parallel workers and counter-service failure/recovery | Distributed limits and declared failure policy hold without unbounded resource use |
| Range/bulk/cache/origin paths; shared-NAT legitimate actors | Alternate retrievals cannot evade applicable budgets; legitimate users meet the accepted success/latency criteria |

Hand off test IDs, approved load cap/duration/stop conditions, baseline and threshold rationale, counter/enforcement map, artifact/config identity and redacted measurements. Do not run unapproved load tests or probe third-party traffic. Gate 4 specifies cases before implementation; Gate 7 verifies actual final behavior. Report inaccessible environments or missing mandatory measurements as BLOCKED, never simulated runtime PASS. Unresolved Critical/High or failed/missing/stale/unrun mandatory checks prevents release.
