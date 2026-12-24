// You Cut, I Choose, the cake as clay: modelled once for every shape, then parted along the cuts.
import { CREAM, clay, type Art } from './art';
import { blend, box, Brush, ell, move, tone, type Path } from './brush';
import { over, type Cake, type Cut, type Shape } from './rules';

export const SIZE = 650; const K = 1.2;
const outline = (s: Shape): Path => s === 'square' ? box(0, 0, 492, 492, 44) : s === 'roll' ? box(0, 0, 592, 392, 60) : s === 'ring' ? [ell(0, 0, 288)[0], [...ell(0, 0, 92)[0]].reverse()] : ell(0, 0, 274);
const whole = new Map<string, Float32Array>(); const N = Math.round(SIZE * K);
/** The cake without anything on it. */
function model(c: Cake): Float32Array {
  const key = `${c.shape}${c.slant ? c.to.toFixed(2) : ''}`, old = whole.get(key); if (old) return old;
  const b = new Brush(SIZE, SIZE, K), p = outline(c.shape), top = '#fde3ab'; b.fill(p, '#3a2350', { dx: 7, dy: -21, blur: 15, alpha: 0.38 }); b.fill(move(p, 3, -14), '#c98d4a'); b.fill(move(p, 1, -7), '#e5b064'); clay(b, p, top, 15, { shadow: false, marks: false });
  const co = Math.cos(c.to), si = Math.sin(c.to);
  b.within(p, () => {
    if (c.slant) { b.fill(p, (x, y) => { const u = (x * co + y * si) / 274, t = tone(u > 0 ? '#fff6d8' : '#b0703c'); return [t[0], t[1], t[2], Math.min(0.62, Math.abs(u) * 0.62)]; }); for (let i = -2; i < 3; i++) { const m = i * 88; b.line([[co * m - si * 330, si * m + co * 330], [co * m + si * 330, si * m - co * 330]], 3, '#a9682f', { alpha: 0.2 + (2 - i) * 0.05 }); } }
    b.grain(0.05, 48); b.grain(0.03, 13);
  });
  // Piped cream along the edge
  const dots: [number, number][] = [], r = c.shape === 'ring' ? 268 : 254; if (c.shape === 'round' || c.shape === 'ring') for (let i = 0; i < 44; i++) dots.push([Math.cos(i / 44 * 6.283) * r, Math.sin(i / 44 * 6.283) * r]);
  else { const w = c.shape === 'square' ? 226 : 276, h = c.shape === 'square' ? 226 : 176, n = Math.round(w / 18.5), m = Math.round(h / 18.5); for (let i = 0; i < n; i++) { const x = -w + 2 * w * i / n; dots.push([x, h], [-x, -h]); } for (let i = 0; i < m; i++) { const y = -h + 2 * h * i / m; dots.push([-w, y], [w, -y]); } }
  for (const [x, y] of dots) clay(b, ell(x, y, 17), blend(CREAM, '#ffffff', 0.45), 6, { marks: false });
  const px = b.pixels().data, f = new Float32Array(px.length); for (let i = 0; i < px.length; i++) f[i] = px[i]; whole.set(key, f); if (whole.size > 6) whole.delete(whole.keys().next().value as string); return f;
}
const SPONGE = [236, 183, 104], JAM = [214, 84, 84];
/** Pictures of all pieces, each as large as the whole cake. */
export function pieces(art: Art, c: Cake, cuts: Cut[]): string[] {
  const src = model(c), n = cuts.length + 1, out = Array.from({ length: n }, () => new Uint8ClampedArray(N * N * 4));
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const s = (j * N + i) * 4; if (src[s + 3] < 3) continue; const x = (i + 0.5) / K - SIZE / 2, y = SIZE / 2 - (j + 0.5) / K; let p = 0, near = 99, down = false;
    for (let q = 0; q < cuts.length; q++) if (cuts[q].of === p) { const d = over(cuts[q], x, y), bright = d > 0; if (Math.abs(d) < near) { near = Math.abs(d); down = (bright ? Math.sin(cuts[q].a) : -Math.sin(cuts[q].a)) > -0.15; } if (bright) p = q + 1; }
    const o = out[p], a = Math.min(1, near * K + 0.35), wall = down ? 15 : 5; let r = src[s], g = src[s + 1], b = src[s + 2];
    if (near < wall) { const m = down && near > 5 && near < 9 ? JAM : SPONGE, k = Math.min(1, wall - near) * 0.92; r += (m[0] - r) * k; g += (m[1] - g) * k; b += (m[2] - b) * k; }
    o[s] = r; o[s + 1] = g; o[s + 2] = b; o[s + 3] = src[s + 3] * a;
  }
  return out.map((data, i) => art.raw('piece-' + i, { width: N, height: N, data: data }, SIZE, SIZE));
}
/** A cake as a small drawing, with the cut that was made and the one that would have been best. */
export function sketch(art: Art, name: string, c: Cake, made: Cut[], best: Cut[], kinds: string[]): string {
  return art.fresh(name, 188, 188, 2, (b) => {
    const k = 0.29, p = outline(c.shape).map((l) => l.map(([x, y]) => [x * k, y * k] as [number, number])); clay(b, p, '#fde3ab', 6, { marks: false }); for (const q of c.bits) b.fill(ell(q.x * k, q.y * k, q.house ? 17 : 9.5), kinds[q.k]);
    const draw = (cuts: Cut[], color: string, w: number, gap: number): void => cuts.forEach((q, i) => { const co = Math.cos(q.a), si = Math.sin(q.a); for (let t = -320; t < 320; t += gap) { const at = (u: number): [number, number] => { const d = q.d + (q.bow ? q.bow * (1 - (u / 290) ** 2) : 0); return [co * d - si * u, si * d + co * u]; }, [x, y] = at(t + gap / 3); let on = 0; for (let z = 0; z < i; z++) if (on === cuts[z].of && over(cuts[z], x, y) > 0) on = z + 1; if (on !== q.of || Math.hypot(x, y) > 330) continue; const [u, v] = at(t + gap * (gap > 20 ? 0.6 : 1)); b.line([[at(t)[0] * k, at(t)[1] * k], [u * k, v * k]], w, color); } });
    draw(best, '#ffffff', 7, 44); draw(best, '#e09a2e', 4, 44); draw(made, '#ffffff', 8, 16); draw(made, '#53304c', 4, 16);
  });
}
