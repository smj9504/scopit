// /api/account/*: sign-in links, profile, projects, and photo uploads for contractors.
import { handleAccount } from '../../../src/server/account';
import type { PagesContext } from '../../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> =>
  handleAccount(ctx.request, ctx.env, { waitUntil: (p) => ctx.waitUntil(p) });
