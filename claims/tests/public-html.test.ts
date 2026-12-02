import { describe, expect, it } from 'vitest';
import { publicHtml } from '../src/site';

const hidden = new Set(['/what-is-a-public-adjuster/', '/guides/can-you-file-a-claim-after-repairs/']);

describe('publicHtml', () => {
  it('removes author comments', () => {
    const html = ['<!-- TODO: Needs attorney review. Draft only. -->', '<p>Terms.</p>'].join('\n');
    expect(publicHtml(html, new Set())).toBe('<p>Terms.</p>');
  });

  it('turns links to unpublished pages into plain text', () => {
    const html = '<p>Read <a href="/what-is-a-public-adjuster/">what a public adjuster does</a> first.</p>';
    expect(publicHtml(html, hidden)).toBe('<p>Read what a public adjuster does first.</p>');
  });

  it('matches with or without a trailing slash, hash, or query', () => {
    const html =
      '<a href="/guides/can-you-file-a-claim-after-repairs">a</a> <a href="/what-is-a-public-adjuster/#fees">b</a>';
    expect(publicHtml(html, hidden)).toBe('a b');
  });

  it('keeps links to published pages and other sites', () => {
    const html =
      '<a href="/guides/will-a-claim-raise-your-premium/">premium</a> <a href="https://www.scc.virginia.gov/">SCC</a> <a href="#sources">sources</a>';
    expect(publicHtml(html, hidden)).toBe(html);
  });
});
