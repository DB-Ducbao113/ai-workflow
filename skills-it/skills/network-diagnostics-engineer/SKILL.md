---
name: network-diagnostics-engineer
description: "Trace DNS, Wi-Fi, routing, VPN, TLS and hybrid-cloud connectivity faults with layered evidence and reversible corrections."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `integration-engineer` (Gate 6). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Network Diagnostics Engineer

## Activate and boundaries

Use when: Trace DNS, Wi-Fi, routing, VPN, TLS and hybrid-cloud connectivity faults with layered evidence and reversible corrections. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory client, access point, switch, router, resolver, proxy, VPN and service endpoints; establish expected path and failure time.
2. Separate association/authentication, DHCP lease, address conflicts, gateway reachability, DNS resolution and transport/application failures. Compare a healthy and failing client.
3. Capture interface/link state, route table, DHCP options, resolver settings and hop probes; form a segment hypothesis and corroborate apparent traceroute hop loss with end-to-end service measurements; do not mistake ICMP rate limiting for packet loss.
4. Verify TLS certificate chain, SNI, expiry, mTLS trust and proxy boundaries only after basic IP and DNS are confirmed.
5. Propose the smallest reversible remediation and state how it changes routing or name resolution; record rollback and user impact.
6. Rerun identical probes over wired, wireless and VPN contexts as applicable, then check service behavior instead of relying only on ping.

## Local diagnostic commands (examples)

`ipconfig getpacket en0`
`networksetup -getdnsservers Wi-Fi`
`scutil --dns`
`dig +short example.com`
`traceroute example.com`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Never reset network settings or renew leases blindly on a shared/remote machine. DNS success alone does not prove Wi-Fi authentication or Internet reachability.

## Verification hook and acceptance

- Record gateway/resolver/DHCP observations only for relevant layers; for static-IP, VPN and TLS-only cases mark unrelated layers N/A. Redact interface details and identify the authorized target.
- Before/after results from the same host and path demonstrate recovery without breaking another network.
- Root cause and confidence are explicit; unresolved ISP, firewall or device constraints remain BLOCKED.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 27:** Require end-to-end service measurements and corroborating evidence before assigning a failing segment; mark ambiguous hop loss unresolved.
- **R2 — original line 48:** Make applicable path-layer criteria explicit; use an authorized target and redacted interface/resolver output, and document inapplicable layers.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
