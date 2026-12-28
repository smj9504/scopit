import { describe, expect, it } from 'vitest';
import { shouldCount } from './webAnalytics';

const at = (path: string) => `https://www.scopit.work${path}`;

describe('shouldCount', () => {
  it('counts public pages', () => {
    for (const p of ['/', '/guides', '/guides/kitchen-cabinet-size-codes', '/packing-estimate', '/demo/packing/']) {
      expect(shouldCount(at(p), ''), p).toBe(true);
    }
    expect(shouldCount(at('/?utm_source=x'), 'https://www.google.com/')).toBe(true);
    expect(shouldCount(at('/guides'), at('/'))).toBe(true);
  });

  it('never runs on private pages or links with a token', () => {
    for (const p of [
      '/sign/abc123',
      '/sign-in-person/kiosk',
      '/packing-estimate/verify/abc123',
      '/packing-estimate/result/abc123',
      '/reset-password',
      '/auth/callback',
      '/login',
      '/app/customers/42',
      '/admin/users/42',
      '/guides/a/b',
    ]) {
      expect(shouldCount(at(p), ''), p).toBe(false);
    }
  });

  it('does not run when the previous page was private, since the referrer is reported', () => {
    expect(shouldCount(at('/'), at('/sign/abc123'))).toBe(false);
    expect(shouldCount(at('/'), at('/app/customers/42'))).toBe(false);
  });

  it('runs only on the live site', () => {
    expect(shouldCount('http://localhost:5173/', '')).toBe(false);
    expect(shouldCount('https://scopit-git-x.vercel.app/', '')).toBe(false);
  });
});
