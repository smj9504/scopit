/**
 * Typed content collections.
 *   articles — repair guides for owners (src/content/articles/*.md), one per
 *              day. An article goes live on its `date` (US Eastern): the
 *              nightly rebuild publishes it (docs/WRITING.md).
 *   legal    — Privacy, Terms, Contractor Listing Terms (src/content/legal/*.md)
 * Contractors and projects are not content: they live in D1 and are
 * rendered by Functions (src/server/directory-pages.ts).
 */
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { TOPIC_CODES } from './shared/services';

const source = z.object({
  title: z.string(),
  publisher: z.string(),
  url: z.url({ protocol: /^https$/ }),
});

const faq = z.object({ question: z.string(), answer: z.string() });
const photo = z.object({ src: z.string(), alt: z.string().min(10) });

const articles = defineCollection({
  // Files starting with "_" (like _template.md) are never built.
  loader: glob({ pattern: '[!_]*.md', base: './src/content/articles' }),
  schema: z.object({
    title: z.string().max(80),
    /** Meta description: 50–160 characters. */
    description: z.string().min(50).max(160),
    /** The answer in one to three sentences, shown at the top. */
    summary: z.string().min(40),
    /** One topic: a repair category from src/shared/services.ts, or insurance-claims / maintenance. */
    category: z.enum(TOPIC_CODES),
    /** Publish date. The article is built only on or after this day (US Eastern). */
    date: z.coerce.date(),
    /** Last reviewed. */
    updated: z.coerce.date(),
    /** Only "published" articles are ever built, listed, or linked. */
    status: z.enum(['draft', 'published']),
    tags: z.array(z.string()).default([]),
    sources: z.array(source).min(1),
    /** Only real questions answered in the article. Emits FAQPage schema. */
    faq: z.array(faq).default([]),
    /** File names (without .md) of related articles. */
    related: z.array(z.string()).default([]),
    /** A real photo, with a description of what it shows. No stock or generated photos. */
    photo: photo.optional(),
    /**
     * Damage that home insurance often pays for. Adds a box under the contractor
     * box that sends the reader to Scopit Claims' public adjuster directory,
     * filtered to this type of loss (the codes are Scopit Claims' loss types).
     */
    claimLoss: z.enum(['water', 'wind-hail', 'fire']).optional(),
    /**
     * Opening sentence of that box, when the default for the loss type doesn't
     * fit the guide (an ice dam is a water loss, but not a burst pipe). One
     * sentence a listed source backs up. Ignored without claimLoss.
     */
    claimLead: z.string().min(20).max(160).optional(),
  }),
});

const legal = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/legal' }),
  schema: z.object({
    title: z.string(),
    description: z.string().min(50).max(160),
    lastUpdated: z.coerce.date(),
    /** "pending" keeps the page out of search results until a lawyer has read it. Nothing is shown on the page. */
    attorneyReview: z.enum(['pending', 'done']),
  }),
});

export const collections = { articles, legal };
