// Roofs. The map gives a flat slab; what is drawn on it is a roof of stone slates with a ridge that has sunk a little, eaves that stand out over the
// walls and are dark below, the ends of the rafters, and beams under the ceiling inside. Where one can walk on it the slab stays as it is and only
// gets an edge. Nothing here is solid: what one stands on, runs into and what stops the eye is still the slab and the walls of the map alone.

import type { Area, Floor, Wall } from './types';
import type { Part } from '../../../engine/api/stage3d';

/** One piece: where it counts as lying, what it looks like. `far`: only for the picture from afar; `near`: only for the one from near by. */
export interface Piece { x: number; z: number; look: string; part?: Part; floor?: Floor; far?: true; near?: true; /** So much of its light is left. */ dim?: number }
type Side = 'e' | 'w' | 'n' | 's';
/** Which slab, by a place on it (docs/ROOFS.md). `cope`: only uneven stones along these edges, seen from below. `beams`: only beams inside, so many metres apart, so high.
 *  `high`: it leans with that side against something higher, else it has its ridge in the middle. `rise`: metres up for each metre in. `sag`: how far it has sunk in its middle.
 *  `joins`: at this end it goes on as another one. `broken`: many slates are gone along the eaves.
 *  `open`: no ceiling, one looks up between the beams to the slates; the slab is not drawn. `plain`: nobody is ever inside. `net`: at this end of the eaves a net with stones hangs down. `simple`: the simple slates and eaves, for a large one that is only seen from afar. `later`: not shown yet. */
interface Roof { at: [x: number, z: number, y: number]; high?: Side; rise?: number; sag?: number; joins?: Side; broken?: true; cope?: string; beams?: [apart: number, high: number]; open?: true; plain?: true; simple?: true; net?: Side; later?: true; along?: 'x' | 'z' }
const ROOFS: Record<string, Roof[]> = {
  gate: [
    // The open shed beside the yard, seen from the first lamp.
    { at: [16, -181, 6], high: 'e', rise: 0.5, open: true, net: 's' },
    // The hall of weighing: four wings round its well of light.
    { at: [-4, -220, 14.4], rise: 0.3, along: 'x', beams: [5, 0.45] }, { at: [-4, -196, 14.4], rise: 0.3, along: 'x', beams: [5, 0.45] },
    { at: [-16, -208, 14.4], rise: 0.26, along: 'z', beams: [5, 0.45] }, { at: [8, -208, 14.4], rise: 0.26, along: 'z', beams: [5, 0.45] },
    { at: [-29, -215, 6.4] }, { at: [-27, -204.4, 6.2] }, { at: [-48.4, -197, 0] }, { at: [-4, -55, 30.4], along: 'z', joins: 'n' },
    { at: [-46, -174, 0.8], cope: 'wn' }, { at: [-56, -179, 0.8], cope: 'w' },
    { at: [-20, -112, -6.6], beams: [2.4, 0.14] }, { at: [-60, -179, -4.2], beams: [2.6, 0.14] },
  ],
  // The halls of the foundry are cut into the rock and shut with beams.
  foundry: [
    { at: [113, 52, 24.4], beams: [4, 0.5] }, { at: [85, 52, 17], beams: [4, 0.34] }, { at: [135, 58, 14], beams: [4, 0.3] }, { at: [113, 75, 0], beams: [4, 0.34] }, { at: [91, 66, -0.1], beams: [4, 0.26] }, { at: [86, 48, -7], beams: [4, 0.34] },
    { at: [89, 52, -17], beams: [4, 0.32] }, { at: [112, 30, -24.6], beams: [4, 0.36] }, { at: [152, 36, -30.2], beams: [4, 0.42] }, { at: [211, 41, -36.6], beams: [4, 0.28] }, { at: [80, 28.5, -49.2], beams: [4, 0.24] }, { at: [47.5, 16, -49.2], beams: [4, 0.24] },
  ],
  // The long roof over the covered lane of the Low Pan, and the small houses that stand on the old roofs.
  low: [
    { at: [357, -6, -82], rise: 0.2, sag: 0.12, plain: true, simple: true },
    { at: [252.75, 33, -84.7], rise: 0.34, sag: 0.12, plain: true }, { at: [268, 35.75, -84.7], rise: 0.42, sag: 0.2, plain: true }, { at: [253, 24, -84.7], rise: 0.38, sag: 0.08, plain: true, broken: true },
    { at: [293.5, 39.75, -92.7], rise: 0.3, sag: 0.12, plain: true }, { at: [311, 40.5, -92.7], rise: 0.34, sag: 0.2, plain: true }, { at: [331, 38, -92.7], rise: 0.42, sag: 0.08, plain: true },
    { at: [336.5, 27.5, -92.7], rise: 0.38, sag: 0.12, plain: true, broken: true }, { at: [338.25, 8.5, -87.7], rise: 0.3, sag: 0.2, plain: true }, { at: [337.5, -8.5, -87.7], rise: 0.34, sag: 0.08, plain: true },
    { at: [332, -23.25, -87.7], rise: 0.42, sag: 0.12, plain: true }, { at: [245.75, 7.5, -83.7], rise: 0.38, sag: 0.2, plain: true, broken: true }, { at: [268.5, 9, -98.7], rise: 0.3, sag: 0.08, plain: true },
    { at: [267, -7, -98.7], rise: 0.34, sag: 0.12, plain: true }, { at: [271, -21.25, -98.7], rise: 0.42, sag: 0.2, plain: true },
  ],
  field: [{ at: [-49, 0, 5.4], high: 'e', broken: true }],
  pillar: [
    { at: [-41, 0, 4.4] }, { at: [-4, -41, 30.4], along: 'z', joins: 's' },
    { at: [0, -28, 104.4], cope: 's' }, { at: [0, 28, 104.4], cope: 'n' }, { at: [-28, 0, 104.4], cope: 'w' }, { at: [28, 0, 104.4], cope: 'e' }, { at: [-39, 0, 26], cope: 'w' },
    { at: [0, 0, 114], cope: 'nsew', beams: [8.4, 0.9] },
    { at: [-27, -0.4, 90.4], beams: [4.1, 0.34], along: 'z' }, { at: [4, -40, 30.4], beams: [4, 0.26] }, { at: [5, -29, 30.4], beams: [4, 0.26] }, { at: [-25, 0, 30], beams: [4, 0.26] }, { at: [-25, 15, 30], beams: [4, 0.26] },
    { at: [-30, 30, 17], beams: [4, 0.26] }, { at: [-33, 15, 17], beams: [4, 0.26] }, { at: [-33, 0, 6], beams: [3, 0.2] },
  ],
};

/** A roof as high as `TALL` is only ever seen from far below: its slates are the simple ones, only the eaves are whole. So are the houses along the upper street, whose tops lie above `STREET`.
 *  How far the eaves stand out, metres between two rafters and two beams, the parts along the eaves. */
const OUT = 0.42, TALL = 12, STREET = 90, RAFTER = 1.5, BEAM = 2.7, EAVES = ['p-roof-edge-a', 'p-roof-edge-b'];

/** The simple slates are lighter in their paint than the whole ones. */
const FARTHER = '#d9d9d9';
/** Where an area has no picture for it. */
const COLORS: Record<string, string> = { roof: '#8a8780', rock: '#8a8780', under: '#4a4742', cord: '#3b362f', wall: '#8e8b85', wood: '#574b3e' };
/** A number from 0 to 1 that belongs to this place. */
const luck = (x: number, y: number, z: number): number => { const s = Math.sin(x * 12.9898 + y * 37.719 + z * 78.233) * 43758.5453; return s - Math.floor(s); };
const span = (f: Floor): { x0: number; x1: number; z0: number; z1: number; y: number } => { const xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]); return { x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), y: f.p[0][2] }; };
/** Whether a wall stands there that goes on above the slab: no eaves into it. */
const against = (w: Wall, x: number, z: number, y: number): boolean => {
  if (w.look === 'unseen' || w.y1 < y + 0.4 || w.y0 > y + 0.6) return false; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz) || 1, u = ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / l, v = ((x - w.a[0]) * dz - (z - w.a[1]) * dx) / l; return u > -0.2 && u < l + 0.2 && Math.abs(v) < w.t / 2 + 0.2;
};

const slabOf = (a: Area, r: Roof): Floor | undefined => a.floors.find((q) => { if (q.look !== 'roof') return false; const s = span(q); return Math.abs(s.y - r.at[2]) < 0.3 && r.at[0] > s.x0 && r.at[0] < s.x1 && r.at[1] > s.z0 && r.at[1] < s.z1; });
/** The slabs that are not drawn. */
export const roofed = (a: Area): Set<Floor> => new Set((ROOFS[a.id] ?? []).filter((r) => r.open && !r.later).map((r) => slabOf(a, r)!));

/** `tops`: flat tops of houses (houses.ts). Each gets a roof of its own, no two alike: how steep, how far it has sunk, where slates are gone. */
export function roofs(a: Area, tops: Floor[] = []): Piece[] {
  const all: Piece[] = [], own = tops.map((f): [Roof, Floor] => { const s = span(f), q = luck(s.x0, s.y, s.z0), p = luck(s.z0, s.x1, s.y); return [{ at: [0, 0, s.y], rise: 0.34 + q * 0.3, sag: 0.05 + p * 0.22, plain: true, ...(p > 0.7 ? { broken: true } : {}) }, f]; });
  for (const [r, f] of [...(ROOFS[a.id] ?? []).flatMap((q): [Roof, Floor][] => { const f = q.later ? undefined : slabOf(a, q); return f ? [[q, f]] : []; }), ...own]) {
    const s = span(f), tall = !!r.simple || s.y >= (r.plain ? STREET : TALL), alongX = r.along ? r.along === 'x' : r.high ? r.high === 'n' || r.high === 's' : s.x1 - s.x0 > s.z1 - s.z0, long = alongX ? s.x1 - s.x0 : s.z1 - s.z0, wide = alongX ? s.z1 - s.z0 : s.x1 - s.x0, thick = f.thick ?? 0.4;
    /** u along the ridge from its middle, v away from it, to the world. */
    const at = (u: number, v: number): [number, number] => (alongX ? [(s.x0 + s.x1) / 2 + u, (s.z0 + s.z1) / 2 + v] : [(s.x0 + s.x1) / 2 + v, (s.z0 + s.z1) / 2 + u]);
    const quad = (look: string, u0: number, u1: number, v0: number, v1: number, y: (u: number, v: number) => number, deep: number, more: Partial<Piece> = {}): void => { const [x, z] = at((u0 + u1) / 2, (v0 + v1) / 2); all.push({ x, z, look, floor: { p: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map(([u, v]) => [...at(u, v), y(u, v)] as [number, number, number]), look, thick: deep } as Floor, ...more }); };
    const box = (look: string, u: number, v: number, y: number, size: [along: number, high: number, across: number], more: Partial<Piece> = {}): void => { const [x, z] = at(u, v); all.push({ x, z, look, part: { kind: 'box', color: COLORS[look], size: alongX ? size : [size[2], size[1], size[0]], at: [x, y, z] }, ...more }); };
    const blocked = (u: number, v: number): boolean => { const [x, z] = at(u, v); return a.walls.some((w) => against(w, x, z, s.y)); };
    const free = (side: 1 | -1, end: boolean): boolean => { let n = 0; for (const q of [-0.35, 0, 0.35]) if (blocked(end ? side * (long / 2 + 0.3) : q * long, end ? q * wide : side * (wide / 2 + 0.3))) n++; return n < 2; };
    const half = wide / 2, lean = !r.high ? 0 : r.high === 'e' || r.high === 'n' ? 1 : -1, crest = lean * half, run = lean ? wide : half, rise = r.rise ?? 0.5, slope = !r.cope && !(r.beams && r.rise === undefined), joins = (e: 1 | -1): boolean => r.joins === (alongX ? (e > 0 ? 'e' : 'w') : e > 0 ? 'n' : 's');
    /** The slope as an angle, how far it is from the crest down to the wall, how much lower it lies along the middle of the house: ridge and eaves have both given way. */
    const pitch = Math.atan(rise), down = run / Math.cos(pitch), down1 = Math.sin(pitch), out1 = Math.cos(pitch), sag = r.sag ?? Math.min(0.25, long * 0.018), low = (u: number): number => sag * Math.max(0, 1 - (2 * u / long) ** 2);
    const top = (u: number, v: number): number => s.y + (run - Math.abs(v - crest)) * rise - low(u);
    /** One made part on the slope of this side: `u` along it, `d` metres up from the wall, over `w` metres of it. */
    const piece = (name: string, side: number, u: number, d: number, w: number, scale: [number, number, number], more: Partial<Piece> = {}, turn = 0): void => {
      let color: string | undefined;
      if (tall && (r.simple || !EAVES.includes(name)) && name !== 'p-roof-hang') { name += '-far'; color = FARTHER; }
      const [x, z] = at(u, crest + side * (run - d * out1)), [ox, oz] = alongX ? [0, side] : [side, 0], yaw = Math.atan2(ox, oz) * 57.29578, along = alongX ? side : -side, tilt = Math.atan((low(u - along * w / 2) - low(u + along * w / 2)) / w) * 57.29578;
      all.push({ x, z, look: '', part: { kind: 'glb', name, at: [x, s.y + d * down1 - low(u) + 0.02, z], turn: [pitch * 57.29578, yaw + turn, tilt], scale, ...(color ? { color } : {}) }, ...more });
    };
    if (slope) for (const side of [-1, 1] as const) {
      if (side === lean) continue;
      const hangs = free(side, false), first = hangs ? 0.35 : 0, n = Math.max(1, Math.round(long / (r.simple ? 6.4 : 4))), w = long / n, rows = Math.max(1, Math.round((down - first) / (r.simple ? 3.6 : tall && r.plain ? 2 : 1))), deep = (down - first) / rows;
      for (let j = 0; j < n; j++) {
        const u = -long / 2 + (j + 0.5) * w; if (hangs) piece(EAVES[(j + (side > 0 ? 1 : 0)) % EAVES.length], side, u, 0, w, [w / 4, 1, 1]);
        for (let i = 0; i < rows; i++) { const c = luck(j, i, side * 3 + s.z0); piece(c < (r.broken ? 0.34 - i * 0.05 : 0.09) ? 'p-roof-slates-gone' : c < 0.55 ? 'p-roof-slates-a' : 'p-roof-slates-b', side, u, first + i * deep, w, [w / 4, 1, deep]); }
      }
      // A net with stones lies on it here and there, where the wind gets under the slates.
      if (!tall) for (let k = 0; k < Math.floor(long * down / 60); k++) piece('p-roof-weight', side, (luck(k, 3, s.z0) - 0.5) * (long - 3), down * (0.35 + luck(k, 5, s.x0) * 0.4), 1.6, [1.1, 1, 1.1], {}, (luck(k, 7, 1) - 0.5) * 24);
      for (const e of [-1, 1] as const) if (!joins(e) && free(e, true)) { const m = Math.max(1, Math.round(down / (r.simple ? 3.6 : tall && r.plain ? 2 : 1))), q = down / m, turned = alongX ? side : -side; for (let i = 0; i < m; i++) piece('p-roof-verge', side, e * long / 2, i * q, 1, [e * turned, 1, q]); }
      if (r.net && hangs) piece('p-roof-hang', side, (r.net === 'n' || r.net === 'e' ? 1 : -1) * (long / 2 - 0.3), -0.3, 1, [1, 1, 1]);
      quad('rock', -long / 2, long / 2, crest, crest + side * (run + (hangs ? OUT : 0)), (_, v) => top(0, v) + 0.1, 0.14, { far: true, dim: 0.7 });
      // The boards below the slates, for whoever looks up inside; the stones of the eaves throw their shadow by themselves.
      if (r.open) for (let j = 0; j < n; j++) quad('wood', -long / 2 + j * w, -long / 2 + (j + 1) * w, crest, crest + side * run, (u, v) => top(u, v) - 0.03, 0.05, { near: true, dim: 0.62 });
      // Rafters under them, lighter than the boards.
      if (r.open) { const m = Math.max(2, Math.round(long / RAFTER)); for (let j = 0; j < m; j++) { const u = -long / 2 + (j + 0.5 + (luck(j, 13, s.z0) - 0.5) * 0.4) * long / m; quad('wood', u - 0.09, u + 0.09, crest, crest + side * (run - 0.05), (_, v) => top(u, v) - 0.08, 0.2, { near: true, dim: 0.95 }); } }
    }
    if (slope) {
      if (!lean) { const n = Math.max(1, Math.round(long / (r.simple ? 6.4 : 4))), w = long / n; for (let j = 0; j < n; j++) { const u = -long / 2 + (j + 0.5) * w, [x, z] = at(u, crest), a0 = Math.atan((low(u - w / 2) - low(u + w / 2)) / w) * 57.29578; all.push({ x, z, look: '', part: { kind: 'glb', name: tall ? 'p-roof-ridge-far' : 'p-roof-ridge', at: [x, top(u, crest) + 0.12, z], turn: [0, alongX ? 0 : 90, alongX ? a0 : -a0], scale: [w / 4, 1, 1], ...(tall ? { color: FARTHER } : {}) } }); } }
      // The gables.
      for (const e of [-1, 1] as const) { if (joins(e) || !free(e, true)) continue; const [x, z] = at(e * (long / 2 - 0.16), 0), peak = run * rise; all.push({ x, z, look: 'wall', part: { kind: 'plate', points: [[-half, -0.05], [half, -0.05], [alongX ? -crest : crest, peak]], depth: 0.28, color: COLORS.wall, at: [x, s.y, z], turn: [0, alongX ? 90 : 0, 0] } }); }
    }
    // Inside: beams from wall to wall and one along the middle that they carry, close below the slab.
    const below = !r.plain && a.floors.some((q) => { if (q === f || q.look === 'unseen' || q.look === 'roof') return false; const g = span(q), [x, z] = [(s.x0 + s.x1) / 2, (s.z0 + s.z1) / 2]; return x > g.x0 && x < g.x1 && z > g.z0 && z < g.z1 && g.y < s.y - 2.2 && g.y > s.y - 14; }), [apart, high] = r.beams ?? [BEAM, 0.3];
        // Uneven stones along the edges, for whoever looks up from below.
    for (const c of r.cope ?? '') {
      const run = c === 'n' || c === 's', l = run ? s.x1 - s.x0 : s.z1 - s.z0, n = Math.max(2, Math.round(l / 2.3)); let p = 0;
      for (let j = 0; j < n; j++) { const q = j === n - 1 ? l : (j + 1 + (luck(j, 3, s.y) - 0.5) * 0.5) * l / n, k = luck(j, 9, l), tall = 0.32 + k * k * 0.75, deep = 0.9, out = 0.12 + luck(j, 5, l) * 0.2, m = (p + q) / 2, x = run ? s.x0 + m : c === 'e' ? s.x1 + out - deep / 2 : s.x0 - out + deep / 2, z = run ? (c === 'n' ? s.z1 + out - deep / 2 : s.z0 - out + deep / 2) : s.z0 + m; all.push({ x, z, look: 'wall', part: { kind: 'box', color: COLORS.wall, size: run ? [q - p - 0.05, tall + 0.3, deep] : [deep, tall + 0.3, q - p - 0.05], at: [x, s.y + tall / 2 - 0.15, z] } }); p = q; }
    }
    if ((slope && (below || r.open)) || r.beams) { const n = Math.max(2, Math.round(long / apart)); for (let j = 0; j < n; j++) { const u = -long / 2 + (j + 0.5) * long / n, [x, z] = at(u, 0), y = s.y - (r.open ? 0.1 : thick) + 0.02; if (wide < 14 && !r.open) all.push({ x, z, look: '', part: { kind: 'glb', name: 'p-roof-beam', at: [x, y, z], turn: [0, alongX ? 90 : 0, 0], scale: [wide / 5.2, high / 0.3 * 1.1, high / 0.3 * 1.1] } }); else box('wood', u, 0, y - high / 2, [high * 0.8, high, wide - 0.1], { near: true, dim: 1 }); }
      // What carries the rafters along an open front.
      if (r.open) box('wood', 0, -crest + lean * 0.35, s.y - 0.24, [long - 0.2, 0.3, 0.34], { near: true, dim: 1 }); if (slope && !r.open) box('wood', 0, 0, s.y - thick - 0.06, [long - 0.1, 0.14, 0.3], { near: true, dim: 0.5 }); }
  }
  return all;
}
