/** /llms-full.txt: the full text of every published guide, for AI assistants. */
import type { APIRoute } from 'astro';
import { getGuides, guidePath, iso } from '../content-helpers';
import { absoluteUrl, SITE } from '../site';

export const GET: APIRoute = async () => {
  const parts = [`# ${SITE.name}: full text of the guides`, '', `> ${SITE.description}`, ''];
  for (const g of await getGuides()) {
    parts.push(
      `## ${g.data.title}`,
      '',
      `URL: ${absoluteUrl(guidePath(g))}`,
      `Published ${iso(g.data.date)} · Reviewed ${iso(g.data.lastReviewed)}`,
      '',
      `In short: ${g.data.summary}`,
      '',
      (g.body ?? '').replace(/<!--[\s\S]*?-->/g, '').replace(/^\[\[visual:[^\]]*\]\]\n*/gm, '').replace(/^## /gm, '### ').trim(),
      '',
      'Sources:',
      ...g.data.sources.map((s) => `- ${s.title} (${s.publisher}): ${s.url}`),
      '',
    );
  }
  return new Response(parts.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
