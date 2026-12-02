/** Test doubles: outbound fetch (Turnstile, Resend), an R2 bucket, and seed rows. */
import type { DatabaseSync } from 'node:sqlite';
import type { R2Like, R2ObjectLike } from '../../src/server/env';

export interface Call {
  url: string;
  init: RequestInit | undefined;
  body: unknown;
}

export interface SentEmail {
  to: string[];
  subject: string;
  text: string;
  reply_to?: string;
  from: string;
  attachments?: { filename: string; content: string }[];
}

export function createFakeFetch(opts: { turnstileOk?: boolean; resendFail?: boolean } = {}) {
  const calls: Call[] = [];
  const fakeFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input instanceof Request ? input.url : input);
    let body: unknown = init?.body;
    if (typeof body === 'string') {
      try {
        body = JSON.parse(body);
      } catch {
        /* keep string */
      }
    } else if (body instanceof FormData) {
      body = Object.fromEntries(body.entries());
    }
    calls.push({ url, init, body });
    if (url.includes('turnstile')) {
      const ok = opts.turnstileOk ?? true;
      return Response.json({ success: ok, 'error-codes': ok ? [] : ['invalid-input-response'] });
    }
    if (url.startsWith('https://api.resend.com/')) {
      if (opts.resendFail) return new Response('boom', { status: 500 });
      return Response.json({ id: `em_${calls.length}` });
    }
    return new Response('not found', { status: 404 });
  }) as typeof fetch;

  const emails = () => calls.filter((c) => c.url.startsWith('https://api.resend.com/')).map((c) => c.body as SentEmail);
  return { fetch: fakeFetch, calls, emails };
}

export function createFakeR2(): R2Like & { objects: Map<string, { bytes: Uint8Array; type?: string }> } {
  const objects = new Map<string, { bytes: Uint8Array; type?: string }>();
  return {
    objects,
    async put(key, value, options) {
      objects.set(key, { bytes: value instanceof Uint8Array ? value : new Uint8Array(value), type: options?.httpMetadata?.contentType });
      return {};
    },
    async get(key): Promise<R2ObjectLike | null> {
      const o = objects.get(key);
      if (!o) return null;
      return {
        body: new Response(o.bytes.slice()).body as ReadableStream,
        size: o.bytes.length,
        httpEtag: '"etag"',
        httpMetadata: { contentType: o.type },
      };
    },
    async delete(keys) {
      for (const k of Array.isArray(keys) ? keys : [keys]) objects.delete(k);
    },
  };
}

/** A tiny valid JPEG header followed by padding: enough for the type check. */
export function jpegBytes(size = 2048): Uint8Array<ArrayBuffer> {
  const b = new Uint8Array(new ArrayBuffer(size));
  b.set([0xff, 0xd8, 0xff, 0xe0]);
  return b;
}

export function jpegFile(name = 'photo.jpg', size = 2048): File {
  return new File([jpegBytes(size)], name, { type: 'image/jpeg' });
}

const NOW = '2026-11-01T00:00:00.000Z';

/** Inserts a contractor directly (test data only). Approved and confirmed unless told otherwise. */
export function seedContractor(
  raw: DatabaseSync,
  opts: {
    id: string;
    slug?: string | null;
    status?: string;
    verified?: boolean;
    name?: string;
    email?: string;
    trades?: string[];
    areas?: string[];
    description?: string;
    showPhone?: boolean;
    license?: { state: string; number: string; checked?: string | null };
  },
) {
  raw
    .prepare(
      `INSERT INTO contractors (id, slug, status, business_name, contact_name, email, email_verified_at, phone, show_phone, website,
         base_city, base_state, service_areas, trades, description, license_number, license_state, license_verified_on,
         accepts_insurance, terms_version, agreements, agreed_at, created_at, updated_at, approved_on)
       VALUES (?, ?, ?, ?, 'Pat Contractor', ?, ?, '703-555-0100', ?, NULL, 'Fairfax', 'VA', ?, ?, ?, ?, ?, ?, 1, 'test', '{}', ?, ?, ?, ?)`,
    )
    .run(
      opts.id,
      opts.slug === undefined ? opts.id : opts.slug,
      opts.status ?? 'approved',
      opts.name ?? `Contractor ${opts.id}`,
      opts.email ?? `${opts.id}@example.com`,
      opts.verified === false ? null : NOW,
      opts.showPhone ? 1 : 0,
      JSON.stringify(opts.areas ?? ['Fairfax, VA', 'Arlington, VA']),
      JSON.stringify(opts.trades ?? ['roofing']),
      opts.description ?? 'We fix roofs and gutters in Northern Virginia. Family owned since 2004.',
      opts.license?.number ?? null,
      opts.license?.state ?? null,
      opts.license?.checked ?? null,
      NOW,
      NOW,
      NOW,
      (opts.status ?? 'approved') === 'approved' ? '2026-11-01' : null,
    );
}

/** Inserts a project with photos directly (test data only). */
export function seedProject(
  raw: DatabaseSync,
  opts: {
    id: string;
    contractorId: string;
    status?: string;
    title?: string;
    service?: string;
    payment?: 'cash' | 'insurance';
    costLow?: number | null;
    deductible?: number | null;
    photos?: number;
    publishedAt?: string;
  },
) {
  raw
    .prepare(
      `INSERT INTO projects (id, contractor_id, status, title, service, city, state, property_type, payment_type, cost_low, cost_high,
         deductible, description, completed_on, created_at, updated_at, published_at)
       VALUES (?, ?, ?, ?, ?, 'Arlington', 'VA', 'home', ?, ?, NULL, ?, 'Replaced the whole roof after hail damage.', '2026-10', ?, ?, ?)`,
    )
    .run(
      opts.id,
      opts.contractorId,
      opts.status ?? 'published',
      opts.title ?? 'Roof replacement after hail',
      opts.service ?? 'roofing',
      opts.payment ?? 'cash',
      opts.payment === 'insurance' ? null : (opts.costLow ?? 14000),
      opts.payment === 'insurance' ? (opts.deductible ?? 1000) : null,
      NOW,
      NOW,
      (opts.status ?? 'published') === 'published' ? (opts.publishedAt ?? NOW) : null,
    );
  for (let i = 0; i < (opts.photos ?? 1); i++) {
    raw
      .prepare(
        `INSERT INTO project_photos (id, project_id, key, thumb_key, width, height, caption, position, created_at)
         VALUES (?, ?, ?, ?, 1600, 1200, NULL, ?, ?)`,
      )
      .run(`${opts.id}ph${i}`, opts.id, `projects/${opts.id}/${opts.id}ph${i}.jpg`, `projects/${opts.id}/${opts.id}ph${i}-thumb.jpg`, i, NOW);
  }
}
