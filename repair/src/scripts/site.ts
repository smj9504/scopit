/**
 * Small enhancements on every page (static and server-rendered):
 *   - .js on <html> (hides no-JavaScript fallbacks),
 *   - filter forms that apply as soon as a choice changes,
 *   - Copy link / Share buttons on project pages,
 *   - a full-screen photo viewer for project galleries,
 *   - "Recent jobs" strips filled from /api/recent-work.
 * Everything works without it; this only makes it smoother.
 */
document.documentElement.classList.add('js');

/* ---------- Filters that apply on change ---------- */
document.querySelectorAll<HTMLFormElement>('form[data-autosubmit]').forEach((form) => {
  form.addEventListener('change', () => form.requestSubmit());
});

/* ---------- Share ---------- */
document.querySelectorAll<HTMLElement>('[data-share]').forEach((box) => {
  const url = box.dataset.url || location.href;
  const title = box.dataset.title || document.title;
  const status = box.querySelector<HTMLElement>('[data-share-status]');
  const copy = box.querySelector<HTMLButtonElement>('[data-copy]');
  const native = box.querySelector<HTMLButtonElement>('[data-native-share]');
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(url);
        if (status) status.textContent = 'Link copied.';
      } catch {
        if (status) status.textContent = 'Could not copy. Copy the address from the address bar.';
      }
    });
  }
  if (native && typeof navigator.share === 'function') {
    native.hidden = false;
    native.addEventListener('click', () => {
      navigator.share({ title, url }).catch(() => {});
    });
  }
});

/* ---------- Photo viewer ---------- */
document.querySelectorAll<HTMLElement>('[data-gallery]').forEach((gallery) => {
  const links = [...gallery.querySelectorAll<HTMLAnchorElement>('a[data-full]')];
  if (links.length === 0 || typeof HTMLDialogElement !== 'function') return;

  const dialog = document.createElement('dialog');
  dialog.className = 'viewer';
  dialog.setAttribute('aria-label', 'Photo viewer');
  dialog.innerHTML = `<div class="viewer__frame">
      <div class="viewer__bar"><p data-caption></p><button type="button" data-close>Close</button></div>
      <img alt="" data-img>
      <div class="viewer__nav"><button type="button" data-prev>← Previous</button><button type="button" data-next>Next →</button></div>
    </div>`;
  document.body.append(dialog);
  const img = dialog.querySelector<HTMLImageElement>('[data-img]')!;
  const caption = dialog.querySelector<HTMLElement>('[data-caption]')!;
  const prev = dialog.querySelector<HTMLButtonElement>('[data-prev]')!;
  const next = dialog.querySelector<HTMLButtonElement>('[data-next]')!;
  let index = 0;
  let opener: HTMLElement | null = null;

  const show = (i: number) => {
    index = (i + links.length) % links.length;
    const link = links[index]!;
    const thumb = link.querySelector('img');
    img.src = link.dataset.full!;
    img.alt = thumb?.alt ?? '';
    caption.textContent = `${index + 1} of ${links.length}${thumb?.alt ? ` · ${thumb.alt}` : ''}`;
  };
  const multiple = links.length > 1;
  prev.hidden = !multiple;
  next.hidden = !multiple;

  links.forEach((link, i) =>
    link.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
      e.preventDefault();
      opener = link;
      show(i);
      dialog.showModal();
    }),
  );
  prev.addEventListener('click', () => show(index - 1));
  next.addEventListener('click', () => show(index + 1));
  dialog.querySelector('[data-close]')!.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog) dialog.close();
  });
  dialog.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' && multiple) show(index - 1);
    if (e.key === 'ArrowRight' && multiple) show(index + 1);
  });
  dialog.addEventListener('close', () => {
    img.removeAttribute('src');
    opener?.focus();
  });
});

/* ---------- Recent jobs strips ---------- */
interface RecentJob {
  title: string;
  path: string;
  businessName: string;
  place: string;
  service: string;
  price: string;
  paymentType: string;
  thumb: { src: string; width: number; height: number };
}

document.querySelectorAll<HTMLElement>('[data-recent-work]').forEach(async (box) => {
  const list = box.querySelector<HTMLOListElement>('ol');
  if (!list) return;
  const params = new URLSearchParams({ limit: box.dataset.limit || '6' });
  if (box.dataset.service) params.set('service', box.dataset.service);
  try {
    const res = await fetch(`/api/recent-work?${params}`, { headers: { Accept: 'application/json' } });
    if (!res.ok) return;
    const data = (await res.json()) as { projects?: RecentJob[] };
    const jobs = data.projects ?? [];
    if (jobs.length === 0) return;
    for (const job of jobs) {
      const li = document.createElement('li');
      li.className = 'card card--project';
      const media = document.createElement('div');
      media.className = 'card__media';
      const im = document.createElement('img');
      im.src = job.thumb.src;
      im.alt = job.title;
      im.width = job.thumb.width;
      im.height = job.thumb.height;
      im.loading = 'lazy';
      im.decoding = 'async';
      media.append(im);
      const body = document.createElement('div');
      body.className = 'card__body';
      const kicker = document.createElement('p');
      kicker.className = 'card__kicker';
      kicker.textContent = `${job.service} · ${job.place}`;
      const h = document.createElement('h3');
      h.className = 'card__title';
      const a = document.createElement('a');
      a.href = job.path;
      a.textContent = job.title;
      h.append(a);
      const price = document.createElement('p');
      price.className = 'card__price';
      const strong = document.createElement('strong');
      strong.textContent = job.price;
      price.append(strong);
      if (job.paymentType === 'insurance') price.append(' · insurance claim');
      const by = document.createElement('p');
      by.className = 'card__meta';
      by.textContent = `By ${job.businessName}`;
      body.append(kicker, h, price, by);
      li.append(media, body);
      list.append(li);
    }
    box.hidden = false;
  } catch {
    /* the strip stays hidden */
  }
});
