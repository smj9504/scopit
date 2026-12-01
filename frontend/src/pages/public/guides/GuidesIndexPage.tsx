/**
 * Scopit - Guides index
 * Route: /guides  (public, indexable, prerendered with body)
 *
 * Lists every published Markdown guide in src/content/guides/, newest first,
 * so a new .md file shows up here (and in the crawlable HTML) on the next
 * build. The newest one gets the panel beside the hero, where the landing page
 * shows the product.
 */
import React from 'react';
import { Link } from 'react-router-dom';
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
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';
import '@/components/guides/guides.css';

const ORIGIN = 'https://www.scopit.work';
const NEWEST_SECTIONS = 4;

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

const GuidesIndexPage: React.FC = () => {
  const [newest, ...rest] = GUIDES;

  useArrivalScroll();

  const breadcrumbLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
      { '@type': 'ListItem', position: 2, name: 'Guides', item: `${ORIGIN}${GUIDES_INDEX.path}` },
    ],
  };

  const itemListLd = {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: GUIDES.map((g, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: `${ORIGIN}${g.path}`,
      name: g.h1,
    })),
  };

  return (
    <div className="lp">
      <Seo title={GUIDES_INDEX.title} description={GUIDES_INDEX.description} path={GUIDES_INDEX.path} />
      <Helmet>
        <script type="application/ld+json">{JSON.stringify(breadcrumbLd)}</script>
        <script type="application/ld+json">{JSON.stringify(itemListLd)}</script>
      </Helmet>

      <SiteHeader />

      <main>
        <section className="lp-hero">
          <div className="lp-container lp-split">
            <div className="lp-hero__copy">
              <h1>{GUIDES_INDEX.h1}</h1>
              <p className="lp-hero__sub">{GUIDES_INDEX.subhead}</p>
            </div>
            {newest && <NewestGuide guide={newest} />}
          </div>
        </section>

        {rest.length > 0 && (
          <section className="gd-more" aria-labelledby="more-guides">
            <div className="lp-container">
              <h2 id="more-guides" className="lp-h2">More guides</h2>
              <GuideList guides={rest} summary="dek" />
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

export default GuidesIndexPage;
