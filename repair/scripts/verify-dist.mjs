#!/usr/bin/env node
/**
 * Checks the built site (dist/) for problems a reviewer would otherwise have
 * to catch by hand. Run after `npm run build`. Exits 1 on any failure.
 *
 *   - every page: one <title>, unique titles, a meta description, a canonical
 *     URL, exactly one <h1>, lang="en"
 *   - every internal link and asset resolves to a built file or a Function route
 *   - every <img> has an alt attribute; every og:image under /og/ exists
 *   - every published guide, including ones dated later, has at least one picture
 *     with a real description, a caption, and a file in public/ (docs/WRITING.md, "Pictures")
 *   - no lorem ipsum, TODO notes, or "draft"/"placeholder" notices on a page
 */
import { readdir, readFile, stat } from 'node:fs/promises';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const FUNCTION_ROUTES = ['/api/', '/admin', '/contractors/', '/work/', '/media/', '/sitemap-directory.xml'];
const failures = [];
const fail = (page, msg) => failures.push(`${page}: ${msg}`);

async function walk(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full)));
    else out.push(full);
  }
  return out;
}

async function exists(path) {
  try {
    await stat(path);
    return true;
  } catch {
    return false;
  }
}

async function resolves(url) {
  const path = decodeURIComponent(url.split('#')[0].split('?')[0]);
  if (!path) return true;
  if (FUNCTION_ROUTES.some((r) => path === r.replace(/\/$/, '') || path.startsWith(r))) return true;
  const target = join(DIST, path);
  if (path.endsWith('/')) return exists(join(target, 'index.html'));
  return exists(target);
}

const files = await walk(DIST);
const htmlFiles = files.filter((f) => f.endsWith('.html'));
const titles = new Map();

for (const file of htmlFiles) {
  const rel = relative(DIST, file).split(sep).join('/');
  if (rel.startsWith('shell/')) continue;
  const html = await readFile(file, 'utf8');
  const visible = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<!--[\s\S]*?-->/g, '');

  const titleTags = html.match(/<title>([^<]*)<\/title>/g) ?? [];
  if (titleTags.length !== 1) fail(rel, `expected one <title>, found ${titleTags.length}`);
  const title = titleTags[0] ?? '';
  if (titles.has(title)) fail(rel, `duplicate title also used by ${titles.get(title)}`);
  titles.set(title, rel);

  if (!/<html lang="en"/.test(html)) fail(rel, 'missing lang="en"');
  const desc = html.match(/<meta name="description" content="([^"]*)"/)?.[1];
  if (!desc || desc.length < 50) fail(rel, 'missing or too-short meta description');
  if (desc && desc.length > 170) fail(rel, `meta description is ${desc.length} characters`);
  if (!/<link rel="canonical" href="https?:\/\/[^"]+"/.test(html)) fail(rel, 'missing canonical');
  const h1s = html.match(/<h1[\s>]/g) ?? [];
  if (h1s.length !== 1) fail(rel, `expected one <h1>, found ${h1s.length}`);

  for (const m of html.matchAll(/<img\b[^>]*>/g)) {
    if (!/\balt="/.test(m[0])) fail(rel, `<img> without alt: ${m[0].slice(0, 80)}`);
  }
  for (const m of html.matchAll(/\s(?:href|src)="(\/[^"]*)"/g)) {
    const url = m[1];
    if (url.startsWith('//')) continue;
    if (!(await resolves(url))) fail(rel, `broken internal link ${url}`);
  }
  const og = html.match(/<meta property="og:image" content="https?:\/\/[^/]+(\/og\/[^"]+)"/)?.[1];
  if (og && !(await exists(join(DIST, og)))) fail(rel, `og:image ${og} was not built`);

  if (/lorem ipsum/i.test(visible)) fail(rel, 'lorem ipsum text');
  if (/\bTODO\b/.test(visible)) fail(rel, 'a TODO note is visible');
  if (/\b(placeholder text|draft version|not final|pending review)\b/i.test(visible)) fail(rel, 'an unfinished-content notice is visible');
}

const ARTICLES = fileURLToPath(new URL('../src/content/articles/', import.meta.url));
const PUBLIC = fileURLToPath(new URL('../public/', import.meta.url));
let guides = 0;
for (const name of await readdir(ARTICLES)) {
  if (name.startsWith('_') || !name.endsWith('.md')) continue;
  const [, front = '', body = ''] = (await readFile(join(ARTICLES, name), 'utf8')).match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/) ?? [];
  if (!/^status:\s*published\b/m.test(front)) continue;
  guides += 1;
  const pictures = [...body.replace(/<!--[\s\S]*?-->/g, '').matchAll(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)/g)];
  if (pictures.length === 0) fail(name, 'no picture. Add one from figures/library.json or draw a new one (docs/WRITING.md, "Pictures")');
  for (const [, alt, src, caption] of pictures) {
    if (!/^\/(figures|images)\/[a-z0-9/-]+\.(webp|jpe?g|png)$/.test(src)) fail(name, `picture ${src} must be a webp, jpg, or png file under /figures/ or /images/`);
    else if (!(await exists(join(PUBLIC, src)))) fail(name, `picture ${src} is not in public/`);
    else if ((await stat(join(PUBLIC, src))).size > 400_000) fail(name, `picture ${src} is larger than 400 KB`);
    if (alt.length < 40) fail(name, `the description of ${src} is too short (at least 40 characters)`);
    if (!caption) fail(name, `picture ${src} has no caption`);
  }
}

if (failures.length) {
  console.error(`verify-dist: ${failures.length} problem(s):\n- ${failures.join('\n- ')}`);
  process.exit(1);
}
console.log(`verify-dist: ${htmlFiles.length - 1} pages and the pictures in ${guides} guides OK.`);
