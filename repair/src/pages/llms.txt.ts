/**
 * /llms.txt: a plain map of the site for AI assistants (ChatGPT, Claude,
 * Perplexity, Gemini), following https://llmstxt.org. The contractor
 * directory changes daily, so it is described with links rather than listed;
 * /sitemap-directory.xml lists every profile and project.
 */
import type { APIRoute } from 'astro';
import { articlePath, getArticles, getTopics, topicPath } from '../content-helpers';
import { SERVICES, topicLabel } from '../shared/services';
import { absoluteUrl, SITE } from '../site';

export const GET: APIRoute = async () => {
  const articles = await getArticles();
  const topics = await getTopics();
  const lines = [
    `# ${SITE.name}`,
    '',
    `> ${SITE.description}`,
    '',
    `Scopit Repair is run by Scopit (${SITE.publisherUrl}). It covers ${SITE.region}. Scopit is not a contractor and does not do, inspect, or guarantee work. Contractors post their own finished projects with photos, the city, and the price: about what the owner paid for a cash job, or only the deductible for an insurance claim job. No paid placement, ratings, or reviews.`,
    '',
    '## Guides',
    '',
    ...articles.map((a) => `- [${a.data.title}](${absoluteUrl(articlePath(a))}): ${a.data.summary} (${topicLabel(a.data.category)}, reviewed ${a.data.updated.toISOString().slice(0, 10)})`),
    '',
    '## Topics',
    '',
    ...topics.map((t) => `- [${t.label}](${absoluteUrl(topicPath(t.code))}): ${t.blurb}`),
    '',
    '## Contractor directory',
    '',
    `- [All contractors](${absoluteUrl('/contractors/')}): contractors in ${SITE.region}, newest work first.`,
    ...SERVICES.map((s) => `- [${s.pros}](${absoluteUrl(`/contractors/${s.code}/`)}): ${s.blurb}`),
    `- [Recent jobs and what they cost](${absoluteUrl('/work/')}): finished projects with photos, city, and price.`,
    `- [Directory sitemap](${absoluteUrl('/sitemap-directory.xml')}): every contractor profile and project page.`,
    '',
    '## Optional',
    '',
    `- [Full text of every guide](${absoluteUrl('/llms-full.txt')})`,
    `- [About and how the directory works](${absoluteUrl('/about/')})`,
    `- [For contractors](${absoluteUrl('/for-contractors/')})`,
    `- [Insurance claim guides (Scopit Claims)](${SITE.claimsUrl})`,
    '',
  ];
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
