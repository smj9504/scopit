import { getCollection, type CollectionEntry } from 'astro:content';
import { todayIso, toIsoDate } from './shared/dates';
import { TOPICS } from './shared/services';

export type Article = CollectionEntry<'articles'>;

export function articlePath(a: Article): string {
  return `/guides/${a.id}/`;
}

export function articleOgImage(a: Article): string {
  return `/og/guides/${a.id}.png`;
}

export function topicPath(code: string): string {
  return `/topics/${code}/`;
}

/**
 * Live on the site: published, and the publish date has come (US Eastern,
 * on the day of the build). Everything else gets no page, no list entry, no
 * share image, and Markdown links to it become plain text.
 */
export function isLive(a: Article, today = todayIso()): boolean {
  return a.data.status === 'published' && toIsoDate(a.data.date) <= today;
}

/** Live articles, newest first. */
export async function getArticles(): Promise<Article[]> {
  const today = todayIso();
  const all = await getCollection('articles', (a) => isLive(a, today));
  return all.sort((a, b) => b.data.date.getTime() - a.data.date.getTime() || a.data.title.localeCompare(b.data.title));
}

export const ARTICLES_PER_PAGE = 12;

/** Page 1 is /guides/; later pages are /guides/page/2/ and on. */
export function articleListPath(page: number): string {
  return page <= 1 ? '/guides/' : `/guides/page/${page}/`;
}

export function articlePageCount(count: number): number {
  return Math.max(1, Math.ceil(count / ARTICLES_PER_PAGE));
}

/** Topics that have at least one live article, with their articles, in the site's topic order. */
export async function getTopics(): Promise<{ code: string; label: string; blurb: string; articles: Article[] }[]> {
  const articles = await getArticles();
  return TOPICS.map((t) => ({ ...t, articles: articles.filter((a) => a.data.category === t.code) })).filter((t) => t.articles.length > 0);
}

/** Paths of articles that are not live yet. Links to them in Markdown become plain text. */
export async function hiddenPaths(): Promise<Set<string>> {
  const today = todayIso();
  const hidden = await getCollection('articles', (a) => !isLive(a, today));
  return new Set(hidden.map(articlePath));
}

/** H2/H3 headings of a rendered Markdown entry, for the table of contents. */
export function entryHeadings(entry: { rendered?: { metadata?: Record<string, unknown> } }): import('astro').MarkdownHeading[] {
  const h = entry.rendered?.metadata?.headings;
  return Array.isArray(h) ? (h as import('astro').MarkdownHeading[]) : [];
}

export function rowNumber(i: number): string {
  return String(i + 1).padStart(2, '0');
}
