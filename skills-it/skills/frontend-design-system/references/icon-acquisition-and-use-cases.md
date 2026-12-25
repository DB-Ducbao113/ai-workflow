# Icon acquisition and use-case playbook

## Required retrieval sequence
1. Inspect `package.json`, lockfile, existing icon imports, `public/assets` and any design-system icon wrapper.
2. Decide icon intent: UI action, navigation, status, category, illustration, or brand mark. Do not use a logo set for generic UI actions.
3. Open the provider's **official** icon gallery; search by meaning (e.g. "navigation menu", "close", "warning"), not by a guessed glyph name.
4. Inspect actual glyph, stroke/filled variants, sizes and license. Check package name and installation command in current official docs. The examples below are starting points, not live-verified version recommendations.
5. Prefer package imports in React; for static sites, download the provider's SVG when license allows, store locally, review/sanitize SVG and attribute if required. Avoid copying markup from untrusted galleries.
6. Use the project's package manager (`npm`, `pnpm`, `yarn`, `bun`) and update its lockfile; never mix package managers arbitrarily.
7. Build a semantic wrapper, test glyph at 16/20/24px, verify keyboard/label/contrast, and inspect the bundle. Keep a provenance record.

## Where to get each family and when to use it

| Family | Get it | Recommended situations | Avoid / caution |
| --- | --- | --- | --- |
| Lucide | https://lucide.dev/icons/ ; React package `lucide-react` | neutral product UI, dashboards, portfolio navigation | do not mix random filled icons into outline-only navigation |
| Heroicons | https://heroicons.com/ ; React package `@heroicons/react` | Tailwind-based apps, compact outline/solid UI | distinguish 20px and 24px variants; avoid inconsistent weights |
| Phosphor | https://phosphoricons.com/ ; React package `@phosphor-icons/react` | expressive products needing multiple weights | choose one weight system, avoid per-component randomness |
| Material Symbols | https://fonts.google.com/icons ; Google Fonts CSS or downloaded SVG | Material-style products needing variable fill/weight | icon font network/loading/privacy implications; choose subset |
| Tabler Icons | https://tabler.io/icons ; React package `@tabler/icons-react` | dashboards, technical apps, dense menus | verify glyph consistency with existing stroke family |
| Iconify | https://iconify.design/ ; `@iconify/react` | discovery and access to specific icon sets | each collection has its own license and style; avoid uncontrolled mixing |
| Remix Icon | https://remixicon.com/ ; package `remixicon` | web apps with coordinated line/filled variants | verify import/CSS strategy and bundle cost |
| Font Awesome | https://fontawesome.com/icons ; official React packages | apps already using FA, broad icon coverage | check free/pro package rights and avoid adding a second family |
| Simple Icons | https://simpleicons.org/ ; package `simple-icons` | technology logos and brand badges | trademark and brand-color rules; not generic UI icons |
| SVG Repo | https://www.svgrepo.com/ ; per-asset SVG download | custom decorative assets when a primary family lacks a glyph | licenses differ per asset; review SVG source and attribution |

## Practical React example — Lucide
Use only after confirming React and choosing Lucide as the primary family:

```sh
npm install lucide-react
```

```tsx
import { Menu, Search, Settings } from "lucide-react";

export function Toolbar() {
  return (
    <nav aria-label="Primary tools">
      <button type="button" aria-label="Open navigation" className="icon-button">
        <Menu size={20} aria-hidden="true" />
      </button>
      <button type="button" aria-label="Search" className="icon-button">
        <Search size={20} aria-hidden="true" />
      </button>
      <button type="button" aria-label="Settings" className="icon-button">
        <Settings size={20} aria-hidden="true" />
      </button>
    </nav>
  );
}
```
This is a visual/semantic illustration, not functional navigation. Production buttons must be wired to real actions; do not ship inert controls. A 20px glyph must have a sufficiently large button target and visible focus state.

## Practical React example — Heroicons
```sh
npm install @heroicons/react
```
```tsx
import { MagnifyingGlassIcon } from "@heroicons/react/24/outline";
export function SearchGlyph() {
  return <MagnifyingGlassIcon className="h-5 w-5" aria-hidden="true" />;
}
```
Do not install Heroicons solely to obtain one glyph when the project already has Lucide.

## Static SVG workflow
1. Download a permitted SVG from the official gallery.
2. Inspect license, file contents, viewBox and embedded references/scripts; sanitize if source is not trusted.
3. Store in `src/assets/icons/` or project convention; prefer build-time SVG component support when already configured.
4. Use `currentColor` for monochrome icons and accessible text/labels for meaning. Decorative SVGs should not duplicate screen-reader output.
5. Document provider, icon name, license, download URL, date and any modifications.

## Decision by location
- Global header/sidebar: one outline family, 18–24px glyphs, clear labels and active states.
- Dense table actions: 16–20px glyphs inside usable click targets; tooltip/label for ambiguity.
- Mobile bottom navigation: 20–24px glyphs, consistent active variant, text labels.
- Status badges: 12–16px icons paired with text and semantic colors.
- Marketing feature cards: 24–32px or purpose-built illustrations, not oversized UI glyphs.
- Social/technology logos: official brand assets or Simple Icons; observe trademark guidelines.
- 3D/immersive HUD: restrained icon family, legible overlays, avoid unnecessary glow and giant controls.

## Required output for any icon choice
```text
Purpose | Existing icon library | Selected provider and exact icon
Official source URL | Retrieval method (package/SVG) | Package version/license
Where used | Size/stroke/variant | Color and states | Accessibility
Why selected | Why alternatives rejected | QA evidence
```

## Prohibitions
Do not fabricate icon names or package APIs; check actual exports. Do not claim a source is free for commercial use without checking its terms. Do not import an entire collection to render one icon. Do not add duplicate menu/settings buttons or change an approved icon style without explicit authorization.
