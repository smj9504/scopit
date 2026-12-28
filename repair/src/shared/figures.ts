/**
 * Turns a picture that stands alone in a guide,
 *   ![what it shows](/figures/name.webp "Caption")
 * into a <figure> with its size (so the page doesn't jump while loading) and a caption.
 * `sizeOf` returns the pixel size of a file under public/.
 */
export interface ImageSize {
  width: number;
  height: number;
}

const ALONE = /<p>\s*(<img\b[^>]*>)\s*<\/p>/g;
const attr = (tag: string, name: string): string | undefined => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1];

export async function withFigures(html: string, sizeOf: (src: string) => Promise<ImageSize>): Promise<string> {
  const sizes = new Map<string, ImageSize>();
  for (const [, tag] of html.matchAll(ALONE)) {
    const src = attr(tag!, 'src');
    if (src?.startsWith('/') && !sizes.has(src)) sizes.set(src, await sizeOf(src));
  }
  return html.replace(ALONE, (whole, tag: string) => {
    const src = attr(tag, 'src');
    const size = src ? sizes.get(src) : undefined;
    if (!src || !size) return whole;
    const caption = attr(tag, 'title');
    return (
      `<figure class="figure"><img src="${src}" alt="${attr(tag, 'alt') ?? ''}" width="${size.width}" height="${size.height}" loading="lazy" decoding="async">` +
      `${caption ? `<figcaption>${caption}</figcaption>` : ''}</figure>`
    );
  });
}
