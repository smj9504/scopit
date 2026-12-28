import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { SCENES, SCENE_NAMES } from '../src/components/visuals/scenes';
import { splitAtVisuals, visuals } from '../src/components/visuals/schema';
import { isLive } from '../src/shared/dates';

describe('isLive', () => {
  const post = (status: string, date: string) => ({ status, date: new Date(date) });
  it('shows a published post from its date on', () => {
    expect(isLive(post('published', '2026-12-28'), '2026-12-28')).toBe(true);
    expect(isLive(post('published', '2026-12-28'), '2027-01-05')).toBe(true);
  });
  it('hides a scheduled post until its date', () => {
    expect(isLive(post('published', '2026-12-30'), '2026-12-29')).toBe(false);
  });
  it('never shows a draft', () => {
    expect(isLive(post('draft', '2020-01-01'), '2026-12-28')).toBe(false);
  });
});

const step = { icon: 'camera', title: 'A step', detail: 'What to do.' };
const steps = (id: string) => ({ id, type: 'steps', title: 'Steps', note: 'In order.', steps: [step, step, step] });

describe('visuals', () => {
  it('puts each later drawing where its marker is', () => {
    const all = visuals.parse([steps('top'), steps('later')]);
    const parts = splitAtVisuals('<p>One</p>\n<p>[[visual:later]]</p>\n<p>Two</p>', all, 'test');
    expect(parts).toHaveLength(3);
    expect(parts[1]).toMatchObject({ id: 'later' });
  });
  it('fails on an unknown, missing, or repeated marker', () => {
    const all = visuals.parse([steps('top'), steps('later')]);
    const m = (id: string) => `<p>[[visual:${id}]]</p>`;
    expect(() => splitAtVisuals(m('nope'), all, 'test')).toThrow('no drawing');
    expect(() => splitAtVisuals('<p>Text</p>', all, 'test')).toThrow('later');
    expect(() => splitAtVisuals(m('later') + m('later'), all, 'test')).toThrow('twice');
    expect(() => splitAtVisuals(m('top') + m('later'), all, 'test')).toThrow('first drawing');
  });
  it('rejects a label on a spot the scene does not have', () => {
    const label = { at: 'moon', title: 'Moon.', detail: 'Not here.' };
    expect(visuals.safeParse([{ id: 'a', type: 'scene', title: 'T', note: 'N', scene: 'kitchen-leak', labels: [label] }]).success).toBe(false);
  });
});

describe('scenes', () => {
  const file = (name: string) => fileURLToPath(new URL(`../public/scenes/${name}.jpg`, import.meta.url));
  it.each(SCENE_NAMES)('%s has both picture sizes, a description, and spots inside the picture', (name) => {
    expect(existsSync(file(name))).toBe(true);
    expect(existsSync(file(`${name}-800`))).toBe(true);
    expect(SCENES[name].alt.length).toBeGreaterThan(40);
    for (const [x, y] of Object.values(SCENES[name].spots)) {
      expect(x).toBeGreaterThanOrEqual(0);
      expect(x).toBeLessThanOrEqual(100);
      expect(y).toBeGreaterThanOrEqual(0);
      expect(y).toBeLessThanOrEqual(100);
    }
  });
});
