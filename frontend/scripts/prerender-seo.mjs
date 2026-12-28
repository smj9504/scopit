// Runs after `vite build`. This is a client-rendered SPA served from one
// index.html shell, so every route's raw HTML (before React mounts) shows
// the homepage's title/description/canonical. Googlebot's initial crawl
// reads that raw HTML and saw /demo/packing declare itself a canonical
// duplicate of "/", which kept it out of the index ("Crawled - currently
// not indexed") even though usePageSEO corrects the tags client-side.
//
// This writes a per-route copy of the shell with the real meta baked in,
// so routes listed here get correct signals before any JS runs.
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const distDir = join(__dirname, '..', 'dist');
const template = readFileSync(join(distDir, 'index.html'), 'utf-8');

const SITE_URL = 'https://www.scopit.work';

// Vite's build manifest (build.manifest in vite.config.ts): which CSS and JS
// files each source module became. It lists every module in the app, so it is
// removed here instead of being deployed.
const manifestDir = join(distDir, '.vite');
const manifest = JSON.parse(readFileSync(join(manifestDir, 'manifest.json'), 'utf-8'));
rmSync(manifestDir, { recursive: true });

// Pages are lazy chunks, so the shell doesn't link their CSS. These tags link
// it (and preload the JS), so a prerendered body is styled before any JS runs.
// A chunk's imports come before the chunk, so a page's own rules win.
function assetTags(modules) {
  const css = new Set();
  const js = new Set();
  const seen = new Set();
  const visit = (key) => {
    if (seen.has(key)) return;
    seen.add(key);
    const chunk = manifest[key];
    if (!chunk) throw new Error(`[prerender-seo] not in the build manifest: ${key}`);
    if (chunk.isEntry) return; // the shell links the entry itself
    (chunk.imports ?? []).forEach(visit);
    (chunk.css ?? []).forEach((f) => css.add(f));
    js.add(chunk.file);
  };
  modules.forEach(visit);
  return [
    ...[...css].map((f) => `<link rel="stylesheet" crossorigin href="/${f}">`),
    ...[...js].map((f) => `<link rel="modulepreload" crossorigin href="/${f}">`),
  ].join('\n    ');
}

// Load the build-time SSR bundle (vite.config.ssr.ts -> dist-ssr/entrySeo.js).
// It renders the body of the pure content pages to static HTML so crawlers see
// real headings/copy, not an empty SPA shell. Optional: if the bundle is
// missing (e.g. SSR build skipped), fall back to meta-only prerendering.
let renderRoute = () => null;
// Guide routes come from the guides registry via the SSR bundle, so their meta
// can't drift from the pages' <Seo>. Empty if the bundle is missing.
let extraRoutes = [];
let guideListing = [];
try {
  const ssr = await import(pathToFileURL(join(__dirname, '..', 'dist-ssr', 'entrySeo.js')).href);
  renderRoute = ssr.renderRoute;
  extraRoutes = ssr.EXTRA_PRERENDER_ROUTES ?? [];
  guideListing = ssr.GUIDE_LISTING ?? [];
} catch (err) {
  console.warn('[prerender-seo] SSR bundle not found — falling back to meta-only shells.', err?.message ?? err);
}

const routes = [
  {
    path: '/packing-calculator',
    title: 'Packing Calculator & Pack-Out Estimate | Scopit',
    description:
      "Scopit's packing calculator builds itemized pack-out and pack-back estimates from room photos — insurance-ready breakdowns and a shareable packing report.",
  },
  {
    path: '/pack-out-estimate',
    title: 'Pack-Out & Pack-Back Estimate Software | Scopit',
    description:
      'Build pack-in / pack-out estimates from room photos. Scopit prices the pack-out and the pack-back together — storage, crew, and staging — for restoration jobs.',
  },
  {
    path: '/insurance-packing-estimate',
    title: 'Insurance Packing Estimate Breakdown | Scopit',
    description:
      'Produce an itemized insurance packing estimate breakdown from room photos — labor, materials, storage, and O&P split per room and per item for contents claims.',
  },
  {
    path: '/packing-report',
    title: 'Packing Report — PDF & Excel Export | Scopit',
    description:
      'Generate a professional packing report from room photos — a branded PDF or Excel with the room-by-room inventory and full cost breakdown for clients and carriers.',
  },
  {
    path: '/xactimate-packing-estimate',
    title: 'Xactimate Packing Estimate Alternative | Scopit',
    description:
      'Price restoration packing & contents fast with photo-based estimates — an itemized breakdown to run alongside Xactimate. ESX export is on our roadmap.',
  },
  {
    path: '/water-damage-contents-estimate',
    title: 'Water Damage Contents Estimate Software | Scopit',
    description:
      'Price the pack-out and contents on a water loss from room photos — storage while the structure dries, salvageable vs total loss, itemized for the claim.',
  },
  {
    path: '/fire-damage-contents-estimate',
    title: 'Fire Damage Contents Estimate Software | Scopit',
    description:
      'Price fire & smoke contents from room photos — clean-and-store vs total loss, off-site cleaning pack-out, storage, itemized per room for the claim.',
  },
  {
    path: '/in-person-contract-signing',
    title: 'In-Person Contract Signing for Restoration | Scopit',
    description:
      'Get work authorizations signed on-site: your forms fill in from your records and the homeowner signs on your phone or tablet. No app or account needed.',
  },
  {
    path: '/kitchen-cabinet-estimate',
    title: 'Kitchen Cabinet Estimating Software for Contractors | Scopit',
    description:
      'Sketch the kitchen and price cabinets, countertop, demo, plumbing and install. Insurance restoration and upgrade options side by side, with a PDF quote.',
  },
  {
    path: '/bathroom-estimate',
    title: 'Bathroom Estimate Software for Contractors | Scopit',
    description:
      'Draw the bathroom on a floor plan and price it in seven phases, demo to punch list. Water-damage restorations, upgrade options and remodels, with a PDF.',
  },
  {
    path: '/demo/packing',
    title: 'Free Packing Estimate Demo | Scopit',
    // Interactive page that can't be server-rendered: bake a static intro
    // (the page's own H1 and banner copy) so crawlers see real text. React
    // replaces it when it mounts.
    intro:
      '<h1>Free Packing Estimate Demo — AI Packing Calculator for Pack-Out &amp; Pack-Back Estimates</h1>' +
      '<p><strong>This is a live demo</strong> of the real Packing Estimator — the sample rooms below are pre-analyzed (no real AI call runs), but every edit, the estimate math, and PDF/Excel export are fully real. Nothing here is saved.</p>',
    description:
      "Try Scopit's AI packing calculator free — snap room photos for an instant pack-out estimate with an insurance-ready breakdown and packing report. No signup.",
  },
  {
    path: '/packing-estimate',
    title: 'Free Packing Estimate | Scopit',
    intro:
      '<h1>Get your free packing estimate</h1>' +
      '<p>Snap a few photos of each room — our AI does the rest. Free during beta.</p>',
    description:
      'Get a free, itemized packing estimate from room photos — a pack-out and pack-back breakdown built for insurance claims, exportable as a packing report.',
  },
  {
    path: '/privacy',
    title: 'Privacy Policy | Scopit',
    description:
      'How Scopit collects, uses, shares, and protects your information, and the privacy rights available to you, including U.S. state privacy rights.',
  },
  {
    path: '/terms',
    title: 'Terms of Service | Scopit',
    description:
      "The terms and conditions that govern your use of Scopit's estimating and invoicing software, including beta terms, acceptable use, and liability.",
  },
];

function setMetaContent(html, attrMatch, value) {
  const re = new RegExp(`(<meta[^>]*${attrMatch}[^>]*content=")[^"]*(")`);
  return html.replace(re, `$1${value}$2`);
}

// The site-wide FAQ JSON-LD in index.html mirrors the FAQ that only renders on
// the landing page ("/"). Baking it into every sub-page shell would mark up
// Q&As that aren't visible on those pages, so strip that one block from the
// per-route copies (the root "/" index.html is left untouched).
function stripLandingFaqJsonLd(html) {
  return html.replace(
    /\n?\s*<!-- Structured Data: FAQ[\s\S]*?<\/script>/,
    ''
  );
}

for (const route of [...routes, ...extraRoutes]) {
  const url = `${SITE_URL}${route.path}`;
  let html = stripLandingFaqJsonLd(template);
  html = html.replace(/<title>[\s\S]*?<\/title>/, `<title>${route.title}</title>`);
  html = setMetaContent(html, 'name="title"', route.title);
  html = setMetaContent(html, 'name="description"', route.description);
  html = html.replace(/(<link rel="canonical" href=")[^"]*(")/, `$1${url}$2`);
  html = setMetaContent(html, 'property="og:url"', url);
  if (route.ogType) html = setMetaContent(html, 'property="og:type"', route.ogType);
  html = setMetaContent(html, 'property="og:title"', route.title);
  html = setMetaContent(html, 'property="og:description"', route.description);
  html = setMetaContent(html, 'name="twitter:url"', url);
  html = setMetaContent(html, 'name="twitter:title"', route.title);
  html = setMetaContent(html, 'name="twitter:description"', route.description);

  // For SSR-eligible content pages, bake the rendered body into #root and add
  // the page's Breadcrumb/FAQ JSON-LD. The client still mounts normally on top.
  let rendered = null;
  try {
    rendered = renderRoute(route.path);
  } catch (err) {
    console.warn(`[prerender-seo] render failed for ${route.path}:`, err?.message ?? err);
  }
  if (rendered) {
    html = html.replace(
      /<div id="root"><\/div>/,
      `<div id="root">${rendered.appHtml}</div>`,
    );
    if (route.modules) {
      html = html.replace('</head>', `  ${assetTags(route.modules)}\n  </head>`);
    }
    if (rendered.jsonLd) {
      html = html.replace('</head>', `${rendered.jsonLd}\n  </head>`);
    }
  }

  if (!rendered && route.intro) {
    html = html.replace(
      /<div id="root"><\/div>/,
      `<div id="root"><main style="max-width:640px;margin:0 auto;padding:48px 24px">${route.intro}</main></div>`,
    );
  }

  const outDir = join(distDir, route.path.replace(/^\//, ''));
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, 'index.html'), html);
  console.log(
    `Prerendered SEO shell${rendered ? ' + SSR body' : ''}: ${route.path} -> ${join(outDir, 'index.html')}`,
  );
}

// Vercel serves dist/404.html, with a real 404 status, for any path that no
// vercel.json rewrite or static file matches. It is the plain SPA shell (so
// React still renders NotFoundPage), marked noindex and with no canonical, so
// unknown URLs stop returning the landing page with a 200 (a soft 404).
{
  const notFoundTitle = 'Page Not Found | Scopit';
  let html = stripLandingFaqJsonLd(template);
  html = html.replace(/<title>[\s\S]*?<\/title>/, `<title>${notFoundTitle}</title>`);
  html = setMetaContent(html, 'name="title"', notFoundTitle);
  html = setMetaContent(html, 'name="robots"', 'noindex, nofollow');
  html = html.replace(/\s*<link rel="canonical" href="[^"]*" \/>/, '');
  writeFileSync(join(distDir, '404.html'), html);
  console.log(`Wrote not-found shell: ${join(distDir, '404.html')}`);
}

// The landing page ("/") keeps the template's own meta, but its body is baked
// into dist/index.html too. That file is also the SPA fallback for every other
// route (vercel.json catch-all, PWA navigateFallback), so an inline guard hides
// the prerendered landing body on any other path until React replaces #root —
// otherwise /app/* would flash the marketing page before the app mounts.
let landing = null;
try {
  landing = renderRoute('/');
} catch (err) {
  console.warn('[prerender-seo] render failed for /:', err?.message ?? err);
}
if (landing) {
  const guard =
    `${assetTags(['src/pages/public/LandingPage.tsx'])}\n    ` +
    `<script>if(location.pathname!=='/')document.documentElement.setAttribute('data-spa-route','')</script>\n` +
    `    <style>[data-spa-route] [data-prerendered]{display:none}</style>\n  `;
  let html = template.replace('</head>', `${guard}</head>`);
  html = html.replace(
    /<div id="root"><\/div>/,
    `<div id="root"><div data-prerendered style="display:contents">${landing.appHtml}</div></div>`,
  );
  writeFileSync(join(distDir, 'index.html'), html);
  console.log(`Prerendered SSR body: / -> ${join(distDir, 'index.html')}`);
}

// Guides are Markdown files (src/content/guides/), so their sitemap entries and
// llms.txt lines are generated here from the same metadata instead of being
// kept by hand in public/sitemap.xml and public/llms.txt.
if (guideListing.length > 0) {
  const newest = guideListing.reduce((d, g) => (g.updated > d ? g.updated : d), guideListing[0].updated);
  const url = (loc, lastmod, priority) =>
    [
      '  <url>',
      `    <loc>${SITE_URL}${loc}</loc>`,
      `    <lastmod>${lastmod}</lastmod>`,
      '    <changefreq>monthly</changefreq>',
      `    <priority>${priority}</priority>`,
      '  </url>',
      '',
    ].join('\n');
  const entries = url('/guides', newest, '0.7') + guideListing.map((g) => url(g.path, g.updated, '0.6')).join('');
  const sitemapPath = join(distDir, 'sitemap.xml');
  const sitemap = readFileSync(sitemapPath, 'utf-8');
  writeFileSync(sitemapPath, sitemap.replace('</urlset>', `${entries}</urlset>`));

  const llmsPath = join(distDir, 'llms.txt');
  const marker = '<!-- GUIDES: filled in at build time by scripts/prerender-seo.mjs -->';
  const llms = readFileSync(llmsPath, 'utf-8');
  const section = [
    '## Guides',
    '',
    `- [Estimating guides for restoration contractors](${SITE_URL}/guides): all guides`,
    ...guideListing.map((g) => `- [${g.h1}](${SITE_URL}${g.path}): ${g.cardSummary}`),
    '',
  ].join('\n');
  if (!llms.includes(marker)) throw new Error('[prerender-seo] llms.txt is missing the GUIDES marker');
  writeFileSync(llmsPath, llms.replace(marker, section));
  console.log(`Added ${guideListing.length} guides to sitemap.xml and llms.txt`);
}
