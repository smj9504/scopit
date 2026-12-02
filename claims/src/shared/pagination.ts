/**
 * Page numbers to show around the current one: all of them when there are
 * seven or fewer, otherwise the first, the last, the current one and its
 * neighbours, with null where pages are skipped. A gap of one page shows that
 * page instead of an ellipsis.
 */
export function pageNumbers(current: number, last: number): (number | null)[] {
  if (last <= 7) return Array.from({ length: last }, (_, i) => i + 1);
  const keep = [...new Set([1, current - 1, current, current + 1, last])]
    .filter((n) => n >= 1 && n <= last)
    .sort((a, b) => a - b);
  const out: (number | null)[] = [];
  let prev: number | null = null;
  for (const n of keep) {
    if (prev !== null && n - prev === 2) out.push(prev + 1);
    else if (prev !== null && n - prev > 2) out.push(null);
    out.push(n);
    prev = n;
  }
  return out;
}
