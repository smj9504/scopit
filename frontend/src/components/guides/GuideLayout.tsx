/**
 * Scopit - Guide (long-form article) layout
 *
 * Renders one Markdown guide from src/content/guides/ (see
 * scripts/vite-plugin-guides.mjs) in the landing page's look: breadcrumb, H1
 * with the "Short answer" beside it, a table of contents from the guide's ##
 * headings, the body (HTML rendered at build time, styled by .guide-prose in
 * guides.css), the call to action and links to other guides, plus Article +
 * BreadcrumbList + FAQPage JSON-LD.
 *
 * Pure at render (no window access, no fetching), so src/entrySeo.tsx renders
 * the full article to static HTML at build time. That matters: AI search
 * crawlers generally don't run JavaScript, so the text must be in the HTML.
 * The layout is all CSS for a related reason: the static HTML has to fit a
 * phone before any JavaScript runs.
 */
import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { GUIDES, type GuideMeta } from 'virtual:guides';
import { Seo } from '@/components/Seo';
import SiteHeader from '@/components/site/SiteHeader';
import SiteFooter from '@/components/site/SiteFooter';
import CtaBand from '@/components/site/CtaBand';
import HeadingText from '@/components/site/HeadingText';
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';
import GuideDate from './GuideDate';
import GuideList from './GuideList';
import { useActiveSection } from './useActiveSection';
import './guides.css';

const ORIGIN = 'https://www.scopit.work';
const MORE_GUIDES = 4;

interface GuideLayoutProps {
  meta: GuideMeta;
  /** The guide's rendered body. null while the browser is still loading it. */
  html: string | null;
}

const GuideLayout: React.FC<GuideLayoutProps> = ({ meta, html }) => {
  const navigate = useNavigate();
  const activeSection = useActiveSection(meta.toc, html !== null);
  const url = `${ORIGIN}${meta.path}`;
  const otherGuides = GUIDES.filter((g) => g.slug !== meta.slug).slice(0, MORE_GUIDES);

  // Internal links inside the Markdown body are plain <a href="/...">; route
  // them through React Router so they don't reload the whole app.
  const onBodyClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const a = (e.target as HTMLElement).closest('a');
    const href = a?.getAttribute('href');
    // Downloads (/templates/*.xlsx) are files, not app pages.
    if (!a || !href || !href.startsWith('/') || href.startsWith('/templates/') || a.target || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    navigate(href);
  };

  const articleLd = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: meta.h1,
    description: meta.description,
    abstract: meta.shortAnswer,
    datePublished: meta.published,
    dateModified: meta.updated,
    inLanguage: 'en-US',
    mainEntityOfPage: url,
    image: `${ORIGIN}/og-image.png`,
    author: { '@type': 'Organization', name: 'Scopit', url: `${ORIGIN}/` },
    publisher: { '@type': 'Organization', name: 'Scopit', url: `${ORIGIN}/` },
  };

  const breadcrumbLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
      { '@type': 'ListItem', position: 2, name: 'Guides', item: `${ORIGIN}${GUIDES_INDEX.path}` },
      { '@type': 'ListItem', position: 3, name: meta.breadcrumbName, item: url },
    ],
  };

  const faqLd = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: meta.faqs.map((f) => ({
      '@type': 'Question',
      name: f.q,
      acceptedAnswer: { '@type': 'Answer', text: f.a },
    })),
  };

  return (
    <div className="lp">
      <Seo title={meta.title} description={meta.description} path={meta.path} type="article" />
      <Helmet>
        <script type="application/ld+json">{JSON.stringify(articleLd)}</script>
        <script type="application/ld+json">{JSON.stringify(breadcrumbLd)}</script>
        <script type="application/ld+json">{JSON.stringify(faqLd)}</script>
      </Helmet>

      <SiteHeader />

      <main>
        <article>
          <header className="gd-hero">
            <div className="lp-container">
              {/* Mirrors the BreadcrumbList JSON-LD */}
              <nav className="gd-crumbs" aria-label="Breadcrumb">
                <Link to="/">Home</Link>
                <span aria-hidden="true">/</span>
                <Link to={GUIDES_INDEX.path}>Guides</Link>
                <span aria-hidden="true">/</span>
                <span aria-current="page">{meta.breadcrumbName}</span>
              </nav>

              <div className="lp-split gd-hero__split">
                <div className="gd-hero__copy">
                  <h1><HeadingText text={meta.h1} /></h1>
                  <p className="gd-hero__dek">{meta.dek}</p>
                  <p className="gd-meta">
                    <GuideDate iso={meta.updated} />
                    <span>{meta.readingMinutes} min read</span>
                    <span>By Scopit</span>
                  </p>
                </div>

                {/* The direct answer up top, for readers and for search */}
                <section className="gd-panel gd-answer" aria-labelledby="short-answer">
                  <h2 id="short-answer">Short answer</h2>
                  <p>{meta.shortAnswer}</p>
                </section>
              </div>
            </div>
          </header>

          <div className="gd-body">
            <div className="lp-container">
              <nav className="gd-toc" aria-labelledby="on-this-page">
                <h2 id="on-this-page">On this page</h2>
                <ol>
                  {meta.toc.map((s) => (
                    <li key={s.id}>
                      <a href={`#${s.id}`} aria-current={s.id === activeSection ? 'location' : undefined}>
                        {s.label}
                      </a>
                    </li>
                  ))}
                </ol>
              </nav>

              <div className="gd-body__text">
                {/* HTML rendered from the guide's Markdown at build time */}
                {html !== null ? (
                  <div className="guide-prose" onClick={onBodyClick} dangerouslySetInnerHTML={{ __html: html }} />
                ) : (
                  <div style={{ minHeight: '60vh' }} aria-busy="true" />
                )}
                <p className="lp-note gd-disclaimer">
                  Written by the team behind Scopit, estimating software for restoration contractors. This guide is
                  general information for contractors pricing their own work. It is not legal or insurance advice.
                </p>
              </div>
            </div>
          </div>
        </article>

        <CtaBand
          heading={meta.ctaHeading}
          body={meta.ctaBody}
          primary={meta.primaryCta}
          secondary={meta.secondaryCta}
        />

        {/* Other guides (internal linking) */}
        {otherGuides.length > 0 && (
          <section className="gd-more" aria-labelledby="more-guides">
            <div className="lp-container">
              <div className="gd-more__head">
                <h2 id="more-guides" className="lp-h2">More guides</h2>
                <Link to={GUIDES_INDEX.path} className="lp-link">All guides</Link>
              </div>
              <GuideList guides={otherGuides} summary="cardSummary" />
            </div>
          </section>
        )}
      </main>

      <SiteFooter />
    </div>
  );
};

export default GuideLayout;
