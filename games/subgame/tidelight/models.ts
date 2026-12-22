// Every 3D model of the game, built from simple parts. Nothing is imported.
// One unit is about one metre. x right, y up, z forward: the runner is mostly seen from behind.
import type { Part, Stage3D } from '../../../engine/api/stage3d';

export const LANE = 2.2;
export const TILE = 8;
/** Half the length of the hole in a broken stretch of the causeway. */
export const HOLE = 2.3;

type V = [number, number, number];
const box = (size: V, at: V, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, ...more });

const C = {
  stone: '#d9c7a4', stoneLow: '#8d7a68', slab: '#e8d9b8', slabDark: '#c9b590', kerb: '#b49c7c', moss: '#7fa56a',
  wood: '#b97a4b', woodDark: '#7d4e33', bark: '#8f6242', rope: '#e6d2a4', net: '#58b3a5',
  rock: '#7c7f95', rockLow: '#4d5068', white: '#fbf4e6', red: '#e2574c', teal: '#2f9c95', tealDark: '#1f6f74', yellow: '#ffc94d',
  skin: '#ffd3ae', hair: '#5a3b32', lamp: '#fff3b8', coral: '#ff7f6e', leaf: '#3f9a6a', leafDark: '#2d7a58',
};

/** The road surface between z0 and z1, with slabs laid in a pattern that depends on `seed`. */
function road(z0: number, z1: number, seed: number): Part[] {
  const w = LANE * 3 + 0.7, len = z1 - z0, mid = (z0 + z1) / 2;
  const list: Part[] = [box([w, 1.5, len], [0, -0.75, mid], C.stone, { bottom: C.stoneLow })];
  for (const s of [-1, 1]) list.push(box([0.42, 0.34, len], [s * (w / 2 - 0.1), 0.1, mid], C.kerb, { bevel: 0.08 }));
  let k = seed;
  const next = (): number => { k = (k * 1103515245 + 12345) % 2147483648; return k / 2147483648; };
  const rows = Math.max(1, Math.round(len / 2));
  for (let lane = -1; lane <= 1; lane++) for (let i = 0; i < rows; i++) {
    const z = z0 + ((i + 0.5) * len) / rows, wide = LANE - 0.22, long = len / rows - 0.16;
    list.push(box([wide, 0.05, long], [lane * LANE, 0.01, z], next() < 0.3 ? C.slabDark : C.slab));
    if (next() < 0.16) list.push(box([0.5 + next() * 0.5, 0.05, 0.4], [lane * LANE + (next() - 0.5) * 1.2, 0.03, z + (next() - 0.5) * 0.9], C.moss));
  }
  return list;
}

const star = (n: number, outer: number, inner: number): [number, number][] =>
  Array.from({ length: n * 2 }, (_, i) => { const r = i % 2 ? inner : outer, a = (i * Math.PI) / n + Math.PI / 2; return [Math.cos(a) * r, Math.sin(a) * r]; });

/** A flat round spot under things; the only shadow in the game. */
const shadow = (radius: number): Part[] => [{ kind: 'cylinder', radius, height: 0.01, sides: 14, color: '#2a1f3a55', bright: true }];

function lighthouse(): Part[] {
  const list: Part[] = [
    { kind: 'cylinder', radius: 5.2, top: 4, height: 2.4, sides: 9, smooth: false, at: [0, -0.4, 0], color: C.rock },
    { kind: 'cylinder', radius: 3, top: 2.4, height: 1.2, sides: 8, smooth: false, at: [2.4, 0, -2.2], color: C.rockLow },
  ];
  for (let i = 0; i < 5; i++) list.push({ kind: 'cylinder', radius: 2.05 - i * 0.2, top: 1.87 - i * 0.2, height: 2.3, sides: 14, at: [0, 1.9 + i * 2.3, 0], color: i % 2 ? C.red : C.white });
  list.push(
    rod(1.7, 0.3, [0, 12.4, 0], C.tealDark, { sides: 14 }), rod(0.92, 1.7, [0, 13.4, 0], C.lamp, { bright: true, sides: 10 }),
    rod(1.45, 1.1, [0, 14.8, 0], C.red, { top: 0, sides: 12 }), ball(0.22, [0, 15.4, 0], C.yellow),
    box([0.9, 1.6, 0.3], [-1.72, 1.5, -1.1], C.woodDark, { turn: [0, 57, 0] }),
  );
  for (let i = 0; i < 4; i++) list.push(box([0.4, 0.6, 0.2], [-1.62 + i * 0.05, 4 + i * 2, -0.95 + i * 0.05], C.yellow, { turn: [0, 60, 0], bright: true }));
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; list.push(rod(0.05, 1.7, [Math.cos(a) * 1, 13.4, Math.sin(a) * 1], C.tealDark, { sides: 4 })); }
  return list;
}

function boat(hull: string, trim: string): Part[] {
  // Its deck is flat and 1.1 high: the runner can land on it and run along it.
  return [
    box([1.7, 0.9, 5], [0, 0.55, 0], hull, { bevel: 0.22, bottom: trim }), box([1.86, 0.18, 5.1], [0, 1, 0], trim, { bevel: 0.05 }),
    box([1.4, 0.04, 4.4], [0, 1.09, 0], C.wood), box([1.1, 0.8, 0.5], [0, 0.6, -2.7], hull, { bevel: 0.2 }), box([1.1, 0.8, 0.6], [0, 0.6, 2.75], hull, { bevel: 0.2 }),
    box([1.4, 0.03, 0.1], [0, 1.11, -0.9], C.woodDark), box([1.4, 0.03, 0.1], [0, 1.11, 0.9], C.woodDark),
    { kind: 'plate', points: star(5, 0.42, 0.2), depth: 0.05, at: [0, 0.6, -2.98], color: C.white },
  ];
}

function net(width: number): Part[] {
  const list: Part[] = [];
  const half = width / 2;
  for (const s of [-1, 1]) list.push(rod(0.11, 3.1, [s * half, 1.5, 0], C.woodDark, { sides: 7 }), ball(0.2, [s * half, 3.05, 0], C.red), rod(0.26, 0.2, [s * half, 0.1, 0], C.rockLow, { sides: 7 }));
  list.push(rod(0.07, width, [0, 2.8, 0], C.rope, { turn: [0, 0, 90], sides: 6 }));
  const n = Math.round(width / 0.32);
  for (let i = 1; i < n; i++) list.push(box([0.05, 1.55, 0.05], [-half + (i * width) / n, 2, 0], C.net));
  for (let i = 0; i < 5; i++) list.push(box([width, 0.05, 0.05], [0, 1.25 + i * 0.35, 0], C.net));
  // The floats mark the lower edge: this is what has to be ducked under.
  const m = Math.round(width / 0.55);
  for (let i = 0; i <= m; i++) list.push(ball(0.15, [-half + 0.1 + (i * (width - 0.2)) / m, 1.2, 0], i % 2 ? C.yellow : C.coral, { detail: 5 }));
  return list;
}

function log(width: number): Part[] {
  const list: Part[] = [
    rod(0.36, width, [0, 0.4, 0], C.bark, { turn: [0, 0, 90], sides: 9 }), rod(0.3, 0.04, [width / 2, 0.4, 0], C.rope, { turn: [0, 0, 90], sides: 9 }), rod(0.3, 0.04, [-width / 2, 0.4, 0], C.rope, { turn: [0, 0, 90], sides: 9 }),
    rod(0.1, 0.6, [width * 0.22, 0.8, 0], C.bark, { turn: [0, 0, -30], top: 0.05, sides: 6 }),
  ];
  for (let i = 0; i < Math.round(width); i++) list.push(ball(0.18, [-width / 2 + 0.5 + i, 0.66, -0.2], i % 2 ? C.leaf : C.moss, { scale: [1.3, 0.6, 1], detail: 4 }));
  return list;
}

/** Makes all models under their names. The runner's own parts are put together in runner.ts. */
export function makeModels(s: Stage3D): void {
  const h = TILE / 2;
  for (let i = 0; i < 3; i++) s.model('road' + i, road(-h, h, 17 + i * 31));
  s.model('roadHole', [
    ...road(-h, -HOLE, 5), ...road(HOLE, h, 9),
    ...[-1, 1].flatMap((d) => [-2.4, -0.6, 1.3].map((x, i): Part => ({ kind: 'cylinder', radius: 0.7 - i * 0.12, top: 0.45, height: 0.9, sides: 6, smooth: false, at: [x * d, -0.75, d * (HOLE + 0.1)], color: C.stoneLow }))),
  ]);
  s.model('post', [rod(0.13, 1.7, [0, 0.8, 0], C.woodDark, { sides: 6 }), rod(0.24, 0.2, [0, 0.1, 0], C.rockLow, { sides: 6 }), box([0.5, 0.07, 0.07], [0, 1.6, 0], C.woodDark)]);
  s.model('postLamp', [ball(0.19, [0, 1.32, 0], C.lamp, { detail: 6 })], 'shine');

  // Obstacles, all standing on y = 0.
  s.model('log', log(1.9));
  s.model('logWide', log(LANE * 3));
  s.model('net', net(2));
  s.model('netWide', net(LANE * 3 + 0.4));
  s.model('rock', [
    { kind: 'sphere', radius: 1, scale: [0.95, 1.5, 0.8], detail: 5, smooth: false, at: [0, 0.9, 0], turn: [0, 20, 6], color: C.rock },
    { kind: 'sphere', radius: 0.6, scale: [1, 0.8, 1], detail: 4, smooth: false, at: [0.45, 0.3, -0.35], color: C.rockLow },
    { kind: 'sphere', radius: 0.45, scale: [1, 0.6, 1], detail: 4, smooth: false, at: [-0.5, 0.2, -0.4], color: C.rock },
    ball(0.5, [-0.05, 2.2, 0], C.moss, { scale: [1.1, 0.35, 0.9], detail: 5 }),
    { kind: 'plate', points: star(5, 0.3, 0.13), depth: 0.12, at: [0.2, 1.3, -0.78], turn: [12, 0, 15], color: C.coral },
  ]);
  s.model('boat0', boat(C.teal, C.white));
  s.model('boat1', boat(C.red, C.yellow));
  s.model('crab', [
    ball(0.52, [0, 0.42, 0], C.coral, { scale: [1.25, 0.62, 0.9], detail: 7 }), rod(0.05, 0.3, [-0.2, 0.78, -0.1], C.coral, { sides: 5 }), rod(0.05, 0.3, [0.2, 0.78, -0.1], C.coral, { sides: 5 }),
    ball(0.13, [-0.2, 0.95, -0.1], C.white, { detail: 6 }), ball(0.13, [0.2, 0.95, -0.1], C.white, { detail: 6 }), ball(0.07, [-0.2, 0.96, -0.2], C.hair, { detail: 4 }), ball(0.07, [0.2, 0.96, -0.2], C.hair, { detail: 4 }),
    ball(0.25, [-0.85, 0.55, -0.2], C.red, { scale: [1, 1.1, 0.7], detail: 6 }), ball(0.25, [0.85, 0.55, -0.2], C.red, { scale: [1, 1.1, 0.7], detail: 6 }),
    ...[-1, 1].flatMap((d) => [-0.3, 0, 0.3].map((z) => rod(0.05, 0.5, [d * 0.62, 0.2, z], C.red, { turn: [0, 0, d * 40], sides: 5 }))),
  ]);

  // Things to take.
  s.model('light', [
    rod(0.27, 0.36, [0, 0.18, 0], '#ffd23a', { top: 0, sides: 6, bright: true }), rod(0, 0.3, [0, -0.15, 0], '#ff9a22', { top: 0.27, sides: 6, bright: true }),
  ], 'shine');
  s.model('shell', [
    { kind: 'plate', points: [[0, -0.5], [0.3, -0.42], [0.62, 0.05], [0.5, 0.42], [0.2, 0.6], [-0.2, 0.6], [-0.5, 0.42], [-0.62, 0.05], [-0.3, -0.42]], depth: 0.26, color: '#ff9ecb' },
    ...[-40, -20, 0, 20, 40].map((a): Part => box([0.06, 0.8, 0.32], [-Math.sin((a * Math.PI) / 180) * 0.12, 0.08, 0], '#ffe3f1', { turn: [0, 0, a] })),
  ], 'shine');
  s.model('bubble', [{ kind: 'sphere', radius: 0.55, detail: 9, color: '#8fe6ff77' }, { kind: 'sphere', radius: 0.12, at: [-0.2, 0.25, -0.42], color: '#ffffffdd', bright: true }], 'clear');
  s.model('kite', [
    { kind: 'plate', points: [[0, 0.75], [0.55, 0.1], [0, -0.75], [-0.55, 0.1]], depth: 0.08, color: '#7fd96a' }, box([0.07, 1.45, 0.14], [0, 0, 0], C.white), box([1.05, 0.07, 0.14], [0, 0.1, 0], C.white),
    ball(0.1, [0, -0.95, 0], C.red, { detail: 4 }), ball(0.1, [0.08, -1.15, 0], C.yellow, { detail: 4 }),
  ], 'shine');
  s.model('halo', [{ kind: 'cylinder', radius: 0.85, height: 0.02, sides: 16, color: '#ffd98a0c', turn: [90, 0, 0], bright: true }], 'glow');

  // Along the way.
  s.model('lighthouse', lighthouse());
  s.model('lamp', [ball(1.25, [0, 0, 0], '#fff6c8', { bright: true, detail: 8 })], 'shine');
  s.model('beam', [
    { kind: 'cylinder', radius: 0.5, top: 3.4, height: 34, sides: 10, at: [0, 0, 17], turn: [90, 0, 0], color: '#ffe09014', bright: true },
    { kind: 'cylinder', radius: 0.5, top: 3.4, height: 34, sides: 10, at: [0, 0, -17], turn: [-90, 0, 0], color: '#ffe09014', bright: true },
  ], 'glow');
  s.model('stack', [
    { kind: 'cylinder', radius: 2.4, top: 1.5, height: 6, sides: 7, smooth: false, at: [0, 1.6, 0], color: C.rock }, { kind: 'cylinder', radius: 1.6, top: 0.9, height: 3, sides: 6, smooth: false, at: [1.9, 0.4, -0.8], color: C.rockLow },
    ball(1.7, [0, 4.6, 0], C.moss, { scale: [1, 0.35, 1], detail: 6, smooth: false }),
  ]);
  s.model('isle', [
    { kind: 'cylinder', radius: 4.2, top: 3, height: 1.6, sides: 9, smooth: false, at: [0, -0.4, 0], color: C.stone }, ball(2.6, [0, 0.5, 0], C.moss, { scale: [1.1, 0.4, 1], detail: 6, smooth: false }),
    rod(0.2, 2.6, [-0.3, 2, 0], C.woodDark, { turn: [0, 0, 8], sides: 6 }), rod(1.3, 1.6, [-0.4, 3.2, 0], C.leaf, { top: 0, sides: 7, smooth: false }), rod(1.05, 1.5, [-0.45, 4, 0], C.leafDark, { top: 0, sides: 7, smooth: false }), rod(0.75, 1.3, [-0.5, 4.8, 0], C.leaf, { top: 0, sides: 7, smooth: false }),
    rod(0.14, 1.7, [1.4, 1.5, -0.8], C.woodDark, { sides: 6 }), rod(0.85, 1.3, [1.4, 2.6, -0.8], C.leafDark, { top: 0, sides: 7, smooth: false }),
  ]);
  s.model('hut', [
    ...[-1, 1].flatMap((x) => [-1, 1].map((z) => rod(0.12, 3, [x, 0.3, z], C.woodDark, { sides: 6 }))), box([3, 0.2, 3], [0, 1.6, 0], C.wood), box([2.1, 1.7, 2.1], [0, 2.5, 0], C.white, { bottom: '#e0d2ba' }),
    { kind: 'plate', points: [[-1.6, 0], [0, 1.2], [1.6, 0]], depth: 2.7, at: [0, 3.3, 0], color: C.red }, box([0.6, 0.7, 0.1], [-0.4, 2.6, -1.06], C.yellow, { bright: true }), box([0.1, 0.7, 0.6], [-1.06, 2.6, 0.2], C.yellow, { bright: true }), box([0.1, 0.7, 0.6], [1.06, 2.6, 0.2], C.yellow, { bright: true }),
  ]);
  s.model('sail', [
    box([1.3, 0.7, 3.6], [0, 0.2, 0], C.woodDark, { bevel: 0.25 }), rod(0.08, 5, [0, 2.7, 0.2], C.wood, { sides: 6 }),
    { kind: 'plate', points: [[0.1, 0], [2.1, 0], [0.1, 3.9]], depth: 0.08, at: [0, 1, 0.2], turn: [0, 70, 0], color: C.white }, { kind: 'plate', points: [[-0.1, 0], [-1.3, 0], [-0.1, 3.1]], depth: 0.08, at: [0, 1, 0.2], turn: [0, 70, 0], color: C.coral },
  ]);
  s.model('buoy', [rod(0.7, 0.7, [0, 0.1, 0], C.red, { top: 0.55, sides: 10 }), rod(0.5, 1.4, [0, 1, 0], C.white, { top: 0.16, sides: 8 }), ball(0.24, [0, 1.85, 0], C.yellow, { bright: true, detail: 5 })]);
  s.model('coral', [
    rod(0.35, 1.9, [0, 0.4, 0], C.coral, { top: 0.16, turn: [0, 0, 12], sides: 7 }), rod(0.26, 1.4, [0.7, 0.3, 0.2], '#ffb1c8', { top: 0.12, turn: [0, 0, -18], sides: 7 }), rod(0.22, 1.2, [-0.6, 0.3, -0.2], '#ffb86b', { top: 0.1, turn: [10, 0, 28], sides: 7 }),
    { kind: 'sphere', radius: 0.9, scale: [1.3, 0.5, 1], detail: 5, smooth: false, at: [0, -0.4, 0], color: C.rockLow },
  ]);

  // The sea and the tide that follows the runner.
  // Haze is worked out at the corners of a part, so the water is a patchwork: one big sheet would be all haze.
  // Light over the shallows beside the road, deeper further out.
  const SEA = ['#37aebc', '#2c9cb4', '#2388a8', '#1c7498', '#186688'];
  const sea: Part[] = [], edges = [-200, -90, -45, -24, -12, 0, 12, 24, 45, 90, 200];
  for (let i = 0; i + 1 < edges.length; i++) for (let z = -10; z < 130; z += 10) sea.push(box([edges[i + 1] - edges[i], 0.2, 10], [(edges[i] + edges[i + 1]) / 2, 0, z + 5], SEA[Math.min(4, Math.abs(i - 4.5) - 0.5)]));
  s.model('sea', sea);
  s.model('glint', [box([1.7, 0.02, 0.16], [0, 0, 0], '#c9f6f1aa', { bright: true }), box([1, 0.02, 0.12], [0.7, 0, 0.5], '#c9f6f177', { bright: true })], 'clear');
  s.model('gleam', [box([2.4, 0.02, 0.14], [0, 0, 0], '#ffe3a8b0', { bright: true }), box([1.3, 0.02, 0.1], [-0.8, 0, 0.6], '#ffe3a880', { bright: true })], 'clear');
  s.model('foam', [box([0.55, 0.06, TILE], [0, 0, 0], '#ffffffb0', { bright: true })], 'clear');
  const crest: Part[] = [{ kind: 'cylinder', radius: 1.5, height: 26, sides: 14, at: [0, 0.1, -0.7], turn: [0, 0, 90], color: '#2f9db4e6' }];
  for (let i = 0; i < 22; i++) crest.push(ball(0.5 + ((i * 7) % 5) * 0.09, [-11.6 + i * 1.1, 1.35 + ((i * 3) % 4) * 0.12, 0.25 + ((i * 5) % 3) * 0.16], '#f4feffee', { detail: 5 }));
  s.model('tide', crest, 'clear');

  s.model('shadow', shadow(0.55), 'clear');
  s.model('shadowBig', shadow(1.1), 'clear');

  // The keeper's child, in pieces that move. The joints sit at y = 0 of each piece.
  s.model('kidBody', [
    box([0.72, 0.72, 0.46], [0, 0.42, 0], C.teal, { bevel: 0.14, bottom: C.tealDark }), box([0.84, 0.18, 0.56], [0, 0.1, 0], C.teal, { bevel: 0.06, bottom: C.tealDark }), box([0.86, 0.05, 0.58], [0, 0.03, 0], C.white, { bevel: 0.02 }),
    box([0.54, 0.16, 0.54], [0, 0.78, 0], C.coral, { bevel: 0.06 }), box([0.16, 0.5, 0.08], [0.24, 0.55, -0.3], C.coral, { turn: [-14, 0, -8], bevel: 0.03 }),
  ]);
  // A knitted cap with a bobble, in the colours of the lighthouse.
  s.model('kidHead', [
    ball(0.36, [0, 0.3, 0], C.skin, { detail: 8 }), ball(0.385, [0, 0.31, -0.05], C.hair, { scale: [1, 0.95, 0.95], detail: 7 }),
    rod(0.42, 0.14, [0, 0.44, 0], C.white, { sides: 14 }), rod(0.4, 0.12, [0, 0.56, 0], C.red, { top: 0.36, sides: 14 }), rod(0.36, 0.1, [0, 0.66, 0], C.white, { top: 0.28, sides: 14 }), rod(0.28, 0.1, [0, 0.75, 0], C.red, { top: 0.12, sides: 14 }),
    ball(0.13, [0, 0.86, 0], C.white, { detail: 5 }), ball(0.05, [-0.13, 0.27, 0.34], C.hair, { detail: 4 }), ball(0.05, [0.13, 0.27, 0.34], C.hair, { detail: 4 }),
  ]);
  s.model('kidArm', [box([0.2, 0.52, 0.22], [0, -0.2, 0], '#38aaa2', { bevel: 0.07 }), ball(0.12, [0, -0.5, 0], C.white, { detail: 5 })]);
  s.model('kidLeg', [box([0.24, 0.36, 0.26], [0, -0.14, 0], '#3a4f7a', { bevel: 0.05 }), box([0.27, 0.26, 0.4], [0, -0.4, 0.05], C.yellow, { bevel: 0.07 })]);
  // The lamp on the back: frame here, light separately, so that it can grow.
  s.model('pack', [box([0.44, 0.08, 0.34], [0, 0, 0], C.wood, { bevel: 0.02 }), box([0.44, 0.08, 0.34], [0, 0.6, 0], C.wood, { bevel: 0.02 }), rod(0.2, 0.16, [0, 0.7, 0], C.wood, { top: 0.05, sides: 8 }), ...[-1, 1].flatMap((x) => [-1, 1].map((z) => box([0.05, 0.6, 0.05], [x * 0.18, 0.3, z * 0.13], C.woodDark)))]);
  s.model('packLight', [ball(0.2, [0, 0, 0], '#fff2a8', { detail: 7, bright: true })], 'shine');
  s.model('packGlow', [ball(0.55, [0, 0, 0], '#ffc85a12', { detail: 8, bright: true })], 'glow');
  s.model('strings', [rod(0.02, 3.4, [0, 1.7, 0], C.white, { sides: 4 })]);
  s.model('kiteBig', [{ kind: 'plate', points: [[0, 1.5], [1.5, 0.1], [0, -1.1], [-1.5, 0.1]], depth: 0.1, color: '#7fd96a' }, box([0.1, 2.5, 0.16], [0, 0.2, 0], C.white), box([2.9, 0.1, 0.16], [0, 0.1, 0], C.white)], 'shine');
}
