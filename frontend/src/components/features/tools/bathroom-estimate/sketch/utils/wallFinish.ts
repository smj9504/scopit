/**
 * Which parts of each wall are tile and which are drywall: today (the
 * existing tile, which is demolished) and after the work (the tile to
 * install; the rest of the wall is painted).
 *
 * A wall's face is measured in inches: along the wall from its start point,
 * and up from the floor. Tile is a list of rectangles on that face. Door and
 * window openings, and the wall behind a tub or shower (its own surround,
 * priced with the fixture), are neither tile nor paint here — unless the
 * tile to install runs over the whole of a surround (a wall tiled floor to
 * ceiling): then the wall is one tile, and that surround is its tile.
 *
 * A wall drawn along a shower's glass front (a shower room closed off with a
 * wall, its door and glass on that line) is no wall there: that stretch is
 * open floor to ceiling, like an opening with nothing in it.
 */

import type { BEFixture, BEPoint, BERoom, BEWall, BEWallTileRegion } from '@/types/bathroomSketch';
import { NICHE_BOTTOM_IN, NICHE_HEIGHT_IN } from '@/types/bathroomSketch';
import { showerRoomFrontSF } from '../../showerRoom';
import { pointInPolygon } from './beRoomDetect';

export type WallFinishLayer = 'existing' | 'new';

/** A rectangle on a wall face, inches: x along the wall, y up from the floor. */
export interface FaceRect {
  x0: number;
  x1: number;
  y0: number;
  y1: number;
}

export interface WallFinishAreas {
  lengthIn: number;
  heightIn: number;
  /** The whole face. */
  grossSF: number;
  /** Doors and windows. */
  openingSF: number;
  /** Behind a tub or shower surround. */
  coveredSF: number;
  /** Of that, the surround the tile to install runs over, counted in tileSF. */
  surroundInTileSF: number;
  /** The same, by the fixture whose surround it is. */
  surroundInTile: Record<string, number>;
  /** Existing tile to take off. */
  existingTileSF: number;
  /** Tile to install. */
  tileSF: number;
  /** Drywall to paint: the face less openings, covered area and new tile. */
  paintSF: number;
}

/** Door opening height when the door doesn't say. */
export const DOOR_HEIGHT_IN = 80;
/** Window sill and opening height when the window doesn't say. */
export const WINDOW_SILL_IN = 36;
export const WINDOW_HEIGHT_IN = 48;
/** Tub rim height when the tub has no deck height. */
const TUB_RIM_IN = 15;
/** How close (px) a fixture corner must be to a wall to stand against it. */
const AGAINST_WALL_PX = 18;
/** How far (inches) tile may stop short of a surround's edge and still run over it: regions are kept to a tenth. */
const RUNS_OVER_SLACK_IN = 0.5;

const round1 = (n: number) => Math.round(n * 10) / 10;

export const wallLengthIn = (wall: BEWall, pixelsPerFoot: number): number =>
  (Math.hypot(wall.end.x - wall.start.x, wall.end.y - wall.start.y) / pixelsPerFoot) * 12;

let regionCounter = 0;
export const newRegionId = (): string => {
  regionCounter += 1;
  return `wr_${Date.now().toString(36)}_${regionCounter}`;
};

/** A region over the whole face. */
export const fullWallRegion = (lengthIn: number, heightIn: number): BEWallTileRegion => ({
  id: newRegionId(), startIn: 0, endIn: round1(lengthIn), bottomIn: 0, topIn: heightIn,
});

/** Tile from the floor up to `topIn`, the whole length of the wall. */
export const wainscotRegion = (lengthIn: number, topIn: number): BEWallTileRegion => ({
  id: newRegionId(), startIn: 0, endIn: round1(lengthIn), bottomIn: 0, topIn,
});

/**
 * The wall's tile on one layer, clipped to the wall as it is now (it may have
 * been shortened since). Walls saved before regions existed are read from
 * their older fields: `finish: 'tile'` is the whole wall, and an existing tile
 * band runs the whole length between its two heights.
 */
export function wallTileRegions(wall: BEWall, layer: WallFinishLayer, pixelsPerFoot: number): BEWallTileRegion[] {
  const lengthIn = wallLengthIn(wall, pixelsPerFoot);
  const heightIn = wall.heightInches;
  const stored = layer === 'existing' ? wall.existingTileRegions : wall.tileRegions;

  let regions: BEWallTileRegion[];
  if (stored) {
    regions = stored;
  } else if (layer === 'new') {
    regions = wall.finish === 'tile' ? [{ id: 'legacy-new', startIn: 0, endIn: lengthIn, bottomIn: 0, topIn: heightIn }] : [];
  } else if (wall.existingFinish === 'tile') {
    const from = wall.existingTileFromInches ?? 0;
    const to = wall.existingTileToInches;
    // Neither height given (or both 0) means the full wall height
    const top = to === undefined || (to === 0 && from === 0) ? heightIn : to;
    regions = [{ id: 'legacy-existing', startIn: 0, endIn: lengthIn, bottomIn: from, topIn: top }];
  } else {
    regions = [];
  }

  return regions
    .map((r) => ({
      ...r,
      startIn: Math.max(0, Math.min(r.startIn, r.endIn)),
      endIn: Math.min(lengthIn, Math.max(r.startIn, r.endIn)),
      bottomIn: Math.max(0, Math.min(r.bottomIn, r.topIn)),
      topIn: Math.min(heightIn, Math.max(r.bottomIn, r.topIn)),
    }))
    .filter((r) => r.endIn - r.startIn > 0.01 && r.topIn - r.bottomIn > 0.01);
}

export const regionRect = (r: BEWallTileRegion): FaceRect => ({ x0: r.startIn, x1: r.endIn, y0: r.bottomIn, y1: r.topIn });

/** Square inches covered by `include` and by none of `exclude`, overlaps counted once. */
export function coveredArea(include: FaceRect[], exclude: FaceRect[] = []): number {
  if (!include.length) return 0;
  const all = include.concat(exclude);
  const xs = Array.from(new Set(all.flatMap((r) => [r.x0, r.x1]))).sort((a, b) => a - b);
  const ys = Array.from(new Set(all.flatMap((r) => [r.y0, r.y1]))).sort((a, b) => a - b);
  const inside = (r: FaceRect, x: number, y: number) => x > r.x0 && x < r.x1 && y > r.y0 && y < r.y1;
  let area = 0;
  for (let i = 0; i < xs.length - 1; i++) {
    const x = (xs[i] + xs[i + 1]) / 2;
    for (let j = 0; j < ys.length - 1; j++) {
      const y = (ys[j] + ys[j + 1]) / 2;
      if (include.some((r) => inside(r, x, y)) && !exclude.some((r) => inside(r, x, y))) {
        area += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j]);
      }
    }
  }
  return area;
}

/** Where a plan point falls along the wall (inches from its start) and how far off it is (px). */
function alongWall(wall: BEWall, p: BEPoint, pixelsPerFoot: number) {
  const dx = wall.end.x - wall.start.x;
  const dy = wall.end.y - wall.start.y;
  const len = Math.hypot(dx, dy) || 1;
  const t = ((p.x - wall.start.x) * dx + (p.y - wall.start.y) * dy) / len;
  const off = Math.abs((p.x - wall.start.x) * dy - (p.y - wall.start.y) * dx) / len;
  // To a hundredth of an inch, so a corner on the wall's end reads as 0, not 2e-15
  const alongIn = Math.round((t / pixelsPerFoot) * 1200) / 100;
  return { alongIn, offPx: off, lenPx: len, tPx: t };
}

/** A point of a fixture given in its own frame (px from its centre, before it's turned). */
function fixturePoint(fix: BEFixture, lx: number, ly: number): BEPoint {
  const rad = ((fix.rotation || 0) * Math.PI) / 180;
  const cos = Math.cos(rad);
  const sin = Math.sin(rad);
  return { x: fix.position.x + lx * cos - ly * sin, y: fix.position.y + lx * sin + ly * cos };
}

function fixtureCorners(fix: BEFixture, pixelsPerFoot: number): BEPoint[] {
  const hw = ((fix.dimensions.width / 12) * pixelsPerFoot) / 2;
  const hh = ((fix.dimensions.height / 12) * pixelsPerFoot) / 2;
  return [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]].map(([x, y]) => fixturePoint(fix, x, y));
}

export interface WallOpening {
  rect: FaceRect;
  fixture: BEFixture;
}

/**
 * Door and window openings in this wall. The part of the plan symbol in the
 * wall is a door's closed panel (its bottom edge — the door swings off it)
 * or a window's middle line. It's in the wall it's tied to, and in any wall
 * that edge lies along: two rooms' walls drawn one on the other (the
 * bathroom's and the room off it) are one wall, cut through by the opening,
 * each as far as it reaches.
 */
export function wallOpeningsOf(wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): WallOpening[] {
  const openings: WallOpening[] = [];
  for (const fix of fixtures) {
    if (fix.type !== 'door' && fix.type !== 'window') continue;
    const hw = ((fix.dimensions.width / 12) * pixelsPerFoot) / 2;
    const ly = fix.type === 'door' ? ((fix.dimensions.height / 12) * pixelsPerFoot) / 2 : 0;
    const ends = [fixturePoint(fix, -hw, ly), fixturePoint(fix, hw, ly)].map((p) => alongWall(wall, p, pixelsPerFoot));
    const along = ends.every((a) => a.offPx <= AGAINST_WALL_PX / 2)
      && Math.min(Math.max(ends[0].tPx, ends[1].tPx), ends[0].lenPx) - Math.max(Math.min(ends[0].tPx, ends[1].tPx), 0) > 1;
    if (fix.wallId !== wall.id && !along) continue;
    const p = fix.properties || {};
    const y0 = fix.type === 'door' ? 0 : (p.sillHeightIn ?? WINDOW_SILL_IN);
    const y1 = fix.type === 'door'
      ? (p.openingHeightIn ?? DOOR_HEIGHT_IN)
      : y0 + (p.openingHeightIn ?? WINDOW_HEIGHT_IN);
    // As far as this wall reaches
    const lenIn = (ends[0].lenPx / pixelsPerFoot) * 12;
    const xs = ends.map((a) => a.alongIn);
    const x0 = Math.max(0, Math.min(...xs));
    const x1 = Math.min(lenIn, Math.max(...xs));
    if (x1 - x0 <= 0.01) continue;
    openings.push({ rect: { x0, x1, y0, y1 }, fixture: fix });
  }
  // A shower's glass front along it: open floor to ceiling
  for (const { x0, x1, fixture } of showerGlassFrontSpans(wall, fixtures, pixelsPerFoot)) {
    openings.push({ rect: { x0, x1, y0: 0, y1: wall.heightInches }, fixture });
  }
  return openings;
}

/** An opening that's a shower's glass front: no jambs, no casing, no wall above */
export const isShowerGlassFront = (o: { fixture: BEFixture }): boolean => o.fixture.type === 'shower';

/** A shower whose front is glass across (a door and its panels): any but a neo-angle one */
const hasGlassFront = (fix: BEFixture): boolean => {
  if (fix.type !== 'shower') return false;
  const layout = fix.properties.showerLayout ?? 'alcove';
  return layout !== 'neo_angle' && layout !== 'neo_angle_right';
};

/**
 * Whether a door or an opening stands on the shower's front line, 6" of it
 * along the front at least: a shower room, its front a wall with its door in
 * that (showerFrontOpening), not glass across.
 */
function doorAlongFront(shower: BEFixture, fixtures: BEFixture[], pixelsPerFoot: number): boolean {
  const [, , se, sw] = fixtureCorners(shower, pixelsPerFoot);
  const front = { start: sw, end: se };
  const lenPx = Math.hypot(se.x - sw.x, se.y - sw.y);
  return fixtures.some((d) => {
    if (d.type !== 'door') return false;
    const hw = ((d.dimensions.width / 12) * pixelsPerFoot) / 2;
    const hh = ((d.dimensions.height / 12) * pixelsPerFoot) / 2;
    const ends = [fixturePoint(d, -hw, hh), fixturePoint(d, hw, hh)].map((pt) => alongLine(front, pt));
    if (ends.some((e) => e.offPx > AGAINST_WALL_PX * 1.5)) return false;
    const lo = Math.max(0, Math.min(ends[0].tPx, ends[1].tPx));
    const hi = Math.min(lenPx, Math.max(ends[0].tPx, ends[1].tPx));
    return ((hi - lo) / pixelsPerFoot) * 12 >= 6;
  });
}

/** Where a point falls along a line (px from its start) and how far off it it is */
function alongLine(line: { start: BEPoint; end: BEPoint }, p: BEPoint) {
  const dx = line.end.x - line.start.x;
  const dy = line.end.y - line.start.y;
  const len = Math.hypot(dx, dy) || 1;
  return {
    tPx: ((p.x - line.start.x) * dx + (p.y - line.start.y) * dy) / len,
    offPx: Math.abs((p.x - line.start.x) * dy - (p.y - line.start.y) * dx) / len,
  };
}

/**
 * The stretches of a line (a wall, or a room's edge) that are a shower's glass
 * front: a shower whose front stands along it (both its front corners within
 * a few inches of it), and no door in that line (that'd be a shower room's
 * entry, the rest of the front a wall). Inches along the line from its start,
 * as far as it reaches.
 */
export function showerGlassFrontSpans(
  line: { start: BEPoint; end: BEPoint }, fixtures: BEFixture[], pixelsPerFoot: number,
): { x0: number; x1: number; fixture: BEFixture }[] {
  const lenPx = Math.hypot(line.end.x - line.start.x, line.end.y - line.start.y);
  if (lenPx < 1) return [];
  const spans: { x0: number; x1: number; fixture: BEFixture }[] = [];
  for (const fix of fixtures) {
    if (!hasGlassFront(fix)) continue;
    const [, , se, sw] = fixtureCorners(fix, pixelsPerFoot);
    const ends = [sw, se].map((pt) => alongLine(line, pt));
    if (ends.some((e) => e.offPx > AGAINST_WALL_PX)) continue;
    const lo = Math.max(0, Math.min(ends[0].tPx, ends[1].tPx));
    const hi = Math.min(lenPx, Math.max(ends[0].tPx, ends[1].tPx));
    const x0 = Math.round((lo / pixelsPerFoot) * 1200) / 100;
    const x1 = Math.round((hi / pixelsPerFoot) * 1200) / 100;
    if (x1 - x0 <= 1) continue;
    if (doorAlongFront(fix, fixtures, pixelsPerFoot)) continue;
    spans.push({ x0, x1, fixture: fix });
  }
  return spans;
}

/**
 * Niches in this wall: each niche whose back (its top edge on the plan, north
 * in its own frame) lies along the wall's line, its opening from its bottom up
 * its height, as far along as this wall reaches.
 */
export function wallNichesOf(wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): WallOpening[] {
  const niches: WallOpening[] = [];
  for (const fix of fixtures) {
    if (fix.type !== 'niche') continue;
    const hw = ((fix.dimensions.width / 12) * pixelsPerFoot) / 2;
    const hh = ((fix.dimensions.height / 12) * pixelsPerFoot) / 2;
    const ends = [fixturePoint(fix, -hw, -hh), fixturePoint(fix, hw, -hh)].map((p) => alongWall(wall, p, pixelsPerFoot));
    if (!ends.every((a) => a.offPx <= AGAINST_WALL_PX)) continue;
    const lenIn = (ends[0].lenPx / pixelsPerFoot) * 12;
    const xs = ends.map((a) => a.alongIn);
    const x0 = Math.max(0, Math.min(...xs));
    const x1 = Math.min(lenIn, Math.max(...xs));
    if (x1 - x0 <= 1) continue;
    const y0 = Math.min(fix.properties.nicheBottom ?? NICHE_BOTTOM_IN, wall.heightInches);
    const y1 = Math.min(y0 + (fix.properties.nicheHeight ?? NICHE_HEIGHT_IN), wall.heightInches);
    if (y1 - y0 <= 0.01) continue;
    niches.push({ rect: { x0, x1, y0, y1 }, fixture: fix });
  }
  return niches;
}

/**
 * The niches set in a tub's or a shower's walls: each one whose middle is in
 * its footprint on the plan, give or take 2" (a niche is drawn on its wall's
 * face, just where the tub or shower stands against it).
 */
export function nichesIn(host: BEFixture, fixtures: BEFixture[], pixelsPerFoot: number): BEFixture[] {
  const rad = ((host.rotation || 0) * Math.PI) / 180;
  const margin = pixelsPerFoot / 6;
  const hw = ((host.dimensions.width / 12) * pixelsPerFoot) / 2 + margin;
  const hh = ((host.dimensions.height / 12) * pixelsPerFoot) / 2 + margin;
  return fixtures.filter((f) => {
    if (f.type !== 'niche') return false;
    const dx = f.position.x - host.position.x;
    const dy = f.position.y - host.position.y;
    const lx = dx * Math.cos(rad) + dy * Math.sin(rad);
    const ly = -dx * Math.sin(rad) + dy * Math.cos(rad);
    return Math.abs(lx) <= hw && Math.abs(ly) <= hh;
  });
}

/**
 * A shower's own niche count, priced with the shower: none once niches are
 * drawn in its walls, each of those then a niche of its own on the estimate.
 */
export const showerNicheCount = (shower: BEFixture, fixtures: BEFixture[], pixelsPerFoot: number): number =>
  (nichesIn(shower, fixtures, pixelsPerFoot).length ? 0 : (shower.properties.nicheCount ?? 0));

/**
 * A strip of wall drawn along a wall (drywall repair, insulation): its area up
 * to its height, less the doors, openings and windows in that stretch of the
 * wall. A strip along no wall is its whole length times its height.
 */
export function wallStripAreaSF(
  line: BEPoint[], heightIn: number, walls: BEWall[], fixtures: BEFixture[], pixelsPerFoot: number,
): number {
  const [p, q] = line;
  const gross = ((Math.hypot(q.x - p.x, q.y - p.y) / pixelsPerFoot) * 12 * heightIn) / 144;
  const onLine = (w: BEWall) => [p, q].map((pt) => alongWall(w, pt, pixelsPerFoot));
  const wall = walls.find((w) => onLine(w)
    .every((a) => a.offPx <= AGAINST_WALL_PX && a.tPx >= -AGAINST_WALL_PX && a.tPx <= a.lenPx + AGAINST_WALL_PX))
    // Along walls in line, past one's end into the next (a split wall): the
    // strip's own line, its doors and windows those in it
    ?? (walls.some((w) => onLine(w).every((a) => a.offPx <= AGAINST_WALL_PX))
      ? { id: '', start: p, end: q, thickness: 0, heightInches: heightIn }
      : undefined);
  if (!wall) return Math.round(gross * 100) / 100;
  const [a0, a1] = [p, q].map((pt) => alongWall(wall, pt, pixelsPerFoot).alongIn).sort((x, y) => x - y);
  const holes = wallOpeningsOf(wall, fixtures, pixelsPerFoot).map((o) => o.rect);
  return Math.round((coveredArea([{ x0: a0, x1: a1, y0: 0, y1: heightIn }], holes) / 144) * 100) / 100;
}

/**
 * A shower in its own room: its front stands against a wall with a door's
 * opening in it (the door's slab or none). Its glass door hangs in the
 * opening, and the wall either side is its front, tiled on the inside.
 */
export interface ShowerFrontOpening {
  /** The opening's stretch of the front, as fractions of the shower's width from its left */
  span: [number, number];
  widthIn: number;
  heightIn: number;
  wallId: string;
  openingId: string;
}

export function showerFrontOpening(
  shower: BEFixture, walls: BEWall[], fixtures: BEFixture[], pixelsPerFoot: number,
): ShowerFrontOpening | null {
  if (shower.type !== 'shower') return null;
  const layout = shower.properties.showerLayout ?? 'alcove';
  if (layout === 'neo_angle' || layout === 'neo_angle_right') return null;
  const hw = ((shower.dimensions.width / 12) * pixelsPerFoot) / 2;
  const hh = ((shower.dimensions.height / 12) * pixelsPerFoot) / 2;
  const front = [fixturePoint(shower, -hw, hh), fixturePoint(shower, hw, hh)];
  const doors = fixtures.filter((f) => f.type === 'door');
  if (!doors.length) return null;
  for (const wall of walls) {
    const [l, r] = front.map((p) => alongWall(wall, p, pixelsPerFoot));
    if (!([l, r].every((a) => a.offPx <= AGAINST_WALL_PX)) || Math.abs(r.alongIn - l.alongIn) < 1) continue;
    // Along this wall for part of its width at least: a wall split under the
    // front (utils/wallSplit) has the door in one piece or across both
    const lenIn = wallLengthIn(wall, pixelsPerFoot);
    const frontLo = Math.min(l.alongIn, r.alongIn);
    const frontHi = Math.max(l.alongIn, r.alongIn);
    if (Math.min(frontHi, lenIn) - Math.max(frontLo, 0) < 1) continue;
    for (const o of wallOpeningsOf(wall, doors, pixelsPerFoot)) {
      // The opening's whole width, past this wall's end too if it runs on into the next piece
      const dhw = ((o.fixture.dimensions.width / 12) * pixelsPerFoot) / 2;
      const dhh = ((o.fixture.dimensions.height / 12) * pixelsPerFoot) / 2;
      const ends = [fixturePoint(o.fixture, -dhw, dhh), fixturePoint(o.fixture, dhw, dhh)]
        .map((p) => alongWall(wall, p, pixelsPerFoot).alongIn);
      const lo = Math.max(frontLo, Math.min(...ends));
      const hi = Math.min(frontHi, Math.max(...ends));
      if (hi - lo < 6) continue;
      const frac = (x: number) => (x - l.alongIn) / (r.alongIn - l.alongIn);
      const [s, e] = [frac(lo), frac(hi)].sort((a, b) => a - b);
      return {
        span: [Math.max(0, s), Math.min(1, e)],
        widthIn: Math.round((hi - lo) * 100) / 100,
        heightIn: o.rect.y1 - o.rect.y0,
        wallId: wall.id,
        openingId: o.fixture.id,
      };
    }
  }
  return null;
}

/**
 * Tiled walls a shower can have: its back and sides, and in its own room the
 * wall with its door's opening too (the 4th), tiled inside either side of
 * the opening and round it. Without that room there's no 4th: the front is glass.
 */
export const SHOWER_ROOM_WALLS = 4;

export function showerFrontTiled(
  shower: BEFixture, walls: BEWall[], fixtures: BEFixture[], pixelsPerFoot: number,
): boolean {
  return (shower.properties.showerWallCount ?? 3) >= SHOWER_ROOM_WALLS
    && (shower.properties.showerWallMaterial ?? 'tile') === 'tile'
    && !!showerFrontOpening(shower, walls, fixtures, pixelsPerFoot);
}

/**
 * The SF of a shower room's front tiled inside (4 tiled walls): either side
 * of its opening and round it, as the estimate prices it (the opening's size
 * to the inch, as the sketch sends it). 0 unless the front is tiled.
 */
export function showerFrontTileSF(
  shower: BEFixture, walls: BEWall[], fixtures: BEFixture[], pixelsPerFoot: number,
): number {
  if (!showerFrontTiled(shower, walls, fixtures, pixelsPerFoot)) return 0;
  const opening = showerFrontOpening(shower, walls, fixtures, pixelsPerFoot)!;
  return showerRoomFrontSF({
    width_in: shower.dimensions.width,
    tile_height_in: shower.properties.showerTileHeight ?? 96,
    front_opening_in: Math.round(opening.widthIn),
    front_opening_height_in: Math.round(opening.heightIn),
    front_tiled: true,
    layout: shower.properties.showerLayout ?? 'alcove',
  });
}

export interface ShowerFrontTile {
  /** The front's stretch of this wall, up to the shower's tile height (the opening not taken out) */
  rect: FaceRect;
  fixture: BEFixture;
}

/**
 * A shower room's front tiled inside (4 tiled walls): the stretch of this wall
 * its front stands along, on the shower's face of the wall, which needn't be
 * the face toward the wall's room (a shower room cut off the bathroom).
 * `walls`: all the plan's, so a wall split under the front has its piece
 * though the door is in the other one; by default this wall alone.
 */
export function showerFrontTiles(
  wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number, walls: BEWall[] = [wall],
): ShowerFrontTile[] {
  const out: ShowerFrontTile[] = [];
  const lengthIn = wallLengthIn(wall, pixelsPerFoot);
  for (const fix of fixtures) {
    if (fix.type !== 'shower' || !showerFrontTiled(fix, walls, fixtures, pixelsPerFoot)) continue;
    const corners = fixtureCorners(fix, pixelsPerFoot);
    const frontAt = [corners[2], corners[3]].map((c) => alongWall(wall, c, pixelsPerFoot));
    // Its front along this wall's line
    if (frontAt.some((a) => a.offPx > AGAINST_WALL_PX)) continue;
    const front = frontAt.map((a) => a.alongIn);
    const rect = {
      x0: Math.max(0, Math.min(...front)),
      x1: Math.min(lengthIn, Math.max(...front)),
      y0: 0,
      y1: Math.min(fix.properties.showerTileHeight ?? 96, wall.heightInches),
    };
    if (rect.x1 - rect.x0 <= 0.01) continue;
    out.push({ rect, fixture: fix });
  }
  return out;
}

/** Where a door in a shower room's opening sits, for what reads it as left / centre / right */
export function openingDoorPosition([s, e]: [number, number]): 'left' | 'center' | 'right' {
  if (s <= 0.02 && e < 0.98) return 'left';
  if (e >= 0.98 && s > 0.02) return 'right';
  return 'center';
}

export const wallOpenings = (wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): FaceRect[] =>
  wallOpeningsOf(wall, fixtures, pixelsPerFoot).map((o) => o.rect);

export interface WallCover {
  rect: FaceRect;
  fixture: BEFixture;
  /** The part tiled with the fixture: a tub's surround above its rim, a tiled shower's wall. None for a prefab one. */
  tiled: FaceRect | null;
}

/**
 * The part of this wall behind each tub or shower that stands against it: up
 * to the shower's tile height, or the tub's rim plus its surround. Two corners
 * of the fixture against the wall make the span.
 */
export function wallFixtureCovers(wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): WallCover[] {
  const lengthIn = wallLengthIn(wall, pixelsPerFoot);
  const covers: WallCover[] = [];
  for (const fix of fixtures) {
    let top: number;
    // How far up the wall the fixture's own tile starts; null when it has none
    let tiledFrom: number | null;
    if (fix.type === 'shower') {
      top = fix.properties.showerTileHeight ?? 96;
      tiledFrom = (fix.properties.showerWallMaterial ?? 'tile') === 'tile' ? 0 : null;
    } else if (fix.type === 'bathtub') {
      if (fix.properties.bathtubSubType === 'freestanding') continue;
      const rim = fix.properties.deckHeight || TUB_RIM_IN;
      const surround = fix.properties.hasSurround === false ? 0 : (fix.properties.surroundHeight ?? 60);
      top = rim + surround;
      tiledFrom = surround > 0 ? rim : null;
    } else {
      continue;
    }
    // Corners on the wall's line, cut to the wall below: a wall split under a
    // tub (utils/wallSplit) has each piece the part of the surround along it
    const corners = fixtureCorners(fix, pixelsPerFoot).map((c) => alongWall(wall, c, pixelsPerFoot));
    const onIt = corners.map((a) => a.offPx <= AGAINST_WALL_PX);
    const near = corners.filter((_, i) => onIt[i]);
    if (near.length < 2) continue;
    // A shower's front is its door or opening, not tiled with it: a wall there
    // (a shower room's) has no surround from it, on either face
    if (fix.type === 'shower' && near.length === 2 && onIt[2] && onIt[3]) continue;
    const xs = near.map((a) => a.alongIn);
    const rect = {
      x0: Math.max(0, Math.min(...xs)), x1: Math.min(lengthIn, Math.max(...xs)), y0: 0, y1: Math.min(top, wall.heightInches),
    };
    if (rect.x1 - rect.x0 <= 0.01) continue;
    const tiled = tiledFrom !== null && tiledFrom < rect.y1 ? { ...rect, y0: tiledFrom } : null;
    covers.push({ rect, fixture: fix, tiled });
  }
  return covers;
}

/**
 * Which of a fixture's sides (in its own frame: north its back) stand along a
 * wall, both their corners on the wall's line, whatever room the fixture is
 * filed under: a shower in its own room stands against that room's walls.
 */
export function fixtureSidesAgainstWalls(
  fix: BEFixture, walls: BEWall[], pixelsPerFoot: number,
): { north: boolean; south: boolean; east: boolean; west: boolean } {
  const [nw, ne, se, sw] = fixtureCorners(fix, pixelsPerFoot);
  const along = ([p, q]: BEPoint[]) => wallRunCovers(walls, p, q, pixelsPerFoot);
  return { north: along([nw, ne]), east: along([ne, se]), south: along([se, sw]), west: along([sw, nw]) };
}

/** Walls in line with no more than this gap (px) between them are one run */
const RUN_GAP_PX = 8;

/**
 * Whether walls run the whole way from p to q, give or take AGAINST_WALL_PX at
 * either end: one wall, or several in line end to end (a split wall).
 */
function wallRunCovers(walls: BEWall[], p: BEPoint, q: BEPoint, pixelsPerFoot: number): boolean {
  const len = Math.hypot(q.x - p.x, q.y - p.y) || 1;
  const at = (pt: BEPoint) => ((pt.x - p.x) * (q.x - p.x) + (pt.y - p.y) * (q.y - p.y)) / len;
  const spans = walls
    .filter((w) => [p, q].every((pt) => alongWall(w, pt, pixelsPerFoot).offPx <= AGAINST_WALL_PX))
    .map((w) => [at(w.start), at(w.end)].sort((a, b) => a - b))
    .sort((a, b) => a[0] - b[0]);
  const covers = ([s, e]: number[]) => s <= AGAINST_WALL_PX && e >= len - AGAINST_WALL_PX;
  let run: number[] | null = null;
  for (const [s, e] of spans) {
    if (run && s <= run[1] + RUN_GAP_PX) {
      run[1] = Math.max(run[1], e);
      continue;
    }
    if (run && covers(run)) return true;
    run = [s, e];
  }
  return !!run && covers(run);
}

export const wallFixtureCover = (wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): FaceRect[] =>
  wallFixtureCovers(wall, fixtures, pixelsPerFoot).map((c) => c.rect);

export interface WallSurrounds {
  /** What stays the fixtures' after the work: each surround the tile doesn't run over, and the wall behind a tub's body. */
  kept: WallCover[];
  /** Surrounds the wall's tile runs over, now that tile. */
  inTile: WallCover[];
}

/**
 * The wall's surrounds after the work, given its tile to install. Tile over
 * the whole of a surround's tiled part makes the wall one tile there: that
 * part is the wall's tile, not a patch of the fixture's own, and only the
 * wall behind a tub below its rim is left to the fixture.
 */
export function surroundsAfterWork(covers: WallCover[], tile: FaceRect[]): WallSurrounds {
  const s = RUNS_OVER_SLACK_IN;
  const reach = tile.map((r) => ({ x0: r.x0 - s, x1: r.x1 + s, y0: r.y0 - s, y1: r.y1 + s }));
  const kept: WallCover[] = [];
  const inTile: WallCover[] = [];
  for (const c of covers) {
    if (!c.tiled || !reach.length || coveredArea([c.tiled], reach) > 0) {
      kept.push(c);
      continue;
    }
    inTile.push({ ...c, rect: c.tiled });
    if (c.tiled.y0 > c.rect.y0) kept.push({ ...c, rect: { ...c.rect, y1: c.tiled.y0 }, tiled: null });
  }
  return { kept, inTile };
}

/**
 * `include` less `exclude`, as rectangles that don't overlap: the face is cut
 * into columns at every edge, and a column's runs carry on into the next
 * column for as long as they stay the same.
 */
export function subtractRects(include: FaceRect[], exclude: FaceRect[] = []): FaceRect[] {
  if (!include.length) return [];
  const all = include.concat(exclude);
  const xs = Array.from(new Set(all.flatMap((r) => [r.x0, r.x1]))).sort((a, b) => a - b);
  const ys = Array.from(new Set(all.flatMap((r) => [r.y0, r.y1]))).sort((a, b) => a - b);
  const inside = (r: FaceRect, x: number, y: number) => x > r.x0 && x < r.x1 && y > r.y0 && y < r.y1;
  const out: FaceRect[] = [];
  let open: FaceRect[] = [];
  for (let i = 0; i < xs.length - 1; i++) {
    const x = (xs[i] + xs[i + 1]) / 2;
    const runs: [number, number][] = [];
    for (let j = 0; j < ys.length - 1; j++) {
      const y = (ys[j] + ys[j + 1]) / 2;
      if (!include.some((r) => inside(r, x, y)) || exclude.some((r) => inside(r, x, y))) continue;
      const last = runs[runs.length - 1];
      if (last && last[1] === ys[j]) last[1] = ys[j + 1];
      else runs.push([ys[j], ys[j + 1]]);
    }
    const next: FaceRect[] = [];
    for (const [y0, y1] of runs) {
      const carried = open.find((r) => r.y0 === y0 && r.y1 === y1 && r.x1 === xs[i]);
      if (carried) {
        carried.x1 = xs[i + 1];
        next.push(carried);
      } else {
        const rect = { x0: xs[i], x1: xs[i + 1], y0, y1 };
        out.push(rect);
        next.push(rect);
      }
    }
    open = next;
  }
  return out;
}

export function wallFinishAreas(wall: BEWall, fixtures: BEFixture[], pixelsPerFoot: number): WallFinishAreas {
  const lengthIn = wallLengthIn(wall, pixelsPerFoot);
  const heightIn = wall.heightInches;
  const face: FaceRect = { x0: 0, x1: lengthIn, y0: 0, y1: heightIn };
  const clip = (r: FaceRect): FaceRect => ({
    x0: Math.max(0, r.x0), x1: Math.min(lengthIn, r.x1), y0: Math.max(0, r.y0), y1: Math.min(heightIn, r.y1),
  });
  const openings = wallOpenings(wall, fixtures, pixelsPerFoot).map(clip);
  const covers = wallFixtureCovers(wall, fixtures, pixelsPerFoot);
  const covered = covers.map((c) => clip(c.rect));
  const newTile = wallTileRegions(wall, 'new', pixelsPerFoot).map(regionRect);
  const existingTile = wallTileRegions(wall, 'existing', pixelsPerFoot).map(regionRect);
  // Today every surround is the fixture's: its tile comes off with it
  const holesToday = openings.concat(covered);
  const after = surroundsAfterWork(covers, newTile);
  const holesAfter = openings.concat(after.kept.map((c) => clip(c.rect)));
  const sf = (sqIn: number) => round1(sqIn / 144);

  const surroundInTile: Record<string, number> = {};
  for (const c of after.inTile) {
    surroundInTile[c.fixture.id] = round1((surroundInTile[c.fixture.id] ?? 0) + sf(coveredArea([clip(c.rect)], openings)));
  }

  return {
    lengthIn,
    heightIn,
    grossSF: sf(lengthIn * heightIn),
    openingSF: sf(coveredArea(openings)),
    coveredSF: sf(coveredArea(covered, openings)),
    surroundInTileSF: sf(coveredArea(after.inTile.map((c) => clip(c.rect)), openings)),
    surroundInTile,
    existingTileSF: sf(coveredArea(existingTile, holesToday)),
    tileSF: sf(coveredArea(newTile, holesAfter)),
    paintSF: sf(coveredArea([face], holesAfter.concat(newTile))),
  };
}

/** The finish areas of a room's walls, added up. */
export function roomWallFinishTotals(walls: BEWall[], fixtures: BEFixture[], pixelsPerFoot: number) {
  return walls.reduce(
    (sum, wall) => {
      const a = wallFinishAreas(wall, fixtures, pixelsPerFoot);
      const surroundInTile = { ...sum.surroundInTile };
      for (const [id, v] of Object.entries(a.surroundInTile)) surroundInTile[id] = round1((surroundInTile[id] ?? 0) + v);
      return {
        tileSF: round1(sum.tileSF + a.tileSF),
        paintSF: round1(sum.paintSF + a.paintSF),
        existingTileSF: round1(sum.existingTileSF + a.existingTileSF),
        // By fixture: the SF of its surround the walls' tile runs over
        surroundInTile,
      };
    },
    { tileSF: 0, paintSF: 0, existingTileSF: 0, surroundInTile: {} as Record<string, number> },
  );
}

/**
 * The unit normal from a wall into its room (plan px), or null for a wall in
 * no room: the side of its middle the room's outline is on. The room's
 * centre can be on the other side (an L-shaped room's), so it only decides
 * when the outline can't (a wall off it).
 */
export function wallRoomNormal(wall: BEWall, rooms: BERoom[]): BEPoint | null {
  const room = rooms.find((r) => r.wallIds.includes(wall.id) && r.boundary.length >= 3);
  if (!room) return null;
  const dx = wall.end.x - wall.start.x;
  const dy = wall.end.y - wall.start.y;
  const len = Math.hypot(dx, dy) || 1;
  const n = { x: -dy / len, y: dx / len };
  const flipped = { x: -n.x, y: -n.y };
  const mx = (wall.start.x + wall.end.x) / 2;
  const my = (wall.start.y + wall.end.y) / 2;
  const off = 2;
  const onLeft = pointInPolygon({ x: mx + n.x * off, y: my + n.y * off }, room.boundary);
  const onRight = pointInPolygon({ x: mx - n.x * off, y: my - n.y * off }, room.boundary);
  if (onLeft !== onRight) return onLeft ? n : flipped;
  const cx = room.boundary.reduce((sum, p) => sum + p.x, 0) / room.boundary.length;
  const cy = room.boundary.reduce((sum, p) => sum + p.y, 0) / room.boundary.length;
  return n.x * (cx - mx) + n.y * (cy - my) < 0 ? flipped : n;
}

/**
 * Whether the wall's start is on your left when you stand in its room facing
 * it, so its face can be drawn as you'd see it. A wall in no room is drawn
 * start-left.
 */
export function wallStartOnLeft(wall: BEWall, rooms: BERoom[]): boolean {
  const n = wallRoomNormal(wall, rooms);
  if (!n) return true;
  // Facing the wall from inside: against its normal into the room
  const fx = -n.x;
  const fy = -n.y;
  // Your right hand, on a plan whose y runs down the screen
  const rx = -fy;
  const ry = fx;
  return rx * (wall.end.x - wall.start.x) + ry * (wall.end.y - wall.start.y) > 0;
}
