/**
 * /rss.xml: the guides, newest first. Feed readers, and tools that post new
 * guides to a Facebook page automatically, read this.
 */
import type { APIRoute } from 'astro';
import { articlePath, getArticles } from '../content-helpers';
import { escapeHtml } from '../shared/format';
import { topicLabel } from '../shared/services';
import { absoluteUrl, SITE } from '../site';

export const GET: APIRoute = async () => {
  const articles = (await getArticles()).slice(0, 50);
  const items = articles
    .map((a) => {
      const url = absoluteUrl(articlePath(a));
      return `    <item>
      <title>${escapeHtml(a.data.title)}</title>
      <link>${url}</link>
      <guid isPermaLink="true">${url}</guid>
      <pubDate>${new Date(`${a.data.date.toISOString().slice(0, 10)}T12:00:00Z`).toUTCString()}</pubDate>
      <category>${escapeHtml(topicLabel(a.data.category))}</category>
      <description>${escapeHtml(a.data.summary)}</description>
    </item>`;
    })
    .join('\n');
  const body = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeHtml(SITE.name)} guides</title>
    <link>${absoluteUrl('/guides/')}</link>
    <atom:link href="${absoluteUrl('/rss.xml')}" rel="self" type="application/rss+xml" />
    <description>${escapeHtml(SITE.description)}</description>
    <language>en-us</language>
${items}
  </channel>
</rss>
`;
  return new Response(body, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
};
