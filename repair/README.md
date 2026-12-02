# Scopit Repair

Free repair guides for homeowners and building owners in Virginia, Maryland, and DC, and a directory of contractors who show their finished jobs with photos, the city, and the price. Run by Scopit. Planned address: **https://repair.scopit.work**.

This folder is a **separate site**, like `../claims`: its own `package.json`, its own Cloudflare Pages project, D1 database, and R2 bucket. It imports nothing from `../frontend`, `../backend`, or `../claims`. The look is shared with Scopit Claims (styles copied from `claims/src/styles/global.css`; Repair's brand sphere is green).

## What's on the site

| Part | URLs | How it's made |
| --- | --- | --- |
| Guides (daily column) | `/guides/`, `/guides/<slug>/`, `/topics/`, `/topics/<topic>/` | Markdown in `src/content/articles/`, static. An article goes live on its `date` ([docs/WRITING.md](docs/WRITING.md)) |
| Directory | `/contractors/`, `/contractors/<trade>/`, `/contractors/<slug>/`, `/contractors/<slug>/work/<id>-<title>/`, `/work/`, `/work/<trade>/` | Rendered by Functions from D1 on every request, inside the static `/shell/` template, so new work shows at once |
| Message a contractor | `/message/?to=<slug>[&ref=<project id>]` | Static form → `POST /api/inquiry` (multipart, photos attached to the email, not stored) |
| Contractors | `/for-contractors/`, `/for-contractors/join/`, `/account/`, `/account/project/` | Static pages → `/api/join`, `/api/sign-in`, `/api/account/*`. Sign-in by one-time email link, no passwords |
| Admin | `/admin` | One Function, Basic auth: approve contractors, check licenses, hide projects |
| Search and AI | `/sitemap.xml`, `/sitemap-directory.xml`, `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/rss.xml`, `/og/*.png` | Built, except the directory sitemap (Function) |

The repair categories (roofing, siding, water damage, plumbing, …) are one list in `src/shared/services.ts`, used for article topics, contractor trades, project types, and the "What needs work?" tiles. Each has a line drawing in `src/shared/icons.ts`. Codes are stored in D1 and used in URLs: never rename one.

## Quick start

```bash
cd repair
npm install
cp .dev.vars.example .dev.vars        # test Turnstile secret, admin password, emails printed to the terminal
npm run db:migrate:local
npm run build
npm run preview                       # http://localhost:8789 (Functions + local D1 and R2)
```

`npm run dev` (Astro only, port 4321) is enough for guides and static pages; the directory, forms, and admin need `npm run preview`. Locally, emails (including sign-in links) are printed in the terminal. `/admin` uses `ADMIN_USER` / `ADMIN_PASSWORD` from `.dev.vars`.

On Windows, run Vitest from a path that starts with an uppercase `C:` (`cd C:/Users/...`), or it can't find its runner.

## Scripts

| Script | What it does |
| --- | --- |
| `npm run ci` | Type check, tests, build, built-site checks. Run before every push. |
| `npm test` | Vitest: validation, and the whole join → project → approve → message flow on real SQL with a fake R2 |
| `npm run build` | `astro build`, then `scripts/postbuild.mjs` (sitemap, robots.txt, `_headers`, guards) |
| `npm run verify` | `scripts/verify-dist.mjs`: titles, descriptions, canonicals, one h1, links, alt text, no unfinished-content notices |
| `npm run preview` | `wrangler pages dev dist` with Functions, local D1, and local R2 |
| `npm run indexnow` | Tell Bing/IndexNow about pages changed in the last 2 days (the daily workflow runs it) |
| `npm run db:migrate:local` / `:remote` / `:preview` | Apply `migrations/` |

## How it fits together

```
repair/
├── migrations/0001_init.sql   contractors, projects, project_photos, login_tokens, sessions, inquiries, rate_events
├── functions/                 thin Cloudflare wrappers around src/server/*
├── src/
│   ├── server/                handlers (Request → Response), validation, D1 queries, auth, email, admin, SSR pages
│   ├── shared/                rules and constants used by both pages and Functions
│   ├── content/articles/      the daily guides (Markdown); legal/ for Privacy, Terms, Listing Terms
│   ├── pages/ layouts/ components/ scripts/ styles/
│   └── site.ts
├── scripts/                   postbuild, verify-dist, indexnow, build-env
└── tests/
```

Rules worth knowing:

- **What's public.** A contractor appears only when an admin approved it and the email address is confirmed. A project appears only when its contractor is public, it is published, an admin hasn't hidden it, and it has a photo. One definition: `src/shared/directory.ts`.
- **Prices.** Cash job: about what it cost (one amount or a range). Insurance job: the deductible only. `priceLabel()` in `src/shared/format.ts`.
- **Photos.** Shrunk in the browser (1600 px and a 640 px thumbnail, JPEG), which also strips GPS data. The server checks the file type by its bytes. Project photos live in R2 under `projects/<id>/` and are served at `/media/…` with a one-year cache. Homeowners' photos are attached to the email and never stored.
- **Messages** go to one contractor. Phone or email is required (at least one), plus the preferred way to be reached. Kept 180 days, then deleted.
- **No unfinished content on the live site.** Draft articles and articles dated in the future get no page, link, feed entry, or share image. Legal pages stay `noindex` until `attorneyReview: done`, with no notice on the page.

## Docs

- [docs/OPERATIONS.ko.md](docs/OPERATIONS.ko.md): 한국어 운영 요약
- [docs/DEPLOY.md](docs/DEPLOY.md): Cloudflare setup, secrets, DNS, search engines
- [docs/WRITING.md](docs/WRITING.md): writing and scheduling the daily guide
- [docs/SOURCES.md](docs/SOURCES.md): license lookups and article sources, with the date each was checked
