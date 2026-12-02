/**
 * The whole path, on real SQL (node:sqlite with the real migrations), a fake
 * R2 bucket, and fake Turnstile and Resend:
 * join → confirm email → add a project with photos → admin approves →
 * public pages → a homeowner sends a message with photos.
 */
import { beforeEach, describe, expect, it } from 'vitest';
import { handleInquiry, handleJoin, handleSignIn } from '../src/server/handlers';
import { handleAccount } from '../src/server/account';
import { handleAdmin } from '../src/server/admin';
import { handleContractors, handleDirectorySitemap, handleWork } from '../src/server/directory-pages';
import { handleMedia } from '../src/server/media';
import type { Env } from '../src/server/env';
import { createTestDb } from './helpers/d1-shim';
import { createFakeFetch, createFakeR2, jpegFile } from './helpers/fakes';

const ORIGIN = 'https://repair.scopit.work';
const NOW = new Date('2026-12-02T15:00:00Z');

let db: ReturnType<typeof createTestDb>;
let r2: ReturnType<typeof createFakeR2>;
let env: Env;
let fake: ReturnType<typeof createFakeFetch>;
let ids = 0;
const deps = () => ({ now: NOW, fetch: fake.fetch, newId: () => `id-${++ids}` });

const json = (path: string, body: unknown, method = 'POST', headers: Record<string, string> = {}) =>
  new Request(`${ORIGIN}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json', Origin: ORIGIN, 'CF-Connecting-IP': '203.0.113.7', ...headers },
    body: JSON.stringify(body),
  });
const multipart = (path: string, form: FormData, headers: Record<string, string> = {}) =>
  new Request(`${ORIGIN}${path}`, { method: 'POST', headers: { Origin: ORIGIN, 'CF-Connecting-IP': '203.0.113.7', ...headers }, body: form });
const get = (path: string, headers: Record<string, string> = {}) => new Request(`${ORIGIN}${path}`, { headers });
const admin = (path: string, form: Record<string, string> = {}) =>
  new Request(`${ORIGIN}${path}`, {
    method: 'POST',
    headers: {
      Authorization: `Basic ${btoa('admin:pw')}`,
      Origin: ORIGIN,
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams(form).toString(),
  });

beforeEach(() => {
  db = createTestDb();
  r2 = createFakeR2();
  fake = createFakeFetch();
  ids = 0;
  env = {
    DB: db,
    MEDIA: r2,
    REPAIR_ENV: 'production',
    REPAIR_SITE: ORIGIN,
    TURNSTILE_SECRET_KEY: 'secret',
    RESEND_API_KEY: 're_test',
    EMAIL_FROM: 'Scopit Repair <repair@scopit.work>',
    ADMIN_NOTIFY_EMAIL: 'admin@example.com',
    ADMIN_USER: 'admin',
    ADMIN_PASSWORD: 'pw',
    IP_HASH_SALT: 'salt',
  };
});

const application = {
  businessName: 'Acme Roofing & Gutters',
  contactName: 'Pat Lee',
  email: 'pat@acme.example',
  phone: '703-555-0100',
  showPhone: 'yes',
  baseCity: 'Fairfax',
  baseState: 'VA',
  serviceAreas: 'Fairfax, VA\nArlington, VA\nWashington, DC',
  trades: ['roofing', 'gutters'],
  description: 'Family-owned roofer in Fairfax since 2004. <script>alert(1)</script> Repairs and replacements.',
  licenseState: 'VA',
  licenseNumber: '2705-123456',
  acceptsInsurance: 'yes',
  agree_listingTerms: 'yes',
  agree_ownWork: 'yes',
  agree_honestPrices: 'yes',
  'cf-turnstile-response': 'token',
};

async function joinAndSignIn(): Promise<{ cookie: string; contractorId: string }> {
  const res = await handleJoin(json('/api/join', application), env, deps());
  expect(res.status).toBe(200);
  const link = fake.emails().find((m) => m.to[0] === 'pat@acme.example')!.text.match(/https:\/\/\S+\/account\/verify\/\?token=(\S+)/)!;
  const token = decodeURIComponent(link[1]!);
  const verified = await handleAccount(json('/api/account/verify', { token }), env, deps());
  expect(verified.status).toBe(200);
  const cookie = verified.headers.get('Set-Cookie')!.split(';')[0]!;
  return { cookie, contractorId: 'id-1' };
}

async function addProject(cookie: string, overrides: Record<string, unknown> = {}, photos = 2): Promise<string> {
  const created = await handleAccount(
    json('/api/account/projects', {
      title: 'Roof replacement after hail',
      service: 'roofing',
      city: 'Arlington',
      state: 'VA',
      propertyType: 'home',
      paymentType: 'cash',
      costLow: '$14,000',
      description: 'Tore off two layers and replaced the whole roof with architectural shingles.',
      completedOn: '2026-10',
      ...overrides,
    }, 'POST', { Cookie: cookie }),
    env,
    deps(),
  );
  expect(created.status).toBe(201);
  const id = ((await created.json()) as { project: { id: string } }).project.id;
  for (let i = 0; i < photos; i++) {
    const form = new FormData();
    form.append('photo', jpegFile('p.jpg', 40_000));
    form.append('thumb', jpegFile('t.jpg', 8_000));
    form.append('width', '1600');
    form.append('height', '1200');
    form.append('caption', i === 0 ? 'Finished roof' : '');
    const up = await handleAccount(multipart(`/api/account/projects/${id}/photos`, form, { Cookie: cookie }), env, deps());
    expect(up.status).toBe(201);
  }
  return id;
}

describe('a contractor joins and posts work', () => {
  it('runs from application to a public project page', async () => {
    const { cookie, contractorId } = await joinAndSignIn();
    const emails = fake.emails();
    expect(emails.map((m) => m.to[0])).toEqual(['pat@acme.example', 'admin@example.com']);
    expect(emails[1]!.text).toContain(`/admin/contractors/${contractorId}`);

    // The link works once.
    const token = emails[0]!.text.match(/token=(\S+)/)![1]!;
    expect((await handleAccount(json('/api/account/verify', { token: decodeURIComponent(token) }), env, deps())).status).toBe(400);

    const me = (await (await handleAccount(get('/api/account/me', { Cookie: cookie }), env, deps())).json()) as {
      profile: { status: string; live: boolean };
    };
    expect(me.profile).toMatchObject({ status: 'pending', live: false });

    // A project needs a photo before it can be published.
    const empty = await addProject(cookie, {}, 0);
    expect((await handleAccount(json(`/api/account/projects/${empty}/publish`, { publish: true }, 'POST', { Cookie: cookie }), env, deps())).status).toBe(422);

    const projectId = await addProject(cookie);
    expect(r2.objects.size).toBe(4);
    const published = await handleAccount(json(`/api/account/projects/${projectId}/publish`, { publish: true }, 'POST', { Cookie: cookie }), env, deps());
    expect(published.status).toBe(200);

    // Not public until an admin approves the listing.
    expect(await (await handleContractors(get('/contractors/'), env)).text()).not.toContain('Acme Roofing');
    expect(await (await handleWork(get('/work/'), env)).text()).toContain('No jobs posted yet');

    const approved = await handleAdmin(admin(`/admin/contractors/${contractorId}/approve`, { slug: 'acme-roofing' }), env, deps());
    expect(approved.status).toBe(303);
    expect(fake.emails().at(-1)!.subject).toMatch(/listing is live/);

    const list = await (await handleContractors(get('/contractors/'), env)).text();
    expect(list).toContain('Acme Roofing &amp; Gutters');
    expect(list).toContain('href="/message/?to=acme-roofing"');
    expect(await (await handleContractors(get('/contractors/roofing/'), env)).text()).toContain('Acme Roofing');
    const notListed = await handleContractors(get('/contractors/plumbing/'), env);
    expect(await notListed.text()).toContain('noindex');

    const profile = await handleContractors(get('/contractors/acme-roofing/'), env);
    const profileHtml = await profile.text();
    expect(profile.status).toBe(200);
    expect(profileHtml).toContain('About $14,000');
    expect(profileHtml).toContain('(703) 555-0100');
    expect(profileHtml).toContain('VA license 2705-123456');
    expect(profileHtml).toContain('As entered by the contractor.');
    expect(profileHtml).not.toContain('<script>alert(1)</script>');
    expect(profileHtml).toContain('&lt;script&gt;alert(1)&lt;/script&gt;');
    expect(profileHtml).toContain('"@type":"RoofingContractor"');

    const canonical = `/contractors/acme-roofing/work/${projectId}-roof-replacement-after-hail/`;
    const project = await handleContractors(get(canonical), env);
    const projectHtml = await project.text();
    expect(project.status).toBe(200);
    expect(projectHtml).toContain('About $14,000');
    expect(projectHtml).toContain(`<meta property="og:image" content="${ORIGIN}/media/projects/${projectId}/`);
    expect(projectHtml).toContain(`/message/?to=acme-roofing&amp;ref=${projectId}`);
    const moved = await handleContractors(get(`/contractors/acme-roofing/work/${projectId}-old-title/`), env);
    expect(moved.status).toBe(301);
    expect(moved.headers.get('Location')).toBe(canonical);

    const work = await (await handleWork(get('/work/roofing/'), env)).text();
    expect(work).toContain('Roof replacement after hail');

    const sitemap = await (await handleDirectorySitemap(get('/sitemap-directory.xml'), env)).text();
    expect(sitemap).toContain(`${ORIGIN}/contractors/acme-roofing/</loc>`);
    expect(sitemap).toContain(`${ORIGIN}${canonical}</loc>`);
    expect(sitemap).toContain(`${ORIGIN}/contractors/roofing/</loc>`);
    expect(sitemap).toContain(`${ORIGIN}/work/roofing/</loc>`);
    expect(sitemap).not.toContain(empty);

    // Photos are served from R2.
    const key = [...r2.objects.keys()].find((k) => k.startsWith(`projects/${projectId}/`) && !k.includes('thumb'))!;
    const photo = await handleMedia(get(`/media/${key}`), env);
    expect(photo.status).toBe(200);
    expect(photo.headers.get('Cache-Control')).toContain('immutable');
    expect((await handleMedia(get('/media/../secrets.txt'), env)).status).toBe(404);

    // An admin can hide a project; it disappears at once.
    expect((await handleAdmin(admin(`/admin/projects/${projectId}/hide`, { reason: 'test' }), env, deps())).status).toBe(303);
    expect((await handleContractors(get(canonical), env)).status).toBe(404);
    const reopen = await handleAccount(json(`/api/account/projects/${projectId}/publish`, { publish: true }, 'POST', { Cookie: cookie }), env, deps());
    expect(reopen.status).toBe(409);

    // Removing the listing signs the contractor out.
    await handleAdmin(admin(`/admin/contractors/${contractorId}/remove`), env, deps());
    expect((await handleAccount(get('/api/account/me', { Cookie: cookie }), env, deps())).status).toBe(401);
    expect((await handleContractors(get('/contractors/acme-roofing/'), env)).status).toBe(404);
  });

  it('deleting a project removes its photos from storage', async () => {
    const { cookie } = await joinAndSignIn();
    const id = await addProject(cookie);
    expect(r2.objects.size).toBe(4);
    const res = await handleAccount(new Request(`${ORIGIN}/api/account/projects/${id}`, { method: 'DELETE', headers: { Origin: ORIGIN, Cookie: cookie } }), env, deps());
    expect(res.status).toBe(200);
    expect(r2.objects.size).toBe(0);
  });

  it('does not let one contractor touch another’s project', async () => {
    const { cookie } = await joinAndSignIn();
    const id = await addProject(cookie, {}, 1);
    fake = createFakeFetch();
    await handleJoin(json('/api/join', { ...application, email: 'other@example.com', businessName: 'Other Co' }), env, deps());
    const token = decodeURIComponent(fake.emails()[0]!.text.match(/token=(\S+)/)![1]!);
    const other = (await handleAccount(json('/api/account/verify', { token }), env, deps())).headers.get('Set-Cookie')!.split(';')[0]!;
    const res = await handleAccount(new Request(`${ORIGIN}/api/account/projects/${id}`, { method: 'DELETE', headers: { Origin: ORIGIN, Cookie: other } }), env, deps());
    expect(res.status).toBe(404);
    expect(r2.objects.size).toBe(2);
  });

  it('refuses writes from another site and reads without a session', async () => {
    const { cookie } = await joinAndSignIn();
    const res = await handleAccount(json('/api/account/projects', {}, 'POST', { Cookie: cookie, Origin: 'https://evil.example' }), env, deps());
    expect(res.status).toBe(403);
    expect((await handleAccount(get('/api/account/me'), env, deps())).status).toBe(401);
  });

  it('answers sign-in requests the same way for unknown emails', async () => {
    const known = await handleSignIn(json('/api/sign-in', { email: 'nobody@example.com', 'cf-turnstile-response': 't' }), env, deps());
    expect(known.status).toBe(200);
    expect(fake.emails()).toHaveLength(0);
  });

  it('rejects a second listing with the same email', async () => {
    await handleJoin(json('/api/join', application), env, deps());
    const again = await handleJoin(json('/api/join', application), env, deps());
    expect(again.status).toBe(422);
  });
});

describe('a homeowner sends a message', () => {
  beforeEach(() => {
    db.raw
      .prepare(
        `INSERT INTO contractors (id, slug, status, business_name, contact_name, email, email_verified_at, phone, base_city, base_state,
           service_areas, trades, description, terms_version, agreements, agreed_at, created_at, updated_at, approved_on)
         VALUES ('c1', 'acme-roofing', 'approved', 'Acme Roofing', 'Pat', 'pat@acme.example', '2026-11-01', '7035550100', 'Fairfax', 'VA',
           '["Fairfax, VA"]', '["roofing"]', 'Roofer in Fairfax since 2004, repairs and replacements.', 't', '{}', 'x', 'x', 'x', '2026-11-01'),
                ('c2', 'pending-co', 'pending', 'Pending Co', 'Sam', 'sam@pending.example', '2026-11-01', '7035550101', 'Fairfax', 'VA',
           '["Fairfax, VA"]', '["roofing"]', 'Not approved yet, so it cannot receive messages.', 't', '{}', 'x', 'x', 'x', NULL)`,
      )
      .run();
  });

  const fields = (extra: Record<string, string | string[]> = {}) => {
    const form = new FormData();
    const base: Record<string, string | string[]> = {
      contractor: 'acme-roofing',
      problems: ['roofing', 'water-damage'],
      problemOther: 'Skylight',
      message: 'Water drips from the ceiling under the skylight when it rains hard.',
      location: '22030',
      propertyType: 'home',
      payPlan: 'insurance',
      name: 'Jordan',
      email: 'jordan@example.com',
      phone: '',
      preferredContact: 'email',
      bestTime: 'Evenings',
      consent: 'yes',
      'cf-turnstile-response': 'token',
      ...extra,
    };
    for (const [k, v] of Object.entries(base)) (Array.isArray(v) ? v : [v]).forEach((x) => form.append(k, x));
    return form;
  };

  it('emails the contractor with the photos attached and a copy to the sender', async () => {
    const form = fields();
    form.append('photos', jpegFile('a.jpg', 30_000));
    form.append('photos', jpegFile('b.jpg', 30_000));
    const res = await handleInquiry(multipart('/api/inquiry', form), env, deps());
    expect(res.status).toBe(200);
    const [toContractor, copy] = fake.emails();
    expect(toContractor!.to).toEqual(['pat@acme.example']);
    expect(toContractor!.reply_to).toBe('jordan@example.com');
    expect(toContractor!.attachments?.map((a) => a.filename)).toEqual(['photo-1.jpg', 'photo-2.jpg']);
    expect(toContractor!.text).toContain('What needs work: Roof, Water damage, Skylight');
    expect(toContractor!.text).toContain('Prefers: Email (Evenings)');
    expect(toContractor!.text).toContain('Paying: Insurance claim');
    expect(toContractor!.subject).toBe('New request from Scopit Repair: roof in 22030');
    expect(copy!.to).toEqual(['jordan@example.com']);
    expect(copy!.attachments).toBeUndefined();
    const row = db.raw.prepare('SELECT delivery_status, photo_count FROM inquiries').get() as { delivery_status: string; photo_count: number };
    expect(row).toEqual({ delivery_status: 'sent', photo_count: 2 });
  });

  it('works with a phone number only, and sends no copy', async () => {
    const res = await handleInquiry(multipart('/api/inquiry', fields({ email: '', phone: '703-555-0199', preferredContact: 'text', problems: [] })), env, deps());
    expect(res.status).toBe(200);
    const sent = fake.emails();
    expect(sent).toHaveLength(1);
    expect(sent[0]!.reply_to).toBeUndefined();
    expect(sent[0]!.text).toContain('Please call or text them.');
  });

  it('refuses contractors who are not public, files that are not photos, and too many photos', async () => {
    expect((await handleInquiry(multipart('/api/inquiry', fields({ contractor: 'pending-co' })), env, deps())).status).toBe(422);
    const bad = fields();
    bad.append('photos', new File([new TextEncoder().encode('<html>not a photo</html>')], 'x.jpg', { type: 'image/jpeg' }));
    const badRes = await handleInquiry(multipart('/api/inquiry', bad), env, deps());
    expect(badRes.status).toBe(422);
    expect(((await badRes.json()) as { errors: Record<string, string> }).errors.photos).toMatch(/JPEG, PNG, or WebP/);
    const many = fields();
    for (let i = 0; i < 6; i++) many.append('photos', jpegFile(`${i}.jpg`));
    expect((await handleInquiry(multipart('/api/inquiry', many), env, deps())).status).toBe(422);
    expect(fake.emails()).toHaveLength(0);
  });

  it('fails the spam check without sending', async () => {
    fake = createFakeFetch({ turnstileOk: false });
    const res = await handleInquiry(multipart('/api/inquiry', fields()), env, deps());
    expect(res.status).toBe(400);
    expect(fake.emails()).toHaveLength(0);
  });

  it('says so when the email could not be sent', async () => {
    fake = createFakeFetch({ resendFail: true });
    const res = await handleInquiry(multipart('/api/inquiry', fields()), env, deps());
    expect(res.status).toBe(502);
    const row = db.raw.prepare('SELECT delivery_status FROM inquiries').get() as { delivery_status: string };
    expect(row.delivery_status).toBe('failed');
  });
});
