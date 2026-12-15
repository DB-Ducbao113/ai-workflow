/* Color Studio engine: pure, deterministic, zero external dependencies.
 * sRGB contrast follows WCAG 2.x; OKLab interpolation uses Björn Ottosson's
 * published transform. The engine does not claim full rendered WCAG coverage.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.ColorEngine = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const clamp = (value, min, max) => Math.min(max, Math.max(min, Number(value) || 0));
  const hue = (number) => ((Number(number) % 360) + 360) % 360;
  const round = (x) => Math.round(x);
  const validHex = (value) => /^#[0-9a-f]{6}$/i.test(value);

  function normalizeHex(value) {
    if (typeof value !== "string") throw new TypeError("Color must be a string");
    const hex = value.trim();
    if (/^#[0-9a-f]{3}$/i.test(hex)) {
      return "#" + hex.slice(1).split("").map(x => x + x).join("").toUpperCase();
    }
    if (!validHex(hex)) throw new Error("Expected #RGB or #RRGGBB");
    return hex.toUpperCase();
  }

  function hexToRgb(hex) {
    const c = normalizeHex(hex);
    return [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  }
  function rgbToHex(r, g, b) {
    return "#" + [r, g, b].map(x => round(clamp(x, 0, 255)).toString(16).padStart(2, "0")).join("").toUpperCase();
  }
  function rgbToHsl(hex) {
    const [r, g, b] = hexToRgb(hex).map(x => x / 255);
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    const d = max - min, l = (max + min) / 2;
    if (!d) return [0, 0, l * 100];
    const s = d / (1 - Math.abs(2 * l - 1));
    let h;
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    return [hue(h * 60), s * 100, l * 100];
  }
  function hslToHex(h, s, l) {
    const hh = hue(h), ss = clamp(s, 0, 100) / 100, ll = clamp(l, 0, 100) / 100;
    const a = ss * Math.min(ll, 1 - ll);
    const f = n => {
      const k = (n + hh / 30) % 12;
      return 255 * (ll - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)));
    };
    return rgbToHex(f(0), f(8), f(4));
  }
  const linear = x => {
    const v = x / 255;
    return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  };
  const gamma = x => x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055;
  function luminance(hex) {
    const [r, g, b] = hexToRgb(hex).map(linear);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
  function contrast(a, b) {
    const x = luminance(a), y = luminance(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }
  function onColor(background) {
    const white = contrast("#FFFFFF", background);
    const ink = contrast("#171421", background);
    if (white >= 4.5 && white >= ink) return "#FFFFFF";
    if (ink >= 4.5) return "#171421";
    // Dark decorative ink is not black; on mid-luminance surfaces it can
    // narrowly miss AA even though actual black satisfies the WCAG floor.
    return "#000000";
  }
  function ensureContrast(initial, against, minimum = 3) {
    let hex = normalizeHex(initial);
    if (contrast(hex, against) >= minimum) return hex;
    const [h, s, l] = rgbToHsl(hex);
    const towardLight = contrast("#FFFFFF", against) > contrast("#171421", against);
    for (let step = 1; step <= 100; step++) {
      const candidate = hslToHex(h, s, towardLight ? l + step : l - step);
      if (contrast(candidate, against) >= minimum) return candidate;
    }
    return towardLight ? "#FFFFFF" : "#171421";
  }
  const harmonyOffsets = {
    analogous: [-28, 0, 28],
    complementary: [0, 180],
    split: [0, 150, 210],
    triadic: [0, 120, 240],
    tetradic: [0, 60, 180, 240],
    monochromatic: [0, 0, 0]
  };
  function harmony(base, mode) {
    const offsets = harmonyOffsets[mode];
    if (!offsets) throw new Error("Unknown color harmony mode: " + mode);
    return offsets.map(o => hue(base + o));
  }
  function tones(hex, count = 10) {
    const [h, s] = rgbToHsl(hex);
    return Array.from({ length: count }, (_, i) => hslToHex(h, s, 96 - i * (88 / (count - 1))));
  }
  function toLab(hex) {
    const [r, g, b] = hexToRgb(hex).map(linear);
    const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [
      0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
      1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
      0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    ];
  }
  function fromLab(L, a, b) {
    const ll = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
    const mm = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
    const ss = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3;
    const r = +4.0767416621 * ll - 3.3077115913 * mm + 0.2309699292 * ss;
    const g = -1.2684380046 * ll + 2.6097574011 * mm - 0.3413193965 * ss;
    const bb = -0.0041960863 * ll - 0.7034186147 * mm + 1.7076147010 * ss;
    return rgbToHex(gamma(Math.max(0, r)) * 255, gamma(Math.max(0, g)) * 255, gamma(Math.max(0, bb)) * 255);
  }
  function mix(a, b, percent, method = "oklab") {
    const t = clamp(percent, 0, 100) / 100;
    if (t === 0) return normalizeHex(a);
    if (t === 1) return normalizeHex(b);
    if (method === "srgb") {
      const ca = hexToRgb(a), cb = hexToRgb(b);
      return rgbToHex(...ca.map((v, i) => v + (cb[i] - v) * t));
    }
    if (method !== "oklab") throw new Error("Unknown interpolation mode");
    const ca = toLab(a), cb = toLab(b);
    return fromLab(...ca.map((v, i) => v + (cb[i] - v) * t));
  }

  const rolePairs = [
    ["textPrimary", "background", 4.5], ["textPrimary", "surface", 4.5],
    ["textPrimary", "surfaceSubtle", 4.5],
    ["textSecondary", "background", 4.5], ["textSecondary", "surface", 4.5],
    ["textSecondary", "surfaceSubtle", 4.5],
    ["onAction", "action", 4.5], ["onAction", "actionHover", 4.5],
    ["onAccent", "accent", 4.5], ["onAccentAlt", "accentAlt", 4.5],
    ["onSuccess", "success", 4.5], ["onError", "error", 4.5],
    ["borderStrong", "surface", 3], ["focus", "surface", 3],
    ["action", "surface", 3], ["chartRunning", "surface", 3],
    ["chartCycling", "surface", 3], ["chartWalking", "surface", 3]
  ];
  function audit(roles) {
    return rolePairs.map(([foreground, background, minimum]) => {
      const value = contrast(roles[foreground], roles[background]);
      return { foreground, background, minimum, ratio: value, pass: value >= minimum };
    });
  }
  function generate(options) {
    const h = hue(options.hue), sat = clamp(options.saturation, 12, 100);
    const vividness = clamp(options.pastel, 0, 100);
    const brightness = clamp(options.brightness, 16, 75);
    const dark = options.theme === "dark";
    const harmonics = harmony(h, options.harmony || "split");
    const h2 = harmonics[1] === undefined ? hue(h + 150) : harmonics[1];
    const h3 = harmonics[2] === undefined ? hue(h + 210) : harmonics[2];
    const background = hslToHex(h, dark ? 12 : 30 - vividness * .18, dark ? 10 : 97);
    const surface = dark ? hslToHex(h, 14, 15) : "#FFFFFF";
    const surfaceSubtle = hslToHex(h, dark ? 18 : 40 - vividness * .15, dark ? 21 : 92 + vividness * .03);
    const ink = dark ? hslToHex(h, 24, 96) : hslToHex(h, 24, 13);
    const subtleInk = dark ? hslToHex(h, 15, 80) : hslToHex(h, 15, 36);
    const action = hslToHex(h, sat, dark ? 72 - (brightness - 40) * .5 : brightness);
    const actionOn = onColor(action);
    const [ah, as, al] = rgbToHsl(action);
    const actionHover = ensureContrast(
      hslToHex(ah, as, al + (actionOn === "#FFFFFF" ? -7 : 7)),
      actionOn, 4.5
    );
    const accent = hslToHex(h2, 42 - vividness * .16, dark ? 78 : 84 + vividness * .08);
    const accentAlt = hslToHex(h3, 40 - vividness * .13, dark ? 80 : 83 + vividness * .08);
    const chartRunning = ensureContrast(hslToHex(h, Math.max(45, sat), dark ? 74 : 37), surface, 3);
    const chartCycling = ensureContrast(hslToHex(h2, 55, dark ? 75 : 34), surface, 3);
    const chartWalking = ensureContrast(hslToHex(h3, 57, dark ? 76 : 34), surface, 3);
    const roles = {
      background, surface, surfaceSubtle,
      textPrimary: ink,
      textSecondary: ensureContrast(subtleInk, surfaceSubtle, 4.5),
      action, actionHover, onAction: actionOn,
      focus: ensureContrast(hslToHex(h, 64, dark ? 76 : 39), surface, 3),
      borderStrong: ensureContrast(hslToHex(h, 15, dark ? 66 : 50), surface, 3),
      accent, onAccent: onColor(accent),
      accentAlt, onAccentAlt: onColor(accentAlt),
      chartRunning, chartCycling, chartWalking,
      success: dark ? "#B6E0C6" : "#206448",
      onSuccess: dark ? "#234633" : "#FFFFFF",
      error: dark ? "#F9C6C9" : "#A82D47",
      onError: dark ? "#612C36" : "#FFFFFF"
    };
    // A uniform action should not silently fail to contrast with a surface.
    roles.action = ensureContrast(roles.action, surface, 3);
    roles.onAction = onColor(roles.action);
    roles.actionHover = ensureContrast(roles.actionHover, roles.onAction, 4.5);
    const result = audit(roles);
    for (const check of result) {
      if (check.pass) continue;
      if (check.foreground === "textSecondary") roles.textSecondary = ensureContrast(roles.textSecondary, check.background, 4.5);
      if (check.foreground === "onAccent") roles.onAccent = onColor(accent);
      if (check.foreground === "onAccentAlt") roles.onAccentAlt = onColor(accentAlt);
      if (check.foreground === "action" && check.background === "surface") roles.action = ensureContrast(roles.action, surface, 3);
    }
    return roles;
  }
  function css(roles) {
    return ":root {\n" + Object.entries(roles)
      .map(([key, value]) => "  --color-" + key.replace(/[A-Z]/g, x => "-" + x.toLowerCase()) + ": " + normalizeHex(value) + ";")
      .join("\n") + "\n}\n";
  }
  return {
    clamp, hue, normalizeHex, hexToRgb, rgbToHex, rgbToHsl, hslToHex, luminance, contrast,
    onColor, ensureContrast, harmonyOffsets, harmony, tones, toLab, fromLab, mix,
    rolePairs, audit, generate, css
  };
});
