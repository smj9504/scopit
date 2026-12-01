/**
 * Scopit - one guide, by slug
 * Route: /guides/:slug  (public, indexable; every published .md in
 * src/content/guides/ is prerendered with its body at build time)
 *
 * The metadata (title, short answer, TOC) is available at once; the body is a
 * small lazy chunk per guide, so adding guides doesn't grow the other pages.
 */
import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { GUIDES, GUIDE_LOADERS } from 'virtual:guides';
import GuideLayout from '@/components/guides/GuideLayout';
import NotFoundPage from '@/pages/public/NotFoundPage';

const GuidePage: React.FC = () => {
  const { slug = '' } = useParams();
  const meta = GUIDES.find((g) => g.slug === slug);
  const [html, setHtml] = useState<{ slug: string; body: string } | null>(null);

  useEffect(() => {
    if (!meta) return;
    let cancelled = false;
    GUIDE_LOADERS[meta.slug]().then((m) => {
      if (!cancelled) setHtml({ slug: meta.slug, body: m.default });
    });
    return () => {
      cancelled = true;
    };
  }, [meta]);

  // Opening a guide from another page starts at the top; an anchor link
  // (#section) scrolls to its heading once the body is in. Both jump at once:
  // the site's smooth scrolling would run through the whole article.
  useEffect(() => {
    if (!html) return;
    const id = decodeURIComponent(window.location.hash.slice(1));
    if (id) document.getElementById(id)?.scrollIntoView({ behavior: 'instant' });
    else window.scrollTo({ top: 0, behavior: 'instant' });
  }, [html]);

  if (!meta) return <NotFoundPage />;
  return <GuideLayout meta={meta} html={html && html.slug === meta.slug ? html.body : null} />;
};

export default GuidePage;
