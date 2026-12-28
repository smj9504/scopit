/**
 * The 3D scenes in public/scenes/, rendered by tools/scenes/. scenes.json is
 * written by its export step: what each picture shows, and where its named
 * spots are, in percent from the left and the top.
 *
 * They are computer-made pictures and every one says so on the page. On a
 * claims site a made-up picture must never pass for a photo of a real loss.
 */
import data from './scenes.json';

export interface Scene {
  alt: string;
  spots: Record<string, number[]>;
}
export type SceneName = keyof typeof data;

export const SCENES = data as Record<SceneName, Scene>;
export const SCENE_NAMES = Object.keys(data) as [SceneName, ...SceneName[]];
export const SCENE_W = 1600;
export const SCENE_H = 900;
export const SCENE_CREDIT = '3D illustration, not a photo of a real loss';

/** Position of a named spot, in percent of the picture. */
export function spotAt(scene: SceneName, spot: string): { x: number; y: number } {
  const p = SCENES[scene].spots[spot];
  if (!p || p.length < 2) throw new Error(`Scene "${scene}" has no spot "${spot}".`);
  return { x: p[0] as number, y: p[1] as number };
}
