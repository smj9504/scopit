// Types for the virtual modules and .md imports produced by
// scripts/vite-plugin-guides.mjs (Markdown guides under src/content/guides/).

declare module 'virtual:guides' {
  export interface GuideLinkTarget {
    label: string;
    to: string;
  }
  export interface GuideFaq {
    q: string;
    a: string;
  }
  export interface GuideTocItem {
    id: string;
    label: string;
  }
  export type GuideTopic = 'packing' | 'cabinets' | 'bathrooms' | 'estimates';
  export interface GuideMeta {
    slug: string;
    /** `/guides/<slug>` */
    path: string;
    title: string;
    description: string;
    h1: string;
    dek: string;
    shortAnswer: string;
    cardSummary: string;
    breadcrumbName: string;
    topic: GuideTopic;
    /** YYYY-MM-DD */
    published: string;
    updated: string;
    readingMinutes: number;
    draft: boolean;
    primaryCta: GuideLinkTarget;
    secondaryCta?: GuideLinkTarget;
    ctaHeading: string;
    ctaBody: string;
    toc: GuideTocItem[];
    faqs: GuideFaq[];
  }
  /** Every published guide, newest first. */
  export const GUIDES: GuideMeta[];
  /** slug -> lazy import of the guide's rendered body HTML. */
  export const GUIDE_LOADERS: Record<string, () => Promise<{ default: string }>>;
}

declare module 'virtual:guides-ssr' {
  /** slug -> rendered body HTML (build-time SSR only). */
  export const GUIDE_HTML: Record<string, string>;
}

declare module '*.md' {
  const html: string;
  export default html;
}
