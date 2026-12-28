/**
 * Finishes figures: adds labels to a rendered scene, or lays out a step card, and
 * writes public/figures/NAME.webp. Rendered objects become objects/NAME.webp.
 *   node figures/finish.cjs NAME...
 * Prints any label that is cut off or sits on another label, and exits 1.
 * Needs Playwright with Chromium; `require('playwright')` works as is in Claude Code cloud sessions.
 */
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const WORK = path.join(__dirname, '.work');
const OUT = path.join(__dirname, '../public/figures');
const b64 = (f) => fs.readFileSync(f).toString('base64');
const FONTS = [400, 500, 600]
  .map((w) => `@font-face{font-family:I;src:url(data:font/woff2;base64,${b64(path.join(__dirname, `../public/fonts/inter-latin-${w}-normal.woff2`))});font-weight:${w}}`)
  .join('');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

/** Labels of a scene as SVG. Text is 45 px on a 1200 px picture, about 13 px on a phone. */
function labels(j) {
  let s = '';
  const fs1=45,fs2=40;
  for(const l of j.labels){if(l.n){s+=`<circle cx="${l.px[0]}" cy="${l.px[1]}" r="32" fill="#1c1917" stroke="#fff" stroke-width="4"/><text x="${l.px[0]}" y="${l.px[1]+14}" text-anchor="middle" style="font-size:40px;font-weight:600;fill:#fff;stroke:none">${l.n}</text>`;continue}
  let [x,y]=l.xy;if(l.center){x=l.px[0];y=l.px[1]+14}if(l.dot){s+=`<circle cx="${x+16}" cy="${y+4}" r="17" fill="${l.dot}"/>`;x+=48;y+=20}const lines=l.t?l.t.split('\n'):[];const subs=l.s?l.s.split('\n'):[];const h=lines.length*54+subs.length*48;
  if(l.px&&l.line&&!l.center){const wd=Math.max(...lines.map(t=>t.length*(l.b?25:23.5)),...subs.map(t=>t.length*20));const L=l.an=='end'?x-wd:l.an=='middle'?x-wd/2:x,R=L+wd,T=y-44,B=y-44+h;const [px,py]=l.px;let ax=px<L?L-12:px>R?R+14:px,ay=py<T?T-4:py>B?B+4:(py<y+10?y-14:y-14);if(px>=L&&px<=R){ax=Math.min(Math.max(px,L+30),R-30)}else if(py<T||py>B){ay=y-14}
  s+=`<path d="M${ax} ${ay} L${px} ${py}" stroke="#fff" stroke-width="9" opacity=".75"/><path d="M${ax} ${ay} L${px} ${py}" stroke="#1c1917" stroke-width="3.5"/><circle cx="${px}" cy="${py}" r="10" fill="#1c1917" stroke="#fff" stroke-width="4"/>`}
  lines.forEach((t,i)=>s+=`<text x="${x}" y="${y+i*54}" text-anchor="${l.an}" class="h" style="font-size:${fs1}px;font-weight:${l.b?600:500};fill:#1c1917">${esc(t)}</text>`);
  subs.forEach((t,i)=>s+=`<text x="${x}" y="${y+lines.length*54+i*48-4}" text-anchor="${l.an}" class="h" style="font-size:${l.w?30:fs2}px;fill:${l.w?'#fff':'#3f3a35'};${l.w?'stroke:none':''}">${esc(t)}</text>`)}
  return s;
}

const sceneCss = (j) => `body{margin:0;height:${j.h}px;background:linear-gradient(#f7f5f2,#ebe6df)}text{font-family:I;letter-spacing:-.01em}.h{paint-order:stroke;stroke:#f5f2ee;stroke-width:11px;stroke-linejoin:round}img,svg{position:absolute;left:0;top:0;width:${j.w}px;height:${j.h}px}`;

const problems = () => {
  const found = [];
  const texts = [...document.querySelectorAll('text')].map((t) => [t.textContent, t.getBoundingClientRect()]);
  texts.forEach(([t, r], i) => {
    if (r.left < 14 || r.right > innerWidth - 14 || r.top < 4 || r.bottom > innerHeight - 4) found.push(`cut off: ${t}`);
    for (const [u, q] of texts.slice(i + 1)) if (r.left < q.right && q.left < r.right && r.top + 14 < q.bottom - 14 && q.top + 14 < r.bottom - 14) found.push(`overlap: ${t} / ${u}`);
  });
  for (const e of document.querySelectorAll('p,h2,u,b')) if (e.scrollWidth > e.clientWidth + 2) found.push(`cut off: ${e.textContent}`);
  return found;
};

/** PNG → WebP in the browser, so no image library is needed. */
async function toWebp(page, png, width, height, quality) {
  const url = await page.evaluate(
    async ([src, w, h, q]) => {
      const i = new Image();
      i.src = src;
      await i.decode();
      const c = Object.assign(document.createElement('canvas'), { width: w, height: h });
      const x = c.getContext('2d');
      x.imageSmoothingQuality = 'high';
      x.drawImage(i, 0, 0, w, h);
      return c.toDataURL('image/webp', q);
    },
    [`data:image/png;base64,${png.toString('base64')}`, width, height, quality],
  );
  return Buffer.from(url.split(',')[1], 'base64');
}

(async () => {
  const names = process.argv.slice(2);
  const browser = await chromium.launch();
  const { cards, css } = require('./cards.cjs');
  const withObjects = (html) => html.replace(/\{\{([\w-]+)\}\}/g, (_, n) => `data:image/webp;base64,${b64(path.join(__dirname, 'objects', `${n}.webp`))}`);
  let bad = 0;
  for (const name of names) {
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
    const object = path.join(WORK, 'objects', `${name}.png`);
    const scene = path.join(WORK, `${name}.json`);
    if (cards[name] || fs.existsSync(scene)) {
      if (cards[name]) await page.setContent(`<!doctype html><style>${FONTS}${css}</style>${withObjects(cards[name])}`);
      else {
        const j = JSON.parse(fs.readFileSync(scene, 'utf8'));
        await page.setContent(`<!doctype html><style>${FONTS}${sceneCss(j)}</style><img src="data:image/png;base64,${b64(path.join(WORK, `${name}.png`))}"><svg viewBox="0 0 ${j.w} ${j.h}" fill="none">${labels(j)}</svg>`);
      }
      await page.evaluate(() => document.fonts.ready);
      const height = cards[name] ? await page.evaluate(() => Math.ceil(document.body.getBoundingClientRect().height)) : 900;
      await page.setViewportSize({ width: 1200, height });
      for (const p of await page.evaluate(problems)) {
        bad = 1;
        console.error(`${name}: ${p}`);
      }
      const file = await toWebp(page, await page.screenshot(), 1200, height, 0.86);
      fs.mkdirSync(OUT, { recursive: true });
      fs.writeFileSync(path.join(OUT, `${name}.webp`), file);
      console.log(`public/figures/${name}.webp ${Math.round(file.length / 1024)} KB`);
    } else if (fs.existsSync(object)) {
      const file = await toWebp(page, fs.readFileSync(object), 528, 396, 0.88);
      fs.writeFileSync(path.join(__dirname, 'objects', `${name}.webp`), file);
      console.log(`figures/objects/${name}.webp ${Math.round(file.length / 1024)} KB`);
    } else {
      bad = 1;
      console.error(`${name}: not rendered yet and not in cards.cjs`);
    }
    await page.close();
  }
  await browser.close();
  process.exit(bad);
})();
