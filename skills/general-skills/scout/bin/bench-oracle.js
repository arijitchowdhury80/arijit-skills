// bench-oracle.js — Playwright headless render = the benchmark "answer key".
// Renders a URL in a real browser with JS, returns the visible innerText.
// This is the richest recoverable capture; contenders are scored against it.
//
// Usage: node bench-oracle.js <url>   (prints one JSON object to stdout)
// Env:   ORACLE_TIMEOUT_MS (default 35000)
//
// Playwright is reused from detect-search's bundled node_modules.

const PW = "/Users/arijitchowdhury/.claude/skills/detect-search/node_modules/playwright";
const { chromium } = require(PW);

(async () => {
  const url = process.argv[2];
  const timeout = parseInt(process.env.ORACLE_TIMEOUT_MS || "35000", 10);
  const t0 = Date.now();
  const out = { url, ok: false, text: "", bytes: 0, ms: 0, status: null, err: null };
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
      userAgent:
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 " +
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      viewport: { width: 1280, height: 900 },
    });
    const page = await ctx.newPage();
    const resp = await page.goto(url, { waitUntil: "domcontentloaded", timeout });
    out.status = resp ? resp.status() : null;
    // Give SPA JS time to render, then settle on network idle if it comes.
    await page.waitForTimeout(3500);
    try {
      await page.waitForLoadState("networkidle", { timeout: 8000 });
    } catch (e) {
      /* networkidle never reached on live SPAs — fine, we already waited */
    }
    // Scroll to bottom in steps to trigger lazy-load / infinite-scroll content,
    // so the answer-key captures what a real reader would after scrolling.
    try {
      await page.evaluate(async () => {
        await new Promise((resolve) => {
          let y = 0;
          const step = 800;
          const timer = setInterval(() => {
            window.scrollBy(0, step);
            y += step;
            if (y >= document.body.scrollHeight || y > 40000) {
              clearInterval(timer);
              resolve();
            }
          }, 200);
        });
      });
      await page.waitForTimeout(1200);
    } catch (e) {
      /* scrolling is best-effort */
    }
    const text = await page.evaluate(() =>
      document.body ? document.body.innerText : ""
    );
    out.text = text || "";
    out.bytes = Buffer.byteLength(out.text, "utf8");
    out.ok = out.bytes > 0;
  } catch (e) {
    out.err = String((e && e.message) || e);
  } finally {
    if (browser) await browser.close().catch(() => {});
    out.ms = Date.now() - t0;
    process.stdout.write(JSON.stringify(out));
  }
})();
