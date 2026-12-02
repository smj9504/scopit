/**
 * Line drawings for the repair categories (48 × 48). Each one shows the
 * problem itself: the black lines are the part of the building, the colored
 * lines are what went wrong (the leak, the crack, the spark). Used on the
 * message form's tiles, topic pages, and directory chips, by both the static
 * pages and the server-rendered ones, so they live here as plain strings.
 */

interface Icon {
  /** Building parts, drawn in the text color. */
  base: string;
  /** The problem, drawn in the accent color. */
  accent: string;
  color: string;
}

const WATER = '#2f6fd0';
const RUST = '#c2410c';
const AMBER = '#b86e00';
const FIRE = '#d9481c';
const MOLD = '#4d7c0f';
const AIR = '#0e7490';

const drop = (x: number, y: number, s = 1) =>
  `<path d="M${x} ${y} c${-1.6 * s} ${2.3 * s} ${-2.4 * s} ${3.6 * s} ${-2.4 * s} ${4.7 * s} a${2.4 * s} ${2.4 * s} 0 0 0 ${4.8 * s} 0 c0 ${-1.1 * s} ${-0.8 * s} ${-2.4 * s} ${-2.4 * s} ${-4.7 * s}z"/>`;

export const ICONS: Record<string, Icon> = {
  roofing: {
    base: '<path d="M5 24 L12 18.1 M16 14.7 L24 8 L43 24"/><path d="M32 14.7 V9 H36 V18.1"/><path d="M10 20.5 V40 H38 V20.5"/><path d="M20 40 V31 H28 V40"/>',
    accent: `<path d="M12 18.1 L16 14.7" stroke-dasharray="1.5 2"/>${drop(14, 21)}`,
    color: WATER,
  },
  siding: {
    base: '<path d="M8 10 H40 V38 H8 Z"/><path d="M8 17 H40 M8 24 H40 M8 31 H40"/>',
    accent: '<path d="M19 17 L22.5 20 L20.5 22 L24 24"/><path d="M34 31 L40 33.5"/>',
    color: RUST,
  },
  gutters: {
    base: '<path d="M4 9 H44"/><path d="M6 12 H42 L40 18 H8 Z"/><path d="M36 18 V40 M40 18 V40"/><path d="M34 40 H42"/>',
    accent: '<path d="M13 21 V25 M19 21 V29 M25 21 V26 M13 30 V31 M25 30 V32" stroke-dasharray="3 2.5"/>',
    color: WATER,
  },
  'water-damage': {
    base: '<path d="M4 10 H44"/><path d="M38 10 V40"/><path d="M4 40 H44"/>',
    accent: `<path d="M11 10 c0 3.2 3 4.4 7 4.4 s7 -1.2 7 -4.4"/>${drop(18, 18)}<path d="M9 38 c3 -2.6 15 -2.6 18 0"/>`,
    color: WATER,
  },
  plumbing: {
    base: '<path d="M4 14 H26 a8 8 0 0 1 8 8 V44"/><path d="M4 22 H26 V44"/><path d="M13 11.5 V24.5"/><path d="M23.5 33 H36.5"/>',
    accent: `${drop(13, 28)}<path d="M8 26.5 L6 28.5 M18 26.5 L20 28.5"/>`,
    color: WATER,
  },
  electrical: {
    base: '<path d="M11 8 h18 a3 3 0 0 1 3 3 v26 a3 3 0 0 1 -3 3 h-18 a3 3 0 0 1 -3 -3 v-26 a3 3 0 0 1 3 -3z"/><path d="M16.5 17 v5 M23.5 17 v5"/><path d="M18 31 a2 2 0 0 1 4 0 v2 h-4z"/>',
    accent: '<path d="M42 8 L37 16 H42 L37 24"/><path d="M36 28 L40 30"/>',
    color: AMBER,
  },
  hvac: {
    base: '<path d="M7 12 h26 a2 2 0 0 1 2 2 v24 a2 2 0 0 1 -2 2 h-26 a2 2 0 0 1 -2 -2 v-24 a2 2 0 0 1 2 -2z"/><circle cx="20" cy="26" r="9"/><path d="M20 26 L24 19 M20 26 L12.5 27 M20 26 L23.5 33.5"/><circle cx="20" cy="26" r="1.5"/>',
    accent: '<path d="M39 17 c2.4 2 2.4 4 0 6 s-2.4 4 0 6 s2.4 4 0 6"/><path d="M44 20 c2 1.7 2 3.3 0 5 s-2 3.3 0 5"/>',
    color: AIR,
  },
  mold: {
    base: '<path d="M6 8 H42 V40 H6 Z"/><path d="M6 34 H42"/>',
    accent:
      '<g fill="currentColor" stroke="none"><circle cx="14" cy="26" r="2.6"/><circle cx="19.5" cy="29.5" r="1.7"/><circle cx="11" cy="31" r="1.4"/><circle cx="17.5" cy="22.5" r="1.2"/><circle cx="30" cy="14" r="2.1"/><circle cx="34.5" cy="17" r="1.4"/><circle cx="27" cy="18" r="1.1"/><circle cx="24" cy="27" r="1"/></g>',
    color: MOLD,
  },
  'fire-smoke': {
    base: '<path d="M7 22 L24 8 L41 22"/><path d="M11 19 V40 H37 V19"/>',
    accent:
      '<path d="M24 38 c-4.6 0 -7 -3.2 -7 -6.6 c0 -3.8 2.8 -5.6 3.8 -9.4 c1.8 1.8 2.9 3.7 2.9 5.6 c1 -1 1.8 -2.2 2 -3.8 c2.6 2.6 5.3 4.8 5.3 7.8 c0 3.6 -2.6 6.4 -7 6.4z"/>',
    color: FIRE,
  },
  'drywall-paint': {
    base: '<path d="M4 6 H26 V42 H4"/><path d="M31 6 h11 a2 2 0 0 1 2 2 v4 a2 2 0 0 1 -2 2 h-11 a2 2 0 0 1 -2 -2 v-4 a2 2 0 0 1 2 -2z"/><path d="M44 10 h2 v8 h-10 v6"/><path d="M36 24 v16"/>',
    accent: '<path d="M10 21 l3 -3 l3 2 l3 -2 l2 4 l-2 3 l1 4 l-4 1 l-3 -2 l-3 1 l-1 -4 z"/>',
    color: RUST,
  },
  flooring: {
    base: '<path d="M4 40 L12 14 H36 L44 40 Z"/><path d="M18 14 L16 40 M24 14 V40 M30 14 L32 40"/><path d="M13.5 24 H18.5 M24 20 H30.5 M17 33 H24"/>',
    accent: '<path d="M24.5 31 q3.8 -6.5 7.6 0"/>',
    color: RUST,
  },
  'windows-doors': {
    base: '<path d="M10 6 H38 V42 H10 Z"/><path d="M24 6 V42 M10 24 H38"/><path d="M7 42 H41"/>',
    accent: '<path d="M36 8.5 L31 13 L33 16 L27 21.5"/><path d="M31 13 L27.5 10.5"/>',
    color: RUST,
  },
  'kitchen-bath': {
    base: '<path d="M5 24 H43 V29 a8 8 0 0 1 -8 8 H13 a8 8 0 0 1 -8 -8 Z"/><path d="M12 37 L10 41 M36 37 L38 41"/><path d="M10 24 V13 a4 4 0 0 1 8 0 V15"/>',
    accent: drop(18, 17.5, 0.8),
    color: WATER,
  },
  'deck-fence': {
    base: '<path d="M8 16 l3 -4 l3 4 V40 H8 Z"/><path d="M20 16 l3 -4 l3 4 V40 H20 Z"/><path d="M4 21 H44 M4 33 H44"/><path d="M3 40 H45"/>',
    accent: '<g transform="rotate(11 35 40)"><path d="M32 16 l3 -4 l3 4 V40 H32 Z"/></g>',
    color: RUST,
  },
  handyman: {
    base: '<path d="M8 40 L28 20"/><circle cx="15" cy="15" r="6"/><circle cx="15" cy="15" r="2.2"/><path d="M19.5 19.5 L40 40"/>',
    accent: '<path d="M26.5 10.2 L37.8 21.5 L33.5 25.8 L22.2 14.5 Z"/>',
    color: AMBER,
  },
  general: {
    base: '<path d="M5 34 H43"/><path d="M10 34 a14 14 0 0 1 28 0"/><path d="M9 34 V38 H39 V34"/>',
    accent: '<path d="M21 20.7 V13 H27 V20.7"/>',
    color: AMBER,
  },
  'insurance-claims': {
    base: '<path d="M12 6 H28 L36 14 V42 H12 Z"/><path d="M28 6 V14 H36"/><path d="M17 22 H31 M17 28 H31 M17 34 H24"/>',
    accent: '<path d="M27 35 L30 38 L36 31"/>',
    color: MOLD,
  },
  maintenance: {
    base: '<path d="M12 9 H36 V42 H12 Z"/><path d="M19 6 H29 V12 H19 Z"/><path d="M22 20 H32 M22 28 H32 M22 36 H32"/>',
    accent: '<path d="M15 20 L16.5 21.5 L19 19 M15 28 L16.5 29.5 L19 27"/>',
    color: MOLD,
  },
};

/** A standalone SVG file with fixed colors and a given stroke width (share images, favicons). */
export function iconSvgFile(code: string, opts: { ink?: string; stroke?: number } = {}): string {
  const icon = ICONS[code];
  if (!icon) return '';
  const ink = opts.ink ?? '#000000';
  const sw = opts.stroke ?? 2;
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">` +
    `<g fill="none" stroke="${ink}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${icon.base.replace(/currentColor/g, ink)}</g>` +
    `<g fill="none" stroke="${icon.color}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${icon.accent.replace(/currentColor/g, icon.color)}</g>` +
    '</svg>'
  );
}

/** SVG markup for a category drawing. Decorative: the label next to it carries the meaning. */
export function iconSvg(code: string, opts: { size?: number; className?: string } = {}): string {
  const icon = ICONS[code];
  if (!icon) return '';
  const size = opts.size ?? 48;
  const cls = opts.className ? ` class="${opts.className}"` : '';
  return (
    `<svg${cls} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="${size}" height="${size}" aria-hidden="true" focusable="false">` +
    `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${icon.base}</g>` +
    `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:${icon.color}">${icon.accent}</g>` +
    '</svg>'
  );
}
