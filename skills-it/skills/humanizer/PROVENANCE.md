# Imported Humanizer provenance and security review

- Upstream: https://github.com/blader/humanizer
- Reviewed commit: `a7d8ee075f06e624024beac0d4485b179a5e16ab` (Git HEAD on 2026-12-14).
- Upstream root `SKILL.md` SHA-256: `27056f29f711f28d4f397cb2d8df448f96fac1fa52d1cf90da4feee17690ff62`.
- Copied file: `references/upstream-humanizer.md` (byte-identical, not modified).
- License: MIT, copyright (c) 2025 Siqi Chen. Original `LICENSE` is copied unchanged.
- Managed standalone install: `/skills/humanizer/SKILL.md` and `/skills/humanizer/LICENSE` (byte-identical to original Git files).

## Reviewed exposure

Upstream contains one Markdown-only skill prompt with 26 language/editing patterns. Its default scope is English prose. It makes no network requests, does not require secrets, runtime tools, hooks or elevated permissions. It includes links in reference examples and an option for editors to supply concrete facts; local integration requires separately verified evidence for any added fact.

The upstream repository also contains plugin manifests, CI, package metadata and a Python package validator. These were inventoried but were **not installed or executed**. Only the reviewed Markdown skill and MIT license were copied. No `npx`/plugin manager, remote code, new MCP server or lifecycle hook was run.

## Scope and revalidation

The standalone skill provides the upstream default instructions. The local Agent Company OS adapter (`SKILL.md`) adds fact-preserving Vietnamese report handling and defers all gate decisions to the owning roles. Future upgrades require reviewing the new commit, comparing the imported Markdown and license, scanning any newly added scripts/hooks, and rerunning registry and document checks before replacing this pinned copy.
