/**
 * /admin: review contractors and projects. One Pages Function,
 * server-rendered HTML, no JavaScript, no cookies.
 *
 * Access: HTTP Basic auth with ADMIN_USER / ADMIN_PASSWORD (secrets). If
 * either is unset, /admin returns 404. Every POST must come from this site
 * (Origin check) because browsers resend Basic credentials on cross-site
 * requests.
 */
import { siteUrl, type Env } from './env';
import { isAllowedOrigin, sha256Hex } from './http';
import { cleanLine, cleanText, isEmail, isPhone, normalizeWebsite } from './validate';
import { createEmailSender } from './email';
import { listingLive } from './email-templates';
import { endAllSessions } from './auth';
import { getContractor } from './store';
import { LIMITS, STATE_CODES, stateName } from '../shared/constants';
import { isIsoDate, todayIso } from '../shared/dates';
import {
  contractorPath,
  isPublicContractor,
  mediaPath,
  parseStrings,
  parseTrades,
  projectPath,
  RESERVED_SLUGS,
  type ContractorRow,
  type ProjectRow,
} from '../shared/directory';
import { escapeHtml as e, formatPhone, priceLabel, slugify } from '../shared/format';
import { licenseLookup } from '../shared/licenses';
import { getService, isServiceCode } from '../shared/services';

export interface AdminDeps {
  now?: Date;
  fetch?: typeof fetch;
  waitUntil?: (p: Promise<unknown>) => void;
}

const SECURITY_HEADERS: Record<string, string> = {
  'Content-Type': 'text/html; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Robots-Tag': 'noindex, nofollow',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  // Not no-referrer: with that policy browsers send "Origin: null" on form posts and the Origin check refuses them.
  'Referrer-Policy': 'same-origin',
  'Content-Security-Policy':
    "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
};

/* ---------------- Auth ---------------- */

async function timingSafeEqual(a: string, b: string): Promise<boolean> {
  const [ha, hb] = await Promise.all([sha256Hex(a), sha256Hex(b)]);
  let diff = 0;
  for (let i = 0; i < ha.length; i++) diff |= ha.charCodeAt(i) ^ hb.charCodeAt(i);
  return diff === 0;
}

export async function isAuthorized(request: Request, env: Env): Promise<boolean> {
  const header = request.headers.get('Authorization') || '';
  if (!header.startsWith('Basic ')) return false;
  let decoded = '';
  try {
    decoded = atob(header.slice(6));
  } catch {
    return false;
  }
  const sep = decoded.indexOf(':');
  if (sep < 0) return false;
  const userOk = await timingSafeEqual(decoded.slice(0, sep), env.ADMIN_USER || '');
  const passOk = await timingSafeEqual(decoded.slice(sep + 1), env.ADMIN_PASSWORD || '');
  return userOk && passOk;
}

/* ---------------- Helpers ---------------- */

function html(body: string, status = 200): Response {
  return new Response(body, { status, headers: SECURITY_HEADERS });
}

function redirect(path: string, msg?: string): Response {
  const location = path + (msg ? `?msg=${encodeURIComponent(msg)}` : '');
  return new Response(null, { status: 303, headers: { Location: location, 'Cache-Control': 'no-store' } });
}

const MESSAGES: Record<string, string> = {
  saved: 'Changes saved.',
  approved: 'Approved. The profile is live now.',
  rejected: 'Rejected. Nothing is shown publicly. Reply to the contractor personally if you want to say why.',
  removed: 'Removed from the directory and signed out.',
  restored: 'Moved back to pending.',
  'license-checked': 'License marked as checked.',
  'license-cleared': 'License check removed.',
  hidden: 'Project hidden.',
  unhidden: 'Project shown again (as the contractor last set it).',
};

const STATUS_BADGE: Record<string, string> = {
  pending: 'b-pending',
  approved: 'b-ok',
  rejected: 'b-warn',
  removed: 'b-warn',
  draft: '',
  published: 'b-ok',
  hidden: 'b-warn',
};

function badge(status: string, extra = ''): string {
  return `<span class="badge ${STATUS_BADGE[status] ?? ''}">${e(status)}${extra ? ` · ${e(extra)}` : ''}</span>`;
}

function page(title: string, content: string, msg?: string | null, error?: string | null): string {
  const flash = msg && MESSAGES[msg] ? `<p class="flash">${e(MESSAGES[msg])}</p>` : '';
  const err = error ? `<p class="flash flash--error" role="alert">${e(error)}</p>` : '';
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>${e(title)} · Scopit Repair admin</title>
<style>
  body{margin:0;background:#fdfcfc;color:#111;font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
  header{border-bottom:1px solid #ddd;padding:12px 20px;display:flex;gap:20px;align-items:center;flex-wrap:wrap}
  header strong{font-size:18px} header a{color:#111}
  main{padding:20px;max-width:1150px}
  h1{font-size:26px;margin:8px 0 16px;font-weight:500} h2{font-size:19px;margin:28px 0 8px;border-top:1px solid #ddd;padding-top:12px;font-weight:500}
  table{border-collapse:collapse;width:100%;background:#fff;margin:8px 0}
  th,td{border:1px solid #e5e2dc;padding:6px 8px;text-align:left;vertical-align:top;font-size:15px}
  th{font-size:13px;color:#555;font-weight:500;background:#f5f3f1}
  a{color:#1d4ed8} .muted{color:#666} .mono{font-variant-numeric:tabular-nums}
  .flash{border-radius:10px;background:#f5f3f1;padding:10px 14px} .flash--error{background:#fdf0ee;color:#b42318}
  .badge{display:inline-block;border-radius:999px;padding:0 8px;font-size:12px;background:#eee}
  .b-pending{background:#fde68a} .b-ok{background:#166534;color:#fff} .b-warn{background:#fdf0ee;color:#b42318}
  form.inline{display:inline} fieldset{border:1px solid #e5e2dc;border-radius:10px;background:#fff;margin:12px 0;padding:12px 14px}
  label{display:block;font-weight:500;margin:8px 0 2px}
  input[type=text],input[type=email],input[type=date],select,textarea{display:block;width:100%;max-width:560px;box-sizing:border-box;padding:7px 8px;border:1px solid #ccc;border-radius:8px;font:inherit;background:#fff;margin-top:4px;font-weight:400}
  textarea{min-height:110px}
  button{min-height:38px;padding:6px 14px;border:1px solid #bbb;border-radius:999px;background:#fff;font:500 15px system-ui,sans-serif;cursor:pointer}
  button.primary{background:#111;border-color:#111;color:#fff} button.danger{border-color:#b42318;color:#b42318}
  .row{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end} .thumbs{display:flex;gap:6px;flex-wrap:wrap}
  .thumbs img{width:96px;height:72px;object-fit:cover;border-radius:6px;background:#eee}
  :focus-visible{outline:2px solid #2b7fff;outline-offset:2px}
</style></head><body>
<header><strong>Scopit Repair admin</strong>
<a href="/admin/">Contractors</a>
<a href="/admin/projects">Projects</a>
<a href="/admin/inquiries">Messages</a>
<a href="/contractors/">Public directory</a></header>
<main>${flash}${err}${content}</main></body></html>`;
}

/* ---------------- Views ---------------- */

async function viewDashboard(env: Env, msg: string | null): Promise<Response> {
  const { results } = await env.DB
    .prepare(
      `SELECT c.*, (SELECT COUNT(*) FROM projects p WHERE p.contractor_id = c.id) AS projects,
              (SELECT COUNT(*) FROM projects p WHERE p.contractor_id = c.id AND p.status = 'published') AS published
         FROM contractors c
        ORDER BY CASE c.status WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, c.created_at DESC`,
    )
    .all<ContractorRow & { projects: number; published: number }>();
  const groups: Record<string, string[]> = { pending: [], approved: [], other: [] };
  for (const c of results) {
    const line = `<tr><td><a href="/admin/contractors/${e(c.id)}">${e(c.business_name)}</a><br><span class="muted">${e(c.contact_name)} · ${e(c.email)}</span></td>
      <td>${badge(c.status)}${c.email_verified_at ? '' : '<br><span class="muted">email not confirmed</span>'}</td>
      <td>${e(parseTrades(c.trades).map((t) => getService(t)?.label ?? t).join(', '))}<br><span class="muted">${e(c.base_city)}, ${e(c.base_state)}</span></td>
      <td class="mono">${c.published}/${c.projects}</td><td class="mono">${e(c.created_at.slice(0, 10))}</td></tr>`;
    (groups[c.status === 'pending' ? 'pending' : c.status === 'approved' ? 'approved' : 'other'] as string[]).push(line);
  }
  const table = (lines: string[], empty: string) =>
    lines.length
      ? `<table><thead><tr><th>Business</th><th>Status</th><th>Work and base</th><th>Published / all projects</th><th>Joined</th></tr></thead><tbody>${lines.join('')}</tbody></table>`
      : `<p class="muted">${e(empty)}</p>`;
  const content = `<h1>Contractors</h1>
  <p class="muted">A profile is public while it is approved and the contractor has confirmed their email. Changes show on the site at once; there is nothing to rebuild.</p>
  <h2>Waiting for review (${groups.pending!.length})</h2>${table(groups.pending!, 'Nobody is waiting.')}
  <h2>Approved (${groups.approved!.length})</h2>${table(groups.approved!, 'No approved contractors yet.')}
  <h2>Rejected or removed (${groups.other!.length})</h2>${table(groups.other!, 'None.')}`;
  return html(page('Contractors', content, msg));
}

function projectRowHtml(p: ProjectRow & { thumbs: string | null; slug?: string | null; business_name?: string }, contractorSlug: string | null, live: boolean): string {
  const thumbs = (p.thumbs ? (JSON.parse(p.thumbs) as string[]) : []).slice(0, 4);
  const publicLink = live && contractorSlug && p.status === 'published' && thumbs.length ? `<a href="${e(projectPath(contractorSlug, p))}">public page</a>` : '';
  const action =
    p.status === 'hidden'
      ? `<form method="post" action="/admin/projects/${e(p.id)}/unhide" class="inline"><button type="submit">Show again</button></form>`
      : `<form method="post" action="/admin/projects/${e(p.id)}/hide" class="row"><input type="text" name="reason" placeholder="Reason (internal)" maxlength="300"><button type="submit" class="danger">Hide</button></form>`;
  return `<tr><td><strong>${e(p.title)}</strong><br><span class="muted">${e(getService(p.service)?.label ?? p.service)} · ${e(p.city)}, ${e(p.state)} · ${e(priceLabel({ paymentType: p.payment_type, costLow: p.cost_low, costHigh: p.cost_high, deductible: p.deductible }).headline)}</span>
    ${p.business_name ? `<br><span class="muted">by ${e(p.business_name)}</span>` : ''}<br>${publicLink}</td>
    <td><div class="thumbs">${thumbs.map((k) => `<img src="${e(mediaPath(k))}" alt="">`).join('')}</div></td>
    <td>${badge(p.status, p.hidden_reason ?? '')}</td><td>${action}</td></tr>`;
}

const PROJECT_SELECT = `SELECT p.*, (SELECT json_group_array(f.thumb_key) FROM (SELECT thumb_key FROM project_photos WHERE project_id = p.id ORDER BY position) f) AS thumbs`;

async function viewContractor(env: Env, id: string, msg: string | null, deps: AdminDeps, error: string | null = null, status = 200): Promise<Response> {
  const c = await getContractor(env.DB, id);
  if (!c) return html(page('Not found', '<h1>Contractor not found</h1>'), 404);
  const today = todayIso(deps.now);
  const action = (p: string) => `/admin/contractors/${e(c.id)}/${p}`;
  const live = isPublicContractor(c);
  const { results: projects } = await env.DB
    .prepare(`${PROJECT_SELECT} FROM projects p WHERE p.contractor_id = ? ORDER BY p.created_at DESC`)
    .bind(c.id)
    .all<ProjectRow & { thumbs: string | null }>();
  const lookup = licenseLookup(c.license_state);
  const agreements = Object.keys(JSON.parse(c.agreements || '{}') as Record<string, boolean>).join(', ') || 'none';

  const license = c.license_number
    ? `<p><strong>${e(c.license_state)} ${e(c.license_number)}</strong> ${lookup ? `· <a href="${e(lookup.url)}" target="_blank" rel="noopener noreferrer">${e(lookup.label)}</a>` : ''}</p>
      ${
        c.license_verified_on
          ? `<p>Checked on <strong>${e(c.license_verified_on)}</strong> (shown publicly).</p><form method="post" action="${action('license-clear')}"><button type="submit">Remove the check</button></form>`
          : `<form method="post" action="${action('license-check')}" class="row"><label>Checked on<input type="date" name="checked_on" value="${e(today)}" max="${e(today)}" required></label><button type="submit" class="primary">Mark license checked</button></form>
             <p class="muted">Only after the state lookup shows this number as active, in this business’s name, for this kind of work.</p>`
      }`
    : '<p class="muted">No license entered.</p>';

  const decide =
    c.status === 'approved'
      ? `<form method="post" action="${action('approve')}" class="row"><label>Public URL slug<input type="text" name="slug" value="${e(c.slug ?? '')}" pattern="[a-z0-9]+(-[a-z0-9]+)*" maxlength="60"></label><button type="submit">Save slug</button></form>
         <form method="post" action="${action('remove')}"><button type="submit" class="danger">Remove from directory</button></form>`
      : c.status === 'pending'
        ? `<form method="post" action="${action('approve')}" class="row"><label>Public URL slug<input type="text" name="slug" value="${e(c.slug || slugify(c.business_name))}" pattern="[a-z0-9]+(-[a-z0-9]+)*" maxlength="60"></label><button type="submit" class="primary">Approve</button></form>
           ${c.email_verified_at ? '' : '<p class="muted">The email address is not confirmed yet. You can approve now; the profile goes live once they confirm.</p>'}
           <form method="post" action="${action('reject')}" class="row"><label>Reason (internal)<input type="text" name="note" maxlength="500"></label><button type="submit" class="danger">Reject</button></form>`
        : `<form method="post" action="${action('restore')}"><button type="submit">Move back to pending</button></form>`;

  const content = `<p><a href="/admin/">← All contractors</a></p>
  <h1>${e(c.business_name)} ${badge(c.status)}</h1>
  <p class="muted">Joined ${e(c.created_at)} · email ${c.email_verified_at ? `confirmed ${e(c.email_verified_at.slice(0, 10))}` : '<strong>not confirmed</strong>'} · terms ${e(c.terms_version)} (${e(agreements)})
  ${live && c.slug ? ` · <a href="${e(contractorPath(c.slug))}">public profile</a>` : ''}</p>
  <table><tbody>
    <tr><th>Contact</th><td>${e(c.contact_name)} · ${e(c.email)} · ${e(formatPhone(c.phone))}${c.show_phone ? ' (shown publicly)' : ' (private)'}</td></tr>
    <tr><th>Website</th><td>${c.website ? `<a href="${e(c.website)}" rel="noopener noreferrer" target="_blank">${e(c.website)}</a>` : '—'}</td></tr>
    <tr><th>Based in</th><td>${e(c.base_city)}, ${e(c.base_state)}</td></tr>
    <tr><th>Serves</th><td>${e(parseStrings(c.service_areas).join(' · '))}</td></tr>
    <tr><th>Work</th><td>${e(parseTrades(c.trades).map((t) => getService(t)?.label ?? t).join(', '))}${c.accepts_insurance ? ' · works on insurance claims' : ''}</td></tr>
    <tr><th>Description</th><td>${e(c.description).replace(/\n/g, '<br>')}</td></tr>
  </tbody></table>

  <h2>1. License</h2>${license}
  <h2>2. Decide</h2>${decide}
  <h2>3. Projects (${projects.length})</h2>
  ${projects.length ? `<table><thead><tr><th>Project</th><th>Photos</th><th>Status</th><th></th></tr></thead><tbody>${projects.map((p) => projectRowHtml(p, c.slug, live)).join('')}</tbody></table>` : '<p class="muted">No projects yet.</p>'}
  <h2>4. Edit details</h2>
  <form method="post" action="${action('edit')}">
    <label>Business name<input type="text" name="business_name" value="${e(c.business_name)}" required maxlength="${LIMITS.nameMax}"></label>
    <label>Contact name<input type="text" name="contact_name" value="${e(c.contact_name)}" required maxlength="${LIMITS.nameMax}"></label>
    <label>Email (private; sign-in and messages)<input type="email" name="email" value="${e(c.email)}" required maxlength="${LIMITS.emailMax}"></label>
    <label>Phone<input type="text" name="phone" value="${e(c.phone)}" required maxlength="${LIMITS.phoneMax}"></label>
    <label>Website<input type="text" name="website" value="${e(c.website ?? '')}" maxlength="${LIMITS.urlMax}"></label>
    <label>Description (public)<textarea name="description" maxlength="${LIMITS.descriptionMax}" required>${e(c.description)}</textarea></label>
    <label>Admin note (internal only)<textarea name="admin_note" maxlength="2000">${e(c.admin_note ?? '')}</textarea></label>
    <p class="muted">The contractor edits everything else from their account.</p>
    <div class="row"><button type="submit">Save details</button></div>
  </form>`;
  return html(page(c.business_name, content, msg, error), status);
}

async function viewProjects(env: Env, msg: string | null): Promise<Response> {
  const { results } = await env.DB
    .prepare(`${PROJECT_SELECT}, c.slug AS slug, c.business_name AS business_name, c.status AS c_status, c.email_verified_at AS c_verified
                FROM projects p JOIN contractors c ON c.id = p.contractor_id ORDER BY p.updated_at DESC LIMIT 150`)
    .all<ProjectRow & { thumbs: string | null; slug: string | null; business_name: string; c_status: string; c_verified: string | null }>();
  const rows = results
    .map((p) => projectRowHtml(p, p.slug, isPublicContractor({ status: p.c_status, slug: p.slug, email_verified_at: p.c_verified })))
    .join('');
  const content = `<h1>Projects</h1><p class="muted">The 150 most recently changed projects. Hiding takes a project off the site at once; the contractor sees it as hidden and can’t publish it again.</p>
  ${rows ? `<table><thead><tr><th>Project</th><th>Photos</th><th>Status</th><th></th></tr></thead><tbody>${rows}</tbody></table>` : '<p class="muted">No projects yet.</p>'}`;
  return html(page('Projects', content, msg));
}

async function viewInquiries(env: Env): Promise<Response> {
  const { results } = await env.DB
    .prepare('SELECT id, created_at, business_name, problems, photo_count, delivery_status FROM inquiries ORDER BY created_at DESC LIMIT 200')
    .all<{ id: string; created_at: string; business_name: string; problems: string; photo_count: number; delivery_status: string }>();
  const body = results
    .map((r) => {
      const problems = (JSON.parse(r.problems || '[]') as string[]).map((p) => getService(p)?.problem ?? p).join(', ');
      return `<tr><td class="mono">${e(r.created_at.replace('T', ' ').slice(0, 16))}</td><td>${e(r.business_name)}</td><td>${e(problems || '—')}</td><td class="mono">${r.photo_count}</td><td>${badge(r.delivery_status === 'sent' ? 'published' : r.delivery_status === 'failed' ? 'hidden' : 'draft', r.delivery_status)}</td></tr>`;
    })
    .join('');
  const content = `<h1>Messages</h1>
  <p class="muted">Delivery status only. Names, contact details, messages, and photos are not shown here; they go only to the contractor the person chose. Rows are deleted after the retention period.</p>
  ${body ? `<table><thead><tr><th>Sent (UTC)</th><th>To</th><th>What needs work</th><th>Photos</th><th>Delivery</th></tr></thead><tbody>${body}</tbody></table>` : '<p class="muted">No messages yet.</p>'}`;
  return html(page('Messages', content));
}

/* ---------------- Actions ---------------- */

async function readForm(request: Request): Promise<URLSearchParams> {
  const type = request.headers.get('Content-Type') || '';
  if (!type.startsWith('application/x-www-form-urlencoded')) return new URLSearchParams();
  const text = await request.text();
  if (text.length > 20_000) return new URLSearchParams();
  return new URLSearchParams(text);
}

async function uniqueSlug(env: Env, wanted: string, id: string): Promise<string> {
  const base = RESERVED_SLUGS.has(wanted) || isServiceCode(wanted) ? `${wanted}-co` : wanted;
  let slug = base;
  for (let i = 2; await env.DB.prepare('SELECT id FROM contractors WHERE slug = ? AND id != ?').bind(slug, id).first(); i++) slug = `${base}-${i}`;
  return slug;
}

async function actContractor(request: Request, env: Env, id: string, act: string, deps: AdminDeps): Promise<Response> {
  const now = deps.now ?? new Date();
  const nowIso = now.toISOString();
  const today = todayIso(now);
  const c = await getContractor(env.DB, id);
  if (!c) return html(page('Not found', '<h1>Contractor not found</h1>'), 404);
  const form = await readForm(request);
  const back = `/admin/contractors/${id}`;
  const fail = (message: string) => viewContractor(env, id, null, deps, message, 400);

  switch (act) {
    case 'approve': {
      const wanted = slugify(cleanLine(form.get('slug')) || c.business_name);
      if (!wanted) return fail('Enter a URL slug using letters, numbers, and dashes.');
      const slug = await uniqueSlug(env, wanted, id);
      const first = c.status !== 'approved';
      await env.DB
        .prepare(`UPDATE contractors SET status = 'approved', slug = ?, approved_on = COALESCE(approved_on, ?), reviewed_at = ?, updated_at = ? WHERE id = ?`)
        .bind(slug, today, nowIso, nowIso, id)
        .run();
      if (first) {
        const send = (async () => {
          try {
            await createEmailSender(env, deps.fetch).send({
              to: c.email,
              ...listingLive(c.contact_name, c.business_name, siteUrl(env, contractorPath(slug)), siteUrl(env, '/account/')),
              idempotencyKey: `live-${id}-${slug}`,
            });
          } catch (err) {
            console.error('[admin] listing-live email failed', err);
          }
        })();
        if (deps.waitUntil) deps.waitUntil(send);
        else await send;
      }
      return redirect(back, first ? 'approved' : 'saved');
    }
    case 'reject':
      if (c.status !== 'pending') return fail('Only pending contractors can be rejected. Use Remove for approved ones.');
      await env.DB
        .prepare(`UPDATE contractors SET status = 'rejected', reviewed_at = ?, updated_at = ?, admin_note = COALESCE(?, admin_note) WHERE id = ?`)
        .bind(nowIso, nowIso, cleanText(form.get('note')) || null, id)
        .run();
      await endAllSessions(env.DB, id);
      return redirect(back, 'rejected');
    case 'remove':
      await env.DB.prepare(`UPDATE contractors SET status = 'removed', reviewed_at = ?, updated_at = ? WHERE id = ?`).bind(nowIso, nowIso, id).run();
      await endAllSessions(env.DB, id);
      return redirect(back, 'removed');
    case 'restore':
      await env.DB.prepare(`UPDATE contractors SET status = 'pending', updated_at = ? WHERE id = ?`).bind(nowIso, id).run();
      return redirect(back, 'restored');
    case 'license-check': {
      const checked = cleanLine(form.get('checked_on'));
      if (!c.license_number) return fail('There is no license number to check.');
      if (!isIsoDate(checked) || checked > today) return fail('Enter the date you checked the license (today or earlier).');
      await env.DB.prepare('UPDATE contractors SET license_verified_on = ?, updated_at = ? WHERE id = ?').bind(checked, nowIso, id).run();
      return redirect(back, 'license-checked');
    }
    case 'license-clear':
      await env.DB.prepare('UPDATE contractors SET license_verified_on = NULL, updated_at = ? WHERE id = ?').bind(nowIso, id).run();
      return redirect(back, 'license-cleared');
    case 'edit': {
      const email = cleanLine(form.get('email')).toLowerCase();
      const phone = cleanLine(form.get('phone'));
      const websiteRaw = cleanLine(form.get('website'));
      const website = websiteRaw ? normalizeWebsite(websiteRaw) : null;
      const businessName = cleanLine(form.get('business_name'));
      const contactName = cleanLine(form.get('contact_name'));
      const description = cleanText(form.get('description'));
      if (!businessName || !contactName || description.length < LIMITS.descriptionMin) return fail('Business name, contact name, and a description are required.');
      if (!isEmail(email)) return fail('Enter a valid email address.');
      if (!isPhone(phone)) return fail('Enter a valid phone number.');
      if (websiteRaw && !website) return fail('Enter a valid website or leave it blank.');
      const taken = await env.DB.prepare('SELECT id FROM contractors WHERE email = ? AND id != ?').bind(email, id).first();
      if (taken) return fail('Another listing already uses that email address.');
      const emailChanged = email !== c.email;
      await env.DB
        .prepare(
          `UPDATE contractors SET business_name = ?, contact_name = ?, email = ?, phone = ?, website = ?, description = ?, admin_note = ?,
             email_verified_at = CASE WHEN ? THEN NULL ELSE email_verified_at END, updated_at = ? WHERE id = ?`,
        )
        .bind(businessName, contactName, email, phone, website, description, cleanText(form.get('admin_note')) || null, emailChanged ? 1 : 0, nowIso, id)
        .run();
      if (emailChanged) await endAllSessions(env.DB, id);
      return redirect(back, 'saved');
    }
    default:
      return html(page('Not found', '<h1>Unknown action</h1>'), 404);
  }
}

async function actProject(request: Request, env: Env, id: string, act: string, deps: AdminDeps): Promise<Response> {
  const now = (deps.now ?? new Date()).toISOString();
  const row = await env.DB.prepare('SELECT contractor_id FROM projects WHERE id = ?').bind(id).first<{ contractor_id: string }>();
  if (!row) return html(page('Not found', '<h1>Project not found</h1>'), 404);
  const form = await readForm(request);
  const back = request.headers.get('Referer')?.includes('/admin/projects') ? '/admin/projects' : `/admin/contractors/${row.contractor_id}`;
  if (act === 'hide') {
    await env.DB
      .prepare(`UPDATE projects SET status = 'hidden', hidden_reason = ?, updated_at = ? WHERE id = ?`)
      .bind(cleanLine(form.get('reason')).slice(0, 300) || null, now, id)
      .run();
    return redirect(back, 'hidden');
  }
  if (act === 'unhide') {
    await env.DB
      .prepare(`UPDATE projects SET status = CASE WHEN published_at IS NULL THEN 'draft' ELSE 'published' END, hidden_reason = NULL, updated_at = ? WHERE id = ? AND status = 'hidden'`)
      .bind(now, id)
      .run();
    return redirect(back, 'unhidden');
  }
  return html(page('Not found', '<h1>Unknown action</h1>'), 404);
}

/* ---------------- Router ---------------- */

export async function handleAdmin(request: Request, env: Env, deps: AdminDeps = {}): Promise<Response> {
  if (!env.ADMIN_USER || !env.ADMIN_PASSWORD) return new Response('Not Found', { status: 404 });
  if (!(await isAuthorized(request, env))) {
    return new Response('Authentication required', {
      status: 401,
      headers: { 'WWW-Authenticate': 'Basic realm="Scopit Repair admin", charset="UTF-8"', 'Cache-Control': 'no-store' },
    });
  }

  const url = new URL(request.url);
  const parts = url.pathname.replace(/^\/admin\/?/, '').split('/').filter(Boolean);
  const msg = url.searchParams.get('msg');

  try {
    if (request.method === 'GET') {
      if (parts.length === 0) return await viewDashboard(env, msg);
      if (parts[0] === 'projects' && parts.length === 1) return await viewProjects(env, msg);
      if (parts[0] === 'inquiries' && parts.length === 1) return await viewInquiries(env);
      if (parts[0] === 'contractors' && parts[1] && parts.length === 2) return await viewContractor(env, parts[1], msg, deps);
      return html(page('Not found', '<h1>Not found</h1>'), 404);
    }
    if (request.method === 'POST') {
      if (!isAllowedOrigin(request, env)) return new Response('Forbidden', { status: 403 });
      if (parts[0] === 'contractors' && parts[1] && parts[2] && parts.length === 3) return await actContractor(request, env, parts[1], parts[2], deps);
      if (parts[0] === 'projects' && parts[1] && parts[2] && parts.length === 3) return await actProject(request, env, parts[1], parts[2], deps);
      return html(page('Not found', '<h1>Not found</h1>'), 404);
    }
    return new Response('Method Not Allowed', { status: 405, headers: { Allow: 'GET, POST' } });
  } catch (err) {
    console.error('[admin] error', err);
    return html(page('Error', '<h1>Something went wrong</h1><p>Check the Functions logs in the Cloudflare dashboard.</p>'), 500);
  }
}

export { STATE_CODES, stateName };
