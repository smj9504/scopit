import { describe, expect, it } from 'vitest';
import { pageNumbers } from '../src/shared/pagination';

describe('pageNumbers', () => {
  it('lists every page when there are seven or fewer', () => {
    expect(pageNumbers(1, 1)).toEqual([1]);
    expect(pageNumbers(3, 7)).toEqual([1, 2, 3, 4, 5, 6, 7]);
  });

  it('keeps the first, last, current and neighbouring pages, with gaps between', () => {
    expect(pageNumbers(1, 20)).toEqual([1, 2, null, 20]);
    expect(pageNumbers(10, 20)).toEqual([1, null, 9, 10, 11, null, 20]);
    expect(pageNumbers(20, 20)).toEqual([1, null, 19, 20]);
  });

  it('shows a single skipped page instead of a gap', () => {
    expect(pageNumbers(4, 10)).toEqual([1, 2, 3, 4, 5, null, 10]);
    expect(pageNumbers(7, 10)).toEqual([1, null, 6, 7, 8, 9, 10]);
  });
});
