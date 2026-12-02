import { describe, expect, it } from 'vitest';
import { parseDollars, parseServiceAreas, validateInquiry, validateJoin, validateProject } from '../src/server/validate';
import { priceLabel } from '../src/shared/format';
import { projectPath } from '../src/shared/directory';

const TODAY = '2026-12-02';

describe('service areas', () => {
  it('normalizes City, ST lines and drops duplicates', () => {
    const r = parseServiceAreas('fairfax, va\nArlington VA\nMontgomery County, MD\nWashington, DC\nFairfax, VA');
    expect(r.error).toBeNull();
    expect(r.areas).toEqual(['Fairfax, VA', 'Arlington, VA', 'Montgomery County, MD', 'Washington, DC']);
  });
  it('rejects places outside VA, MD, and DC, and free text', () => {
    expect(parseServiceAreas('Philadelphia, PA').error).toMatch(/City, ST/);
    expect(parseServiceAreas('all of northern virginia').error).toMatch(/City, ST/);
    expect(parseServiceAreas('').error).toMatch(/at least one/);
  });
});

describe('prices', () => {
  it('reads dollars with symbols and commas', () => {
    expect(parseDollars('$12,500')).toBe(12500);
    expect(parseDollars('900.50')).toBe(901);
    expect(parseDollars('about 900')).toBeNaN();
  });
  it('shows a cash job as about one amount or a range, an insurance job as the deductible only', () => {
    expect(priceLabel({ paymentType: 'cash', costLow: 14000, costHigh: null, deductible: null }).headline).toBe('About $14,000');
    expect(priceLabel({ paymentType: 'cash', costLow: 8000, costHigh: 10000, deductible: null }).headline).toBe('$8,000–$10,000');
    const ins = priceLabel({ paymentType: 'insurance', costLow: 22000, costHigh: null, deductible: 1000 });
    expect(ins.headline).toBe('$1,000 deductible');
    expect(ins.headline).not.toMatch(/22/);
  });
});

const project = {
  title: 'Roof replacement after hail',
  service: 'roofing',
  city: 'Arlington',
  state: 'VA',
  propertyType: 'home',
  paymentType: 'cash',
  costLow: '$14,000',
  description: 'Tore off two layers and replaced the whole roof with architectural shingles.',
  completedOn: '2026-10',
};

describe('projects', () => {
  it('accepts a cash job and keeps only the cash amounts', () => {
    const r = validateProject({ ...project, deductible: '500' }, TODAY);
    expect(r.ok).toBe(true);
    if (r.ok) expect(r.value).toMatchObject({ costLow: 14000, costHigh: null, deductible: null });
  });
  it('keeps only the deductible on an insurance job', () => {
    const r = validateProject({ ...project, paymentType: 'insurance', costLow: '22000', deductible: '$1,000' }, TODAY);
    expect(r.ok).toBe(true);
    if (r.ok) expect(r.value).toMatchObject({ costLow: null, costHigh: null, deductible: 1000 });
  });
  it('requires the amount that matches the payment type', () => {
    const cash = validateProject({ ...project, costLow: '' }, TODAY);
    expect(cash.ok).toBe(false);
    if (!cash.ok) expect(cash.errors.costLow).toBeTruthy();
    const ins = validateProject({ ...project, paymentType: 'insurance' }, TODAY);
    expect(ins.ok).toBe(false);
    if (!ins.ok) expect(ins.errors.deductible).toBeTruthy();
  });
  it('rejects a range whose top is not above the bottom, a future month, and links', () => {
    const r = validateProject({ ...project, costHigh: '13000', completedOn: '2027-01', description: 'See www.example.com for the full story of this job.' }, TODAY);
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors).sort()).toEqual(['completedOn', 'costHigh', 'description']);
  });
  it('builds a stable URL from the id and title', () => {
    expect(projectPath('acme-roofing', { id: 'abc123defg', title: 'Roof replacement after hail!' })).toBe(
      '/contractors/acme-roofing/work/abc123defg-roof-replacement-after-hail/',
    );
  });
});

const message = {
  contractor: 'acme-roofing',
  name: 'Jordan',
  message: 'Water is dripping from the ceiling in the upstairs hallway.',
  preferredContact: 'email',
  email: 'jordan@example.com',
  consent: 'yes',
};

describe('messages to contractors', () => {
  it('needs an email or a phone number', () => {
    const r = validateInquiry({ ...message, email: '' });
    expect(r.ok).toBe(false);
    if (!r.ok) expect(r.errors.contact).toMatch(/email address or a phone number/);
  });
  it('accepts a phone number alone when the person prefers a call or text', () => {
    const r = validateInquiry({ ...message, email: '', phone: '(703) 555-0199', preferredContact: 'text' });
    expect(r.ok).toBe(true);
    if (r.ok) expect(r.value).toMatchObject({ email: null, phone: '(703) 555-0199', preferredContact: 'text' });
  });
  it('asks for the detail that matches the preferred way', () => {
    const r = validateInquiry({ ...message, preferredContact: 'call' });
    expect(r.ok).toBe(false);
    if (!r.ok) expect(r.errors.phone).toMatch(/phone number/);
  });
  it('keeps known problems, drops unknown ones, and allows none', () => {
    const r = validateInquiry({ ...message, problems: ['roofing', 'gutters', 'spaceship'] });
    expect(r.ok && r.value.problems).toEqual(['roofing', 'gutters']);
    const none = validateInquiry(message);
    expect(none.ok && none.value.problems).toEqual([]);
  });
  it('requires consent', () => {
    const r = validateInquiry({ ...message, consent: '' });
    expect(r.ok).toBe(false);
  });
});

describe('joining', () => {
  const join = {
    businessName: 'Acme Roofing',
    contactName: 'Pat',
    email: 'PAT@Example.com',
    phone: '703-555-0100',
    baseCity: 'Fairfax',
    baseState: 'VA',
    serviceAreas: 'Fairfax, VA\nArlington, VA',
    trades: ['roofing', 'gutters'],
    description: 'Family-owned roofer in Fairfax since 2004. Repairs, replacements, and gutters.',
    agree_listingTerms: 'yes',
    agree_ownWork: 'yes',
    agree_honestPrices: 'yes',
  };
  it('accepts a complete application and lowercases the email', () => {
    const r = validateJoin(join);
    expect(r.ok).toBe(true);
    if (r.ok) expect(r.value).toMatchObject({ email: 'pat@example.com', trades: ['roofing', 'gutters'], licenseNumber: null });
  });
  it('requires every agreement, at least one trade, and the license state with a number', () => {
    const r = validateJoin({ ...join, agree_ownWork: '', trades: [], licenseNumber: '2705-123456' });
    expect(r.ok).toBe(false);
    if (!r.ok) expect(Object.keys(r.errors).sort()).toEqual(['agree_ownWork', 'licenseState', 'trades']);
  });
});
