// /work/...: recent projects from every contractor, rendered from D1 on each request.
import { handleWork } from '../../src/server/directory-pages';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> => handleWork(ctx.request, ctx.env);
