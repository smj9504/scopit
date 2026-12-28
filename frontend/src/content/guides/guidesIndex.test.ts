import { describe, expect, it } from 'vitest';
import { guidesPageMeta, guidesPagePath, paginateGuides } from './guidesIndex';

const list = (n: number) => Array.from({ length: n }, (_, i) => i + 1);

describe('paginateGuides', () => {
  it('puts the newest guide and ten more on page 1, then ten a page', () => {
    expect(paginateGuides(list(25)).map((p) => p.length)).toEqual([11, 10, 4]);
  });

  it('keeps every guide once, in order', () => {
    expect(paginateGuides(list(37)).flat()).toEqual(list(37));
  });

  it('adds no empty last page', () => {
    expect(paginateGuides(list(11))).toHaveLength(1);
    expect(paginateGuides(list(21))).toHaveLength(2);
    expect(paginateGuides([])).toEqual([[]]);
  });
});

describe('page addresses', () => {
  it('keeps /guides as page 1 and gives the others their own title', () => {
    expect(guidesPagePath(1)).toBe('/guides');
    expect(guidesPagePath(2)).toBe('/guides/page/2');
    expect(guidesPageMeta(2).title).not.toBe(guidesPageMeta(1).title);
  });
});
