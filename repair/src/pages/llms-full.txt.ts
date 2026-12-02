/** /llms-full.txt: the full text of every live guide, for AI assistants. */
import type { APIRoute } from 'astro';
import { articlePath, getArticles } from '../content-helpers';
import { topicLabel } from '../shared/services';
import { absoluteUrl, SITE } from '../site';

export const GET: APIRoute = async () => {
  const articles = await getArticles();
  const parts = [`# ${SITE.name}: full text of the guides`, '', `> ${SITE.description}`, ''];
  for (const a of articles) {
    parts.push(
      `## ${a.data.title}`,
      '',
      `URL: ${absoluteUrl(articlePath(a))}`,
      `Topic: ${topicLabel(a.data.category)} · Published ${a.data.date.toISOString().slice(0, 10)} · Reviewed ${a.data.updated.toISOString().slice(0, 10)}`,
      '',
      `In short: ${a.data.summary}`,
      '',
      (a.body ?? '').replace(/<!--[\s\S]*?-->/g, '').replace(/^## /gm, '### ').trim(),
      '',
      'Sources:',
      ...a.data.sources.map((s) => `- ${s.title} (${s.publisher}): ${s.url}`),
      '',
    );
  }
  return new Response(parts.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
