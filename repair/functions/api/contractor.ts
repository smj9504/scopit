// GET /api/contractor?slug=: the public facts the message page shows.
import { handleContractorInfo } from '../../src/server/handlers';
import { methodNotAllowed } from '../../src/server/http';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> | Response =>
  ctx.request.method === 'GET' ? handleContractorInfo(ctx.request, ctx.env) : methodNotAllowed('GET');
