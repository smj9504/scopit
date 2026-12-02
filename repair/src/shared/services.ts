/**
 * One list of repair categories, used everywhere:
 *   - article topics (/topics/<code>/),
 *   - contractor trades and directory filters (/contractors/<code>/),
 *   - project types on a contractor's portfolio,
 *   - the "What needs work?" tiles on the message form.
 * Codes are stored in D1 and appear in URLs: never rename one.
 */

export interface Service {
  code: string;
  /** Category name: "Roofing". */
  label: string;
  /** One contractor: "Roofer". */
  pro: string;
  /** Contractors, for list titles: "Roofers". */
  pros: string;
  /** Tile label on the message form. */
  problem: string;
  /** Short examples under the tile label. */
  hint: string;
  /** schema.org LocalBusiness subtype for a contractor whose main trade this is. */
  schemaType: string;
  /** One sentence for the topic and directory pages. */
  blurb: string;
}

export const SERVICES = [
  {
    code: 'roofing',
    label: 'Roofing',
    pro: 'Roofer',
    pros: 'Roofers',
    problem: 'Roof',
    hint: 'Leaks, missing shingles, storm damage',
    schemaType: 'RoofingContractor',
    blurb: 'Roof leaks, storm and hail damage, repairs, and replacement.',
  },
  {
    code: 'siding',
    label: 'Siding',
    pro: 'Siding contractor',
    pros: 'Siding contractors',
    problem: 'Siding',
    hint: 'Cracked, loose, or missing panels',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Vinyl, fiber cement, and wood siding repair and replacement.',
  },
  {
    code: 'gutters',
    label: 'Gutters',
    pro: 'Gutter contractor',
    pros: 'Gutter contractors',
    problem: 'Gutters',
    hint: 'Overflowing, sagging, pulled away',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Gutters and downspouts that overflow, sag, or leak against the house.',
  },
  {
    code: 'water-damage',
    label: 'Water damage',
    pro: 'Water damage restoration company',
    pros: 'Water damage restoration companies',
    problem: 'Water damage',
    hint: 'Leaks, flooding, wet walls or floors',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Drying, cleanup, and rebuilding after leaks, burst pipes, and flooding.',
  },
  {
    code: 'plumbing',
    label: 'Plumbing',
    pro: 'Plumber',
    pros: 'Plumbers',
    problem: 'Plumbing',
    hint: 'Leaking pipes, clogs, water heater',
    schemaType: 'Plumber',
    blurb: 'Leaks, clogs, water heaters, fixtures, and pipe repairs.',
  },
  {
    code: 'electrical',
    label: 'Electrical',
    pro: 'Electrician',
    pros: 'Electricians',
    problem: 'Electrical',
    hint: 'Outlets, breakers, lights',
    schemaType: 'Electrician',
    blurb: 'Outlets, breakers, panels, lighting, and wiring.',
  },
  {
    code: 'hvac',
    label: 'Heating and cooling',
    pro: 'HVAC contractor',
    pros: 'HVAC contractors',
    problem: 'Heating or cooling',
    hint: 'No heat, no AC, noisy system',
    schemaType: 'HVACBusiness',
    blurb: 'Furnaces, heat pumps, air conditioning, and ductwork.',
  },
  {
    code: 'mold',
    label: 'Mold',
    pro: 'Mold remediation company',
    pros: 'Mold remediation companies',
    problem: 'Mold',
    hint: 'Spots, musty smell',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Finding and removing mold, and fixing the moisture behind it.',
  },
  {
    code: 'fire-smoke',
    label: 'Fire and smoke damage',
    pro: 'Fire damage restoration company',
    pros: 'Fire damage restoration companies',
    problem: 'Fire or smoke',
    hint: 'Soot, smoke smell, burned areas',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Cleanup and rebuilding after a fire, including soot and smoke odor.',
  },
  {
    code: 'drywall-paint',
    label: 'Drywall and painting',
    pro: 'Drywall and painting contractor',
    pros: 'Drywall and painting contractors',
    problem: 'Walls and ceilings',
    hint: 'Holes, cracks, stains, paint',
    schemaType: 'HousePainter',
    blurb: 'Drywall patches, ceiling stains, cracks, and interior and exterior paint.',
  },
  {
    code: 'flooring',
    label: 'Flooring',
    pro: 'Flooring contractor',
    pros: 'Flooring contractors',
    problem: 'Floors',
    hint: 'Buckled, cracked, or worn',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Hardwood, laminate, vinyl, tile, and carpet repair and replacement.',
  },
  {
    code: 'windows-doors',
    label: 'Windows and doors',
    pro: 'Window and door contractor',
    pros: 'Window and door contractors',
    problem: 'Windows or doors',
    hint: 'Drafty, broken, sticking',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Broken glass, drafts, rot, and window and door replacement.',
  },
  {
    code: 'kitchen-bath',
    label: 'Kitchen and bath',
    pro: 'Kitchen and bath remodeler',
    pros: 'Kitchen and bath remodelers',
    problem: 'Kitchen or bathroom',
    hint: 'Cabinets, counters, tub, shower, tile',
    schemaType: 'GeneralContractor',
    blurb: 'Cabinets, countertops, tubs, showers, tile, and full remodels.',
  },
  {
    code: 'deck-fence',
    label: 'Decks and fences',
    pro: 'Deck and fence contractor',
    pros: 'Deck and fence contractors',
    problem: 'Deck or fence',
    hint: 'Rotten boards, loose rails, leaning posts',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Deck and fence repair, rebuilding, and storm damage.',
  },
  {
    code: 'handyman',
    label: 'Handyman',
    pro: 'Handyman',
    pros: 'Handymen',
    problem: 'Small repairs',
    hint: 'Odd jobs, fixtures, minor fixes',
    schemaType: 'HomeAndConstructionBusiness',
    blurb: 'Small repairs and odd jobs around the house or building.',
  },
  {
    code: 'general',
    label: 'General contracting',
    pro: 'General contractor',
    pros: 'General contractors',
    problem: 'Bigger project',
    hint: 'Renovation or several trades',
    schemaType: 'GeneralContractor',
    blurb: 'Larger repairs and renovations that need several trades.',
  },
] as const satisfies readonly Service[];

export type ServiceCode = (typeof SERVICES)[number]['code'];
export const SERVICE_CODES = SERVICES.map((s) => s.code) as ServiceCode[];

export function isServiceCode(value: string): value is ServiceCode {
  return (SERVICE_CODES as string[]).includes(value);
}

export function getService(code: string): Service | undefined {
  return (SERVICES as readonly Service[]).find((s) => s.code === code);
}

export function serviceLabel(code: string): string {
  return getService(code)?.label ?? code;
}

/** Article topics: every service, plus two that are not trades. */
export const EXTRA_TOPICS = [
  {
    code: 'insurance-claims',
    label: 'Insurance claims',
    blurb: 'How home and building insurance claims work alongside repairs.',
  },
  {
    code: 'maintenance',
    label: 'Maintenance',
    blurb: 'Seasonal checks that prevent the expensive repairs.',
  },
] as const;

export const TOPICS = [
  ...SERVICES.map((s) => ({ code: s.code as string, label: s.label as string, blurb: s.blurb as string })),
  ...EXTRA_TOPICS.map((t) => ({ code: t.code as string, label: t.label as string, blurb: t.blurb as string })),
];
export const TOPIC_CODES = TOPICS.map((t) => t.code) as [string, ...string[]];

export function topicLabel(code: string): string {
  return TOPICS.find((t) => t.code === code)?.label ?? code;
}
