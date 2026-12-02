/**
 * Server-side validation for every form. Forms post flat fields whose names
 * match the form field names, so every error maps straight back to a field.
 */
import {
  CONTACT_METHODS,
  JOIN_AGREEMENTS,
  LIMITS,
  PAY_PLANS,
  PROPERTY_TYPE_CODES,
  STATE_CODES,
  type AgreementKey,
  type ContactMethodCode,
  type PayPlanCode,
  type PropertyTypeCode,
  type StateCode,
} from '../shared/constants';
import { isServiceCode, type ServiceCode } from '../shared/services';
import { US_STATES } from '../shared/us-states';
import type { FieldErrors } from './http';

export type Result<T> = { ok: true; value: T } | { ok: false; errors: FieldErrors };
type Raw = Record<string, unknown>;

const EMAIL_RE = /^[^\s@<>()[\]\\,;:"]+@[^\s@<>()[\]\\,;:"]+\.[a-z]{2,}$/i;
export const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const URL_IN_TEXT = /(https?:\/\/|www\.)/i;

/** Collapse whitespace and strip control characters from a one-line value. */
export function cleanLine(value: unknown): string {
  if (typeof value !== 'string') return '';
  // eslint-disable-next-line no-control-regex
  return value.replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/\s+/g, ' ').trim();
}

/** Keep line breaks in a multi-line value, strip other control characters. */
export function cleanText(value: unknown): string {
  if (typeof value !== 'string') return '';
  return (
    value
      .replace(/\r\n?/g, '\n')
      // eslint-disable-next-line no-control-regex
      .replace(/[\u0000-\u0008\u000b-\u001f\u007f]+/g, '')
      .replace(/[ \t]+\n/g, '\n')
      .replace(/\n{3,}/g, '\n\n')
      .trim()
  );
}

export function asArray(value: unknown): string[] {
  if (Array.isArray(value)) return value.filter((v): v is string => typeof v === 'string');
  if (typeof value === 'string' && value) return [value];
  return [];
}

export function isChecked(value: unknown): boolean {
  return value === true || value === 'yes' || value === 'on' || value === 'true' || value === '1';
}

export function isEmail(value: string): boolean {
  return value.length <= LIMITS.emailMax && EMAIL_RE.test(value);
}

export function normalizeWebsite(value: string): string | null {
  if (!value) return null;
  const withScheme = /^https?:\/\//i.test(value) ? value : `https://${value}`;
  try {
    const url = new URL(withScheme);
    if (url.protocol !== 'https:' && url.protocol !== 'http:') return null;
    if (!url.hostname.includes('.')) return null;
    return url.toString();
  } catch {
    return null;
  }
}

export function isPhone(value: string): boolean {
  const digits = value.replace(/\D/g, '');
  return value.length <= LIMITS.phoneMax && digits.length >= 10 && digits.length <= 15 && /^[\d\s()+.\-x]+$/i.test(value);
}

const PHONE_HELP = 'Enter a phone number with area code, for example 703-555-0123.';

function requireLine(raw: Raw, field: string, label: string, max: number, errors: FieldErrors): string {
  const v = cleanLine(raw[field]);
  if (!v) errors[field] = `Enter ${label}.`;
  else if (v.length > max) errors[field] = `Keep ${label} under ${max} characters.`;
  return v;
}

/** "$12,500" or "12500" → 12500. Returns NaN for anything else. */
export function parseDollars(value: unknown): number {
  const text = cleanLine(value).replace(/[$,\s]/g, '');
  if (!text) return NaN;
  if (!/^\d+(\.\d{1,2})?$/.test(text)) return NaN;
  return Math.round(Number(text));
}

/**
 * Service areas, one per line or comma-separated pairs, as "City, ST" with
 * ST in VA, MD, or DC. Returns the normalized list and an error message.
 */
export function parseServiceAreas(value: unknown): { areas: string[]; error: string | null } {
  const text = Array.isArray(value) ? value.join('\n') : typeof value === 'string' ? value : '';
  const lines = text
    .split(/\n|;/)
    .map((l) => cleanLine(l))
    .filter(Boolean);
  const areas: string[] = [];
  for (const line of lines) {
    const m = line.match(/^([A-Za-z][A-Za-z .'-]{1,50}?)\s*,?\s+(VA|MD|DC|Va|Md|Dc|va|md|dc)\.?$/);
    if (!m) {
      return { areas, error: `“${line.slice(0, 40)}” is not in the form City, ST (for example Fairfax, VA).` };
    }
    const city = (m[1] as string).replace(/\s+/g, ' ').replace(/,$/, '').trim();
    const pretty = city.replace(/\b([a-z])/g, (c) => c.toUpperCase());
    const area = `${pretty}, ${(m[2] as string).toUpperCase()}`;
    if (!areas.some((a) => a.toLowerCase() === area.toLowerCase())) areas.push(area);
  }
  if (areas.length === 0) return { areas, error: 'Add at least one city or county you work in, for example Fairfax, VA.' };
  if (areas.length > LIMITS.serviceAreasMax) return { areas, error: `List up to ${LIMITS.serviceAreasMax} areas.` };
  return { areas, error: null };
}

/* ---------------- Contractor profile (join and edit) ---------------- */

export interface ProfileInput {
  businessName: string;
  contactName: string;
  phone: string;
  showPhone: boolean;
  website: string | null;
  baseCity: string;
  baseState: string;
  serviceAreas: string[];
  trades: ServiceCode[];
  description: string;
  licenseNumber: string | null;
  licenseState: StateCode | null;
  acceptsInsurance: boolean;
}

export interface JoinInput extends ProfileInput {
  email: string;
  agreements: Record<AgreementKey, true>;
  turnstileToken: string;
}

export function validateProfile(raw: Raw, errors: FieldErrors = {}): Result<ProfileInput> {
  const businessName = requireLine(raw, 'businessName', 'your business name', LIMITS.nameMax, errors);
  const contactName = requireLine(raw, 'contactName', 'your name', LIMITS.nameMax, errors);

  const phone = cleanLine(raw.phone);
  if (!phone) errors.phone = 'Enter a phone number.';
  else if (!isPhone(phone)) errors.phone = PHONE_HELP;

  const websiteRaw = cleanLine(raw.website);
  let website: string | null = null;
  if (websiteRaw) {
    website = normalizeWebsite(websiteRaw);
    if (!website || websiteRaw.length > LIMITS.urlMax) errors.website = 'Enter a web address like example.com, or leave it blank.';
  }

  const baseCity = requireLine(raw, 'baseCity', 'the city your business is in', LIMITS.cityMax, errors);
  const baseState = cleanLine(raw.baseState).toUpperCase();
  if (!US_STATES.some((s) => s.value === baseState)) errors.baseState = 'Choose the state your business is in.';

  const { areas, error: areaError } = parseServiceAreas(raw.serviceAreas);
  if (areaError) errors.serviceAreas = areaError;

  const trades = [...new Set(asArray(raw.trades))].filter(isServiceCode);
  if (trades.length === 0) errors.trades = 'Choose at least one kind of work you do.';
  else if (trades.length > LIMITS.tradesMax) errors.trades = `Choose up to ${LIMITS.tradesMax}, the work you do most.`;

  const description = cleanText(raw.description);
  if (description.length < LIMITS.descriptionMin) {
    errors.description = `Write a short description of your business (at least ${LIMITS.descriptionMin} characters).`;
  } else if (description.length > LIMITS.descriptionMax) {
    errors.description = `Keep the description under ${LIMITS.descriptionMax} characters.`;
  } else if (URL_IN_TEXT.test(description)) {
    errors.description = 'Leave links out of the description. Use the website field instead.';
  }

  const licenseNumber = cleanLine(raw.licenseNumber);
  const licenseStateRaw = cleanLine(raw.licenseState).toUpperCase();
  let licenseState: StateCode | null = null;
  if (licenseNumber) {
    if (licenseNumber.length > LIMITS.licenseMax || !/^[A-Za-z0-9 .\-/#]+$/.test(licenseNumber)) {
      errors.licenseNumber = 'Enter the license number as it appears on your license.';
    }
    if (!(STATE_CODES as string[]).includes(licenseStateRaw)) errors.licenseState = 'Choose the state that issued the license.';
    else licenseState = licenseStateRaw as StateCode;
  }

  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    value: {
      businessName,
      contactName,
      phone,
      showPhone: isChecked(raw.showPhone),
      website,
      baseCity,
      baseState,
      serviceAreas: areas,
      trades,
      description,
      licenseNumber: licenseNumber || null,
      licenseState,
      acceptsInsurance: isChecked(raw.acceptsInsurance),
    },
  };
}

export function validateJoin(raw: Raw): Result<JoinInput> {
  const errors: FieldErrors = {};
  const email = cleanLine(raw.email).toLowerCase();
  if (!email) errors.email = 'Enter your email address.';
  else if (!isEmail(email)) errors.email = 'Enter an email address like name@example.com.';

  const agreements = {} as Record<AgreementKey, true>;
  for (const a of JOIN_AGREEMENTS) {
    if (isChecked(raw[`agree_${a.key}`])) agreements[a.key] = true;
    else errors[`agree_${a.key}`] = 'You must agree to this to be listed.';
  }

  const profile = validateProfile(raw, errors);
  if (!profile.ok) return profile;
  return {
    ok: true,
    value: { ...profile.value, email, agreements, turnstileToken: cleanLine(raw['cf-turnstile-response']) },
  };
}

/* ---------------- Projects ---------------- */

export interface ProjectInput {
  title: string;
  service: ServiceCode;
  city: string;
  state: StateCode;
  propertyType: PropertyTypeCode;
  paymentType: 'cash' | 'insurance';
  costLow: number | null;
  costHigh: number | null;
  deductible: number | null;
  description: string;
  completedOn: string | null;
}

export function validateProject(raw: Raw, today: string): Result<ProjectInput> {
  const errors: FieldErrors = {};
  const title = cleanLine(raw.title);
  if (title.length < LIMITS.projectTitleMin) errors.title = 'Give the project a short title, for example “Roof replacement after hail”.';
  else if (title.length > LIMITS.projectTitleMax) errors.title = `Keep the title under ${LIMITS.projectTitleMax} characters.`;

  const service = cleanLine(raw.service);
  if (!isServiceCode(service)) errors.service = 'Choose the kind of work.';

  const city = requireLine(raw, 'city', 'the city or county', LIMITS.cityMax, errors);
  const state = cleanLine(raw.state).toUpperCase();
  if (!(STATE_CODES as string[]).includes(state)) errors.state = 'Choose Virginia, Maryland, or DC.';

  const propertyType = cleanLine(raw.propertyType);
  if (!(PROPERTY_TYPE_CODES as string[]).includes(propertyType)) errors.propertyType = 'Choose the type of property.';

  const paymentType = cleanLine(raw.paymentType);
  let costLow: number | null = null;
  let costHigh: number | null = null;
  let deductible: number | null = null;
  if (paymentType === 'cash') {
    const low = parseDollars(raw.costLow);
    const highRaw = cleanLine(raw.costHigh);
    const high = highRaw ? parseDollars(highRaw) : NaN;
    if (!Number.isFinite(low) || low < 1 || low > LIMITS.priceMax) errors.costLow = 'Enter about what the job cost, in dollars.';
    else costLow = low;
    if (highRaw) {
      if (!Number.isFinite(high) || high > LIMITS.priceMax) errors.costHigh = 'Enter the top of the range in dollars, or leave it blank.';
      else if (costLow !== null && high <= costLow) errors.costHigh = 'The top of the range must be more than the first amount.';
      else costHigh = high;
    }
  } else if (paymentType === 'insurance') {
    const d = parseDollars(raw.deductible);
    if (!Number.isFinite(d) || d < 0 || d > 100_000) errors.deductible = 'Enter the deductible the owner paid, in dollars.';
    else deductible = d;
  } else {
    errors.paymentType = 'Choose how the job was paid for.';
  }

  const description = cleanText(raw.description);
  if (description.length < LIMITS.projectTextMin) {
    errors.description = `Say what was wrong and what you did (at least ${LIMITS.projectTextMin} characters).`;
  } else if (description.length > LIMITS.projectTextMax) {
    errors.description = `Keep it under ${LIMITS.projectTextMax} characters.`;
  } else if (URL_IN_TEXT.test(description)) {
    errors.description = 'Leave links out of the description.';
  }

  const completedRaw = cleanLine(raw.completedOn);
  let completedOn: string | null = null;
  if (completedRaw) {
    if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(completedRaw)) errors.completedOn = 'Choose the month the job was finished.';
    else if (completedRaw > today.slice(0, 7)) errors.completedOn = 'Choose a month that has already passed.';
    else if (completedRaw < '1990-01') errors.completedOn = 'Choose a more recent month.';
    else completedOn = completedRaw;
  }

  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    value: {
      title,
      service: service as ServiceCode,
      city,
      state: state as StateCode,
      propertyType: propertyType as PropertyTypeCode,
      paymentType: paymentType as 'cash' | 'insurance',
      costLow,
      costHigh,
      deductible,
      description,
      completedOn,
    },
  };
}

/* ---------------- Message to a contractor ---------------- */

export interface InquiryInput {
  contractor: string;
  /** Id of the contractor's project the person was looking at, if any. */
  ref: string | null;
  problems: ServiceCode[];
  problemOther: string | null;
  message: string;
  location: string | null;
  propertyType: PropertyTypeCode | null;
  payPlan: PayPlanCode | null;
  name: string;
  email: string | null;
  phone: string | null;
  preferredContact: ContactMethodCode;
  bestTime: string | null;
  turnstileToken: string;
}

export function validateInquiry(raw: Raw): Result<InquiryInput> {
  const errors: FieldErrors = {};
  const contractor = cleanLine(raw.contractor);
  if (!SLUG_RE.test(contractor)) errors.contractor = 'Choose a contractor from the directory first.';
  const refRaw = cleanLine(raw.ref);
  const ref = /^[a-z0-9]{6,16}$/.test(refRaw) ? refRaw : null;

  const problems = [...new Set(asArray(raw.problems))].filter(isServiceCode).slice(0, 8);
  const problemOther = cleanLine(raw.problemOther);
  if (problemOther.length > LIMITS.otherProblemMax) errors.problemOther = `Keep this under ${LIMITS.otherProblemMax} characters.`;

  const message = cleanText(raw.message);
  if (message.length < LIMITS.messageMin) errors.message = 'Tell the contractor a little about the problem.';
  else if (message.length > LIMITS.messageMax) errors.message = `Keep the message under ${LIMITS.messageMax} characters.`;

  const location = cleanLine(raw.location);
  if (location.length > 80) errors.location = 'Keep this under 80 characters.';

  const propertyTypeRaw = cleanLine(raw.propertyType);
  const propertyType = (PROPERTY_TYPE_CODES as string[]).includes(propertyTypeRaw) ? (propertyTypeRaw as PropertyTypeCode) : null;
  const payPlanRaw = cleanLine(raw.payPlan);
  const payPlan = PAY_PLANS.some((p) => p.code === payPlanRaw) ? (payPlanRaw as PayPlanCode) : null;

  const name = requireLine(raw, 'name', 'your name', LIMITS.nameMax, errors);

  const email = cleanLine(raw.email).toLowerCase();
  const phone = cleanLine(raw.phone);
  if (email && !isEmail(email)) errors.email = 'Enter an email address like name@example.com.';
  if (phone && !isPhone(phone)) errors.phone = PHONE_HELP;
  if (!email && !phone) errors.contact = 'Enter an email address or a phone number, so the contractor can reach you.';

  const preferredContact = cleanLine(raw.preferredContact);
  const method = CONTACT_METHODS.find((m) => m.code === preferredContact);
  if (!method) errors.preferredContact = 'Choose how you would like to be contacted.';
  else if (method.needs === 'email' && !email && !errors.contact) errors.email = 'Enter your email address, or choose a phone call or text.';
  else if (method.needs === 'phone' && !phone && !errors.contact) errors.phone = 'Enter your phone number, or choose email.';

  const bestTime = cleanLine(raw.bestTime);
  if (bestTime.length > LIMITS.bestTimeMax) errors.bestTime = `Keep this under ${LIMITS.bestTimeMax} characters.`;

  if (!isChecked(raw.consent)) errors.consent = 'Check the box to agree before sending.';

  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    value: {
      contractor,
      ref,
      problems,
      problemOther: problemOther || null,
      message,
      location: location || null,
      propertyType,
      payPlan,
      name,
      email: email || null,
      phone: phone || null,
      preferredContact: preferredContact as ContactMethodCode,
      bestTime: bestTime || null,
      turnstileToken: cleanLine(raw['cf-turnstile-response']),
    },
  };
}

export function validateEmailOnly(raw: Raw): Result<{ email: string; turnstileToken: string }> {
  const email = cleanLine(raw.email).toLowerCase();
  if (!email) return { ok: false, errors: { email: 'Enter your email address.' } };
  if (!isEmail(email)) return { ok: false, errors: { email: 'Enter an email address like name@example.com.' } };
  return { ok: true, value: { email, turnstileToken: cleanLine(raw['cf-turnstile-response']) } };
}
