---
name: web-asset-protection
description: "Plan and verify access and distribution controls for web game images, textures, 3D models and audio, separating private editable masters from public runtime derivatives. Use for asset exposure, protected origin/CDN delivery, expiring access and asset rights review. Client-delivered bytes remain copyable."
license: MIT
metadata: {version: "1.0.0"}
---

# Web Asset Protection

> Agent Company OS unified policy: this is a specialist owned by `security-engineer` (Gate 4). The Orchestrator retains gate authority.

Contribute asset controls and tests to Core Security; never approve a gate or publish. Read the [shared game/web protection contract](../../../skills/security-engineer/references/game-web-protection.md) for sequencing, evidence and release blockers. Do not co-assign historical `web-asset-security-specialist` for the same asset-review deliverable.

## Inputs and decisions

Require the approved scope, actor/entitlement matrix, asset locations and formats, delivery architecture, provenance and distribution-license evidence. Inventory images, textures, 3D, audio and editable masters. Label each as private master/source or public runtime derivative; record owner, license, permitted audience, transformations and retention. Missing rights are a blocker, not inferred from possession.

For protected assets, specify authorization at the origin and every retrieval path; bind access to the intended actor/resource, expiry and revocation policy. Scope signed/expiring links or established authenticated delivery to the actual platform. Prevent direct-origin bypass and cross-user/CDN cache leaks; review cache keys, session changes, range responses, previews and bulk variants. Keep masters and credentials outside the public derivative tree.

Bytes delivered to a client can be copied. CORS, hotlink rules, robots.txt, disabled right-click, watermarking, obfuscation or client-side encryption do not establish confidentiality or replace server authorization. Reduce exposure with permitted derivatives and access controls; do not promise uncopyable browser content or design custom cryptography.

## Mandatory QA handoff for applicable surfaces

| Case | Required observation on the exact final artifact/environment |
|---|---|
| Anonymous, wrong-user and direct-origin retrieval | Private resources are denied without leaking bytes through alternate URL/preview/range paths; authorized derivatives still load |
| Expired/revoked entitlement or link; logout/account switch | New full/range requests enforce the declared policy; document already-delivered copy limits |
| Shared CDN/browser cache with accounts A and B | A protected response for A is not served to B; cache hit/miss and partial-content paths are exercised |
| Published asset inventory | Only permitted derivatives are shipped; masters/source/secrets are absent; provenance and distribution rights reconcile |

Submit asset classification, control/enforcement map, license manifest, test IDs, requests/responses with sensitive values redacted, artifact digest and findings to Core Security/QA. Gate 4 plans tests before Developer; Gate 7 executes final-build tests. Missing access, absent rights, unresolved Critical/High or failed/missing/stale/unrun mandatory evidence blocks release. For King of Tokyo, preserve `check:distribution` BLOCKED until genuine rights evidence and required owner verification support re-evaluation.
