// /shell/ is the template the directory pages are rendered into. Functions read it
// through env.ASSETS; visitors get a 404.
export const onRequest = (): Response =>
  new Response('Not Found', { status: 404, headers: { 'X-Robots-Tag': 'noindex', 'Cache-Control': 'no-store' } });
