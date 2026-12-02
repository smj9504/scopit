/**
 * Open Graph images, rendered at build time (1200×630 PNG) in the site's
 * style: warm white and a light headline, with the guide's drawing on a cream
 * stage at the right. The drawings come from the same data as the ones on the
 * page (components/figures/data.ts), redrawn bigger and with less text so they
 * read at share size. One image per guide, one per note, and a default that
 * shows the home page's photo map. A guide or note with no drawing gets the
 * headline alone.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import satori from 'satori';
import { Resvg } from '@resvg/resvg-js';
import { getGuides, getNotes } from '../../content-helpers';
import { SITE } from '../../site';
import type { FigureName } from '../../components/figures/names';
import {
  DEDUCTIBLE,
  DEDUCTIBLE_EXAMPLES,
  FIGURE_TEXT,
  PHOTO_SHOTS,
  TIMELINE_STEPS,
  WHO_GROUPS,
  usd,
} from '../../components/figures/data';
import { PHOTO_MAP_H, PHOTO_MAP_SCENE, PHOTO_MAP_W } from '../../components/figures/photo-map-scene';

interface OgProps {
  label: string;
  title: string;
  figure?: FigureName;
}

export const getStaticPaths: GetStaticPaths = async () => {
  const guides = await getGuides();
  const notes = await getNotes();
  return [
    {
      params: { path: 'default' },
      props: {
        label: 'Guides for homeowners · VA · MD · DC',
        title: 'Pipe burst? Water damage? You may be able to file a claim.',
        figure: 'photo-map',
      },
    },
    ...guides.map((g) => ({
      params: { path: `guides/${g.id}` },
      props: { label: 'Guide for homeowners', title: g.data.title, figure: g.data.figure },
    })),
    ...notes.map((n) => ({ params: { path: `notes/${n.id}` }, props: { label: 'Estimating note', title: n.data.title } })),
  ];
};

const require = createRequire(import.meta.url);
type Weight = 300 | 400 | 500 | 600;
let fontsPromise: Promise<{ name: string; data: Buffer; weight: Weight; style: 'normal' }[]> | null = null;

function loadFonts() {
  fontsPromise ??= (async () => {
    const file = (w: Weight) => require.resolve(`@fontsource/inter/files/inter-latin-${w}-normal.woff`);
    const weights: Weight[] = [300, 400, 500, 600];
    return Promise.all(
      weights.map(async (weight) => ({ name: 'Inter', data: await readFile(file(weight)), weight, style: 'normal' as const })),
    );
  })();
  return fontsPromise;
}

type Child = Node | string;
type Node = { type: string; props: Record<string, unknown> };
const h = (type: string, style: Record<string, unknown>, children?: Child | Child[]): Node => ({
  type,
  props: { style, children },
});
const img = (src: string, width: number, height: number, style: Record<string, unknown> = {}): Node => ({
  type: 'img',
  props: { src, width, height, style: { width: `${width}px`, height: `${height}px`, ...style } },
});
const svgImage = (viewBox: string, body: string, attrs = '') =>
  `data:image/svg+xml;base64,${Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox}" ${attrs}>${body}</svg>`,
  ).toString('base64')}`;

// The site's colors (global.css).
const INK = '#000000';
const INK_SOFT = '#44403b';
const MUTED = '#6b655e';
const PAPER = '#f5f3f1';
const RAISED = '#ffffff';
const EDGE = '#d7d2cc';

/** The site's warm sphere (see .orb in global.css), without the grain. Only the brand mark uses it. */
const orb = (size: number) =>
  h('div', {
    width: `${size}px`,
    height: `${size}px`,
    borderRadius: '50%',
    backgroundImage: [
      'radial-gradient(circle at 32% 26%, rgba(255,255,255,0.9), rgba(255,255,255,0) 32%)',
      'radial-gradient(circle at 74% 70%, rgba(236,72,120,0.85), rgba(236,72,120,0) 48%)',
      'radial-gradient(circle at 26% 72%, rgba(255,196,70,0.95), rgba(255,196,70,0) 52%)',
      'radial-gradient(circle at 50% 50%, #f07a3a, #c4471f)',
    ].join(', '),
  });

/** A 24 × 24 line icon from the guides' drawings. */
const icon = (d: string, color: string, size: number) =>
  img(
    svgImage(
      '0 0 24 24',
      `<path d="${d}"/>`,
      `width="24" height="24" fill="none" stroke="${color}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"`,
    ),
    size,
    size,
  );

const iconDisc = (d: string, size: number, dark: boolean) =>
  h(
    'div',
    {
      display: 'flex',
      flexShrink: 0,
      alignItems: 'center',
      justifyContent: 'center',
      width: `${size}px`,
      height: `${size}px`,
      borderRadius: '50%',
      background: dark ? INK : PAPER,
    },
    [icon(d, dark ? '#ffffff' : INK, Math.round(size * 0.55))],
  );

const pin = (n: number, size: number, style: Record<string, unknown> = {}) =>
  h(
    'div',
    {
      display: 'flex',
      flexShrink: 0,
      alignItems: 'center',
      justifyContent: 'center',
      width: `${size}px`,
      height: `${size}px`,
      borderRadius: '50%',
      background: INK,
      color: '#ffffff',
      fontSize: `${Math.round(size * 0.52)}px`,
      fontWeight: 500,
      ...style,
    },
    String(n),
  );

const panel = (children: Child[], style: Record<string, unknown> = {}) =>
  h('div', { display: 'flex', flexDirection: 'column', background: RAISED, borderRadius: '14px', ...style }, children);

// The stage: a cream panel at the right, the same as the page's figure frame.
const STAGE_W = 480;
const STAGE_H = 440;
const STAGE_PAD = 28;
const INNER = STAGE_W - STAGE_PAD * 2;

/** The kitchen with its numbered frames, and the five shots as a key. */
function photoMap(): Child[] {
  const w = INNER;
  const ht = Math.round((INNER * PHOTO_MAP_H) / PHOTO_MAP_W);
  const scene = svgImage(`0 0 ${PHOTO_MAP_W} ${PHOTO_MAP_H}`, PHOTO_MAP_SCENE, `width="${PHOTO_MAP_W}" height="${PHOTO_MAP_H}"`);
  const PIN = 34;
  return [
    h('div', { display: 'flex', position: 'relative', width: `${w}px`, height: `${ht}px` }, [
      img(scene, w, ht, { borderRadius: '10px' }),
      ...PHOTO_SHOTS.map((s, i) =>
        pin(i + 1, PIN, {
          position: 'absolute',
          left: `${(s.x / PHOTO_MAP_W) * w - PIN / 2}px`,
          top: `${(s.y / PHOTO_MAP_H) * ht - PIN / 2}px`,
          border: '2px solid #ffffff',
        }),
      ),
    ]),
    h(
      'div',
      { display: 'flex', flexWrap: 'wrap', gap: '10px 18px', marginTop: '18px', fontSize: '18px', color: INK_SOFT },
      PHOTO_SHOTS.map((s, i) =>
        h('div', { display: 'flex', alignItems: 'center', gap: '8px' }, [pin(i + 1, 24), s.title.replace(/\.$/, '')]),
      ),
    ),
  ];
}

/** The two examples as bars on one scale, with every value written out. */
function deductibleMath(): Child[] {
  const PAD = 24;
  const barW = INNER - PAD * 2;
  const max = Math.max(...DEDUCTIBLE_EXAMPLES.map((e) => e.cost));
  const swatch = (color: string) => h('div', { width: '14px', height: '14px', borderRadius: '3px', background: color });
  const GRAY = '#8f877d';
  const BLUE = '#3d75d8';
  return [
    panel(
      [
        h('div', { display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '18px', color: INK_SOFT }, [
          h('div', { display: 'flex', alignItems: 'center', gap: '10px' }, [swatch(GRAY), `Deductible, ${usd(DEDUCTIBLE)} in both`]),
          h('div', { display: 'flex', alignItems: 'center', gap: '10px' }, [swatch(BLUE), 'Left after the deductible']),
        ]),
        ...DEDUCTIBLE_EXAMPLES.map((e) =>
          h('div', { display: 'flex', flexDirection: 'column', marginTop: '24px' }, [
            h('div', { display: 'flex', justifyContent: 'space-between', gap: '12px', fontSize: '19px', whiteSpace: 'nowrap', marginBottom: '10px' }, [
              h('div', {}, `${e.name}: ${usd(e.cost)} covered`),
              h('div', { fontWeight: 500 }, `${usd(e.cost - DEDUCTIBLE)} left`),
            ]),
            h('div', { display: 'flex', height: '30px' }, [
              h('div', { width: `${(DEDUCTIBLE / max) * barW}px`, background: GRAY }),
              h('div', {
                width: `${((e.cost - DEDUCTIBLE) / max) * barW}px`,
                background: BLUE,
                borderLeft: `2px solid ${RAISED}`,
                borderRadius: '0 5px 5px 0',
              }),
            ]),
          ]),
        ),
        // The figure's note, cut to fit: the numbers must not pass for real ones.
        h('div', { marginTop: '18px', fontSize: '16px', color: MUTED }, 'Made-up numbers.'),
      ],
      { padding: `${PAD}px` },
    ),
  ];
}

/** The five steps, each with its icon, joined by a line. The records stay on the page. */
function repairTimeline(): Child[] {
  const DISC = 46;
  const rows: Child[] = [];
  TIMELINE_STEPS.forEach((s, i) => {
    if (i > 0) rows.push(h('div', { width: '2px', height: '12px', marginLeft: `${DISC / 2 - 1}px`, background: EDGE }));
    rows.push(
      h('div', { display: 'flex', alignItems: 'center', gap: '18px', fontSize: '21px' }, [iconDisc(s.icon, DISC, false), s.event]),
    );
  });
  return [panel(rows, { padding: '22px' })];
}

/** Who each adjuster works for and is paid by: the payer's icon, with a line down to the people it pays. */
function whoWorksForWhom(): Child[] {
  const DISC = 44;
  return [
    h(
      'div',
      { display: 'flex', flexDirection: 'column', gap: '12px' },
      WHO_GROUPS.map((g) =>
        panel(
          [
            h('div', { display: 'flex', gap: '16px' }, [
              h('div', { display: 'flex', flexDirection: 'column', alignItems: 'center', width: `${DISC}px` }, [
                iconDisc(g.icon, DISC, true),
                h('div', { flexGrow: 1, width: '2px', marginTop: '6px', background: EDGE }),
              ]),
              h('div', { display: 'flex', flexDirection: 'column', flex: 1 }, [
                h('div', { fontSize: '22px', fontWeight: 500 }, g.payer),
                h('div', { fontSize: '16px', color: MUTED }, g.label),
                h(
                  'div',
                  { display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '10px', fontSize: '20px' },
                  g.people.map((p) => h('div', {}, p.name)),
                ),
              ]),
            ]),
          ],
          { padding: '18px 20px' },
        ),
      ),
    ),
  ];
}

const DRAW: Record<FigureName, () => Child[]> = {
  'photo-map': photoMap,
  'deductible-math': deductibleMath,
  'repair-timeline': repairTimeline,
  'who-works-for-whom': whoWorksForWhom,
};

const stage = (figure: FigureName) =>
  h(
    'div',
    {
      position: 'absolute',
      top: '56px',
      right: '64px',
      width: `${STAGE_W}px`,
      height: `${STAGE_H}px`,
      boxSizing: 'border-box',
      padding: `${STAGE_PAD}px`,
      borderRadius: '24px',
      background: PAPER,
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
    },
    [
      h('div', { fontSize: '24px', fontWeight: 500, letterSpacing: '-0.3px', lineHeight: 1.3, marginBottom: '16px' }, FIGURE_TEXT[figure].title),
      ...DRAW[figure](),
    ],
  );

export const GET: APIRoute = async ({ props }) => {
  const { label, title, figure } = props as OgProps;
  const host = new URL(import.meta.env.SITE || 'https://claims.scopit.work').host;
  // The headline shares the width with the stage when there is a drawing.
  const textWidth = figure ? 1200 - 64 * 2 - STAGE_W - 48 : 900;
  const titleSize = figure
    ? title.length > 50 ? 50 : title.length > 30 ? 56 : 64
    : title.length > 70 ? 54 : title.length > 45 ? 62 : 70;

  const tree = h(
    'div',
    {
      width: '1200px',
      height: '630px',
      boxSizing: 'border-box',
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'space-between',
      position: 'relative',
      background: '#fdfcfc',
      padding: '56px 64px',
      fontFamily: 'Inter',
      color: INK,
    },
    [
      ...(figure ? [stage(figure)] : []),
      h('div', { display: 'flex', alignItems: 'center', gap: '12px' }, [
        orb(30),
        h('div', { fontSize: '32px', fontWeight: 600, letterSpacing: '-0.6px' }, 'Scopit'),
        h('div', { fontSize: '32px', fontWeight: 400, letterSpacing: '-0.6px', color: MUTED }, 'Claims'),
      ]),
      h('div', { display: 'flex', flexDirection: 'column', maxWidth: `${textWidth}px` }, [
        h('div', { fontSize: '24px', fontWeight: 500, color: MUTED, marginBottom: '18px' }, label),
        h('div', { fontSize: `${titleSize}px`, fontWeight: 300, lineHeight: 1.08, letterSpacing: '-1.6px' }, title),
      ]),
      h('div', { display: 'flex', justifyContent: 'space-between', borderTop: '1px solid #ebe8e4', paddingTop: '20px', fontSize: '22px', color: MUTED }, [
        h('div', {}, `${SITE.name} · Free to read · Not legal advice`),
        h('div', {}, host),
      ]),
    ],
  );

  const svg = await satori(tree as unknown as Parameters<typeof satori>[0], { width: 1200, height: 630, fonts: await loadFonts() });
  const png = new Resvg(svg, { fitTo: { mode: 'width', value: 1200 } }).render().asPng();
  return new Response(new Uint8Array(png), { headers: { 'Content-Type': 'image/png' } });
};
