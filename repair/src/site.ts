/**
 * Site-wide settings for the static build. Values that change between
 * environments come from environment variables (see .env.example).
 */

export const SITE = {
  name: 'Scopit Repair',
  publisher: 'Scopit',
  publisherUrl: 'https://www.scopit.work',
  description:
    'Free repair guides for homeowners and building owners in Virginia, Maryland, and DC, and a directory of contractors who show their finished jobs with photos and real prices.',
  locale: 'en_US',
  region: 'Virginia, Maryland, and DC',
  contactEmail: import.meta.env.PUBLIC_CONTACT_EMAIL || 'repair@scopit.work',
  /** The sister site for insurance claims. */
  claimsUrl: 'https://claims.scopit.work/',
};

export const PUBLIC_CONFIG = {
  /** Cloudflare Web Analytics token (public value). Empty: no analytics is loaded. */
  cfAnalyticsToken: import.meta.env.PUBLIC_CF_ANALYTICS_TOKEN || '',
  /** Cloudflare Turnstile site key. The default is Cloudflare's always-pass test key for local work. */
  turnstileSiteKey: import.meta.env.PUBLIC_TURNSTILE_SITE_KEY || '1x00000000000000000000AA',
  /** Search engine and Facebook ownership tokens (optional; DNS verification is preferred). */
  gscVerification: import.meta.env.PUBLIC_GSC_VERIFICATION || '',
  bingVerification: import.meta.env.PUBLIC_BING_VERIFICATION || '',
  fbDomainVerification: import.meta.env.PUBLIC_FB_DOMAIN_VERIFICATION || '',
};

/** Internal link. The site always runs at the root of its host; kept as one place to change that. */
export function href(path: string): string {
  if (/^(https?:|mailto:|tel:|#)/.test(path)) return path;
  return path.startsWith('/') ? path : `/${path}`;
}

/** Absolute URL for canonical links, Open Graph, sitemaps, feeds, and JSON-LD. */
export function absoluteUrl(path: string): string {
  const site = (import.meta.env.SITE || 'https://repair.scopit.work').replace(/\/+$/, '');
  return `${site}${href(path)}`;
}

/**
 * Prepare rendered Markdown for a public page: drop author comments
 * (<!-- TODO ... -->), and turn links to pages that are not built yet into
 * plain text. `hidden` holds site paths such as "/guides/x/".
 */
export function publicHtml(html: string, hidden: ReadonlySet<string>): string {
  const withoutComments = html.replace(/<!--[\s\S]*?-->\n?/g, '');
  if (hidden.size === 0) return withoutComments;
  return withoutComments.replace(/<a\s[^>]*?href="(\/[^"#?]*)[^"]*"[^>]*>([\s\S]*?)<\/a>/g, (link, path: string, text: string) => {
    const page = path.endsWith('/') ? path : `${path}/`;
    return hidden.has(page) ? text : link;
  });
}
