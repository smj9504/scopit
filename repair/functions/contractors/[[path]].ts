// /contractors/...: the directory, profiles, and project pages, rendered from D1 on each request.
import { handleContractors } from '../../src/server/directory-pages';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> => handleContractors(ctx.request, ctx.env);
