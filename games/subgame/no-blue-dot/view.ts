// What the runner sees: a painted panorama of the hill, made row by row from the heights and flat cut-outs standing
// in it, near ones before far ones. No three-dimensional models. Everything goes into one block of pixels, so a
// ridge hides what is behind it, fog and the head lamp fall on all of it alike.
import { hash, heightAt, groundAt, treeAt, dist, CELL, G, type Edge, type P, type Thing, type World } from './world';
import { noise, soft } from './brush';

type C = [number, number, number];
/** A cut-out: pixels, how tall it is in metres, and smaller copies for far away. */
export interface Cut { tall: number; mips: { w: number; h: number; d: Uint8ClampedArray }[] }
export function cutout(p: { width: number; height: number; data: Uint8ClampedArray }, tall: number): Cut {
  const mips = [{ w: p.width, h: p.height, d: p.data }];
  while (mips[mips.length - 1].h > 12 && mips[mips.length - 1].w > 3) {
    const a = mips[mips.length - 1], w = Math.max(1, a.w >> 1), h = Math.max(1, a.h >> 1), d = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let r = 0, g = 0, b = 0, s = 0; for (let q = 0; q < 4; q++) { const i = ((y * 2 + (q >> 1)) * a.w + x * 2 + (q & 1)) * 4, t = a.d[i + 3]; r += a.d[i] * t; g += a.d[i + 1] * t; b += a.d[i + 2] * t; s += t; } const o = (y * w + x) * 4; if (s) { d[o] = r / s; d[o + 1] = g / s; d[o + 2] = b / s; d[o + 3] = Math.min(255, s / 3.6); } }
    mips.push({ w, h, d });
  }
  return { tall, mips };
}

interface Air { top: C; low: C; haze: C; sun: C; shade: C; lit: C; peaks: C[]; clouds: number; hazeFrom: number; dim: number }
/** Light of the hour: sky, haze, how sun and shadow colour the ground. */
const AIR: Record<string, Air> = {
  dawn: { top: [126, 168, 214], low: [255, 214, 178], haze: [246, 214, 196], sun: [1.12, 0.98, 0.86], shade: [0.62, 0.62, 0.86], lit: [30, 14, 0], peaks: [[208, 176, 196], [170, 156, 190]], clouds: 0.4, hazeFrom: 60, dim: 1 },
  morning: { top: [74, 146, 210], low: [206, 232, 240], haze: [200, 226, 234], sun: [1.08, 1.06, 0.92], shade: [0.6, 0.7, 0.94], lit: [18, 16, 0], peaks: [[172, 200, 222], [132, 170, 200]], clouds: 0.5, hazeFrom: 80, dim: 1 },
  noon: { top: [48, 126, 200], low: [186, 222, 238], haze: [190, 220, 234], sun: [1.1, 1.08, 0.94], shade: [0.62, 0.72, 0.98], lit: [16, 16, 4], peaks: [[158, 192, 220], [112, 156, 194]], clouds: 0.62, hazeFrom: 80, dim: 1 },
  gold: { top: [92, 134, 186], low: [255, 222, 160], haze: [250, 218, 170], sun: [1.18, 1.02, 0.78], shade: [0.56, 0.56, 0.84], lit: [36, 20, 0], peaks: [[214, 184, 176], [168, 146, 168]], clouds: 0.5, hazeFrom: 80, dim: 1 },
  fog: { top: [206, 214, 214], low: [220, 226, 222], haze: [218, 224, 221], sun: [0.98, 1, 0.98], shade: [0.8, 0.86, 0.92], lit: [6, 8, 6], peaks: [], clouds: 0, hazeFrom: 2, dim: 1 },
  grey: { top: [138, 158, 176], low: [214, 220, 216], haze: [206, 214, 214], sun: [1.02, 1.02, 0.96], shade: [0.66, 0.72, 0.88], lit: [10, 10, 6], peaks: [[176, 188, 198], [142, 158, 176]], clouds: 0.9, hazeFrom: 60, dim: 1 },
  rain: { top: [120, 142, 156], low: [196, 208, 204], haze: [188, 202, 200], sun: [0.96, 1, 0.96], shade: [0.66, 0.74, 0.86], lit: [4, 8, 6], peaks: [[160, 178, 184]], clouds: 1, hazeFrom: 30, dim: 1 },
  dusk: { top: [70, 78, 138], low: [246, 172, 140], haze: [206, 160, 162], sun: [1.06, 0.88, 0.84], shade: [0.5, 0.5, 0.8], lit: [24, 6, 4], peaks: [[142, 120, 162], [104, 92, 142]], clouds: 0.5, hazeFrom: 60, dim: 0.9 },
  night: { top: [10, 14, 34], low: [26, 34, 62], haze: [12, 16, 34], sun: [1.06, 1, 0.86], shade: [0.6, 0.66, 0.86], lit: [10, 8, 0], peaks: [[20, 26, 50], [15, 20, 40]], clouds: 0, hazeFrom: 200, dim: 0.13 },
};
/** Colours of the ground, in the order of G; two tones that mix in patches. */
const EARTH: [C, C][] = [[[164, 196, 92], [198, 212, 110]], [[142, 160, 92], [172, 172, 104]], [[84, 128, 84], [104, 144, 86]], [[214, 186, 142], [228, 204, 162]], [[196, 164, 116], [212, 184, 134]], [[116, 150, 128], [150, 172, 116]], [[88, 158, 190], [126, 188, 206]], [[150, 142, 146], [182, 172, 166]], [[96, 168, 196], [142, 200, 214]], [[176, 142, 102], [196, 162, 118]], [[150, 122, 98], [172, 146, 116]]];
const LEAF: C[] = [[92, 142, 78], [122, 162, 80], [70, 122, 88]];

export interface Eye { x: number; y: number; a: number; /** Up is positive, in screen heights. */ pitch: number }
export interface Stand { cut: Cut; x: number; y: number; /** Metres above the ground. */ up?: number; size?: number; flip?: boolean; /** Seen only this near. */ near?: number; glow?: boolean; sway?: number }

export class View {
  readonly air: Air; private col: Uint8Array; private leaf: Uint8Array; private crown: Float32Array; private tile = new Float32Array(128 * 128); private ridge: Float32Array[] = [];
  private z = new Float32Array(0); private out: Uint8Array = new Uint8Array(0); private w = 0; private h = 0; readonly far: number; readonly night: boolean; private fogAt = new Float32Array(600);
  constructor(readonly world: World, readonly cuts: Record<string, Cut>) {
    const c = world.c, W = world.w, H = world.h, air = this.air = AIR[c.hour]; this.far = c.far; this.night = c.hour === 'night'; this.col = new Uint8Array(W * H * 3); this.leaf = new Uint8Array(W * H * 3); this.crown = new Float32Array(world.hw * world.hh);
    const fog = c.hour === 'fog'; for (let i = 0; i < 600; i++) { const z = i / 2; this.fogAt[i] = this.night ? 0 : fog ? 1 - Math.exp(-((z / 13) ** 2.1)) : 0.9 * (1 - Math.exp(-(Math.max(0, z - air.hazeFrom * 0.3) / (air.hazeFrom * 2.3)))); }
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const x = world.x0 + i + 0.5, y = world.y0 + j + 0.5, g = world.ground[j * W + i], [a, b] = EARTH[g], n = soft(i / 9, j / 9), t = Math.max(0, Math.min(1, (n - 0.3) * 2.2 + (hash(i, j, 4) - 0.5) * 0.3)), sx = heightAt(world, x + 2, y) - heightAt(world, x - 2, y), sy = heightAt(world, x, y + 2) - heightAt(world, x, y - 2);
      // Sun from the north-west, the way hills are shaded on painted panoramas: warm where it falls, blue where it does not.
      const l = Math.max(0, Math.min(1, 0.62 + sx * 0.5 - sy * 0.5 + (n - 0.5) * 0.3)), steep = Math.hypot(sx, sy) / 4, rock = g < 3 ? Math.max(0, Math.min(1, (steep - 0.55) * 4)) : 0, lf = LEAF[c.id === 'birch' ? 1 : (hash(i >> 1, j >> 1, 5) * 3) | 0];
      for (let q = 0; q < 3; q++) { const base = (a[q] + (b[q] - a[q]) * t) * (1 - rock) + EARTH[7][t > 0.5 ? 1 : 0][q] * rock, k = air.shade[q] + (air.sun[q] - air.shade[q]) * l; this.col[(j * W + i) * 3 + q] = Math.min(255, base * k + air.lit[q] * l * 0.7); const v = 0.7 + hash(i >> 1, j >> 1, 6) * 0.42; this.leaf[(j * W + i) * 3 + q] = Math.min(255, lf[q] * v * k + air.lit[q] * l * 0.6); }
    }
    for (let j = 0; j < world.hh; j++) for (let i = 0; i < world.hw; i++) { const g = groundAt(world, world.x0 + i * 2, world.y0 + j * 2); this.crown[j * world.hw + i] = g === G.wood ? (c.id === 'orchard' ? (i % 4 < 2 ? 3.6 : 0) : 4 + 4.5 * hash(i, j, 8)) : g === G.thicket ? 3 + 3 * hash(i, j, 8) : 0; }
    for (let j = 0; j < 128; j++) for (let i = 0; i < 128; i++) { const u = (i / 128) * 16, v = (j / 128) * 16, w1 = i / 128, w2 = j / 128, f = (a: number, b: number): number => noise(a, b * 0.55); this.tile[j * 128 + i] = 0.84 + 0.34 * ((f(u, v) * (1 - w1) + f(u - 16, v) * w1) * (1 - w2) + (f(u, v - 16) * (1 - w1) + f(u - 16, v - 16) * w1) * w2) + (hash(i, j, 7) - 0.5) * 0.05; }
    air.peaks.forEach((_, n) => { const r = new Float32Array(2048), s = world.w * 0.37 + n * 41; for (let i = 0; i < 2048; i++) { const t = (i / 2048) * Math.PI * 2, u = Math.cos(t) * (2.2 + n * 1.6) + s, v = Math.sin(t) * (2.2 + n * 1.6) + s; r[i] = Math.max(0.01, (n ? 0.02 : 0.05) + (soft(u, v) - 0.36) * (n ? 0.16 : 0.3) + (noise(u * 4, v * 4) - 0.5) * 0.045 + (noise(u * 13, v * 13) - 0.5) * 0.013); } this.ridge.push(r); });
  }

  /** Paints the view into `out` (w by h cells, four bytes each). */
  render(out: Uint8Array, w: number, h: number, eye: Eye, stands: Stand[], time: number): void {
    const { world: W, air, col, leaf, crown, tile, fogAt, night } = this; if (this.z.length !== w * h) this.z = new Float32Array(w * h); this.out = out; this.w = w; this.h = h; const Z = this.z, f = (h * 16) / 9 / 2 / Math.tan((37.5 * Math.PI) / 180), hz = h * (0.47 + eye.pitch), ca = Math.cos(eye.a), sa = Math.sin(eye.a), ey = heightAt(W, eye.x, eye.y) + 1.7, far = this.far, HT = W.height, hw = W.hw, hh = W.hh, gw = W.w, gh = W.h, hr = air.haze[0], hg = air.haze[1], hb = air.haze[2], lamp = 1 / (h * h * 0.75), dim = air.dim;
    for (let cx = 0; cx < w; cx++) {
      const t = (cx + 0.5 - w / 2) / f, dx = ca + sa * t, dy = sa - ca * t; let top = h, z = 0.7, z0 = 0.5, seen = true;
      while (z < far && top > 0) {
        const u = (eye.x + dx * z - W.x0) / 2, v = (eye.y + dy * z - W.y0) / 2; if (u < 0 || v < 0 || u >= hw - 1 || v >= hh - 1) break;
        const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * hw + i; let e = (HT[k] * (1 - a) + HT[k + 1] * a) * (1 - b) + (HT[k + hw] * (1 - a) + HT[k + hw + 1] * a) * b; const wood = z > 56 ? (crown[k] * (1 - a) + crown[k + 1] * a) * (1 - b) + (crown[k + hw] * (1 - a) + crown[k + hw + 1] * a) * b : 0; if (wood) e += wood * Math.min(1, (z - 56) / 22);
        let y = Math.ceil(hz - ((e - ey) * f) / z); if (y < 0) y = 0;
        if (y < top) {
          const i0 = 1 / (seen ? z0 : z), i1 = 1 / z, n = top - y;
          for (let r = top - 1, q = 0; r >= y; r--, q++) {
            const d = 1 / (i0 + ((i1 - i0) * (q + 0.5)) / n), px = eye.x + dx * d - W.x0, py = eye.y + dy * d - W.y0, o = (r * w + cx) * 4; let gi = px | 0, gj = py | 0; if (gi < 0) gi = 0; else if (gi >= gw) gi = gw - 1; if (gj < 0) gj = 0; else if (gj >= gh) gj = gh - 1;
            // Under your feet a metre is wide: the patches run into each other a little.
            if (d < 14) { const s = tile[((((py * 21) & 127) << 7) + ((px * 21) & 127)) | 0]; gi = Math.min(gw - 1, Math.max(0, (px + (s - 1) * 4.5) | 0)); gj = Math.min(gh - 1, Math.max(0, (py + (s - 1.02) * 4.5) | 0)); }
            const c = (gj * gw + gi) * 3, src = wood > 0.4 ? leaf : col, m = wood > 0.4 ? 0.35 + 0.75 * tile[(((((hz - r) * d) / f + 90) * 17 & 127) << 7) + ((px + py * 1.3) * 11 & 127)] : d < 60 ? 1 + (tile[(((py * 9) & 127) << 7) + ((px * 9) & 127)] * tile[(((py * 1.7) & 127) << 7) + ((px * 1.7) & 127)] - 1) * (1 - d / 60) * 1.25 : 1; let R = src[c] * m, Gr = src[c + 1] * m, B = src[c + 2] * m;
            if (night) { const l = dim + (1 - dim) * Math.max(0, 1 - (d / 15) ** 2) * Math.max(0, 1 - ((cx - w / 2) ** 2 + (r - h * 0.52) ** 2) * lamp) * 1.15; R *= l; Gr *= l; B = B * l + (1 - l) * 9; } else { const g = fogAt[(d * 2) | 0]; R += (hr - R) * g; Gr += (hg - Gr) * g; B += (hb - B) * g; }
            out[o] = R > 255 ? 255 : R; out[o + 1] = Gr > 255 ? 255 : Gr; out[o + 2] = B > 255 ? 255 : B; out[o + 3] = 255; Z[r * w + cx] = d;
          }
          top = y; seen = true;
        } else seen = false;
        z0 = z; z += z < 10 ? 0.34 : z * 0.034;
      }
      this.sky(cx, top, t, hz, f, eye.a, time);
    }
    this.lines(eye, f, hz, ey); this.stand(eye, stands, f, hz, ey, time);
  }

  private sky(cx: number, top: number, t: number, hz: number, f: number, a: number, time: number): void {
    const { out, w, h, air, night } = this, ang = a - Math.atan(t), pos = (((ang / (Math.PI * 2)) % 1) + 1) % 1, n = pos * 2048, i = n | 0, u = n - i, tall = this.ridge.map((r) => (r[i & 2047] * (1 - u) + r[(i + 1) & 2047] * u) * f), cu = Math.cos(ang) * 5, cv = Math.sin(ang) * 5;
    for (let r = 0; r < top; r++) {
      const up = (hz - r) / h, k = Math.max(0, Math.min(1, up * 1.7)), o = (r * w + cx) * 4; let R = air.low[0] + (air.top[0] - air.low[0]) * k, g = air.low[1] + (air.top[1] - air.low[1]) * k, b = air.low[2] + (air.top[2] - air.low[2]) * k;
      if (air.clouds && up > 0.03) { const s = 1 / (up + 0.16), c = Math.max(0, Math.min(1, (soft(cu * 0.8 * s * 0.5 + time * 0.01, cv * 0.8 * s * 0.5) - 0.78 + air.clouds * 0.36) * 4)) * Math.min(1, (up - 0.03) * 8); R += (255 - R) * c * 0.7; g += (252 - g) * c * 0.7; b += (246 - b) * c * 0.7; }
      if (night && up > 0.02) { const s = hash((pos * 1500) | 0, ((up * 420) | 0) + 9, 3); if (s > 0.998) { const v = 90 + (s - 0.998) * 60000; R += v; g += v; b += v * 0.9; } }
      for (let q = 0; q < tall.length; q++) { const e = hz - r; if (e < tall[q]) { const p = air.peaks[q], snow = q === 0 && !night && tall[q] - e < tall[q] * 0.34 * noise(n / 9, r / 3) ? 0.7 : 0, m = Math.max(0, Math.min(1, e / tall[q])) * 0.6 + 0.4; R = p[0] * m + air.haze[0] * (1 - m); g = p[1] * m + air.haze[1] * (1 - m); b = p[2] * m + air.haze[2] * (1 - m); R += (255 - R) * snow; g += (252 - g) * snow; b += (250 - b) * snow; } }
      out[o] = R > 255 ? 255 : R; out[o + 1] = g > 255 ? 255 : g; out[o + 2] = b > 255 ? 255 : b; out[o + 3] = 255; this.z[r * w + cx] = 1e6;
    }
  }

  /** Fences and walls: upright bands along their line. */
  private lines(eye: Eye, f: number, hz: number, ey: number): void {
    const reach = this.night ? 16 : this.world.c.hour === 'fog' ? 26 : 95;
    for (const e of this.world.edges) {
      if (!e.real) continue; const cut = e.kind === 'fence' ? this.cuts.fence : e.kind === 'wall' ? this.cuts.wall : null; if (!cut) continue; let u = 0;
      for (let i = 1; i < e.pts.length; i++) { const a = e.pts[i - 1], b = e.pts[i], l = dist(a, b); if (Math.min(dist(a, [eye.x, eye.y]), dist(b, [eye.x, eye.y])) < reach) this.band(eye, a, b, u, l, cut, f, hz, ey); u += l; }
    }
  }
  private band(eye: Eye, a: P, b: P, u0: number, len: number, cut: Cut, f: number, hz: number, ey: number): void {
    const ca = Math.cos(eye.a), sa = Math.sin(eye.a), { w, h, out, z: Z } = this, at = (p: P): [number, number] => { const x = p[0] - eye.x, y = p[1] - eye.y; return [x * ca + y * sa, x * sa - y * ca]; }; let [za, xa] = at(a), [zb, xb] = at(b), ua = u0, ub = u0 + len, ha = heightAt(this.world, a[0], a[1]), hb = heightAt(this.world, b[0], b[1]); const N = 0.45; if (za < N && zb < N) return;
    if (za < N) { const t = (N - za) / (zb - za); za = N; xa += (xb - xa) * t; ua += (ub - ua) * t; ha += (hb - ha) * t; } else if (zb < N) { const t = (N - zb) / (za - zb); zb = N; xb += (xa - xb) * t; ub += (ua - ub) * t; hb += (ha - hb) * t; }
    let sa1 = w / 2 + (xa / za) * f, sb1 = w / 2 + (xb / zb) * f, ia = 1 / za, ib = 1 / zb; if (sa1 > sb1) { [sa1, sb1, ia, ib, ua, ub, ha, hb] = [sb1, sa1, ib, ia, ub, ua, hb, ha]; } const span = sb1 - sa1; if (span < 0.01) return; const m0 = cut.mips[0], wide = (cut.tall * m0.w) / m0.h;
    for (let cx = Math.max(0, Math.ceil(sa1 - 0.5)); cx <= Math.min(w - 1, Math.floor(sb1 - 0.5)); cx++) {
      const t = (cx + 0.5 - sa1) / span, iz = ia + (ib - ia) * t, z = 1 / iz, u = (ua * ia * (1 - t) + ub * ib * t) * z, g = (ha * ia * (1 - t) + hb * ib * t) * z, y1 = hz - (g - 0.12 - ey) * f * iz, y0 = hz - (g + cut.tall - ey) * f * iz, tall = y1 - y0; if (tall < 1) continue; let m = 0; while (m < cut.mips.length - 1 && cut.mips[m].h > tall * 1.3) m++; const q = cut.mips[m], ux = Math.floor((((u / wide) % 1) + 1) % 1 * q.w);
      for (let r = Math.max(0, Math.ceil(y0)); r < Math.min(h, y1); r++) { if (Z[r * w + cx] < z - 0.25) continue; const s = (Math.min(q.h - 1, ((r - y0) / tall) * q.h | 0) * q.w + ux) * 4, al = q.d[s + 3]; if (al < 24) continue; this.blend((r * w + cx) * 4, q.d[s], q.d[s + 1], q.d[s + 2], al / 255, z, cx, r); if (al > 128) Z[r * w + cx] = z; }
    } void out;
  }
  private blend(o: number, R: number, g: number, b: number, a: number, z: number, cx: number, r: number, glow = false): void {
    const { out, air, w, h } = this; if (this.night) { const l = glow ? 1 : air.dim + (1 - air.dim) * Math.max(0, 1 - (z / 15) ** 2) * Math.max(0, 1 - ((cx - w / 2) ** 2 + (r - h * 0.52) ** 2) / (h * h * 0.75)) * 1.15; R *= l; g *= l; b = b * l + (1 - l) * 9; } else { const f = this.fogAt[Math.min(599, (z * 2) | 0)] * (glow ? 0.35 : 1); R = R * air.sun[0] * 0.96; b = b * air.sun[2] + 6; R += (air.haze[0] - R) * f; g += (air.haze[1] - g) * f; b += (air.haze[2] - b) * f; }
    out[o] += (Math.min(255, R) - out[o]) * a; out[o + 1] += (Math.min(255, g) - out[o + 1]) * a; out[o + 2] += (Math.min(255, b) - out[o + 2]) * a;
  }

  /** Trees, stones, people, flags: flat cut-outs, the far ones first. */
  private stand(eye: Eye, stands: Stand[], f: number, hz: number, ey: number, time: number): void {
    const W = this.world, ca = Math.cos(eye.a), sa = Math.sin(eye.a), { w, h, z: Z, cuts } = this, side = w / 2 / f + 0.05, fog = W.c.hour === 'fog', trees = this.night ? 15 : fog ? 30 : 76, list: { z: number; x: number; s: Stand; a: number }[] = [];
    const add = (s: Stand, limit: number, soften = 4): void => { const x = s.x - eye.x, y = s.y - eye.y, z = x * ca + y * sa; if (z < 0.5 || z > limit) return; const q = x * sa - y * ca, wide = ((s.cut.tall * (s.size ?? 1)) * s.cut.mips[0].w) / s.cut.mips[0].h / 2; if (Math.abs(q) - wide > z * side) return; list.push({ z, x: q, s, a: Math.min(1, (limit - z) / soften, (z - 0.8) * (s.cut.tall > 1.4 ? 0.75 : 1.5)) }); };
    const r = Math.ceil(trees / CELL), ei = Math.floor(eye.x / CELL), ej = Math.floor(eye.y / CELL);
    for (let j = ej - r; j <= ej + r; j++) for (let i = ei - r; i <= ei + r; i++) { const x = (i + 0.5) * CELL - eye.x, y = (j + 0.5) * CELL - eye.y, z = x * ca + y * sa; if (z < -3 || z > trees || Math.abs(x * sa - y * ca) > z * side + 7) continue; const t = treeAt(W, i, j); if (t) add({ cut: cuts[`tree.${t.kind}`], x: t.x, y: t.y, size: t.size, flip: hash(i, j, 9) > 0.5 }, trees, 16); }
    // Tufts close by: they pass, so one feels the ground move; on a slope they lean the way the hill pulls.
    for (let j = Math.floor(eye.y / 1.7) - 7; j <= Math.floor(eye.y / 1.7) + 7; j++) for (let i = Math.floor(eye.x / 1.7) - 7; i <= Math.floor(eye.x / 1.7) + 7; i++) { if (hash(i, j, 11) > 0.42) continue; const x = (i + hash(i, j, 12)) * 1.7, y = (j + hash(i, j, 13)) * 1.7, g = groundAt(W, x, y); if (g > 2 && g !== G.marsh) continue; add({ cut: cuts[g === G.marsh ? 'tuft.2' : g === G.grass ? 'tuft.0' : 'tuft.1'], x, y, size: 0.7 + hash(i, j, 14) * 0.7, sway: (heightAt(W, x + sa * 2, y - ca * 2) - heightAt(W, x - sa * 2, y + ca * 2)) * -0.5 }, 11, 5); }
    for (const e of W.edges) if (e.kind === 'row') { let run = 0; for (let i = 1; i < e.pts.length; i++) { run += dist(e.pts[i], e.pts[i - 1]); if (run > 7.5) { run = 0; const p = e.pts[i]; add({ cut: cuts[W.c.id === 'orchard' ? 'tree.7' : 'tree.12'], x: p[0], y: p[1], size: 1 }, fog || this.night ? trees : 130, 16); } } }
    for (const s of stands) add(s, s.near ?? (this.night ? 16 : fog ? 30 : 190), s.near ? 3 : 14);
    list.sort((a, b) => b.z - a.z); void time;
    for (const { z, x, s, a: fade } of list) {
      const tall = (s.cut.tall * (s.size ?? 1) * f) / z; if (tall < 1.4) continue; const base = heightAt(W, s.x, s.y) + (s.up ?? 0), y1 = hz - ((base - 0.05 - ey) * f) / z, y0 = y1 - tall, m0 = s.cut.mips[0], wide = (tall * m0.w) / m0.h, x0 = w / 2 + (x / z) * f - wide / 2; let m = 0; while (m < s.cut.mips.length - 1 && s.cut.mips[m].h > tall * 1.35) m++; const q = s.cut.mips[m], d = q.d, zt = z - 0.35 - z * 0.012, lean = s.sway ? s.sway * tall : 0, smooth = tall > q.h * 1.2;
      const c0 = Math.max(0, Math.ceil(x0 - Math.abs(lean) - 0.5)), c1 = Math.min(w - 1, Math.floor(x0 + wide + Math.abs(lean) - 0.5));
      for (let r = Math.max(0, Math.ceil(y0 - 0.5)); r <= Math.min(h - 1, y1 - 0.5); r++) {
        const v = ((r + 0.5 - y0) / tall) * q.h, off = lean * (1 - (r - y0) / tall), vy = Math.min(q.h - 1, v | 0);
        for (let cx = c0; cx <= c1; cx++) {
          let u = ((cx + 0.5 - x0 - off) / wide) * q.w; if (u < 0 || u >= q.w) continue; if (Z[r * w + cx] < zt) continue; if (s.flip) u = q.w - 0.001 - u; const o = (r * w + cx) * 4;
          if (smooth) { const uu = Math.max(0, Math.min(q.w - 1.001, u - 0.5)), vv = Math.max(0, Math.min(q.h - 1.001, v - 0.5)), i = uu | 0, j = vv | 0, p = uu - i, t = vv - j, k = (j * q.w + i) * 4, k2 = k + q.w * 4, wa = (1 - p) * (1 - t) * d[k + 3], wb = p * (1 - t) * d[k + 7], wc = (1 - p) * t * d[k2 + 3], we = p * t * d[k2 + 7], al = wa + wb + wc + we; if (al < 8) continue; this.blend(o, (d[k] * wa + d[k + 4] * wb + d[k2] * wc + d[k2 + 4] * we) / al, (d[k + 1] * wa + d[k + 5] * wb + d[k2 + 1] * wc + d[k2 + 5] * we) / al, (d[k + 2] * wa + d[k + 6] * wb + d[k2 + 2] * wc + d[k2 + 6] * we) / al, (al / 255) * fade, z, cx, r, s.glow); }
          else { const k = (vy * q.w + (u | 0)) * 4, al = d[k + 3]; if (al < 8) continue; this.blend(o, d[k], d[k + 1], d[k + 2], (al / 255) * fade, z, cx, r, s.glow); }
        }
      }
    }
  }
}
export type { Edge, Thing };
