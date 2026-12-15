# Crawler budgets and browser source protection

This playbook is a **starting configuration**, not evidence of a deployed
WAF or permission to change a live site. Its scope is an owner-controlled
public web app and API. Inventory the actual hosts, routes, origin, traffic
and Cloudflare plan before enabling enforcement. Prefer the existing CDN/WAF;
do not add a paid service without approval.

## Proposed limits

Measure by request class; the quotas below are **initial engineering choices**
and must be adjusted after baseline traffic is observed. Keep static assets
(`.js`, `.css`, images, fonts, `.glb`, `.wasm`, media), health checks and
webhook deliveries outside the page-view counter. Do **not** exempt static
assets from bandwidth limits or security checks. Use authenticated identity
for API budgets and IP as a secondary bound. Count verified bots only using
provider-verified classification, never a spoofable `User-Agent` string.

| Traffic class | Starting budget | Exceeded action | Counter identity |
| --- | --- | --- | --- |
| Unverified automated / anonymous public page GET | 60 HTML/navigation requests / 10 minutes | `429` with `Retry-After: 600`, monitor repeat offenders | IP + host (with NAT/shared-IP review) |
| Provider-verified search/archival crawler | 300 HTML/navigation requests / 10 minutes; optional origin concurrency cap of 2 | `429` with `Retry-After: 600`; do not block merely for being a bot | Provider-verified bot identity if available; otherwise applicable edge characteristic and logs |
| Normal interactive page browsing | 120 HTML/navigation requests / 10 minutes | Prefer managed challenge or temporary `429` after reviewing shared IP false positives | Session where trustworthy, otherwise IP |
| Public search/list API | 30 requests / minute | `429` with `Retry-After: 60` | Authenticated account/API token, plus IP ceiling |
| Costly export/render/generation API | 10 requests / minute, 100 / day | `429`, plus concurrency and cost ceiling enforced at origin | Authenticated account/API token, plus IP ceiling |
| Failed login / password reset attempts | 5 attempts / 10 minutes | Temporary backoff/`429`; never disclose account existence | Account identifier + IP and device/session signals |

For unauthenticated visitors and unknown automation the distinction is
heuristic; if classification is unavailable, use the **normal browsing**
budget first and add crawler-specific actions only after verified signals.
For verified bots, apply separate rules to avoid accidentally inheriting
strict anonymous thresholds. A crawler budget is an access cap, **not**
permission to retrieve private pages. Deny private routes first regardless
of bot status. `robots.txt` is advisory, not an authorization system.

Cloudflare WAF rule parameters are plan-dependent (time windows, counting
characteristics, response customization and bot signals). Create **separate
rate-limiting rules** for GET page navigation, verified bots, public API and
authentication. Use `cf.client.bot` (known good bot signal), or the verified
bot signal where available. Scope page rules to real page routes and methods;
do not assume every GET is HTML. Exclude `HEAD` and approved SEO checks from
page counts if needed. Supply `Retry-After` only in an action that supports
custom headers, otherwise set it at the enforcing application layer. Record
the actual dashboard configuration and test response; a written quota does
not enforce traffic. The 300/10-min crawler cap and two-origin-request
concurrency limit require separately verified implementation; WAF rate
limits alone do not guarantee concurrent-request control.

The [Worker example](../examples/source-denial-worker.mjs) also contains an
**optional, executable one-minute burst layer**, with a matching
[Wrangler binding example](../examples/wrangler.toml.example): 24 page
navigations/minute/IP, 60 for provider-verified bots/minute/IP where Bot
Management data is available, and 30 public list/search calls/minute/IP.
These bindings are approximate, per Cloudflare location, and **not a strict
global quota**; they are not substitutes for the ten-minute WAF rules,
verified bot policies, or server-side per-account API limits. The Worker
intentionally does not read unverified identity from `User-Agent`, query
strings or forged account headers. If bindings or a trusted connecting IP
are absent, the optional burst checks do not run; enforce rate limits in
the WAF/origin before claiming production protection.

Rollout: (1) observe actual request distribution and shared-IP patterns for
at least 24 hours, (2) start rules in log/managed-challenge mode if supported,
(3) verify good human users, good bots, screen readers and normal video/model
loads, (4) enable temporary mitigation with monitoring and an exception
process, (5) revise thresholds based on 95th/99th percentile and false
positive evidence. Stagger rules to isolate effects. Track 2xx/4xx, 429,
challenge/pass ratio, origin cost, crawler fetches and crawl-indexing impact.
Never put the IP-derived rate limiter only in browser JavaScript.

## Source-delivery boundary

**Anything delivered to a browser can be copied via F12, Network, cache,
`curl`, or proxies**. It cannot be encrypted in a way that executes normally
in the client's browser while remaining secret from that same client.

1. Keep confidential algorithms, project source, secrets, unpublished models
   and raw 3D/design originals private. Expose only the public build and
   minimal API outputs. Enforce ownership/entitlements on the server for
   restricted assets; prevent direct bucket/origin bypass.
2. Disable public production source maps where not required. Private error
   symbolication maps go to restricted storage. Review published HTML/JS,
   inline JSON, CSS, WASM, maps, `.env`, `.git`, source archives, debug routes,
   backup files and cached CDN responses in the **final build**. Minification
   may reduce casual readability, but it does not create confidentiality.
3. Deny known private/development paths at the origin/edge **before** data is
   returned, even for `HEAD` and byte-range requests. Do not place confidential
   files under the publicly served document root in the first place. Use
   `Cache-Control: no-store` on denied/private responses.
4. Optional themed denial: [example Cloudflare Worker](../examples/source-denial-worker.mjs)
   responds `403` with a small self-contained cartoon and the configured Vietnamese denial line when
   an attacker requests a denied source URL. It is a harmless error page,
   not an attempt to overwrite, encrypt, corrupt or trap copied client code.
   It does **not** replace origin authentication, WAF rate limits or build
   inspection. Confirm route mapping and that public `.js/.css/.glb` remain
   accessible before use. Worker code must be deployed to an origin-backed
   Cloudflare route, not placed blindly in front of another Worker.
5. Never sabotage or alter downloaded code, show anti-DevTools popups, disable
   right-click, attack the visitor, or claim the meme prevents downloading
   bytes already shipped to the client. Keep any copyright/preview watermark
   non-obstructive and do not watermark third-party material as exclusively
   owned.

## Required evidence and tests

Record domain, deployment revision, actual WAF rule IDs and action, build
manifest, audience and response headers. Test: a valid first visit and JS
module load; allowed crawler under quota; over-budget crawler/API requests
produce 429 with a measured retry behavior; verified crawler has its own
budget; different accounts and shared-IP visitors remain usable; denied
`.map`, `/.git/config`, `/_private/...`, `.env` and archive URLs return 403
without original bytes on GET/HEAD/Range; direct origin and warmed CDN cannot
bypass denials; malformed encoding and overlapping routes behave safely.
Inspect **actual** final assets with the SEC-SOURCE guard. Only label a check
PASS when its response/log evidence was captured from the target environment.

References: [OWASP Bot Management and Anti-Automation](https://cheatsheetseries.owasp.org/cheatsheets/Bot_Management_and_Anti-Automation_Cheat_Sheet),
[Cloudflare rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/),
[Cloudflare rule parameters](https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/),
[Cloudflare verified bots](https://developers.cloudflare.com/waf/custom-rules/use-cases/allow-traffic-from-verified-bots/),
[Cloudflare Worker rate limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/),
[Cloudflare Worker routes](https://developers.cloudflare.com/workers/configuration/routing/routes/),
and [Vite build source maps](https://vite.dev/config/build-options).
