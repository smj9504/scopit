/**
 * Values shared by the static pages (Astro) and the server functions
 * (Cloudflare Pages Functions). Keep this file free of runtime-specific code.
 */

/** Where projects can be and which areas a contractor can list. */
export const STATES = [
  { code: 'VA', name: 'Virginia' },
  { code: 'MD', name: 'Maryland' },
  { code: 'DC', name: 'District of Columbia' },
] as const;
export type StateCode = (typeof STATES)[number]['code'];
export const STATE_CODES = STATES.map((s) => s.code) as StateCode[];

export function stateName(code: string): string {
  return STATES.find((s) => s.code === code)?.name ?? code;
}

/** Property type, on projects and on homeowner messages. */
export const PROPERTY_TYPES = [
  { code: 'home', label: 'Home', long: 'House, townhouse, or condo' },
  { code: 'rental', label: 'Rental property', long: 'A home I rent out' },
  { code: 'commercial', label: 'Commercial building', long: 'Office, store, restaurant, or other business property' },
] as const;
export type PropertyTypeCode = (typeof PROPERTY_TYPES)[number]['code'];
export const PROPERTY_TYPE_CODES = PROPERTY_TYPES.map((p) => p.code) as PropertyTypeCode[];
export function propertyTypeLabel(code: string): string {
  return PROPERTY_TYPES.find((p) => p.code === code)?.label ?? code;
}

/**
 * How a finished project was paid for. A cash job shows the approximate
 * price; an insurance job shows only the deductible, because that is
 * usually all the owner paid.
 */
export const PAYMENT_TYPES = [
  { code: 'cash', label: 'Paid by the owner' },
  { code: 'insurance', label: 'Insurance claim' },
] as const;
export type PaymentTypeCode = (typeof PAYMENT_TYPES)[number]['code'];

/** What the homeowner expects, on the message form (optional). */
export const PAY_PLANS = [
  { code: 'cash', label: 'Paying myself' },
  { code: 'insurance', label: 'Insurance claim' },
  { code: 'unsure', label: 'Not sure yet' },
] as const;
export type PayPlanCode = (typeof PAY_PLANS)[number]['code'];
export function payPlanLabel(code: string): string {
  return PAY_PLANS.find((p) => p.code === code)?.label ?? code;
}

/** How the person sending a message wants to be reached. */
export const CONTACT_METHODS = [
  { code: 'email', label: 'Email', needs: 'email' },
  { code: 'call', label: 'Phone call', needs: 'phone' },
  { code: 'text', label: 'Text message', needs: 'phone' },
] as const;
export type ContactMethodCode = (typeof CONTACT_METHODS)[number]['code'];
export function contactMethodLabel(code: string): string {
  return CONTACT_METHODS.find((c) => c.code === code)?.label ?? code;
}

export const GENERAL_DISCLAIMER =
  'General information only. Scopit is not a contractor and does not do, inspect, or guarantee any work. Check licenses and get written estimates before you hire.';

/** The line under every price on a project. */
export const PRICE_NOTE =
  'Price as reported by the contractor for this job. Your price depends on your property, materials, and scope.';

/** Exact consent text the person sending a message agrees to. Stored with each message. */
export const INQUIRY_CONSENT =
  'I agree to send this information and any photos to this contractor. Scopit does not charge for this.';

/**
 * Version of the Contractor Listing Terms an applicant agrees to. Bump it
 * when src/content/legal/listing-terms.md changes in substance.
 */
export const LISTING_TERMS_VERSION = '2026-12-02';

/** Statements a contractor must tick to join. Stored by key with the listing. */
export const JOIN_AGREEMENTS = [
  { key: 'listingTerms', label: 'I have read and agree to the Contractor Listing Terms.' },
  {
    key: 'ownWork',
    label:
      'Every project I post is work my company did. I have the right to post the photos, and they show no one’s face, house number, or personal papers without permission.',
  },
  {
    key: 'honestPrices',
    label: 'Prices I post are what the job actually cost, as close as I know it, and I keep my license and insurance current.',
  },
] as const;
export type AgreementKey = (typeof JOIN_AGREEMENTS)[number]['key'];

export const LIMITS = {
  nameMax: 120,
  emailMax: 254,
  phoneMax: 40,
  cityMax: 60,
  urlMax: 200,
  descriptionMin: 40,
  descriptionMax: 900,
  messageMin: 10,
  messageMax: 2000,
  otherProblemMax: 120,
  bestTimeMax: 80,
  licenseMax: 40,
  serviceAreasMax: 20,
  tradesMax: 8,
  projectTitleMin: 6,
  projectTitleMax: 90,
  projectTextMin: 20,
  projectTextMax: 1200,
  captionMax: 140,
  /** Photos on one project. */
  projectPhotosMax: 12,
  /** Photos a homeowner can attach to one message. */
  inquiryPhotosMax: 5,
  /** Bytes, after the browser shrinks the photo. */
  photoBytesMax: 2_500_000,
  thumbBytesMax: 400_000,
  /** Longest side in pixels, applied in the browser before upload. */
  photoLongSide: 1600,
  thumbLongSide: 640,
  /** Whole dollars. */
  priceMax: 5_000_000,
} as const;

/** How long homeowner messages are kept before they are deleted (see Privacy). */
export const INQUIRY_RETENTION_DAYS = 180;

/** Sign-in links expire after this many minutes, sessions after this many days. */
export const SIGN_IN_LINK_MINUTES = 30;
export const SESSION_DAYS = 30;
export const SESSION_COOKIE = 'sr_session';
