// Colours and every 3D model, built from simple parts. Nothing is imported. The world is a garden seen by a
// ladybird: one unit is about the length of half a paper boat. The banks grow in one piece with the water.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';
import { FALL, markAt, type Stream } from './rules';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#173a4a', paper: '#ffffff', gold: '#ffd257', dim: '#bfe0e6', main: '#ef5b45', side: '#2b6f86', bar: '#173a4ad9', wet: '#5ac3f0' };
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

type P = [number, number, number];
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

/** What grows and lies on the banks. `k` chooses, `q` is the size. */
function plant(k: number, q: number, night: boolean): Part[] {
  const blade = (x: number, z: number, h: number, a: number, c: string): Part => rod(0.13 * q, h * q, [x, (h * q) / 2 - 0.1, z], c, { top: 0.01, sides: 5, turn: [a * 0.6, 0, a] });
  if (k < 0.42) return [blade(0, 0, 3.2, 6, '#5fb548'), blade(0.35, 0.1, 2.5, -12, '#74c655'), blade(-0.35, 0.1, 2.3, 16, '#4da23f'), blade(0.1, 0.4, 1.8, -20, '#82d163')];
  if (k < 0.56) return [rod(0.24 * q, 1.5 * q, [0, 0.7 * q, 0], '#fff3e0', { top: 0.18 * q, sides: 9 }), ball(0.95 * q, [0, 1.45 * q, 0], '#e8503f', { scale: [1, 0.62, 1], detail: 9 }), ...[[0.4, 1.9, -0.4], [-0.45, 1.85, -0.35], [0.02, 2.02, 0.1], [0, 1.72, -0.82]].map(([x, y, z]) => ball(0.13 * q, [x * q, y * q, z * q], '#ffffff', { detail: 5 }))];
  if (k < 0.74) { const c = ['#ffffff', '#ffd6ec', '#c9b6ff', '#ffe27a'][Math.floor(k * 100) % 4]; return [rod(0.07 * q, 2 * q, [0, q, 0], '#4da23f', { sides: 5 }), ...[0, 1, 2, 3, 4, 5].map((i) => ball(0.34 * q, [Math.cos(i * 1.047) * 0.42 * q, 2.05 * q, Math.sin(i * 1.047) * 0.42 * q], c, { scale: [1, 0.35, 1], detail: 5 })), ball(0.26 * q, [0, 2.12 * q, 0], '#ffb930', { detail: 6 })]; }
  if (k < 0.86) return [ball(0.7 * q, [0, 0.15, 0], '#a7adba', { scale: [1.2, 0.7, 1], detail: 6 }), ball(0.4 * q, [0.8 * q, 0.1, -0.3 * q], '#c4c8d2', { scale: [1, 0.7, 1], detail: 5 })];
  if (k < 0.95) return [rod(0.07 * q, 1.2 * q, [0, 0.55 * q, 0], '#4da23f', { sides: 5 }), ...[0, 1, 2].map((i) => ball(0.42 * q, [Math.cos(i * 2.094 + 0.5) * 0.38 * q, 1.2 * q, Math.sin(i * 2.094 + 0.5) * 0.38 * q], '#58bb52', { scale: [1, 0.22, 1], detail: 6 }))];
  // A bottle cap somebody lost, at night a paper lantern on a twig.
  if (!night) return [rod(0.8 * q, 0.35 * q, [0, 0.2 * q, 0], '#e0b64a', { sides: 16, turn: [18, 0, 12] }), rod(0.62 * q, 0.37 * q, [0.01, 0.21 * q, 0], '#f7d673', { sides: 16, turn: [18, 0, 12] })];
  return [rod(0.08, 3, [0, 1.4, 0], '#7a5638', { sides: 5 }), ball(0.55, [0, 2.7, 0], '#ffb347', { scale: [1, 1.15, 1], bright: true }), rod(0.25, 0.12, [0, 3.3, 0], '#5a3b2a', { sides: 8 }), rod(0.25, 0.12, [0, 2.08, 0], '#5a3b2a', { sides: 8 })];
}

/** Stream and banks from s = a to b, without a fall in between, as one model around the place of mark a. */
export function reach(stage: Stage3D, name: string, t: Stream, a: number, b: number, mood: number): void {
  const half = (s: number): number => markAt(t, s).half, flow = (s: number): number => markAt(t, s).flow, r = dice(Math.round(a) * 31 + 7), o = markAt(t, a), night = mood === 3, list: Part[] = [];
  list.push(strip(t, a, b, (s) => -half(s) - 0.3, (s) => half(s) + 0.3, -0.05, '#3aa7d8', true));
  list.push(strip(t, a, b, (s) => flow(s) - 1.75, (s) => flow(s) + 1.75, -0.03, '#58bfe8', true), strip(t, a, b, (s) => flow(s) - 0.95, (s) => flow(s) + 0.95, -0.01, '#7fd4f3', true));
  for (const d of [-1, 1]) {
    const line = (k: number) => (s: number): number => d * (half(s) + k);
    const [near, wide] = [line(0), line(0.7)], bank = (p: (s: number) => number, q: (s: number) => number, y: number, c: string, depth: number): Part => (d < 0 ? strip(t, a, b, q, p, y, c, false, depth) : strip(t, a, b, p, q, y, c, false, depth));
    list.push(bank(near, wide, 0.02, '#cdb083', 0.5), bank(wide, line(5), 0.12, '#7cc858', 0.6), bank(line(5), line(14), 0.12, '#6bb94c', 0.6));
    for (let s = a + r() * 1.5; s < b - 0.2; s += 1.5 + r() * 1.6) {
      const m = markAt(t, s), x = d * (m.half + 1.4 + r() * r() * 9), px = m.x + Math.cos(m.turn) * x - o.x, pz = m.z - Math.sin(m.turn) * x - o.z;
      for (const p of plant(r(), 0.65 + r() * 0.6, night)) list.push({ ...p, at: [(p.at?.[0] ?? 0) + px, (p.at?.[1] ?? 0) + 0.4, (p.at?.[2] ?? 0) + pz] });
    }
  }
  stage.model(name, list);
}

/** White water or a sunny spot, around the place of its first metre. */
export function spotModel(stage: Stage3D, name: string, t: Stream, k: number): void {
  const p = t.spots[k], at = (d: number) => (): number => p.x + d, end = p.s + p.len, o = markAt(t, p.s), r = dice(k * 17 + 3), list: Part[] = [];
  const place = (s: number, x: number): [number, number] => { const m = markAt(t, s); return [m.x + Math.cos(m.turn) * x - o.x, m.z - Math.sin(m.turn) * x - o.z]; };
  if (p.sun) {
    list.push(strip(t, p.s, end, at(-p.hw), at(p.hw), 0.03, '#ffe98a', true), strip(t, p.s + 0.6, end - 0.6, at(-p.hw + 0.5), at(p.hw - 0.5), 0.05, '#fff6c4', true));
    stage.model(name, list);
    const rays: Part[] = [];
    for (let i = 0; i < 3; i++) { const [x, z] = place(p.s + 2.5 + i * 4, p.x + (r() - 0.5) * 0.8); rays.push(rod(0.95, 3.6, [x, 1.8, z], '#1a1505', { top: 0.6, sides: 9, bright: true })); }
    stage.model(name + 'rays', rays, 'glow');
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
  for (const d of [-1, 1]) list.push(ball(1, [d * (half + 0.7), -0.2, 0.1], '#a7adba', { scale: [1, 1, 0.9], detail: 6 }), ball(0.6, [x + d * (hw + 0.3), -0.35, 0.05], '#8e95a6', { scale: [0.7, 1, 0.8], detail: 6 }));
  stage.model(name, list);
}

/** A flat triangle anywhere in space: a plate, turned so that its face lies through the three corners. */
function fold(a: P, b: P, c: P, color: string, bright = false): Part {
  const sub = (p: P, q: P): P => [p[0] - q[0], p[1] - q[1], p[2] - q[2]], len = (p: P): number => Math.hypot(...p), unit = (p: P): P => { const n = len(p); return [p[0] / n, p[1] / n, p[2] / n]; };
  const cross = (p: P, q: P): P => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], dot = (p: P, q: P): number => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
  const ab = sub(b, a), ac = sub(c, a), x = unit(ab), z = unit(cross(ab, ac)), y = cross(z, x), deg = 180 / Math.PI;
  // The stage turns around x, then z, then y.
  const turn: P = Math.abs(x[1]) > 0.9999 ? [Math.atan2(y[2], z[2]) * deg, 0, Math.asin(x[1]) * deg] : [Math.atan2(-z[1], y[1]) * deg, Math.atan2(-x[2], x[0]) * deg, Math.asin(x[1]) * deg];
  return { kind: 'plate', points: [[0, 0], [len(ab), 0], [dot(ac, x), dot(ac, y)]], depth: 0.03, at: a, turn, color, bright };
}

/** A folded paper boat, looking along +z. Wet paper is darker. */
function boat(paper: string, shade: string, flag: string): Part[] {
  const list: Part[] = [], bow: P = [0, 0.7, 1.3], stern: P = [0, 0.7, -1.3], front: P = [0, 0, 0.62], rear: P = [0, 0, -0.62];
  for (const d of [-1, 1]) {
    const side: P = [d * 0.52, 0.46, 0], rim = (p: P): P => [p[0] * 0.98, p[1] + 0.012, p[2] * 0.98];
    list.push(fold(front, bow, side, paper), fold(rear, side, stern, shade), fold(front, side, rear, paper));
    // A painted rim in the colour of the team.
    list.push(fold(bow, side, [d * 0.45, 0.36, 0], flag, true), fold(stern, side, [d * 0.45, 0.36, 0], flag, true), fold(rim(bow), [d * 0.5, 0.48, 0.5], [d * 0.12, 0.6, 1.02], flag, true));
    list.push(fold([d * 0.3, 0.2, 0], [0, 0.42, 0.72], [0, 1.12, 0], d < 0 ? paper : shade), fold([d * 0.3, 0.2, 0], [0, 0.42, -0.72], [0, 1.12, 0], d < 0 ? shade : paper));
  }
  list.push(rod(0.025, 0.6, [0, 1.35, 0], '#8a6a48', { sides: 5 }), { kind: 'plate', points: [[0, 0.2], [0.56, 0.02], [0, -0.18]], depth: 0.03, at: [0, 1.48, 0], turn: [0, 90, 0], color: flag, bright: true });
  return list;
}
/** Who sits behind the peak: ladybird, snail, bee, caterpillar. */
const CREW: Part[][] = [
  [ball(0.24, [0, 0.42, 0.42], '#ee4035', { scale: [1, 0.85, 1.1] }), ball(0.14, [0, 0.46, 0.64], '#2b2b3a'), box([0.03, 0.02, 0.4], [0, 0.625, 0.4], '#2b2b3a'), ...[[-0.12, 0.58, 0.36], [0.12, 0.58, 0.36], [-0.13, 0.56, 0.5], [0.13, 0.56, 0.5]].map((a) => ball(0.045, a as P, '#2b2b3a', { detail: 4 }))],
  [ball(0.25, [0, 0.52, 0.36], '#c88a5a', { scale: [0.7, 1, 1] }), ball(0.13, [0, 0.54, 0.36], '#8a5a3a', { scale: [1.5, 1, 1] }), ball(0.12, [0, 0.34, 0.6], '#f3dcb8', { scale: [1, 0.9, 1.8] }), rod(0.02, 0.2, [-0.06, 0.52, 0.74], '#f3dcb8', { sides: 4 }), rod(0.02, 0.2, [0.06, 0.52, 0.74], '#f3dcb8', { sides: 4 })],
  [ball(0.2, [0, 0.46, 0.42], '#ffc21a', { scale: [1, 1, 1.35] }), ...[0.32, 0.5].map((z) => rod(0.205, 0.07, [0, 0.46, z], '#2b2b3a', { turn: [90, 0, 0], sides: 10 })), ball(0.13, [0, 0.5, 0.7], '#2b2b3a'), ...[-1, 1].map((d) => ball(0.2, [d * 0.2, 0.68, 0.38], '#eaf7ff', { scale: [0.9, 0.16, 0.55], bright: true }))],
  [...[0, 1, 2].map((i) => ball(0.17, [0, 0.36 + (i === 1 ? 0.12 : 0), 0.28 + i * 0.2], i % 2 ? '#8ad65a' : '#5fbf45')), ball(0.045, [-0.07, 0.44, 0.83], '#2b2b3a', { detail: 4 }), ball(0.045, [0.07, 0.44, 0.83], '#2b2b3a', { detail: 4 })],
];

export function makeModels(s: Stage3D): void {
  const papers: [string, string][] = [['#fffdf4', '#e6e3da'], ['#d9e2e4', '#bccbd0'], ['#a9bfc8', '#8fa9b5']];
  TEAM.forEach((flag, i) => { s.model('crew' + i, CREW[i]); papers.forEach(([a, b], k) => s.model(`boat${i}-${k}`, boat(a, b, flag))); });
  s.model('shine', [rod(0.7, 0.01, [0, 0, 0], '#ffffff40', { sides: 18, bright: true })], 'clear');
  s.model('arrow', [{ kind: 'plate', points: [[-0.24, 0.2], [0.24, 0.2], [0, -0.16]], depth: 0.1, color: TEAM[0], bright: true }]);
  s.model('dream', [ball(0.3, [0.35, 0.62, 0], '#ffffff', { bright: true, scale: [1.5, 1, 1] }), ball(0.12, [0.12, 0.2, 0], '#ffffff', { bright: true }), ...[-0.2, 0, 0.2].map((x) => ball(0.055, [0.35 + x, 0.62, -0.31], '#4a5a70', { detail: 4, bright: true }))]);
  s.model('rock', [ball(1, [0, 0.12, 0], '#98a0b2', { scale: [1, 0.85, 1], detail: 7 }), ball(0.5, [0.45, 0.05, -0.55], '#7f889c', { detail: 6 }), ball(0.55, [-0.15, 0.62, 0.05], '#7cc858', { scale: [1.1, 0.5, 1], detail: 6 }), rod(1.18, 0.02, [0, 0.02, 0], '#d8f3fc', { sides: 16, bright: true })]);
  s.model('pad', [{ kind: 'plate', points: Array.from({ length: 17 }, (_, i): [number, number] => { const a = 0.25 + (i / 16) * (Math.PI * 2 - 0.5); return i === 0 || i === 16 ? [Math.cos(a) * 0.98, Math.sin(a) * 0.98] : [Math.cos(a), Math.sin(a)]; }).concat([[0.08, 0]]), depth: 0.06, at: [0, 0.05, 0], turn: [90, 0, 0], color: '#3f9d56' }, ...[0.9, 2.1, 3.3, 4.6, 5.5].map((a) => box([0.75, 0.02, 0.04], [Math.cos(a) * 0.45, 0.09, Math.sin(a) * 0.45], '#7cc98a', { turn: [0, (-a * 180) / Math.PI, 0] }))]);
  s.model('padFlower', [...[0, 1, 2, 3, 4, 5].map((i) => ball(0.26, [Math.cos(i * 1.047) * 0.24, 0.24, Math.sin(i * 1.047) * 0.24], '#ffb3d4', { scale: [0.8, 1.1, 0.8], detail: 5 })), ball(0.16, [0, 0.36, 0], '#ffe07a', { bright: true })]);
  s.model('duck', [ball(0.72, [0, 0.35, 0], '#ffd84a', { scale: [0.85, 0.7, 1.15], detail: 9 }), ball(0.42, [0, 1.05, 0.5], '#ffd84a', { detail: 9 }), box([0.3, 0.12, 0.34], [0, 1, 0.95], '#ff8a2b', { bevel: 0.04 }), ball(0.07, [-0.2, 1.15, 0.83], '#22222e', { detail: 5 }), ball(0.07, [0.2, 1.15, 0.83], '#22222e', { detail: 5 }), ...[-1, 1].map((d) => ball(0.4, [d * 0.52, 0.42, -0.1], '#f5c22f', { scale: [0.35, 0.6, 1.2], detail: 6 })), rod(0.95, 0.02, [0, 0.02, 0], '#d8f3fc', { sides: 16, bright: true })]);
  s.model('streak', [box([0.07, 0.01, 1.1], [0, 0, 0], '#e2f7ff', { bright: true })]);
  s.model('foam', [rod(0.3, 0.01, [0, 0, 0], '#ffffff', { sides: 9, bright: true })]);
  s.model('drop', [ball(0.1, [0, 0, 0], '#dff5ff', { detail: 4, bright: true })]);
  s.model('steam', [ball(0.22, [0, 0, 0], '#ffffff66', { detail: 5, bright: true })], 'clear');
  const flags: Part[] = [];
  for (let i = 0; i < 15; i++) { const x = (i - 7) * 0.86, y = 4.1 - Math.cos(((i - 7) / 7) * 1.4) * 0.8; flags.push({ kind: 'plate', points: [[-0.36, 0.35], [0.36, 0.35], [0, -0.4]], depth: 0.05, at: [x, y, 0], color: ['#ee4035', '#ffffff', '#3f7fe0', '#ffd257', '#3fae5a'][i % 5], bright: true }); }
  s.model('goal', [...[-1, 1].map((d) => rod(0.16, 5, [d * 6.3, 2.3, 0], '#a8794c', { sides: 7 })), box([12.6, 0.06, 0.06], [0, 4.3, 0], '#ffffff'), ...flags, ...Array.from({ length: 12 }, (_, i) => box([0.86, 0.02, 0.45], [(i - 5.5) * 0.86, 0.04, i % 2 ? 0.23 : -0.23], '#ffffff', { bright: true })), ...Array.from({ length: 12 }, (_, i) => box([0.86, 0.02, 0.45], [(i - 5.5) * 0.86, 0.04, i % 2 ? -0.23 : 0.23], '#173a4a', { bright: true }))]);
}
