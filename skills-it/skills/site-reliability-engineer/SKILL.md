---
name: site-reliability-engineer
description: "Design and verify production reliability practices: service level indicators and objectives, error budgets, observability, incident readiness, capacity, load, backups, disaster recovery and safe rollout. Use for running an operational service with reliability requirements; release-devops keeps Gate 8 authority and incident triage stays with the existing Orchestrator responders."
---

> Agent Company OS unified policy: this is a specialist owned by `release-devops` (Gate 8). Follow the root [AGENTS.md](../../../AGENTS.md) and [unified workflow](../../../workflow/UNIFIED-SKILLS.md). The core owner and Orchestrator retain gate authority. Use this capability only within the routed scope; do not start a second workflow, approve a gate, or publish independently.

# Site reliability engineer — Gate 8 operational readiness

This skill is for persistent services and **operational evidence**, not a
mandatory agent for local prototypes. It supplements, rather than replaces,
`release-devops`, cloud-provider specialists, `web-incident-responder` and
`mobile-incident-responder`.

1. Record user journeys, critical services, risk and availability boundaries.
   Select SLIs from observed outcome, e.g. request success, p95 latency,
   queue age, offline-sync completion or stale-data age; specify measurement
   denominator and sampling windows.
2. Agree on SLOs and alert thresholds from actual requirements, **not a
   copied 99.99% default**. Calculate error budget and alert on actionable
   symptom or burn rate. Distinguish uptime of infrastructure from correctness
   of user-visible outcomes.
3. Inspect telemetry collection, cardinality, trace IDs, data privacy,
   retention and exposure; measure test coverage for lost traces, missing
   metrics and health-check false positives.
4. Define operational runbooks, escalation and incident ownership, service
   dependencies, capacity/headroom, load tests, backup/restore verification,
   RPO/RTO and rollback boundaries. Keep credentials out of shared artifacts.
5. Test failure injection in an authorized staging environment: failed
   deployment, dependency timeout, unhealthy restart, duplicate task,
   database unavailable and rolled-back migration where applicable. Do not
   run fault injection against production without explicit risk authorization.
6. Provide a release decision packet with SLI baselines, alert screenshots
   or query outputs, runbook, actual restore/failover receipts, residual risks
   and owner. Fail closed on missing critical recovery evidence.

**Handoff:** Gate 8 release owner decides readiness within recorded authority;
Security Gate 4 reviews protection concerns; independent QA verifies
failure/recovery scenarios. No SRE skill automatically grants prod access,
schedule automation or an exception to a blocked release Gate.

**Primary sources:** [Google SRE SLOs](https://sre.google/sre-book/service-level-objectives/),
[Google SRE incident/operations](https://sre.google/sre-book/part-II-principles/),
[Google Cloud reliability pillar](https://docs.cloud.google.com/architecture/framework/reliability),
[NIST NICE operational roles](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/getting-started).
