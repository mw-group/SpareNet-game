// Colours and 3D models. Boats and plants (blender/garden.py), crew and ducks with bones (blender/crew.py) were made in Blender and lie in assets/*.glb;
// water, banks and light follow the stream and are built here. The world is a garden seen by a ladybird: one unit is about
// the length of half a paper boat. The banks grow in one piece with the water.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';
import { FALL, markAt, type Stream } from './rules';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#173a4a', paper: '#ffffff', gold: '#ffd257', dim: '#bfe0e6', main: '#ef5b45', mainInk: '#7c1f14', side: '#2b6f86', bar: '#173a4ad9', wet: '#5ac3f0' };
/** Flag and mark of the four: ladybird (the player), snail, bee, caterpillar. */
export const TEAM = ['#ee4035', '#3f7fe0', '#f5b301', '#3fae5a'];

/** Two streams each: morning, noon, sunset, night with lanterns. */
export const MOODS: Mood[] = [
  { sky: { top: '#5fb4ee', horizon: '#d9f3ff', bottom: '#c3e8d0' }, fog: { color: '#cfeef0', near: 38, far: 74 }, tint: '#ffffff' },
  { sky: { top: '#3f9be6', horizon: '#d0f0ff', bottom: '#cdeeb8' }, fog: { color: '#cdeed6', near: 40, far: 76 }, tint: '#ffffff' },
  { sky: { top: '#6a5fb8', horizon: '#ffb48a', bottom: '#f0b58c' }, fog: { color: '#f6b996', near: 36, far: 74 }, tint: '#ffdcc4' },
  { sky: { top: '#0e1a44', horizon: '#3f5a9c', bottom: '#2f4a80' }, fog: { color: '#34508a', near: 34, far: 72 }, tint: '#a9baf0' },
];
export const LIGHT = { dir: [0.5, -1, 0.45] as [number, number, number], sun: 0.42, ambient: 0.66 };

/** Boats change while they get wet, so the files of one boat are worked into models that can take each other's place. */
const BOATS = [0, 1, 2, 3].flatMap((i) => [0, 1, 2].map((k) => `boat${i}-${k}`));
export const MODELS: Record<string, string> = Object.fromEntries([...BOATS, 'crew0', 'crew1', 'crew2', 'crew3', 'duck', 'rock', 'pad', 'padFlower', 'dream', 'goal', 'grass0', 'grass1', 'turf', 'mushroom', 'flower0', 'flower1', 'flower2', 'flower3', 'pebbles', 'clover', 'cap', 'lantern'].map((n) => [n, n + '.glb']));

type P = [number, number, number];
const file = (name: string, at: P, scale = 1, turn = 0): Part => ({ kind: 'glb', name, at, scale, turn: [0, turn, 0], bright: true });
const box = (size: P, at: P, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: P, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: P, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, detail: 7, ...more });

/** A flat strip that follows the stream from s = a to b between two lines, seen from the place of mark a. */
function strip(t: Stream, a: number, b: number, left: (s: number) => number, right: (s: number) => number, y: number, color: string, bright = false, depth = 0.02): Part {
  const o = markAt(t, a), one: [number, number][] = [], two: [number, number][] = [], n = Math.max(2, Math.ceil((b - a) / 2));
  for (let i = 0; i <= n; i++) {
    const s = a + ((b - a) * i) / n, m = markAt(t, s), put = (x: number): [number, number] => [m.x + Math.cos(m.turn) * x - o.x, m.z - Math.sin(m.turn) * x - o.z];
    one.push(put(left(s))); two.unshift(put(right(s)));
  }
  return { kind: 'plate', points: [...one, ...two], depth, at: [0, y, 0], turn: [90, 0, 0], color, bright };
}

function dice(seed: number): () => number { let k = seed; return () => { k = (k * 1103515245 + 12345) % 2147483648; return k / 2147483648; }; }

/** What grows and lies on the banks, by a number from 0 to 1. The lost bottle cap is a paper lantern at night. */
function plant(k: number, night: boolean): string {
  if (k < 0.24) return 'grass0';
  if (k < 0.44) return 'grass1';
  if (k < 0.55) return 'mushroom';
  if (k < 0.75) return 'flower' + (Math.floor(k * 100) % 4);
  if (k < 0.85) return 'pebbles';
  if (k < 0.95) return 'clover';
  return night ? 'lantern' : 'cap';
}

/** Stream and banks from s = a to b, without a fall in between, around the place of mark a. Water and ground are one model,
 *  what grows on either bank (`side` -1 or 1) is another, so that no single frame has to build much. Lanterns keep their light at night, so they go into a second one, `name` + 'lamps'; true when there are any. */
export function reach(stage: Stage3D, name: string, t: Stream, a: number, b: number, mood: number, side: -1 | 0 | 1): boolean {
  const half = (s: number): number => markAt(t, s).half, flow = (s: number): number => markAt(t, s).flow, r = dice(Math.round(a) * 31 + 7 + side * 13), o = markAt(t, a), night = mood === 3, list: Part[] = [], lamps: Part[] = [];
  if (!side) list.push(strip(t, a, b, (s) => -half(s) - 0.3, (s) => half(s) + 0.3, -0.05, '#3aa7d8', true));
  if (!side) list.push(strip(t, a, b, (s) => flow(s) - 1.75, (s) => flow(s) + 1.75, -0.03, '#58bfe8', true), strip(t, a, b, (s) => flow(s) - 0.95, (s) => flow(s) + 0.95, -0.01, '#7fd4f3', true));
  for (const d of side ? [side] : [-1, 1]) {
    const line = (k: number) => (s: number): number => d * (half(s) + k);
    const [near, wide] = [line(0), line(0.7)], bank = (p: (s: number) => number, q: (s: number) => number, y: number, c: string, depth: number): Part => (d < 0 ? strip(t, a, b, q, p, y, c, false, depth) : strip(t, a, b, p, q, y, c, false, depth));
    if (!side) { list.push(bank(near, wide, 0.02, '#cdb083', 0.5), bank(wide, line(5), 0.12, '#7cc858', 0.6), bank(line(5), line(14), 0.12, '#6bb94c', 0.6)); continue; }
    const grow = (s: number, k: number, name: string, scale: number): void => { const m = markAt(t, s), x = d * (m.half + k); (name === 'lantern' ? lamps : list).push(file(name, [m.x + Math.cos(m.turn) * x - o.x, 0.12, m.z - Math.sin(m.turn) * x - o.z], scale, r() * 360)); };
    for (let s = a + r() * 1.5; s < b - 0.2; s += 1.5 + r() * 1.6) grow(s, 1.4 + r() * r() * 9, plant(r(), night), 0.65 + r() * 0.6);
    // Short grass hangs over the edge and hides where the ground is cut.
    for (let s = a + r(); s < b - 0.2; s += 0.9 + r() * 1.2) grow(s, 0.75 + r() * 0.35, 'turf', 0.6 + r() * 0.5);
  }
  stage.model(name, list);
  if (lamps.length) stage.model(name + 'lamps', lamps, 'shine');
  return lamps.length > 0;
}

/** White water or a sunny spot, around the place of its first metre. */
export function spotModel(stage: Stage3D, name: string, t: Stream, k: number): void {
  const p = t.spots[k], at = (d: number) => (): number => p.x + d, end = p.s + p.len, o = markAt(t, p.s), r = dice(k * 17 + 3), list: Part[] = [];
  const place = (s: number, x: number): [number, number] => { const m = markAt(t, s); return [m.x + Math.cos(m.turn) * x - o.x, m.z - Math.sin(m.turn) * x - o.z]; };
  if (p.sun) {
    list.push(strip(t, p.s, end, at(-p.hw), at(p.hw), 0.03, '#ffe98a', true), strip(t, p.s + 0.6, end - 0.6, at(-p.hw + 0.5), at(p.hw - 0.5), 0.05, '#fff6c4', true));
    stage.model(name, list);
    const rays: Part[] = [];
    for (let i = 0; i < 3; i++) { const [x, z] = place(p.s + 2.5 + i * 4, p.x + (r() - 0.5) * 0.8); rays.push(rod(0.95, 3.6, [x, 1.8, z], '#fff0a81c', { top: 0.6, sides: 14, bright: true })); }
    stage.model(name + 'rays', rays, 'clear');
    return;
  }
  list.push(strip(t, p.s, end, at(-p.hw), at(p.hw), 0.02, '#a5dff5', true));
  for (let i = 0; i < 46; i++) { const s = p.s + 0.5 + r() * (p.len - 1), [x, z] = place(s, p.x + (r() - 0.5) * 2 * (p.hw - 0.3)); list.push(ball(0.22 + r() * 0.24, [x, 0.02, z], r() < 0.3 ? '#a9e0f7' : '#ffffff', { scale: [1.2, 0.6, 1.2], detail: 5, bright: true })); }
  stage.model(name, list);
}

/** The step of a fall, seen from its upper edge. Its smooth tongue is dark and has arrows. */
export function fallModel(stage: Stage3D, name: string, half: number, x: number, hw: number): void {
  const r = dice(Math.round(x * 100) + 900), list: Part[] = [box([half * 2 + 1.6, FALL, 0.3], [0, -FALL / 2 - 0.06, 0], '#8fd6f2', { bright: true })];
  for (let i = 0; i < 26; i++) { const q = (i / 25 - 0.5) * 2 * half; if (Math.abs(q - x) < hw) continue; list.push(ball(0.3 + r() * 0.22, [q, -FALL + 0.08, 0.35 + r() * 0.5], '#ffffff', { detail: 5, bright: true }), box([0.16, FALL * 0.9, 0.06], [q, -FALL / 2, 0.18], '#ffffff', { bright: true }), ball(0.18, [q, 0, -0.1], '#ffffff', { detail: 4, bright: true })); }
  list.push(box([hw * 2, 0.06, 2.4], [x, -FALL / 2 + 0.05, 0.9], '#2b8fc4', { bright: true, turn: [27, 0, 0] }));
  for (const z of [-6, -4.2, -2.4]) list.push({ kind: 'plate', points: [[-0.8, 0], [0, 0.8], [0.8, 0], [0.8, -0.45], [0, 0.35], [-0.8, -0.45]], depth: 0.02, at: [x, 0.03, z], turn: [90, 0, 0], color: '#ffffff', bright: true });
  for (const d of [-1, 1]) list.push(file('rock', [d * (half + 0.7), -0.25, 0.1], 1, d * 70), file('pebbles', [x + d * (hw + 0.35), -0.3, 0.05], 0.62, d * 40));
  stage.model(name, list);
}

/** Makes the models that are not files. */
export function makeModels(s: Stage3D): void {
  for (const name of BOATS) s.model('+' + name, [file(name, [0, 0, 0])]);
  s.model('shine', [rod(0.7, 0.01, [0, 0, 0], '#ffffff40', { sides: 18, bright: true })], 'clear');
  TEAM.forEach((color, i) => s.model('arrow' + i, [{ kind: 'plate', points: [[-0.24, 0.2], [0.24, 0.2], [0, -0.16]], depth: 0.1, color, bright: true }]));
  // Lines of light on the water, six to a model: each model placed is one more draw, twice with two viewers.
  const lines = [[[0, 0], [0.62, 2.3], [-0.5, -2.6], [0.2, 7.4], [-0.75, 10.1], [0.55, 12.6]], [[0, 0], [-0.7, 1.7], [0.4, -2.9], [-0.35, 6.2], [0.65, 9.3], [-0.6, 13.1]], [[0, 0], [0.45, 2.8], [-0.85, -1.5], [0.1, 6.9], [0.8, 9.8], [-0.4, 11.9]]];
  lines.forEach((l, i) => s.model('streak' + i, l.map(([x, z]) => box([0.07, 0.01, 1.1], [x, 0, z], '#e2f7ff', { bright: true }))));
  s.model('foam', [rod(0.3, 0.01, [0, 0, 0], '#ffffff66', { sides: 14, bright: true }), rod(0.2, 0.012, [0.05, 0.004, 0.04], '#ffffff55', { sides: 12, bright: true })], 'clear');
}
