# GetDesign references for AI Workflow

This is a **source-pinned, read-only reference workflow** for
[`getdesign.md`](https://getdesign.md/) and the related
[`VoltAgent/awesome-design-md`](https://github.com/VoltAgent/awesome-design-md)
GitHub collection.

The public repository has 134 `DESIGN.md` files in the pinned revision
`f263c872e7ca1d41581cfee762df0017ce9018cc`. The analyzed visual
styles are **third-party interpretations**, not official design systems of
the named brands. The library is MIT licensed (Copyright 2026 VoltAgent).
Its MIT text license does not grant rights to brand logos, trademarks or
copyrighted art.

GetDesign itself also exposes an MCP connector for discovery, token export,
images and video-related workflows. That hosted surface requires a user
account and sometimes a Pro subscription. **The code here never activates
MCP, logs into that service, downloads npm packages or incurs paid calls.**

## Browse and inspect the catalog

The pinned offline inventory at [`catalog.json`](catalog.json) contains
slugs and SHA-256 checksums but no design content. To inspect reference
files, clone a local checkout and check out the specific pinned commit:

```bash
git clone https://github.com/VoltAgent/awesome-design-md.git /tmp/aiwf-awesome-design-md
git -C /tmp/aiwf-awesome-design-md checkout --detach f263c872e7ca1d41581cfee762df0017ce9018cc

python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py list
python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py verify --source /tmp/aiwf-awesome-design-md
python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py inspect --source /tmp/aiwf-awesome-design-md --slug vercel
```

The above checks verify the Git revision, MIT attribution and all 134
source file checksums. They do not execute any downloaded source code.

## Reference a design in a different project

```bash
python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py import \
  --source /tmp/aiwf-awesome-design-md \
  --slug vercel \
  --target /path/to/existing-project \
  --dry-run

# Remove --dry-run only after reviewing the proposed file paths:
python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py import \
  --source /tmp/aiwf-awesome-design-md \
  --slug vercel \
  --target /path/to/existing-project
```

This imports to `design-references/vercel.DESIGN.md` and adds
`vercel.SOURCE.md` and `LICENSE-VoltAgent.txt`. It refuses modified files,
symlink destinations, unsafe slugs and an unexpected upstream revision. A
project's canonical `DESIGN.md` is **never overwritten automatically**.

## Required AI Workflow handoff

| Gate | Action | Evidence |
| --- | --- | --- |
| 0 — Orchestrator | Record intent to consult a public third-party style reference, source commit and applicable rights | Spec / source decision |
| 3 — UI/UX | Read reference design and actual project design rules. Extract relevant colors, type, spacing, component behavior, motion and responsive patterns into an **original project-owned** `DESIGN.md` or `03-design.md`. Distinguish observed examples, inferred decisions and project-specific overrides. | Source trace, design decision table, approved direction |
| 5 — Developer | Implement only approved tokens and component patterns in the existing stack. Do not silently copy brand marks, web assets, code or a complete competitor layout. | Scoped diff, actual build and interaction evidence |
| 7 — QA | Capture and review the real UI on desktop/mobile and relevant states, check contrast, focus, readability, density, spacing and responsive behavior against the project rules. | Screenshots, real test logs, explicit PASS/FAIL/BLOCKED |

Design references are inspiration, never a substitute for the project's
approved design direction or the mandatory live screenshot QA gate.
When a reference has old or unverifiable values, inspect the current public
website rather than claiming the listed tokens reflect its present CSS.

## Optional hosted MCP

Official guide: [getdesign.md MCP](https://getdesign.md/mcp).
The provider describes tools such as `search_designs`, `get_design` and
`export_tokens`; connecting an AI client requires a user sign-in.
Provider-hosted catalog, private projects and Pro workflows have separate
access and usage terms. Connect through the provider's published setup and
approve permissions in the host. **Do not place OAuth tokens in Git files
or task evidence.** This repo does not claim MCP activation without a real
authenticated host session and tool smoke test.

Note: [`getdesign.app`](https://www.getdesign.app/) from another developer
is a different service that can extract a design specification from a website
URL using its own agent skill or hosted browser pipeline. It is not the
VoltAgent catalog integrated here.
