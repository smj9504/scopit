/** Drawings a guide can show (`figure:` in its front matter). GuideFigure.astro renders them. */
export const FIGURES = ['photo-map', 'deductible-math', 'repair-timeline', 'who-works-for-whom'] as const;

export type FigureName = (typeof FIGURES)[number];
