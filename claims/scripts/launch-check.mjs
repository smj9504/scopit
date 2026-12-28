#!/usr/bin/env node
/**
 * Launch gate. Lists everything that must be resolved before Scopit Claims
 * goes live, and exits 1 while any blocker remains. Warnings do not block.
 *
 *   npm run launch-check
 *
 * Unpublished guides and notes are not built or linked, so they never block
 * launch. Only what visitors can see is checked.
 *
 * Blockers:
 *   - legal pages, or published guides, with attorney review pending
 *   - placeholder D1 database ids in wrangler.toml
 * Warnings:
 *   - guides and notes that are not published (hidden from the site)
 *   - published guides with unverified state-rule rows (those rows are hidden)
 *   - published guides and notes with neither a photo nor a picture
 *   - Cloudflare secrets that cannot be checked from the repository
 */
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'smol-toml';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const blockers = [];
const warnings = [];

function frontMatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  return m ? m[1] : '';
}
const todayEastern = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
const scheduled = [];
const field = (fm, name) => fm.match(new RegExp(`^${name}:\\s*(.+)$`, 'm'))?.[1]?.trim().replace(/^["']|["']$/g, '');

for (const collection of ['guides', 'notes', 'legal']) {
  const dir = join(ROOT, 'src/content', collection);
  for (const file of (await readdir(dir)).filter((f) => f.endsWith('.md') && !f.startsWith('_'))) {
    const text = await readFile(join(dir, file), 'utf8');
    const fm = frontMatter(text);
    const where = `src/content/${collection}/${file}`;
    const status = field(fm, 'status');
    if (status && status !== 'published') {
      warnings.push(`${where}: status is "${status}", so it is not on the site (no page, list entry, or links)`);
      continue;
    }
    if (field(fm, 'date') > todayEastern) scheduled.push(`${field(fm, 'date')}  ${where}`);
    if (field(fm, 'attorneyReview') === 'pending') blockers.push(`${where}: shown on the site but needs attorney review`);
    const unverifiedRules = (fm.match(/^\s+verified:\s*false\s*$/gm) ?? []).length;
    if (unverifiedRules) warnings.push(`${where}: ${unverifiedRules} state-rule row(s) not verified (left out of the table)`);
    if ((collection === 'guides' || collection === 'notes') && !/^(photo|figure|visuals):/m.test(fm)) {
      warnings.push(`${where}: no photo or picture (no image is shown)`);
    }
  }
}

const wrangler = await readFile(join(ROOT, 'wrangler.toml'), 'utf8');
if (/database_id = "00000000-0000-0000-0000-00000000000[01]"/.test(wrangler)) {
  blockers.push('wrangler.toml: replace the placeholder D1 database_id values (see docs/DEPLOY.md)');
}
const prodVars = parse(wrangler).env?.production?.vars ?? {};
for (const key of ['PUBLIC_TURNSTILE_SITE_KEY', 'CLAIMS_SITE', 'PUBLIC_CONTACT_EMAIL']) {
  if (!prodVars[key]) blockers.push(`wrangler.toml [env.production.vars]: ${key} is empty`);
}
if (prodVars.CLAIMS_ENV !== 'production') blockers.push('wrangler.toml [env.production.vars]: CLAIMS_ENV must be "production"');

warnings.push('Cloudflare secrets cannot be checked from here: CF_D1_API_TOKEN, CF_ACCOUNT_ID (build) and the runtime secrets in docs/DEPLOY.md section 3');

console.log('Scopit Claims launch check\n');
if (blockers.length) console.log(`BLOCKERS (${blockers.length})\n- ${blockers.join('\n- ')}\n`);
if (warnings.length) console.log(`Warnings (${warnings.length})\n- ${warnings.join('\n- ')}\n`);
if (scheduled.length) console.log(`Scheduled posts (${scheduled.length})\n- ${scheduled.sort().join('\n- ')}\n`);
console.log('Manual items are in docs/LAUNCH_CHECKLIST.md.');
if (blockers.length) {
  console.log('\nNot ready to launch.');
  process.exit(1);
}
console.log('\nNo blockers found by this script.');
