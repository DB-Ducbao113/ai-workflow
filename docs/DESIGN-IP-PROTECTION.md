# Design and source IP protection — mandatory

**Applies to:** every UI/UX demo, HTML prototype, interactive mock, preview,
generated screenshot, design handoff and public web artifact routed through
Agent Company OS. UI/UX owns design treatment (Gate 3); Security owns
exposure/deployment risk (Gate 4); Developer enforces build boundaries
(Gate 5); independent QA verifies the real deliverables (Gate 7).

## Fundamental security limit

A copyright/watermark label is a **notice and provenance cue**, not access
control. A recipient can remove CSS and visible watermarks, take a new
screenshot, inspect the DOM, and save every client-side HTML/CSS/JS bundle
already delivered to their browser. Disabling right click, blocking
DevTools, minifying or obfuscating scripts **does not secure source code**.
Never promise theft prevention from a visible watermark.

## Mandatory before designing

1. **Classify the deliverable:** `private-preview` (owner-only), `public-preview`
   (shareable with source stripped), or `production` (security-reviewed
   deployment). Default to `private-preview` unless explicit permission
   to distribute is recorded. A request to make a design is **not**
   permission to publish the implementation or research source.
2. **Inventory protected assets:** unreleased visual identity, original
   algorithms, internal architecture diagrams, source snippets, credentials,
   signed URLs, private data, datasets, paid assets, customer details, and
   precise internal file paths. Identify the project owner/brand.
3. **Add a persistent watermark to every design preview:** readable project
   identification plus a concise rights notice such as
   `© 2026 AETRON · PRIVATE PREVIEW · NO UNAUTHORIZED COPYING`. Render the notice in
   static HTML/SVG/image **and** screenshot/print exports, including when JS
   is disabled. Do not block reading, focus, interaction, zoom or motion.
   For screenshots, use an additional restrained repeated marking if
   appropriate; verify its visibility at 320/390/1440 px and in print.
   Do not invent legal ownership or registered-trademark claims.
   **Respect existing licenses:** for MIT/Apache/other licensed projects,
   a watermark must not falsely override permissions already granted by
   the repository's license. Wording such as *unauthorized copying
   prohibited* does not prohibit copying permitted by that license.
4. **Keep secrets and proprietary implementations out of any public
   preview.** Public previews use fictitious data, reduced-resolution
   images, placeholder code or a redacted demonstrator. Do not embed
   full source files in script tags, JSON payloads, source maps,
   downloadable ZIPs or unprotected static directories. Copy-to-clipboard
   and download buttons must not expose protected content in public mode.
5. **Enforce server-side protection for restricted originals** where online
   access is needed: authenticated authorization on each request, private
   origin/storage, controlled downloads and suitable cache headers. Use
   expiring links only where supported; never put secrets or permanent
   permissions in frontend bundles. A `file://` private study tool is only
   private while its files and devices remain under authorized control.
6. **Publication gate:** before sharing/push/deploy, verify *the exact final
   output* (not merely source templates) for embedded private code,
   credentials, source maps, internal path strings, and live links to
   sensitive files. Audit the ZIP/package and screenshot exports separately.
   Explicit distribution permission is required; technical PASS alone is
   not publication authorization.
7. **Evidence and QA:** record visibility class, owner watermark,
   source-exposure decision, publish approval, and a real screenshot or
   defensible `NOT_APPLICABLE` reason in `UX_REVIEW.json` under
   `ip_protection`. Do not mark protection PASS from the notice alone.
   Public demos require a negative test proving proprietary source is
   absent in the *generated deliverable*. Fail closed on uncertainty.
8. **Ownership evidence:** retain a dated private original/source snapshot,
   private version history and hashes of the exact delivered design,
   together with a record of who approved distribution. Local hashes and
   timestamps aid internal change tracking but **do not independently
   prove authorship or infringement**. Stronger external timestamps and
   legal remedies are separate processes.
9. **Security escalation for source copying restrictions:** apply the
   [SEC-SOURCE checks](../skills/security-engineer/references/source-code-protection.md)
   to proprietary code, Git remotes, preview bundles and outbound
   model integrations. Git ignore does not undo earlier pushes.
   For full code protection workflows and a portable staged-Git/archive
   preflight, route the
   [source-code-protection-specialist](https://github.com/DB-Ducbao113/ai-workflow/blob/bf52b387867bde27fdae70aa302ed3a5325aa38d/skills-it/skills/source-code-protection-specialist/SKILL.md)
   under the canonical Security Engineer owner.

## Review record example

```json
"ip_protection": {
  "result": "PENDING",
  "classification": "private-preview",
  "watermark": "© 2026 PROJECT · PRIVATE PREVIEW · NO UNAUTHORIZED COPYING",
  "source_handling": "local-only",
  "distribution": "not-authorized",
  "evidence": "",
  "note": "Full source is private; public demo has not been built/approved."
}
```

For a public preview, `source_handling` must be
`excluded-from-deliverable`; for production it must be
`server-protected` or `excluded-from-deliverable`. The visible notice
is required for design previews; production applications require a
project-approved rights notice without making it an obstruction.

## Explicitly prohibited false guarantees

- “Watermark makes source theft impossible.”
- “JavaScript minification prevents copying.”
- “Copyright notice substitutes for private repository permissions.”
- “Source is secure because the browser hides the full code panel.”
- “A public screenshot/demo proves authorized publication.”

For Aetron Algorithm Lab specifically, the private `index.html` embeds
excerpts of current source for study. This is **confidential material** and
must never be uploaded or emailed as a public example. Only a separately
built **redacted** preview may be shared after permission.
