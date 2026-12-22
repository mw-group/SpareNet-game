// The Last Night of Tallow Hollow, every solid thing: the wax dead, the guns, what lies about.
// A model stands on y 0 and faces z (north), in metres. Colours and sizes only; world3d.ts places them.

import type { Paint, Part, Stage3D, Lamp as Light } from '../../../engine/api/stage3d';
import { WALL, type Kind } from './rules';

type P3 = [number, number, number];
export const box = (at: P3, size: P3, color: string, more: { bevel?: number; bottom?: string; turn?: P3; bright?: boolean } = {}): Part => ({ kind: 'box', at: at, size: size, color: color, ...more });
export const tube = (at: P3, radius: number, height: number, color: string, more: { top?: number; sides?: number; turn?: P3; bright?: boolean } = {}): Part => ({ kind: 'cylinder', at: at, radius: radius, height: height, color: color, sides: 10, ...more });
export const ball = (at: P3, radius: number, color: string, more: { scale?: P3; detail?: number; bright?: boolean } = {}): Part => ({ kind: 'sphere', at: at, radius: radius, color: color, detail: 6, ...more });
export const hoop = (at: P3, radius: number, thick: number, color: string, turn?: P3): Part => ({ kind: 'ring', at: at, radius: radius, thick: thick, color: color, sides: 14, ...(turn ? { turn: turn } : {}) });

const WAX = '#e6d3a1', WAX2 = '#cdb57f', PALE = '#cfd8d2', PALE2 = '#a5b3ad', CHAR = '#4a3a34', BRASS = '#d9a648', STEEL = '#8b95a3', DARK = '#2b2a33', WOOD = '#8a5a35', WOOD2 = '#5f3b22', SOCKET = '#2a1c18';
export const FLAME = '#ffd98a';

/** Wax that ran down and set: a few hanging drops. */
const drips = (y: number, r: number, color: string, n: number): Part[] => Array.from({ length: n }, (_, i) => {
  const a = (i / n) * Math.PI * 2 + 0.4, l = 0.1 + ((i * 7) % 5) * 0.045;
  return tube([Math.cos(a) * r, y - l / 2, Math.sin(a) * r], 0.035, l, color, { top: 0.05, sides: 6 });
});

/** The parts a dead one is made of. `at` says where each one is joined to the body. */
export interface Figure { body: Part[]; head: Part[]; arm: Part[]; leg: Part[]; joints: { head: P3; arm: P3; leg: P3 }; flame: P3; flameSize: number }

function figure(o: { wax: string; wax2: string; cloth: string; cloth2: string; wide: number; tall: number; thin?: number; eye?: string }): Figure {
  const t = o.tall, w = o.wide, q = o.thin ?? 1, hip = 0.82 * t, top = 1.42 * t;
  return {
    body: [
      box([0, (hip + top) / 2, 0], [0.46 * w, top - hip, 0.27 * w], o.cloth, { bevel: 0.07, bottom: o.cloth2 }),
      box([0, hip - 0.04, 0], [0.4 * w, 0.2, 0.26 * w], o.cloth2, { bevel: 0.05 }),
      ball([0, top - 0.02, 0], 0.2 * w, o.wax, { scale: [1.15, 0.5, 0.8] }),
      tube([0, top + 0.06, 0.01], 0.075 * w, 0.14, o.wax2),
      ...drips(top - 0.02, 0.2 * w, o.wax, 6),
      box([0.09 * w, hip + 0.3, 0.14 * w], [0.03, 0.3, 0.02], o.wax2),
    ],
    head: [
      ball([0, 0.16 * t, 0.02], 0.155 * w, o.wax, { scale: [0.92, 1.14, 1], detail: 8 }),
      box([0, 0.055 * t, 0.075 * w], [0.17 * w, 0.09, 0.13 * w], o.wax2, { bevel: 0.03 }),
      ball([-0.058 * w, 0.185 * t, 0.135 * w], 0.042 * w, SOCKET, { scale: [1, 1.1, 0.6] }), ball([0.058 * w, 0.185 * t, 0.135 * w], 0.042 * w, SOCKET, { scale: [1, 1.1, 0.6] }),
      ball([-0.058 * w, 0.183 * t, 0.158 * w], 0.014 * w, o.eye ?? '#ffb347', { bright: true, detail: 4 }), ball([0.058 * w, 0.183 * t, 0.158 * w], 0.014 * w, o.eye ?? '#ffb347', { bright: true, detail: 4 }),
      box([0, 0.088 * t, 0.15 * w], [0.09 * w, 0.028, 0.03], SOCKET),
      // None in the middle of the face.
      ...drips(0.12 * t, 0.13 * w, o.wax, 9).filter((d) => d.at![2] < 0.07 * w),
      // The candle that grows out of every one of them.
      tube([0, 0.38 * t, 0], 0.055, 0.17, '#fff3d2', { top: 0.045, sides: 8 }), ball([0, 0.3 * t, 0], 0.085, o.wax, { scale: [1, 0.5, 1] }),
    ],
    arm: [
      tube([0, -0.15 * t, 0], 0.065 * w * q, 0.3 * t, o.cloth), tube([0, -0.4 * t, 0], 0.05 * w * q, 0.26 * t, o.wax, { top: 0.055 * w * q }),
      ball([0, -0.55 * t, 0.01], 0.062 * w, o.wax, { scale: [0.8, 1.2, 0.7] }), tube([0.02, -0.64 * t, 0.01], 0.02, 0.12, o.wax2, { top: 0.014, sides: 5 }), tube([-0.025, -0.63 * t, 0.01], 0.02, 0.1, o.wax2, { top: 0.014, sides: 5 }),
    ],
    leg: [tube([0, -0.22 * t, 0], 0.085 * w * q, 0.44 * t, o.cloth2), tube([0, -0.58 * t, 0], 0.07 * w * q, 0.36 * t, o.cloth2, { top: 0.08 * w * q }), box([0, -0.77 * t, 0.05], [0.13 * w, 0.09, 0.26 * w], o.wax2, { bevel: 0.03 })],
    joints: { head: [0, top + 0.08, 0], arm: [0.28 * w, top - 0.07, 0], leg: [0.115 * w, hip, 0] },
    flame: [0, 0.52 * t, 0], flameSize: 1,
  };
}

const COATS: [string, string][] = [['#6b5a4a', '#3f3630'], ['#51606b', '#343d47'], ['#6d4c46', '#40302f'], ['#5d6349', '#3a3e32']];
export const FIGURES: Record<string, Figure> = {};
COATS.forEach(([a, b], i) => { FIGURES['walker' + i] = figure({ wax: WAX, wax2: WAX2, cloth: a, cloth2: b, wide: 1, tall: 1 }); });
FIGURES.drip = figure({ wax: PALE, wax2: PALE2, cloth: PALE2, cloth2: '#8c9c97', wide: 0.84, tall: 0.88, thin: 0.75, eye: '#9ff0ff' });
{
  const f = (FIGURES.wick = figure({ wax: '#7a5a45', wax2: CHAR, cloth: CHAR, cloth2: '#2d2422', wide: 1, tall: 1, eye: '#ff5a2e' }));
  // Cracks with fire in them.
  f.body.push(box([-0.1, 1.2, 0.15], [0.03, 0.3, 0.03], '#ff8a3a', { bright: true, turn: [0, 0, 18] }), box([0.08, 1.05, 0.15], [0.03, 0.26, 0.03], '#ff7a2a', { bright: true, turn: [0, 0, -24] }), box([0, 1.22, -0.15], [0.04, 0.34, 0.03], '#ff8a3a', { bright: true, turn: [0, 0, -10] }));
  f.flameSize = 2.7;
}
{
  const f = (FIGURES.crust = figure({ wax: WAX, wax2: WAX2, cloth: '#8b7a56', cloth2: '#5f5340', wide: 1.4, tall: 1.09 }));
  f.body.push(ball([0, 1.3, -0.12], 0.34, WAX2, { scale: [1.2, 1, 0.8] }));
}
{
  const f = (FIGURES.chandler = figure({ wax: '#e9d9b0', wax2: '#c9b083', cloth: '#5a2f2c', cloth2: '#3a2126', wide: 2.5, tall: 2, eye: '#ff5a2e' }));
  f.body.push(box([0, 2.1, 0.36], [0.85, 1.5, 0.06], '#d9c9a2', { bevel: 0.02, bottom: '#8d7c5c' }), box([0, 2.75, 0.4], [1.1, 0.12, 0.06], BRASS, { bevel: 0.02 }));
  // A ring of candles for a crown.
  f.head.push(hoop([0, 0.62, 0], 0.36, 0.05, BRASS));
  for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; f.head.push(tube([Math.cos(a) * 0.36, 0.78, Math.sin(a) * 0.36], 0.06, 0.3, '#fff3d2', { sides: 8 })); }
  f.flame = [0, 1.12, 0]; f.flameSize = 2.6;
}
/** The hard wax in front of a crust or of the Chandler, a part of its own so that it can break off. */
export const SHELLS: Partial<Record<Kind, Part[]>> = {
  crust: [box([0, 1.2, 0.27], [0.74, 0.95, 0.12], '#f2e6c4', { bevel: 0.06, bottom: WAX2 }), box([-0.42, 1.42, 0.08], [0.2, 0.42, 0.44], '#eadcb4', { bevel: 0.07 }), box([0.42, 1.42, 0.08], [0.2, 0.42, 0.44], '#eadcb4', { bevel: 0.07 }), box([0, 0.72, 0.24], [0.56, 0.3, 0.1], WAX2, { bevel: 0.05 })],
  chandler: [box([0, 2.3, 0.55], [1.35, 1.5, 0.2], '#f2e6c4', { bevel: 0.1, bottom: WAX2 }), box([-0.8, 2.75, 0.1], [0.42, 0.7, 0.9], '#eadcb4', { bevel: 0.12 }), box([0.8, 2.75, 0.1], [0.42, 0.7, 0.9], '#eadcb4', { bevel: 0.12 }), box([0, 1.35, 0.5], [1, 0.5, 0.16], WAX2, { bevel: 0.07 })],
};

/** Guns lie along z with the grip at 0. `muzzle` is where the light comes out. */
export const GUN_MODELS: Record<string, { parts: Part[]; muzzle: P3 }> = {
  pistol: { muzzle: [0, 0.07, 0.42], parts: [
    box([0, -0.1, -0.03], [0.055, 0.2, 0.085], WOOD, { bevel: 0.02, turn: [14, 0, 0], bottom: WOOD2 }), box([0, 0.035, 0.07], [0.06, 0.09, 0.26], BRASS, { bevel: 0.015, bottom: '#a5752c' }), tube([0, 0.07, 0.25], 0.032, 0.32, STEEL, { turn: [90, 0, 0], sides: 12 }),
    tube([0, 0.07, 0.39], 0.045, 0.05, BRASS, { turn: [90, 0, 0], sides: 12 }), hoop([0, -0.03, 0.07], 0.04, 0.008, BRASS, [0, 0, 90]), box([0, 0.115, 0.37], [0.012, 0.03, 0.02], '#fff1c4', { bright: true }),
  ] },
  coach: { muzzle: [0, 0.07, 0.72], parts: [
    box([0, -0.07, -0.14], [0.07, 0.13, 0.32], WOOD, { bevel: 0.03, turn: [-12, 0, 0], bottom: WOOD2 }), box([0, 0.03, 0.08], [0.1, 0.1, 0.2], BRASS, { bevel: 0.02, bottom: '#8f6526' }), tube([-0.034, 0.07, 0.42], 0.032, 0.6, '#6b7482', { turn: [90, 0, 0], sides: 12 }), tube([0.034, 0.07, 0.42], 0.032, 0.6, '#6b7482', { turn: [90, 0, 0], sides: 12 }),
    box([0, 0.01, 0.36], [0.085, 0.06, 0.24], WOOD, { bevel: 0.025, bottom: WOOD2 }), box([0, 0.075, 0.55], [0.14, 0.04, 0.03], BRASS, { bevel: 0.01 }), box([0, 0.12, 0.7], [0.014, 0.03, 0.02], '#fff1c4', { bright: true }),
  ] },
  arc: { muzzle: [0, 0.06, 0.5], parts: [
    box([0, -0.1, -0.02], [0.06, 0.18, 0.08], WOOD2, { bevel: 0.02 }), tube([0, 0.06, 0.05], 0.085, 0.24, BRASS, { turn: [90, 0, 0], sides: 12 }), tube([0, 0.06, 0.22], 0.06, 0.14, '#bff4ff', { turn: [90, 0, 0], sides: 12, bright: true }), hoop([0, 0.06, 0.19], 0.075, 0.012, STEEL, [90, 0, 0]), hoop([0, 0.06, 0.25], 0.075, 0.012, STEEL, [90, 0, 0]),
    tube([0, 0.06, 0.4], 0.06, 0.2, BRASS, { turn: [90, 0, 0], top: 0.1, sides: 14 }), tube([0, 0.06, 0.49], 0.08, 0.02, '#dffaff', { turn: [90, 0, 0], sides: 14, bright: true }), tube([0, 0.17, 0.05], 0.03, 0.12, '#7fe8ff', { sides: 8, bright: true }),
    tube([0, 0.06, -0.075], 0.062, 0.02, STEEL, { turn: [90, 0, 0], sides: 12 }), tube([0, 0.06, -0.088], 0.046, 0.01, '#d8f6ff', { turn: [90, 0, 0], sides: 12, bright: true }), box([0.008, 0.07, -0.095], [0.008, 0.04, 0.004], '#c23b34', { turn: [0, 0, -28] }),
  ] },
  hand: { muzzle: [0, 0, 0], parts: [ball([0, -0.13, -0.02], 0.062, '#c99a78', { scale: [0.9, 1.1, 1.15] }), tube([0, -0.2, -0.2], 0.05, 0.36, '#3c4a5c', { turn: [62, 0, 0], top: 0.055, sides: 10 }), tube([0, -0.155, -0.07], 0.058, 0.07, '#e8dcc0', { turn: [62, 0, 0], sides: 10 })] },
};

/** Things that lie about to be taken or used. */
export const ITEM_MODELS: Record<string, Part[]> = {
  'ammo-pistol': [box([0, 0.12, 0], [0.34, 0.2, 0.22], '#b5443a', { bevel: 0.03, bottom: '#7c2a28' }), box([0, 0.13, 0.115], [0.2, 0.08, 0.01], '#f4e2b8'), tube([-0.08, 0.26, 0], 0.03, 0.1, BRASS, { sides: 8 }), tube([0, 0.26, 0], 0.03, 0.1, BRASS, { sides: 8 }), tube([0.08, 0.26, 0], 0.03, 0.1, BRASS, { sides: 8 })],
  'ammo-coach': [box([0, 0.1, 0], [0.4, 0.16, 0.24], '#3f6d56', { bevel: 0.03, bottom: '#274638' }), ...[-0.12, -0.04, 0.04, 0.12].flatMap((x) => [tube([x, 0.25, 0], 0.035, 0.16, '#d2503f', { sides: 8 }), tube([x, 0.17, 0], 0.037, 0.04, BRASS, { sides: 8 })])],
  'ammo-arc': [tube([0, 0.19, 0], 0.1, 0.24, '#9ff0ff', { bright: true }), tube([0, 0.05, 0], 0.12, 0.08, BRASS), tube([0, 0.34, 0], 0.12, 0.07, BRASS), hoop([0, 0.42, 0], 0.05, 0.014, BRASS, [0, 0, 90])],
  heal: [tube([0, 0.17, 0], 0.13, 0.28, '#ffb52e', { top: 0.12, bright: true }), tube([0, 0.33, 0], 0.125, 0.06, '#f6ecd4'), ball([0, 0.37, 0], 0.11, '#e25d52', { scale: [1, 0.35, 1] }), box([0, 0.17, 0.125], [0.12, 0.1, 0.02], '#fff6e0')],
  key: [hoop([0, 0.5, 0], 0.08, 0.02, '#ffd15c', [90, 0, 0]), box([0, 0.29, 0], [0.035, 0.28, 0.035], '#ffd15c', { bright: true }), box([0.05, 0.18, 0], [0.09, 0.035, 0.03], '#ffd15c', { bright: true }), box([0.05, 0.24, 0], [0.07, 0.035, 0.03], '#ffd15c', { bright: true })],
  note: [box([0, 0.62, 0], [0.36, 0.48, 0.015], '#f6ecd4', { turn: [-16, 0, 4], bright: true }), box([0, 0.7, -0.03], [0.22, 0.02, 0.01], '#6d5a44', { turn: [-16, 0, 4] }), box([0, 0.62, -0.012], [0.22, 0.02, 0.01], '#6d5a44', { turn: [-16, 0, 4] }), tube([0, 0.2, 0.05], 0.03, 0.4, WOOD2), box([0, 0.02, 0.05], [0.3, 0.04, 0.3], WOOD2)],
  candle: [tube([0, 0.12, 0], 0.42, 0.24, '#7d7a86', { top: 0.34, sides: 8 }), tube([0, 0.5, 0], 0.11, 0.54, '#6a6773', { sides: 8 }), tube([0, 0.8, 0], 0.3, 0.08, '#8f8c99', { sides: 8 }), tube([0, 0.98, 0], 0.075, 0.3, '#fff3d2'), tube([0.16, 0.92, 0.05], 0.055, 0.18, '#f6e2b4'), tube([-0.15, 0.94, -0.04], 0.055, 0.22, '#f6e2b4')],
  valve: [tube([0, 0.5, 0], 0.13, 1, STEEL), tube([0, 1.08, 0], 0.05, 0.22, STEEL), hoop([0, 1.2, 0], 0.3, 0.04, '#d8433a'), box([0, 1.2, 0], [0.56, 0.05, 0.05], '#d8433a'), box([0, 1.2, 0], [0.05, 0.05, 0.56], '#d8433a'), tube([0, 0.06, 0], 0.3, 0.12, DARK)],
  seal: [tube([0, 0.1, 0], 0.55, 0.2, '#6f6a80', { sides: 6 }), tube([0, 0.5, 0], 0.2, 0.62, '#8a849c', { top: 0.26, sides: 6 }), tube([0, 1.05, 0], 0.17, 0.5, '#fff0cc', { sides: 12 }), ...drips(1.26, 0.17, '#fff0cc', 7)],
  great: [tube([0, 0.3, 0], 1.3, 0.6, '#6f6a80', { top: 1.05, sides: 8 }), tube([0, 1.5, 0], 0.62, 1.9, '#fff0cc', { top: 0.55, sides: 16 }), ...drips(2.4, 0.58, '#fff0cc', 11), hoop([0, 0.7, 0], 0.75, 0.07, BRASS)],
};
for (const g of ['pistol', 'coach', 'arc']) ITEM_MODELS['gun-' + g] = GUN_MODELS[g].parts.map((p) => ({ ...p, at: [p.at![0], p.at![1] + 0.55, p.at![2] - 0.2] as P3 }));

/** Furniture and the rest, each on a cell of two metres. */
export const PROPS: Record<string, Part[]> = {
  crate: [box([0, 0.55, 0], [1.36, 1.1, 1.36], '#a5773f', { bevel: 0.05, bottom: '#6b4824' }), box([0, 0.08, 0], [1.44, 0.14, 1.44], WOOD2), box([0, 1.03, 0], [1.44, 0.14, 1.44], '#8a5f32'), box([0, 0.55, 0], [1.41, 0.16, 1.41], '#7d5429')],
  barrel: [tube([0, 0.3, 0], 0.46, 0.6, '#8a5a35', { top: 0.56, sides: 12 }), tube([0, 0.85, 0], 0.56, 0.5, '#8a5a35', { top: 0.46, sides: 12 }), hoop([0, 0.2, 0], 0.51, 0.035, STEEL), hoop([0, 0.6, 0], 0.56, 0.035, STEEL), hoop([0, 0.98, 0], 0.5, 0.035, STEEL), tube([0, 1.06, 0], 0.4, 0.04, WOOD2)],
  counter: [box([0, 0.5, 0], [2, 1, 1.1], '#7a4c2b', { bottom: '#4a2d1a' }), box([0, 1.05, 0], [2, 0.1, 1.3], '#a8743f', { bevel: 0.03 })],
  bench: [box([0, 0.46, -0.2], [1.8, 0.08, 0.6], '#9a683a', { bevel: 0.02 }), box([0, 0.72, -0.5], [1.8, 0.4, 0.06], '#8a5a30', { bevel: 0.02 }), box([-0.75, 0.22, -0.2], [0.1, 0.44, 0.55], DARK), box([0.75, 0.22, -0.2], [0.1, 0.44, 0.55], DARK)],
  table: [box([0, 0.86, 0], [1.6, 0.08, 1.1], '#a8743f', { bevel: 0.02 }), ...[[-0.7, -0.45], [0.7, -0.45], [-0.7, 0.45], [0.7, 0.45]].map(([x, z]) => box([x, 0.42, z], [0.09, 0.84, 0.09], WOOD2)), box([0.3, 0.98, 0.1], [0.3, 0.16, 0.22], '#6d4c46', { bevel: 0.02 }), tube([-0.4, 0.98, 0], 0.05, 0.16, '#fff3d2')],
  shelf: [box([0, 1.2, 0], [1.9, 2.4, 0.7], '#5f3b22', { bottom: '#3c2415' }), ...[0.5, 1.1, 1.7].flatMap((y) => [box([0, y, 0.33], [1.8, 0.06, 0.12], '#a8743f'), box([0, y, -0.33], [1.8, 0.06, 0.12], '#a8743f'), ...[-0.6, -0.2, 0.25, 0.62].map((x, i) => tube([x, y + 0.15, i % 2 ? 0.36 : -0.36], 0.08, 0.24, ['#fff0cc', '#d2503f', '#e6b84a', '#7fae8a'][(i + Math.round(y * 5)) % 4], { sides: 8 }))])],
  pillar: [box([0, 0.25, 0], [1.3, 0.5, 1.3], '#6b6678', { bevel: 0.08 }), tube([0, WALL / 2, 0], 0.46, WALL, '#8e889c', { sides: 8 }), box([0, WALL - 0.2, 0], [1.2, 0.4, 1.2], '#7a7488', { bevel: 0.08 })],
  vat: [box([0, 0.72, 0], [2, 1.44, 2], '#6a5a52', { bottom: '#37302f' }), box([0, 1.46, 0], [1.86, 0.06, 1.86], '#ffca5e', { bright: true }), box([0, 0.35, 0], [2.04, 0.1, 2.04], STEEL), box([0, 1.2, 0], [2.04, 0.1, 2.04], STEEL)],
  boiler: [tube([0, 1.35, 0], 0.86, 2.5, '#5b6472', { sides: 14 }), ball([0, 2.55, 0], 0.86, '#6d7786', { scale: [1, 0.35, 1] }), hoop([0, 0.7, 0], 0.88, 0.05, BRASS), hoop([0, 2, 0], 0.88, 0.05, BRASS), box([0, 0.75, 0.8], [0.6, 0.5, 0.2], DARK, { bevel: 0.04 }), box([0, 0.75, 0.905], [0.44, 0.3, 0.02], '#ff8a3a', { bright: true }), box([0, 0.75, -0.905], [0.44, 0.3, 0.02], '#ff8a3a', { bright: true }), box([0.87, 0.75, 0], [0.06, 0.3, 0.44], '#ff8a3a', { bright: true })],
  well: [box([0, 0.5, 0], [2, 1, 2], '#7f8795', { bevel: 0.06, bottom: '#545b68' }), box([0, 1.03, 0], [1.7, 0.04, 1.7], '#16202e')],
  tomb: [box([0, 0.4, 0], [1.2, 0.8, 1.8], '#807a8e', { bevel: 0.05, bottom: '#545063' }), box([0, 0.9, 0], [1.4, 0.18, 1.96], '#9a94a8', { bevel: 0.05 })],
  stone: [box([0, 0.55, 0], [0.9, 1.1, 0.24], '#7d8794', { bevel: 0.05, bottom: '#4e5663' }), tube([0, 1.1, 0], 0.44, 0.24, '#7d8794', { turn: [90, 0, 0], sides: 14 }), box([0, 0.08, 0], [1.2, 0.16, 0.6], '#5b6370')],
  pew: [box([0, 0.46, 0], [1.9, 0.08, 0.6], '#7a4c2b'), box([0, 0.7, -0.3], [1.9, 0.52, 0.07], '#6a4024', { bevel: 0.02 }), box([-0.9, 0.45, 0], [0.08, 0.9, 0.7], WOOD2), box([0.9, 0.45, 0], [0.08, 0.9, 0.7], WOOD2)],
  altar: [box([0, 0.5, 0], [2, 1, 1.2], '#8e889c', { bevel: 0.05, bottom: '#5c5768' }), box([0, 1.05, 0], [2, 0.12, 1.4], '#c9bfa5', { bevel: 0.03 }), box([0, 0.8, 0.65], [0.7, 0.5, 0.02], '#8c2f3a')],
  cart: [box([0, 0.85, 0], [1.3, 0.55, 1.8], '#8a5a35', { bottom: '#5f3b22', bevel: 0.03 }), hoop([-0.75, 0.5, 0], 0.46, 0.06, WOOD2, [0, 0, 90]), hoop([0.75, 0.5, 0], 0.46, 0.06, WOOD2, [0, 0, 90]), tube([0, 0.5, 0], 0.05, 1.5, DARK, { turn: [0, 0, 90] }), ball([-0.2, 1.15, 0.2], 0.36, '#cdbb86', { scale: [1, 0.7, 1.2] }), ball([0.25, 1.12, -0.35], 0.32, '#bfa872', { scale: [1, 0.75, 1.2] })],
  press: [box([0, 0.5, 0], [1.6, 1, 1.4], '#4f5b69', { bevel: 0.05, bottom: '#333b47' }), box([-0.6, 1.5, 0], [0.24, 1.3, 0.5], STEEL), box([0.6, 1.5, 0], [0.24, 1.3, 0.5], STEEL), box([0, 2.05, 0], [1.6, 0.3, 0.7], '#5d6a7a', { bevel: 0.05 }), tube([0, 1.6, 0], 0.13, 0.7, '#c9ced6'), box([0, 1.2, 0], [0.9, 0.16, 0.7], DARK), box([0.3, 0.85, 0.71], [0.2, 0.2, 0.02], '#7dffb0', { bright: true })],
  tree: [tube([0, 1.6, 0], 0.24, 3.2, '#4a4048', { top: 0.14, sides: 7 }), tube([0.45, 2.7, 0.1], 0.09, 1.5, '#4a4048', { top: 0.03, turn: [0, 0, -48], sides: 6 }), tube([-0.5, 3.1, -0.1], 0.09, 1.6, '#4a4048', { top: 0.03, turn: [0, 0, 42], sides: 6 }), tube([0.1, 3.6, 0.4], 0.08, 1.5, '#4a4048', { top: 0.03, turn: [35, 0, 8], sides: 6 }), tube([0, 3.9, -0.3], 0.08, 1.4, '#4a4048', { top: 0.03, turn: [-25, 0, -10], sides: 6 })],
  cabin: [box([0, 1.5, 0], [2, 2.3, 1.9], '#8c3b38', { bottom: '#5a2529' }), box([0, 1.9, 0.96], [1.5, 0.9, 0.03], '#ffd98a', { bright: true }), box([0, 2.7, 0], [2.06, 0.2, 2], '#e6d3a1'), box([0, 0.25, 0], [1.9, 0.3, 1.7], DARK), tube([0, 3.3, 0], 0.06, 1.1, STEEL)],
  bed: [box([0, 0.35, 0], [1.3, 0.3, 1.9], '#6a4024'), box([0, 0.58, 0], [1.2, 0.2, 1.8], '#d9cfb8', { bevel: 0.05 }), box([0, 0.72, 0.62], [0.8, 0.14, 0.4], '#f6ecd4', { bevel: 0.05 }), box([0, 0.7, -0.35], [1.24, 0.08, 1], '#51606b', { bevel: 0.03 })],
  stove: [box([0, 0.62, 0], [1.7, 1.24, 1.5], '#4c4650', { bevel: 0.05, bottom: '#2f2b33' }), box([0, 0.55, -0.76], [0.8, 0.5, 0.03], '#ff9a4a', { bright: true }), tube([0.4, 2.3, 0.3], 0.16, 2.2, '#3a3540')],
  lamppost: [tube([0.8, 1.45, 0.8], 0.06, 2.9, DARK, { sides: 8 }), tube([0.8, 0.12, 0.8], 0.16, 0.24, DARK, { sides: 8 }), box([0.8, 3.05, 0.8], [0.3, 0.36, 0.3], '#ffdf9c', { bright: true }), tube([0.8, 3.32, 0.8], 0.26, 0.2, DARK, { top: 0.04, sides: 4 }), box([0.8, 2.84, 0.8], [0.36, 0.05, 0.36], DARK)],
  lantern: [tube([0, 3.15, 0], 0.02, 0.5, DARK, { sides: 5 }), box([0, 2.75, 0], [0.26, 0.32, 0.26], '#ffdf9c', { bright: true }), box([0, 2.94, 0], [0.34, 0.06, 0.34], DARK), box([0, 2.57, 0], [0.34, 0.05, 0.34], DARK)],
  candles: [...[[0.7, 0.7, 0.34], [0.52, 0.78, 0.2], [0.82, 0.5, 0.26], [0.62, 0.55, 0.14]].flatMap(([x, z, h]) => [tube([x, h / 2, z], 0.06, h, '#fff0cc', { sides: 8 }), ball([x, h + 0.07, z], 0.03, FLAME, { scale: [0.8, 2, 0.8], bright: true, detail: 5 })]), ball([0.68, 0.01, 0.64], 0.3, WAX2, { scale: [1, 0.1, 1] })],
};

/** Everything that is not part of the building goes to the stage under these names. */
export function buildModels(stage: Stage3D): void {
  const make = (name: string, parts: Part[], paint?: Paint): void => stage.model(name, parts, paint);
  for (const [name, f] of Object.entries(FIGURES)) {
    // The candle on the head lights its own bearer; that is worked out in the space of every part.
    const [hx, hy, hz] = f.joints.head, [fx, fy, fz] = f.flame, eye = name === 'wick' ? '#ff8a3a' : '#ffb765';
    const lit = (joint: P3, power: number): { lamps: Light[]; cut: number } => ({ lamps: [{ at: [hx + fx - joint[0], hy + fy - joint[1] + 0.1, hz + fz + 0.45 - joint[2]], color: eye, radius: 1.6 * hy, power: power }], cut: 1 });
    stage.model(name + '-body', f.body, lit([0, 0, 0], 2)); stage.model(name + '-head', f.head, lit(f.joints.head, 1.3)); stage.model(name + '-arm', f.arm, lit(f.joints.arm, 1.7)); stage.model(name + '-leg', f.leg, lit(f.joints.leg, 1.7));
  }
  for (const [name, parts] of Object.entries(SHELLS)) make(name + '-shell', parts!);
  for (const [name, g] of Object.entries(GUN_MODELS)) make('hold-' + name, g.parts, 'shine');
  for (const [name, parts] of Object.entries(ITEM_MODELS)) make('item-' + name, parts);
  make('puddle', [ball([0, 0.02, 0], 0.62, WAX2, { scale: [1, 0.07, 0.85], detail: 8 }), ball([0.4, 0.015, 0.25], 0.3, WAX, { scale: [1, 0.09, 1] }), ball([-0.42, 0.015, -0.2], 0.26, WAX, { scale: [1, 0.09, 1] })]);
  make('shard', [box([0, 0, 0], [0.09, 0.06, 0.12], '#efe0b6', { bevel: 0.02 })]);
  make('ball', [ball([0, 0, 0], 0.24, '#ffc04a', { bright: true }), ball([0.04, 0.05, 0], 0.2, '#fff0b8', { bright: true })], 'shine');
  make('beam', [box([0, 0, 0.5], [0.09, 0.09, 1], '#5fd0ff50', { bright: true }), box([0, 0, 0.5], [0.035, 0.035, 1], '#e8fcffc0', { bright: true })], 'glow');
  make('ring', [hoop([0, 0, 0], 1, 0.05, '#ff9a4a')], 'glow');
}
