/**
 * What the guides' drawings say. The drawings on the page (PhotoMap.astro and
 * the others here) and the share images (pages/og/) both read it, so they can't
 * drift apart. Each drawing only restates its guide: keep this in step with the
 * guide's text.
 */
import type { FigureName } from './names';

export const FIGURE_TEXT: Record<FigureName, { title: string; note: string }> = {
  'photo-map': {
    title: 'What to photograph',
    note: 'Once it is safe, get each of these shots.',
  },
  'deductible-math': {
    title: 'What is left after the deductible',
    note: 'Made-up numbers. They assume every cost is covered and that no limits or depreciation apply.',
  },
  'repair-timeline': {
    title: 'Put your records on a timeline',
    note: 'If you aren’t sure of a date, say so. Don’t wait for every record before you contact your insurer.',
  },
  'who-works-for-whom': {
    title: 'Who works for whom',
    note: 'Before you sign anything, ask: Who do you work for, and who pays you?',
  },
};

/**
 * The photos in "Photograph everything before it is moved" in
 * before-you-repair-water-damage-checklist.md, in its order. x, y, w and h place
 * each camera frame in the kitchen drawn by photo-map-scene.ts (960 × 520).
 */
export const PHOTO_SHOTS = [
  { title: 'The source.', detail: 'Before anyone repairs it.', x: 392, y: 262, w: 136, h: 136 },
  { title: 'Each room.', detail: 'From the doorway or a corner.', x: 36, y: 36, w: 888, h: 448 },
  { title: 'Close-ups.', detail: 'Use a tape measure to show how high the water reached.', x: 620, y: 272, w: 100, h: 172 },
  { title: 'Your belongings.', detail: 'Include brands and model numbers.', x: 54, y: 238, w: 152, h: 218 },
  { title: 'Work in progress.', detail: 'Any opened wall, floor, or cabinet.', x: 738, y: 226, w: 178, h: 188 },
];

/**
 * The two made-up examples in will-a-claim-raise-your-premium.md. Keep them the
 * same as the guide's table, which is also the chart's table view.
 */
export const DEDUCTIBLE = 2500;
export const DEDUCTIBLE_EXAMPLES = [
  { name: 'Example A', cost: 3000 },
  { name: 'Example B', cost: 18000 },
];

/**
 * The timeline and the records to add to it, from "Records that help" in
 * can-you-file-a-claim-after-repairs.md. No deadlines here: those stay in the
 * guide's state table, with their sources. Each icon is a path in a 24 × 24 box.
 */
export const TIMELINE_STEPS = [
  {
    event: 'You found the damage',
    records: 'Photos, videos, texts, and the names of people who saw it',
    // Camera
    icon: 'M4 8h3l2-3h6l2 3h3v11H4zM12 16.5a3.25 3.25 0 1 0 0-6.5 3.25 3.25 0 0 0 0 6.5z',
  },
  {
    event: 'The plumber came',
    records: 'The invoice or report, and the part that failed',
    // Pipe elbow with a drip
    icon: 'M3 5h3v8H3zM6 6.5h6a5.5 5.5 0 0 1 5.5 5.5v1M6 11.5h5a1 1 0 0 1 1 1v.5M10 13h9.5v3H10zM14.75 18.5v2.5',
  },
  {
    event: 'Wet materials were removed',
    records: 'Drying records, photos, and any material that is left',
    // Water drop
    icon: 'M12 3.5c3.5 4.2 6 7.2 6 10.5a6 6 0 0 1-12 0c0-3.3 2.5-6.3 6-10.5zM9 14.5a3 3 0 0 0 3 3',
  },
  {
    event: 'Repairs started and ended',
    records: 'Estimates, contracts, itemized invoices, and proof of payment',
    // Itemized invoice
    icon: 'M6 3.5h12v17l-2.4-1.6-1.8 1.6-1.8-1.6-1.8 1.6-1.8-1.6L6 20.5zM9 8h6M9 11.5h6M9 15h3',
  },
  {
    event: 'You contacted your insurer',
    records: 'The date, the person’s name, and the main points of the call',
    // Phone
    icon: 'M6 4h3.2l1.5 4-2 1.6a11 11 0 0 0 5.7 5.7l1.6-2 4 1.5V18a2 2 0 0 1-2.2 2A15.5 15.5 0 0 1 4 6.2 2 2 0 0 1 6 4z',
  },
];

/**
 * The table in what-is-a-public-adjuster.md as two groups: who works for, and
 * is paid by, the insurer or you. Each icon is a path in a 24 × 24 box.
 */
export const WHO_GROUPS = [
  {
    payer: 'The insurer',
    label: 'They work for the insurer, and the insurer pays them',
    // Office building
    icon: 'M5 20.5v-17h10v17M15 9.5h4v11M3 20.5h18M8 7h1M11 7h1M8 10.5h1M11 10.5h1M8 14h1M11 14h1M9 20.5v-3h2v3',
    people: [
      { name: 'Company adjuster', detail: 'An employee. Reviews the damage and claim.' },
      { name: 'Independent adjuster', detail: 'Not an employee, but does the same work.' },
    ],
  },
  {
    payer: 'You',
    label: 'They work for you, and you pay them',
    // House
    icon: 'M3.5 11.5 12 4l8.5 7.5M6 9.5v11h12v-11M10 20.5v-6h4v6',
    people: [
      { name: 'Public adjuster', detail: 'Helps prepare and negotiate your claim.' },
      { name: 'Contractor', detail: 'Prices and does the repair work.' },
    ],
  },
];

export const usd = (n: number) => `$${n.toLocaleString('en-US')}`;
