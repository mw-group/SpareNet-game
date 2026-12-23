/**
 * The loom: colours a garment mask (light and shadow of white cloth) with any stuff, pattern, dyes and trimming.
 * Pure arithmetic on pixels, no engine: the same code runs in the game and in the test pages.
 *
 * The pattern does not lie flat on the picture. Every garment gets a map that tells for each pixel where on the
 * bolt of cloth it was cut from: across the body it follows the width of the garment, so a pattern spreads towards
 * the hem of a wide skirt; down the skirt it bends with the hem; on sleeves it follows the arm; in folds it shifts.
 */

export interface Pixels { width: number; height: number; data: Uint8ClampedArray }
export type Rgb = readonly [number, number, number];

export const WIDTH = 620, HEIGHT = 1240;
/** Middle line of the figures. */
export const MIDDLE = 309;

const FINE = 16, FAR = 2000;

export type Cut = 'top' | 'skirt' | 'legs' | 'dress' | 'coat' | 'cape' | 'small';

export interface Shape {
  cut: Cut;
  /** All maps cover only `box`, row by row, to save memory. */
  light: Uint8Array;
  cover: Uint8Array;
  /** Where on the bolt, in FINE-ths of a pixel: `u` for motifs, `line` for upright stripes, `v` downwards. */
  u: Int16Array; line: Int16Array; v: Int16Array;
  /** Distance to the hem in FINE-ths of a pixel, FAR where there is none. */
  hem: Int16Array;
  /** The hem itself: lowest row of cloth per column, -1 without. */
  edge: Int16Array;
  /** First and last row and column with cloth. */
  box: { x0: number; y0: number; x1: number; y1: number };
}

const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);

/** Running mean over `r` neighbours each side; entries where `ok` is false are left out and then filled. */
function smooth(values: Float32Array, ok: Uint8Array, r: number): Float32Array {
  const n = values.length, out = new Float32Array(n);
  let last = NaN;
  for (let i = 0; i < n; i++) {
    let s = 0, w = 0;
    for (let k = Math.max(0, i - r); k <= Math.min(n - 1, i + r); k++) if (ok[k]) { s += values[k]; w++; }
    out[i] = w ? (last = s / w) : last;
  }
  for (let i = n - 1, next = NaN; i >= 0; i--) { if (Number.isNaN(out[i])) out[i] = next; else next = out[i]; }
  return out;
}

/** Middle line of the left arm (as seen), as a smooth curve down the picture. */
const ARM: readonly (readonly [number, number])[] = [[214, 180], [199, 240], [181, 330], [163, 410], [130, 490], [98, 563], [60, 640]];
function armAt(y: number): { x: number; slope: number } {
  for (let i = 1; i < ARM.length; i++) if (y <= ARM[i][1] || i === ARM.length - 1) {
    const a = ARM[i - 1], b = ARM[i], t = (y - a[1]) / (b[1] - a[1]);
    return { x: a[0] + (b[0] - a[0]) * t, slope: (b[0] - a[0]) / (b[1] - a[1]) };
  }
  return { x: 0, slope: 0 };
}
/** Line between sleeve and body on the left side. */
const HOLE: readonly (readonly [number, number])[] = [[212, 180], [213, 235], [221, 345], [213, 370], [203, 420], [183, 490], [154, 574], [130, 640]];
export function holeAt(y: number): number {
  for (let i = 1; i < HOLE.length; i++) if (y <= HOLE[i][1]) {
    const a = HOLE[i - 1], b = HOLE[i];
    return a[0] + (b[0] - a[0]) * Math.max(0, (y - a[1]) / (b[1] - a[1]));
  }
  return -1;
}

export function shapeOf(mask: Pixels, cut: Cut, sleeves: boolean): Shape {
  const w = mask.width, h = mask.height, d = mask.data;
  let x0 = w, y0 = h, x1 = 0, y1 = 0;
  for (let y = 0, i = 3; y < h; y++) for (let x = 0; x < w; x++, i += 4)
    if (d[i] > 20) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < x0) { x0 = y0 = 0; x1 = y1 = 1; }
  const bw = x1 - x0 + 1, n = bw * (y1 - y0 + 1);
  const light = new Uint8Array(n), cover = new Uint8Array(n);
  for (let y = y0, i = 0; y <= y1; y++) for (let x = x0; x <= x1; x++, i++) { light[i] = d[(y * w + x) * 4]; cover[i] = d[(y * w + x) * 4 + 3]; }
  const at = (x: number, y: number) => (y - y0) * bw + x - x0;
  const u = new Int16Array(n), line = new Int16Array(n), v = new Int16Array(n), hem = new Int16Array(n).fill(FAR * FINE);
  const inSleeve = (x: number, y: number) => sleeves && y < 640 && (x < holeAt(y) || x > 2 * MIDDLE - holeAt(y));

  // Width of the body part of the garment, row by row.
  const left = new Float32Array(h), right = new Float32Array(h), ok = new Uint8Array(h);
  for (let y = y0; y <= y1; y++) {
    let a = -1, b = -1;
    for (let x = x0; x <= x1; x++) if (cover[at(x, y)] > 128 && !inSleeve(x, y)) { if (a < 0) a = x; b = x; }
    if (b - a > 20) { left[y] = a; right[y] = b; ok[y] = 1; }
  }
  // Near the lower rim the rows get short, because the hem is round. The cloth does not: go on straight there.
  if (cut !== 'small' && cut !== 'legs') {
    let last = y1; while (last > y0 && !ok[last]) last--;
    const widest = (from: number, to: number) => { let a = 0; for (let y = Math.max(y0, from); y <= to; y++) if (ok[y]) a = Math.max(a, right[y] - left[y]); return a; };
    const big = widest(last - 90, last);
    let turn = last; while (turn > y0 && (!ok[turn] || right[turn] - left[turn] < big - 3)) turn--;
    const above = Math.max(y0, turn - 40);
    if (ok[above] && turn > above) for (let y = turn + 1; y <= y1; y++) {
      left[y] = left[turn] + (left[turn] - left[above]) / (turn - above) * (y - turn);
      right[y] = right[turn] + (right[turn] - right[above]) / (turn - above) * (y - turn); ok[y] = 1;
    }
  }
  const L = smooth(left, ok, 14), R = smooth(right, ok, 14);
  let least = 1e9, most = 0;
  for (let y = y0; y <= y1; y++) if (ok[y]) { const half = (R[y] - L[y]) / 2; if (half < least) least = half; if (half > most) most = half; }
  const usual = cut === 'skirt' || cut === 'dress' ? Math.sqrt(least * most) : (least + most) / 2;

  // The hem: lowest cloth of each column, sleeves left out.
  const edge = new Int16Array(w).fill(-1), low = new Float32Array(w), has = new Uint8Array(w);
  if (cut !== 'small') for (let x = x0; x <= x1; x++) for (let y = y1; y > y0; y--) {
    if (inSleeve(x, y)) continue;
    if (cover[at(x, y)] > 128) { low[x] = y; has[x] = 1; break; }
  }
  // Only what hangs near the lowest part counts as hem: not the underside of a shoulder.
  let deep = 0; for (let x = x0; x <= x1; x++) if (has[x] && low[x] > deep) deep = low[x];
  const reach = cut === 'cape' ? 420 : cut === 'skirt' || cut === 'dress' ? 110 : 60;
  for (let x = x0; x <= x1; x++) if (has[x] && low[x] < deep - reach) has[x] = 0;
  const bow = smooth(low, has, 22), rim = smooth(low, has, 5);
  let bottom = 0, count = 0;
  for (let x = MIDDLE - 40; x < MIDDLE + 40; x++) if (has[x]) { bottom += bow[x]; count++; }
  bottom = count ? bottom / count : deep;
  for (let x = x0; x <= x1; x++) if (has[x]) edge[x] = Math.round(low[x]);

  const flows = cut === 'skirt' || cut === 'dress' || cut === 'coat' || cut === 'cape';
  const start = cut === 'dress' ? Math.max(y0, 440) : cut === 'coat' ? 440 : y0;
  for (let y = y0; y <= y1; y++) {
    const arm = armAt(y), cos = 1 / Math.hypot(1, arm.slope), hole = sleeves ? holeAt(y) : -1;
    const half = Math.max(8, (R[y] - L[y]) / 2), centre = cut === 'legs' || cut === 'coat' ? MIDDLE : (L[y] + R[y]) / 2;
    const wide = half / usual, spread = cut === 'small' ? 1 : Math.pow(wide, 0.6), full = cut === 'small' ? 1 : cut === 'legs' ? 1 : wide;
    const sink = flows && y > start && bottom > start ? Math.min(1, (y - start) / (bottom - start)) : 0;
    for (let x = x0, i = at(x0, y); x <= x1; x++, i++) {
      if (!cover[i]) continue;
      // Folds push the pattern aside: the slope of the light tells which way the cloth turns.
      const fold = x < x0 + 9 || x > x1 - 9 || cover[i - 8] < 250 || cover[i + 8] < 250 ? 0 : clamp((light[i + 4] - light[i - 4]) * 0.07, -3, 3);
      const mirrored = x > MIDDLE;
      const px = mirrored ? 2 * MIDDLE - x : x;
      if (sleeves && y < 640 && px < hole) {
        const s = (px - arm.x) * cos;
        u[i] = line[i] = ((mirrored ? -s : s) + (mirrored ? 1000 : -1000) + fold) * FINE;
        v[i] = FINE * (y - 200) / cos + FINE * (px - arm.x) * arm.slope * cos;
        continue;
      }
      u[i] = ((x - centre) / spread + fold) * FINE;
      line[i] = ((x - centre) / full + fold) * FINE;
      v[i] = (y - (sink && has[x] ? (bow[x] - bottom) * sink : 0)) * FINE;
      if (has[x]) hem[i] = (rim[x] - y) * FINE;
    }
  }
  return { cut, light, cover, u, line, v, hem, edge, box: { x0, y0, x1, y1 } };
}

// ---- Stuffs and patterns ----------------------------------------------------------------------------------------

export type Stuff = 'cotton' | 'linen' | 'silk' | 'wool' | 'velvet' | 'denim';
export const STUFFS: readonly Stuff[] = ['cotton', 'linen', 'silk', 'wool', 'velvet', 'denim'];

/** A repeating picture: how much of the second and third dye lies at each place (0..255). */
export interface Tile { name: string; size: number; b: Uint8Array; c: Uint8Array }

export type Drawn = 'plain' | 'stripe' | 'pinstripe' | 'rows' | 'check' | 'tartan' | 'dots' | 'diamond' | 'herringbone';

/** Soft step: 0 below -1, 1 above 1; keeps the rims of the drawn patterns smooth. */
const soft = (d: number) => clamp(d * 0.5 + 0.5, 0, 1);
const mod = (a: number, b: number) => a - b * Math.floor(a / b);
/** Distance from the middle of a band that repeats every `p`. */
const band = (x: number, p: number) => Math.abs(mod(x, p) - p / 2);

/** How much of the dyes b and c lies at (u, v). Upright stripes use `l`, which runs with the full width. */
function drawn(kind: Drawn, u: number, l: number, v: number, out: Float32Array): void {
  let b = 0, c = 0;
  switch (kind) {
    case 'stripe': b = soft(7.5 - band(l, 30)); c = soft(1.3 - band(l + 15, 30)); break;
    case 'pinstripe': b = 0.8 * soft(1.1 - band(l, 15)); break;
    case 'rows': b = soft(6.5 - band(v, 28)); c = soft(1.3 - band(v + 14, 28)); break;
    case 'check': { const p = soft(7 - band(l, 28)), q = soft(7 - band(v, 28)); b = p * q + 0.5 * (p + q - 2 * p * q); break; }
    case 'tartan': {
      const p = soft(13 - band(l, 64)), q = soft(13 - band(v, 64));
      b = 0.5 * (p + q);
      c = Math.max(soft(1.4 - band(l + 32, 64)), soft(1.4 - band(v + 32, 64)), 0.6 * soft(1 - Math.abs(band(l, 64) - 7)), 0.6 * soft(1 - Math.abs(band(v, 64) - 7)));
      break;
    }
    case 'dots': {
      const row = Math.floor(v / 21), x = mod(u + (row & 1 ? 12 : 0), 24) - 12, y = mod(v, 21) - 10.5;
      b = soft(5 - Math.hypot(x, y)); break;
    }
    case 'diamond': {
      const p = band(l + v * 0.62, 34), q = band(l - v * 0.62, 34);
      b = soft((p - 8.5)) * soft((q - 8.5)) + soft(8.5 - p) * soft(8.5 - q);
      c = Math.max(soft(0.9 - Math.abs(band(l + v * 0.62 + 17, 34) - 0)), soft(0.9 - Math.abs(band(l - v * 0.62 + 17, 34) - 0))) * 0.8;
      break;
    }
    case 'herringbone': {
      const col = Math.floor(l / 13), x = mod(l, 13), slant = (col & 1 ? x : 13 - x) * 1.0;
      b = 0.75 * soft(1.7 - band(v + slant, 8)); break;
    }
  }
  out[0] = b; out[1] = c;
}

/** Same small noise for every place, so a cloth looks the same each time. */
function grain(x: number, y: number): number {
  let n = (x * 374761393 + y * 668265263) | 0;
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) & 255) / 255 - 0.5;
}

/** From the light of the mask to a colour: 256 steps for one dye on one stuff. */
function ramp(dye: Rgb, stuff: Stuff): Uint8ClampedArray {
  const out = new Uint8ClampedArray(256 * 3);
  const dark = (dye[0] * 0.3 + dye[1] * 0.59 + dye[2] * 0.11) / 255;
  for (let i = 0; i < 256; i++) {
    let s = i / 200; // 1 = evenly lit cloth
    let shine = 0;
    if (stuff === 'silk') { shine = clamp((s - 1.02) / 0.16, 0, 1); shine = shine * shine * 0.42; s = 1 + (s - 1) * 1.5; }
    else if (stuff === 'velvet') { const deep = 1 + (s - 1) * 1.7; shine = clamp((s - 1.06) / 0.2, 0, 1) * 0.16; s = deep * 0.86; }
    else if (stuff === 'wool') s = 1 + (s - 1) * 1.1;
    else if (stuff === 'linen') s = 1 + (s - 1) * 1.05;
    // Dark cloth shows its folds less by shade and more by light: lift the lit side a little.
    const lift = clamp(s - 0.97, 0, 0.3) * (0.5 - dark * 0.45);
    s = clamp(s, 0.12, 1.25);
    for (let k = 0; k < 3; k++) {
      const cool = k === 2 ? 0.86 : k === 1 ? 1.03 : 1.08; // shadows turn a little towards blue
      const shaded = s < 1 ? dye[k] * Math.pow(s, cool) : dye[k] + (255 - dye[k]) * (s - 1) * 0.55;
      out[i * 3 + k] = shaded + 255 * lift + (255 - shaded) * shine;
    }
  }
  return out;
}

export interface Cloth {
  stuff: Stuff;
  pattern: Drawn | Tile;
  /** Ground, main figure, small figure. */
  dyes: readonly [Rgb, Rgb, Rgb];
}
export type TrimKind = 'ribbon' | 'lines' | 'lace' | 'fringe' | 'stitch' | 'waves';
export interface Trim { kind: TrimKind; dye: Rgb; ground?: Rgb }

/** Lays cloth and trimming on a shape. `out` may be reused; it is cleared first. */
export function weave(shape: Shape, cloth: Cloth, trim: Trim | null, out: Pixels): Pixels {
  const w = out.width, h = out.height, o = out.data;
  o.fill(0);
  const { light, cover, box } = shape;
  const ra = ramp(cloth.dyes[0], cloth.stuff), rb = ramp(cloth.dyes[1], cloth.stuff), rc = ramp(cloth.dyes[2], cloth.stuff);
  const rt = trim ? ramp(trim.dye, trim.kind === 'ribbon' ? 'silk' : 'cotton') : ra;
  const tile = typeof cloth.pattern === 'object' ? cloth.pattern : null, kind = tile ? 'plain' : cloth.pattern as Drawn;
  const mix = new Float32Array(2), stuff = cloth.stuff;
  const size = tile ? tile.size : 1;
  for (let y = box.y0, i = 0; y <= box.y1; y++) for (let x = box.x0; x <= box.x1; x++, i++) {
    const a = cover[i];
    if (!a) continue;
    const u = shape.u[i] / FINE, l = shape.line[i] / FINE, v = shape.v[i] / FINE, d = shape.hem[i] / FINE;
    let s = light[i];
    // The feel of the stuff.
    if (stuff === 'linen') s += grain(Math.round(u / 1.5), y >> 3) * 9 + grain(x >> 3, Math.round(v / 1.5)) * 9;
    else if (stuff === 'wool') s += (grain(x, y) + grain(x >> 1, y >> 1)) * 11;
    else if (stuff === 'denim') s += (band(l + v, 4) - 1) * 9 + grain(x, y) * 8;
    else if (stuff === 'velvet') s += grain(x, y) * 5;
    let b = 0, c = 0;
    if (tile) {
      const tu = mod(u, size), tv = mod(v, size);
      const p = Math.floor(tu), q = Math.floor(tv), fx = tu - p, fy = tv - q, p1 = (p + 1) % size, q1 = (q + 1) % size;
      const k0 = q * size + p, k1 = q * size + p1, k2 = q1 * size + p, k3 = q1 * size + p1;
      const w0 = (1 - fx) * (1 - fy), w1 = fx * (1 - fy), w2 = (1 - fx) * fy, w3 = fx * fy;
      b = (tile.b[k0] * w0 + tile.b[k1] * w1 + tile.b[k2] * w2 + tile.b[k3] * w3) / 255;
      c = (tile.c[k0] * w0 + tile.c[k1] * w1 + tile.c[k2] * w2 + tile.c[k3] * w3) / 255;
    } else if (kind !== 'plain') { drawn(kind, u, l, v, mix); b = mix[0]; c = mix[1]; }
    let t = 0;
    if (trim && d < 60) t = trimAt(trim.kind, d, l);
    const k = (s < 0 ? 0 : s > 255 ? 255 : s | 0) * 3, j = (y * w + x) * 4;
    for (let e = 0; e < 3; e++) {
      let value = ra[k + e];
      if (b) value += (rb[k + e] - value) * b;
      if (c) value += (rc[k + e] - value) * c;
      if (t) value += (rt[k + e] - value) * t;
      o[j + e] = value;
    }
    o[j + 3] = a;
  }
  if (trim && (trim.kind === 'lace' || trim.kind === 'fringe')) hang(shape, trim, rt, o, w, h);
  return out;
}

/** Trimming that lies on the cloth, `d` pixels above the hem. */
function trimAt(kind: TrimKind, d: number, u: number): number {
  switch (kind) {
    case 'ribbon': return soft(8 - Math.abs(d - 24));
    case 'lines': return Math.max(soft(2.2 - Math.abs(d - 14)), soft(2.2 - Math.abs(d - 23)), soft(1.2 - Math.abs(d - 30)));
    case 'stitch': { // small flowers and dots between two thin lines
      const x = mod(u, 26) - 13, y = d - 24, r = Math.hypot(x, y), turn = Math.atan2(y, x);
      const flower = soft(6.2 + 2.2 * Math.cos(turn * 5) - r) * soft(r - 1.6);
      return Math.max(flower, soft(2 - Math.hypot(Math.abs(x) - 13, y)), soft(0.9 - Math.abs(d - 38)), soft(0.9 - Math.abs(d - 10)));
    }
    case 'waves': return Math.max(soft(2 - Math.abs(d - 22 - 4.5 * Math.sin(u * 0.32))), soft(1.8 - Math.abs(d - 10)));
    case 'lace': return soft(3 - Math.abs(d - 3));
    case 'fringe': return soft(3.2 - Math.abs(d - 4));
  }
}

/** Trimming that hangs below the hem. */
function hang(shape: Shape, trim: Trim, rt: Uint8ClampedArray, o: Uint8ClampedArray, w: number, h: number): void {
  const { edge, light, line, box } = shape;
  const long = trim.kind === 'lace' ? 21 : 24;
  for (let x = box.x0; x <= box.x1; x++) {
    const e = edge[x];
    if (e < 0) continue;
    const from = (Math.max(box.y0, e - 4) - box.y0) * (box.x1 - box.x0 + 1) + x - box.x0, u = line[from] / FINE, s = light[from];
    for (let k = -1; k < long && e + k < h; k++) {
      const d = k + 1;
      let a: number;
      if (trim.kind === 'lace') {
        const p = mod(u, 18) - 9, scallop = 13 + 7 * Math.sqrt(Math.max(0, 1 - (p / 9) * (p / 9)));
        a = soft(scallop - d);
        const hole = Math.max(soft(3.1 - Math.hypot(p, d - 11)), soft(1.5 - Math.hypot(Math.abs(p) - 6, d - 8)), soft(1.2 - Math.hypot(mod(u, 6) - 3, d - 3)));
        a *= 1 - 0.85 * hole;
      } else a = soft(1.35 - band(u + Math.sin(d * 0.35 + u) * 0.5, 4)) * soft(long - 3 + 3 * Math.sin(u * 1.7) - d);
      if (a <= 0) continue;
      const j = ((e + k) * w + x) * 4, step = clamp(s + 8 - d * 0.8, 0, 255) | 0, was = o[j + 3] / 255, all = a + was * (1 - a);
      for (let c = 0; c < 3; c++) o[j + c] = (rt[step * 3 + c] * a + o[j + c] * was * (1 - a)) / all;
      o[j + 3] = all * 255;
    }
  }
}
