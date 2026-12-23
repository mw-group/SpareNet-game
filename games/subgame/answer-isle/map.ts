// Answer Isle: the island as numbers. Height of the ground, where everything stands, where one may walk.
// make-world.mjs writes the same heights for Blender (blender/world.json), so ground and picture always agree.
// Units are metres; x to the right, z to the north (away from the viewer), y up. Knows nothing about the engine.

export interface Spot { x: number; z: number }
export const LOW = -0.55, HIGH = 0.12; // water at low and at high tide
export const WADE = 0.2; // so deep one still walks

const smooth = (a: number, b: number, v: number): number => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
/** About how far inside an oval a point lies, in metres; negative outside. */
const oval = (x: number, z: number, cx: number, cz: number, rx: number, rz: number): number => (1 - Math.hypot((x - cx) / rx, (z - cz) / rz)) * Math.min(rx, rz);
const join = (a: number, b: number, k: number): number => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.max(a, b) + (h * h * k) / 4; };

/** Distance to the coast: positive on land. */
export function inland(x: number, z: number): number {
  let d = oval(x, z, 0, 0, 16.5, 17);
  d = join(d, oval(x, z, 1, -14.5, 10, 7.5), 4);
  d = join(d, oval(x, z, 4, 13, 13, 11.5), 5);
  d = join(d, oval(x, z, -29.5, 3, 4.6, 5), 1);
  return d + 0.55 * Math.sin(x * 0.55 + z * 0.3) + 0.45 * Math.sin(z * 0.62 - x * 0.24 + 1.7);
}
/** The bare ground, before anything was levelled for a house. */
function wild(x: number, z: number): number {
  const d = inland(x, z);
  let y = d < 0 ? -0.12 + d * 0.3 : -0.12 + Math.min(d, 2.6) * 0.29;
  if (d > 2.2) y += 0.42 * smooth(2.2, 3.4, d);
  // The hill with the bell, in the north.
  const hill = 1 - Math.hypot((x - 6) / 10, (z - 16) / 9.5);
  y += 4.4 * smooth(0.02, 0.72, hill);
  // The mud flat in the west: dry at low tide, under water at high tide; a bar of sand leads over to the islet.
  const flat = Math.max(smooth(-0.4, 1.6, oval(x, z, -18.5, 0.5, 7.5, 9.5)), smooth(-0.3, 0.9, oval(x, z, -24, 2.4, 6, 2.1)));
  if (d < 1.6) y = mix(y, Math.max(y, -0.2 + 0.05 * Math.sin(x * 0.9) * Math.cos(z * 0.8)), flat * (1 - smooth(0.4, 1.6, d)));
  return Math.max(y, -3.2);
}
/** Level places: x, z, half width, half depth, height. */
const PADS: [number, number, number, number, number][] = [
  [0, -5, 4.6, 3.4, 1.05], [-8.6, -2.6, 2.8, 2.4, 1.05], [8.6, -1.4, 4.3, 3.1, 1.05], [6.2, -9.4, 2.6, 2, 1.0], [-6.8, 6.8, 3.6, 2.6, 1.05],
  [0.4, 6.6, 2.3, 2, 1.05], [9.4, 5.4, 3, 1.9, 1.15], [-11.2, 2.4, 1.6, 1.6, 1.0], [-6.2, -10.6, 2.6, 1.9, 0.9], [6, 17, 2.7, 2.3, 5.4], [-5.2, 12.4, 3.6, 2.6, 1.1], [-29.5, 3.6, 1.8, 1.8, 0.95],
];
export function ground(x: number, z: number): number {
  let y = wild(x, z);
  for (const [px, pz, w, d, h] of PADS) {
    const out = Math.hypot(Math.max(0, Math.abs(x - px) - w), Math.max(0, Math.abs(z - pz) - d));
    if (out < 1.8) y = mix(h, y, smooth(0, 1.8, out));
  }
  // The path up the hill has an even slope.
  for (let i = 1; i < HILLWAY.length; i++) {
    const a = HILLWAY[i - 1], b = HILLWAY[i], l = (b.x - a.x) ** 2 + (b.z - a.z) ** 2, t = Math.max(0, Math.min(1, ((x - a.x) * (b.x - a.x) + (z - a.z) * (b.z - a.z)) / l));
    const off = Math.hypot(x - a.x - (b.x - a.x) * t, z - a.z - (b.z - a.z) * t);
    if (off < 1.7) y = mix(mix(a.y, b.y, t), y, smooth(0.75, 1.7, off));
  }
  return y;
}
export const HILLWAY = [{ x: 3.4, z: 7.6, y: 1.1 }, { x: 6.2, z: 9.6, y: 1.9 }, { x: 9.8, z: 11.6, y: 3.2 }, { x: 9.6, z: 14.4, y: 4.4 }, { x: 7.4, z: 16.4, y: 5.4 }];
/** Trodden earth between the places. */
export const PATHS: [number, number][][] = [
  [[0, -21], [0, -14], [0, -5]], [[0, -5], [-4.5, -4.6], [-8.6, -5.6]], [[0, -5], [4, -4.4], [8.6, -5.2]], [[0, -5], [0.4, 0], [0.4, 4]], [[0.4, 3], [-3, 3.4], [-6.8, 3.6]],
  [[0.4, 3], [3, 5], [3.4, 7.6]], [[0, -11], [3, -11.6], [6.2, -11.8]], [[0, -12], [-3, -12.8], [-6.2, -13]], [[-6.8, 3.6], [-10, 0.4], [-14, 0.4]], [[-6.8, 3.6], [-10.4, 6], [-9.6, 10], [-5.2, 9.8]], [[0.4, 0.6], [5, 2.6], [9.4, 3.2]],
  HILLWAY.map((p) => [p.x, p.z] as [number, number]),
];

/** How far a place is from the middle of the nearest path; the edge of a path is at 0.8. */
export function toPath(x: number, z: number): number {
  let best = 1e9;
  for (const way of PATHS) for (let i = 1; i < way.length; i++) {
    const [ax, az] = way[i - 1], [bx, bz] = way[i], dx = bx - ax, dz = bz - az;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)));
    best = Math.min(best, Math.hypot(x - ax - dx * t, z - az - dz * t));
  }
  return best;
}

/** The pier runs south from the beach; one walks on it at this height. */
export const PIER = { x: 0, half: 1.35, from: -20.4, to: -31.5, y: 0.82 };
/** The footbridge to the islet, once it is built. */
export const BRIDGE = { z: 6.2, half: 0.75, from: -14.2, to: -27.4, y: 0.85 };

/** Where things stand and from where one uses them. `r` or `w`,`d` keep walkers out. */
export interface Place extends Spot { use: Spot; w: number; d: number; turn?: number }
export const PLACES = {
  hut: { x: -8.6, z: -2.4, w: 1.9, d: 1.6, use: { x: -8.6, z: -4.7 } },
  board: { x: 3.1, z: -3.2, w: 0.8, d: 0.3, use: { x: 3.1, z: -4.3 } },
  well: { x: 3.3, z: 0.2, w: 0.7, d: 0.7, use: { x: 3.3, z: -1.2 } },
  stall: { x: 6.2, z: -8.8, w: 1.7, d: 1.0, use: { x: 6.2, z: -10.8 } },
  guest: { x: -6.8, z: 7.4, w: 2.9, d: 1.8, use: { x: -6.8, z: 4.6 } },
  oto: { x: 0.4, z: 7.2, w: 1.6, d: 1.4, use: { x: 0.4, z: 4.9 } },
  glass: { x: 9.4, z: 5.6, w: 0, d: 0, use: { x: 9.4, z: 3.3 } },
  pump: { x: 14, z: 2.6, w: 0.7, d: 0.7, use: { x: 13, z: 1.5 } },
  bath: { x: -6.2, z: -10.2, w: 1.7, d: 1.0, use: { x: -6.2, z: -12.2 } },
  orchard: { x: -5.2, z: 12.4, w: 0, d: 0, use: { x: -5.2, z: 10.2 } },
  shed: { x: -11.2, z: 2.6, w: 1.2, d: 1.1, use: { x: -11.2, z: 0.6 } },
  bell: { x: 6, z: 17.4, w: 1.3, d: 0.7, use: { x: 6, z: 15.9 } },
  pier: { x: 0, z: -21, w: 0, d: 0, use: { x: 0, z: -19.4 } },
  bridge: { x: -14.4, z: 6.2, w: 0, d: 0, use: { x: -13, z: 6 } },
  islet: { x: -30, z: 4.2, w: 0.5, d: 0.5, use: { x: -29.5, z: 2.8 } },
  /** The bell in the mud. */
  mud: { x: -20.5, z: -3.4, w: 0.7, d: 0.7, use: { x: -19.6, z: -4.4 } },
  boat: { x: -26.8, z: 0.2, w: 0.5, d: 0.5, use: { x: -27.4, z: 1.2 } },
} satisfies Record<string, Place>;
export type PlaceId = keyof typeof PLACES;

/** The beds of the garden: the first four are there from the beginning, the next eight after digging, four stand under glass. */
export const BEDS: Spot[] = [
  ...[-2.9, -1.1].flatMap((z) => [6, 7.8].map((x) => ({ x, z }))),
  ...[-2.9, -1.1].flatMap((z) => [9.6, 11.4].map((x) => ({ x, z }))), ...[6, 7.8, 9.6, 11.4].map((x) => ({ x, z: 0.7 })),
  ...[7.6, 8.8, 10, 11.2].map((x) => ({ x, z: 5.4 })),
];
export const FRUITS: Spot[] = [{ x: -7.4, z: 12.6 }, { x: -5.2, z: 13.4 }, { x: -3, z: 12.6 }];

/** Things that only make the island nicer: where each stands and how much room it takes. */
export const DECOR = {
  flowers: { x: 6, z: -6.6, w: 1.3, d: 0.45 }, signpost: { x: 1.5, z: -6.3, w: 0.2, d: 0.2 }, birdbath: { x: -2.4, z: -10.4, w: 0.45, d: 0.45 }, pinwheels: { x: -2.6, z: 5, w: 0.9, d: 0.2 },
  scarecrow: { x: 13, z: -3.6, w: 0.3, d: 0.3 }, castle: { x: -9.4, z: -13.4, w: 0.9, d: 0.7 }, swing: { x: -7.4, z: -7.8, w: 1.2, d: 0.5 }, parasol: { x: 5.2, z: -15.9, w: 1.1, d: 0.8 },
  pond: { x: -2.4, z: -1.6, w: 1.2, d: 0.9 }, hammock: { x: 4.6, z: -13, w: 1.6, d: 0.4 }, garland: { x: 0, z: -8.6, w: 0, d: 0 }, telescope: { x: 3.6, z: 17.6, w: 0.4, d: 0.4 },
} satisfies Record<string, Spot & { w: number; d: number }>;
export type DecorId = keyof typeof DECOR;

/** Where a line can be cast: where one stands and where the float lies. */
export const WATERS = {
  pier: { stand: { x: 0, z: -30.7 }, float: { x: 0.3, z: -34.4 } },
  rocks: { stand: { x: 14.6, z: -5.4 }, float: { x: 18.2, z: -6.8 } },
  islet: { stand: { x: -31.6, z: 0.4 }, float: { x: -34.2, z: -2.2 } },
} as const;
export type WaterId = keyof typeof WATERS;

/** Trees, bushes, stones: kind, x, z, size. Those with a radius are walked round. */
export type Growth = 'leaf' | 'pine' | 'bush' | 'rock' | 'reed';
export const GROWTH: [Growth, number, number, number][] = [
  ['pine', -13.6, -6.2, 1.1], ['pine', -11.4, -8, 0.95], ['leaf', -12.4, -0.6, 0.9], ['bush', -10.8, -5.6, 1], ['leaf', -2.6, 9.4, 1.05], ['pine', -11.8, 8.4, 1.15], ['pine', -9.6, 13.6, 1], ['leaf', -1.4, 15.6, 1.1],
  ['pine', 1.4, 19.6, 1.2], ['pine', 3.6, 21.6, 1], ['pine', 10.6, 20.4, 1.15], ['leaf', 13.4, 16.6, 1], ['pine', 14.4, 12.6, 1.1], ['leaf', 13.6, 8.6, 0.95], ['bush', 12.6, 10.6, 1], ['bush', 2.4, 12.2, 1.1], ['leaf', -0.6, 11.8, 0.9],
  ['pine', 11.4, -8.4, 1], ['leaf', 9.6, -6.6, 0.8], ['bush', 3.4, -7.4, 0.9], ['bush', -3.4, -8.2, 1], ['leaf', -4, -14.6, 0.85], ['bush', 4.6, -14, 1], ['bush', -4.6, 0.6, 0.9], ['leaf', -4.4, 1.6, 0.95], ['bush', 5.2, 13.4, 0.9],
  ['rock', 14.6, -8, 1.3], ['rock', 16.2, -4, 1], ['rock', 15.8, 5.4, 1.2], ['rock', 9.4, -14.8, 0.9], ['rock', -8.4, -15, 1], ['rock', 12.6, 21.6, 1.3], ['rock', -3.2, 20.4, 1.1], ['rock', -32.4, 5.8, 1.1], ['rock', -28.2, 7, 0.8], ['rock', -14.6, -5, 0.8],
  ['pine', -31.8, 3.4, 0.9], ['bush', -28, 4.8, 0.8], ['reed', -13.6, 4, 1], ['reed', -14.2, -2.6, 1], ['reed', -13, 8.6, 1.1], ['reed', -13.4, 2.4, 0.9], ['bush', 0.6, 14.4, 1],
];

/** Where the tide leaves things: on the beaches and on the flat. */
export const DRIFT: Spot[] = [
  { x: -3, z: -18.6 }, { x: 3.2, z: -18.8 }, { x: 7.6, z: -16.6 }, { x: -6.8, z: -16.4 }, { x: 10.6, z: -12 }, { x: -13.4, z: -3.8 }, { x: 14.6, z: -1.2 }, { x: 1.6, z: -17 }, { x: -11.2, z: -10.2 }, { x: 15, z: 7.6 },
];
/** Shells and mussels, only at low tide. */
export const SHELLS: Spot[] = [{ x: -16.8, z: -2.4 }, { x: -19.4, z: 1.8 }, { x: -17.2, z: 4.6 }, { x: -21.8, z: 3.6 }, { x: -22, z: -1.2 }, { x: -18.4, z: -5.4 }];

// ───────── Walking ─────────

export const CELL = 0.5, X0 = -35, Z0 = -32.5, NX = 106, NZ = 114;
export const cell = (x: number, z: number): number => { const i = Math.round((x - X0) / CELL), j = Math.round((z - Z0) / CELL); return i < 0 || j < 0 || i >= NX || j >= NZ ? -1 : j * NX + i; };
export const spotOf = (c: number): Spot => ({ x: X0 + (c % NX) * CELL, z: Z0 + Math.floor(c / NX) * CELL });

export class Ways {
  /** Height one stands at, and whether something stands there. */
  readonly y = new Float32Array(NX * NZ);
  private shut = new Uint8Array(NX * NZ);
  private deck = new Uint8Array(NX * NZ);
  /** `built` names what stands on the island by now. */
  constructor(built: (id: string) => boolean) { this.set(built); }
  set(built: (id: string) => boolean): void {
    const { y, shut, deck } = this;
    shut.fill(0); deck.fill(0);
    for (let c = 0; c < y.length; c++) {
      const { x, z } = spotOf(c);
      y[c] = ground(x, z);
      const pier = Math.abs(x - PIER.x) <= PIER.half - 0.2 && z <= PIER.from && z >= (built('pier') ? PIER.to + 0.3 : -23.4);
      const bridge = built('bridge') && Math.abs(z - BRIDGE.z) <= BRIDGE.half - 0.2 && x <= BRIDGE.from && x >= BRIDGE.to;
      if (pier) { y[c] = PIER.y; deck[c] = 1; } else if (bridge) { y[c] = BRIDGE.y; deck[c] = 1; }
      // Railings: beside a deck nobody walks under it.
      else if ((Math.abs(x - PIER.x) < PIER.half + 0.2 && z < PIER.from - 0.6 && z > PIER.to - 1)) shut[c] = 1;
    }
    const block = (x: number, z: number, w: number, d: number): void => { for (let c = 0; c < y.length; c++) { const p = spotOf(c); if (Math.abs(p.x - x) < w && Math.abs(p.z - z) < d) shut[c] = 1; } };
    const always = ['hut', 'board', 'oto', 'shed'];
    for (const [id, p] of Object.entries(PLACES)) if (p.w && (always.includes(id) || built(id) || (id === 'bell' && built('frame')) || (id === 'boat' && true) || (id === 'mud' && !built('raised')))) block(p.x, p.z, p.w + 0.2, p.d + 0.2);
    BEDS.forEach((b, i) => { if (i < 4 || (i < 12 ? built('beds') : built('glass'))) block(b.x, b.z, i < 12 ? 0.62 : 0.4, i < 12 ? 0.62 : 0.7); });
    for (const [id, p] of Object.entries(DECOR)) if (p.w && built('x-' + id)) block(p.x, p.z, p.w + 0.1, p.d + 0.1);
    if (built('orchard')) for (const f of FRUITS) block(f.x, f.z, 0.45, 0.45);
    for (const [kind, x, z, s] of GROWTH) if (kind !== 'reed') block(x, z, (kind === 'rock' ? 0.75 : kind === 'bush' ? 0.5 : 0.4) * s, (kind === 'rock' ? 0.65 : kind === 'bush' ? 0.5 : 0.4) * s);
  }
  /** Whether one can stand in a cell when the water stands at `sea`. */
  free(c: number, sea: number): boolean { return c >= 0 && !this.shut[c] && (this.deck[c] === 1 || this.y[c] > sea - WADE); }
  /** The height for a place between the cells. */
  height(x: number, z: number): number { const c = cell(x, z); return c >= 0 && this.deck[c] ? this.y[c] : ground(x, z); }
  cellAt(x: number, z: number): number { return cell(x, z); }
  spot(c: number): Spot { return spotOf(c); }
  near(x: number, z: number, sea: number): number {
    let best = -1, far = 1e9;
    for (let c = 0; c < this.y.length; c++) if (this.free(c, sea)) { const dx = X0 + (c % NX) * CELL - x, dz = Z0 + Math.floor(c / NX) * CELL - z, d = dx * dx + dz * dz; if (d < far) { far = d; best = c; } }
    return best;
  }
  /** The way from one place to another as places to pass, [] when there is none. The goal may be shut: the way ends beside it. */
  path(from: Spot, to: Spot, sea: number): Spot[] {
    let a = cell(from.x, from.z), b = cell(to.x, to.z);
    if (!this.free(a, sea)) a = this.near(from.x, from.z, sea);
    const asked = b;
    if (!this.free(b, sea)) b = this.near(to.x, to.z, sea);
    if (a < 0 || b < 0) return [];
    const cost = new Float32Array(NX * NZ).fill(1e9), back = new Int32Array(NX * NZ).fill(-1), goal = spotOf(b);
    const heap: [number, number][] = [[0, a]];
    const push = (f: number, c: number): void => { let i = heap.push([f, c]) - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
    const pop = (): [number, number] => {
      const top = heap[0], last = heap.pop()!;
      if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = i * 2 + 1, r = l + 1; let m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } }
      return top;
    };
    const guess = (c: number): number => { const p = spotOf(c); return Math.hypot(p.x - goal.x, p.z - goal.z); };
    cost[a] = 0;
    let nearest = a, least = guess(a);
    while (heap.length) {
      const [, c] = pop(), i = c % NX;
      const g = guess(c); if (g < least) { least = g; nearest = c; }
      if (c === b) { nearest = c; break; }
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
        if ((!di && !dj) || i + di < 0 || i + di >= NX) continue;
        const n = c + dj * NX + di;
        if (n < 0 || n >= NX * NZ || !this.free(n, sea)) continue;
        if (di && dj && (!this.free(c + di, sea) || !this.free(c + dj * NX, sea))) continue;
        const v = cost[c] + (di && dj ? 0.7071 : 0.5) * (this.y[n] < sea ? 1.6 : 1);
        if (v < cost[n] - 1e-4) { cost[n] = v; back[n] = c; push(v + guess(n), n); }
      }
    }
    const cells: number[] = [];
    for (let c = nearest; c >= 0; c = back[c]) cells.push(c);
    cells.reverse();
    // Straight where nothing is in between.
    const out: Spot[] = [];
    let at: Spot = { x: from.x, z: from.z };
    for (let i = 0; i < cells.length;) {
      let k = i;
      while (k + 1 < cells.length && this.clear(at, spotOf(cells[k + 1]), sea)) k++;
      at = spotOf(cells[k]); out.push(at); i = k + 1;
    }
    if (nearest === b && b === asked && out.length) out[out.length - 1] = { x: to.x, z: to.z };
    return out;
  }
  private clear(a: Spot, b: Spot, sea: number): boolean {
    const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(d / 0.2);
    for (let i = 1; i <= n; i++) {
      const x = a.x + ((b.x - a.x) * i) / n, z = a.z + ((b.z - a.z) * i) / n;
      if (!this.free(cell(x, z), sea)) return false;
    }
    return true;
  }
}
