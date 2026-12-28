/** Metadata for the /guides index page. The guides themselves are the .md files in this folder. */
export const GUIDES_INDEX = {
  path: '/guides',
  title: 'Estimating Guides for Restoration Contractors | Scopit',
  description:
    'Step-by-step guides to writing itemized insurance estimates for pack-outs, bathrooms and kitchen cabinets, written for restoration contractors.',
  h1: 'Estimating guides for restoration contractors',
  subhead:
    'How to write itemized estimates a reviewer can check line by line, for the work inside a water or fire claim.',
} as const;

const PER_PAGE = 10;

/** Path of one page of the list. Page 1 is /guides itself. */
export const guidesPagePath = (page: number) => (page === 1 ? GUIDES_INDEX.path : `${GUIDES_INDEX.path}/page/${page}`);

/** Title and description of one page, so no two pages share theirs. */
export const guidesPageMeta = (page: number) =>
  page === 1
    ? { title: GUIDES_INDEX.title, description: GUIDES_INDEX.description }
    : {
        title: GUIDES_INDEX.title.replace(' | ', `, Page ${page} | `),
        description: `Page ${page}: ${GUIDES_INDEX.description}`,
      };

/**
 * The guides on each page, in list order. Page 1 holds one more, because the
 * newest guide sits in the panel beside the hero and not in the list.
 */
export function paginateGuides<T>(guides: T[]): T[][] {
  const pages = [guides.slice(0, PER_PAGE + 1)];
  for (let i = PER_PAGE + 1; i < guides.length; i += PER_PAGE) pages.push(guides.slice(i, i + PER_PAGE));
  return pages;
}
