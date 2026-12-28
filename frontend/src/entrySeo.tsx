/**
 * SSR entry used only at build time by scripts/prerender-seo.mjs.
 *
 * Scopit is a client-rendered SPA, so the raw HTML of every route ships an
 * empty <div id="root">. The prerender step already bakes per-route <head>
 * meta into a static shell; this module additionally renders the *body* of the
 * keyword-targeted packing content pages to static HTML, so search crawlers
 * (and non-JS link scrapers) see the real headings and copy before any JS runs.
 *
 * Only pure, SSR-safe pages are rendered here (no window/document/data-fetching
 * at render): the landing page, the PackingLandingLayout content pages and the
 * legal pages. The interactive pages (demo, lead form) stay meta-only.
 *
 * This bundle is built with vite.config.ssr.ts into dist-ssr/ and is NOT
 * deployed — it is a build-time-only artifact.
 */
import React from 'react';
import { renderToString } from 'react-dom/server';
import { StaticRouter } from 'react-router-dom/server';
import { HelmetProvider, type HelmetServerState } from 'react-helmet-async';

import PackingCalculatorPage from './pages/public/PackingCalculatorPage';
import PackOutEstimatePage from './pages/public/PackOutEstimatePage';
import InsurancePackingEstimatePage from './pages/public/InsurancePackingEstimatePage';
import PackingReportPage from './pages/public/PackingReportPage';
import XactimatePackingEstimatePage from './pages/public/XactimatePackingEstimatePage';
import WaterDamageContentsEstimatePage from './pages/public/WaterDamageContentsEstimatePage';
import FireDamageContentsEstimatePage from './pages/public/FireDamageContentsEstimatePage';
import InPersonContractSigningPage from './pages/public/InPersonContractSigningPage';
import KitchenCabinetEstimatePage from './pages/public/KitchenCabinetEstimatePage';
import BathroomEstimatePage from './pages/public/BathroomEstimatePage';
import PrivacyPolicyPage from './pages/public/PrivacyPolicyPage';
import TermsPage from './pages/public/TermsPage';
import LandingPage from './pages/public/LandingPage';
import GuidesIndexPage from './pages/public/guides/GuidesIndexPage';
import GuideLayout from './components/guides/GuideLayout';
import { GUIDES } from 'virtual:guides';
import { GUIDE_HTML } from 'virtual:guides-ssr';
import { guidesPageMeta, guidesPagePath, paginateGuides } from './content/guides/guidesIndex';

const ROUTES: Record<string, React.ComponentType> = {
  '/': LandingPage,
  '/packing-calculator': PackingCalculatorPage,
  '/pack-out-estimate': PackOutEstimatePage,
  '/insurance-packing-estimate': InsurancePackingEstimatePage,
  '/packing-report': PackingReportPage,
  '/xactimate-packing-estimate': XactimatePackingEstimatePage,
  '/water-damage-contents-estimate': WaterDamageContentsEstimatePage,
  '/fire-damage-contents-estimate': FireDamageContentsEstimatePage,
  '/in-person-contract-signing': InPersonContractSigningPage,
  '/kitchen-cabinet-estimate': KitchenCabinetEstimatePage,
  '/bathroom-estimate': BathroomEstimatePage,
  '/privacy': PrivacyPolicyPage,
  '/terms': TermsPage,
};

// The list of guides: /guides, then /guides/page/2 and so on.
const GUIDES_PAGES = paginateGuides(GUIDES).map((_, i) => i + 1);
for (const page of GUIDES_PAGES) ROUTES[guidesPagePath(page)] = () => <GuidesIndexPage page={page} />;

// Each Markdown guide renders through GuideLayout with its build-time HTML.
for (const g of GUIDES) {
  const html = GUIDE_HTML[g.slug];
  ROUTES[g.path] = () => <GuideLayout meta={g} html={html} />;
}

/**
 * The pages of the /guides list and every guide, with title/description/og:type taken
 * from the same metadata the pages' <Seo> uses. scripts/prerender-seo.mjs
 * appends these to its route list, so new guides need no edit there.
 * `modules` are the lazy modules the page loads, whose CSS and JS it links.
 */
export const EXTRA_PRERENDER_ROUTES = [
  ...GUIDES_PAGES.map((page) => ({
    path: guidesPagePath(page),
    ...guidesPageMeta(page),
    ogType: 'website',
    modules: ['src/pages/public/guides/GuidesIndexPage.tsx'],
  })),
  ...GUIDES.map((g) => ({
    path: g.path,
    title: g.title,
    description: g.description,
    ogType: 'article',
    modules: ['src/pages/public/guides/GuidePage.tsx', `src/content/guides/${g.slug}.md`],
  })),
];

/** Guides for the generated sitemap and llms.txt entries. */
export const GUIDE_LISTING = GUIDES.map((g) => ({
  path: g.path,
  h1: g.h1,
  cardSummary: g.cardSummary,
  updated: g.updated,
}));

/** Routes this SSR entry can render a static body for. */
export const SEO_SSR_ROUTES = Object.keys(ROUTES);

export interface RenderedRoute {
  /** Server-rendered body HTML to inject into <div id="root">. */
  appHtml: string;
  /** JSON-LD <script> tags collected from the page's Helmet (Breadcrumb + FAQ). */
  jsonLd: string;
}

export function renderRoute(path: string): RenderedRoute | null {
  const Page = ROUTES[path];
  if (!Page) return null;

  const helmetContext: { helmet?: HelmetServerState } = {};
  const appHtml = renderToString(
    <HelmetProvider context={helmetContext}>
      <StaticRouter location={path}>
        <Page />
      </StaticRouter>
    </HelmetProvider>,
  );

  // Only the JSON-LD scripts — title/meta/canonical are handled by the shell's
  // string replacement in prerender-seo.mjs, so we don't re-emit those here.
  const jsonLd = helmetContext.helmet?.script.toString() ?? '';

  return { appHtml, jsonLd };
}
