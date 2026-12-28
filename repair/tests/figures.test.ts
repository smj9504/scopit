import { describe, expect, it } from 'vitest';
import { withFigures } from '../src/shared/figures';

const sizeOf = async () => ({ width: 1200, height: 900 });

describe('withFigures', () => {
  it('turns a picture on its own line into a figure with its size and caption', async () => {
    const html = '<p>Before.</p>\n<p><img src="/figures/a.webp" alt="What it shows" title="The caption"></p>';
    expect(await withFigures(html, sizeOf)).toBe(
      '<p>Before.</p>\n<figure class="figure"><img src="/figures/a.webp" alt="What it shows" width="1200" height="900" loading="lazy" decoding="async"><figcaption>The caption</figcaption></figure>',
    );
  });

  it('leaves out the caption when there is none', async () => {
    expect(await withFigures('<p><img src="/images/a.jpg" alt="A"></p>', sizeOf)).not.toContain('figcaption');
  });

  it('leaves pictures inside a sentence and other sites’ pictures alone', async () => {
    const html = '<p>See <img src="/figures/a.webp" alt="A"> here.</p><p><img src="https://example.com/a.png" alt="A"></p>';
    expect(await withFigures(html, sizeOf)).toBe(html);
  });
});
