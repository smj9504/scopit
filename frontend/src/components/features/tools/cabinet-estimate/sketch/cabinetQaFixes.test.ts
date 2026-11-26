/**
 * Found redrawing a SimpleWorks kitchen by hand (an L with an island):
 * where a base placed out in the room belongs, where an island added from
 * the list lands, and what the Front view draws besides the cabinets.
 */
import { describe, it, expect } from 'vitest';
import {
  buildElevations,
  placedLocation,
  reconcileCabinets,
  type PresetCatalog,
  type SketchBoxSource,
} from '@/components/features/tools/cabinet-estimate/sketch/cabinetSketchLayout';
import type { CabinetSketchCabinet, CabinetSketchWall } from '@/types/cabinetSketch';

const SCALE = 20; // px per foot: 1" = 5/3 px
const PRESETS: PresetCatalog = {
  B24: { width: 24, height: 34.5 },
  B36: { width: 36, height: 34.5 },
  W3030: { width: 30, height: 30 },
};

const wall = (id: string, sx: number, sy: number, ex: number, ey: number): CabinetSketchWall => ({
  id,
  start_x: sx,
  start_y: sy,
  end_x: ex,
  end_y: ey,
  thickness: 4,
  color: '#333',
  length_ft: Math.hypot(ex - sx, ey - sy) / SCALE,
});

// An L: a 13' north wall and a 12' west wall meeting at (50, 35)
const L_WALLS = [wall('n', 310, 35, 50, 35), wall('w', 50, 35, 50, 275)];

const cab = (id: string, code: string, x: number, y: number, rotation = 0, over: Partial<CabinetSketchCabinet> = {}): CabinetSketchCabinet => {
  const p = PRESETS[code];
  return {
    id,
    preset_code: code,
    cab_type: code.startsWith('W') ? 'wall' : 'base',
    x,
    y,
    width: (p.width * SCALE) / 12,
    height: 40,
    rotation,
    label: code,
    location: 'perimeter',
    ...over,
  };
};

const box = (code: string, over: Partial<SketchBoxSource> = {}): SketchBoxSource => ({
  code,
  cab_type: code.startsWith('W') ? 'wall' : 'base',
  location: 'perimeter',
  width_inches: PRESETS[code].width,
  height_inches: PRESETS[code].height,
  specialty_type: null,
  qty: 1,
  ...over,
});

describe('placedLocation', () => {
  it('puts a base backed onto a wall on the perimeter', () => {
    const b = cab('new', 'B36', 120, 37);
    expect(placedLocation(b, [], L_WALLS, SCALE)).toBe('perimeter');
  });

  it('puts a base out in the room on the island', () => {
    const b = cab('new', 'B36', 150, 160);
    expect(placedLocation(b, [], L_WALLS, SCALE)).toBe('island');
  });

  it('puts a base against an island cabinet on the island, and against the run on the perimeter', () => {
    const isle = cab('i1', 'B36', 150, 160, 0, { location: 'island' });
    expect(placedLocation(cab('new', 'B24', 210, 160), [isle], L_WALLS, SCALE)).toBe('island');
    const run = cab('p1', 'B36', 120, 37);
    // A peninsula: out from the run, butted against it
    expect(placedLocation(cab('new', 'B24', 140, 77), [run], L_WALLS, SCALE)).toBe('perimeter');
  });

  it('keeps uppers, and anything on a plan without walls, on the perimeter', () => {
    expect(placedLocation(cab('new', 'W3030', 150, 160), [], L_WALLS, SCALE)).toBe('perimeter');
    expect(placedLocation(cab('new', 'B36', 150, 160), [], [], SCALE)).toBe('perimeter');
  });
});

describe('an island added from the list', () => {
  it("doesn't land on the side run of an L", () => {
    const sideRun = [0, 1, 2, 3].map((i) => cab(`s${i}`, 'B36', 52, 97 + i * 60, 270));
    const out = reconcileCabinets(
      sideRun,
      [...sideRun.map(() => box('B36')), box('B36', { location: 'island' })],
      L_WALLS,
      PRESETS,
      SCALE
    )!;
    const isle = out.find((c) => c.location === 'island')!;
    expect(isle).toBeDefined();
    // Clear of the 24"-deep run along the west wall (x 52..92)
    expect(Math.min(isle.x, isle.x + (isle.rotation === 0 ? isle.width : 0))).toBeGreaterThanOrEqual(92 - 0.5);
  });
});

describe('buildElevations with appliances', () => {
  it('draws a free-standing range and fridge in their run, and an OTR microwave under its upper', () => {
    const cabs = [cab('b1', 'B24', 50, 37), cab('b2', 'B24', 140, 37), cab('u1', 'W3030', 90, 37, 0, { height: 20 })];
    const runs = buildElevations(cabs, L_WALLS, PRESETS, SCALE, [
      { id: 'r', x: 90, y: 37, width: 50, rotation: 0, code: 'RANGE', height_in: 36, mount: 'floor' },
      { id: 'f', x: 180, y: 37, width: 60, rotation: 0, code: 'REF', height_in: 70, mount: 'floor' },
      { id: 'm', x: 90, y: 37, width: 50, rotation: 0, code: 'MW', height_in: 16.5, mount: 'hung' },
      { id: 'h', x: 60, y: 37, width: 50, rotation: 0, code: 'GD', height_in: 10, mount: 'under_sink' },
      { id: 'in', x: 50, y: 37, width: 40, rotation: 0, code: 'DW', height_in: 34.5, mount: 'floor', host_id: 'b1' },
    ]);
    const north = runs.find((r) => r.label === 'North wall')!;
    const codes = north.appliances.map((a) => a.code).sort();
    expect(codes).toEqual(['MW', 'RANGE', 'REF']);
    const range = north.appliances.find((a) => a.code === 'RANGE')!;
    expect(range.left_in).toBeCloseTo(24);
    expect(range.bottom_in).toBe(0);
    const mw = north.appliances.find((a) => a.code === 'MW')!;
    expect(mw.bottom_in).toBeCloseTo(54 - 16.5);
    const fridge = north.appliances.find((a) => a.code === 'REF')!;
    expect(fridge.left_in).toBeCloseTo(78);
    expect(fridge.width_in).toBeCloseTo(36);
  });
});
