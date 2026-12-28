/**
 * Server-rendered pages share the static site's look: Astro builds
 * /shell/index.html (header, footer, styles, scripts) with two markers, and
 * the directory functions fill them with the page's <head> tags and <main>.
 */
import type { Env } from './env';
import { siteUrl } from './env';
import { escapeHtml as e } from '../shared/format';

export const HEAD_MARK = '<!--ssr:head-->';
export const MAIN_MARK = '<!--ssr:main-->';
export const SITE_NAME = 'Scopit Repair';

const FALLBACK_SHELL = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">${HEAD_MARK}</head><body><main id="main">${MAIN_MARK}</main></body></html>`;

let shellCache: { html: string; at: number } | null = null;

async function loadShell(env: Env, request: Request): Promise<string> {
  if (shellCache && Date.now() - shellCache.at < 5 * 60_000) return shellCache.html;
  if (!env.ASSETS) return FALLBACK_SHELL;
  try {
    const res = await env.ASSETS.fetch(new URL('/shell/', request.url));
    const html = res.ok ? await res.text() : '';
    if (html.includes(HEAD_MARK) && html.includes(MAIN_MARK)) {
      shellCache = { html, at: Date.now() };
      return html;
    }
    console.error(`[page] shell missing or without markers (HTTP ${res.status})`);
  } catch (err) {
    console.error('[page] could not load shell', err);
  }
  return FALLBACK_SHELL;
}

/** Test hook. */
export function resetShellCache(): void {
  shellCache = null;
}

export interface PageMeta {
  title: string;
  description: string;
  /** Site path of the canonical URL. */
  path: string;
  /** Absolute URL or site path of the share image. */
  ogImage?: { url: string; width?: number; height?: number; alt: string };
  ogType?: 'website' | 'article' | 'profile';
  noindex?: boolean;
  jsonLd?: Record<string, unknown>[];
  modified?: string;
  /** Header link to mark as current. */
  nav?: '/contractors/' | '/work/';
}

function headTags(env: Env, meta: PageMeta): string {
  const fullTitle = meta.title.includes(SITE_NAME) ? meta.title : `${meta.title} | ${SITE_NAME}`;
  const canonical = siteUrl(env, meta.path);
  const og = meta.ogImage ?? {
    url: '/og/default.png',
    width: 1200,
    height: 630,
    alt: 'Scopit Repair: repair guides and contractors who show their work, with real prices.',
  };
  const image = /^https?:/.test(og.url) ? og.url : siteUrl(env, og.url);
  const tags = [
    `<title>${e(fullTitle)}</title>`,
    `<meta name="description" content="${e(meta.description)}">`,
    `<link rel="canonical" href="${e(canonical)}">`,
    `<meta name="robots" content="${meta.noindex ? 'noindex, follow' : 'index, follow, max-image-preview:large'}">`,
    `<meta property="og:site_name" content="${SITE_NAME}">`,
    '<meta property="og:locale" content="en_US">',
    `<meta property="og:type" content="${meta.ogType ?? 'website'}">`,
    `<meta property="og:title" content="${e(meta.title)}">`,
    `<meta property="og:description" content="${e(meta.description)}">`,
    `<meta property="og:url" content="${e(canonical)}">`,
    `<meta property="og:image" content="${e(image)}">`,
    og.width ? `<meta property="og:image:width" content="${og.width}">` : '',
    og.height ? `<meta property="og:image:height" content="${og.height}">` : '',
    `<meta property="og:image:alt" content="${e(og.alt)}">`,
    meta.modified ? `<meta property="article:modified_time" content="${e(meta.modified)}">` : '',
    '<meta name="twitter:card" content="summary_large_image">',
    `<meta name="twitter:title" content="${e(meta.title)}">`,
    `<meta name="twitter:description" content="${e(meta.description)}">`,
    `<meta name="twitter:image" content="${e(image)}">`,
    ...(meta.jsonLd ?? []).map(
      (block) => `<script type="application/ld+json">${JSON.stringify(block).replace(/</g, '\\u003c')}</script>`,
    ),
  ];
  return tags.filter(Boolean).join('\n');
}

export async function renderPage(env: Env, request: Request, meta: PageMeta, main: string, status = 200): Promise<Response> {
  let html = (await loadShell(env, request)).replace(HEAD_MARK, () => headTags(env, meta)).replace(MAIN_MARK, () => main);
  if (meta.nav) {
    html = html.replace(`href="${meta.nav}"`, `href="${meta.nav}" aria-current="page"`);
  }
  return new Response(html, {
    status,
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': status === 200 ? 'public, max-age=30' : 'no-store',
      ...PAGE_SECURITY_HEADERS,
      ...(meta.noindex ? { 'X-Robots-Tag': 'noindex' } : {}),
    },
  });
}

/** Same policy as the static files (scripts/postbuild.mjs writes it to _headers). */
export const CSP = [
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

export const PAGE_SECURITY_HEADERS: Record<string, string> = {
  'Content-Security-Policy': CSP,
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'X-Frame-Options': 'DENY',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
};

export function redirect(location: string, status = 301): Response {
  return new Response(null, { status, headers: { Location: location, 'Cache-Control': 'public, max-age=300' } });
}

/** A 404 in the site's look. */
export function notFoundPage(env: Env, request: Request, what = 'page'): Promise<Response> {
  const main = `<section class="container section">
    <p class="label">Error 404</p>
    <h1>We can’t find that ${e(what)}.</h1>
    <p class="lede">It may have been removed or renamed.</p>
    <div class="btn-row"><a class="btn btn--primary" href="/contractors/">Find a contractor</a><a class="btn" href="/guides/">Read the guides</a></div>
  </section>`;
  return renderPage(env, request, { title: 'Not found', description: 'This page does not exist or was removed from Scopit Repair.', path: new URL(request.url).pathname, noindex: true }, main, 404);
}

export function crumbsHtml(crumbs: { name: string; path: string }[]): string {
  return `<nav class="crumbs" aria-label="Breadcrumb"><ol>${crumbs
    .map((c, i) => (i === crumbs.length - 1 ? `<li><span aria-current="page">${e(c.name)}</span></li>` : `<li><a href="${e(c.path)}">${e(c.name)}</a></li>`))
    .join('')}</ol></nav>`;
}

export function breadcrumbLd(env: Env, crumbs: { name: string; path: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: crumbs.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.name, item: siteUrl(env, c.path) })),
  };
}
