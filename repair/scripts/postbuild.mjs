#!/usr/bin/env node
/**
 * Runs after `astro build`:
 *   1. sitemap.xml  — every indexable static page, with its canonical URL
 *      and modified date. (Contractor profiles and projects are in
 *      /sitemap-directory.xml, served by a Function from D1.)
 *   2. robots.txt   — both sitemaps; search engines, AI search, and link
 *      previews (Facebook) are welcome; private and form pages are not crawled.
 *   3. _headers     — security headers and a strict Content-Security-Policy
 *      for static files. Functions set the same policy (src/server/page.ts).
 *   4. Guards       — fails on inline executable scripts (the CSP would block
 *      them), the Turnstile test key in a production build, and a /shell/
 *      page without its markers.
 */
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadBuildEnv } from './build-env.mjs';

loadBuildEnv();

const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const errors = [];

async function walk(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full)));
    else out.push(full);
  }
  return out;
}

const files = await walk(DIST);
const htmlFiles = files.filter((f) => f.endsWith('.html'));
const attr = (html, re) => html.match(re)?.[1] ?? null;

/* ---------- Collect pages ---------- */
const pages = [];
for (const file of htmlFiles) {
  const html = await readFile(file, 'utf8');
  const rel = relative(DIST, file).split(sep).join('/');
  const canonical = attr(html, /<link rel="canonical" href="([^"]+)"/);
  const robots = attr(html, /<meta name="robots" content="([^"]+)"/) || '';
  const modified = attr(html, /<meta property="article:modified_time" content="([^"]+)"/);
  pages.push({ rel, html, canonical, noindex: /noindex/.test(robots), modified });

  for (const [, attrs, body] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)) {
    const isData = /type="application\/ld\+json"/.test(attrs) || /type="application\/json"/.test(attrs);
    if (!/\ssrc=/.test(attrs) && !isData && body.trim()) {
      errors.push(`${rel}: inline <script> found; the CSP blocks it. Move it to a module script.`);
    }
  }
}

const shell = pages.find((p) => p.rel === 'shell/index.html');
if (!shell) errors.push('shell/index.html is missing; the directory pages need it.');
else if (!shell.html.includes('<!--ssr:head-->') || !shell.html.includes('<!--ssr:main-->')) {
  errors.push('shell/index.html lost its <!--ssr:head--> or <!--ssr:main--> marker.');
}

if (process.env.REPAIR_ENV === 'production') {
  for (const p of pages) {
    if (p.html.includes('1x00000000000000000000AA')) {
      errors.push(`${p.rel}: Turnstile test site key in a production build. Set PUBLIC_TURNSTILE_SITE_KEY in wrangler.toml.`);
      break;
    }
  }
}

/* ---------- Sitemap ---------- */
const home = pages.find((p) => p.rel === 'index.html');
if (!home?.canonical) errors.push('index.html has no canonical URL; cannot build sitemap.');
const siteRoot = home?.canonical ?? 'https://repair.scopit.work/';

const urls = pages
  .filter((p) => p.canonical && !p.noindex && p.rel !== '404.html' && !p.rel.startsWith('shell/'))
  .sort((a, b) => a.canonical.localeCompare(b.canonical))
  // Only a real date: search engines stop trusting lastmod if every rebuild changes it.
  .map((p) => `  <url><loc>${p.canonical}</loc>${p.modified ? `<lastmod>${p.modified.slice(0, 10)}</lastmod>` : ''}</url>`);

await writeFile(
  join(DIST, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`,
);

/* ---------- robots.txt ---------- */
const PRIVATE = ['/admin', '/api/', '/account/', '/message/', '/shell/'];
const WELCOME = [
  // Search engines (Bing's index also feeds ChatGPT search and Copilot).
  'Googlebot',
  'Bingbot',
  // AI search and assistants.
  'OAI-SearchBot',
  'ChatGPT-User',
  'GPTBot',
  'Claude-SearchBot',
  'Claude-User',
  'ClaudeBot',
  'PerplexityBot',
  'Perplexity-User',
  'Google-Extended',
  'Applebot',
  'Applebot-Extended',
  // Link previews on Facebook, Instagram, and Messenger.
  'facebookexternalhit',
  'meta-externalagent',
];
const disallow = PRIVATE.map((p) => `Disallow: ${p}`);
await writeFile(
  join(DIST, 'robots.txt'),
  [
    '# Scopit Repair: guides and the contractor directory are open to search engines,',
    '# AI search tools, and link previews. Account, form, and admin pages are not.',
    'User-agent: *',
    'Allow: /',
    ...disallow,
    '',
    ...WELCOME.map((bot) => `User-agent: ${bot}`),
    'Allow: /',
    ...disallow,
    '',
    `Sitemap: ${siteRoot}sitemap.xml`,
    `Sitemap: ${siteRoot}sitemap-directory.xml`,
    '',
  ].join('\n'),
);

/* ---------- _headers ---------- */
// Keep in step with CSP in src/server/page.ts.
const csp = [
  "default-src 'self'",
  "script-src 'self' https://challenges.cloudflare.com https://static.cloudflareinsights.com",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "font-src 'self'",
  "connect-src 'self' https://cloudflareinsights.com",
  'frame-src https://challenges.cloudflare.com',
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  'upgrade-insecure-requests',
].join('; ');

await writeFile(
  join(DIST, '_headers'),
  `# Generated by scripts/postbuild.mjs. Static files only; Functions set their own headers.
/*
  Content-Security-Policy: ${csp}
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: geolocation=(), microphone=(), payment=(), usb=()
  X-Frame-Options: DENY
  Strict-Transport-Security: max-age=31536000; includeSubDomains

/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/_astro/*
  Cache-Control: public, max-age=31536000, immutable

/og/*
  Cache-Control: public, max-age=86400

/figures/*
  Cache-Control: public, max-age=86400

/images/*
  Cache-Control: public, max-age=86400

/shell/*
  X-Robots-Tag: noindex
`,
);

if (errors.length) {
  console.error(`postbuild: ${errors.length} problem(s):\n- ${errors.join('\n- ')}`);
  process.exit(1);
}
console.log(`postbuild: sitemap (${urls.length} URLs), robots.txt, _headers written.`);
