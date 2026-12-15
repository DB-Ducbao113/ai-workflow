// Example Cloudflare Worker: deploy only on an origin-backed route after
// validating your public build and origin access restrictions.
// 60-second burst controls use optional Cloudflare rate-limit bindings.
// Longer per-10-minute limits and account quotas need WAF/origin rules.

const BLOCKED_TOP_LEVEL = /^(?:\.git|\.svn|\.hg|_private|private-build|internal-source|server-src|backups?|secrets?|src)$/i;
const BLOCKED_FILES = /(?:^|\/)(?:\.env(?:[.\/-]|$)|\.npmrc$|\.gitignore$|package(?:-lock)?\.json$|pnpm-lock\.yaml$|yarn\.lock$)/i;
const BLOCKED_EXTENSIONS = /\.(?:map|bak|sql|sqlite|zip|tar|tgz|gz|7z)(?:$|[/?#])/i;

export function isDeniedSourcePath(rawPath) {
  let path = rawPath;
  try {
    // Different HTTP layers may decode the path different numbers of times.
    for (let i = 0; i < 3; i++) {
      const decoded = decodeURIComponent(path);
      if (decoded === path) break;
      path = decoded;
    }
  } catch {
    return true;
  }

  path = path.replace(/\\/g, "/");
  const parts = path.split("/").filter(Boolean);
  if (parts.includes("..") || parts.some((part) => /^\.(?:git|svn|hg)$/i.test(part))) {
    return true;
  }
  return Boolean(
    (parts.length && BLOCKED_TOP_LEVEL.test(parts[0])) ||
    BLOCKED_FILES.test(path) ||
    BLOCKED_EXTENSIONS.test(path)
  );
}

// Count HTML navigations, not the script/style/model requests needed to draw a page.
export function isPageView(request, pathname) {
  if (request.method !== "GET" || pathname.startsWith("/api/")) return false;
  if (/\.[a-z0-9]{2,8}$/i.test(pathname) && !/\.html?$/i.test(pathname)) return false;
  const dest = request.headers.get("sec-fetch-dest") || "";
  const accept = request.headers.get("accept") || "";
  return dest === "document" || accept.includes("text/html") || accept.includes("*/*");
}

async function tooManyRequests(binding, key) {
  // WAF still controls traffic when these optional bindings are not configured.
  if (!binding) return false;
  const { success } = await binding.limit({ key });
  return !success;
}

// Fully static, inline SVG meme. No external requests, scripts or remote images.
export const deniedPage = `<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>403 — Mơ đi cưng!</title>
  <style>
    :root { color-scheme: dark; font-family: system-ui,-apple-system,sans-serif; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; display: grid; place-items: center;
      padding: 28px; background: #111114; color: #f8f6f2; }
    main { width: min(100%,440px); text-align: center; }
    .tag { display: inline-block; padding: 6px 12px; border: 1px solid #524a4a;
      border-radius: 30px; color: #c6c0bb; font-size: 12px; letter-spacing: .09em; }
    svg { width: min(100%,340px); height: auto; display: block; margin: 18px auto 2px; }
    h1 { margin: 8px 0; font-size: clamp(36px,9vw,50px); line-height: 1.15;
      letter-spacing: -.04em; }
    p { color: #bcb5b3; line-height: 1.6; margin: 12px auto; }
    .punchline { color: #f0a39d; font-size: clamp(22px,6vw,28px); font-weight: 800; }
    .small { font-size: 13px; opacity: .75; }
  </style>
</head>
<body><main>
  <div class="tag">403 · PRIVATE SOURCE</div>
  <svg viewBox="0 0 340 285" role="img" aria-labelledby="meme-title">
    <title id="meme-title">Mèo bảo vệ cau mày, cầm một thanh kiếm xốp đồ chơi và bảng cấm lấy mã nguồn</title>
    <ellipse cx="160" cy="266" rx="112" ry="13" fill="#28262a"/>
    <path d="M89 110 L78 40 L133 72 Q169 56 210 75 L257 40 L255 122
      Q268 201 211 233 L120 230 Q65 195 89 110Z" fill="#e5c7a5" stroke="#40353b" stroke-width="7" stroke-linejoin="round"/>
    <path d="M95 94 L91 59 L123 80 M221 82 L249 60 L244 105" fill="#d58f9b"/>
    <path d="M119 130 L151 140 M192 141 L225 129" stroke="#342a2f" stroke-width="8" stroke-linecap="round"/>
    <ellipse cx="139" cy="157" rx="7" ry="10" fill="#29232b"/>
    <ellipse cx="208" cy="157" rx="7" ry="10" fill="#29232b"/>
    <path d="M164 177 L184 177 L175 185Z" fill="#9c5c63"/>
    <path d="M175 185 Q161 201 150 187 M175 185 Q188 201 199 187" fill="none" stroke="#473439" stroke-width="4" stroke-linecap="round"/>
    <path d="M108 178 L66 172 M110 187 L65 193 M239 178 L276 171 M235 188 L274 194" stroke="#6b575b" stroke-width="3" stroke-linecap="round"/>
    <path d="M115 223 Q113 252 97 254 M218 224 Q237 254 252 250" fill="none" stroke="#e5c7a5" stroke-width="20" stroke-linecap="round"/>
    <path d="M252 246 L287 167" stroke="#db5653" stroke-width="11" stroke-linecap="round"/>
    <path d="M289 160 L304 130 L306 181Z" fill="#f0b2b2" stroke="#a95555" stroke-width="4" stroke-linejoin="round"/>
    <path d="M269 210 L301 225" stroke="#a45c52" stroke-width="7" stroke-linecap="round"/>
    <rect x="72" y="225" width="186" height="38" rx="10" fill="#cb4c48" stroke="#f09c91" stroke-width="2"/>
    <text x="165" y="250" font-size="17" text-anchor="middle" font-weight="800" fill="#fff">NO SOURCE FOR YOU</text>
  </svg>
  <h1>Mơ đi cưng!</h1>
  <p class="punchline">Lấy con cac nhé</p>
  <p>Mèo canh cửa đây. Muốn xem mã gốc? Hết vé rồi nha.</p>
  <p class="small">Trang này không có mã nguồn riêng tư để tải xuống.</p>
</main></body></html>`;

export default {
  async fetch(request, env = {}) {
    const url = new URL(request.url);
    if (isDeniedSourcePath(url.pathname)) {
      return new Response(request.method === "HEAD" ? null : deniedPage, {
        status: 403,
        headers: {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "no-store, max-age=0",
          "X-Content-Type-Options": "nosniff",
          "Referrer-Policy": "no-referrer",
          "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
        },
      });
    }

    // Use only Cloudflare's connecting IP header at the trusted edge.
    // Origin auth must additionally enforce per-account quotas for costly APIs.
    const ip = request.headers.get("CF-Connecting-IP");
    const isPublicSearch = request.method === "GET" && /^\/api\/(?:search|list)(?:\/|$)/.test(url.pathname);
    const pageView = isPageView(request, url.pathname);
    if (ip && (isPublicSearch || pageView)) {
      const binding = isPublicSearch
        ? env.PUBLIC_API_BURST_LIMIT
        : request.cf?.botManagement?.verifiedBot === true
          ? env.VERIFIED_BOT_BURST_LIMIT
          : env.PAGE_BURST_LIMIT;
      const bucket = isPublicSearch ? "search" : "page";
      if (await tooManyRequests(binding, `${bucket}:${url.host}:${ip}`)) {
        return new Response("Quá nhiều yêu cầu. Vui lòng thử lại sau.", {
          status: 429,
          headers: {
            "Content-Type": "text/plain; charset=utf-8",
            "Cache-Control": "no-store",
            "Retry-After": "60",
            "X-Content-Type-Options": "nosniff",
          },
        });
      }
    }

    return fetch(request);
  },
};
