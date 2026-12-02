/**
 * Request handlers for the public forms and small public APIs. Pages
 * Functions in functions/ are thin wrappers around these, so the logic can
 * be tested without Cloudflare and moved to another host.
 */
import { ConfigError, siteUrl, type Env } from './env';
import {
  clientIp,
  errorResponse,
  formFields,
  hashIp,
  HttpError,
  isAllowedOrigin,
  json,
  readJsonObject,
  readMultipart,
  validationError,
} from './http';
import { verifyTurnstile } from './turnstile';
import { allowRequest, type RateBucket } from './ratelimit';
import { validateEmailOnly, validateInquiry, validateJoin } from './validate';
import {
  getContractorByEmail,
  getPublicContractorBySlug,
  getPublicProject,
  insertContractor,
  insertInquiry,
  listRecentPublicProjects,
  purgeOldInquiries,
  setInquiryStatus,
} from './store';
import { createEmailSender, toBase64, type EmailAttachment } from './email';
import { confirmAndSignIn, inquiryCopy, inquiryToContractor, joinAdminNotice, signInLink } from './email-templates';
import { createLoginToken } from './auth';
import { extFor, readPhoto } from './images';
import { LIMITS } from '../shared/constants';
import { contractorPath, mediaPath, projectPath } from '../shared/directory';
import { priceLabel } from '../shared/format';
import { getService, isServiceCode } from '../shared/services';

export interface HandlerDeps {
  now?: Date;
  fetch?: typeof fetch;
  newId?: () => string;
  /** Lets the runtime finish background work (Cloudflare's waitUntil). */
  waitUntil?: (p: Promise<unknown>) => void;
}

export const TURNSTILE_FAILED =
  'The spam check did not go through. Please wait a moment and try again, or reload the page.';
export const RATE_LIMITED = 'Too many submissions from this connection. Please try again in an hour.';

export interface Ctx {
  env: Env;
  ip: string;
  ipHash: string;
  now: Date;
  fetch: typeof fetch;
  newId: () => string;
  waitUntil?: (p: Promise<unknown>) => void;
  /** Records one attempt in this bucket and says whether the address is over its limit. */
  overLimit: (bucket: RateBucket) => Promise<boolean>;
  /** Run after the response when the runtime allows it; otherwise before. */
  later: (work: Promise<unknown>) => Promise<void>;
}

/** Shared wrapper: Origin check, context, and error handling. */
export async function guard(
  request: Request,
  env: Env,
  deps: HandlerDeps,
  run: (ctx: Ctx) => Promise<Response>,
  opts: { checkOrigin?: boolean } = {},
): Promise<Response> {
  try {
    if (opts.checkOrigin !== false && !isAllowedOrigin(request, env)) {
      return errorResponse(403, 'This form can only be sent from the Scopit Repair site.');
    }
    const ip = clientIp(request);
    const ipHash = await hashIp(ip, env.IP_HASH_SALT);
    const now = deps.now ?? new Date();
    const ctx: Ctx = {
      env,
      ip,
      ipHash,
      now,
      fetch: deps.fetch ?? fetch,
      newId: deps.newId ?? (() => crypto.randomUUID()),
      waitUntil: deps.waitUntil,
      overLimit: async (bucket) => !(await allowRequest(env.DB, bucket, ipHash, now)),
      later: async (work) => {
        if (deps.waitUntil) deps.waitUntil(work);
        else await work;
      },
    };
    return await run(ctx);
  } catch (err) {
    if (err instanceof HttpError) return errorResponse(err.status, err.message);
    if (err instanceof ConfigError) {
      console.error(`[config] ${err.message}`);
      return errorResponse(503, 'This is temporarily unavailable. Please try again later.');
    }
    console.error('[handler] unexpected error', err);
    return errorResponse(500, 'Something went wrong on our side. Please try again.');
  }
}

export async function checkTurnstile(ctx: Ctx, token: string): Promise<boolean> {
  const result = await verifyTurnstile(ctx.env, token, ctx.ip, ctx.fetch);
  return result.success;
}

/** Fire-and-log: background work must never fail the request. */
async function quietly(label: string, work: () => Promise<unknown>): Promise<void> {
  try {
    await work();
  } catch (err) {
    console.error(`[${label}] failed`, err);
  }
}

/* ---------------- POST /api/join ---------------- */

export function handleJoin(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  return guard(request, env, deps, async (ctx) => {
    const parsed = validateJoin(await readJsonObject(request));
    if (!parsed.ok) return validationError(parsed.errors);
    const input = parsed.value;
    if (await ctx.overLimit('join')) return errorResponse(429, RATE_LIMITED);
    if (!(await checkTurnstile(ctx, input.turnstileToken))) return errorResponse(400, TURNSTILE_FAILED);

    const existing = await getContractorByEmail(env.DB, input.email);
    if (existing) {
      return validationError(
        {
          email:
            existing.status === 'rejected' || existing.status === 'removed'
              ? 'This email was used for a listing that is no longer active. Email us if you want to list again.'
              : 'There is already a listing for this email. Sign in instead to change it.',
        },
        'There is already a listing for this email.',
      );
    }

    const id = ctx.newId();
    await insertContractor(env.DB, input, { id, now: ctx.now, ipHash: ctx.ipHash });
    const token = await createLoginToken(env.DB, id, ctx.now);
    const sender = createEmailSender(env, ctx.fetch);
    const link = siteUrl(env, `/account/verify/?token=${encodeURIComponent(token)}`);
    try {
      await sender.send({ to: input.email, ...confirmAndSignIn(input.contactName, input.businessName, link), idempotencyKey: `join-${id}` });
    } catch (err) {
      console.error('[join] confirmation email failed', err);
      return errorResponse(502, 'We saved your listing but could not send the confirmation email. Use “Sign in” to get a new link.');
    }

    if (env.ADMIN_NOTIFY_EMAIL) {
      const adminEmail = env.ADMIN_NOTIFY_EMAIL;
      await ctx.later(
        quietly('join admin notice', () =>
          sender.send({ to: adminEmail, ...joinAdminNotice(input, siteUrl(env, `/admin/contractors/${id}`)), idempotencyKey: `join-admin-${id}` }),
        ),
      );
    }
    return json({ ok: true });
  });
}

/* ---------------- POST /api/sign-in ---------------- */

export const SIGN_IN_SENT = 'If that email has a listing, a sign-in link is on its way. Check your inbox and spam folder.';

export function handleSignIn(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  return guard(request, env, deps, async (ctx) => {
    const parsed = validateEmailOnly(await readJsonObject(request));
    if (!parsed.ok) return validationError(parsed.errors);
    if (await ctx.overLimit('signin')) return errorResponse(429, RATE_LIMITED);
    if (!(await checkTurnstile(ctx, parsed.value.turnstileToken))) return errorResponse(400, TURNSTILE_FAILED);

    const contractor = await getContractorByEmail(env.DB, parsed.value.email);
    // Same answer whether or not the email has a listing.
    if (contractor && (contractor.status === 'pending' || contractor.status === 'approved')) {
      const token = await createLoginToken(env.DB, contractor.id, ctx.now);
      const link = siteUrl(env, `/account/verify/?token=${encodeURIComponent(token)}`);
      const sender = createEmailSender(env, ctx.fetch);
      try {
        await sender.send({ to: contractor.email, ...signInLink(contractor.contact_name, link) });
      } catch (err) {
        console.error('[sign-in] email failed', err);
        return errorResponse(502, 'We could not send the email just now. Please try again in a few minutes.');
      }
    }
    return json({ ok: true, message: SIGN_IN_SENT });
  });
}

/* ---------------- POST /api/inquiry ---------------- */

/** Largest body accepted: every photo at its limit plus the text fields. */
const INQUIRY_MAX_BYTES = LIMITS.inquiryPhotosMax * LIMITS.photoBytesMax + 64_000;

export function handleInquiry(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  return guard(request, env, deps, async (ctx) => {
    const form = await readMultipart(request, INQUIRY_MAX_BYTES);
    const parsed = validateInquiry(formFields(form));
    const files = form.getAll('photos').filter((f) => typeof f !== 'string' && f.size > 0);
    if (files.length > LIMITS.inquiryPhotosMax) {
      const errors = parsed.ok ? {} : parsed.errors;
      return validationError({ ...errors, photos: `Attach up to ${LIMITS.inquiryPhotosMax} photos.` });
    }
    if (!parsed.ok) return validationError(parsed.errors);
    const input = parsed.value;

    const attachments: EmailAttachment[] = [];
    for (const [i, file] of files.entries()) {
      const photo = await readPhoto(file, LIMITS.photoBytesMax);
      if (!photo.ok) return validationError({ photos: photo.error });
      attachments.push({ filename: `photo-${i + 1}.${extFor(photo.type)}`, content: toBase64(photo.bytes) });
    }

    if (await ctx.overLimit('inquiry')) return errorResponse(429, RATE_LIMITED);
    if (!(await checkTurnstile(ctx, input.turnstileToken))) return errorResponse(400, TURNSTILE_FAILED);

    // Check against live data: the page may be older than the latest change.
    const found = await getPublicContractorBySlug(env.DB, input.contractor);
    if (!found) {
      return validationError(
        { contractor: 'This contractor is no longer listed. Go back to the directory and choose another.' },
        'This contractor is no longer listed.',
      );
    }
    const contactName = (await env.DB.prepare('SELECT contact_name FROM contractors WHERE id = ?').bind(found.contractor.id).first<{ contact_name: string }>())
      ?.contact_name ?? found.contractor.businessName;

    const id = ctx.newId();
    await insertInquiry(env.DB, input, { id: found.contractor.id, businessName: found.contractor.businessName }, {
      id,
      now: ctx.now,
      ipHash: ctx.ipHash,
      photoCount: attachments.length,
    });

    const refProject = input.ref ? await getPublicProject(env.DB, found.contractor.id, input.ref) : null;
    const sender = createEmailSender(env, ctx.fetch);
    const message = inquiryToContractor(
      input,
      { businessName: found.contractor.businessName, contactName },
      attachments.map((a) => a.filename),
      refProject ? { title: refProject.title, url: siteUrl(env, projectPath(found.contractor.slug, refProject)) } : null,
    );
    try {
      const { id: providerId } = await sender.send({
        to: found.email,
        ...message,
        replyTo: input.email ?? undefined,
        attachments,
        idempotencyKey: `inquiry-${id}`,
      });
      await setInquiryStatus(env.DB, id, 'sent', providerId);
    } catch (err) {
      console.error('[inquiry] send failed', err);
      await setInquiryStatus(env.DB, id, 'failed', null).catch(() => {});
      return errorResponse(502, 'We could not send your message. Please try again in a few minutes.');
    }

    await ctx.later(
      (async () => {
        if (input.email) {
          const email = input.email;
          await quietly('inquiry copy', () =>
            sender.send({ to: email, ...inquiryCopy(input, found.contractor.businessName, attachments.length), idempotencyKey: `inquiry-copy-${id}` }),
          );
        }
        await quietly('inquiry purge', () => purgeOldInquiries(env.DB, ctx.now));
      })(),
    );

    return json({ ok: true, businessName: found.contractor.businessName });
  });
}

/* ---------------- GET /api/contractor?slug= ---------------- */

/** The few public facts the message page shows about the contractor. */
export function handleContractorInfo(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  return guard(
    request,
    env,
    deps,
    async () => {
      const slug = new URL(request.url).searchParams.get('slug') || '';
      if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) return errorResponse(404, 'Not found.');
      const found = await getPublicContractorBySlug(env.DB, slug);
      if (!found) return errorResponse(404, 'This contractor is not listed.');
      const c = found.contractor;
      return json(
        {
          ok: true,
          contractor: {
            slug: c.slug,
            businessName: c.businessName,
            baseCity: c.baseCity,
            baseState: c.baseState,
            trades: c.trades,
            serviceAreas: c.serviceAreas,
            acceptsInsurance: c.acceptsInsurance,
            profilePath: contractorPath(c.slug),
          },
        },
        200,
        { 'Cache-Control': 'public, max-age=60' },
      );
    },
    { checkOrigin: false },
  );
}

/* ---------------- GET /api/recent-work ---------------- */

/** Newest public projects, for the home page and topic pages. */
export function handleRecentWork(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  return guard(
    request,
    env,
    deps,
    async () => {
      const url = new URL(request.url);
      const service = url.searchParams.get('service');
      const limit = Math.min(12, Math.max(1, Number(url.searchParams.get('limit')) || 6));
      const { projects } = await listRecentPublicProjects(env.DB, {
        service: service && isServiceCode(service) ? service : null,
        limit,
      });
      return json(
        {
          ok: true,
          projects: projects.map((p) => {
            const cover = p.photos[0]!;
            return {
              title: p.title,
              path: projectPath(p.contractorSlug, p),
              businessName: p.businessName,
              place: `${p.city}, ${p.state}`,
              service: getService(p.service)?.label ?? p.service,
              price: priceLabel(p).headline,
              paymentType: p.paymentType,
              thumb: { src: mediaPath(cover.thumbKey), width: cover.width, height: cover.height },
            };
          }),
        },
        200,
        { 'Cache-Control': 'public, max-age=120', 'X-Robots-Tag': 'noindex' },
      );
    },
    { checkOrigin: false },
  );
}
