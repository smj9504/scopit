// Puts the labels on the Blender renders and writes the published JPEGs.
//   node compose.mjs <render-dir> [out-dir] [name ...]
// Labels point at anchors that scenes.py projected from the 3D scene, so they stay
// on target when a camera moves. Label positions are in px on a 1500 px wide image.
import { createRequire } from 'node:module';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); }
catch { ({ chromium } = createRequire(join(here, '../../frontend/package.json'))('@playwright/test')); }

const RENDERS = resolve(process.argv[2]);
const OUT = resolve(process.argv[3] || join(here, '../../frontend/public/images/guides'));
const only = process.argv.slice(4);

// name -> { from: render(s), labels: [[anchor, text, x, y, tone?]], dims: [[a, b, text]], captions: [text per panel] }
const IMAGES = JSON.parse(readFileSync(join(here, 'labels.json'), 'utf8'));
const TONES = { blue: '#2563eb', green: '#15803d', red: '#b91c1c', amber: '#b45309' };
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br>');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1500, height: 1000 } });
for (const [name, spec] of Object.entries(IMAGES)) {
  if (only.length && !only.includes(name)) continue;
  const parts = [spec.from || name].flat();
  if (parts.some((p) => !existsSync(join(RENDERS, `${p}.png`)))) { console.log(`skip ${name}: no render`); continue; }
  const meta = parts.map((p) => JSON.parse(readFileSync(join(RENDERS, `${p}.json`), 'utf8')));
  const gap = 14, n = parts.length;
  const pw = (1500 - gap * (n - 1)) / n;
  const [top, bottom] = spec.crop || [0, 1];
  const full = meta.map((m) => (pw * m.size[1]) / m.size[0]);
  const imgH = Math.round(full[0] * (bottom - top));
  const capH = spec.captions ? (spec.captions.some((c) => c.includes('\n')) ? 118 : 74) : 0;
  const H = imgH + capH;
  const at = (k) => {
    const i = meta.findIndex((m) => m.anchors[k]);
    if (i < 0) throw new Error(`${name}: no anchor ${k}`);
    const s = pw / meta[i].size[0];
    return [meta[i].anchors[k][0] * s + i * (pw + gap), meta[i].anchors[k][1] * s - top * full[i]];
  };
  const panels = parts.map((p, i) => {
    const b64 = readFileSync(join(RENDERS, `${p}.png`)).toString('base64');
    return `<div class="p" style="left:${i * (pw + gap)}px;width:${pw}px;height:${imgH}px"><img src="data:image/png;base64,${b64}" style="margin-top:${-top * full[i]}px"></div>`
      + (spec.captions && n > 1 ? `<div class="c" style="left:${i * (pw + gap)}px;width:${pw}px;top:${imgH}px;height:${capH}px">${esc(spec.captions[i])}</div>` : '');
  }).join('');
  // one render with several captions under it: each is centred on its anchor
  const under = spec.captions && n === 1 ? spec.captions.map((c, i) => `<div class="c u" style="left:${at(spec.at[i])[0]}px;top:${imgH}px;height:${capH}px">${esc(c)}</div>`).join('') : '';
  const labels = (spec.labels || []).map(([k, t, x, y, tone]) => {
    const a = k ? at(k) : null;
    return `<div class="l" data-a="${a ? a.join(',') : ''}" style="left:${x}px;top:${y}px;--t:${TONES[tone || 'blue']}">${esc(t)}</div>`;
  }).join('');
  const dims = JSON.stringify((spec.dims || []).map(([a, b, t, ox = 0, oy = 0]) => ({ a: at(a), b: at(b), t, ox, oy })));
  await page.setViewportSize({ width: 1500, height: H });
  await page.setContent(`<style>
    *{box-sizing:border-box;margin:0}body{width:1500px;height:${H}px;position:relative;background:#fff;font:600 33px/1.18 Inter,"Plus Jakarta Sans","Helvetica Neue",Arial,sans-serif;color:#111827;overflow:hidden}
    .p{position:absolute;top:0;overflow:hidden}.p img{width:100%;display:block}
    .c{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;font-size:32px}
    .u{transform:translateX(-50%);white-space:nowrap}
    .l{position:absolute;background:#fff;padding:9px 17px 11px;border-radius:10px;white-space:nowrap;border-left:7px solid var(--t);box-shadow:0 2px 10px rgba(17,24,39,.22)}
    svg{position:absolute;inset:0}</style>${panels}${under}<svg width="1500" height="${H}"></svg>${labels}`);
  await page.evaluate(async (dims) => {
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => i.decode()));
    const svg = document.querySelector('svg');
    const add = (t, at, txt) => { const e = document.createElementNS('http://www.w3.org/2000/svg', t); for (const k in at) e.setAttribute(k, at[k]); if (txt) e.textContent = txt; svg.append(e); return e; };
    for (const l of document.querySelectorAll('.l')) {
      const r = l.getBoundingClientRect();
      if (r.right > 1496 || r.left < 0 || r.bottom > innerHeight) console.log('OFF', l.textContent, r.right | 0, r.bottom | 0);
      if (!l.dataset.a) continue;
      const [ax, ay] = l.dataset.a.split(',').map(Number);
      const x = Math.max(r.left, Math.min(ax, r.right)), y = Math.max(r.top, Math.min(ay, r.bottom));
      const c = getComputedStyle(l).getPropertyValue('--t');
      add('line', { x1: ax, y1: ay, x2: x, y2: y, stroke: '#fff', 'stroke-width': 9, 'stroke-linecap': 'round' });
      add('line', { x1: ax, y1: ay, x2: x, y2: y, stroke: c, 'stroke-width': 4 });
      add('circle', { cx: ax, cy: ay, r: 11, fill: c, stroke: '#fff', 'stroke-width': 4 });
    }
    for (const { a, b, t, ox, oy } of dims) {
      const [x1, y1, x2, y2] = [a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy], d = Math.hypot(x2 - x1, y2 - y1), nx = -(y2 - y1) / d * 17, ny = (x2 - x1) / d * 17;
      for (const [w, c] of [[10, '#fff'], [4, '#2563eb']]) {
        add('line', { x1, y1, x2, y2, stroke: c, 'stroke-width': w });
        for (const [x, y] of [[x1, y1], [x2, y2]]) add('line', { x1: x - nx, y1: y - ny, x2: x + nx, y2: y + ny, stroke: c, 'stroke-width': w });
      }
      const g = document.createElement('div');
      g.textContent = t;
      g.style.cssText = `position:absolute;left:${(x1 + x2) / 2}px;top:${(y1 + y2) / 2}px;transform:translate(-50%,-50%);background:#2563eb;color:#fff;border-radius:9px;padding:6px 15px 8px;white-space:nowrap`;
      document.body.append(g);
    }
  }, JSON.parse(dims));
  await page.screenshot({ path: join(OUT, `${name}.jpg`), type: 'jpeg', quality: 84 });
  console.log(`${name}.jpg 1500x${H}`);
}
await browser.close();
