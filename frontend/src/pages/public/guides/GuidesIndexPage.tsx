/**
 * Scopit - Guides index
 * Routes: /guides and /guides/page/2, 3...  (public, indexable, prerendered with body)
 *
 * Lists every published Markdown guide in src/content/guides/, newest first,
 * so a new .md file shows up here (and in the crawlable HTML) on the next
 * build. The newest one gets the panel beside the hero, where the landing page
 * shows the product. Each page of the list has its own address, so search
 * engines reach the older guides and Back returns to the same page.
 */
import React from 'react';
import { Link, useParams } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { GUIDES, type GuideMeta } from 'virtual:guides';
import { useArrivalScroll } from '@/hooks/useArrivalScroll';
import { Seo } from '@/components/Seo';
import SiteHeader from '@/components/site/SiteHeader';
import SiteFooter from '@/components/site/SiteFooter';
import CtaBand from '@/components/site/CtaBand';
import HeadingText from '@/components/site/HeadingText';
import GuideDate from '@/components/guides/GuideDate';
import GuideList from '@/components/guides/GuideList';
import GuidePagination from '@/components/guides/GuidePagination';
import NotFoundPage from '@/pages/public/NotFoundPage';
import { GUIDES_INDEX, guidesPageMeta, guidesPagePath, paginateGuides } from '@/content/guides/guidesIndex';
import '@/components/guides/guides.css';

const ORIGIN = 'https://www.scopit.work';
const NEWEST_SECTIONS = 4;
const PAGES = paginateGuides(GUIDES);

const NewestGuide: React.FC<{ guide: GuideMeta }> = ({ guide }) => (
  <article className="gd-panel gd-newest">
    <div className="gd-newest__body">
      <h2><Link to={guide.path}><HeadingText text={guide.h1} /></Link></h2>
      <p>{guide.dek}</p>
      <ol>
        {guide.toc.slice(0, NEWEST_SECTIONS).map((s) => (
          <li key={s.id}><Link to={`${guide.path}#${s.id}`}>{s.label}</Link></li>
        ))}
      </ol>
    </div>
    <div className="gd-newest__foot">
      <p className="gd-meta">
        <GuideDate iso={guide.updated} />
        <span>{guide.readingMinutes} min read</span>
      </p>
      <Link to={guide.path} className="lp-btn lp-btn--sm">Read the guide</Link>
    </div>
  </article>
);

const GuidesListPage: React.FC<{ page: number }> = ({ page }) => {
  const guides = PAGES[page - 1];
  const first = PAGES.slice(0, page - 1).reduce((n, p) => n + p.length, 0) + 1;
  const newest = page === 1 ? guides[0] : undefined;
  const listed = page === 1 ? guides.slice(1) : guides;
  const { title, description } = guidesPageMeta(page);
  const path = guidesPagePath(page);

  useArrivalScroll();

  const breadcrumbLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
      { '@type': 'ListItem', position: 2, name: 'Guides', item: `${ORIGIN}${GUIDES_INDEX.path}` },
      ...(page > 1 ? [{ '@type': 'ListItem', position: 3, name: `Page ${page}`, item: `${ORIGIN}${path}` }] : []),
    ],
  };

  const itemListLd = {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: guides.map((g, i) => ({
      '@type': 'ListItem',
      position: first + i,
      url: `${ORIGIN}${g.path}`,
      name: g.h1,
    })),
  };

  return (
    <div className="lp">
      <Seo title={title} description={description} path={path} />
      <Helmet>
        <script type="application/ld+json">{JSON.stringify(breadcrumbLd)}</script>
        <script type="application/ld+json">{JSON.stringify(itemListLd)}</script>
      </Helmet>

      <SiteHeader />

      <main>
        {page === 1 ? (
          <section className="lp-hero">
            <div className="lp-container lp-split">
              <div className="lp-hero__copy">
                <h1>{GUIDES_INDEX.h1}</h1>
                <p className="lp-hero__sub">{GUIDES_INDEX.subhead}</p>
              </div>
              {newest && <NewestGuide guide={newest} />}
            </div>
          </section>
        ) : (
          <section className="gd-hero gd-hero--page">
            <div className="lp-container">
              <nav className="gd-crumbs" aria-label="Breadcrumb">
                <Link to="/">Home</Link>
                <span aria-hidden="true">/</span>
                <Link to={GUIDES_INDEX.path}>Guides</Link>
                <span aria-hidden="true">/</span>
                <span aria-current="page">Page {page}</span>
              </nav>
              <h1>{GUIDES_INDEX.h1}</h1>
            </div>
          </section>
        )}

        {listed.length > 0 && (
          <section className="gd-more" aria-labelledby="more-guides">
            <div className="lp-container">
              <h2 id="more-guides" className="lp-h2">
                {page === 1 ? 'More guides' : `Guides ${first} to ${first + guides.length - 1} of ${GUIDES.length}`}
              </h2>
              <GuideList guides={listed} summary="dek" />
              <GuidePagination page={page} pages={PAGES.length} />
            </div>
          </section>
        )}

        <CtaBand
          heading="Start with the tool you need today."
          primary={{ label: 'Get started free', to: '/register' }}
          secondary={{ label: 'Try the packing demo', to: '/demo/packing' }}
        />
      </main>

      <SiteFooter />
    </div>
  );
};

/** `page` is passed when prerendering, where there is no route to read it from. */
const GuidesIndexPage: React.FC<{ page?: number }> = ({ page }) => {
  const { page: param } = useParams();
  const current = page ?? (param === undefined ? 1 : /^[1-9]\d*$/.test(param) ? Number(param) : 0);

  // /guides/page/1 is not an address: page 1 is /guides.
  if (!PAGES[current - 1] || param === '1') return <NotFoundPage />;
  // The key makes each page arrive like a new one, at the top.
  return <GuidesListPage key={current} page={current} />;
};

export default GuidesIndexPage;
