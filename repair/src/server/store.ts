/**
 * D1 queries. All SQL uses bound parameters.
 */
import type { D1Like } from './d1';
import type { InquiryInput, JoinInput, ProfileInput, ProjectInput } from './validate';
import { INQUIRY_CONSENT, INQUIRY_RETENTION_DAYS, LISTING_TERMS_VERSION } from '../shared/constants';
import {
  PUBLIC_CONTRACTOR_WHERE,
  PUBLIC_PROJECT_WHERE,
  toPublicContractor,
  toPublicProject,
  type ContractorRow,
  type PhotoRef,
  type ProjectRow,
  type PublicContractor,
  type PublicProject,
} from '../shared/directory';

/* ---------------- Contractors ---------------- */

export async function getContractorByEmail(db: D1Like, email: string): Promise<ContractorRow | null> {
  return db.prepare('SELECT * FROM contractors WHERE email = ?').bind(email).first<ContractorRow>();
}

export async function getContractor(db: D1Like, id: string): Promise<ContractorRow | null> {
  return db.prepare('SELECT * FROM contractors WHERE id = ?').bind(id).first<ContractorRow>();
}

export async function insertContractor(db: D1Like, input: JoinInput, opts: { id: string; now: Date; ipHash: string }): Promise<void> {
  const nowIso = opts.now.toISOString();
  await db
    .prepare(
      `INSERT INTO contractors (id, status, business_name, contact_name, email, phone, show_phone, website, base_city, base_state,
         service_areas, trades, description, license_number, license_state, accepts_insurance, terms_version, agreements,
         agreed_at, created_at, updated_at, ip_hash)
       VALUES (?, 'pending', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    )
    .bind(
      opts.id,
      input.businessName,
      input.contactName,
      input.email,
      input.phone,
      input.showPhone ? 1 : 0,
      input.website,
      input.baseCity,
      input.baseState,
      JSON.stringify(input.serviceAreas),
      JSON.stringify(input.trades),
      input.description,
      input.licenseNumber,
      input.licenseState,
      input.acceptsInsurance ? 1 : 0,
      LISTING_TERMS_VERSION,
      JSON.stringify(input.agreements),
      nowIso,
      nowIso,
      nowIso,
      opts.ipHash,
    )
    .run();
}

/** A changed license number or state clears the admin's "license checked" date. */
export async function updateContractorProfile(db: D1Like, id: string, p: ProfileInput, now: Date): Promise<void> {
  await db
    .prepare(
      `UPDATE contractors SET business_name = ?1, contact_name = ?2, phone = ?3, show_phone = ?4, website = ?5,
         base_city = ?6, base_state = ?7, service_areas = ?8, trades = ?9, description = ?10,
         license_verified_on = CASE WHEN IFNULL(license_number, '') = IFNULL(?11, '') AND IFNULL(license_state, '') = IFNULL(?12, '')
                                    THEN license_verified_on ELSE NULL END,
         license_number = ?11, license_state = ?12, accepts_insurance = ?13, updated_at = ?14
       WHERE id = ?15`,
    )
    .bind(
      p.businessName,
      p.contactName,
      p.phone,
      p.showPhone ? 1 : 0,
      p.website,
      p.baseCity,
      p.baseState,
      JSON.stringify(p.serviceAreas),
      JSON.stringify(p.trades),
      p.description,
      p.licenseNumber,
      p.licenseState,
      p.acceptsInsurance ? 1 : 0,
      now.toISOString(),
      id,
    )
    .run();
}

export async function markEmailVerified(db: D1Like, id: string, now: Date): Promise<void> {
  await db
    .prepare('UPDATE contractors SET email_verified_at = COALESCE(email_verified_at, ?) WHERE id = ?')
    .bind(now.toISOString(), id)
    .run();
}

/** Contractors on one page of the public directory, with their newest photo and project count. */
export interface DirectoryEntry {
  contractor: PublicContractor;
  projectCount: number;
  latestProjectAt: string | null;
  cover: { key: string; width: number; height: number } | null;
}

export async function listPublicContractors(db: D1Like): Promise<DirectoryEntry[]> {
  const { results } = await db
    .prepare(
      `SELECT c.*,
              (SELECT COUNT(*) FROM projects p WHERE p.contractor_id = c.id AND p.status = 'published'
                  AND EXISTS (SELECT 1 FROM project_photos f WHERE f.project_id = p.id)) AS project_count,
              (SELECT MAX(p.published_at) FROM projects p WHERE p.contractor_id = c.id AND p.status = 'published'
                  AND EXISTS (SELECT 1 FROM project_photos f WHERE f.project_id = p.id)) AS latest_project_at,
              (SELECT json_object('key', f.thumb_key, 'width', f.width, 'height', f.height)
                 FROM projects p JOIN project_photos f ON f.project_id = p.id
                WHERE p.contractor_id = c.id AND p.status = 'published'
                ORDER BY p.published_at DESC, f.position ASC LIMIT 1) AS cover_json
         FROM contractors c
        WHERE ${PUBLIC_CONTRACTOR_WHERE}`,
    )
    .all<ContractorRow & { project_count: number; latest_project_at: string | null; cover_json: string | null }>();
  const out: DirectoryEntry[] = [];
  for (const row of results) {
    const contractor = toPublicContractor(row);
    if (!contractor) continue;
    let cover: DirectoryEntry['cover'] = null;
    try {
      cover = row.cover_json ? (JSON.parse(row.cover_json) as DirectoryEntry['cover']) : null;
    } catch {
      cover = null;
    }
    out.push({ contractor, projectCount: row.project_count, latestProjectAt: row.latest_project_at, cover });
  }
  // Most recent work first, then by name: no paid placement.
  return out.sort(
    (a, b) =>
      (b.latestProjectAt ?? '').localeCompare(a.latestProjectAt ?? '') ||
      a.contractor.businessName.localeCompare(b.contractor.businessName, 'en', { sensitivity: 'base' }),
  );
}

export async function getPublicContractorBySlug(db: D1Like, slug: string): Promise<{ contractor: PublicContractor; email: string } | null> {
  const row = await db
    .prepare(`SELECT c.* FROM contractors c WHERE c.slug = ? AND ${PUBLIC_CONTRACTOR_WHERE}`)
    .bind(slug)
    .first<ContractorRow>();
  if (!row) return null;
  const contractor = toPublicContractor(row);
  return contractor ? { contractor, email: row.email } : null;
}

/* ---------------- Photos ---------------- */

interface PhotoRow {
  id: string;
  project_id: string;
  key: string;
  thumb_key: string;
  width: number;
  height: number;
  caption: string | null;
  position: number;
}

function toPhotoRef(r: PhotoRow): PhotoRef {
  return { id: r.id, key: r.key, thumbKey: r.thumb_key, width: r.width, height: r.height, caption: r.caption };
}

async function photosFor(db: D1Like, projectIds: string[]): Promise<Map<string, PhotoRef[]>> {
  const map = new Map<string, PhotoRef[]>();
  if (projectIds.length === 0) return map;
  const { results } = await db
    .prepare(
      `SELECT * FROM project_photos WHERE project_id IN (SELECT value FROM json_each(?)) ORDER BY project_id, position, created_at`,
    )
    .bind(JSON.stringify(projectIds))
    .all<PhotoRow>();
  for (const r of results) {
    const list = map.get(r.project_id) ?? [];
    list.push(toPhotoRef(r));
    map.set(r.project_id, list);
  }
  return map;
}

export async function countPhotos(db: D1Like, projectId: string): Promise<number> {
  const row = await db.prepare('SELECT COUNT(*) AS n FROM project_photos WHERE project_id = ?').bind(projectId).first<{ n: number }>();
  return row?.n ?? 0;
}

export async function addPhoto(
  db: D1Like,
  projectId: string,
  photo: { id: string; key: string; thumbKey: string; width: number; height: number; caption: string | null },
  now: Date,
): Promise<void> {
  await db
    .prepare(
      `INSERT INTO project_photos (id, project_id, key, thumb_key, width, height, caption, position, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, (SELECT IFNULL(MAX(position), -1) + 1 FROM project_photos WHERE project_id = ?), ?)`,
    )
    .bind(photo.id, projectId, photo.key, photo.thumbKey, photo.width, photo.height, photo.caption, projectId, now.toISOString())
    .run();
}

/** Deletes one photo row and returns its R2 keys, or null if it is not on this project. */
export async function deletePhoto(db: D1Like, projectId: string, photoId: string): Promise<string[] | null> {
  const row = await db
    .prepare('SELECT key, thumb_key FROM project_photos WHERE id = ? AND project_id = ?')
    .bind(photoId, projectId)
    .first<{ key: string; thumb_key: string }>();
  if (!row) return null;
  await db.prepare('DELETE FROM project_photos WHERE id = ? AND project_id = ?').bind(photoId, projectId).run();
  return [row.key, row.thumb_key];
}

/** Sets the photo order from a list of ids; ids not on the project are ignored. */
export async function reorderPhotos(db: D1Like, projectId: string, ids: string[], captions: Record<string, string | null>): Promise<void> {
  const statements = ids.map((id, i) =>
    db
      .prepare('UPDATE project_photos SET position = ?, caption = ? WHERE id = ? AND project_id = ?')
      .bind(i, captions[id] ?? null, id, projectId),
  );
  if (statements.length) await db.batch(statements);
}

/* ---------------- Projects ---------------- */

export async function createProject(db: D1Like, contractorId: string, input: ProjectInput, opts: { id: string; now: Date }): Promise<void> {
  const nowIso = opts.now.toISOString();
  await db
    .prepare(
      `INSERT INTO projects (id, contractor_id, status, title, service, city, state, property_type, payment_type,
         cost_low, cost_high, deductible, description, completed_on, created_at, updated_at)
       VALUES (?, ?, 'draft', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    )
    .bind(
      opts.id,
      contractorId,
      input.title,
      input.service,
      input.city,
      input.state,
      input.propertyType,
      input.paymentType,
      input.costLow,
      input.costHigh,
      input.deductible,
      input.description,
      input.completedOn,
      nowIso,
      nowIso,
    )
    .run();
}

export async function updateProject(db: D1Like, contractorId: string, projectId: string, input: ProjectInput, now: Date): Promise<boolean> {
  const res = await db
    .prepare(
      `UPDATE projects SET title = ?, service = ?, city = ?, state = ?, property_type = ?, payment_type = ?,
         cost_low = ?, cost_high = ?, deductible = ?, description = ?, completed_on = ?, updated_at = ?
       WHERE id = ? AND contractor_id = ?`,
    )
    .bind(
      input.title,
      input.service,
      input.city,
      input.state,
      input.propertyType,
      input.paymentType,
      input.costLow,
      input.costHigh,
      input.deductible,
      input.description,
      input.completedOn,
      now.toISOString(),
      projectId,
      contractorId,
    )
    .run();
  return (res.meta.changes ?? 0) > 0;
}

/** Contractor publishes or unpublishes. A project an admin hid stays hidden. */
export async function setProjectPublished(db: D1Like, contractorId: string, projectId: string, published: boolean, now: Date): Promise<void> {
  await db
    .prepare(
      `UPDATE projects SET status = ?, updated_at = ?, published_at = CASE WHEN ? = 'published' THEN COALESCE(published_at, ?) ELSE published_at END
        WHERE id = ? AND contractor_id = ? AND status != 'hidden'`,
    )
    .bind(published ? 'published' : 'draft', now.toISOString(), published ? 'published' : 'draft', now.toISOString(), projectId, contractorId)
    .run();
}

export async function getOwnProjectRow(db: D1Like, contractorId: string, projectId: string): Promise<ProjectRow | null> {
  return db.prepare('SELECT * FROM projects WHERE id = ? AND contractor_id = ?').bind(projectId, contractorId).first<ProjectRow>();
}

export async function getOwnProject(db: D1Like, contractorId: string, projectId: string): Promise<(ProjectRow & { photos: PhotoRef[] }) | null> {
  const row = await getOwnProjectRow(db, contractorId, projectId);
  if (!row) return null;
  const photos = (await photosFor(db, [row.id])).get(row.id) ?? [];
  return { ...row, photos };
}

export async function listOwnProjects(db: D1Like, contractorId: string): Promise<(ProjectRow & { photos: PhotoRef[] })[]> {
  const { results } = await db
    .prepare('SELECT * FROM projects WHERE contractor_id = ? ORDER BY COALESCE(published_at, created_at) DESC')
    .bind(contractorId)
    .all<ProjectRow>();
  const photos = await photosFor(
    db,
    results.map((r) => r.id),
  );
  return results.map((r) => ({ ...r, photos: photos.get(r.id) ?? [] }));
}

/** Deletes a project and returns every R2 key it used. */
export async function deleteOwnProject(db: D1Like, contractorId: string, projectId: string): Promise<string[] | null> {
  const row = await getOwnProjectRow(db, contractorId, projectId);
  if (!row) return null;
  const { results } = await db
    .prepare('SELECT key, thumb_key FROM project_photos WHERE project_id = ?')
    .bind(projectId)
    .all<{ key: string; thumb_key: string }>();
  await db.batch([
    db.prepare('DELETE FROM project_photos WHERE project_id = ?').bind(projectId),
    db.prepare('DELETE FROM projects WHERE id = ? AND contractor_id = ?').bind(projectId, contractorId),
  ]);
  return results.flatMap((r) => [r.key, r.thumb_key]);
}

/* ---------------- Public projects ---------------- */

export interface PublicProjectWithOwner extends PublicProject {
  contractorSlug: string;
  businessName: string;
}

export async function listPublicProjectsFor(db: D1Like, contractorId: string): Promise<PublicProject[]> {
  const { results } = await db
    .prepare(
      `SELECT p.* FROM projects p JOIN contractors c ON c.id = p.contractor_id
        WHERE p.contractor_id = ? AND ${PUBLIC_PROJECT_WHERE}
        ORDER BY p.published_at DESC`,
    )
    .bind(contractorId)
    .all<ProjectRow>();
  const photos = await photosFor(
    db,
    results.map((r) => r.id),
  );
  return results.map((r) => toPublicProject(r, photos.get(r.id) ?? [])).filter((p): p is PublicProject => p !== null);
}

export async function getPublicProject(db: D1Like, contractorId: string, projectId: string): Promise<PublicProject | null> {
  const row = await db
    .prepare(`SELECT p.* FROM projects p JOIN contractors c ON c.id = p.contractor_id WHERE p.id = ? AND p.contractor_id = ? AND ${PUBLIC_PROJECT_WHERE}`)
    .bind(projectId, contractorId)
    .first<ProjectRow>();
  if (!row) return null;
  return toPublicProject(row, (await photosFor(db, [row.id])).get(row.id) ?? []);
}

/** Recent public projects across all contractors, newest first. */
export async function listRecentPublicProjects(
  db: D1Like,
  opts: { service?: string | null; limit: number; offset?: number },
): Promise<{ projects: PublicProjectWithOwner[]; total: number }> {
  const filter = opts.service ? 'AND p.service = ?' : '';
  const params = opts.service ? [opts.service] : [];
  const totalRow = await db
    .prepare(`SELECT COUNT(*) AS n FROM projects p JOIN contractors c ON c.id = p.contractor_id WHERE ${PUBLIC_PROJECT_WHERE} ${filter}`)
    .bind(...params)
    .first<{ n: number }>();
  const { results } = await db
    .prepare(
      `SELECT p.*, c.slug AS contractor_slug, c.business_name AS business_name
         FROM projects p JOIN contractors c ON c.id = p.contractor_id
        WHERE ${PUBLIC_PROJECT_WHERE} ${filter}
        ORDER BY p.published_at DESC LIMIT ? OFFSET ?`,
    )
    .bind(...params, opts.limit, opts.offset ?? 0)
    .all<ProjectRow & { contractor_slug: string; business_name: string }>();
  const photos = await photosFor(
    db,
    results.map((r) => r.id),
  );
  const projects: PublicProjectWithOwner[] = [];
  for (const r of results) {
    const p = toPublicProject(r, photos.get(r.id) ?? []);
    if (p) projects.push({ ...p, contractorSlug: r.contractor_slug, businessName: r.business_name });
  }
  return { projects, total: totalRow?.n ?? 0 };
}

/** Public project count and newest update per kind of work. */
export async function publicProjectsByService(db: D1Like): Promise<Map<string, { count: number; updated: string }>> {
  const { results } = await db
    .prepare(
      `SELECT p.service AS service, COUNT(*) AS n, MAX(p.updated_at) AS updated
         FROM projects p JOIN contractors c ON c.id = p.contractor_id
        WHERE ${PUBLIC_PROJECT_WHERE} GROUP BY p.service`,
    )
    .all<{ service: string; n: number; updated: string }>();
  return new Map(results.map((r) => [r.service, { count: r.n, updated: r.updated }]));
}

/** Everything the sitemap needs, in two small queries. */
export async function sitemapEntries(db: D1Like): Promise<{
  contractors: { slug: string; updated: string; trades: string }[];
  projects: { id: string; title: string; slug: string; updated: string }[];
}> {
  const contractors = await db
    .prepare(
      `SELECT c.slug AS slug, c.trades AS trades,
              MAX(c.updated_at, IFNULL((SELECT MAX(p.updated_at) FROM projects p WHERE p.contractor_id = c.id AND p.status = 'published'), '')) AS updated
         FROM contractors c WHERE ${PUBLIC_CONTRACTOR_WHERE}`,
    )
    .all<{ slug: string; updated: string; trades: string }>();
  const projects = await db
    .prepare(
      `SELECT p.id AS id, p.title AS title, c.slug AS slug, p.updated_at AS updated
         FROM projects p JOIN contractors c ON c.id = p.contractor_id WHERE ${PUBLIC_PROJECT_WHERE}`,
    )
    .all<{ id: string; title: string; slug: string; updated: string }>();
  return { contractors: contractors.results, projects: projects.results };
}

/* ---------------- Inquiries ---------------- */

export async function insertInquiry(
  db: D1Like,
  input: InquiryInput,
  contractor: { id: string; businessName: string },
  opts: { id: string; now: Date; ipHash: string; photoCount: number },
): Promise<void> {
  const nowIso = opts.now.toISOString();
  await db
    .prepare(
      `INSERT INTO inquiries (id, created_at, contractor_id, business_name, name, email, phone, preferred_contact, best_time,
         location, property_type, pay_plan, problems, problem_other, message, photo_count, consent_text, consent_at, ip_hash)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    )
    .bind(
      opts.id,
      nowIso,
      contractor.id,
      contractor.businessName,
      input.name,
      input.email,
      input.phone,
      input.preferredContact,
      input.bestTime,
      input.location,
      input.propertyType,
      input.payPlan,
      JSON.stringify(input.problems),
      input.problemOther,
      input.message,
      opts.photoCount,
      INQUIRY_CONSENT,
      nowIso,
      opts.ipHash,
    )
    .run();
}

export async function setInquiryStatus(db: D1Like, id: string, status: 'sent' | 'failed', providerId: string | null): Promise<void> {
  await db.prepare('UPDATE inquiries SET delivery_status = ?, provider_message_id = ? WHERE id = ?').bind(status, providerId, id).run();
}

/** Deletes messages past the retention period. Runs on each new message. */
export async function purgeOldInquiries(db: D1Like, now: Date = new Date()): Promise<void> {
  const cutoff = new Date(now.getTime() - INQUIRY_RETENTION_DAYS * 24 * 60 * 60_000).toISOString();
  await db.prepare('DELETE FROM inquiries WHERE created_at < ?').bind(cutoff).run();
}

export async function countRecentInquiries(db: D1Like, contractorId: string, since: Date): Promise<number> {
  const row = await db
    .prepare('SELECT COUNT(*) AS n FROM inquiries WHERE contractor_id = ? AND created_at >= ?')
    .bind(contractorId, since.toISOString())
    .first<{ n: number }>();
  return row?.n ?? 0;
}
