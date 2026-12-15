# Source Code Protection — Security Gate 4 and post-integration verification

Use whenever an owner wants to prevent unauthorized copying, cloning,
distribution or leakage of algorithms, source, design originals or private
research. This is an **information-disclosure and access-control** problem,
not a CSS/copyright notice problem.

For executable audits, standalone source-guard policy and the full
platform/incident playbooks, use the registered
[Source Code Protection Specialist](https://github.com/DB-Ducbao113/ai-workflow/blob/bf52b387867bde27fdae70aa302ed3a5325aa38d/skills-it/skills/source-code-protection-specialist/SKILL.md).
This Security reference remains the canonical SEC-SOURCE gate summary;
the specialist supplies scoped evidence, never independent gate authority.

## Assets and trust boundary

Protect Git history, original algorithms, server implementation, source
maps, frontend bundles, HTML/ZIP previews, internal prompt/context dumps,
research figures, credentials, models and unreleased designs. Consider
developers, collaborators, third-party agents, CDN/cache providers,
authenticated viewers, public Git users and anyone who has received a
copy. A file already delivered to a client can be retained by that client.

| Threat | Mandatory defensive control | Security verification |
| --- | --- | --- |
| Public cloning of proprietary code | **Private repository before adding source**, least-privilege access, MFA, collaborator review | Query current remote visibility and access controls |
| Accidental leak on commit/push | Scan **staged Git blobs**, fail closed for private files/secrets; require verified private push destination | Force-add private file, inject synthetic key and test public/unknown remote |
| Local hook bypass | GitHub branch/ruleset server checks and secret push protection where supported | Independently verify protected rules and rejected PR/push |
| Leaked secrets | High-confidence local scan plus dedicated secret scanning and vault/rotation policy | Inject synthetic credentials; check rotation if a real secret was previously exposed |
| Proprietary code in public bundle | Build separate public derivative; keep feasible secret logic server-side, never in JS/source maps or embedded JSON | Inspect actual HTML, JS, sourcemaps, models, ZIP, CDN responses |
| Insecure private asset serving | Per-request authorization, private origin/buckets, scoped expiry, safe caching | Test unauthorized, revoked, expired and cache-hit access |
| Agents or logs exporting source | Limit connector scopes/recipients; minimize/redact prompts, telemetry, crash logs and screenshots | Review actual outgoing payload and logs |
| Unauthorized design reuse | Copyright/licensing notices, provenance records, contracts where applicable | Preserve private originals; hashes alone do not prove authorship |

## Priority

**P0:** Stop publishing proprietary source to public repositories and
removing private material from shareable outputs. Moving a parent GitHub
repository to private does **not** retract existing copies, public forks
or clones. Do not claim confidentiality restored retroactively.

**P1:** Local commit/push guard, remote visibility check, server-managed
repo permissions, branch rulesets and provider-supported secret push
protection. Local hooks are bypassable and can be disabled.

**P2:** Keep originals private, produce redacted screenshots/demos,
protect authenticated originals server-side; inspect final responses
and bundles for leaks, not only templates.
For compiled Flutter mobile releases, consider the officially
supported `--obfuscate --split-debug-info=<private-symbol-dir>` build
options, test crash symbolication, and retain the symbol files only
in private storage. This raises reverse-engineering cost but cannot
make shipped mobile algorithms impossible to extract. It is not
supported as a blanket protection for browser-delivered JavaScript.

**P3:** Visible non-obstructive watermark, licensed notices, original
hash/version/delivery ledger and incident-response records.

## SEC-SOURCE acceptance checks

- **SEC-SOURCE-01:** Inventory originals and distribution targets; record
  classification (private, redacted, public, production).
- **SEC-SOURCE-02:** Confirm remote visibility from provider API at
  check time; private-only policy rejects public, unknown and offline.
- **SEC-SOURCE-03:** Scan real staged blobs; test `git add -f` of private
  assets, changed worktree after staging and synthetic high-confidence keys.
- **SEC-SOURCE-04:** Test provider-side merge/push protection independently
  of the developer's local Git hooks.
- **SEC-SOURCE-05:** Inspect final shareable outputs for originals,
  embedded source, source maps, credentials, private paths and bundles.
- **SEC-SOURCE-06:** For hosted originals, test unauthorized/revoked/
  expired access and cache behavior.
- **SEC-SOURCE-07:** Record publication approval and private originals.
  Unresolved past public exposure is an explicit blocker to claiming
  complete source confidentiality.

GitHub secret push protection addresses supported credential patterns,
not arbitrary proprietary algorithms. Copyright and DRM-style UI
tricks cannot stop extraction of client-delivered source. Do not add
fake anti-DevTools measures, block right-click or rely on obfuscation.

For public websites that also need limited crawler access, apply the
[web bot/source access policy](https://github.com/DB-Ducbao113/ai-workflow/blob/bf52b387867bde27fdae70aa302ed3a5325aa38d/skills-it/skills/web-asset-security-specialist/references/bot-and-source-access.md).
It includes distinct rate ceilings for verified bots, page browsing and
API clients, plus a sample `403` cartoon denial page for genuinely private
source URLs. Its themed Vietnamese denial response is an optional presentation detail:
it cannot replace server-side source confidentiality or change bytes
already downloaded by a browser.

## Aetron implementation reference

The owner-controlled Aetron checkout implements
`security/source_protection.py` with local Git hooks, a private-only
remote rule and negative tests; the offline Algorithm Lab maintains
a separate redacted public preview. Installing this skill elsewhere
does not activate that project's hooks.

Use root-owned authorization to change GitHub visibility, permissions,
rulesets or history; no automatic destructive rewrite, collaborator
revocation or force push.

### Official sources

- [GitHub repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)
- [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
- [GitHub repository rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
- [OWASP web source and information leakage](https://wstg.owasp.org/latest/05-Information_Gathering/05-Review_Web_Page_Content_for_Information_Leakage/)
- [Flutter Dart code obfuscation](https://docs.flutter.dev/deployment/obfuscate)
- [Design IP protection policy](../../../docs/DESIGN-IP-PROTECTION.md)
