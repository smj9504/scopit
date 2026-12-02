// GET /api/recent-work: newest public projects, for the home and topic pages.
import { handleRecentWork } from '../../src/server/handlers';
import { methodNotAllowed } from '../../src/server/http';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> | Response =>
  ctx.request.method === 'GET' ? handleRecentWork(ctx.request, ctx.env) : methodNotAllowed('GET');
