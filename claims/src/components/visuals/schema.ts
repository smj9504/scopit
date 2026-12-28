/**
 * Drawings written in a guide's or note's front matter (`visuals:`). The page
 * (Visual.astro) and the share image (pages/og/) both draw them from here, so a
 * new guide gets its drawings without new code. How to write each type:
 * docs/WRITING.md.
 *
 * The first one is shown under the summary and on the share image. Every other
 * one goes where the text has a line with only [[visual:its-id]].
 */
import { z } from 'astro/zod';
import { ICON_NAMES } from './icons';
import { SCENES, SCENE_NAMES } from './scenes';

const base = {
  id: z.string().regex(/^[a-z0-9-]+$/),
  title: z.string().max(60),
  /** One line of context. Says so when the numbers or names are made up. */
  note: z.string().max(160),
};
const icon = z.enum(ICON_NAMES);

/** Things that happen in order, joined by a line. */
const steps = z.object({
  ...base,
  type: z.literal('steps'),
  steps: z.array(z.object({ icon, title: z.string().max(60), detail: z.string().max(180) })).min(3).max(7),
});

/** Two or three short lists side by side. */
const compare = z.object({
  ...base,
  type: z.literal('compare'),
  columns: z
    .array(
      z.object({
        icon,
        title: z.string().max(40),
        /** "yes" and "no" put a tick or a cross on each line. */
        mark: z.enum(['yes', 'no', 'dot']).default('dot'),
        items: z.array(z.string().max(120)).min(1).max(7),
      }),
    )
    .min(2)
    .max(3),
});

/** Amounts drawn to one scale. Every value is also written out. */
const bars = z
  .object({
    ...base,
    type: z.literal('bars'),
    unit: z.enum(['usd', 'days', 'sqft']).default('usd'),
    /** What each part of a bar stands for, left to right. */
    parts: z.array(z.string().max(40)).min(1).max(3),
    rows: z.array(z.object({ name: z.string().max(60), values: z.array(z.number().min(0)) })).min(1).max(5),
  })
  .refine((b) => b.rows.every((r) => r.values.length === b.parts.length), 'Each row needs one value for each part.');

/** A sample form or letter, with numbered notes on the parts to look at. */
const document = z
  .object({
    ...base,
    type: z.literal('document'),
    heading: z.string().max(60),
    fields: z
      .array(z.object({ label: z.string().max(40), value: z.string().max(220), mark: z.number().int().positive().optional() }))
      .max(8)
      .default([]),
    table: z
      .object({
        columns: z.array(z.object({ label: z.string().max(28), mark: z.number().int().positive().optional() })).min(2).max(6),
        rows: z.array(z.array(z.string().max(90))).min(1).max(7),
      })
      .optional(),
    notes: z.array(z.object({ title: z.string().max(60), detail: z.string().max(200) })).max(7).default([]),
  })
  .refine((d) => d.fields.length > 0 || d.table, 'A document needs fields or a table.')
  .refine((d) => !d.table || d.table.rows.every((r) => r.length === d.table?.columns.length), 'Each table row needs one cell per column.')
  .refine((d) => {
    const marks = [...d.fields, ...(d.table?.columns ?? [])].flatMap((x) => (x.mark ? [x.mark] : []));
    return marks.length === d.notes.length && marks.every((m) => m <= d.notes.length) && new Set(marks).size === marks.length;
  }, 'Each note needs exactly one mark with its number.');

/** A 3D picture from scenes.ts, with or without numbered pins. */
const scene = z
  .object({
    ...base,
    type: z.literal('scene'),
    scene: z.enum(SCENE_NAMES),
    /** Numbered pins, in reading order, with the text of each under the picture. */
    labels: z.array(z.object({ at: z.string(), title: z.string().max(50), detail: z.string().max(180) })).max(8).default([]),
  })
  .refine((s) => s.labels.every((l) => l.at in SCENES[s.scene].spots), 'A label points at a spot this scene does not have.')
  .refine((s) => new Set(s.labels.map((l) => l.at)).size === s.labels.length, 'Two labels point at the same spot.');

export const visual = z.discriminatedUnion('type', [steps, compare, bars, document, scene]);
export type VisualData = z.infer<typeof visual>;
export type VisualOf<T extends VisualData['type']> = Extract<VisualData, { type: T }>;

export const visuals = z
  .array(visual)
  .refine((v) => new Set(v.map((x) => x.id)).size === v.length, 'Two drawings have the same id.')
  .default([]);

/** "$1,200", "3 days", "120 sq ft". */
export function amount(n: number, unit: VisualOf<'bars'>['unit']): string {
  const s = n.toLocaleString('en-US');
  if (unit === 'usd') return `$${s}`;
  if (unit === 'days') return `${s} ${n === 1 ? 'day' : 'days'}`;
  return `${s} sq ft`;
}

/** Bar colors, in the order of `parts`. The first two match the premium guide's chart. */
export const BAR_COLORS = ['#3d75d8', '#8f877d', '#b4c9ef'];

/** A paragraph that is only [[visual:id]], as Markdown renders it. */
export const VISUAL_MARKER = /<p>\s*\[\[visual:([a-z0-9-]+)\]\]\s*<\/p>/g;

/**
 * Cut rendered Markdown at its markers. Fails when a drawing after the first
 * is not placed, is placed twice, or does not exist, so a build never ships a
 * raw marker or a lost drawing.
 */
export function splitAtVisuals(html: string, all: VisualData[], where: string): (string | VisualData)[] {
  const out: (string | VisualData)[] = [];
  const placed = new Set<string>();
  let from = 0;
  for (const m of html.matchAll(VISUAL_MARKER)) {
    const found = all.find((v) => v.id === m[1]);
    if (!found) throw new Error(`${where}: [[visual:${m[1]}]] has no drawing with that id.`);
    if (placed.has(found.id)) throw new Error(`${where}: [[visual:${m[1]}]] is used twice.`);
    placed.add(found.id);
    out.push(html.slice(from, m.index), found);
    from = m.index + m[0].length;
  }
  out.push(html.slice(from));
  if (all[0] && placed.has(all[0].id)) throw new Error(`${where}: "${all[0].id}" is the first drawing, which is already shown at the top.`);
  const lost = all.slice(1).filter((v) => !placed.has(v.id));
  if (lost.length) throw new Error(`${where}: put [[visual:${lost[0]?.id}]] on a line of its own in the text.`);
  if (out.some((p) => typeof p === 'string' && p.includes('[[visual:'))) {
    throw new Error(`${where}: a [[visual:…]] marker must be on a line of its own, with empty lines around it.`);
  }
  return out;
}
