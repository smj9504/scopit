// /sitemap-directory.xml: contractor profiles, projects, and list pages, from D1.
import { handleDirectorySitemap } from '../src/server/directory-pages';
import type { PagesContext } from '../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> => handleDirectorySitemap(ctx.request, ctx.env);
