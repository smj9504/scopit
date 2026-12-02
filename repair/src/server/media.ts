/**
 * GET /media/<key>: project photos from R2. Keys never change (a replaced
 * photo gets a new key), so responses are cached for a year.
 */
import type { Env } from './env';

const KEY_RE = /^projects\/[a-z0-9]{6,16}\/[a-z0-9]{8,16}(-thumb)?\.(jpg|png|webp)$/;

export async function handleMedia(request: Request, env: Env): Promise<Response> {
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405, headers: { Allow: 'GET, HEAD' } });
  const key = decodeURIComponent(new URL(request.url).pathname.replace(/^\/media\//, ''));
  if (!KEY_RE.test(key)) return new Response('Not Found', { status: 404, headers: { 'Cache-Control': 'no-store' } });

  const cache = typeof caches !== 'undefined' ? (caches as unknown as { default?: Cache }).default : undefined;
  if (cache && request.method === 'GET') {
    const hit = await cache.match(request);
    if (hit) return hit;
  }

  const object = await env.MEDIA.get(key);
  if (!object) return new Response('Not Found', { status: 404, headers: { 'Cache-Control': 'public, max-age=60' } });
  const response = new Response(request.method === 'HEAD' ? null : object.body, {
    headers: {
      'Content-Type': object.httpMetadata?.contentType || 'application/octet-stream',
      'Content-Length': String(object.size),
      'Cache-Control': 'public, max-age=31536000, immutable',
      ETag: object.httpEtag,
      'X-Content-Type-Options': 'nosniff',
      'Content-Security-Policy': "default-src 'none'; sandbox",
    },
  });
  if (cache && request.method === 'GET') {
    try {
      await cache.put(request, response.clone());
    } catch {
      /* the Cache API is not available on every host */
    }
  }
  return response;
}
