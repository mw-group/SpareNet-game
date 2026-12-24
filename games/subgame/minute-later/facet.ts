// A paper-model town seen from the corner: solids made of flat facets, each with its own shade. Light comes from the lower left, as early in the morning; what is turned away goes into cool violet.
export interface Pen {
  fillStyle: string; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
}
export type V = [number, number, number];
export type Path = number[];
export const TAU = Math.PI * 2, NIGHT = '#2b2f55', MILK = '#fffaf0', GOLD = '#ffc94d', CORAL = '#f0705a';
export const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };
const hex = (s: string): V => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
export const mix = (a: string, b: string, k: number): string => { const p = hex(a), q = hex(b), t = Math.max(0, Math.min(1, k)); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
/** From the model to the page: x goes right and down, y left and down, z up. */
export const flatten = ([x, y, z]: V): [number, number] => [(x - y) * 0.82, (x + y) * 0.5 - z * 0.86];

export function shape(c: Pen, p: Path, color: string, seam = true): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); c.fillStyle = color; c.fill(); if (seam) { c.strokeStyle = color; c.lineWidth = 0.7; c.lineJoin = 'round'; c.stroke(); } }
export function line(c: Pen, w: number, p: Path, color: string): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); }
export const ring = (x: number, y: number, r: number, ry = r, n = 10, turn = 0): Path => Array.from({ length: n * 2 }, (_, i) => { const a = turn + (Math.floor(i / 2) / n) * TAU; return i % 2 ? y + Math.sin(a) * ry : x + Math.cos(a) * r; });
export const rect = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];

const LIGHT: V = [-0.28, 0.66, 0.7];
/** Colour of a facet whose normal is n. */
export function lit(color: string, n: V, stir = 0): string { const l = Math.hypot(...n) || 1, k = (n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]) / l + stir; return k > 0.45 ? mix(color, '#fff3d2', (k - 0.45) * 0.62) : mix(color, '#474a8c', (0.45 - k) * 0.52); }
const cross = (a: V, b: V, d: V): V => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]]; return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; };
/** One face. `out` points out of the solid when the corners may run either way. Faces turned away are left out. `split`: cut it into triangles of slightly different shade. */
export function face(c: Pen, p: V[], color: string, split = true, out?: V, soft = 0): void {
  let n = cross(p[0], p[1], p[2]); if (out && n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0) n = [-n[0], -n[1], -n[2]]; if (n[0] * 0.86 + n[1] * 0.86 + n[2] < 0.01) return; const q = p.map(flatten); const s = p[0][0] * 0.37 + p[0][1] * 0.71 + p[0][2] * 0.13 + p[2][2];
  shape(c, q.flat(), soft ? mix(lit(color, n), color, soft) : lit(color, n)); if (!split || p.length < 3) return; if (p.length === 4) { const k = wave(s) > 0.5; shape(c, (k ? [q[0], q[1], q[2]] : [q[1], q[2], q[3]]).flat(), lit(color, n, 0.05 + wave(s + 1) * 0.07)); } else if (p.length > 4) for (let i = 1; i < p.length - 1; i++) shape(c, [q[0], q[i], q[i + 1]].flat(), lit(color, n, (wave(s + i) - 0.5) * 0.13));
}
/** Box: x, y middle of the floor, z height of the floor. */
export function box(c: Pen, x: number, y: number, z: number, w: number, d: number, h: number, color: string, top = color): void {
  const a = x - w / 2, b = x + w / 2, e = y - d / 2, f = y + d / 2, t = z + h; face(c, [[a, f, z], [b, f, z], [b, f, t], [a, f, t]], color, true, [0, 1, 0]); face(c, [[b, e, z], [b, f, z], [b, f, t], [b, e, t]], color, true, [1, 0, 0]); face(c, [[a, e, t], [b, e, t], [b, f, t], [a, f, t]], top, true, [0, 0, 1]);
}
/** Roof with a ridge along x or y. `gable` is the colour of the triangle under it. */
export function roof(c: Pen, x: number, y: number, z: number, w: number, d: number, h: number, color: string, gable: string, along: 'x' | 'y' = 'x', over = 7): void {
  const o = over, t = z + h, l = z - o * 0.5, p = (u: number, v: number, zz: number): V => (along === 'x' ? [x + u, y + v, zz] : [x + v, y + u, zz]), L = (along === 'x' ? w : d) / 2, S = (along === 'x' ? d : w) / 2, dir = (u: number, v: number, zz: number): V => (along === 'x' ? [u, v, zz] : [v, u, zz]);
  face(c, [p(L, -S, z), p(L, S, z), p(L, 0, t)], gable, true, dir(1, 0, 0)); face(c, [p(-L - o, 0, t), p(L + o, 0, t), p(L + o, -S - o, l), p(-L - o, -S - o, l)], color, true, dir(0, -1, 0.5)); face(c, [p(-L - o, 0, t), p(L + o, 0, t), p(L + o, S + o, l), p(-L - o, S + o, l)], color, true, dir(0, 1, 0.5));
  line(c, 3.2, [...flatten(p(L + o, -S - o, l)), ...flatten(p(L + o, 0, t)), ...flatten(p(L + o, S + o, l))], mix(color, MILK, 0.45));
}
/** A round thing with n sides that gets wider or narrower: post, skirt, tower, cone. */
export function cone(c: Pen, x: number, y: number, z: number, r0: number, r1: number, h: number, n: number, color: string, top = color, turn = 0.3): void {
  const at = (i: number, r: number, zz: number): V => { const a = turn + (i / n) * TAU; return [x + Math.cos(a) * r, y + Math.sin(a) * r, zz]; }, order = Array.from({ length: n }, (_, i) => i).sort((p, q) => { const a = turn + ((p + 0.5) / n) * TAU, b = turn + ((q + 0.5) / n) * TAU; return Math.cos(a) + Math.sin(a) - Math.cos(b) - Math.sin(b); });
  for (const i of order) face(c, r1 < 0.01 ? [at(i, r0, z), at(i + 1, r0, z), [x, y, z + h]] : [at(i, r0, z), at(i + 1, r0, z), at(i + 1, r1, z + h), at(i, r1, z + h)], color); if (r1 >= 0.01) face(c, Array.from({ length: n }, (_, i) => at(i, r1, z + h)), top);
}
/** A lump of facets: tree tops, heads, bread, bushes. */
export function ball(c: Pen, x: number, y: number, z: number, r: number, color: string, o: { tall?: number; n?: number; rows?: number; wild?: number; long?: number; soft?: number } = {}): void {
  const n = o.n ?? 7, rows = o.rows ?? 5, tall = o.tall ?? 1, wild = o.wild ?? 0, at = (i: number, j: number): V => { const b = (j / rows - 0.5) * Math.PI, a = ((i + (j % 2) * 0.5) / n) * TAU, q = j === 0 || j === rows ? 1 : 1 + (wave(((i + n) % n) * 3.1 + j * 7.7 + x) - 0.5) * wild; return [x + Math.cos(a) * Math.cos(b) * r * q * (o.long ?? 1), y + Math.sin(a) * Math.cos(b) * r * q, z + Math.sin(b) * r * tall * q]; };
  const all: V[][] = []; for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) { const s = j % 2, a = at(i, j), b = at(i + 1, j), u = at(i, j + 1), v = at(i + 1, j + 1); if (s) { if (j > 0) all.push([a, b, v]); if (j < rows - 1) all.push([a, v, u]); } else { if (j > 0) all.push([a, b, u]); if (j < rows - 1) all.push([b, v, u]); } }
  const deep = (f: V[]): number => f.reduce((q, p) => q + p[0] + p[1] + p[2], 0); all.sort((a, b) => deep(a) - deep(b)); for (const f of all) face(c, f, color, false, undefined, o.soft);
}
/** A flat sign on a wall that looks to the lower left ('y') or to the lower right ('x'). u runs right on the wall, v up. */
export function sign(c: Pen, wall: 'x' | 'y', at: number, p: [number, number][], color: string, shade = true): void { const q = p.map(([u, v]) => flatten(wall === 'y' ? [u, at, v] : [at, -u, v])); shape(c, q.flat(), shade ? lit(color, wall === 'y' ? [0, 1, 0] : [1, 0, 0]) : color); }
export const pane = (u: number, v: number, w: number, h: number): [number, number][] => [[u - w / 2, v], [u + w / 2, v], [u + w / 2, v + h], [u - w / 2, v + h]];
/** A sheet cut into uneven triangles: grass, stone, water, sky. `tint` gives the colour of each one. */
export function mesh(c: Pen, x: number, y: number, w: number, h: number, size: number, tint: (u: number, v: number, r: number) => string, squash = 0.7): void {
  const nx = Math.ceil(w / size), ny = Math.ceil(h / (size * squash)), at = (i: number, j: number): [number, number] => [x + (i + (j % 2) * 0.5 - 0.25 + (wave(i * 1.7 + j * 9.1) - 0.5) * 0.62) * size, y + (j + (wave(i * 4.3 + j * 2.9) - 0.5) * 0.62) * size * squash];
  for (let j = -1; j <= ny; j++) for (let i = -1; i <= nx; i++) { const s = ((j % 2) + 2) % 2, a = at(i, j), b = at(i + 1, j), u = at(i + s, j + 1), v = at(i + s - 1, j + 1), one = [a, b, u], two = [a, u, v]; for (const t of [one, two]) { const mx = (t[0][0] + t[1][0] + t[2][0]) / 3, my = (t[0][1] + t[1][1] + t[2][1]) / 3; shape(c, t.flat(), tint((mx - x) / w, (my - y) / h, wave(mx * 0.7 + my * 1.3))); } }
}
/** Runs a drawing inside a path only. */
export function inside(c: Pen, p: Path, f: () => void): void { c.save(); c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); c.clip(); f(); c.restore(); }
