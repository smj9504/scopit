/**
 * Bindings and variables available to the Pages Functions.
 * Secrets are set with `wrangler pages secret put` or in the Cloudflare
 * dashboard, never in the repo. Local values go in .dev.vars (gitignored).
 */
import type { D1Like } from './d1';

/** The subset of the Cloudflare R2 bucket API this project uses. */
export interface R2ObjectLike {
  body: ReadableStream;
  size: number;
  httpEtag: string;
  httpMetadata?: { contentType?: string };
}
export interface R2Like {
  put(
    key: string,
    value: ArrayBuffer | Uint8Array,
    options?: { httpMetadata?: { contentType?: string; cacheControl?: string } },
  ): Promise<unknown>;
  get(key: string): Promise<R2ObjectLike | null>;
  delete(keys: string | string[]): Promise<void>;
}

/** Static files of this deployment (Pages' ASSETS binding). */
export interface AssetsLike {
  fetch(input: Request | URL | string): Promise<Response>;
}

export interface Env {
  /** D1 binding (wrangler.toml: [[d1_databases]] binding = "DB"). */
  DB: D1Like;
  /** R2 bucket for project photos (wrangler.toml: [[r2_buckets]] binding = "MEDIA"). */
  MEDIA: R2Like;
  /** Provided by Cloudflare Pages to every Function. */
  ASSETS?: AssetsLike;

  /** "production" turns on strict checks: real Turnstile and real email are required. */
  REPAIR_ENV?: string;
  /** Public origin, e.g. https://repair.scopit.work. Used in email links and Origin checks. */
  REPAIR_SITE?: string;

  TURNSTILE_SECRET_KEY?: string;

  /** "resend" (default) or "log" (local only: prints emails instead of sending). */
  EMAIL_PROVIDER?: string;
  RESEND_API_KEY?: string;
  /** "Scopit Repair <repair@scopit.work>". scopit.work is verified in Scopit's Resend account. */
  EMAIL_FROM?: string;
  /** Where new-contractor notices go. */
  ADMIN_NOTIFY_EMAIL?: string;

  /** /admin is disabled (404) unless both are set. */
  ADMIN_USER?: string;
  ADMIN_PASSWORD?: string;

  /** Random string used to hash IP addresses for rate limiting. */
  IP_HASH_SALT?: string;
}

export function isProduction(env: Pick<Env, 'REPAIR_ENV'>): boolean {
  return (env.REPAIR_ENV || '').toLowerCase() === 'production';
}

export function siteOrigin(env: Pick<Env, 'REPAIR_SITE'>): string {
  return (env.REPAIR_SITE || 'https://repair.scopit.work').replace(/\/+$/, '');
}

/** Public URL for a site path, for emails, canonical links, and Open Graph. */
export function siteUrl(env: Pick<Env, 'REPAIR_SITE'>, path: string): string {
  return `${siteOrigin(env)}${path.startsWith('/') ? path : `/${path}`}`;
}

export class ConfigError extends Error {}
