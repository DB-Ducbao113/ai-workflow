#!/usr/bin/env python3
"""Deterministic contrast checks and token exports for role-based UI palettes.

WCAG relative luminance for opaque sRGB HEX colors. This does not replace
rendered-state, translucency, image-background, or screen-reader audits.
"""
import argparse
import html
import json
from pathlib import Path
import re
import sys

LIBRARY = Path(__file__).resolve().parents[1] / 'references/color-palette-library.json'
HEX = re.compile(r'^#[\da-fA-F]{6}$')
REQUIRED = {
    'background', 'surface', 'surfaceSubtle', 'textPrimary',
    'textSecondary', 'action', 'actionHover', 'onAction',
    'focus', 'borderStrong', 'accent', 'onAccent',
    'accentAlt', 'onAccentAlt', 'chartRunning', 'chartCycling',
    'chartWalking', 'success', 'onSuccess', 'error', 'onError',
}
TEXT_PAIRS = (
    ('textPrimary', 'background'),
    ('textPrimary', 'surface'),
    ('textPrimary', 'surfaceSubtle'),
    ('textSecondary', 'background'),
    ('textSecondary', 'surface'),
    ('textSecondary', 'surfaceSubtle'),
    ('onAction', 'action'),
    ('onAction', 'actionHover'),
    ('onAccent', 'accent'),
    ('onAccentAlt', 'accentAlt'),
    ('onSuccess', 'success'),
    ('onError', 'error'),
)
NONTEXT_PAIRS = (
    ('borderStrong', 'surface'),
    ('focus', 'surface'),
    ('action', 'surface'),
    ('chartRunning', 'surface'),
    ('chartCycling', 'surface'),
    ('chartWalking', 'surface'),
)


def rgb(value):
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise ValueError('Expected opaque #RRGGBB: ' + repr(value))
    return tuple(int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))


def luminance(value):
    r, g, b = rgb(value)
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)


def contrast(a, b):
    lighter, darker = sorted((luminance(a), luminance(b)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def validate(palette):
    result = {'id': palette.get('id'), 'name': palette.get('name'),
              'checks': [], 'errors': []}
    roles = palette.get('roles')
    if not isinstance(roles, dict):
        result['errors'].append('Missing roles object')
        result['pass'] = False
        return result
    missing = REQUIRED - roles.keys()
    extra = roles.keys() - REQUIRED
    if missing:
        result['errors'].append('Missing roles: ' + ', '.join(sorted(missing)))
    if extra:
        result['errors'].append('Unrecognized roles: ' + ', '.join(sorted(extra)))
    for key, value in roles.items():
        if not isinstance(value, str) or not HEX.fullmatch(value):
            result['errors'].append(f'{key}: expected opaque #RRGGBB')
    if result['errors']:
        result['pass'] = False
        return result
    for a, b, threshold, usage in (
        *((x, y, 4.5, 'normal-text') for x, y in TEXT_PAIRS),
        *((x, y, 3.0, 'non-text') for x, y in NONTEXT_PAIRS),
    ):
        value = contrast(roles[a], roles[b])
        ok = value + 1e-10 >= threshold
        result['checks'].append({
            'foreground': a, 'background': b, 'ratio': round(value, 3),
            'minimum': threshold, 'usage': usage, 'pass': ok,
        })
        if not ok:
            result['errors'].append(f'{a} on {b}: {value:.2f}:1 < {threshold}:1')
    result['pass'] = not result['errors']
    return result


def audit(library):
    records = library.get('palettes')
    if not isinstance(records, list) or not records:
        raise ValueError('Palette library must contain a nonempty palettes list')
    ids = [x.get('id') for x in records]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate palette id')
    return {'schema_version': 1, 'palettes': [validate(p) for p in records]}


def css_variables(palette):
    if not validate(palette)['pass']:
        raise ValueError('Refusing CSS export: inaccessible or incomplete palette')
    return ':root {\n' + ''.join(
        f'  --color-{re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()}: {value};\n'
        for name, value in palette['roles'].items()
    ) + '}\n'


def preview_html(library):
    sections = []
    for pal in library['palettes']:
        roles = pal['roles']
        status = validate(pal)
        swatches = ''
        for k, v in roles.items():
            if k not in ('background', 'surfaceSubtle', 'action', 'accent',
                         'accentAlt', 'chartRunning', 'chartCycling', 'chartWalking'):
                continue
            text_color = max(('#171421', '#FFFFFF'), key=lambda ink: contrast(ink, v))
            swatches += (
                f'<div class="swatch" style="background:{v};color:{text_color}">'
                f'<span>{html.escape(k)}</span><code>{v}</code></div>'
            )
        sections.append(f'''
        <section class="palette" style="--bg:{roles['background']};
            --surface:{roles['surface']};--soft:{roles['surfaceSubtle']};
            --ink:{roles['textPrimary']};--muted:{roles['textSecondary']};
            --primary:{roles['action']};--on-primary:{roles['onAction']};
            --peach:{roles['accent']};--on-peach:{roles['onAccent']};
            --mint:{roles['accentAlt']};--on-mint:{roles['onAccentAlt']}">
          <div class="hero"><div class="meta">{html.escape(pal['theme'])}
          · {html.escape(pal['pairing'])} · {len(status['checks'])}/{len(status['checks'])} checked</div>
          <h2>{html.escape(pal['name'])}</h2><p>{html.escape(pal['intent'])}</p>
          <div class="buttons"><button class="primary">Primary action</button>
          <button class="secondary">Secondary action</button></div></div>
          <div class="cards"><div class="card"><div class="label">Sessions</div>
          <div class="stat">24 <small>workouts</small></div><div class="caption">Pastels support, ink leads</div></div>
          <div class="card tinted"><div class="label">Weekly distance</div>
          <div class="stat">42.6 <small>km</small></div><div class="caption">A calm surface for data</div></div>
          <div class="card warm"><div class="label">Personal highlight</div>
          <div class="stat">+12% <small>progress</small></div><div class="caption">Warm colors are accents</div></div></div>
          <div class="swatches">{swatches}</div>
        </section>''')
    return '''<!doctype html><html lang="en"><head><meta charset="UTF-8">
      <meta name="viewport" content="width=device-width,initial-scale=1">
      <title>Agent Company OS — Accessible color combinations</title><style>
      *{box-sizing:border-box}body{margin:0;background:#ecebf0;color:#272434;
      font:15px/1.55 system-ui,sans-serif}main{max-width:1240px;margin:0 auto;
      padding:34px 20px}h1{font-size:28px;letter-spacing:-.04em}
      header{margin-bottom:24px}header p{max-width:70ch;color:#514e5e}
      .palette{background:var(--bg);color:var(--ink);border-radius:24px;
      overflow:hidden;margin:30px 0;box-shadow:0 8px 40px #21193d10}
      .hero{padding:28px 32px 26px}.meta{font:12px/1.6 ui-monospace,monospace;
      text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
      h2{font-size:29px;letter-spacing:-.045em;margin:4px 0}.hero p{margin:0;
      max-width:68ch;color:var(--muted)}.buttons{display:flex;gap:10px;margin-top:23px;
      flex-wrap:wrap}button{cursor:default;font:600 13px system-ui;border-radius:12px;
      padding:11px 18px;border:0}.primary{background:var(--primary);
      color:var(--on-primary)}.secondary{background:var(--peach);
      color:var(--on-peach)}.cards{display:grid;grid-template-columns:
      repeat(3,minmax(0,1fr));gap:13px;padding:0 32px 26px}
      .card{padding:24px;background:var(--surface);border-radius:16px}
      .card.tinted{background:var(--soft)}.card.warm{background:var(--peach);
      color:var(--on-peach)}.label{font-weight:650;font-size:13px}
      .stat{font-size:36px;font-weight:760;letter-spacing:-.06em;margin:14px 0 8px}
      .stat small{font:500 14px system-ui;letter-spacing:0}
      .caption{font-size:12px}.swatches{display:grid;
      grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;
      padding:0 32px 30px}.swatch{height:76px;border-radius:12px;
      padding:9px 12px;border:1px solid #8883;display:flex;
      justify-content:space-between;flex-direction:column;
      font:600 11px/1.3 ui-monospace,monospace}
      .swatch code{font-size:11px;font-weight:500;opacity:.86}
      @media(max-width:720px){main{padding:20px 10px}.hero{padding:20px}
      .cards{grid-template-columns:1fr;padding:0 20px 18px}
      .swatches{grid-template-columns:repeat(2,minmax(0,1fr));padding:0 20px 20px}
      .card{padding:18px}}@media(prefers-reduced-motion:reduce){*{transition:none!important}}
      </style></head><body><main><header><h1>Accessible color combinations</h1>
      <p>Five original, role-based directions. Pastel backgrounds provide
      softness; dark readable text, focused actions and non-color chart
      patterns maintain usability. These samples are not brand prescriptions.</p>
      </header>''' + '\n'.join(sections) + '</main></body></html>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library', type=Path, default=LIBRARY)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--css-palette', type=str)
    parser.add_argument('--css-output', type=Path)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    lib = json.loads(args.library.read_text())
    report = audit(lib)
    failed = [p for p in report['palettes'] if not p['pass']]
    for p in report['palettes']:
        print(f'{p["id"]}: {"PASS" if p["pass"] else "FAIL"} '
              f'{sum(x["pass"] for x in p["checks"])}/{len(p["checks"])} pairs')
        for issue in p['errors']:
            print('  ' + issue)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + '\n')
    if failed:
        print('PALETTE_AUDIT: FAIL')
        return 1
    if args.css_palette:
        p = next((p for p in lib['palettes'] if p['id'] == args.css_palette), None)
        if p is None:
            parser.error('No such palette id: ' + args.css_palette)
        if not args.css_output:
            parser.error('--css-palette requires --css-output')
        args.css_output.parent.mkdir(parents=True, exist_ok=True)
        args.css_output.write_text(css_variables(p))
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        args.preview.write_text(preview_html(lib))
    print('PALETTE_AUDIT: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
