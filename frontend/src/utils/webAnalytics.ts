/**
 * Cloudflare Web Analytics for the public pages: free visit counts, no cookies.
 *
 * It must never see private addresses (/sign/<token>, /app/..., password
 * resets), so it loads only when the visit starts on a listed public page and
 * didn't come from a private one. `spa: false` keeps it from reporting later
 * in-app navigation, such as signing in and opening a customer.
 */

/** Public by design (it is in the page source). Empty: analytics is off. */
const TOKEN = '53679b7930f14737b0f8efbf19829196';

const PUBLIC_PATHS = new Set([
  '/',
  '/packing-calculator',
  '/pack-out-estimate',
  '/insurance-packing-estimate',
  '/packing-report',
  '/xactimate-packing-estimate',
  '/water-damage-contents-estimate',
  '/fire-damage-contents-estimate',
  '/in-person-contract-signing',
  '/kitchen-cabinet-estimate',
  '/bathroom-estimate',
  '/packing-estimate',
  '/demo/packing',
  '/guides',
  '/privacy',
  '/terms',
]);

export function isPublicPath(pathname: string): boolean {
  const path = pathname.replace(/\/+$/, '') || '/';
  return PUBLIC_PATHS.has(path) || /^\/guides\/[a-z0-9-]+$/.test(path);
}

/** True if this page load may be counted. */
export function shouldCount(href: string, referrer: string): boolean {
  const url = new URL(href);
  if (url.hostname !== 'www.scopit.work' || !isPublicPath(url.pathname)) return false;
  if (!referrer) return true;
  try {
    const from = new URL(referrer);
    return from.origin !== url.origin || isPublicPath(from.pathname);
  } catch {
    return false;
  }
}

export function startWebAnalytics(token = TOKEN): void {
  if (!token || !shouldCount(window.location.href, document.referrer)) return;
  const script = document.createElement('script');
  script.type = 'module';
  script.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  script.dataset.cfBeacon = JSON.stringify({ token, spa: false });
  document.body.appendChild(script);
}
