// Echo Lap, the ground of a track, painted point by point in tiles of about fifty metres: land with height lines, the road, islands, cobbles.
import { KEY, LAND } from './art';
import { half, inside, middle, type Track, ways } from './rules';

export const PX = 12, ACROSS = 760;
export const tiles = (t: Track): number => Math.round(t.long / 50);
const rgb = (c: string): [number, number, number] => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
const wave = (x: number, y: number, long: number, seed: number): number => { const k = Math.PI * 2 / long; return Math.sin(y * k * 4 + x / 130 + seed) * 0.5 + Math.sin(y * k * 9 - x / 85 + seed * 2.3) * 0.32 + Math.sin(y * k * 15 + x / 62 + seed * 5.1) * 0.2 + Math.sin(x / 210 + seed * 3) * 0.4; };
export function tile(t: Track, n: number, no: number): { pixels: { width: number; height: number; data: Uint8ClampedArray }; h: number } {
  const long = t.long / tiles(t), H = Math.ceil(long * PX) + 2, W = ACROSS, data = new Uint8ClampedArray(W * H * 4), [land, high, edge, road] = LAND[t.land].map(rgb), step: [number, number, number][] = [0, 1, 2, 3, 4].map((i) => [0, 1, 2].map((c) => land[c] + (high[c] - land[c]) * (i / 2 - 0.4)) as [number, number, number]);
  const cobble = rgb(t.land === 1 ? '#c9a184' : '#d9b48c'), joint = rgb(t.land === 1 ? '#a87e62' : '#b88f66'), white = [255, 255, 255], keys = KEY.map(rgb), G = 8, gw = W / G + 2, a = new Float32Array(gw), b = new Float32Array(gw);
  for (let j = 0; j < H; j++) {
    // Rows go down, the lap goes up.
    const y = n * long * PX + (H - 1 - j), s = ((y / PX) % t.long + t.long) % t.long, m = middle(t, s), w = half(t, s), w2 = half(t, (s + 0.9) % t.long), m2 = middle(t, (s + 0.9) % t.long), all = ways(t, s), split = t.splits?.find((q) => inside(s, q.at, q.len)), fork = t.forks?.find(([p, l]) => inside(s, p, l)), cave = t.tunnels?.some(([p, l]) => inside(s, p, l));
    if (j % G === 0 || !j) { for (let i = 0; i < gw; i++) { a[i] = wave(i * G - W / 2, y, t.long * PX, no); b[i] = wave(i * G - W / 2, y - G, t.long * PX, no); } }
    const fy = (j % G) / G, tip = split ? Math.min(1, (s - split.at) / 7, (split.at + split.len - s) / 7) : fork ? Math.min(1, (s - fork[0]) / 7, (fork[0] + fork[1] - s) / 7) : 0, isle = Math.sqrt(Math.max(0, tip)), dash = (s % 8) < 4, rough = split && split.kind !== 'mill' ? split.side : split ? split.side : 0;
    const link = t.splits?.filter((q) => { const p = t.plates?.find((o) => o.key === q.key); return p && s > p.at + 8 && s < q.at - 4; }) ?? [];
    for (let i = 0; i < W; i++) {
      const x = i - W / 2, o = x - m, d = Math.abs(o) - w, k = (j * W + i) * 4, gi = i / G | 0, fx = i / G - gi, h0 = (a[gi] * (1 - fx) + a[gi + 1] * fx) * (1 - fy) + (b[gi] * (1 - fx) + b[gi + 1] * fx) * fy;
      let r: number, g: number, l: number;
      const lev = (h0 + 1.5) * 2.3, f = lev - Math.floor(lev), c = step[Math.max(0, Math.min(4, Math.floor(lev) % 5))], ring = Math.max(0, 1 - Math.min(f, 1 - f) * 26); r = c[0]; g = c[1]; l = c[2];
      const lift = ring * 0.32; r += (edge[0] - r) * lift; g += (edge[1] - g) * lift; l += (edge[2] - l) * lift;
      // The road lies a little above the land.
      const sh = Math.abs(x - 11 - m2) - w2 - 12; if (sh < 0 && d > 0) { r *= 0.74; g *= 0.74; l *= 0.78; }
      const e = Math.max(0, Math.min(1, 12.5 - d)); r += (edge[0] - r) * e; g += (edge[1] - g) * e; l += (edge[2] - l) * e;
      let q = Math.max(0, Math.min(1, 0.5 - d));
      if (all && q > 0) { let i0 = 1e9; if (split) i0 = Math.abs(o) - 34 * isle; else i0 = Math.min(Math.abs(o - 64), Math.abs(o + 64)) - 19 * isle; q *= Math.max(0, Math.min(1, i0)); }
      if (q > 0) {
        let u = road[0], v = road[1], z = road[2];
        if (split && rough && Math.sign(o) !== rough) { const row = Math.floor(y / 15), cx = ((x + (row % 2) * 13) % 26 + 26) % 26, cy = y % 15, on = cx < 2.4 || cy < 2.4; const p = on ? joint : cobble; u = p[0]; v = p[1]; z = p[2]; }
        else if (t.salt) { const p = Math.sin(x / 17 + Math.sin(y / 31) * 2) * Math.sin(y / 19 + Math.cos(x / 27) * 2); if (Math.abs(p) < 0.035) { u -= 34; v -= 26; z -= 20; } }
        else if (!all && dash && Math.abs(o) < 4.5) { u += (white[0] - u) * 0.95; v += (white[1] - v) * 0.95; z += (white[2] - z) * 0.95; u -= 40; v -= 44; z -= 52; }
        if (d > -14 && d < -9) { u = u * 0.86; v = v * 0.85; z = z * 0.84; }
        if (cave) { u *= 0.5; v *= 0.52; z *= 0.66; if (Math.abs(o) < 3 && (s % 14) < 2) { u = 255; v = 226; z = 122; } }
        r += (u - r) * q; g += (v - g) * q; l += (z - l) * q;
      }
      if (cave && d > 0 && d < 90) { r = r * 0.45 + 95 * 0.55; g = g * 0.45 + 106 * 0.55; l = l * 0.45 + 134 * 0.55; }
      for (const p of link) { const px = o - p.side * (w + 30), py = (s % 5 - 2.5) * PX, rr = Math.hypot(px, py); if (rr < 11) { const co = keys[Math.min(3, p.key)], ins = rr < 7.5; r = ins ? co[0] : 255; g = ins ? co[1] : 255; l = ins ? co[2] : 255; } }
      data[k] = r; data[k + 1] = g; data[k + 2] = l; data[k + 3] = 255;
    }
  }
  return { pixels: { width: W, height: H, data: data }, h: H };
}
