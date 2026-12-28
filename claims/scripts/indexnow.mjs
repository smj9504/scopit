#!/usr/bin/env node
/**
 * Tells Bing and the other IndexNow search engines about pages of Scopit Claims
 * that changed recently. Bing's index also feeds ChatGPT search and Microsoft
 * Copilot. Google does not use IndexNow; it reads the sitemap.
 *
 * Usage: node scripts/indexnow.mjs [days=2|all] [site=https://claims.scopit.work]
 * Reads the live sitemap and submits the URLs whose lastmod is within [days],
 * or every URL with "all" (for a first submission).
 * The key is public by design; the same value is served at /<key>.txt.
 */
const KEY = '8d21e04dee8ed394ad19972dd2335bdb';
const all = process.argv[2] === 'all';
const days = Number(process.argv[2] || 2);
const site = (process.argv[3] || 'https://claims.scopit.work').replace(/\/+$/, '');
if (!all && !(days > 0)) {
  console.error('indexnow: the first argument is a number of days, or "all".');
  process.exit(1);
}
const since = all ? '' : new Date(Date.now() - days * 24 * 60 * 60_000).toISOString().slice(0, 10);

const sitemap = await fetch(`${site}/sitemap.xml`);
if (!sitemap.ok) {
  console.error(`indexnow: /sitemap.xml returned ${sitemap.status}.`);
  process.exit(1);
}
const urls = [];
for (const [, entry] of (await sitemap.text()).matchAll(/<url>([\s\S]*?)<\/url>/g)) {
  const loc = entry.match(/<loc>([^<]+)<\/loc>/)?.[1];
  const lastmod = entry.match(/<lastmod>([^<]+)<\/lastmod>/)?.[1] ?? '';
  if (loc && (all || lastmod >= since)) urls.push(loc);
}
if (urls.length === 0) {
  console.log(`indexnow: nothing changed since ${since}.`);
  process.exit(0);
}

const res = await fetch('https://api.indexnow.org/indexnow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify({ host: new URL(site).host, key: KEY, keyLocation: `${site}/${KEY}.txt`, urlList: urls }),
});
console.log(`indexnow: submitted ${urls.length} URL(s)${all ? '' : ` changed since ${since}`}: HTTP ${res.status}`);
if (!res.ok) process.exit(1);
