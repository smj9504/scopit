/**
 * Scopit - Guides index
 * Route: /guides  (public, indexable, prerendered with body)
 *
 * Lists every published Markdown guide in src/content/guides/, newest first,
 * so a new .md file shows up here (and in the crawlable HTML) on the next build.
 */
import React from 'react';
import { Link } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { colors, fonts, borderRadius } from '@/styles/theme';
import { useIsMobile } from '@/hooks/useIsMobile';
import { Seo } from '@/components/Seo';
import { GuideSiteFooter, GuideSiteHeader, formatGuideDate } from '@/components/GuideLayout';
import { GUIDES } from 'virtual:guides';
import { GUIDES_INDEX } from '@/content/guides/guidesIndex';

const ORIGIN = 'https://www.scopit.work';

const GuidesIndexPage: React.FC = () => {
  const isMobile = useIsMobile();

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
    <div style={{ minHeight: '100vh', background: colors.bgLight, fontFamily: fonts.body }}>
      <Seo title={GUIDES_INDEX.title} description={GUIDES_INDEX.description} path={GUIDES_INDEX.path} />
      <Helmet>
        <script type="application/ld+json">{JSON.stringify(breadcrumbLd)}</script>
        <script type="application/ld+json">{JSON.stringify(itemListLd)}</script>
      </Helmet>

      <GuideSiteHeader />

      <main style={{ maxWidth: 820, margin: '0 auto', padding: isMobile ? '40px 20px 56px' : '64px 24px 80px' }}>
        <h1
          style={{
            fontFamily: fonts.heading,
            fontSize: isMobile ? 30 : 42,
            fontWeight: 800,
            lineHeight: 1.15,
            color: colors.textPrimary,
            margin: '0 0 14px',
          }}
        >
          {GUIDES_INDEX.h1}
        </h1>
        <p
          style={{
            fontSize: isMobile ? 17 : 19,
            lineHeight: 1.6,
            color: colors.textSecondary,
            margin: '0 0 36px',
            maxWidth: 640,
          }}
        >
          {GUIDES_INDEX.subhead}
        </p>

        <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 16 }}>
          {GUIDES.map((g) => (
            <li key={g.slug}>
              <article
                style={{
                  background: colors.bgWhite,
                  border: `1px solid ${colors.border}`,
                  borderRadius: borderRadius.lg,
                  padding: isMobile ? 22 : 28,
                }}
              >
                <h2 style={{ fontFamily: fonts.heading, fontSize: isMobile ? 20 : 22, fontWeight: 700, lineHeight: 1.3, margin: '0 0 8px' }}>
                  <Link to={g.path} style={{ color: colors.textPrimary, textDecoration: 'none' }}>
                    {g.h1}
                  </Link>
                </h2>
                <p style={{ fontSize: 16, lineHeight: 1.65, color: colors.textSecondary, margin: '0 0 12px' }}>{g.dek}</p>
                <p style={{ fontSize: 14, color: colors.textMuted, margin: 0 }}>
                  Updated <time dateTime={g.updated}>{formatGuideDate(g.updated)}</time> · {g.readingMinutes} min read
                </p>
              </article>
            </li>
          ))}
        </ul>
      </main>

      <GuideSiteFooter />
    </div>
  );
};

export default GuidesIndexPage;
