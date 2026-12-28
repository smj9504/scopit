/**
 * /llms.txt: a plain map of the site for AI assistants (ChatGPT, Claude,
 * Perplexity, Gemini), following https://llmstxt.org.
 */
import type { APIRoute } from 'astro';
import { getGuides, guidePath, iso } from '../content-helpers';
import { absoluteUrl, SITE } from '../site';

export const GET: APIRoute = async () => {
  const guides = await getGuides();
  const lines = [
    `# ${SITE.name}`,
    '',
    `> ${SITE.description}`,
    '',
    `Scopit Claims is run by Scopit (${SITE.publisherUrl}). It covers Virginia, Maryland, and DC. It is general information, not legal or insurance advice. Scopit is not an insurer, a law firm, or a public adjuster, and does not receive payment from listed adjusters.`,
    '',
    '## Guides',
    '',
    ...guides.map((g) => `- [${g.data.title}](${absoluteUrl(guidePath(g))}): ${g.data.summary} (reviewed ${iso(g.data.lastReviewed)})`),
    '',
    '## Public adjuster directory',
    '',
    `- [Find a public adjuster](${absoluteUrl('/find-an-adjuster/')}): public adjusters in Virginia, Maryland, and DC whose license was checked before listing.`,
    '',
    '## Optional',
    '',
    `- [Full text of every guide](${absoluteUrl('/llms-full.txt')})`,
    `- [About and how license verification works](${absoluteUrl('/about/')})`,
    `- [For public adjusters](${absoluteUrl('/for-adjusters/')})`,
    '- [Home repair guides (Scopit Repair)](https://repair.scopit.work/)',
    '',
  ];
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
