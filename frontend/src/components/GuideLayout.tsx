/**
 * Scopit - Guide (long-form article) layout
 *
 * Renders one Markdown guide from src/content/guides/ (see
 * scripts/vite-plugin-guides.mjs): breadcrumb, H1, the "Short answer" box, a
 * table of contents from the guide's ## headings, the body (HTML rendered at
 * build time, styled by .guide-prose in global.css), the call to action and
 * links to other guides, plus Article + BreadcrumbList + FAQPage JSON-LD.
 *
 * Pure at render (no window access, no fetching), so src/entrySeo.tsx renders
 * the full article to static HTML at build time. That matters: AI search
 * crawlers generally don't run JavaScript, so the text must be in the HTML.
 */
import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { Button } from 'antd';
import { GUIDES, type GuideMeta } from 'virtual:guides';
import { colors, fonts, borderRadius } from '@/styles/theme';
import { useIsMobile } from '@/hooks/useIsMobile';
import { Seo } from '@/components/Seo';
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';

const ORIGIN = 'https://www.scopit.work';
const CONTACT_EMAIL = 'hello@scopit.work';
const ARTICLE_MAX_WIDTH = 760;
const MORE_GUIDES = 4;

const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

/** "2026-11-26" -> "November 26, 2026", without Date (no timezone drift in SSR). */
export function formatGuideDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number);
  return `${MONTHS[m - 1]} ${d}, ${y}`;
}

/* ---------- Shared header / footer ---------- */

export const GuideSiteHeader: React.FC = () => (
  <header style={{ padding: '18px 24px', background: colors.bgWhite, borderBottom: `1px solid ${colors.border}` }}>
    <div
      style={{
        maxWidth: 1080,
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 16,
      }}
    >
      <Link to="/" style={{ textDecoration: 'none' }}>
        <span style={{ fontFamily: fonts.heading, fontSize: 20, fontWeight: 700, color: colors.primary }}>Scopit</span>
      </Link>
      <nav aria-label="Site" style={{ display: 'flex', gap: 20, alignItems: 'center', fontSize: 15 }}>
        <Link to={GUIDES_INDEX.path} style={{ color: colors.textSecondary, textDecoration: 'none', fontWeight: 500 }}>
          Guides
        </Link>
        <Link to="/login" style={{ color: colors.textSecondary, textDecoration: 'none', fontWeight: 500 }}>
          Log in
        </Link>
      </nav>
    </div>
  </header>
);

export const GuideSiteFooter: React.FC = () => (
  <footer style={{ borderTop: `1px solid ${colors.border}`, background: colors.bgWhite, padding: '28px 24px' }}>
    <div
      style={{
        maxWidth: 1080,
        margin: '0 auto',
        display: 'flex',
        flexWrap: 'wrap',
        gap: 16,
        alignItems: 'center',
        justifyContent: 'space-between',
      }}
    >
      <span style={{ fontFamily: fonts.heading, fontWeight: 700, color: colors.primary }}>Scopit</span>
      <nav aria-label="Footer" style={{ display: 'flex', gap: 20, flexWrap: 'wrap', fontSize: 14 }}>
        <Link to="/" style={{ color: colors.textSecondary, textDecoration: 'none' }}>Home</Link>
        <Link to={GUIDES_INDEX.path} style={{ color: colors.textSecondary, textDecoration: 'none' }}>Guides</Link>
        <Link to="/pack-out-estimate" style={{ color: colors.textSecondary, textDecoration: 'none' }}>Pack-out estimates</Link>
        <Link to="/kitchen-cabinet-estimate" style={{ color: colors.textSecondary, textDecoration: 'none' }}>Cabinet estimates</Link>
        <Link to="/bathroom-estimate" style={{ color: colors.textSecondary, textDecoration: 'none' }}>Bathroom estimates</Link>
        <a href={`mailto:${CONTACT_EMAIL}`} style={{ color: colors.textSecondary, textDecoration: 'none' }}>Contact</a>
      </nav>
    </div>
  </footer>
);

/* ---------- The article layout ---------- */

interface GuideLayoutProps {
  meta: GuideMeta;
  /** The guide's rendered body. null while the browser is still loading it. */
  html: string | null;
}

const GuideLayout: React.FC<GuideLayoutProps> = ({ meta, html }) => {
  const isMobile = useIsMobile();
  const navigate = useNavigate();
  const url = `${ORIGIN}${meta.path}`;
  const otherGuides = GUIDES.filter((g) => g.slug !== meta.slug).slice(0, MORE_GUIDES);

  // Internal links inside the Markdown body are plain <a href="/...">; route
  // them through React Router so they don't reload the whole app.
  const onBodyClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const a = (e.target as HTMLElement).closest('a');
    const href = a?.getAttribute('href');
    if (!a || !href || !href.startsWith('/') || a.target || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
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

  const smallLabel: React.CSSProperties = {
    fontFamily: fonts.body,
    fontSize: 13,
    fontWeight: 600,
    letterSpacing: 0.4,
    textTransform: 'uppercase',
    color: colors.textMuted,
    margin: '0 0 10px',
  };

  return (
    <div style={{ minHeight: '100vh', background: colors.bgWhite, fontFamily: fonts.body }}>
      <Seo title={meta.title} description={meta.description} path={meta.path} type="article" />
      <Helmet>
        <script type="application/ld+json">{JSON.stringify(articleLd)}</script>
        <script type="application/ld+json">{JSON.stringify(breadcrumbLd)}</script>
        <script type="application/ld+json">{JSON.stringify(faqLd)}</script>
      </Helmet>

      <GuideSiteHeader />

      <main>
        <article
          style={{ maxWidth: ARTICLE_MAX_WIDTH, margin: '0 auto', padding: isMobile ? '28px 20px 16px' : '44px 24px 24px' }}
        >
          {/* Breadcrumb (mirrors the BreadcrumbList JSON-LD) */}
          <nav aria-label="Breadcrumb" style={{ fontSize: 14, color: colors.textMuted, marginBottom: 20 }}>
            <Link to="/" style={{ color: colors.textMuted, textDecoration: 'none' }}>Home</Link>
            <span aria-hidden="true"> / </span>
            <Link to={GUIDES_INDEX.path} style={{ color: colors.textMuted, textDecoration: 'none' }}>Guides</Link>
            <span aria-hidden="true"> / </span>
            <span aria-current="page">{meta.breadcrumbName}</span>
          </nav>

          <header>
            <h1
              style={{
                fontFamily: fonts.heading,
                fontSize: isMobile ? 30 : 42,
                fontWeight: 800,
                lineHeight: 1.15,
                color: colors.textPrimary,
                margin: '0 0 16px',
              }}
            >
              {meta.h1}
            </h1>
            <p
              style={{
                fontFamily: fonts.body,
                fontSize: isMobile ? 18 : 19,
                lineHeight: 1.7,
                color: colors.textSecondary,
                margin: '0 0 14px',
              }}
            >
              {meta.dek}
            </p>
            <p style={{ fontSize: 14, color: colors.textMuted, margin: 0 }}>
              Updated <time dateTime={meta.updated}>{formatGuideDate(meta.updated)}</time>
              {' · '}
              {meta.readingMinutes} min read
              {' · '}
              By Scopit
            </p>
          </header>

          {/* Short answer: the direct answer up top, for readers and for search */}
          <section
            aria-labelledby="short-answer"
            style={{
              margin: '28px 0',
              padding: isMobile ? '20px' : '24px 28px',
              background: colors.accentSubtle,
              borderLeft: `4px solid ${colors.accent}`,
              borderRadius: borderRadius.md,
            }}
          >
            <h2 id="short-answer" style={{ ...smallLabel, color: colors.accent, margin: '0 0 8px' }}>
              Short answer
            </h2>
            <p style={{ fontSize: 17, lineHeight: 1.75, color: colors.textPrimary, margin: 0 }}>{meta.shortAnswer}</p>
          </section>

          {/* Table of contents, from the guide's ## headings */}
          <nav
            aria-labelledby="on-this-page"
            style={{
              margin: '0 0 36px',
              padding: isMobile ? '18px 20px' : '20px 28px',
              border: `1px solid ${colors.border}`,
              borderRadius: borderRadius.md,
            }}
          >
            <h2 id="on-this-page" style={smallLabel}>On this page</h2>
            <ol style={{ margin: 0, paddingLeft: 20, fontSize: 15, lineHeight: 1.9 }}>
              {meta.toc.map((s) => (
                <li key={s.id}>
                  <a href={`#${s.id}`} style={{ color: colors.textSecondary, textDecoration: 'none' }}>
                    {s.label}
                  </a>
                </li>
              ))}
            </ol>
          </nav>

          {/* Body: HTML rendered from the guide's Markdown at build time */}
          {html !== null ? (
            <div className="guide-prose" onClick={onBodyClick} dangerouslySetInnerHTML={{ __html: html }} />
          ) : (
            <div style={{ minHeight: '60vh' }} aria-busy="true" />
          )}

          <p style={{ fontSize: 14, lineHeight: 1.6, color: colors.textMuted, margin: '8px 0' }}>
            Written by the team behind Scopit, estimating software for restoration contractors. This guide is general
            information for contractors pricing their own work. It is not legal or insurance advice.
          </p>
        </article>

        {/* Call to action */}
        <section style={{ maxWidth: ARTICLE_MAX_WIDTH, margin: '0 auto', padding: isMobile ? '8px 20px 40px' : '8px 24px 48px' }}>
          <div style={{ background: colors.primary, borderRadius: borderRadius.lg, padding: isMobile ? 28 : 36 }}>
            <h2
              style={{
                fontFamily: fonts.heading,
                fontSize: isMobile ? 22 : 25,
                fontWeight: 700,
                color: colors.textWhite,
                margin: '0 0 10px',
              }}
            >
              {meta.ctaHeading}
            </h2>
            <p style={{ fontFamily: fonts.body, fontSize: 15, color: '#d1d5db', margin: '0 0 22px', lineHeight: 1.6, maxWidth: 560 }}>
              {meta.ctaBody}
            </p>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              <Link to={meta.primaryCta.to}>
                <Button size="large" style={{ fontWeight: 600, background: colors.bgWhite, borderColor: colors.bgWhite }}>
                  {meta.primaryCta.label}
                </Button>
              </Link>
              {meta.secondaryCta && (
                <Link to={meta.secondaryCta.to}>
                  <Button size="large" ghost style={{ fontWeight: 600, color: colors.textWhite, borderColor: '#4b5563' }}>
                    {meta.secondaryCta.label}
                  </Button>
                </Link>
              )}
            </div>
          </div>
        </section>

        {/* Other guides (internal linking) */}
        {otherGuides.length > 0 && (
          <section
            aria-labelledby="more-guides"
            style={{ maxWidth: ARTICLE_MAX_WIDTH, margin: '0 auto', padding: isMobile ? '0 20px 48px' : '0 24px 64px' }}
          >
            <h2 id="more-guides" style={smallLabel}>More guides</h2>
            <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 12 }}>
              {otherGuides.map((g) => (
                <li key={g.slug}>
                  <Link
                    to={g.path}
                    style={{
                      display: 'block',
                      padding: '16px 20px',
                      border: `1px solid ${colors.border}`,
                      borderRadius: borderRadius.md,
                      textDecoration: 'none',
                    }}
                  >
                    <span style={{ display: 'block', fontFamily: fonts.heading, fontWeight: 700, fontSize: 16, color: colors.textPrimary }}>
                      {g.h1}
                    </span>
                    <span style={{ display: 'block', fontSize: 14, color: colors.textMuted, marginTop: 4 }}>{g.cardSummary}</span>
                  </Link>
                </li>
              ))}
            </ul>
            <p style={{ margin: '16px 0 0', fontSize: 15 }}>
              <Link to={GUIDES_INDEX.path} style={{ color: colors.accent }}>All guides</Link>
            </p>
          </section>
        )}
      </main>

      <GuideSiteFooter />
    </div>
  );
};

export default GuideLayout;
