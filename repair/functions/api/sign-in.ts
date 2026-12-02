// POST /api/sign-in: email a contractor a one-time sign-in link.
import { handleSignIn } from '../../src/server/handlers';
import { methodNotAllowed } from '../../src/server/http';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> | Response =>
  ctx.request.method === 'POST' ? handleSignIn(ctx.request, ctx.env, { waitUntil: (p) => ctx.waitUntil(p) }) : methodNotAllowed('POST');
