/**
 * Open Graph images, rendered at build time (1200×630 PNG) in the site's
 * style: warm white and a light headline, with the guide's drawing on a cream
 * stage at the right. A 3D scene fills the stage. Charts and lists come from the
 * same data as on the page, redrawn bigger and with less text so they read at
 * share size. One image per guide, one per note, and a default that
 * shows the home page's kitchen. A guide or note with no picture gets the
 * headline alone.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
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
  PHOTO_SCENE,
  TIMELINE_STEPS,
  WHO_GROUPS,
  usd,
} from '../../components/figures/data';
import { ICONS } from '../../components/visuals/icons';
import { SCENE_CREDIT, type SceneName } from '../../components/visuals/scenes';
import { BAR_COLORS, amount, type VisualData, type VisualOf } from '../../components/visuals/schema';

interface OgProps {
  label: string;
  title: string;
  figure?: FigureName;
  /** The entry's first picture, used when it has no older drawing. */
  visual?: VisualData;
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
      props: { 
        label: g.data.audience === 'contractor' ? 'Guide for contractors' : 'Guide for homeowners',
        title: g.data.title,
        figure: g.data.figure,
        visual: g.data.visuals[0],
      },
    })),
    ...notes.map((n) => ({ params: { path: `notes/${n.id}` }, props: { label: 'Estimating note', title: n.data.title, visual: n.data.visuals[0] } })),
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

const sceneFiles = new Map<string, Promise<string>>();
/** A 3D scene as a data URI. The build runs in the claims folder. */
function sceneImage(scene: SceneName): Promise<string> {
  let file = sceneFiles.get(scene);
  if (!file) {
    file = readFile(join(process.cwd(), 'public/scenes', `${scene}.jpg`)).then((b) => `data:image/jpeg;base64,${b.toString('base64')}`);
    sceneFiles.set(scene, file);
  }
  return file;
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

const DRAW: Record<Exclude<FigureName, 'photo-map'>, () => Child[]> = {
  'deductible-math': deductibleMath,
  'repair-timeline': repairTimeline,
  'who-works-for-whom': whoWorksForWhom,
};

/** Steps from a guide's front matter: icons and titles only. */
function stepsVisual(v: VisualOf<'steps'>): Child[] {
  const list = v.steps.slice(0, 5);
  const DISC = 42;
  const rows: Child[] = [];
  list.forEach((s, i) => {
    if (i > 0) rows.push(h('div', { width: '2px', height: '10px', marginLeft: `${DISC / 2 - 1}px`, background: EDGE }));
    rows.push(h('div', { display: 'flex', alignItems: 'center', gap: '16px', fontSize: '20px', lineHeight: 1.2 }, [iconDisc(ICONS[s.icon], DISC, false), h('div', { flex: 1 }, s.title)]));
  });
  return [panel(rows, { padding: '20px' })];
}

function compareVisual(v: VisualOf<'compare'>): Child[] {
  return [
    h(
      'div',
      { display: 'flex', flexDirection: 'column', gap: '10px' },
      v.columns.map((c) =>
        panel(
          [
            h('div', { display: 'flex', alignItems: 'center', gap: '14px' }, [
              iconDisc(ICONS[c.icon], 40, true),
              h('div', { display: 'flex', flexDirection: 'column', flex: 1 }, [
                h('div', { fontSize: '20px', fontWeight: 500 }, c.title),
                h('div', { fontSize: '16px', color: MUTED, lineHeight: 1.3 }, c.items[0] ?? ''),
              ]),
            ]),
          ],
          { padding: '16px 18px' },
        ),
      ),
    ),
  ];
}

function barsVisual(v: VisualOf<'bars'>): Child[] {
  const PAD = 22;
  const barW = INNER - PAD * 2;
  const rows = v.rows.slice(0, 3);
  const total = (r: { values: number[] }) => r.values.reduce((a, b) => a + b, 0);
  const max = Math.max(...rows.map(total));
  return [
    panel(
      [
        h('div', { display: 'flex', flexDirection: 'column', gap: '5px', fontSize: '17px', color: INK_SOFT }, [
          ...v.parts.map((p, i) =>
            h('div', { display: 'flex', alignItems: 'center', gap: '10px' }, [h('div', { width: '14px', height: '14px', borderRadius: '3px', background: BAR_COLORS[i] }), p]),
          ),
        ]),
        ...rows.map((r) =>
          h('div', { display: 'flex', flexDirection: 'column', marginTop: '18px' }, [
            h('div', { display: 'flex', justifyContent: 'space-between', gap: '12px', fontSize: '18px', marginBottom: '8px' }, [
              h('div', {}, r.name),
              h('div', { fontWeight: 500 }, amount(total(r), v.unit)),
            ]),
            h(
              'div',
              { display: 'flex', height: '26px', gap: '2px' },
              r.values.map((n, i) => h('div', { width: `${(n / max) * barW}px`, background: BAR_COLORS[i] })),
            ),
          ]),
        ),
      ],
      { padding: `${PAD}px` },
    ),
  ];
}

function documentVisual(v: VisualOf<'document'>): Child[] {
  const fields = v.fields.length
    ? v.fields.slice(0, 6).map((f) => [f.label, f.value] as const)
    : (v.table?.rows ?? []).slice(0, 5).map((r) => [r[0] ?? '', r.slice(1, 3).join(' · ')] as const);
  return [
    panel(
      [
        h('div', { display: 'flex', justifyContent: 'space-between', fontSize: '20px', fontWeight: 600, paddingBottom: '10px', borderBottom: `2px solid ${INK}` }, [
          h('div', {}, v.heading),
          h('div', { fontSize: '15px', color: '#a8321f' }, 'SAMPLE'),
        ]),
        ...fields.map(([a, b]) =>
          h('div', { display: 'flex', gap: '14px', padding: '9px 0', borderBottom: `1px solid ${EDGE}`, fontSize: '16px', lineHeight: 1.3 }, [
            h('div', { width: '130px', flexShrink: 0, color: MUTED }, a),
            h('div', { flex: 1 }, b.length > 58 ? `${b.slice(0, 56).trimEnd()}…` : b),
          ]),
        ),
      ],
      { padding: '20px 22px', borderRadius: '6px' },
    ),
  ];
}

function drawVisual(v: Exclude<VisualData, { type: 'scene' }>): Child[] {
  if (v.type === 'steps') return stepsVisual(v);
  if (v.type === 'compare') return compareVisual(v);
  if (v.type === 'bars') return barsVisual(v);
  return documentVisual(v);
}

const stage = (title: string, children: Child[]) =>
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
    [h('div', { fontSize: '24px', fontWeight: 500, letterSpacing: '-0.3px', lineHeight: 1.3, marginBottom: '16px' }, title), ...children],
  );

/** A 3D scene fills the whole stage, cropped from the middle, with the not-a-photo line. The
 * numbered pins stay on the page, next to the text that explains them. */
const sceneStage = (src: string) => {
  const full = Math.round((STAGE_H * 16) / 9);
  return h(
    'div',
    { position: 'absolute', top: '56px', right: '64px', width: `${STAGE_W}px`, height: `${STAGE_H}px`, borderRadius: '24px', overflow: 'hidden', display: 'flex' },
    [
      img(src, full, STAGE_H, { position: 'absolute', left: `${-(full - STAGE_W) / 2}px`, top: '0px' }),
      h(
        'div',
        { position: 'absolute', left: '14px', bottom: '14px', padding: '5px 12px', borderRadius: '999px', background: 'rgba(0,0,0,0.62)', color: '#ffffff', fontSize: '15px' },
        SCENE_CREDIT.split(',')[0] ?? '',
      ),
    ],
  );
};

async function picture({ figure, visual }: OgProps): Promise<Node | undefined> {
  if (figure === 'photo-map') return sceneStage(await sceneImage(PHOTO_SCENE));
  if (figure) return stage(FIGURE_TEXT[figure].title, DRAW[figure]());
  if (!visual) return undefined;
  if (visual.type === 'scene') return sceneStage(await sceneImage(visual.scene));
  return stage(visual.title, drawVisual(visual));
}

export const GET: APIRoute = async ({ props }) => {
  const { label, title } = props as OgProps;
  const side = await picture(props as OgProps);
  const host = new URL(import.meta.env.SITE || 'https://claims.scopit.work').host;
  // The headline shares the width with the stage when there is a drawing.
  const textWidth = side ? 1200 - 64 * 2 - STAGE_W - 48 : 900;
  const titleSize = side
    ? title.length > 62 ? 44 : title.length > 50 ? 50 : title.length > 30 ? 56 : 64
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
      ...(side ? [side] : []),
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
