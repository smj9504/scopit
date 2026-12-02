/**
 * Open Graph images (what Facebook, iMessage, Slack, and others show when a
 * link is shared), rendered at build time as 1200×630 PNGs in the site's
 * style: warm white, a light headline, and the topic's line drawing on a
 * cream stage. The drawing is the same one the page uses, so the image says
 * what the guide is about. Project pages use the contractor's own first
 * photo instead (see src/server/directory-pages.ts).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import satori from 'satori';
import { Resvg } from '@resvg/resvg-js';
import { getArticles, getTopics } from '../../content-helpers';
import { iconSvgFile } from '../../shared/icons';
import { getService, topicLabel } from '../../shared/services';
import { SITE } from '../../site';

interface OgProps {
  label: string;
  title: string;
  /** One big drawing on the stage, with a caption under it. */
  icon?: { code: string; caption: string };
  /** Several small drawings in a grid (the default image). */
  grid?: string[];
}

const DEFAULT_GRID = ['roofing', 'siding', 'gutters', 'water-damage', 'plumbing', 'electrical', 'hvac', 'windows-doors', 'kitchen-bath'];

export const getStaticPaths: GetStaticPaths = async () => {
  const articles = await getArticles();
  const topics = await getTopics();
  return [
    {
      params: { path: 'default' },
      props: { label: `Homes and buildings · ${SITE.region}`, title: 'Repair guides, and contractors who show their work.', grid: DEFAULT_GRID },
    },
    ...articles.map((a) => ({
      params: { path: `guides/${a.id}` },
      props: {
        label: `Guide · ${topicLabel(a.data.category)}`,
        title: a.data.title,
        icon: { code: a.data.category, caption: getService(a.data.category)?.hint ?? topicLabel(a.data.category) },
      },
    })),
    ...topics.map((t) => ({
      params: { path: `topics/${t.code}` },
      props: { label: 'Topic', title: `${t.label} guides`, icon: { code: t.code, caption: t.blurb } },
    })),
  ];
};

const require = createRequire(import.meta.url);
type Weight = 300 | 400 | 500 | 600;
let fontsPromise: Promise<{ name: string; data: Buffer; weight: Weight; style: 'normal' }[]> | null = null;

function loadFonts() {
  fontsPromise ??= (async () => {
    const file = (w: Weight) => require.resolve(`@fontsource/inter/files/inter-latin-${w}-normal.woff`);
    const weights: Weight[] = [300, 400, 500, 600];
    return Promise.all(weights.map(async (weight) => ({ name: 'Inter', data: await readFile(file(weight)), weight, style: 'normal' as const })));
  })();
  return fontsPromise;
}

type Child = Node | string;
type Node = { type: string; props: Record<string, unknown> };
const h = (type: string, style: Record<string, unknown>, children?: Child | Child[]): Node => ({ type, props: { style, children } });
const img = (src: string, size: number): Node => ({
  type: 'img',
  props: { src, width: size, height: size, style: { width: `${size}px`, height: `${size}px` } },
});
const svgData = (svg: string) => `data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}`;

const INK = '#000000';
const MUTED = '#6b655e';
const PAPER = '#f5f3f1';
const RAISED = '#ffffff';

/** The site's green sphere (see .orb in global.css), without the grain. Only the brand mark uses it. */
const orb = (size: number) =>
  h('div', {
    width: `${size}px`,
    height: `${size}px`,
    borderRadius: '50%',
    backgroundImage: [
      'radial-gradient(circle at 32% 26%, rgba(255,255,255,0.9), rgba(255,255,255,0) 32%)',
      'radial-gradient(circle at 74% 70%, rgba(36,150,190,0.8), rgba(36,150,190,0) 48%)',
      'radial-gradient(circle at 26% 72%, rgba(196,222,84,0.9), rgba(196,222,84,0) 52%)',
      'radial-gradient(circle at 50% 50%, #3fa46a, #1d6b40)',
    ].join(', '),
  });

const STAGE_W = 440;
const STAGE_H = 440;

function stage(props: OgProps): Node | null {
  const base = {
    position: 'absolute',
    top: '56px',
    right: '64px',
    width: `${STAGE_W}px`,
    height: `${STAGE_H}px`,
    borderRadius: '24px',
    background: PAPER,
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
  };
  if (props.icon) {
    return h('div', base, [
      h('div', { display: 'flex', alignItems: 'center', justifyContent: 'center', width: '260px', height: '260px', borderRadius: '28px', background: RAISED }, [
        img(svgData(iconSvgFile(props.icon.code, { stroke: 1.75 })), 200),
      ]),
      h('div', { marginTop: '28px', maxWidth: '360px', fontSize: '24px', lineHeight: 1.35, color: MUTED, textAlign: 'center' }, props.icon.caption),
    ]);
  }
  if (props.grid) {
    return h('div', { ...base, flexDirection: 'row', flexWrap: 'wrap', gap: '16px', padding: '28px', alignContent: 'center' }, props.grid.map((code) =>
      h('div', { display: 'flex', alignItems: 'center', justifyContent: 'center', width: '116px', height: '116px', borderRadius: '18px', background: RAISED }, [
        img(svgData(iconSvgFile(code, { stroke: 2 })), 78),
      ]),
    ));
  }
  return null;
}

export const GET: APIRoute = async ({ props }) => {
  const p = props as OgProps;
  const host = new URL(import.meta.env.SITE || 'https://repair.scopit.work').host;
  const hasStage = Boolean(p.icon || p.grid);
  const textWidth = hasStage ? 1200 - 64 * 2 - STAGE_W - 48 : 900;
  const titleSize = p.title.length > 60 ? 48 : p.title.length > 40 ? 54 : 62;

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
      ...(hasStage ? [stage(p) as Node] : []),
      h('div', { display: 'flex', alignItems: 'center', gap: '12px' }, [
        orb(30),
        h('div', { fontSize: '32px', fontWeight: 600, letterSpacing: '-0.6px' }, 'Scopit'),
        h('div', { fontSize: '32px', fontWeight: 400, letterSpacing: '-0.6px', color: MUTED }, 'Repair'),
      ]),
      h('div', { display: 'flex', flexDirection: 'column', maxWidth: `${textWidth}px` }, [
        h('div', { fontSize: '24px', fontWeight: 500, color: MUTED, marginBottom: '18px' }, p.label),
        h('div', { fontSize: `${titleSize}px`, fontWeight: 300, lineHeight: 1.1, letterSpacing: '-1.4px' }, p.title),
      ]),
      h('div', { display: 'flex', justifyContent: 'space-between', width: `${textWidth}px`, borderTop: '1px solid #ebe8e4', paddingTop: '20px', fontSize: '22px', color: MUTED }, [
        h('div', {}, 'Free to read'),
        h('div', {}, host),
      ]),
    ],
  );

  const svg = await satori(tree as unknown as Parameters<typeof satori>[0], { width: 1200, height: 630, fonts: await loadFonts() });
  const png = new Resvg(svg, { fitTo: { mode: 'width', value: 1200 } }).render().asPng();
  return new Response(new Uint8Array(png), { headers: { 'Content-Type': 'image/png' } });
};
