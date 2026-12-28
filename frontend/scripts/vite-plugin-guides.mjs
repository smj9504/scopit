/**
 * Vite plugin: Markdown guides for /guides.
 *
 * One guide = one file: src/content/guides/<slug>.md (files starting with "_"
 * are ignored; see _template.md). The plugin turns the folder into:
 *
 *   virtual:guides      GUIDES (metadata for every published guide, newest
 *                       first) and GUIDE_LOADERS (slug -> lazy import of the
 *                       rendered body), for the browser.
 *   virtual:guides-ssr  GUIDE_HTML (slug -> rendered body), for the build-time
 *                       SSR prerender (src/entrySeo.tsx).
 *   <slug>.md imports   `export default html` — the body rendered at build
 *                       time, so the browser never ships a Markdown parser.
 *
 * From the Markdown it derives the table of contents (## headings), the FAQ
 * for FAQPage JSON-LD (### questions under "## Frequently asked questions"),
 * reading time, and width/height for local images. Front matter is validated
 * and a bad guide fails the build with a message naming the file.
 *
 * Scheduling: a guide whose `published` date is after today (US Eastern) is
 * left out of a production build, and so is `draft: true`. The dev server
 * shows both so they can be previewed. .github/workflows/guides-publish.yml
 * rebuilds the site on the morning a scheduled guide's date arrives.
 */
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { Marked } from 'marked';

const VIRTUAL_INDEX = 'virtual:guides';
const VIRTUAL_SSR = 'virtual:guides-ssr';
const RESOLVED_INDEX = '\0' + VIRTUAL_INDEX;
const RESOLVED_SSR = '\0' + VIRTUAL_SSR;
const FAQ_HEADING = 'Frequently asked questions';

const REQUIRED = [
  'title', 'description', 'h1', 'dek', 'shortAnswer', 'cardSummary',
  'breadcrumbName', 'published', 'cta', 'ctaHeading', 'ctaBody',
];
const LIMITS = { title: 60, description: 160 };
// Optional `topic`: the icon and label a guide gets in the lists (GuideList.tsx).
const TOPICS = ['packing', 'cabinets', 'bathrooms', 'estimates'];
const DEFAULT_TOPIC = 'estimates';

const norm = (p) => p.replace(/\\/g, '/');

/** Today's date (YYYY-MM-DD) in US Eastern time, where the site's audience is. */
export function todayEastern(now = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/New_York',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(now);
}

export function slugify(text) {
  return text
    .toLowerCase()
    .replace(/&[a-z]+;/g, '')
    .replace(/[’'"]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

/** Front matter: `key: value` lines between two `---` lines. Values are single-line strings. */
function parseFrontMatter(src, file) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(src);
  if (!m) throw new Error(`[guides] ${file}: missing front matter (--- ... ---) at the top`);
  const data = {};
  for (const raw of m[1].split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const i = line.indexOf(':');
    if (i < 0) throw new Error(`[guides] ${file}: front matter line has no "key: value": ${line}`);
    data[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return { data, body: src.slice(m[0].length) };
}

/** "Label -> /path" */
function parseLink(value, key, file) {
  const parts = value.split('->').map((s) => s.trim());
  if (parts.length !== 2 || !parts[1].startsWith('/')) {
    throw new Error(`[guides] ${file}: "${key}" must look like "Button label -> /path", got: ${value}`);
  }
  return { label: parts[0], to: parts[1] };
}

/** Pixel size of a PNG or JPEG, or null. */
function imageSize(path) {
  try {
    const b = readFileSync(path);
    if (b.readUInt32BE(0) === 0x89504e47) return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
    if (b[0] === 0xff && b[1] === 0xd8) {
      let o = 2;
      while (o < b.length) {
        if (b[o] !== 0xff) return null;
        const marker = b[o + 1];
        const len = b.readUInt16BE(o + 2);
        if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
          return { height: b.readUInt16BE(o + 5), width: b.readUInt16BE(o + 7) };
        }
        o += 2 + len;
      }
    }
  } catch {
    /* fall through */
  }
  return null;
}

const escapeAttr = (s) => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const plain = (s) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim();

function renderGuide(file, src, publicDir) {
  const { data, body } = parseFrontMatter(src, file);
  const slug = file.replace(/\.md$/, '');
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) {
    throw new Error(`[guides] ${file}: file name must be lowercase-words-with-dashes.md`);
  }
  for (const k of REQUIRED) {
    if (!data[k]) throw new Error(`[guides] ${file}: front matter is missing "${k}"`);
  }
  for (const [k, max] of Object.entries(LIMITS)) {
    if (data[k].length > max) {
      throw new Error(`[guides] ${file}: "${k}" is ${data[k].length} characters; keep it to ${max} or fewer`);
    }
  }
  for (const k of ['published', 'updated']) {
    if (data[k] && !/^\d{4}-\d{2}-\d{2}$/.test(data[k])) throw new Error(`[guides] ${file}: "${k}" must be YYYY-MM-DD`);
  }

  if (data.topic && !TOPICS.includes(data.topic)) {
    throw new Error(`[guides] ${file}: "topic" must be one of ${TOPICS.join(', ')}, got: ${data.topic}`);
  }

  const toc = [];
  const usedIds = new Set();
  const marked = new Marked({ gfm: true });
  marked.use({
    renderer: {
      heading({ tokens, depth }) {
        const inner = this.parser.parseInline(tokens);
        if (depth === 1) throw new Error(`[guides] ${file}: don't use "# " headings in the body; the page title is the H1`);
        let id = slugify(plain(inner)) || 'section';
        while (usedIds.has(id)) id += '-2';
        usedIds.add(id);
        if (depth === 2) toc.push({ id, label: plain(inner) });
        return `<h${depth} id="${id}">${inner}</h${depth}>\n`;
      },
      image({ href, title, text }) {
        let dims = '';
        if (href.startsWith('/')) {
          const size = imageSize(join(publicDir, href));
          if (!size) throw new Error(`[guides] ${file}: image not found or unreadable in public/: ${href}`);
          dims = ` width="${size.width}" height="${size.height}"`;
        }
        const img = `<img src="${escapeAttr(href)}" alt="${escapeAttr(text)}"${dims} loading="lazy" decoding="async">`;
        // Tapping a figure opens the full-size file, so labels can be zoomed on a phone.
        const zoom = href.startsWith('/') ? `<a href="${escapeAttr(href)}" target="_blank" aria-label="Open full-size picture: ${escapeAttr(text)}">${img}</a>` : img;
        return title ? `<figure>${zoom}<figcaption>${title}</figcaption></figure>` : img;
      },
      link({ href, title, tokens }) {
        const inner = this.parser.parseInline(tokens);
        const t = title ? ` title="${escapeAttr(title)}"` : '';
        const external = /^https?:\/\//.test(href);
        return `<a href="${escapeAttr(href)}"${t}${external ? ' rel="noopener" target="_blank"' : ''}>${inner}</a>`;
      },
    },
  });

  // A paragraph holding only an image renders as a <figure>, not <p><figure>.
  // Tables get a wrapper that scrolls sideways on a phone.
  const html = marked
    .parse(body)
    .replace(/<p>(<figure>[\s\S]*?<\/figure>)<\/p>/g, '$1')
    .replace(/<table>[\s\S]*?<\/table>/g, '<div class="guide-table">$&</div>');

  // FAQ: ### questions under "## Frequently asked questions", answer = text until the next heading.
  const faqs = [];
  const faqStart = html.indexOf(`>${FAQ_HEADING}</h2>`);
  if (faqStart < 0) throw new Error(`[guides] ${file}: add a "## ${FAQ_HEADING}" section with ### questions`);
  const faqEnd = html.indexOf('<h2', faqStart);
  const faqHtml = html.slice(faqStart, faqEnd < 0 ? undefined : faqEnd);
  const re = /<h3[^>]*>([\s\S]*?)<\/h3>([\s\S]*?)(?=<h3|$)/g;
  let m;
  while ((m = re.exec(faqHtml))) faqs.push({ q: plain(m[1]), a: plain(m[2]) });
  if (faqs.length === 0) throw new Error(`[guides] ${file}: the FAQ section has no "### " questions`);

  const words = plain(html).split(' ').length + data.shortAnswer.split(/\s+/).length;
  const meta = {
    slug,
    path: `/guides/${slug}`,
    title: data.title,
    description: data.description,
    h1: data.h1,
    dek: data.dek,
    shortAnswer: data.shortAnswer,
    cardSummary: data.cardSummary,
    breadcrumbName: data.breadcrumbName,
    topic: data.topic || DEFAULT_TOPIC,
    published: data.published,
    // A guide written ahead of its publish date shows the publish date, not the writing date.
    updated: data.updated && data.updated > data.published ? data.updated : data.published,
    readingMinutes: Math.max(1, Math.round(words / 230)),
    draft: data.draft === 'true',
    primaryCta: parseLink(data.cta, 'cta', file),
    secondaryCta: data.cta2 ? parseLink(data.cta2, 'cta2', file) : undefined,
    ctaHeading: data.ctaHeading,
    ctaBody: data.ctaBody,
    toc,
    faqs,
  };
  return { meta, html };
}

/**
 * A link to a guide that isn't out yet would be a "not found" page. Until that
 * guide's day the link is plain text, and the rebuild that morning turns it on.
 * status: slug -> true when the guide is live. An unknown slug stops the build.
 */
export function unlinkPending(html, status, file) {
  return html.replace(/<a href="\/guides\/([^"#?]+)[^"]*"[^>]*>([\s\S]*?)<\/a>/g, (link, slug, inner) => {
    if (!status.has(slug)) throw new Error(`[guides] ${file}: links to /guides/${slug}, and there is no such guide`);
    return status.get(slug) ? link : inner;
  });
}

export default function guidesPlugin(options = {}) {
  let root = process.cwd();
  let dir;
  let publicDir;
  // The dev server previews drafts and scheduled guides; builds publish only what is due.
  let preview = false;
  let reported = false;

  const files = () =>
    readdirSync(dir)
      .filter((f) => f.endsWith('.md') && !f.startsWith('_'))
      .sort();

  const isLive = (draft, date) => preview || (!draft && date <= todayEastern());

  const guideStatus = () =>
    new Map(
      files().map((f) => {
        const { data } = parseFrontMatter(readFileSync(join(dir, f), 'utf-8'), f);
        return [f.replace(/\.md$/, ''), isLive(data.draft === 'true', data.published)];
      }),
    );

  const published = () => {
    const today = todayEastern();
    const all = files().map((f) => ({ file: f, ...renderGuide(f, readFileSync(join(dir, f), 'utf-8'), publicDir) }));
    const live = all.filter((g) => isLive(g.meta.draft, g.meta.published));
    // Same rule for the second button as for links in the text.
    const status = guideStatus();
    for (const { meta } of live) {
      const slug = /^\/guides\/([^#?]+)/.exec(meta.secondaryCta?.to ?? '')?.[1];
      if (slug && !status.get(slug)) meta.secondaryCta = undefined;
    }
    if (!preview && !reported) {
      // Both virtual modules load this in each build; report once per build.
      reported = true;
      for (const g of all) {
        if (g.meta.draft) console.log(`[guides] draft, not published: ${g.file}`);
        else if (g.meta.published > today) console.log(`[guides] scheduled for ${g.meta.published}: ${g.file}`);
      }
      console.log(`[guides] ${live.length} published as of ${today} (US Eastern)`);
    }
    return live.sort(
      (a, b) => b.meta.published.localeCompare(a.meta.published) || a.meta.slug.localeCompare(b.meta.slug),
    );
  };

  const isGuideFile = (id) => {
    const p = norm(id.split('?')[0]);
    return p.endsWith('.md') && p.toLowerCase().startsWith(norm(dir).toLowerCase() + '/');
  };

  return {
    name: 'scopit-guides',
    enforce: 'pre',
    configResolved(config) {
      root = config.root;
      preview = config.command === 'serve';
      dir = resolve(root, options.dir || 'src/content/guides');
      publicDir = config.publicDir || resolve(root, 'public');
      if (!existsSync(dir)) throw new Error(`[guides] folder not found: ${dir}`);
    },
    resolveId(id) {
      if (id === VIRTUAL_INDEX) return RESOLVED_INDEX;
      if (id === VIRTUAL_SSR) return RESOLVED_SSR;
      return null;
    },
    load(id) {
      if (id !== RESOLVED_INDEX && id !== RESOLVED_SSR) return null;
      const guides = published();
      for (const f of files()) this.addWatchFile(join(dir, f));
      const rel = (f) => JSON.stringify('/' + norm(join(options.dir || 'src/content/guides', f)));
      if (id === RESOLVED_INDEX) {
        const loaders = guides.map((g) => `  ${JSON.stringify(g.meta.slug)}: () => import(${rel(g.file)}),`).join('\n');
        return (
          `export const GUIDES = ${JSON.stringify(guides.map((g) => g.meta), null, 2)};\n` +
          `export const GUIDE_LOADERS = {\n${loaders}\n};\n`
        );
      }
      const imports = guides.map((g, i) => `import g${i} from ${rel(g.file)};`).join('\n');
      const map = guides.map((g, i) => `  ${JSON.stringify(g.meta.slug)}: g${i},`).join('\n');
      return `${imports}\nexport const GUIDE_HTML = {\n${map}\n};\n`;
    },
    transform(code, id) {
      if (!isGuideFile(id)) return null;
      const file = norm(id.split('?')[0]).split('/').pop();
      const { html } = renderGuide(file, code, publicDir);
      return { code: `export default ${JSON.stringify(unlinkPending(html, guideStatus(), file))};\n`, map: null };
    },
    configureServer(server) {
      // A guide added, removed or edited in dev updates the index without a restart.
      const refresh = (path) => {
        if (!isGuideFile(path)) return;
        for (const vid of [RESOLVED_INDEX, RESOLVED_SSR]) {
          const mod = server.moduleGraph.getModuleById(vid);
          if (mod) server.moduleGraph.invalidateModule(mod);
        }
        server.ws.send({ type: 'full-reload' });
      };
      server.watcher.add(dir);
      server.watcher.on('add', refresh);
      server.watcher.on('unlink', refresh);
      server.watcher.on('change', refresh);
    },
  };
}
