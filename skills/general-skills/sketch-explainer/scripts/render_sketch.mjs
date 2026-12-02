#!/usr/bin/env node
// Render a sketch-explainer scene spec (JSON) to PNG + SVG + self-contained HTML.
//
//   node render_sketch.mjs scene.json --out ./sketch_explainer_output/my-diagram [--scale 2]
//   node render_sketch.mjs --list-icons
//
// Exact text, editable vector output, no API key. Needs Node 18+ and Playwright with Chromium
// (`npm i playwright && npx playwright install chromium`, or reuse detect-search's install).
// Prints a JSON summary: output paths, sha256 of the PNG, every rendered string (for proofreading
// against the content contract), and layout warnings (overflow, unknown icon, dropped item).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const kit = path.join(here, 'sketch_kit');
const args = process.argv.slice(2);
const flag = (name, dflt) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : dflt; };
const icons = JSON.parse(fs.readFileSync(path.join(kit, 'icons.json'), 'utf8'));

if (args.includes('--list-icons')) { console.log(Object.keys(icons).sort().join('\n')); process.exit(0); }
const specPath = args.find((a) => !a.startsWith('--') && !['--out', '--scale'].includes(args[args.indexOf(a) - 1]));
if (!specPath) { console.error('Usage: node render_sketch.mjs scene.json --out <path-without-extension> [--scale 2]'); process.exit(1); }

const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const out = flag('--out', path.join('sketch_explainer_output', path.basename(specPath, '.json')));
const scale = Number(flag('--scale', '2'));
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });

function loadPlaywright() {
  const tries = [import.meta.url, path.join(process.cwd(), 'x.js'), path.join(here, '..', '..', '..', 'detect-search', 'x.js'),
    path.join(process.env.HOME || '', '.claude', 'skills', 'detect-search', 'x.js')];
  for (const t of tries) { try { return createRequire(t)('playwright'); } catch { /* next */ } }
  console.error('Playwright not found. Install it: npm i playwright && npx playwright install chromium');
  process.exit(2);
}

const b64 = (f) => fs.readFileSync(f).toString('base64');
const fontCss = `@font-face{font-family:Kalam;font-weight:400;src:url(data:font/woff2;base64,${b64(path.join(kit, 'fonts/kalam-400.woff2'))}) format('woff2')}
@font-face{font-family:Kalam;font-weight:700;src:url(data:font/woff2;base64,${b64(path.join(kit, 'fonts/kalam-700.woff2'))}) format('woff2')}`;

// Logos are composited from the exact source file, never drawn.
const logos = (spec.logos || []).map((lg) => {
  const f = path.resolve(path.dirname(specPath), lg.file);
  const ext = path.extname(f).slice(1).toLowerCase();
  const mime = ext === 'svg' ? 'image/svg+xml' : ext === 'jpg' ? 'image/jpeg' : `image/${ext}`;
  return Object.assign({}, lg, { dataUri: `data:${mime};base64,${b64(f)}` });
});

const page0 = `<!doctype html><html><head><meta charset="utf-8"><style>${fontCss} html,body{margin:0;background:#fff}</style>
<script>${fs.readFileSync(path.join(kit, 'rough.js'), 'utf8')}</script>
<script>${fs.readFileSync(path.join(kit, 'renderer.js'), 'utf8')}</script></head>
<body><div id="root"></div></body></html>`;

const { chromium } = loadPlaywright();
const launch = { headless: true, args: ['--no-sandbox'] };
if (process.env.SKETCH_CHROMIUM) launch.executablePath = process.env.SKETCH_CHROMIUM;
const browser = await chromium.launch(launch);
const W = spec.width || 1600;
const layoutType = (spec.layout && spec.layout.type) || 'stage-matrix';
// No height given: size the canvas to the content so panels are never half empty.
const auto = !spec.height && !['free', 'wheel'].includes(layoutType);
if (auto) { spec._auto = true; spec.height = 4000; }
const page = await browser.newPage({ viewport: { width: W, height: spec.height || 1000 }, deviceScaleFactor: scale });
await page.setContent(page0);
await page.evaluate(() => document.fonts.load('700 20px Kalam').then(() => document.fonts.load('400 20px Kalam')));
let result = await page.evaluate(([s, i, l]) => window.renderScene(s, i, l), [spec, icons, logos]);
if (auto) {
  spec.height = Math.ceil(result.contentBottom + 24 + result.footerSpace);
  await page.setViewportSize({ width: W, height: spec.height });
  result = await page.evaluate(([s, i, l]) => window.renderScene(s, i, l), [spec, icons, logos]);
}
const H = spec.height || 1000;
await page.locator('svg').first().screenshot({ path: `${out}.png` });
await browser.close();

const fontDefs = `<style>${fontCss}</style>`;
const svgOut = result.svg.replace('<defs>', `<defs>${fontDefs}`);
fs.writeFileSync(`${out}.svg`, svgOut);
fs.writeFileSync(`${out}.html`, `<!doctype html><meta charset="utf-8"><title>${(spec.title || 'Sketch').replace(/</g, '&lt;')}</title><body style="margin:0;background:#eee">${svgOut}</body>`);
const sha = crypto.createHash('sha256').update(fs.readFileSync(`${out}.png`)).digest('hex');

console.log(JSON.stringify({
  png: `${out}.png`, svg: `${out}.svg`, html: `${out}.html`, size: [W * scale, H * scale], sha256: sha,
  warnings: result.warnings, notes: result.notes, rendered_text: result.text, icons: [...new Set(result.icons)],
}, null, 2));
if (result.warnings.length) process.exitCode = 3;
