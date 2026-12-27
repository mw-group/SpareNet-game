// Walls seen from afar, in fewer pieces. A cliff is laid from pieces four metres high; from a distance, a whole run of them that stand
// on each other is one piece drawn taller. Only for forms that are shown from far off, where the mist hides the longer strokes.

import type { Part } from '../../../engine/api/stage3d';

type Glb = Extract<Part, { kind: 'glb' }>;
/** How high the pieces are that may be drawn taller, by name. */
const HIGH: Record<string, number> = { 'p-cliff-far': 4, 'p-corner-far': 4, 'p-wall-mid-a-far': 4, 'p-wall-mid-b-far': 4, 'p-shaft-far': 4 };
/** Pieces that have no simple form of their own take the shape of another one. */
const AS: Record<string, string> = { 'p-cliff-b-far': 'p-cliff-far' };
/** How tall one piece may become: above the ground, and in the depth below it, where nobody ever comes near. */
const TALL = 17, DEEP = 64, GROUND = -10;

const sizes = (p: Glb): [number, number, number] => (typeof p.scale === 'number' ? [p.scale, p.scale, p.scale] : p.scale ?? [1, 1, 1]);

/** What lies along the top of a heap comes in pieces of so many metres. Two that lie end to end, about as high, are one twice as long. */
const LONG: Record<string, number> = { 'p-heap-top-far': 4, 'p-heap-far': 4 };
function paired(parts: readonly Part[]): Part[] {
  const out: Part[] = [], rows = new Map<string, Glb[]>();
  for (const p of parts) { if (p.kind !== 'glb' || !LONG[p.name] || !p.at) { out.push(p); continue; } const k = `${p.name},${(p.turn?.[1] ?? 0).toFixed(1)}`, l = rows.get(k); if (l) l.push(p); else rows.set(k, [p]); }
  for (const row of rows.values()) {
    const t = (row[0].turn?.[1] ?? 0) * Math.PI / 180, u = (p: Glb): number => p.at![0] * Math.cos(t) - p.at![2] * Math.sin(t), v = (p: Glb): number => p.at![0] * Math.sin(t) + p.at![2] * Math.cos(t), long = (p: Glb): number => LONG[p.name] * Math.abs(sizes(p)[0]), left = new Set(row.sort((p, q) => u(p) - u(q)));
    for (const p of row) if (left.delete(p)) {
      const q = [...left].find((o) => Math.abs(v(o) - v(p)) < 0.35 && Math.abs(o.at![1] - p.at![1]) < 0.5 && Math.abs(sizes(o)[1] - sizes(p)[1]) < 0.4 && Math.abs(u(o) - u(p) - (long(o) + long(p)) / 2) < 0.5); if (!q) { out.push(p); continue; }
      left.delete(q); const [a, b, c] = sizes(p), [x, y, z] = p.at!, [X, Y, Z] = q.at!; out.push({ ...p, at: [(x + X) / 2, (y + Y) / 2, (z + Z) / 2], scale: [a * (1 + long(q) / long(p)), b, c] });
    }
  }
  return out;
}

/** The same parts with runs of wall joined upward. */
export function fewer(parts: readonly Part[]): Part[] {
  const out: Part[] = [], runs = new Map<string, Glb[]>();
  // A corner is square: which way it is turned makes no difference.
  for (const p0 of paired(parts)) {
    if (p0.kind !== 'glb') { out.push(p0); continue; }
    const p: Glb = AS[p0.name] ? { ...p0, name: AS[p0.name] } : p0;
    if (!HIGH[p.name] || !p.at) { out.push(p); continue; }
    const k = [p.name, p.at[0].toFixed(2), p.at[2].toFixed(2), (p.turn ?? [0, 0, 0]).map((t) => (p.name === 'p-corner-far' ? t % 90 : t).toFixed(1)), p.color ?? ''].join();
    const c = runs.get(k); if (c) c.push(p); else runs.set(k, [p]);
  }
  for (const run of runs.values()) {
    const high = HIGH[run[0].name], top = (p: Glb): number => p.at![1] + high * sizes(p)[1]; run.sort((p, q) => p.at![1] - q.at![1]); let last: Glb | null = null;
    for (const p of run) {
      // Pieces overlap a little, or leave a hand's breadth, and one may be a hair wider than the next.
      if (last && Math.abs(p.at![1] - top(last)) < 0.4 && Math.abs(sizes(p)[0] - sizes(last)[0]) < 0.03 && Math.abs(sizes(p)[2] - sizes(last)[2]) < 0.03 && top(p) - last.at![1] < (top(p) < GROUND ? DEEP : TALL)) { const s = sizes(last); last.scale = [s[0], (top(p) - last.at![1]) / high, s[2]]; continue; }
      if (last) out.push(last); last = { ...p };
    }
    if (last) out.push(last);
  }
  return out;
}

/** Faces of a painted wall that are as light at one end as at the other: name, and whether they are as light above as below. */
const EVEN: Record<string, boolean> = { 'p-face-1111': true, 'p-face-0000': true, 'p-face-0011': false, 'p-face-1100': false };
/** The darker corners of a wall are not seen from so far off; its dark foot is. */
const EVENED: Record<string, string> = { 'p-face-0110': 'p-face-1111', 'p-face-1001': 'p-face-1111', 'p-face-0010': 'p-face-0011', 'p-face-0001': 'p-face-0011', 'p-face-0100': 'p-face-1100', 'p-face-1000': 'p-face-1100' };
const grey = (p: Glb): number => parseInt((p.color ?? '#ffffff').slice(1, 3), 16);
/** Half of what a plate measures from corner to corner, wherever its origin lies: the corners around a round window hang far from theirs. */
const across = (l: readonly (readonly [number, number])[]): number => { const long = (k: 0 | 1): number => Math.max(...l.map((q) => q[k])) - Math.min(...l.map((q) => q[k])); return Math.hypot(long(0), long(1)) / 2 + 0.01; };
/** Less than six metres across. */
const small = (p: Part): boolean => (p.kind === 'plate' ? across(p.points) : p.kind === 'box' ? Math.hypot(...p.size) / 2 : p.kind === 'cylinder' ? Math.hypot(p.radius, p.height / 2) : Infinity) < 3;
/** The same parts with faces of one wall that touch joined into one, first along the wall, then upward, and round things with fewer sides. The picture on them is laid by metres, so it does not move. `dim`: what is always seen through a hundred metres of mist and more. */
export function broad(parts: readonly Part[], dim: (p: Part) => boolean = () => false): Part[] {
  const out: Part[] = []; let faces: Glb[] = [];
  for (const p0 of parts) {
    // Of what lies deep in the mist, small things are left out, and a wall is of one light from foot to top.
    const deep = dim(p0); if (deep && small(p0)) continue;
    const name = p0.kind === 'glb' ? EVENED[p0.name] ?? p0.name : '', p = p0.kind === 'glb' && name !== p0.name || deep && name.startsWith('p-face-') ? { ...p0, name: deep ? 'p-face-1111' : name } as Part : p0;
    // The lowest and the topmost ring of a dome are a metre high.
    if (deep && p.kind === 'cylinder' && p.height < 1.5) continue;
    if (p.kind === 'cylinder' && (p.sides ?? 12) > 8 && p.radius < 12) out.push({ ...p, sides: deep ? 6 : 8 });
    else if (p.kind === 'glb' && p.at && EVEN[p.name] !== undefined && !(p.turn?.[0] || p.turn?.[2])) faces.push(p); else out.push(p);
  }
  for (const up of [false, true]) {
    const runs = new Map<string, Glb[]>(), next: Glb[] = [];
    for (const p of faces) {
      if (up && !EVEN[p.name]) { next.push(p); continue; }
      const yaw = p.turn?.[1] ?? 0, t = yaw * Math.PI / 180, [x, y, z] = p.at!, s = sizes(p), off = x * Math.sin(t) + z * Math.cos(t), k = [p.name, yaw.toFixed(1), off.toFixed(2), ...(up ? [(x * Math.cos(t) - z * Math.sin(t)).toFixed(2), s[0].toFixed(2)] : [y.toFixed(2), s[1].toFixed(2)])].join();
      const c = runs.get(k); if (c) c.push(p); else runs.set(k, [p]);
    }
    for (const run of runs.values()) {
      const t = (run[0].turn?.[1] ?? 0) * Math.PI / 180, from = (p: Glb): number => (up ? p.at![1] : p.at![0] * Math.cos(t) - p.at![2] * Math.sin(t) - sizes(p)[0] / 2); run.sort((p, q) => from(p) - from(q)); let last: Glb | null = null;
      for (const p of run) {
        const s = sizes(p);
        if (last && Math.abs(from(last) + sizes(last)[up ? 1 : 0] - from(p)) < 0.03 && Math.abs(grey(p) - grey(last)) < 24) {
          const l = sizes(last), a = last.at!; if (up) last.scale = [l[0], l[1] + s[1], 1]; else { last.scale = [l[0] + s[0], l[1], 1]; last.at = [a[0] + Math.cos(t) * s[0] / 2, a[1], a[2] - Math.sin(t) * s[0] / 2]; } continue;
        }
        if (last) next.push(last); last = { ...p };
      }
      if (last) next.push(last);
    }
    faces = next;
  }
  // Whatever is left of a wall that is no higher than a kerb or no larger than a gate is a dot or two from there.
  return [...out, ...faces.filter((p) => { const [w, h] = sizes(p); return !(dim(p) && (h < 0.55 || w * h < 12)); })];
}
