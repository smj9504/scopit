import { test } from 'node:test';
import assert from 'node:assert/strict';
import { unlinkPending } from './vite-plugin-guides.mjs';

const status = new Map([['live-guide', true], ['later-guide', false]]);

test('a link to a guide that is not out yet becomes plain text', () => {
  const html = '<p>See <a href="/guides/later-guide#faq">the <em>later</em> one</a> and <a href="/guides/live-guide">this</a>.</p>';
  assert.equal(
    unlinkPending(html, status, 'x.md'),
    '<p>See the <em>later</em> one and <a href="/guides/live-guide">this</a>.</p>',
  );
});

test('other links stay, and an unknown guide stops the build', () => {
  const html = '<a href="/templates/a.xlsx">file</a> <a href="https://claims.scopit.work/guides/x/" rel="noopener">out</a>';
  assert.equal(unlinkPending(html, status, 'x.md'), html);
  assert.throws(() => unlinkPending('<a href="/guides/typo">x</a>', status, 'x.md'), /no such guide/);
});
