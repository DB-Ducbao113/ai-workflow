// Run with `node --test .../source-denial-worker.test.mjs` on Node 18+.
import assert from "node:assert/strict";
import test from "node:test";
import worker, { deniedPage, isDeniedSourcePath, isPageView } from "./source-denial-worker.mjs";

test("blocks private paths, archives, maps, encoded and traversal paths", () => {
  for (const path of [
    "/.git/config", "/.git%2fconfig", "/%252eenv", "/src/main.ts",
    "/_private/algorithm.js", "/internal-source/data", "/assets/app.js.map",
    "/backups/db.sql", "/bundle.zip", "/../../secrets/app.js", "/%zz",
  ]) assert.equal(isDeniedSourcePath(path), true, path);
});

test("normal app assets and routes remain accessible", () => {
  for (const path of [
    "/", "/index.html", "/assets/main.js", "/styles.css", "/assets/model.glb",
    "/static/logo.svg", "/api/search", "/.well-known/security.txt",
  ]) assert.equal(isDeniedSourcePath(path), false, path);
});

test("denied source returns 403 with safe meme and no confidential content", async () => {
  const response = await worker.fetch(new Request("https://example.test/.git/config"));
  assert.equal(response.status, 403);
  assert.match(response.headers.get("cache-control"), /no-store/);
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  const body = await response.text();
  assert.match(body, /Mơ đi cưng!/);
  assert.match(body, /Lấy con cac nhé/);
  assert.match(deniedPage, /NO SOURCE FOR YOU/);
});

test("HEAD is denied without delivering a body", async () => {
  const response = await worker.fetch(new Request("https://example.test/.env", { method: "HEAD" }));
  assert.equal(response.status, 403);
  assert.equal(await response.text(), "");
});

test("public assets are passed to the origin unchanged", async () => {
  const originalFetch = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (request) => {
    calls.push(request.url);
    return new Response("origin asset", { status: 200 });
  };
  try {
    const response = await worker.fetch(new Request("https://example.test/assets/main.js"));
    assert.equal(await response.text(), "origin asset");
    assert.deepEqual(calls, ["https://example.test/assets/main.js"]);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("counts only page navigations, not assets or background requests", () => {
  const req = (url, accept = "text/html") => new Request(url, { headers: { accept } });
  assert.equal(isPageView(req("https://example.test/blog"), "/blog"), true);
  assert.equal(isPageView(req("https://example.test/about.html"), "/about.html"), true);
  assert.equal(isPageView(req("https://example.test/assets/app.js"), "/assets/app.js"), false);
  assert.equal(isPageView(req("https://example.test/model.glb"), "/model.glb"), false);
  assert.equal(isPageView(req("https://example.test/api/search"), "/api/search"), false);
});

test("page quota returns 429 with Retry-After while allowing normal requests", async () => {
  let calls = 0;
  const binding = { limit: async ({ key }) => {
    assert.equal(key, "page:example.test:192.0.2.7");
    calls++;
    return { success: calls === 1 };
  } };
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => new Response("public page", { status: 200 });
  const request = () => new Request("https://example.test/blog", {
    headers: { accept: "text/html", "CF-Connecting-IP": "192.0.2.7" },
  });
  try {
    const env = { PAGE_BURST_LIMIT: binding };
    assert.equal((await worker.fetch(request(), env)).status, 200);
    const denied = await worker.fetch(request(), env);
    assert.equal(denied.status, 429);
    assert.equal(denied.headers.get("retry-after"), "60");
    assert.equal(calls, 2);
  } finally { globalThis.fetch = originalFetch; }
});

test("verified bot and public search use independent counters", async () => {
  const counts = [];
  const binding = (kind) => ({ limit: async ({ key }) => {
    counts.push([kind, key]);
    return { success: false };
  } });
  const env = {
    PAGE_BURST_LIMIT: binding("human"),
    VERIFIED_BOT_BURST_LIMIT: binding("bot"),
    PUBLIC_API_BURST_LIMIT: binding("api"),
  };
  const bot = new Request("https://example.test/docs", {
    headers: { accept: "text/html", "CF-Connecting-IP": "192.0.2.5" },
  });
  Object.defineProperty(bot, "cf", { value: { botManagement: { verifiedBot: true } } });
  const api = new Request("https://example.test/api/search", {
    headers: { "CF-Connecting-IP": "192.0.2.8" },
  });
  assert.equal((await worker.fetch(bot, env)).status, 429);
  assert.equal((await worker.fetch(api, env)).status, 429);
  assert.deepEqual(counts, [
    ["bot", "page:example.test:192.0.2.5"],
    ["api", "search:example.test:192.0.2.8"],
  ]);
});

test("private source is denied before any rate-limit check", async () => {
  const env = { PAGE_BURST_LIMIT: { limit() { throw Error("must not be called"); } } };
  const request = new Request("https://example.test/.git/config", {
    headers: { accept: "text/html", "CF-Connecting-IP": "192.0.2.10", range: "bytes=0-3" },
  });
  const result = await worker.fetch(request, env);
  assert.equal(result.status, 403);
  assert.match(await result.text(), /Mơ đi cưng!/);
});
