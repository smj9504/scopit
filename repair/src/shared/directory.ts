/**
 * What the public may see. One set of rules for the server-rendered
 * directory, the message form, and the sitemap.
 *
 * A contractor is public only when an admin approved it, it has a slug, and
 * its email address was confirmed. A project is public only when its
 * contractor is public, the contractor published it, an admin has not hidden
 * it, and it has at least one photo.
 */
import { isServiceCode, type ServiceCode } from './services';

export const PUBLIC_CONTRACTOR_WHERE = `c.status = 'approved' AND c.slug IS NOT NULL AND c.email_verified_at IS NOT NULL`;
export const PUBLIC_PROJECT_WHERE = `${PUBLIC_CONTRACTOR_WHERE} AND p.status = 'published' AND EXISTS (SELECT 1 FROM project_photos f WHERE f.project_id = p.id)`;

/** Image as stored in D1 and R2. Keys are served at /media/<key>. */
export interface PhotoRef {
  id: string;
  key: string;
  thumbKey: string;
  width: number;
  height: number;
  caption: string | null;
}

export interface ContractorRow {
  id: string;
  slug: string | null;
  status: string;
  business_name: string;
  contact_name: string;
  email: string;
  email_verified_at: string | null;
  phone: string;
  show_phone: number;
  website: string | null;
  base_city: string;
  base_state: string;
  service_areas: string;
  trades: string;
  description: string;
  license_number: string | null;
  license_state: string | null;
  license_verified_on: string | null;
  accepts_insurance: number;
  approved_on: string | null;
  created_at: string;
  updated_at: string;
  terms_version: string;
  agreements: string;
  admin_note: string | null;
}

export interface PublicContractor {
  id: string;
  slug: string;
  businessName: string;
  baseCity: string;
  baseState: string;
  serviceAreas: string[];
  trades: ServiceCode[];
  description: string;
  /** Only when the contractor chose to show it. */
  phone: string | null;
  website: string | null;
  licenseNumber: string | null;
  licenseState: string | null;
  /** Set by an admin after checking the state's license lookup. */
  licenseVerifiedOn: string | null;
  acceptsInsurance: boolean;
  listedOn: string | null;
  updatedAt: string;
}

export interface ProjectRow {
  id: string;
  contractor_id: string;
  status: string;
  title: string;
  service: string;
  city: string;
  state: string;
  property_type: string;
  payment_type: string;
  cost_low: number | null;
  cost_high: number | null;
  deductible: number | null;
  description: string;
  completed_on: string | null;
  created_at: string;
  updated_at: string;
  published_at: string | null;
  hidden_reason: string | null;
}

export interface PublicProject {
  id: string;
  title: string;
  service: ServiceCode;
  city: string;
  state: string;
  propertyType: string;
  paymentType: 'cash' | 'insurance';
  costLow: number | null;
  costHigh: number | null;
  deductible: number | null;
  description: string;
  completedOn: string | null;
  publishedAt: string | null;
  updatedAt: string;
  photos: PhotoRef[];
}

export function parseJsonArray(value: string | null | undefined): unknown[] {
  if (!value) return [];
  try {
    const parsed: unknown = JSON.parse(value);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function parseTrades(value: string | null | undefined): ServiceCode[] {
  return parseJsonArray(value).filter((x): x is ServiceCode => typeof x === 'string' && isServiceCode(x));
}

export function parseStrings(value: string | null | undefined): string[] {
  return parseJsonArray(value).filter((x): x is string => typeof x === 'string');
}

export function isPublicContractor(row: Pick<ContractorRow, 'status' | 'slug' | 'email_verified_at'>): boolean {
  return row.status === 'approved' && Boolean(row.slug) && Boolean(row.email_verified_at);
}

export function toPublicContractor(row: ContractorRow): PublicContractor | null {
  if (!isPublicContractor(row)) return null;
  return {
    id: row.id,
    slug: row.slug as string,
    businessName: row.business_name,
    baseCity: row.base_city,
    baseState: row.base_state,
    serviceAreas: parseStrings(row.service_areas),
    trades: parseTrades(row.trades),
    description: row.description,
    phone: row.show_phone ? row.phone : null,
    website: row.website,
    licenseNumber: row.license_number,
    licenseState: row.license_state,
    licenseVerifiedOn: row.license_verified_on,
    acceptsInsurance: Boolean(row.accepts_insurance),
    listedOn: row.approved_on,
    updatedAt: row.updated_at,
  };
}

export function toPublicProject(row: ProjectRow, photos: PhotoRef[]): PublicProject | null {
  if (row.status !== 'published' || photos.length === 0 || !isServiceCode(row.service)) return null;
  return {
    id: row.id,
    title: row.title,
    service: row.service,
    city: row.city,
    state: row.state,
    propertyType: row.property_type,
    paymentType: row.payment_type === 'insurance' ? 'insurance' : 'cash',
    costLow: row.cost_low,
    costHigh: row.cost_high,
    deductible: row.deductible,
    description: row.description,
    completedOn: row.completed_on,
    publishedAt: row.published_at,
    updatedAt: row.updated_at,
    photos,
  };
}

/** Public URL path of a contractor profile. */
export function contractorPath(slug: string): string {
  return `/contractors/${slug}/`;
}

/** Public URL path of a project: the id, then the title for people and search engines. */
export function projectPath(contractorSlug: string, project: { id: string; title: string }): string {
  const words = project.title
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 60)
    .replace(/-+$/g, '');
  return `/contractors/${contractorSlug}/work/${project.id}${words ? `-${words}` : ''}/`;
}

export function mediaPath(key: string): string {
  return `/media/${key}`;
}

/**
 * Profile slugs that would collide with fixed routes under /contractors/:
 * the trade list pages (/contractors/roofing/) and a few words kept for later.
 */
export const RESERVED_SLUGS = new Set<string>([
  'page',
  'search',
  'city',
  'near',
  'all',
  'new',
  'join',
  'sitemap',
  'work',
  'api',
  'admin',
  'message',
]);
