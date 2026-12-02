/**
 * Progressive form handling. Sends the form as flat JSON (keys = field
 * names) or, for forms with photos, as multipart. Shows server field errors
 * inline and in an error summary, and swaps in the success panel. Nothing is
 * stored in the browser.
 *
 * Markup contract:
 *   <form data-js-form action="/api/..." novalidate>
 *     <div data-error-summary hidden tabindex="-1"><h2>…</h2><ul></ul></div>
 *     <input id="email" name="email" aria-describedby="email-error">
 *     <p class="field__error" id="email-error"></p>
 *     … multi-value groups: <fieldset id="trades" data-multi="trades">
 *     <p class="form-status" role="status" data-status></p>
 *     <button type="submit">
 *   </form>
 *   <div data-success-for="form-id" hidden tabindex="-1">…</div>
 */

declare global {
  interface Window {
    turnstile?: { reset(widget?: string | HTMLElement): void };
  }
}

export type Fields = Record<string, string | string[]>;
export type ServerReply = { ok: boolean; message?: string; errors?: Record<string, string>; [key: string]: unknown };

export interface FormOptions {
  /** Extra checks before sending. Return field errors to block the send. */
  validate?: (form: HTMLFormElement, data: Fields) => Record<string, string>;
  /** Build a multipart body instead of JSON (forms with photos). May report progress through setStatus. */
  buildBody?: (data: Fields, setStatus: (message: string) => void) => Promise<FormData>;
  /** Override the request (method, URL). */
  request?: { method?: string; url?: string };
  /** Called with the server reply after a successful send. Return false to keep the form on screen. */
  onSuccess?: (reply: ServerReply, form: HTMLFormElement) => void | boolean | Promise<void | boolean>;
  /** Skip the Turnstile check (signed-in forms). */
  noTurnstile?: boolean;
  /** Text shown while sending. */
  sending?: string;
}

export function serialize(form: HTMLFormElement): Fields {
  const out: Fields = {};
  for (const [key, value] of new FormData(form)) {
    if (typeof value !== 'string') continue;
    const existing = out[key];
    if (existing === undefined) out[key] = value;
    else out[key] = Array.isArray(existing) ? [...existing, value] : [existing, value];
  }
  form.querySelectorAll<HTMLElement>('[data-multi]').forEach((el) => {
    const name = el.dataset.multi as string;
    const v = out[name];
    out[name] = v === undefined ? [] : Array.isArray(v) ? v : [v];
  });
  return out;
}

function fieldLabel(form: HTMLFormElement, name: string): string {
  const el = form.querySelector<HTMLElement>(`#${CSS.escape(name)}`);
  if (!el) return '';
  if (el.dataset.label) return el.dataset.label;
  if (el instanceof HTMLFieldSetElement) return el.querySelector('legend')?.textContent?.replace(/\s*\(optional\)\s*/i, '').trim() || name;
  const label = form.querySelector(`label[for="${CSS.escape(name)}"]`);
  return label?.textContent?.replace(/\s*\(optional\)\s*/i, '').trim() || name;
}

export function clearErrors(form: HTMLFormElement) {
  form.querySelectorAll<HTMLElement>('[aria-invalid="true"]').forEach((el) => el.removeAttribute('aria-invalid'));
  form.querySelectorAll<HTMLElement>('.field__error').forEach((el) => (el.textContent = ''));
  const summary = form.querySelector<HTMLElement>('[data-error-summary]');
  if (summary) {
    summary.hidden = true;
    summary.querySelector('ul')!.innerHTML = '';
  }
  setStatus(form, '');
}

export function setStatus(form: HTMLFormElement, message: string) {
  const status = form.querySelector<HTMLElement>('[data-status]');
  if (status) status.textContent = message;
}

export function showErrors(form: HTMLFormElement, errors: Record<string, string>, message?: string) {
  const summary = form.querySelector<HTMLElement>('[data-error-summary]');
  const list = summary?.querySelector('ul');
  for (const [name, text] of Object.entries(errors)) {
    const target = form.querySelector<HTMLElement>(`#${CSS.escape(name)}`);
    const errorEl = form.querySelector<HTMLElement>(`#${CSS.escape(name)}-error`);
    if (errorEl) errorEl.textContent = text;
    if (target && !(target instanceof HTMLFieldSetElement) && !target.matches('div')) target.setAttribute('aria-invalid', 'true');
    if (list) {
      const li = document.createElement('li');
      const label = fieldLabel(form, name);
      if (label) {
        const a = document.createElement('a');
        a.href = `#${name}`;
        a.textContent = `${label}: ${text}`;
        a.addEventListener('click', (e) => {
          e.preventDefault();
          focusField(form, name);
        });
        li.append(a);
      } else {
        li.textContent = text;
      }
      list.append(li);
    }
  }
  if (summary && list && list.children.length) {
    const heading = summary.querySelector('h2');
    if (heading) heading.textContent = message || 'Please fix the following:';
    summary.hidden = false;
    summary.focus();
  } else if (message) {
    setStatus(form, message);
  }
}

function focusField(form: HTMLFormElement, name: string) {
  const el = form.querySelector<HTMLElement>(`#${CSS.escape(name)}`);
  if (!el) return;
  const focusable = el.matches('input, select, textarea, button') ? el : el.querySelector<HTMLElement>('input, select, textarea, button, label.btn');
  (focusable ?? el).focus();
  el.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}

function resetTurnstile(form: HTMLFormElement) {
  const widget = form.querySelector<HTMLElement>('.cf-turnstile');
  try {
    if (widget && window.turnstile) window.turnstile.reset(widget);
  } catch {
    /* widget not rendered yet */
  }
}

/** Send JSON to an API and read the reply. Network failures become a friendly reply. */
export async function sendJson(url: string, method: string, body?: unknown): Promise<ServerReply & { status: number }> {
  try {
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: 'same-origin',
    });
    const reply = (await res.json().catch(() => ({ ok: false, message: `Something went wrong (error ${res.status}).` }))) as ServerReply;
    return { ...reply, status: res.status };
  } catch {
    return { ok: false, status: 0, message: 'We could not reach the server. Check your connection and try again.' };
  }
}

export function enhanceForm(form: HTMLFormElement, options: FormOptions = {}) {
  const submit = form.querySelector<HTMLButtonElement>('button[type="submit"]');

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (form.getAttribute('aria-busy') === 'true') return;
    clearErrors(form);
    const data = serialize(form);

    const clientErrors = options.validate?.(form, data) ?? {};
    if (!options.noTurnstile && form.querySelector('.cf-turnstile') && !data['cf-turnstile-response']) {
      clientErrors['turnstile'] = 'Please wait for the spam check to finish, then send again.';
    }
    if (Object.keys(clientErrors).length) {
      showErrors(form, clientErrors);
      return;
    }

    submit?.setAttribute('disabled', '');
    form.setAttribute('aria-busy', 'true');
    setStatus(form, options.sending ?? 'Sending…');

    let reply: ServerReply;
    try {
      const url = options.request?.url ?? form.action;
      const method = options.request?.method ?? 'POST';
      if (options.buildBody) {
        const body = await options.buildBody(data, (m) => setStatus(form, m));
        const res = await fetch(url, { method, body, headers: { Accept: 'application/json' }, credentials: 'same-origin' });
        reply = (await res.json().catch(() => ({ ok: false, message: `Something went wrong (error ${res.status}).` }))) as ServerReply;
      } else {
        reply = await sendJson(url, method, data);
      }
    } catch (err) {
      reply = {
        ok: false,
        message: err instanceof Error && err.message ? err.message : 'We could not reach the server. Check your connection and try again.',
      };
    } finally {
      submit?.removeAttribute('disabled');
      form.removeAttribute('aria-busy');
    }

    if (reply.ok) {
      setStatus(form, '');
      const keep = (await options.onSuccess?.(reply, form)) === false;
      const success = document.querySelector<HTMLElement>(`[data-success-for="${form.id}"]`);
      if (success && !keep) {
        form.hidden = true;
        success.hidden = false;
        success.focus();
      }
      return;
    }

    resetTurnstile(form);
    if (reply.errors && Object.keys(reply.errors).length) showErrors(form, reply.errors, reply.message);
    else showErrors(form, { form: reply.message || 'Something went wrong. Please try again.' }, 'We could not send this.');
  });
}
