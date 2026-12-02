/**
 * Build-time settings on Cloudflare Pages.
 *
 * With a wrangler.toml, Cloudflare makes the file the source of truth, and
 * its docs do not promise that [vars] reach the build step. So on a
 * Cloudflare build (CF_PAGES=1) we read the matching environment's vars from
 * wrangler.toml ourselves: "production" when CF_PAGES_BRANCH is the
 * production branch (REPAIR_PRODUCTION_BRANCH, default "main"), otherwise
 * "preview". Values already in the environment win. Locally (no CF_PAGES)
 * this does nothing.
 */
import { readFileSync } from 'node:fs';
import { parse } from 'smol-toml';

/** @returns {'production' | 'preview' | null} */
export function loadBuildEnv(env = process.env) {
  if (env.CF_PAGES !== '1') return null;
  const productionBranch = env.REPAIR_PRODUCTION_BRANCH || 'main';
  const name = env.CF_PAGES_BRANCH === productionBranch ? 'production' : 'preview';
  const config = /** @type {any} */ (parse(readFileSync(new URL('../wrangler.toml', import.meta.url), 'utf8')));
  const vars = { ...(config.env?.[name]?.vars ?? {}) };
  for (const [key, value] of Object.entries(vars)) {
    if (env[key] === undefined || env[key] === '') env[key] = String(value);
  }
  return name;
}
