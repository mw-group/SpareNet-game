// Where a point of the hill lies on the screen, and which picture shows what. blender/hill.py uses the same sums.
import type { SheetDef } from '../../../engine/api/core';
import type { Bug, MapDef } from './rules';

export const W = 1280, H = 720;
/** So many hills are painted. What is on them is kept by the platform (content/hills.ts). */
export const HILLS = 15;
const each = Array.from({ length: HILLS }, (_, i) => i);
const S = 58, LOW = -335, STEP = 0.9;
/** What a picture of a hill shows, and the side of a piece of water, in game pixels. */
export const HILL = { width: 1600, height: 900 }, PIECE = 72;

/** Height of the ground: how many terraces lie below the point. */
export function height(map: MapDef, x: number, y: number): number {
  let z = 0;
  map.steps.forEach((base, k) => {
    const t = Math.max(0, Math.min(1, (y - (base + 0.34 * Math.sin(x * 0.55 + k * 1.7) + 0.13 * Math.sin(x * 1.25 + k * 2.9)) + 0.1) / 0.2));
    z += STEP * t * t * (3 - 2 * t);
  });
  return z;
}
export function onScreen(map: MapDef, x: number, y: number): { x: number; y: number } { return { x: x * S, y: LOW + y * S * 0.8 + height(map, x, y) * S * 0.6 }; }
/** A length across the hill in pixels. */
export const across = (n: number): number => n * S;

/** Frames `from` to `to`, `fps` a second. */
const span = (from: number, to: number, fps: number): { frames: number[]; fps: number; loop: boolean } => ({ frames: Array.from({ length: to - from + 1 }, (_, i) => from + i), fps, loop: true });
const one = (i: number): { frames: number[]; fps: number } => ({ frames: [i], fps: 1 });
/** Row in the sheet and shown size. */
export const BUG_LOOK: Record<Bug, [row: number, size: number]> = { hopper: [0, 106], locust: [1, 122], snail: [2, 120], beetle: [3, 126], moth: [4, 126], mole: [5, 124], bigsnail: [2, 224], biglocust: [1, 224], bigmole: [5, 230] };

export const SHEETS: Record<string, SheetDef> = {
  devices: {
    file: 'img/devices.png', frameWidth: 168, frameHeight: 168,
    anims: {
      ...Object.fromEntries(Array.from({ length: 8 }, (_, i) => ['wheel' + i, one(i)])), ...Object.fromEntries(Array.from({ length: 6 }, (_, i) => ['knocker' + i, one(8 + i)])),
      ducks: one(14), lamp: one(15), dark: one(16), pump: one(17), fired: one(18), open: one(19), shut: one(20), duck: span(21, 22, 3),
    },
  },
  fields: { file: 'img/fields.png', frameWidth: 348, frameHeight: 198, anims: Object.fromEntries(['full', 'thin', 'poor', 'gone', 'dry', 'drypoor', 'water', 'pond'].map((n, i) => [n, one(i)])) },
  bugs: { file: 'img/bugs.png', frameWidth: 192, frameHeight: 192, anims: Object.fromEntries((Object.keys(BUG_LOOK) as Bug[]).map((b) => [b, span(BUG_LOOK[b][0] * 4, BUG_LOOK[b][0] * 4 + 3, b === 'moth' ? 7 : 6)])) },
  // The water of each hill: a frame for every cell of its ditches, then one for every fork and spring.
  ...Object.fromEntries(each.map((i) => ['water' + (i + 1), { file: `hill/w${i + 1}.png`, frameWidth: 94, frameHeight: 94, anims: Object.fromEntries(Array.from({ length: 144 }, (_, k) => ['c' + k, one(k)])) }])),
};
export const IMAGES: Record<string, string> = {
  ...Object.fromEntries(['streak', 'shade', 'drop', 'halo', 'disc', 'star', 'ring', 'ring2', 'hand', 'ic-rice', 'btn-main', 'btn-side', 'tile', 'panel', 'plaque', 'bar'].map((n) => [n, `img/${n}.png`])),
  ...Object.fromEntries(each.map((i) => ['hill' + (i + 1), `hill/${i + 1}.png`])),
};
/** Pictures that belong to one hill only. */
export const pictures = (level: number): string[] => ['hill' + (level + 1), 'water' + (level + 1)];
