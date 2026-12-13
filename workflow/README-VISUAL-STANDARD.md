# README visual standard — GFM tables and directed arrows

Applies to the main README and ten source-pack READMEs. It supplements the
UI/UX design gate, rather than altering other product UI or spreadsheet rules.

AI Workflow architecture pattern: every README displays a 1920x960 system
dashboard first, with four grounded stages and three supporting layers.
The arrowheads indicate stage direction; cross-cutting control layers do not
pretend to represent real-time service health. A reproducible Pillow renderer
lives in `scripts/render-readme-architecture.py`. Retain the original editable
Mermaid workflow inside an expandable technical-details section after the
image; an architecture must never become an inaccessible image alone.

## One GitHub Markdown table system

- Native GitHub-Flavored Markdown tables, no inline HTML styling or screenshot
  tables: GitHub themes control color, responsiveness and contrast.
- Bold Title Case headers with precisely one space on each side of each cell.
  Separator: left aligned for text, right aligned only for quantities.
- First content column bold (capability, use case, specialist, role or category).
  Keep descriptions normal weight. Keep direct SKILL.md source links.
- Every source pack has the same three tables: Capability / Contribution,
  Use case / Recommended skill, Specialist / Focus / Primary gate.
- Main has four tables: Capability / What it delivers, Pack / Focus / Skills /
  Install, Gate / Core role / Primary responsibility, Work type / Evidence
  required before PASS. Right-align only the numeric Skills count.
- The separator must be immediately followed by a real data row. Blank lines
  between them break GitHub Markdown rendering even if a parser sees the header.
- No invented metrics, owner approval, statuses or fake visual badges.

## Directional arrows and diagrams

- An arrow must represent genuine direction (sequence, dependency, camera path
  or foreign-key relationship). Do not turn a static chart, background grid,
  neutral border or purely decorative line into an arrow.
- All PNG illustration connectors share one geometry: solid line width 3 px,
  filled triangular head 9–10 px long with half-width 4–5 px. In 18 px gaps
  use 2 px shaft and 6 px head. Final segment longer than head by at least
  2 px. At GitHub thumbnail width, the head must still be legible.
- The arrow starts clear of the origin node and ends 6–10 px before the
  destination boundary. Do not cross text, card outlines or unrelated
  connections; do not join independent edges without a junction symbol.
- Arrows in an entity relationship diagram must align with the real foreign
  key and show its name; arrows in a code dependency graph terminate *outside*
  node borders. Avoid linework that suggests circular dependencies when none
  are intended.
- Source pack Mermaid uses exactly four nodes A to D, left-to-right, with
  separate node declarations and the three edges A to B, B to C, C to D.
  The main Mermaid uses a top-down decision with explicit Yes/No direction
  and a deliberate bidirectional core/specialist collaboration link.
- Timeline arrows show increasing time/order only; they never cross frame
  thumbnails or imply a cut effect that is not present.

## Required visual and automation checks

1. Render 1600x540 PNGs. Examine the full-resolution flow and a scaled
   contact sheet; inspect text alignment, overlapping labels and arrowheads.
2. Update the SHA-256 and arrow inventory in the visual-audit.json alongside
   the PNGs *only after actual image review*. A passing hash check proves
   reviewed bytes, not a user's aesthetic approval.
   Architecture diagrams have a separate architecture-audit.json with
   source-derived four-stage and three-control-layer records and image hashes.
3. Run the README visual validator, source pack/registry validators,
   GitHub Markdown rendering checks and the full core regression suite.
4. Confirm GitHub shows **all table body rows** and that the rendered
   diagram direction is unambiguous. Visual screenshot review is mandatory.
5. Pack README commits must advance the matching pinned SHA in the core
   catalog. Preserve unrelated local worktrees, and never push work outside
   the authorized documentation/artwork scope.
