import { getCollection, type CollectionEntry } from 'astro:content';
import { toIsoDate } from './shared/dates';

export type Guide = CollectionEntry<'guides'>;
export type Note = CollectionEntry<'notes'>;
export type Adjuster = CollectionEntry<'adjusters'>;

export function guidePath(guide: Guide): string {
  return guide.data.permalink ?? `/guides/${guide.id}/`;
}

export function notePath(note: Note): string {
  return `/for-adjusters/notes/${note.id}/`;
}

export function guideOgImage(guide: Guide): string {
  return `/og/guides/${guide.id}.png`;
}

export function noteOgImage(note: Note): string {
  return `/og/notes/${note.id}.png`;
}

/**
 * Only published guides and notes reach the site. Drafts and placeholders get
 * no page, no list entry, no OG image, and no links (see unpublishedPaths).
 */
export function isPublished(entry: { data: { status: string } }): boolean {
  return entry.data.status === 'published';
}

/** Published guides, in list order. */
export async function getGuides(): Promise<Guide[]> {
  const all = await getCollection('guides', isPublished);
  return all.sort((a, b) => a.data.order - b.data.order);
}

/** Guides on one page of the /guides/ list. */
export const GUIDES_PER_PAGE = 10;

/** Page 1 is /guides/; later pages are /guides/page/2/ and on, so they can't clash with a guide's slug. */
export function guideListPath(page: number): string {
  return page <= 1 ? '/guides/' : `/guides/page/${page}/`;
}

export function guidePageCount(guideCount: number): number {
  return Math.max(1, Math.ceil(guideCount / GUIDES_PER_PAGE));
}

/** Published notes, in list order. */
export async function getNotes(): Promise<Note[]> {
  const all = await getCollection('notes', isPublished);
  return all.sort((a, b) => a.data.order - b.data.order);
}

/** Path of a published guide, or undefined while it is unpublished. For links written into pages by hand. */
export async function guideLink(id: string): Promise<string | undefined> {
  const guide = (await getGuides()).find((g) => g.id === id);
  return guide ? guidePath(guide) : undefined;
}

/** Paths of guides and notes that are not published. Links to them in Markdown become plain text. */
export async function unpublishedPaths(): Promise<Set<string>> {
  const guides = await getCollection('guides', (e) => !isPublished(e));
  const notes = await getCollection('notes', (e) => !isPublished(e));
  return new Set([...guides.map(guidePath), ...notes.map(notePath)]);
}

export async function getAdjusters(): Promise<Adjuster[]> {
  const all = await getCollection('adjusters');
  return all.sort((a, b) =>
    a.data.businessName.localeCompare(b.data.businessName, 'en', { sensitivity: 'base' }),
  );
}

export function iso(date: Date): string {
  return toIsoDate(date);
}

/** Two-digit row number: 1 -> "01". */
export function rowNumber(i: number): string {
  return String(i + 1).padStart(2, '0');
}

/** H2/H3 headings of a rendered Markdown entry, for the table of contents. */
export function entryHeadings(entry: { rendered?: { metadata?: Record<string, unknown> } }): import('astro').MarkdownHeading[] {
  const h = entry.rendered?.metadata?.headings;
  return Array.isArray(h) ? (h as import('astro').MarkdownHeading[]) : [];
}
