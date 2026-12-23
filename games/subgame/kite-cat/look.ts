// Colours and every 3D model, built from simple parts. Nothing is imported. One unit is one metre.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';
import { BALLOON, EDGE, RIDGE_HALF, RINGS, ridgeAt, type Air, type Ridge } from './rules';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#2a3560', paper: '#ffffff', gold: '#ffd257', dim: '#cdd6f2', main: '#e8574a', side: '#4a62a8', bar: '#2a3560d9', warm: '#ffb13d', cold: '#7cc4f2' };

/** Two routes each: morning, noon, late light, dusk, moonlit night. */
export const MOODS: Mood[] = [
  { sky: { top: '#6db9f0', horizon: '#c4e8ff', bottom: '#d3eccb' }, fog: { color: '#c8e9ee', near: 58, far: 105 }, tint: '#ffffff' },
  { sky: { top: '#3f97e6', horizon: '#aedcff', bottom: '#c9e9b4' }, fog: { color: '#b9e0e4', near: 60, far: 108 }, tint: '#ffffff' },
  { sky: { top: '#6b8fd8', horizon: '#ffe0a6', bottom: '#eed79a' }, fog: { color: '#f7dfae', near: 56, far: 104 }, tint: '#fff0d2' },
  { sky: { top: '#5b55a8', horizon: '#ffae90', bottom: '#d99a90' }, fog: { color: '#eba896', near: 54, far: 102 }, tint: '#f5cfc6' },
  { sky: { top: '#111c4c', horizon: '#4a67ab', bottom: '#34508a' }, fog: { color: '#3c5894', near: 52, far: 100 }, tint: '#a3b4ea' },
];
export const LIGHT = { dir: [0.45, -1, 0.5] as [number, number, number], sun: 0.42, ambient: 0.66 };
export const TILE = 20;

type P = [number, number, number];
type More<K> = Partial<Extract<Part, { kind: K }>>;
const box = (size: P, at: P, color: string, more: More<'box'> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: P, color: string, more: More<'cylinder'> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: P, color: string, more: More<'sphere'> = {}): Part => ({ kind: 'sphere', radius, at, color, detail: 7, ...more });
const plate = (points: [number, number][], at: P, color: string, more: More<'plate'> = {}): Part => ({ kind: 'plate', points, at, depth: 0.06, color, ...more });
function dice(seed: number): () => number { let k = seed * 977 + 13; return () => { k = (k * 1103515245 + 12345) % 2147483648; return k / 2147483648; }; }

/** Hills across the valley, with the pass where the rules have it. */
export function ridgeModel(s: Stage3D, name: string, r: Ridge): void {
  const top: [number, number][] = [], q = dice(Math.round(r.z)), list: Part[] = [];
  for (let x = -30; x <= 30; x += 0.75) top.push([x, ridgeAt(r, x) + (Math.abs(x) > EDGE + 1 ? Math.sin(x * 0.7) * 0.5 + 0.4 : 0)]);
  list.push(plate([[-30, -0.5], ...top, [30, -0.5]], [0, 0, 0], '#6fae5c', { depth: RIDGE_HALF * 2 }));
  // A foot in front makes it a hill and not a wall.
  list.push(plate([[-30, -0.5], ...top.map(([x, y]): [number, number] => [x, y * 0.62]), [30, -0.5]], [0, 0, -RIDGE_HALF - 0.9], '#84c26a', { depth: 1.8 }), plate([[-30, -0.5], ...top.map(([x, y]): [number, number] => [x, y * 0.3]), [30, -0.5]], [0, 0, -RIDGE_HALF - 2.4], '#97d078', { depth: 1.6 }));
  for (let i = 0; i < 16; i++) { const x = (q() - 0.5) * 44, y = ridgeAt(r, x); if (Math.abs(x - r.x) > r.hw + 1.4) list.push(ball(0.5 + q() * 0.5, [x, y * (0.3 + q() * 0.45), -RIDGE_HALF - 2.2], q() < 0.5 ? '#5a9a4e' : '#c9cfda', { detail: 5 })); }
  for (const d of [-1, 1]) list.push(rod(0.1, 3.6, [r.x + d * (r.hw + 0.5), r.low + 1.4, -RIDGE_HALF], '#fff4dc', { sides: 6 }), plate([[0, 0.5], [d * 1.1, 0.1], [0, -0.3]], [r.x + d * (r.hw + 0.5), r.low + 2.7, -RIDGE_HALF], '#ffd257', { bright: true }));
  s.model(name, list);
}

/** What lies under moving air: rocks in the sun, or a pond. */
export function airModel(s: Stage3D, name: string, a: Air): void {
  const q = dice(Math.round(a.z + a.x * 10)), list: Part[] = [], oval = (rx: number, rz: number, n = 22): [number, number][] => Array.from({ length: n }, (_, i) => { const t = (i / n) * Math.PI * 2, k = 1 + Math.sin(t * 3 + a.z) * 0.06; return [Math.cos(t) * rx * k, Math.sin(t) * rz * k]; });
  const flat = (points: [number, number][], y: number, c: string, bright = false): Part => plate(points, [0, y, a.len / 2], c, { turn: [90, 0, 0], bright });
  if (a.lift > 0) {
    list.push(flat(oval(a.hw + 0.5, a.len / 2), 0.14, '#e2b56c'), flat(oval(a.hw - 0.3, a.len / 2 - 1), 0.19, '#f6d48c', true));
    for (let i = 0; i < 9; i++) list.push(ball(0.35 + q() * 0.5, [(q() - 0.5) * a.hw * 2, 0.1, 1.5 + q() * (a.len - 3)], q() < 0.5 ? '#e08a4f' : '#f0a868', { scale: [1.2, 0.6, 1], detail: 5 }));
  } else {
    list.push(flat(oval(a.hw + 0.5, a.len / 2 + 0.6, 30), 0.14, '#d9cf9c'), flat(oval(a.hw, a.len / 2, 30), 0.19, '#3f9fd6', true), flat(oval(a.hw * 0.7, a.len * 0.33, 24), 0.24, '#5cb6e6', true));
    for (let i = 0; i < 6; i++) list.push(rod(0.5 + q() * 0.3, 0.04, [(q() - 0.5) * a.hw * 1.5, 0.28, 3 + q() * (a.len - 6)], '#4aa564', { sides: 10 }));
  }
  s.model(name, list);
}

export function makeModels(s: Stage3D, night: boolean): void {
  const glass = night ? '#ffd873' : '#8fd0ee', lit = { bright: night };
  for (let v = 0; v < 3; v++) {
    const q = dice(v + 5), list: Part[] = [box([24, 0.4, TILE], [0, -0.2, 0], '#9bd37a')];
    for (const d of [-1, 1]) list.push(box([26, 0.4, TILE], [d * 25, -0.22, 0], '#86c26b'), box([40, 0.4, TILE], [d * 58, -0.25, 0], '#79b562'));
    // Fields in quiet colours, and a hedge between some of them.
    for (let i = 0; i < 4; i++) list.push(box([4 + q() * 4, 0.05, 4 + q() * 4], [(q() - 0.5) * 18, 0.01 + i * 0.02, (q() - 0.5) * 12], ['#a9db86', '#c3dd84', '#8dc970', '#b5d98f'][(i + v) % 4]));
    for (let i = 0; i < 6; i++) { const x = (q() - 0.5) * 22, z = (q() - 0.5) * TILE; list.push(ball(0.16, [x, 0.1, z], ['#ffffff', '#ffe27a', '#ffb9d2'][i % 3], { detail: 4 }), ball(0.16, [x + 0.5, 0.1, z + 0.4], '#ffffff', { detail: 4 })); }
    for (const d of [-1, 1]) for (let i = 0; i < 2; i++) { const r = 5 + q() * 6, x = d * (EDGE + 6 + r * 0.7 + i * 11), z = (q() - 0.5) * TILE; list.push(ball(r, [x, -r * 0.35, z], i ? '#6daa5b' : '#7cba66', { scale: [1.1, 0.9 + i * 0.35, 1.1], detail: 9, smooth: true })); }
    s.model('land' + v, list);
  }
  const tree = (h: number): Part[] => [rod(0.22, h * 0.45, [0, h * 0.2, 0], '#8a6242', { sides: 6 }), ball(1.15, [0, h * 0.55, 0], '#4f9d55', { scale: [1, 0.9, 1] }), ball(0.95, [0.1, h * 0.75, -0.1], '#62b160'), ball(0.62, [0, h * 0.92, 0], '#79c46d')];
  s.model('tree', tree(5.5)); s.model('pine', [rod(0.2, 1, [0, 0.5, 0], '#7c5638', { sides: 6 }), rod(1.3, 2.2, [0, 1.9, 0], '#3f8a57', { top: 0.3, sides: 8 }), rod(1, 2, [0, 3.2, 0], '#4d9a62', { top: 0.05, sides: 8 })]);
  for (const [i, roof] of ['#e2684f', '#4f86c6', '#d9903c'].entries()) s.model('house' + i, [
    box([3.6, 3, 3.2], [0, 1.5, 0], '#fff3df'), plate([[-2.2, 0], [0, 2], [2.2, 0]], [0, 3, 0], roof, { depth: 3.7 }), box([0.7, 1.9, 0.7], [1.05, 4.5, 0.4], '#c98b6c'), box([0.9, 0.25, 0.9], [1.05, 5.4, 0.4], '#a86f55'),
    box([0.8, 0.9, 0.05], [-0.9, 1.7, -1.63], glass, lit), box([0.8, 0.9, 0.05], [0.9, 1.7, -1.63], glass, lit), box([0.8, 1.5, 0.05], [0, 0.75, -1.63], '#9a6a48'), box([0.6, 0.6, 0.05], [0, 3.8, -1.88], glass, lit)]);
  s.model('stack', [rod(0.55, 2.6, [0, 1.3, 0], '#c98b6c', { top: 0.42, sides: 10 }), rod(0.55, 0.3, [0, 2.65, 0], '#a86f55', { sides: 10 }), rod(0.36, 0.05, [0, 2.82, 0], '#ff9a4a', { sides: 10, bright: true })]);
  s.model('mill', [rod(1.5, 6.6, [0, 3.3, 0], '#fff3df', { top: 1, sides: 10 }), rod(1.25, 1.4, [0, 7.2, 0], '#e2684f', { top: 0.1, sides: 10 }), box([0.7, 0.9, 0.1], [0, 4.2, -1.25], glass, lit), box([0.9, 1.6, 0.1], [0, 0.8, -1.5], '#9a6a48')]);
  s.model('sails', [ball(0.3, [0, 0, 0], '#9a6a48'), ...[0, 90, 180, 270].flatMap((a) => { const t = (a * Math.PI) / 180; return [box([0.14, 3, 0.1], [-Math.sin(t) * 1.5, Math.cos(t) * 1.5, 0], '#9a6a48', { turn: [0, 0, a] }), box([0.6, 2, 0.05], [-Math.sin(t) * 1.9 + Math.cos(t) * 0.3, Math.cos(t) * 1.9 + Math.sin(t) * 0.3, 0], '#fff8ea', { turn: [0, 0, a] })]; })]);
  s.model('balloon', [ball(BALLOON, [0, 0, 0], '#f07a5a', { scale: [1, 1.1, 1], detail: 11, smooth: true }), ...[0, 1, 2, 3, 4, 5].map((i) => ball(0.62, [Math.sin(i * 1.047) * 1.3, 0, Math.cos(i * 1.047) * 1.3], '#ffe0a0', { scale: [0.8, 2.2, 0.8], detail: 8, smooth: true })), rod(0.55, 0.5, [0, -1.95, 0], '#c94f3f', { top: 0.75, sides: 10 }), box([0.8, 0.6, 0.8], [0, -2.9, 0], '#b07a4c'), ...[-1, 1].flatMap((d) => [-1, 1].map((e) => rod(0.03, 0.8, [d * 0.36, -2.35, e * 0.36], '#7c5638', { sides: 4 })))]);
  s.model('rope', [rod(0.03, 1, [0, 0.5, 0], '#e9e2d0', { sides: 4 })]);
  s.model('up', [plate([[-0.55, -0.1], [0, 0.42], [0.55, -0.1], [0.55, -0.4], [0, 0.1], [-0.55, -0.4]], [0, 0, 0], '#ffb13dc8', { bright: true, depth: 0.04 })], 'clear');
  s.model('down', [plate([[-0.55, 0.1], [0, -0.42], [0.55, 0.1], [0.55, 0.4], [0, -0.1], [-0.55, 0.4]], [0, 0, 0], '#9fdcffb4', { bright: true, depth: 0.04 })], 'clear');
  s.model('fish', [ball(0.42, [0.05, 0, 0], '#ffc63a', { scale: [1.35, 0.85, 0.5], bright: true }), plate([[-0.45, 0], [-1, 0.42], [-0.85, 0], [-1, -0.42]], [0, 0, 0], '#ff9b3a', { depth: 0.12, bright: true }), plate([[-0.15, 0.3], [0.1, 0.62], [0.25, 0.3]], [0, 0, 0], '#ff9b3a', { depth: 0.1, bright: true }), ball(0.08, [0.36, 0.08, -0.2], '#2a3560', { detail: 5, bright: true })]);
  s.model('spark', [ball(0.13, [0, 0, 0], '#ffe27a', { detail: 4, bright: true })]);
  // Flags on a ridge: green when the present height carries over it.
  for (const [name, c] of [['over', '#3fc46a'], ['under', '#f0503f']]) s.model(name, [rod(0.07, 1.5, [0, 0.7, 0], '#fff4dc', { sides: 5 }), plate([[0, 0.45], [0.95, 0.1], [0, -0.25]], [0, 1.1, 0], c, { bright: true })]);

  // The kite: four coloured faces around a cross of sticks.
  const n: [number, number] = [0, 1.15], e: [number, number] = [1.15, 0.2], u: [number, number] = [0, -1.5], w: [number, number] = [-1.15, 0.2], c: [number, number] = [0, 0.2];
  s.model('kite', [plate([n, e, c], [0, 0, 0], '#ef5b4c', { bright: true }), plate([e, u, c], [0, 0, 0], '#ffd257', { bright: true }), plate([u, w, c], [0, 0, 0], '#ef5b4c', { bright: true }), plate([w, n, c], [0, 0, 0], '#ffd257', { bright: true }), rod(0.035, 2.7, [0, -0.17, -0.06], '#8a6242', { sides: 5 }), rod(0.035, 2.3, [0, 0.2, -0.06], '#8a6242', { sides: 5, turn: [0, 0, 90] })]);
  s.model('bow', [plate([[0, 0], [0.22, 0.14], [0.22, -0.14]], [0, 0, 0], '#4fc3d9', { bright: true }), plate([[0, 0], [-0.22, 0.14], [-0.22, -0.14]], [0, 0, 0], '#4fc3d9', { bright: true })]);
  const fur = '#f39a3f', light = '#fff1da', stripe = '#cf7426';
  s.model('cat', [ball(0.34, [0, 0, 0], fur, { scale: [0.9, 1.25, 0.85], detail: 9 }), ...[0.14, -0.04, -0.2].map((y) => box([0.36, 0.05, 0.1], [0, y, -0.27 + Math.abs(y) * 0.12], stripe)), ball(0.33, [0, 0.56, 0.06], fur, { scale: [1.12, 0.95, 1], detail: 9 }),
    ...[-1, 1].flatMap((d) => [rod(0.13, 0.26, [d * 0.2, 0.86, 0.04], fur, { top: 0.01, sides: 4 }), rod(0.075, 0.62, [d * 0.33, 0.62, 0.08], fur, { sides: 7, turn: [0, 0, d * -14] }), ball(0.1, [d * 0.41, 0.94, 0.08], light, { detail: 5 }), rod(0.095, 0.4, [d * 0.15, -0.5, 0.04], fur, { sides: 7 }), ball(0.12, [d * 0.15, -0.71, 0.08], light, { scale: [1, 0.8, 1.3], detail: 5 })]),
    box([0.3, 0.05, 0.08], [0, 0.72, -0.24], stripe), box([0.2, 0.05, 0.08], [0, 0.6, -0.28], stripe), rod(0.34, 0.09, [0, 0.28, 0.02], '#3f7fe0', { sides: 10 }), rod(0.04, 1.2, [0, 0.98, 0.08], '#8a6242', { sides: 6, turn: [0, 0, 90] })]);
  s.model('tail', [rod(0.075, 0.55, [0, -0.25, -0.04], fur, { sides: 6 }), rod(0.07, 0.3, [0, -0.62, -0.1], stripe, { sides: 6, turn: [25, 0, 0] }), ball(0.09, [0, -0.78, -0.17], light, { detail: 5 })]);
  s.model('line', [rod(0.016, 1, [0, 0.5, 0], '#ffffff', { sides: 4, bright: true })]);
  s.model('friend', [ball(0.42, [0, 0.42, 0], '#8b93a8', { scale: [0.9, 1.1, 0.9] }), ball(0.36, [0, 1.05, -0.05], '#8b93a8', { scale: [1.1, 0.95, 1] }), ...[-1, 1].flatMap((d) => [rod(0.13, 0.28, [d * 0.22, 1.38, 0], '#8b93a8', { top: 0.01, sides: 4 }), ball(0.05, [d * 0.13, 1.1, -0.38], '#22283c', { detail: 4 }), rod(0.08, 0.6, [d * 0.42, 1, 0], '#8b93a8', { sides: 6, turn: [0, 0, d * -35] })]), ball(0.13, [0, 0.97, -0.34], '#ffffff', { detail: 5 })]);
  s.model('shadow', [rod(0.75, 0.01, [0, 0, 0], '#1d2c4a44', { sides: 24, bright: true })], 'clear');
  const [a, b, d] = RINGS;
  s.model('goal', [rod(d, 0.06, [0, 0.05, 0], '#7fce6a', { sides: 40, bright: true }), rod(b, 0.06, [0, 0.09, 0], '#ffffff', { sides: 36, bright: true }), rod(a, 0.06, [0, 0.13, 0], '#ef5b4c', { sides: 28, bright: true }), rod(1, 0.06, [0, 0.17, 0], '#ffd257', { sides: 26, bright: true }), ...Array.from({ length: 14 }, (_, i) => { const t = (i / 14) * Math.PI * 2; return [rod(0.07, 1.8, [Math.cos(t) * d, 0.9, Math.sin(t) * d], '#fff4dc', { sides: 5 }), plate([[0, 0.35], [0.8, 0.05], [0, -0.25]], [Math.cos(t) * d, 1.5, Math.sin(t) * d], ['#ef5b4c', '#ffd257', '#3f7fe0'][i % 3], { bright: true })]; }).flat()]);
}
