# Deploying Scopit Repair

Everything runs on Cloudflare: Pages (static files and Functions), D1 (database), R2 (project photos), Turnstile (spam check). Email goes through Resend, where `scopit.work` is already verified for Scopit Claims. `scopit.work` DNS and mail forwarding are on **Namecheap**, not Cloudflare.

Steps 1–4 were done on 2026-12-02 (D1 and R2 in ENAM, migration 0001 applied to both databases, Turnstile widget created and its site key in `wrangler.toml`). The Turnstile secret key still has to be set in step 6. The rest is still to do, once, in order. Commands run from `repair/`.

## 1. Sign in to Cloudflare

```bash
npx wrangler login
```

## 2. Database (D1)

```bash
npx wrangler d1 create scopit-repair --location enam
npx wrangler d1 create scopit-repair-preview --location enam
```

`--location enam` (Eastern North America) puts the database next to DMV visitors, like `scopit-claims`. Without it, D1 picks the region nearest to whoever runs the command, and the region can't be changed later. Directory pages query D1 on every request, so a far region slows every page.

Copy each printed `database_id` into `wrangler.toml`: the production id goes in the top `[[d1_databases]]` block **and** in `[[env.production.d1_databases]]`; the preview id in `[[env.preview.d1_databases]]`. Then:

```bash
npm run db:migrate:remote
npm run db:migrate:preview
```

## 3. Photo storage (R2)

Turn on R2 in the dashboard first (Cloudflare may ask for a payment method; the free tier covers 10 GB of storage). Then:

```bash
npx wrangler r2 bucket create scopit-repair-media --location enam
npx wrangler r2 bucket create scopit-repair-media-preview --location enam
```

As with D1, `--location enam` keeps the photos near DMV visitors; the hint only counts when a bucket name is first created.

The names already match `wrangler.toml`. The buckets stay private; photos are served by the `/media/` Function.

## 4. Spam check (Turnstile)

Dashboard → Turnstile → Add widget "scopit-repair", mode Managed, hostnames `repair.scopit.work`, `scopit-repair.pages.dev`, `localhost`. Put the **site key** (public) in both `PUBLIC_TURNSTILE_SITE_KEY` lines of `wrangler.toml`. Keep the **secret key** for step 6. A production build fails on purpose while the test key is still in place.

## 5. Pages project

Dashboard → Workers & Pages → Create → Pages → Connect to Git → this repository.

- Project name: `scopit-repair` (must match `name` in `wrangler.toml`)
- Production branch: `main`
- Root directory: `repair`
- Build command: `npm run build` · Output directory: `dist`
- Settings → Builds → Build watch paths → Include: `repair/*` (so app and claims changes don't rebuild this site)

Bindings and non-secret variables come from `wrangler.toml`.

## 6. Secrets

Set these for **production** and **preview** (Settings → Variables and Secrets, type Secret), or with `npx wrangler pages secret put NAME --project-name scopit-repair`:

| Name | Value |
| --- | --- |
| `TURNSTILE_SECRET_KEY` | from step 4 |
| `RESEND_API_KEY` | a Resend key that can send from scopit.work |
| `EMAIL_FROM` | `Scopit Repair <repair@scopit.work>` |
| `ADMIN_NOTIFY_EMAIL` | where "new contractor" notices go |
| `ADMIN_USER`, `ADMIN_PASSWORD` | for `/admin` (a long random password) |
| `IP_HASH_SALT` | any long random string |

Then redeploy (Deployments → Retry), so the Functions see them.

## 7. Domain and email address

- Pages → Custom domains → Add `repair.scopit.work`. Cloudflare shows a CNAME target (`scopit-repair.pages.dev`). Add that CNAME at **Namecheap** (Domain List → Manage → Advanced DNS), host `repair`.
- Namecheap → Domain List → Manage → Redirect Email: add `repair@scopit.work` → your inbox. Contractors and owners reply to this address.

## 8. Daily publishing

Pages → Settings → Builds → Deploy hooks → add hook "daily", branch `main`. Copy the URL into the GitHub repository secret `REPAIR_PAGES_DEPLOY_HOOK_URL`. `.github/workflows/repair-daily-publish.yml` then rebuilds every morning (about 6 a.m. Eastern), which publishes guides dated that day, and pings IndexNow. Test it with Actions → Repair daily publish → Run workflow.

## 9. Search engines, AI search, and Facebook

- **Google Search Console**: the `scopit.work` Domain property (verified 2026-08-07) already covers `repair.scopit.work`. Sitemaps → submit `https://repair.scopit.work/sitemap.xml` and `https://repair.scopit.work/sitemap-directory.xml`.
- **Bing Webmaster Tools** (also feeds ChatGPT search and Copilot): sign in, import from Google Search Console, and submit the same two sitemaps. The IndexNow key is already in `public/` and the daily workflow uses it.
- **AI crawlers**: `robots.txt` explicitly allows OAI-SearchBot, ChatGPT-User, GPTBot, Claude, Perplexity, Google-Extended, and Applebot. Cloudflare's "Block AI bots" setting only applies to domains whose DNS is on Cloudflare, so it does not affect `repair.scopit.work` while DNS stays at Namecheap. `/llms.txt` and `/llms-full.txt` describe the site for assistants.
- **Visit counts**: Cloudflare Web Analytics (free, no cookies), site `scopit.work`, shared with scopit.work and Claims; filter by host in the dashboard. The token (public) is `PUBLIC_CF_ANALYTICS_TOKEN` in `wrangler.toml`; empty turns it off. Do not also press “Enable” under the Pages project's Metrics tab, or visits are counted twice.
- **Facebook**: link previews use each page's Open Graph tags (project pages use the contractor's own first photo). After changing a page, paste its URL into the Facebook Sharing Debugger and press Scrape Again. Optional: verify the domain in Meta Business Suite and set `PUBLIC_FB_DOMAIN_VERIFICATION`.

## 10. Check it

- `https://repair.scopit.work/` loads; `/shell/` returns 404; `/contractors/` shows the empty directory.
- Join with a test email, confirm, add a project with a photo, approve it in `/admin`, send yourself a message with a photo, then remove the test listing in `/admin`.
- `https://repair.scopit.work/robots.txt`, `/sitemap.xml`, `/sitemap-directory.xml`, `/llms.txt`, `/rss.xml`.

## Moving off Cloudflare later

Handlers in `src/server/` are plain `Request → Response` functions; `functions/` only adapts them. D1 is SQLite (Turso runs the same SQL), and R2 speaks the S3 API.
