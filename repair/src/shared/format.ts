/** Small formatting helpers shared by pages, server-rendered pages, and emails. */
import { PRICE_NOTE } from './constants';

export function escapeHtml(value: unknown): string {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/** "$12,500" from whole dollars. */
export function usd(amount: number): string {
  return `$${Math.round(amount).toLocaleString('en-US')}`;
}

export interface Price {
  paymentType: string;
  costLow: number | null;
  costHigh: number | null;
  deductible: number | null;
}

/**
 * The price line for a project. A cash job shows what the owner paid (about
 * one number, or a range). An insurance job shows only the deductible,
 * because that is usually all the owner paid.
 */
export function priceLabel(p: Price): { headline: string; detail: string } {
  if (p.paymentType === 'insurance') {
    return {
      headline: p.deductible != null ? `${usd(p.deductible)} deductible` : 'Insurance claim',
      detail: 'Insurance claim. The owner paid the deductible; insurance paid the rest.',
    };
  }
  if (p.costLow != null && p.costHigh != null && p.costHigh > p.costLow) {
    return { headline: `${usd(p.costLow)}–${usd(p.costHigh)}`, detail: 'Paid by the owner. Approximate total.' };
  }
  if (p.costLow != null) return { headline: `About ${usd(p.costLow)}`, detail: 'Paid by the owner. Approximate total.' };
  return { headline: 'Price not given', detail: '' };
}

export { PRICE_NOTE };

/** Lowercase, dash-separated, ASCII. Used for URL slugs. */
export function slugify(value: string, max = 60): string {
  return value
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/&/g, ' and ')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, max)
    .replace(/-+$/g, '');
}

/** "Fairfax, VA" → "fairfax-va", for city filters. */
export function citySlug(city: string): string {
  return slugify(city, 80);
}

/** "March 2026" from "2026-03". */
export function formatMonth(ym: string | null | undefined): string {
  if (!ym || !/^\d{4}-\d{2}$/.test(ym)) return '';
  const d = new Date(`${ym}-15T12:00:00Z`);
  return new Intl.DateTimeFormat('en-US', { timeZone: 'UTC', year: 'numeric', month: 'long' }).format(d);
}

/** Cut text at a word boundary for meta descriptions. */
export function clip(text: string, max: number): string {
  const flat = text.replace(/\s+/g, ' ').trim();
  if (flat.length <= max) return flat;
  const cut = flat.slice(0, max - 1);
  const at = cut.lastIndexOf(' ');
  return `${(at > max * 0.6 ? cut.slice(0, at) : cut).replace(/[\s,.;:–-]+$/, '')}…`;
}

/** Paragraphs from plain text: blank lines split paragraphs, single newlines become <br>. Escapes HTML. */
export function paragraphs(text: string): string {
  return text
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p) => `<p>${escapeHtml(p).replace(/\n/g, '<br>')}</p>`)
    .join('');
}

/** Display form of a phone number: (703) 555-0123 for 10 US digits, as typed otherwise. */
export function formatPhone(value: string): string {
  const digits = value.replace(/\D/g, '');
  const ten = digits.length === 11 && digits.startsWith('1') ? digits.slice(1) : digits;
  if (ten.length === 10) return `(${ten.slice(0, 3)}) ${ten.slice(3, 6)}-${ten.slice(6)}`;
  return value;
}

/** tel: link target. */
export function telHref(value: string): string {
  const digits = value.replace(/\D/g, '');
  return `tel:+${digits.length === 10 ? `1${digits}` : digits}`;
}
