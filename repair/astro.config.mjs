// @ts-check
import { defineConfig } from 'astro/config';
import { loadBuildEnv } from './scripts/build-env.mjs';

// On Cloudflare Pages, take this environment's settings from wrangler.toml.
const cfEnvironment = loadBuildEnv();
if (cfEnvironment) console.log(`[repair] Cloudflare build: using wrangler.toml env "${cfEnvironment}"`);

/** Public origin. The site is always served from the root of its own host. */
const site = process.env.REPAIR_SITE || 'https://repair.scopit.work';

export default defineConfig({
  site,
  base: '/',
  output: 'static',
  trailingSlash: 'always',
  build: {
    format: 'directory',
    // Small CSS is inlined so the first paint needs no extra request.
    inlineStylesheets: 'always',
  },
  devToolbar: { enabled: false },
  vite: {
    build: {
      // Keep scripts as files so the Content-Security-Policy can stay strict.
      assetsInlineLimit: 0,
    },
    ssr: {
      external: ['@resvg/resvg-js'],
    },
  },
});
