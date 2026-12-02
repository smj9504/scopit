/**
 * Server-rendered directory pages, read from D1 on every request so a
 * contractor's new project shows at once:
 *
 *   /contractors/                       everyone listed
 *   /contractors/<trade>/               one kind of work (e.g. /contractors/roofing/)
 *   /contractors/<slug>/                a contractor's profile and work
 *   /contractors/<slug>/work/<id>-<t>/  one project: photos, place, price
 *   /work/ and /work/<trade>/           recent projects from everyone
 *   /sitemap-directory.xml
 *
 * Only facts the contractor entered and we can show as such: no ratings,
 * reviews, or "best" claims.
 */
import type { Env } from './env';
import { siteUrl } from './env';
import { breadcrumbLd, crumbsHtml, notFoundPage, redirect, renderPage } from './page';
import {
  getPublicContractorBySlug,
  getPublicProject,
  listPublicContractors,
  listPublicProjectsFor,
  listRecentPublicProjects,
  publicProjectsByService,
  sitemapEntries,
  type DirectoryEntry,
  type PublicProjectWithOwner,
} from './store';
import { GENERAL_DISCLAIMER, PRICE_NOTE, propertyTypeLabel, stateName } from '../shared/constants';
import {
  contractorPath,
  mediaPath,
  projectPath,
  RESERVED_SLUGS,
  type PublicContractor,
  type PublicProject,
} from '../shared/directory';
import { citySlug, clip, escapeHtml as e, formatMonth, formatPhone, paragraphs, priceLabel, telHref } from '../shared/format';
import { formatDate } from '../shared/dates';
import { iconSvg } from '../shared/icons';
import { licenseLookup } from '../shared/licenses';
import { SERVICES, getService, isServiceCode, type Service } from '../shared/services';

const WORK_PER_PAGE = 24;
const REGION = 'Virginia, Maryland, and DC';

/* ---------------- Pieces ---------------- */

function tradeTags(trades: string[]): string {
  return `<ul class="tag-list">${trades.map((t) => `<li class="tag">${e(getService(t)?.label ?? t)}</li>`).join('')}</ul>`;
}

function licenseLine(c: PublicContractor): string {
  if (!c.licenseNumber || !c.licenseState) return '';
  const lookup = licenseLookup(c.licenseState);
  const check = c.licenseVerifiedOn
    ? `Checked by Scopit on ${e(formatDate(c.licenseVerifiedOn))}.`
    : 'As entered by the contractor.';
  const link = lookup ? ` <a href="${e(lookup.url)}" rel="noopener">Check it with ${e(lookup.agency)}</a>.` : '';
  return `<span class="mono">${e(c.licenseState)} license ${e(c.licenseNumber)}</span> <span class="muted">${check}${link}</span>`;
}

function areasSummary(areas: string[], max = 3): string {
  if (areas.length <= max) return areas.join(' · ');
  return `${areas.slice(0, max).join(' · ')} · +${areas.length - max} more`;
}

/** The main trade's drawing, in place of a photo, for a contractor with no projects yet. */
function noPhoto(trade: string | undefined): string {
  return `<div class="card__media card__media--empty">${trade ? iconSvg(trade, { size: 72 }) : ''}</div>`;
}

function img(src: string, alt: string, width: number, height: number, opts: { eager?: boolean; sizes?: string } = {}): string {
  return `<img src="${e(src)}" alt="${e(alt)}" width="${width}" height="${height}" ${opts.eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async"${opts.sizes ? ` sizes="${opts.sizes}"` : ''}>`;
}

function contractorCard(entry: DirectoryEntry): string {
  const c = entry.contractor;
  const media = entry.cover
    ? `<div class="card__media">${img(mediaPath(entry.cover.key), `Recent work by ${c.businessName}`, entry.cover.width, entry.cover.height)}</div>`
    : noPhoto(c.trades[0]);
  return `<li class="card" data-areas="${e(c.serviceAreas.map(citySlug).join(' '))}">
    ${media}
    <div class="card__body">
      <h2 class="card__title"><a href="${e(contractorPath(c.slug))}">${e(c.businessName)}</a></h2>
      <p class="card__meta">Based in ${e(c.baseCity)}, ${e(c.baseState)} · ${entry.projectCount ? `${entry.projectCount} ${entry.projectCount === 1 ? 'project' : 'projects'} posted` : 'No projects posted yet'}</p>
      ${tradeTags(c.trades)}
      <p class="card__areas">Serves ${e(areasSummary(c.serviceAreas))}</p>
      ${c.acceptsInsurance ? '<p class="card__flag">Works on insurance claims</p>' : ''}
    </div>
    <div class="card__actions">
      <a class="btn btn--primary btn--small" href="/message/?to=${e(c.slug)}">Send a message<span class="sr-only"> to ${e(c.businessName)}</span></a>
    </div>
  </li>`;
}

function projectCard(p: PublicProject, owner: { slug: string; businessName: string } | null, opts: { headingLevel?: 2 | 3 } = {}): string {
  const cover = p.photos[0]!;
  const price = priceLabel(p);
  const h = opts.headingLevel ?? 3;
  const href = projectPath(owner?.slug ?? '', p);
  return `<li class="card card--project">
    <div class="card__media">${img(mediaPath(cover.thumbKey), cover.caption || p.title, cover.width, cover.height)}${p.photos.length > 1 ? `<span class="card__count">${p.photos.length} photos</span>` : ''}</div>
    <div class="card__body">
      <p class="card__kicker">${e(getService(p.service)?.label ?? p.service)} · ${e(p.city)}, ${e(p.state)}</p>
      <h${h} class="card__title"><a href="${e(href)}">${e(p.title)}</a></h${h}>
      <p class="card__price"><strong>${e(price.headline)}</strong>${p.paymentType === 'insurance' ? ' <span class="muted">· insurance claim</span>' : ''}</p>
      ${owner ? `<p class="card__meta">By ${e(owner.businessName)}</p>` : ''}
    </div>
  </li>`;
}

function emptyBlock(title: string, body: string): string {
  return `<section class="block empty" aria-labelledby="empty-title"><h2 id="empty-title">${e(title)}</h2>${body}</section>`;
}

const JOIN_PITCH = `<p>Contractors: list your business and post your finished jobs with photos and prices. It’s free.</p>
<p><a class="btn" href="/for-contractors/">List your business</a></p>`;

function serviceChips(base: '/contractors/' | '/work/', current: Service | null, counts: Map<string, number>): string {
  const chips = SERVICES.filter((s) => (counts.get(s.code) ?? 0) > 0 || s.code === current?.code)
    .map(
      (s) =>
        `<li><a class="chip" href="${base}${s.code}/"${current?.code === s.code ? ' aria-current="page"' : ''}>${iconSvg(s.code, { size: 22 })}<span>${e(s.label)}</span><span class="chip__count">${counts.get(s.code) ?? 0}</span></a></li>`,
    )
    .join('');
  if (!chips) return '';
  return `<nav class="chips-nav" aria-label="Kind of work"><ul class="chips"><li><a class="chip" href="${base}"${current ? '' : ' aria-current="page"'}><span>All</span></a></li>${chips}</ul></nav>`;
}

/* ---------------- /contractors/ and /contractors/<trade>/ ---------------- */

async function directoryPage(env: Env, request: Request, service: Service | null): Promise<Response> {
  const all = await listPublicContractors(env.DB);
  const counts = new Map<string, number>();
  for (const entry of all) for (const t of entry.contractor.trades) counts.set(t, (counts.get(t) ?? 0) + 1);
  const inTrade = service ? all.filter((x) => x.contractor.trades.includes(service.code as never)) : all;

  const url = new URL(request.url);
  const cityParam = url.searchParams.get('city') || '';
  const cities = new Map<string, string>();
  for (const x of inTrade) for (const a of x.contractor.serviceAreas) cities.set(citySlug(a), a);
  const city = cities.get(cityParam) ?? null;
  const shown = city ? inTrade.filter((x) => x.contractor.serviceAreas.some((a) => citySlug(a) === cityParam)) : inTrade;

  const path = service ? `/contractors/${service.code}/` : '/contractors/';
  const crumbs = [
    { name: 'Home', path: '/' },
    { name: 'Contractors', path: '/contractors/' },
    ...(service ? [{ name: service.pros, path }] : []),
  ];
  const title = service ? `${service.pros} in ${REGION}` : `Find a repair contractor in ${REGION}`;
  const h1 = service
    ? `${e(service.pros)} <mark>who show their work</mark>`
    : 'Contractors who <mark>show their work</mark>';
  const lede = service
    ? `${e(service.blurb)} Each profile shows finished jobs with photos, the city, and about what they cost.`
    : 'Handymen, plumbers, roofers, and more. Each profile shows finished jobs with photos, the city, and about what they cost, so you can see the work before you call.';
  const description = service
    ? `${service.pros} in ${REGION} with photos of finished jobs, the city, and about what each job cost. Free to message. No paid placement.`
    : `Repair contractors in ${REGION} with photos of finished jobs and real prices: roofers, plumbers, handymen, and more. Free to message.`;

  const cityForm =
    cities.size > 1
      ? `<form class="city-filter" method="get" action="${path}" data-autosubmit>
          <label for="city" class="label">City or county</label>
          <div class="city-filter__row">
            <select class="select" id="city" name="city">
              <option value="">Anywhere</option>
              ${[...cities.entries()]
                .sort((a, b) => a[1].localeCompare(b[1]))
                .map(([slug, name]) => `<option value="${e(slug)}"${slug === cityParam ? ' selected' : ''}>${e(name)}</option>`)
                .join('')}
            </select>
            <button class="btn" type="submit" data-hide-with-js>Show</button>
          </div>
        </form>`
      : '';

  const list = shown.length
    ? `<p class="count mono" role="status">${shown.length} ${shown.length === 1 ? 'contractor' : 'contractors'}${city ? ` serving ${e(city)}` : ''}</p>
       <ol class="cards">${shown.map(contractorCard).join('')}</ol>`
    : emptyBlock(
        city
          ? `No ${service ? e(service.pros.toLowerCase()) : 'contractors'} list ${e(city)} yet`
          : service
            ? `No ${service.pros.toLowerCase()} are listed yet`
            : 'No contractors are listed yet',
        `<p>We add contractors after a short review, so the directory grows one listing at a time.${city ? ` <a href="${path}">See everyone</a>.` : ''}</p>${JOIN_PITCH}`,
      );

  const main = `<header class="page-head"><div class="container">
      ${crumbsHtml(crumbs)}
      <p class="label page-head__label">Directory · ${REGION}</p>
      <h1>${h1}</h1>
      <p class="lede">${lede}</p>
    </div></header>
    <div class="container section directory">
      <div class="directory__main">
        ${serviceChips('/contractors/', service, counts)}
        ${cityForm}
        ${list}
      </div>
      <aside class="directory__aside" aria-labelledby="how-title">
        <h2 id="how-title" class="aside-title">How this directory works</h2>
        <ul class="how">
          <li>Contractors post their own finished jobs: photos, the city, and about what the job cost.</li>
          <li>For insurance jobs, only the deductible is shown, since that is usually what the owner paid.</li>
          <li>Profiles with the most recent work come first. No paid placement, ratings, or reviews.</li>
          <li>A message you send goes only to the contractor you pick.</li>
          <li>A listing is not a recommendation. Check the license and get a written estimate before you hire.</li>
        </ul>
        <p><a href="/work/">See recent jobs and prices</a></p>
      </aside>
    </div>`;

  return renderPage(
    env,
    request,
    {
      title,
      description,
      path,
      // Thin or filtered pages stay out of search results.
      noindex: shown.length === 0 || Boolean(cityParam),
      nav: '/contractors/',
      jsonLd: [
        breadcrumbLd(env, crumbs),
        {
          '@context': 'https://schema.org',
          '@type': 'ItemList',
          name: title,
          itemListElement: shown.slice(0, 50).map((x, i) => ({
            '@type': 'ListItem',
            position: i + 1,
            url: siteUrl(env, contractorPath(x.contractor.slug)),
            name: x.contractor.businessName,
          })),
        },
      ],
    },
    main,
  );
}

/* ---------------- /contractors/<slug>/ ---------------- */

function localBusinessLd(env: Env, c: PublicContractor, cover: string | null) {
  const main = getService(c.trades[0] ?? '');
  return {
    '@context': 'https://schema.org',
    '@type': main?.schemaType ?? 'HomeAndConstructionBusiness',
    '@id': `${siteUrl(env, contractorPath(c.slug))}#business`,
    name: c.businessName,
    url: siteUrl(env, contractorPath(c.slug)),
    description: clip(c.description, 300),
    address: { '@type': 'PostalAddress', addressLocality: c.baseCity, addressRegion: c.baseState, addressCountry: 'US' },
    areaServed: c.serviceAreas.map((a) => ({ '@type': 'Place', name: a })),
    knowsAbout: c.trades.map((t) => getService(t)?.label ?? t),
    ...(c.phone ? { telephone: c.phone } : {}),
    ...(c.website ? { sameAs: [c.website] } : {}),
    ...(cover ? { image: cover } : {}),
  };
}

async function profilePage(env: Env, request: Request, slug: string): Promise<Response> {
  const found = await getPublicContractorBySlug(env.DB, slug);
  if (!found) return notFoundPage(env, request, 'contractor');
  const c = found.contractor;
  const projects = await listPublicProjectsFor(env.DB, c.id);
  const path = contractorPath(c.slug);
  const crumbs = [
    { name: 'Home', path: '/' },
    { name: 'Contractors', path: '/contractors/' },
    { name: c.businessName, path },
  ];
  const cover = projects[0]?.photos[0] ?? null;
  const coverUrl = cover ? siteUrl(env, mediaPath(cover.key)) : null;
  const trades = c.trades.map((t) => getService(t)).filter((s): s is Service => Boolean(s));
  const tradeWords = trades.map((t) => t.label.toLowerCase()).join(', ');
  const description = clip(
    `${c.businessName}, based in ${c.baseCity}, ${c.baseState}: ${tradeWords}. ${projects.length ? `${projects.length} finished ${projects.length === 1 ? 'job' : 'jobs'} with photos and prices.` : ''} Serves ${c.serviceAreas.slice(0, 4).join(', ')}.`,
    158,
  );

  const facts = [
    ['Based in', `${e(c.baseCity)}, ${e(c.baseState)}`],
    ['Serves', e(c.serviceAreas.join(' · '))],
    ['Insurance claims', c.acceptsInsurance ? 'Works on insurance claim jobs' : 'Not listed'],
    ...(c.licenseNumber ? [['License', licenseLine(c)]] : []),
    ...(c.listedOn ? [['On Scopit since', `<time datetime="${e(c.listedOn)}">${e(formatDate(c.listedOn))}</time>`]] : []),
  ] as [string, string][];

  const contact = [
    `<a class="btn btn--primary" href="/message/?to=${e(c.slug)}">Send a message</a>`,
    c.phone ? `<a class="btn" href="${e(telHref(c.phone))}">Call ${e(formatPhone(c.phone))}</a>` : '',
    c.website ? `<a class="btn" href="${e(c.website)}" rel="noopener nofollow ugc">Website</a>` : '',
  ].join('');

  const work = projects.length
    ? `<ol class="cards cards--projects">${projects.map((p) => projectCard(p, { slug: c.slug, businessName: c.businessName })).join('')}</ol>`
    : `<p class="muted">${e(c.businessName)} has not posted a project yet.</p>`;

  const main = `<header class="page-head profile-head"><div class="container">
      ${crumbsHtml(crumbs)}
      <p class="label page-head__label">${e(trades.map((t) => t.label).join(' · '))}</p>
      <h1>${e(c.businessName)}</h1>
      <p class="lede">Based in ${e(c.baseCity)}, ${e(c.baseState)}. ${projects.length ? `${projects.length} finished ${projects.length === 1 ? 'job' : 'jobs'} posted.` : ''}</p>
      <div class="btn-row profile-head__actions">${contact}</div>
    </div></header>
    <div class="container section profile">
      <div class="profile__main">
        <section aria-labelledby="work-title">
          <h2 id="work-title">Work</h2>
          ${work}
        </section>
        <section class="profile__about" aria-labelledby="about-title">
          <h2 id="about-title">About ${e(c.businessName)}</h2>
          <div class="measure">${paragraphs(c.description)}</div>
        </section>
      </div>
      <aside class="profile__aside" aria-label="Details">
        <div class="trades-drawn">${trades.map((t) => `<span class="trade-drawn">${iconSvg(t.code, { size: 40 })}<span>${e(t.label)}</span></span>`).join('')}</div>
        <dl class="facts-list">${facts.map(([k, v]) => `<div><dt class="label">${e(k)}</dt><dd>${v}</dd></div>`).join('')}</dl>
        <p class="note">${e(GENERAL_DISCLAIMER)}</p>
      </aside>
    </div>`;

  return renderPage(
    env,
    request,
    {
      title: `${c.businessName}: ${trades[0]?.label ?? 'Repairs'} in ${c.baseCity}, ${c.baseState}`,
      description,
      path,
      ogType: 'profile',
      ogImage: cover
        ? { url: coverUrl as string, width: cover.width, height: cover.height, alt: cover.caption || `Work by ${c.businessName}` }
        : undefined,
      nav: '/contractors/',
      modified: c.updatedAt,
      jsonLd: [breadcrumbLd(env, crumbs), localBusinessLd(env, c, coverUrl)],
    },
    main,
  );
}

/* ---------------- /contractors/<slug>/work/<id>-<title>/ ---------------- */

async function projectPage(env: Env, request: Request, slug: string, idPart: string): Promise<Response> {
  const id = idPart.split('-')[0] ?? '';
  if (!/^[a-z0-9]{6,16}$/.test(id)) return notFoundPage(env, request, 'project');
  const found = await getPublicContractorBySlug(env.DB, slug);
  if (!found) return notFoundPage(env, request, 'project');
  const c = found.contractor;
  const p = await getPublicProject(env.DB, c.id, id);
  if (!p) return notFoundPage(env, request, 'project');
  const path = projectPath(c.slug, p);
  if (new URL(request.url).pathname !== path) return redirect(path);

  const service = getService(p.service);
  const price = priceLabel(p);
  const place = `${p.city}, ${p.state}`;
  const crumbs = [
    { name: 'Home', path: '/' },
    { name: 'Contractors', path: '/contractors/' },
    { name: c.businessName, path: contractorPath(c.slug) },
    { name: p.title, path },
  ];
  const others = (await listPublicProjectsFor(env.DB, c.id)).filter((x) => x.id !== p.id).slice(0, 3);
  const first = p.photos[0]!;
  const shareUrl = siteUrl(env, path);

  const gallery = `<div class="gallery${p.photos.length === 1 ? ' gallery--single' : ''}" data-gallery>
    ${p.photos
      .map(
        (ph, i) =>
          `<figure class="gallery__item${i === 0 ? ' gallery__item--lead' : ''}"><a href="${e(mediaPath(ph.key))}" data-full="${e(mediaPath(ph.key))}" data-w="${ph.width}" data-h="${ph.height}">${img(i === 0 ? mediaPath(ph.key) : mediaPath(ph.thumbKey), ph.caption || `${p.title}, photo ${i + 1} of ${p.photos.length}`, ph.width, ph.height, { eager: i === 0 })}</a>${ph.caption ? `<figcaption>${e(ph.caption)}</figcaption>` : ''}</figure>`,
      )
      .join('')}
  </div>`;

  const facts = [
    ['Kind of work', e(service?.label ?? p.service)],
    ['Where', e(place)],
    ['Property', e(propertyTypeLabel(p.propertyType))],
    ...(p.completedOn ? [['Finished', e(formatMonth(p.completedOn))]] : []),
    ...(p.publishedAt ? [['Posted', `<time datetime="${e(p.publishedAt.slice(0, 10))}">${e(formatDate(p.publishedAt.slice(0, 10)))}</time>`]] : []),
  ] as [string, string][];

  const main = `<header class="page-head"><div class="container">
      ${crumbsHtml(crumbs)}
      <p class="label page-head__label">${e(service?.label ?? '')} · ${e(place)}</p>
      <h1>${e(p.title)}</h1>
    </div></header>
    <div class="container section project">
      <div class="project__main">
        ${gallery}
        <section class="project__text" aria-labelledby="job-title">
          <h2 id="job-title">The job</h2>
          <div class="measure">${paragraphs(p.description)}</div>
        </section>
      </div>
      <aside class="project__aside">
        <section class="price-box" aria-labelledby="price-title">
          <p class="label" id="price-title">${p.paymentType === 'insurance' ? 'Owner paid' : 'Cost'}</p>
          <p class="price-box__headline">${e(price.headline)}</p>
          <p class="price-box__detail">${e(price.detail)}</p>
          <p class="price-box__note">${e(PRICE_NOTE)}</p>
        </section>
        <dl class="facts-list">${facts.map(([k, v]) => `<div><dt class="label">${e(k)}</dt><dd>${v}</dd></div>`).join('')}</dl>
        <section class="by-card" aria-labelledby="by-title">
          <p class="label">Done by</p>
          <h2 id="by-title" class="by-card__name"><a href="${e(contractorPath(c.slug))}">${e(c.businessName)}</a></h2>
          <p class="muted">Based in ${e(c.baseCity)}, ${e(c.baseState)}</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="/message/?to=${e(c.slug)}&amp;ref=${e(p.id)}">Ask about a job like this</a>
          </div>
        </section>
        <div class="share" data-share data-url="${e(shareUrl)}" data-title="${e(p.title)}">
          <p class="label">Share this job</p>
          <div class="btn-row">
            <a class="btn btn--small" href="https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}" rel="noopener" target="_blank">Facebook</a>
            <button class="btn btn--small" type="button" data-copy hidden>Copy link</button>
            <button class="btn btn--small" type="button" data-native-share hidden>Share…</button>
          </div>
          <p class="share__status muted" role="status" data-share-status></p>
        </div>
      </aside>
    </div>
    ${
      others.length
        ? `<section class="container section more-work" aria-labelledby="more-title">
            <div class="section__head"><h2 id="more-title">More from ${e(c.businessName)}</h2><a href="${e(contractorPath(c.slug))}">All work</a></div>
            <ol class="cards cards--projects">${others.map((o) => projectCard(o, { slug: c.slug, businessName: c.businessName })).join('')}</ol>
          </section>`
        : ''
    }`;

  const titleTail = p.paymentType === 'insurance' ? price.headline : price.headline.replace(/^About /, 'about ');
  return renderPage(
    env,
    request,
    {
      title: clip(`${p.title} in ${place}: ${titleTail}`, 90),
      description: clip(`${service?.label ?? 'Repair'} job in ${place} by ${c.businessName}. ${price.headline}. ${p.description}`, 158),
      path,
      ogType: 'article',
      ogImage: { url: siteUrl(env, mediaPath(first.key)), width: first.width, height: first.height, alt: first.caption || p.title },
      nav: '/contractors/',
      modified: p.updatedAt,
      jsonLd: [
        breadcrumbLd(env, crumbs),
        {
          '@context': 'https://schema.org',
          '@type': 'CreativeWork',
          name: p.title,
          url: shareUrl,
          description: clip(p.description, 300),
          about: service?.label ?? p.service,
          image: p.photos.map((ph) => siteUrl(env, mediaPath(ph.key))),
          contentLocation: { '@type': 'Place', name: place, address: { '@type': 'PostalAddress', addressLocality: p.city, addressRegion: p.state, addressCountry: 'US' } },
          creator: { '@id': `${siteUrl(env, contractorPath(c.slug))}#business`, name: c.businessName },
          ...(p.publishedAt ? { datePublished: p.publishedAt.slice(0, 10) } : {}),
          dateModified: p.updatedAt.slice(0, 10),
        },
      ],
    },
    main,
  );
}

/* ---------------- /work/ and /work/<trade>/ ---------------- */

async function workPage(env: Env, request: Request, service: Service | null): Promise<Response> {
  const url = new URL(request.url);
  const page = Math.max(1, Math.min(500, Number(url.searchParams.get('page')) || 1));
  const { projects, total } = await listRecentPublicProjects(env.DB, {
    service: service?.code ?? null,
    limit: WORK_PER_PAGE,
    offset: (page - 1) * WORK_PER_PAGE,
  });
  const counts = new Map([...(await publicProjectsByService(env.DB))].map(([k, v]) => [k, v.count]));
  const last = Math.max(1, Math.ceil(total / WORK_PER_PAGE));
  const path = service ? `/work/${service.code}/` : '/work/';
  const crumbs = [
    { name: 'Home', path: '/' },
    { name: 'Recent jobs', path: '/work/' },
    ...(service ? [{ name: service.label, path }] : []),
  ];
  const title = service ? `Recent ${service.label.toLowerCase()} jobs and what they cost` : 'Recent repair jobs and what they cost';
  const description = service
    ? `Real ${service.label.toLowerCase()} jobs in ${REGION}: photos, the city, and about what each cost or the insurance deductible, posted by the contractors who did them.`
    : `Real repair jobs in ${REGION}: photos, the city, and about what each cost or the insurance deductible, posted by the contractors who did them.`;

  const pager =
    last > 1
      ? `<nav class="pager" aria-label="Pages">${page > 1 ? `<a class="btn" rel="prev" href="${path}${page > 2 ? `?page=${page - 1}` : ''}">← Newer</a>` : '<span></span>'}<span class="mono muted">Page ${page} of ${last}</span>${page < last ? `<a class="btn" rel="next" href="${path}?page=${page + 1}">Older →</a>` : '<span></span>'}</nav>`
      : '';

  const main = `<header class="page-head"><div class="container">
      ${crumbsHtml(crumbs)}
      <p class="label page-head__label">Recent jobs · ${REGION}</p>
      <h1>${service ? `${e(service.label)} jobs and <mark>what they cost</mark>` : 'Real jobs, <mark>real prices</mark>'}</h1>
      <p class="lede">Finished jobs posted by the contractors who did them. Each shows photos, the city, and about what the job cost. For insurance jobs, only the deductible is shown.</p>
    </div></header>
    <div class="container section">
      ${serviceChips('/work/', service, counts)}
      ${
        projects.length
          ? `<ol class="cards cards--projects">${projects.map((p: PublicProjectWithOwner) => projectCard(p, { slug: p.contractorSlug, businessName: p.businessName }, { headingLevel: 2 })).join('')}</ol>${pager}
             <p class="note">${e(PRICE_NOTE)}</p>`
          : emptyBlock(
              service ? `No ${service.label.toLowerCase()} jobs posted yet` : 'No jobs posted yet',
              `<p>Contractors post their finished jobs here as they complete them.</p>${JOIN_PITCH}`,
            )
      }
    </div>`;

  return renderPage(
    env,
    request,
    { title: page > 1 ? `${title}, page ${page}` : title, description, path: page > 1 ? `${path}?page=${page}` : path, noindex: projects.length === 0 || page > 1, nav: '/work/', jsonLd: [breadcrumbLd(env, crumbs)] },
    main,
  );
}

/* ---------------- Sitemap ---------------- */

export async function handleDirectorySitemap(_request: Request, env: Env): Promise<Response> {
  const { contractors, projects } = await sitemapEntries(env.DB);
  const today = new Date().toISOString().slice(0, 10);
  const day = (iso: string) => (iso || today).slice(0, 10);
  const urls: { loc: string; lastmod: string }[] = [];
  const tradeCount = new Map<string, string>();
  for (const c of contractors) {
    urls.push({ loc: siteUrl(env, contractorPath(c.slug)), lastmod: day(c.updated) });
    try {
      for (const t of JSON.parse(c.trades) as string[]) {
        if (isServiceCode(t) && (tradeCount.get(t) ?? '') < day(c.updated)) tradeCount.set(t, day(c.updated));
      }
    } catch {
      /* skip */
    }
  }
  if (contractors.length) urls.push({ loc: siteUrl(env, '/contractors/'), lastmod: [...tradeCount.values()].sort().pop() ?? today });
  for (const [t, lastmod] of tradeCount) urls.push({ loc: siteUrl(env, `/contractors/${t}/`), lastmod });
  for (const p of projects) {
    urls.push({ loc: siteUrl(env, projectPath(p.slug, p)), lastmod: day(p.updated) });
  }
  if (projects.length) {
    const byService = await publicProjectsByService(env.DB);
    urls.push({ loc: siteUrl(env, '/work/'), lastmod: [...byService.values()].map((v) => day(v.updated)).sort().pop() ?? today });
    for (const [t, v] of byService) if (isServiceCode(t)) urls.push({ loc: siteUrl(env, `/work/${t}/`), lastmod: day(v.updated) });
  }
  const body = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls
    .map((u) => `  <url><loc>${e(u.loc)}</loc><lastmod>${u.lastmod}</lastmod></url>`)
    .join('\n')}\n</urlset>\n`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8', 'Cache-Control': 'public, max-age=600' } });
}

/* ---------------- Routers ---------------- */

/** /contractors/... */
export async function handleContractors(request: Request, env: Env): Promise<Response> {
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405, headers: { Allow: 'GET, HEAD' } });
  const url = new URL(request.url);
  if (!url.pathname.endsWith('/')) return redirect(`${url.pathname}/${url.search}`);
  const parts = url.pathname.split('/').filter(Boolean).slice(1);
  try {
    if (parts.length === 0) return await directoryPage(env, request, null);
    const first = parts[0] as string;
    if (parts.length === 1 && isServiceCode(first)) return await directoryPage(env, request, getService(first) as Service);
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(first) || RESERVED_SLUGS.has(first)) return await notFoundPage(env, request);
    if (parts.length === 1) return await profilePage(env, request, first);
    if (parts.length === 3 && parts[1] === 'work') return await projectPage(env, request, first, parts[2] as string);
    return await notFoundPage(env, request);
  } catch (err) {
    console.error('[contractors] render failed', err);
    return new Response('Something went wrong. Please try again.', { status: 500, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });
  }
}

/** /work/... */
export async function handleWork(request: Request, env: Env): Promise<Response> {
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405, headers: { Allow: 'GET, HEAD' } });
  const url = new URL(request.url);
  if (!url.pathname.endsWith('/')) return redirect(`${url.pathname}/${url.search}`);
  const parts = url.pathname.split('/').filter(Boolean).slice(1);
  try {
    if (parts.length === 0) return await workPage(env, request, null);
    if (parts.length === 1 && isServiceCode(parts[0] as string)) return await workPage(env, request, getService(parts[0] as string) as Service);
    return await notFoundPage(env, request);
  } catch (err) {
    console.error('[work] render failed', err);
    return new Response('Something went wrong. Please try again.', { status: 500, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });
  }
}

export { stateName };
