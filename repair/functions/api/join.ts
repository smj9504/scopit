// POST /api/join: a contractor's listing application.
import { handleJoin } from '../../src/server/handlers';
import { methodNotAllowed } from '../../src/server/http';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> | Response =>
  ctx.request.method === 'POST' ? handleJoin(ctx.request, ctx.env, { waitUntil: (p) => ctx.waitUntil(p) }) : methodNotAllowed('POST');
