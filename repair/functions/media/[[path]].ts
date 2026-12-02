// /media/*: project photos from R2.
import { handleMedia } from '../../src/server/media';
import type { PagesContext } from '../../src/server/pages';

export const onRequest = (ctx: PagesContext): Promise<Response> => handleMedia(ctx.request, ctx.env);
