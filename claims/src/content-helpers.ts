import { getCollection, type CollectionEntry } from 'astro:content';
import { isLive, toIsoDate } from './shared/dates';
import type { SceneName } from './components/visuals/scenes';
import type { VisualData } from './components/visuals/schema';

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
 * Only published guides and notes whose date has come reach the site. Drafts,
 * placeholders and scheduled posts get no page, no list entry, no OG image,
 * and no links (see unpublishedPaths). The day turns over in Eastern time.
 */
export function isPublished(entry: { data: { status: string; date: Date } }): boolean {
  return isLive(entry.data);
}

type Sortable = { id: string; data: { date: Date; order: number } };

/** Newest first; entries with the same date go by `order`. */
export function newestFirst(a: Sortable, b: Sortable): number {
  return b.data.date.getTime() - a.data.date.getTime() || a.data.order - b.data.order || a.id.localeCompare(b.id);
}

/** Published guides, newest first. */
export async function getGuides(): Promise<Guide[]> {
  const all = await getCollection('guides', (e) => isPublished(e));
  return all.sort(newestFirst);
}

/** Picture for lists: the entry's first 3D scene, or the one that fits its older drawing. */
const FIGURE_SCENE: Record<string, SceneName> = { 'photo-map': 'kitchen-leak', 'deductible-math': 'claim-payment' };
function thumb(data: { figure?: string; visuals: VisualData[] }): SceneName | undefined {
  if (data.figure) return FIGURE_SCENE[data.figure];
  const scene = data.visuals.find((v) => v.type === 'scene');
  return scene?.type === 'scene' ? scene.scene : undefined;
}

/** A note as a row in a list. */
export function noteRow(note: Note) {
  return {
    title: note.data.title,
    description: note.data.description,
    path: notePath(note),
    lastReviewed: note.data.lastReviewed,
    thumb: thumb(note.data),
  };
}

/** A guide as a row in a list. `flag` marks contractor guides where both kinds are listed together. */
export function guideRow(guide: Guide, flag = true) {
  return {
    title: guide.data.title,
    description: guide.data.description,
    path: guidePath(guide),
    lastReviewed: guide.data.lastReviewed,
    thumb: thumb(guide.data),
    flag: flag && guide.data.audience === 'contractor' ? 'For contractors' : undefined,
  };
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

/** Published notes, newest first. */
export async function getNotes(): Promise<Note[]> {
  const all = await getCollection('notes', (e) => isPublished(e));
  return all.sort(newestFirst);
}

/** Path of a published guide, or undefined while it is unpublished. For links written into pages by hand. */
export async function guideLink(id: string): Promise<string | undefined> {
  const guide = (await getGuides()).find((g) => g.id === id);
  return guide ? guidePath(guide) : undefined;
}

/** Paths of guides and notes that are not on the site (drafts and scheduled posts). Links to them in Markdown become plain text. */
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
