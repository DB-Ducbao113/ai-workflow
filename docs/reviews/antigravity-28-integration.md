# Antigravity-informed specialist integration — 28 reviewed skills

This document records the source release, QA scope and limitations for 28 new AI Workflow specialist instructions adapted from concepts in [rmyndharis/antigravity-skills](https://github.com/rmyndharis/antigravity-skills). The source is pinned at commit `d6dfedefb4b137ed2b06ac17dda7c22e66182ab7`. License notices and SHA-256 source locks are included with each added specialist in its domain pack.

## Verified scope

- **Published specialist source:** 28 newly authored skills in seven existing packs. Total: **99 specialists**, plus 10 core roles and 9 tools; no additional orchestrators.
- **Independent document and provenance review:** 28/28 PASS. The first review recorded 55 substantive findings; 55/55 were addressed and then independently re-reviewed against exact published skill bytes and manifest SHA.
- **Source link corrections:** 84 canonical workflow links repaired in pack source documents.
- **Local QA:** 28/28 representative local mechanism smokes PASS (190 assertions); two skills exercised in real desktop/mobile Chrome; 4 Flutter widget tests PASS and an isolated iOS Simulator app was launched.
- **Full provider/production end-to-end:** **BLOCKED (28/28)**. Source-review PASS or synthetic/local fixture PASS is **not** certification of operational safety in live PostgreSQL, Terraform, Kubernetes, GitOps, billing, authentication, model evaluations, or a user application.

## Pinned pack release commits

| Pack | Added | Total pack specialists | Pinned commit |
| :--- | ---: | ---: | :--- |
| [`ai-research`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/ai-research) | 3 | 13 | `13f419a508a8` |
| [`backend-data`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/backend-data) | 5 | 9 | `146e1e5ed0e1` |
| [`cloud`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/cloud) | 7 | 12 | `b8debfa1e840` |
| [`dev`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/dev) | 6 | 10 | `539ea1f2fee0` |
| [`mobile`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/mobile) | 1 | 8 | `52961a219941` |
| [`security`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/security) | 4 | 7 | `9ac0ec1ecd39` |
| [`web`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/web) | 2 | 23 | `7e96933c8af2` |

## Independent source-review index

| New specialist | Pack | Issues corrected | Review |
| :--- | :--- | ---: | :--- |
| [`api-contract-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/146e1e5ed0e11245e095d724f791a74843f41dd9/skills-it/skills/api-contract-engineer/SKILL.md) | `backend-data` | 2 | PASS |
| [`postgresql-performance-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/146e1e5ed0e11245e095d724f791a74843f41dd9/skills-it/skills/postgresql-performance-engineer/SKILL.md) | `backend-data` | 2 | PASS |
| [`schema-migration-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/146e1e5ed0e11245e095d724f791a74843f41dd9/skills-it/skills/schema-migration-engineer/SKILL.md) | `backend-data` | 2 | PASS |
| [`event-driven-systems-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/146e1e5ed0e11245e095d724f791a74843f41dd9/skills-it/skills/event-driven-systems-engineer/SKILL.md) | `backend-data` | 2 | PASS |
| [`data-pipeline-quality-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/146e1e5ed0e11245e095d724f791a74843f41dd9/skills-it/skills/data-pipeline-quality-engineer/SKILL.md) | `backend-data` | 3 | PASS |
| [`threat-modeling-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/9ac0ec1ecd39d4d0d1f8fad0029d0804cf762b46/skills-it/skills/threat-modeling-engineer/SKILL.md) | `security` | 1 | PASS |
| [`software-supply-chain-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/9ac0ec1ecd39d4d0d1f8fad0029d0804cf762b46/skills-it/skills/software-supply-chain-engineer/SKILL.md) | `security` | 2 | PASS |
| [`identity-secrets-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/9ac0ec1ecd39d4d0d1f8fad0029d0804cf762b46/skills-it/skills/identity-secrets-engineer/SKILL.md) | `security` | 2 | PASS |
| [`container-platform-security-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/9ac0ec1ecd39d4d0d1f8fad0029d0804cf762b46/skills-it/skills/container-platform-security-engineer/SKILL.md) | `security` | 2 | PASS |
| [`repository-topology-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/repository-topology-engineer/SKILL.md) | `dev` | 2 | PASS |
| [`clean-refactoring-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/clean-refactoring-engineer/SKILL.md) | `dev` | 2 | PASS |
| [`automated-test-strategist`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/automated-test-strategist/SKILL.md) | `dev` | 1 | PASS |
| [`ci-pipeline-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/ci-pipeline-engineer/SKILL.md) | `dev` | 2 | PASS |
| [`safe-shell-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/safe-shell-engineer/SKILL.md) | `dev` | 2 | PASS |
| [`developer-experience-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/539ea1f2fee05e4fa6b7b445dec95e754bd1f860/skills-it/skills/developer-experience-engineer/SKILL.md) | `dev` | 2 | PASS |
| [`retrieval-rag-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/13f419a508a8a00f14cff2f89260bd39a03473d7/skills-it/skills/retrieval-rag-engineer/SKILL.md) | `ai-research` | 2 | PASS |
| [`llm-evaluation-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/13f419a508a8a00f14cff2f89260bd39a03473d7/skills-it/skills/llm-evaluation-engineer/SKILL.md) | `ai-research` | 1 | PASS |
| [`ai-context-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/13f419a508a8a00f14cff2f89260bd39a03473d7/skills-it/skills/ai-context-engineer/SKILL.md) | `ai-research` | 2 | PASS |
| [`visual-regression-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/7e96933c8af2fc96b8f779ea8ca534eea621f0c0/skills-it/skills/visual-regression-engineer/SKILL.md) | `web` | 2 | PASS |
| [`web-design-system-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/7e96933c8af2fc96b8f779ea8ca534eea621f0c0/skills-it/skills/web-design-system-engineer/SKILL.md) | `web` | 3 | PASS |
| [`mobile-release-quality-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/52961a21994163ccbdbb96cb754b399de79d0f47/skills-it/skills/mobile-release-quality-engineer/SKILL.md) | `mobile` | 2 | PASS |
| [`network-diagnostics-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/network-diagnostics-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`infrastructure-as-code-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/infrastructure-as-code-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`kubernetes-platform-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/kubernetes-platform-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`gitops-deployment-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/gitops-deployment-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`distributed-observability-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/distributed-observability-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`incident-slo-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/incident-slo-engineer/SKILL.md) | `cloud` | 2 | PASS |
| [`cloud-cost-engineer`](https://github.com/DB-Ducbao113/ai-workflow/blob/b8debfa1e8407891d30be5451226ea323cd70bb1/skills-it/skills/cloud-cost-engineer/SKILL.md) | `cloud` | 2 | PASS |

## Acceptance boundaries

- The independently verified source report covers content, correctness of examples/guardrails, SHA, gate ownership, links, upstream attribution and licensing. Source skills do not install provider runtimes or credentials.
- 55/55 initial reviewer findings were corrected; a post-remediation checker compared the exact SKILL.md text and cited line excerpts, installed copies, source locks and manifest digests.
- If an agent cannot run a required provider test for an authorized task, it must record BLOCKED/NOT_RUN, not infer successful production deployment.
- The original full reviewer reports and runtime screenshots/logs were retained only in the private local QA workspace. They are **not** published to this source repository because they include machine-specific evidence and provider limitations.
- See [`antigravity-28-verification.json`](antigravity-28-verification.json) for the machine-readable skill IDs, SHA-256 values, release commits and exact review category counts.
