// Colours and every 3D model, built from simple parts. Nothing is imported.
// One unit is about one metre: x right, y up, z down the slope.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#1d2b4f', paper: '#ffffff', gold: '#ffd257', dim: '#c4d3ee', main: '#e4593f', side: '#33538c', bar: '#1d2b4fd9', small: '#56c8b4', wood: '#d39a5b', ice: '#7cc4f5' };

/** The slope drops this much per metre. Things on the ground are tipped by LEAN degrees. */
export const DROP = 0.2;
export const LEAN = (Math.atan(DROP) * 180) / Math.PI;
export const groundY = (z: number): number => -DROP * z;
export const TILE = 24;

/** Morning, noon, sunset, night: three slopes each. */
export const MOODS: Mood[] = [
  { sky: { top: '#3f8fe6', horizon: '#bcdcfb', bottom: '#d3e6fb' }, fog: { color: '#cfe3fb', near: 50, far: 90 }, tint: '#ffffff' },
  { sky: { top: '#2f86de', horizon: '#c8e8ff', bottom: '#dcefff' }, fog: { color: '#c4e2fb', near: 52, far: 90 }, tint: '#ffffff' },
  { sky: { top: '#5a4fa3', horizon: '#ffa684', bottom: '#f2b7b0' }, fog: { color: '#f0b5b0', near: 47, far: 88 }, tint: '#ffdfd6' },
  { sky: { top: '#0c1740', horizon: '#48659f', bottom: '#33497f' }, fog: { color: '#3c5488', near: 44, far: 86 }, tint: '#a3b4ea' },
];
export const LIGHT = { dir: [0.5, -1, 0.55] as [number, number, number], sun: 0.42, ambient: 0.68 };

type V = [number, number, number];
const box = (size: V, at: V, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, ...more });

const C = { snow: '#82aeec', shade: '#7099dc', wood: '#b9793f', woodDark: '#80502c', stone: '#8b90a6', stoneDark: '#666b84', red: '#e4593f', pine: '#2f7d68', pineDark: '#256655', gold: '#ffc93c', coal: '#2c3048', carrot: '#ff8a3c', go: '#5fe08a', no: '#ff5d5d' };

/** The same row of numbers every time, for scattering small things. */
function dice(seed: number): () => number { let k = seed; return () => { k = (k * 1103515245 + 12345) % 2147483648; return k / 2147483648; }; }

function ground(seed: number): Part[] {
  const r = dice(seed), list: Part[] = [];
  // Short pieces, because haze is worked out at the corners.
  for (let i = 0; i < 3; i++) {
    const z = (i - 1) * (TILE / 3);
    list.push(box([14, 1, TILE / 3], [0, -0.5, z], C.snow));
    for (const s of [-1, 1]) { list.push(box([24, 1, TILE / 3], [s * 19, -0.1, z], C.shade)); list.push(ball(1.5, [s * (7.6 + r() * 0.4), -0.35, z + r() * 3], C.snow, { scale: [1, 0.75 + r() * 0.3, 3], detail: 6 })); }
  }
  for (let i = 0; i < 9; i++) list.push(box([0.7 + r() * 1.6, 0.02, 0.14], [(r() - 0.5) * 11, 0.01, (r() - 0.5) * TILE], '#aac4ea'));
  return list;
}

function powder(): Part[] {
  const r = dice(5), list: Part[] = [];
  for (let i = 0; i < 5; i++) list.push(box([5.3, 0.1, 5], [0, 0.04, i * 5 - 10], '#ffffff', { bright: true }));
  // Heaps in rows, each with its blue shadow, and sparkles that say "take me".
  for (let i = 0; i < 40; i++) {
    const x = ((i % 4) - 1.5) * 1.25 + (r() - 0.5) * 0.5, z = Math.floor(i / 4) * 2.45 - 11 + (r() - 0.5), q = 0.55 + r() * 0.3;
    list.push(ball(q, [x, 0.1, z], '#ffffff', { scale: [1.15, 0.62, 1], detail: 6 }), box([q * 1.9, 0.02, q * 1.1], [x + 0.16, 0.1, z - q * 0.55], '#cfe0fb', { bright: true }));
  }
  for (let i = 0; i < 22; i++) list.push({ kind: 'plate', points: star(4, 0.24, 0.06), depth: 0.02, at: [(r() - 0.5) * 4.6, 0.62, (r() - 0.5) * 23], color: i % 2 ? '#ffd84d' : '#6fb6ff', bright: true });
  return list;
}
function warm(): Part[] {
  const r = dice(9), list: Part[] = [];
  for (let i = 0; i < 5; i++) list.push(box([5.3, 0.06, 5], [0, 0.02, i * 5 - 10], '#c9794f', { bright: true }));
  for (let i = 0; i < 8; i++) for (let k = 0; k < 3; k++) list.push(ball(0.8, [(k - 1) * 1.7 + (r() - 0.5) * 0.3 + (i % 2 ? 0.25 : -0.25), 0, i * 3.1 - 10.9 + (r() - 0.5) * 0.4], r() < 0.4 ? '#7d5a5c' : '#694d57', { scale: [1.02, 0.22, 1.6], detail: 6 }));
  for (let i = 0; i < 12; i++) list.push(box([0.5, 0.03, 0.12], [(r() - 0.5) * 4.6, 0.2, (r() - 0.5) * 23], '#ffb45e', { bright: true, turn: [0, r() * 180, 0] }));
  return list;
}

const FENCE = 7.3; // fence and ice wall are always this wide
function fence(go: boolean): Part[] {
  const list: Part[] = [];
  for (let i = 0; i <= 5; i++) list.push(box([0.3, 1.9, 0.3], [(i / 5 - 0.5) * (FENCE - 0.3), 0.75, 0], C.woodDark, { bevel: 0.06 }), box([0.42, 0.16, 0.42], [(i / 5 - 0.5) * (FENCE - 0.3), 1.74, 0], '#ffffff', { bevel: 0.06 }));
  for (const y of [0.55, 1.2]) list.push(box([FENCE, 0.34, 0.16], [0, y, -0.12], y > 1 ? C.wood : '#c98a4c', { bevel: 0.04 }));
  mark(list, go, 2.35);
  return list;
}
function ice(go: boolean): Part[] {
  const list: Part[] = [];
  for (let i = 0; i < 5; i++) {
    const h = 2.1 + ((i * 7) % 3) * 0.25;
    list.push(box([FENCE / 5 - 0.05, h, 0.8], [(i - 2) * (FENCE / 5), h / 2 - 0.2, 0], i % 2 ? '#8fd0fa' : '#a8dcfd', { bevel: 0.14, bottom: '#5da6e6' }), box([0.12, h * 0.55, 0.03], [(i - 2) * (FENCE / 5) - 0.35, h / 2, -0.41], '#e9f8ff', { turn: [0, 0, -14], bright: true }));
  }
  mark(list, go, 2.9);
  return list;
}
/** A row of small flags: green and flying when the ball is big enough to break through, red and hanging when not. */
function mark(list: Part[], go: boolean, y: number): void {
  for (const x of [-2.4, 0, 2.4]) list.push(rod(0.05, 0.9, [x, y, 0], C.coal, { sides: 5 }), { kind: 'plate', points: go ? [[0, 0.42], [0.85, 0.12], [0, -0.2]] : [[0, 0.42], [0.42, 0.34], [0.36, -0.45], [0.2, -0.3], [0, -0.5]], depth: 0.06, at: [x, y + 0.2, 0], color: go ? C.go : C.no, bright: true });
}
function crate(go: boolean): Part[] {
  const list: Part[] = [box([1.3, 1.2, 1.3], [0, 0.52, 0], '#cf9253', { bevel: 0.08 }), box([1.2, 0.14, 1.2], [0, 1.16, 0], '#ffffff', { bevel: 0.06 })];
  for (const a of [38, -38]) list.push(box([0.16, 1.4, 0.05], [0, 0.5, -0.66], C.woodDark, { turn: [0, 0, a] }));
  list.push(go ? ball(0.17, [0, 0.5, -0.7], C.go, { bright: true, detail: 6 }) : box([0.5, 0.13, 0.1], [0, 0.5, -0.72], C.no, { bright: true }));
  return list;
}

const star = (n: number, outer: number, inner: number): [number, number][] =>
  Array.from({ length: n * 2 }, (_, i) => { const r = i % 2 ? inner : outer, a = (i * Math.PI) / n + Math.PI / 2; return [Math.cos(a) * r, Math.sin(a) * r]; });

function house(wall: string, roof: string): Part[] {
  return [
    box([4.4, 3, 4], [0, 1.2, 0], wall, { bottom: '#c9b8a6' }), { kind: 'plate', points: [[-2.9, 0], [0, 2.3], [2.9, 0]], depth: 4.7, at: [0, 2.6, 0], color: roof },
    { kind: 'plate', points: [[-3, 0.15], [0, 2.55], [3, 0.15], [3, 0.4], [0, 2.95], [-3, 0.4]], depth: 4.9, at: [0, 2.6, 0], color: '#ffffff' },
    box([0.8, 0.9, 0.1], [-1.1, 1.5, -2.02], '#ffdf7e', { bright: true }), box([0.8, 0.9, 0.1], [1.1, 1.5, -2.02], '#ffdf7e', { bright: true }), box([0.8, 1.5, 0.1], [0, 0.6, -2.02], C.woodDark),
    box([0.6, 1.3, 0.6], [1.4, 4.6, 0.6], C.stoneDark),
  ];
}

export function makeModels(s: Stage3D): void {
  for (let i = 0; i < 3; i++) s.model('ground' + i, ground(11 + i * 17));
  s.model('powder', powder());
  s.model('warm', warm());
  s.model('track', [box([1, 0.02, 0.78], [0, 0.035, 0], '#a3bfe9', { bright: true })]);
  s.model('fence', fence(false)); s.model('fenceGo', fence(true));
  s.model('ice', ice(false)); s.model('iceGo', ice(true));
  s.model('crate', crate(false)); s.model('crateGo', crate(true));
  s.model('wall', [
    box([1.1, 1.9, 7], [0, 0.75, 0], C.stone, { bevel: 0.16, bottom: C.stoneDark }), box([1.25, 0.28, 7.1], [0, 1.8, 0], '#ffffff', { bevel: 0.12 }),
    ...[-2.2, 0, 2.2].flatMap((z): Part[] => [box([1.13, 0.5, 1], [0, 0.5, z], '#9ba0b5', { bevel: 0.06 })]), rod(0.1, 1, [0, 2.3, -3.1], C.coal, { sides: 6 }),
  ]);
  // Round and green: this ball fits. Square and red: it does not.
  for (const go of [true, false]) s.model(go ? 'lampGo' : 'lampNo', [go ? ball(0.36, [0, 0, 0], C.go, { bright: true, detail: 7 }) : box([0.6, 0.6, 0.6], [0, 0, 0], C.no, { bright: true, bevel: 0.06 }), rod(0.42, 0.2, [0, 0.34, 0], '#ffffff', { top: 0.2, sides: 8 })], 'shine');
  s.model('rock', [
    ball(1, [0, 0.45, 0], C.stone, { scale: [0.95, 0.95, 0.8], detail: 5, smooth: false }), ball(0.55, [0.5, 0.2, -0.4], C.stoneDark, { detail: 4, smooth: false }),
    ball(0.72, [-0.04, 1.02, 0.05], '#ffffff', { scale: [1, 0.45, 0.85], detail: 6 }),
  ]);
  const bell = (color: string, light: string): Part[] => [
    rod(0.34, 0.42, [0, 0, 0], color, { top: 0.2, sides: 10, bright: true }), ball(0.2, [0, 0.2, 0], light, { detail: 6, bright: true }), rod(0.4, 0.1, [0, -0.22, 0], light, { sides: 10, bright: true }), ball(0.11, [0, -0.32, 0], C.coal, { detail: 5 }),
  ];
  s.model('bell', bell('#ffbf2e', '#ffe07a'), 'shine');
  s.model('goldBell', [...bell('#ff6f91', '#ffd0dc'), { kind: 'plate', points: star(5, 0.3, 0.13), depth: 0.1, at: [0, 0.62, 0], color: '#fff3a8', bright: true }], 'shine');
  s.model('shadow', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 18, color: '#27407844', bright: true }], 'clear');

  // The ball turns, so its own parts are not lit; a still, see-through shell carries light and shade.
  const spots: Part[] = [ball(0.985, [0, 0, 0], '#ffffff', { detail: 14, bright: true })], r = dice(23);
  for (let i = 0; i < 30; i++) {
    const y = 1 - ((i + 0.5) / 30) * 2, a = i * 2.39996, q = Math.sqrt(1 - y * y), size = 0.1 + r() * 0.13;
    spots.push(ball(size, [Math.cos(a) * q * (1.0 - size * 0.62), y * (1.0 - size * 0.62), Math.sin(a) * q * (1.0 - size * 0.62)], i % 3 ? '#c3d8fa' : '#9dbcf0', { detail: 5, bright: true }));
  }
  s.model('ball', spots);
  s.model('ballShade', [{ kind: 'sphere', radius: 1.03, detail: 14, color: '#8fb0ea30' }], 'clear');
  s.model('bit', [ball(0.2, [0, 0, 0], '#ffffff', { detail: 4 })]);
  s.model('chip', [box([0.5, 0.12, 0.16], [0, 0, 0], C.wood)]);
  s.model('shard', [box([0.3, 0.34, 0.16], [0, 0, 0], '#a8dcfd', { bevel: 0.04 })]);
  s.model('puff', [ball(0.5, [0, 0, 0], '#ffffff55', { detail: 6, bright: true })], 'clear');

  // Along the way and at the bottom.
  s.model('pine', [
    rod(0.28, 1.4, [0, 0.4, 0], C.woodDark, { sides: 6 }), rod(1.6, 2, [0, 1.8, 0], C.pine, { top: 0.3, sides: 8, smooth: false }), rod(1.25, 1.8, [0, 3, 0], C.pineDark, { top: 0.2, sides: 8, smooth: false }), rod(0.85, 1.6, [0, 4.1, 0], C.pine, { top: 0, sides: 8, smooth: false }),
    rod(1.1, 0.5, [0, 2.62, 0], '#ffffff', { top: 0.35, sides: 8 }), rod(0.8, 0.5, [0, 3.72, 0], '#ffffff', { top: 0.2, sides: 8 }), rod(0.4, 0.75, [0, 4.6, 0], '#ffffff', { top: 0, sides: 8 }),
  ]);
  s.model('house0', house('#f3e3cc', C.red));
  s.model('house1', house('#dfe9d8', '#3f7fae'));
  s.model('post', [rod(0.1, 2.6, [0, 1.2, 0], C.woodDark, { sides: 6 }), box([0.9, 0.1, 0.1], [0, 2.4, 0], C.woodDark), ball(0.26, [0.4, 2.1, 0], '#ffdf7e', { bright: true, detail: 6 }), ball(0.26, [-0.4, 2.1, 0], '#ffdf7e', { bright: true, detail: 6 })]);
  s.model('arch', [
    ...[-1, 1].map((x) => rod(0.3, 5.4, [x * 6.6, 2.4, 0], C.red, { sides: 10 })), box([14.4, 1.1, 0.3], [0, 5.2, 0], C.red, { bevel: 0.1 }), box([14.6, 0.2, 0.5], [0, 5.85, 0], '#ffffff', { bevel: 0.08 }),
    ...[-2, -1, 0, 1, 2].map((i): Part => ({ kind: 'plate', points: star(5, 0.42, 0.18), depth: 0.1, at: [i * 2.4, 5.2, -0.2], color: C.gold, bright: true })),
  ]);
  // Head, hat and arms wait for a body.
  s.model('head', [
    ball(0.8, [0, 0.62, 0], '#ffffff', { detail: 12 }), rod(0.13, 0.75, [0, 0.62, -0.95], C.carrot, { top: 0.02, turn: [-90, 0, 0], sides: 8 }),
    ball(0.1, [-0.28, 0.85, -0.7], C.coal, { detail: 5 }), ball(0.1, [0.28, 0.85, -0.7], C.coal, { detail: 5 }), ...[-2, -1, 0, 1, 2].map((i) => ball(0.055, [i * 0.13, 0.3 + Math.abs(i) * 0.05, -0.74], C.coal, { detail: 4 })),
    rod(0.85, 0.12, [0, 1.25, 0], C.coal, { sides: 14 }), rod(0.55, 0.8, [0, 1.65, 0], C.coal, { sides: 14 }), rod(0.57, 0.2, [0, 1.42, 0], C.red, { sides: 14 }), rod(0.66, 0.24, [0, -0.02, 0], C.red, { sides: 14 }),
  ]);
  s.model('twig', [rod(0.06, 1.5, [0, 0.7, 0], C.woodDark, { sides: 5 }), rod(0.04, 0.5, [0.14, 1.25, 0], C.woodDark, { sides: 5, turn: [0, 0, -40] }), rod(0.04, 0.5, [-0.14, 1.15, 0], C.woodDark, { sides: 5, turn: [0, 0, 40] })]);
}
