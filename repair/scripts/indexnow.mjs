#!/usr/bin/env node
/**
 * Tells Bing and the other IndexNow search engines about pages that changed
 * recently. Bing's index also feeds ChatGPT search and Microsoft Copilot, so
 * new guides and projects show up there sooner. Google does not use IndexNow;
 * it reads the sitemaps.
 *
 * Usage: node scripts/indexnow.mjs [days=2] [site=https://repair.scopit.work]
 * Reads both live sitemaps and submits URLs whose lastmod is within [days].
 * The key below is public by design; the same value is served at /<key>.txt.
 */
const KEY = '93f865bcb6d61a5c2f253dd37206185b';
const days = Number(process.argv[2] || 2);
const site = (process.argv[3] || process.env.REPAIR_SITE || 'https://repair.scopit.work').replace(/\/+$/, '');
const since = new Date(Date.now() - days * 24 * 60 * 60_000).toISOString().slice(0, 10);

const urls = [];
for (const map of ['/sitemap.xml', '/sitemap-directory.xml']) {
  const res = await fetch(site + map);
  if (!res.ok) {
    console.warn(`indexnow: ${map} returned ${res.status}; skipped.`);
    continue;
  }
  const xml = await res.text();
  for (const m of xml.matchAll(/<url><loc>([^<]+)<\/loc><lastmod>([^<]+)<\/lastmod><\/url>/g)) {
    if (m[2] >= since) urls.push(m[1]);
  }
}

if (urls.length === 0) {
  console.log(`indexnow: nothing changed since ${since}.`);
  process.exit(0);
}

const res = await fetch('https://api.indexnow.org/indexnow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify({ host: new URL(site).host, key: KEY, keyLocation: `${site}/${KEY}.txt`, urlList: urls.slice(0, 10000) }),
});
console.log(`indexnow: submitted ${urls.length} URL(s) changed since ${since}: HTTP ${res.status}`);
if (res.status >= 400) process.exit(1);
