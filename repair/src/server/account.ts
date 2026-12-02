/**
 * /api/account/*: everything a signed-in contractor can do.
 *
 *   POST   /api/account/verify                   { token } → session cookie
 *   POST   /api/account/sign-out
 *   GET    /api/account/me                       profile, status, projects
 *   PUT    /api/account/profile                  edit profile
 *   POST   /api/account/projects                 create a draft project
 *   GET    /api/account/projects/:id
 *   PUT    /api/account/projects/:id             edit, photo order, captions
 *   POST   /api/account/projects/:id/publish     { publish: boolean }
 *   DELETE /api/account/projects/:id
 *   POST   /api/account/projects/:id/photos      multipart: photo, thumb, width, height, caption
 *   DELETE /api/account/projects/:id/photos/:photoId
 *
 * Every request must come from this site (Origin check), and every write is
 * rate limited per address.
 */
import type { Env } from './env';
import { siteUrl } from './env';
import { errorResponse, formFields, json, readJsonObject, readMultipart, validationError } from './http';
import { guard, type Ctx, type HandlerDeps, RATE_LIMITED } from './handlers';
import { clearedSessionCookie, consumeLoginToken, createSession, endSession, sessionCookie, sessionContractor, shortId } from './auth';
import { validateProfile, validateProject, cleanLine } from './validate';
import {
  addPhoto,
  countPhotos,
  countRecentInquiries,
  createProject,
  deleteOwnProject,
  deletePhoto,
  getContractor,
  getOwnProject,
  getOwnProjectRow,
  listOwnProjects,
  markEmailVerified,
  reorderPhotos,
  setProjectPublished,
  updateContractorProfile,
  updateProject,
} from './store';
import { dimension, extFor, readPhoto } from './images';
import { LIMITS } from '../shared/constants';
import { contractorPath, isPublicContractor, mediaPath, parseStrings, parseTrades, projectPath, type ContractorRow, type PhotoRef, type ProjectRow } from '../shared/directory';
import { todayIso } from '../shared/dates';

const SIGNED_OUT = 'Your session has ended. Sign in again to continue.';
const PHOTO_CACHE = 'public, max-age=31536000, immutable';

function profileView(c: ContractorRow) {
  return {
    status: c.status,
    live: isPublicContractor(c),
    slug: c.slug,
    publicPath: isPublicContractor(c) && c.slug ? contractorPath(c.slug) : null,
    email: c.email,
    businessName: c.business_name,
    contactName: c.contact_name,
    phone: c.phone,
    showPhone: Boolean(c.show_phone),
    website: c.website ?? '',
    baseCity: c.base_city,
    baseState: c.base_state,
    serviceAreas: parseStrings(c.service_areas),
    trades: parseTrades(c.trades),
    description: c.description,
    licenseNumber: c.license_number ?? '',
    licenseState: c.license_state ?? '',
    licenseVerifiedOn: c.license_verified_on,
    acceptsInsurance: Boolean(c.accepts_insurance),
  };
}

function photoView(p: PhotoRef) {
  return { id: p.id, src: mediaPath(p.key), thumb: mediaPath(p.thumbKey), width: p.width, height: p.height, caption: p.caption ?? '' };
}

function projectView(c: ContractorRow, p: ProjectRow & { photos: PhotoRef[] }) {
  const live = isPublicContractor(c) && p.status === 'published' && p.photos.length > 0 && c.slug;
  return {
    id: p.id,
    status: p.status,
    title: p.title,
    service: p.service,
    city: p.city,
    state: p.state,
    propertyType: p.property_type,
    paymentType: p.payment_type,
    costLow: p.cost_low,
    costHigh: p.cost_high,
    deductible: p.deductible,
    description: p.description,
    completedOn: p.completed_on ?? '',
    publishedAt: p.published_at,
    updatedAt: p.updated_at,
    publicPath: live ? projectPath(c.slug as string, p) : null,
    photos: p.photos.map(photoView),
  };
}

async function deleteKeys(env: Env, keys: string[]): Promise<void> {
  if (keys.length === 0) return;
  try {
    await env.MEDIA.delete(keys);
  } catch (err) {
    console.error('[account] R2 delete failed', err);
  }
}

/* ---------------- Sign-in link and sign-out ---------------- */

async function verify(request: Request, env: Env, ctx: Ctx): Promise<Response> {
  const body = await readJsonObject(request);
  const token = cleanLine(body.token);
  const contractorId = await consumeLoginToken(env.DB, token, ctx.now);
  const contractor = contractorId ? await getContractor(env.DB, contractorId) : null;
  if (!contractor || (contractor.status !== 'pending' && contractor.status !== 'approved')) {
    return errorResponse(400, 'This sign-in link has expired or was already used. Ask for a new one.');
  }
  await markEmailVerified(env.DB, contractor.id, ctx.now);
  const session = await createSession(env.DB, contractor.id, ctx.now);
  return json({ ok: true }, 200, { 'Set-Cookie': sessionCookie(request, session) });
}

/* ---------------- Router ---------------- */

export function handleAccount(request: Request, env: Env, deps: HandlerDeps = {}): Promise<Response> {
  // Browsers send Origin on every non-GET request, so writes are checked. Same-origin
  // GETs carry no Origin header; they only read, and other sites can't read the reply.
  const checkOrigin = request.method !== 'GET' && request.method !== 'HEAD';
  return guard(request, env, deps, async (ctx) => {
    const url = new URL(request.url);
    const parts = url.pathname.replace(/^\/api\/account\/?/, '').split('/').filter(Boolean);
    const method = request.method;
    const route = `${method} ${parts.map((p, i) => (i === 1 || i === 3 ? ':id' : p)).join('/')}`;

    if (route === 'POST verify') return verify(request, env, ctx);
    if (route === 'POST sign-out') {
      await endSession(env.DB, request);
      return json({ ok: true }, 200, { 'Set-Cookie': clearedSessionCookie(request) });
    }

    const me = await sessionContractor(env.DB, request, ctx.now);
    if (!me) return errorResponse(401, SIGNED_OUT, { 'Set-Cookie': clearedSessionCookie(request) });

    if (method !== 'GET' && (await ctx.overLimit('account'))) return errorResponse(429, RATE_LIMITED);
    const projectId = parts[1] ?? '';
    const today = todayIso(ctx.now);

    switch (route) {
      case 'GET me': {
        const projects = await listOwnProjects(env.DB, me.id);
        const since = new Date(ctx.now.getTime() - 30 * 24 * 60 * 60_000);
        return json({
          ok: true,
          profile: profileView(me),
          projects: projects.map((p) => projectView(me, p)),
          messagesLast30Days: await countRecentInquiries(env.DB, me.id, since),
        });
      }

      case 'PUT profile': {
        const parsed = validateProfile(await readJsonObject(request));
        if (!parsed.ok) return validationError(parsed.errors);
        await updateContractorProfile(env.DB, me.id, parsed.value, ctx.now);
        const fresh = (await getContractor(env.DB, me.id)) as ContractorRow;
        return json({ ok: true, profile: profileView(fresh) });
      }

      case 'POST projects': {
        const parsed = validateProject(await readJsonObject(request), today);
        if (!parsed.ok) return validationError(parsed.errors);
        const id = shortId();
        await createProject(env.DB, me.id, parsed.value, { id, now: ctx.now });
        const project = await getOwnProject(env.DB, me.id, id);
        return json({ ok: true, project: projectView(me, project!) }, 201);
      }

      case 'GET projects/:id': {
        const project = await getOwnProject(env.DB, me.id, projectId);
        if (!project) return errorResponse(404, 'Project not found.');
        return json({ ok: true, project: projectView(me, project) });
      }

      case 'PUT projects/:id': {
        const body = await readJsonObject(request);
        const parsed = validateProject(body, today);
        if (!parsed.ok) return validationError(parsed.errors);
        if (!(await updateProject(env.DB, me.id, projectId, parsed.value, ctx.now))) return errorResponse(404, 'Project not found.');
        if (Array.isArray(body.photoOrder)) {
          const order = body.photoOrder.filter((x): x is string => typeof x === 'string').slice(0, LIMITS.projectPhotosMax);
          const raw = (body.captions && typeof body.captions === 'object' ? body.captions : {}) as Record<string, unknown>;
          const captions: Record<string, string | null> = {};
          for (const id of order) captions[id] = cleanLine(raw[id]).slice(0, LIMITS.captionMax) || null;
          await reorderPhotos(env.DB, projectId, order, captions);
        }
        const project = await getOwnProject(env.DB, me.id, projectId);
        return json({ ok: true, project: projectView(me, project!) });
      }

      case 'POST projects/:id/publish': {
        const body = await readJsonObject(request);
        const row = await getOwnProjectRow(env.DB, me.id, projectId);
        if (!row) return errorResponse(404, 'Project not found.');
        if (row.status === 'hidden') return errorResponse(409, 'Scopit hid this project. Email us if you think that was a mistake.');
        const publish = body.publish === true;
        if (publish && (await countPhotos(env.DB, projectId)) === 0) {
          return validationError({ photos: 'Add at least one photo before you publish.' }, 'Add at least one photo before you publish.');
        }
        await setProjectPublished(env.DB, me.id, projectId, publish, ctx.now);
        const project = await getOwnProject(env.DB, me.id, projectId);
        return json({ ok: true, project: projectView(me, project!) });
      }

      case 'DELETE projects/:id': {
        const keys = await deleteOwnProject(env.DB, me.id, projectId);
        if (!keys) return errorResponse(404, 'Project not found.');
        await ctx.later(deleteKeys(env, keys));
        return json({ ok: true });
      }

      case 'POST projects/:id/photos': {
        const row = await getOwnProjectRow(env.DB, me.id, projectId);
        if (!row) return errorResponse(404, 'Project not found.');
        if ((await countPhotos(env.DB, projectId)) >= LIMITS.projectPhotosMax) {
          return validationError({ photos: `A project can have up to ${LIMITS.projectPhotosMax} photos.` });
        }
        const form = await readMultipart(request, LIMITS.photoBytesMax + LIMITS.thumbBytesMax + 16_000);
        const fields = formFields(form);
        const full = await readPhoto(form.get('photo'), LIMITS.photoBytesMax);
        if (!full.ok) return validationError({ photos: full.error });
        const thumb = await readPhoto(form.get('thumb'), LIMITS.thumbBytesMax);
        if (!thumb.ok) return validationError({ photos: thumb.error });
        const width = dimension(fields.width);
        const height = dimension(fields.height);
        if (!width || !height) return validationError({ photos: 'We could not read the size of that photo. Try another one.' });

        const photoId = shortId(12);
        const key = `projects/${projectId}/${photoId}.${extFor(full.type)}`;
        const thumbKey = `projects/${projectId}/${photoId}-thumb.${extFor(thumb.type)}`;
        await env.MEDIA.put(key, full.bytes, { httpMetadata: { contentType: full.type, cacheControl: PHOTO_CACHE } });
        await env.MEDIA.put(thumbKey, thumb.bytes, { httpMetadata: { contentType: thumb.type, cacheControl: PHOTO_CACHE } });
        const caption = cleanLine(fields.caption).slice(0, LIMITS.captionMax) || null;
        await addPhoto(env.DB, projectId, { id: photoId, key, thumbKey, width, height, caption }, ctx.now);
        return json({ ok: true, photo: photoView({ id: photoId, key, thumbKey, width, height, caption }) }, 201);
      }

      case 'DELETE projects/:id/photos/:id': {
        const row = await getOwnProjectRow(env.DB, me.id, projectId);
        if (!row) return errorResponse(404, 'Project not found.');
        const keys = await deletePhoto(env.DB, projectId, parts[3] ?? '');
        if (!keys) return errorResponse(404, 'Photo not found.');
        await ctx.later(deleteKeys(env, keys));
        return json({ ok: true });
      }

      default:
        return errorResponse(404, 'Not found.');
    }
  }, { checkOrigin });
}

/** Where the confirmation and sign-in links point. Exported for tests. */
export function accountUrl(env: Env): string {
  return siteUrl(env, '/account/');
}
