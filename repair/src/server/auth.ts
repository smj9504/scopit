/**
 * Contractor sign-in: no passwords. A contractor asks for a link, we email a
 * one-time token, and the /account/verify/ page posts it back to start a
 * session. The link page needs a click (a POST from JavaScript), so email
 * scanners that open links can't use the token up.
 *
 * Tokens and session ids are random 32-byte values. Only their SHA-256
 * hashes are stored. The session cookie is HttpOnly, SameSite=Lax, and
 * Secure on https.
 */
import type { D1Like } from './d1';
import { readCookie, sha256Hex } from './http';
import { SESSION_COOKIE, SESSION_DAYS, SIGN_IN_LINK_MINUTES } from '../shared/constants';
import type { ContractorRow } from '../shared/directory';

export function randomToken(bytes = 32): string {
  const buf = crypto.getRandomValues(new Uint8Array(bytes));
  let s = '';
  for (const b of buf) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

/** Short, URL-safe, lowercase id for projects and photos (no dashes, so it can prefix a slug). */
export function shortId(length = 10): string {
  const alphabet = 'abcdefghijkmnpqrstuvwxyz23456789';
  const buf = crypto.getRandomValues(new Uint8Array(length));
  let s = '';
  for (const b of buf) s += alphabet[b % alphabet.length];
  return s;
}

export async function createLoginToken(db: D1Like, contractorId: string, now: Date): Promise<string> {
  const token = randomToken();
  const expires = new Date(now.getTime() + SIGN_IN_LINK_MINUTES * 60_000).toISOString();
  await db.batch([
    // Old links for this contractor stop working once a new one is sent.
    db.prepare('DELETE FROM login_tokens WHERE contractor_id = ? OR expires_at < ?').bind(contractorId, now.toISOString()),
    db
      .prepare('INSERT INTO login_tokens (token_hash, contractor_id, created_at, expires_at) VALUES (?, ?, ?, ?)')
      .bind(await sha256Hex(token), contractorId, now.toISOString(), expires),
  ]);
  return token;
}

/** Uses a token up. Returns the contractor id, or null if the token is unknown, used, or expired. */
export async function consumeLoginToken(db: D1Like, token: string, now: Date): Promise<string | null> {
  if (!/^[A-Za-z0-9_-]{20,100}$/.test(token)) return null;
  const hash = await sha256Hex(token);
  const row = await db
    .prepare('SELECT contractor_id, expires_at, used_at FROM login_tokens WHERE token_hash = ?')
    .bind(hash)
    .first<{ contractor_id: string; expires_at: string; used_at: string | null }>();
  if (!row || row.used_at || row.expires_at < now.toISOString()) return null;
  const res = await db
    .prepare('UPDATE login_tokens SET used_at = ? WHERE token_hash = ? AND used_at IS NULL')
    .bind(now.toISOString(), hash)
    .run();
  if (res.meta.changes === 0) return null;
  return row.contractor_id;
}

export async function createSession(db: D1Like, contractorId: string, now: Date): Promise<string> {
  const id = randomToken();
  const expires = new Date(now.getTime() + SESSION_DAYS * 24 * 60 * 60_000).toISOString();
  await db.batch([
    db.prepare('DELETE FROM sessions WHERE expires_at < ?').bind(now.toISOString()),
    db
      .prepare('INSERT INTO sessions (id_hash, contractor_id, created_at, expires_at) VALUES (?, ?, ?, ?)')
      .bind(await sha256Hex(id), contractorId, now.toISOString(), expires),
  ]);
  return id;
}

/** The signed-in contractor, or null. Removed and rejected listings can't sign in. */
export async function sessionContractor(db: D1Like, request: Request, now: Date): Promise<ContractorRow | null> {
  const id = readCookie(request, SESSION_COOKIE);
  if (!id || !/^[A-Za-z0-9_-]{20,100}$/.test(id)) return null;
  const row = await db
    .prepare(
      `SELECT c.* FROM sessions s JOIN contractors c ON c.id = s.contractor_id
        WHERE s.id_hash = ? AND s.expires_at > ? AND c.status IN ('pending', 'approved')`,
    )
    .bind(await sha256Hex(id), now.toISOString())
    .first<ContractorRow>();
  return row ?? null;
}

export async function endSession(db: D1Like, request: Request): Promise<void> {
  const id = readCookie(request, SESSION_COOKIE);
  if (!id) return;
  await db.prepare('DELETE FROM sessions WHERE id_hash = ?').bind(await sha256Hex(id)).run();
}

export async function endAllSessions(db: D1Like, contractorId: string): Promise<void> {
  await db.batch([
    db.prepare('DELETE FROM sessions WHERE contractor_id = ?').bind(contractorId),
    db.prepare('DELETE FROM login_tokens WHERE contractor_id = ?').bind(contractorId),
  ]);
}

function secureFlag(request: Request): string {
  return new URL(request.url).protocol === 'https:' ? '; Secure' : '';
}

export function sessionCookie(request: Request, value: string): string {
  return `${SESSION_COOKIE}=${encodeURIComponent(value)}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${SESSION_DAYS * 24 * 60 * 60}${secureFlag(request)}`;
}

export function clearedSessionCookie(request: Request): string {
  return `${SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0${secureFlag(request)}`;
}
