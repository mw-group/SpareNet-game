// Echo Lap: the pages that explain, the picture of the laps, small maps of the tracks.
import type { Actor } from '../../../engine/api/core';
import { blend, box, ell, type Pt } from './brush';
import { COAT, INK, KEY, LAND, mark, WHITE } from './art';
import { FAINT, L, Panel, type Stage } from './kit';
import { at, half, middle, plateX, type Race, type Track } from './rules';

export function showHelp(s: Stage, done: () => void): void {
  let page = 0; const last = 4;
  const open = (): void => {
    const p = new Panel(s, 660, 980, s.say('help')), on = L.panel + 1, y = 120;
    const pic = (n: string, x: number, v: number, k = 1, l = on + 2, turn = 0): Actor => { const a = s.pic(n, x, v, l, k); a.angle = turn; p.add(a); return a; };
    const road = (x: number, w: number): void => { p.add(s.ctx.world.spawn({ x: x, y: y, layer: on + 1, shape: { kind: 'rect', width: w, height: 420, color: '#fff3d8' } })); };
    p.add(s.ctx.world.spawn({ x: 0, y: y, layer: on, shape: { kind: 'rect', width: 590, height: 420, color: '#2f957d', radius: 18 } }));
    if (page === 0) { road(0, 300); pic('side-0-0', -220, y + 90); pic('side-0-0', 226, y - 90); pic('car-0', 40, y - 40, 1.15, on + 3, -8); const h = pic('hand', 0, y - 150, 1.1, on + 4); s.each(() => { if (h.alive) h.x = Math.sin(s.ctx.time.now * 2) * 90; }); }
    if (page === 1) { road(0, 300); pic('car-1', 0, y + 116, 1.05); p.add(s.sign(0, y + 106, '1', 32, INK, on + 4)); [-26, 0, 26].forEach((x, i) => pic('streak', x, y - 8 - (i % 2) * 20, 1.2)); pic('car-0', 0, y - 120, 1.05); }
    if (page === 2) { road(0, 340); pic('car-1', -70, y + 40, 1.05); p.add(s.sign(-70, y + 30, '1', 32, INK, on + 4)); pic('car-0', 66, y + 76, 1.05, on + 3, -6); [40, 66, 92].forEach((x) => pic('streak', x, y - 60, 1.1)); }
    if (page === 3) { road(-140, 230); road(140, 230); pic('plate-0', -90, y + 60, 1.1); pic('car-1', -110, y - 70, 1); p.add(s.sign(-110, y - 80, '1', 30, INK, on + 4)); const b = pic('bar-0', 200, y + 116, 1.1); b.angle = -82; pic('sign-0', 74, y + 110, 1.2); pic('car-0', 130, y + 10, 1); p.add(s.sign(-230, y + 160, '1', 46, KEY[0], on + 4, WHITE), s.sign(256, y - 160, '2', 46, KEY[0], on + 4, WHITE)); }
    if (page === 4) [0, 1, 2, 3].forEach((i) => { pic('part-' + i, -204 + i * 136, y + 80, 0.95); pic('gear-' + i, -204 + i * 136, y - 80, 0.95); });
    p.text(0, -196, s.fold(s.say('help' + (page + 1)), 32, 570), 32);
    p.text(0, -308, `${page + 1} / ${last + 1}`, 28, 'center', FAINT);
    p.button(-155, -400, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -400, 280, 96, page < last ? '' : s.say('ok'), 'red', page < last ? 'next' : 'ok', () => { p.close(); if (page < last) { page++; open(); } else done(); }, page < last ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}

/** The road of a track lying on its side, start at the left: a small map. */
const place = (t: Track, w: number, tall: number) => (s: number, x: number): Pt => [(s / t.long - 0.5) * w, (x / 380) * tall];
export function miniMap(s: Stage, t: Track, no: number, w = 176, h = 116): string {
  return s.art.make('mini-' + no, w + 16, h + 20, 2, (b) => {
    const p = box(0, 0, w, h, 14), l = LAND[t.land], to = place(t, w + 30, h * 0.52), road: Pt[] = []; for (let i = 0; i <= 40; i++) { const q = i / 40 * t.long; road.push(to(q, middle(t, q))); }
    b.fill(p.map((q) => q.map(([x, y]) => [x, y - 7] as Pt)), blend(l[2], INK, 0.3)); b.fill(p, l[0]);
    b.within(p, () => { for (let i = 1; i < 4; i++) b.line(ell(w * 0.28, h * 0.3, i * 26, i * 17, 20)[0], 3, l[1]); for (let i = 1; i < 4; i++) b.line(ell(-w * 0.3, -h * 0.34, i * 24, i * 15, -15)[0], 3, l[1]); b.line(road, 28, l[2]); b.line(road, 21, l[3]); t.plates?.forEach((q, i) => { const [x, y] = to(q.at, plateX(t, i)); b.fill(ell(x, y, 7), WHITE); b.fill(ell(x, y, 5), KEY[Math.min(3, q.key)]); }); });
  });
}
/** The laps of a race, one above the other, across a map of the track. `miss`: the lap and the plate that would have helped. */
export function lapsPicture(s: Stage, r: Race, miss: [number, number] | null): string {
  const t = r.t, w = 600, h = 300;
  return s.art.fresh('laps', w + 8, h + 8, 1.6, (b) => {
    const l = LAND[t.land], p = box(0, 0, w, h, 16), to = place(t, w - 36, h * 0.72), up: Pt[] = [], low: Pt[] = [];
    for (let i = 0; i <= 90; i++) { const q = i / 90 * t.long, m = middle(t, q), k = half(t, q); up.push(to(q, m + k)); low.push(to(q, m - k)); }
    b.fill(p, l[0]); b.within(p, () => {
      for (let i = 1; i < 7; i++) b.line(ell(150, 90, i * 44, i * 30, 12)[0], 3, l[1]); b.fill([[...up, ...low.reverse()]], l[3]);
      (t.splits ?? []).forEach((q, i) => { const x = to(q.at + q.len / 2, 0)[0], m = middle(t, q.at + q.len / 2), k = KEY[Math.min(3, q.key)]; b.fill(box(x, to(0, m)[1], q.len / t.long * (w - 36), 9, 4), l[2]); const y = to(0, m + q.side * 235)[1]; b.fill(box(x, y, 34, 34, 8), r.opened.has(i) ? k : blend(k, WHITE, 0.55)); b.fill(mark(Math.min(3, q.key), 10, x, y), WHITE); });
      const all = r.laps.slice(-7); all.forEach((lap, i) => { const line: Pt[] = []; for (let j = 0; j <= 120; j++) { const q = j / 120 * (t.long - 4); line.push(to(q, at(lap, q))); } b.line(line, 9, WHITE); b.line(line, 5.5, COAT[i === all.length - 1 ? 0 : 1 + i % 7]); });
      t.plates?.forEach((q, i) => { const [x, y] = to(q.at, plateX(t, i) + q.side * 40), n = Math.min(3, q.key); b.fill(ell(x, y, 15), WHITE); b.fill(ell(x, y, 12), KEY[n]); b.fill(mark(n, 7, x, y), WHITE); if (miss && miss[1] === i) { b.line(ell(x, y, 25)[0], 5, INK); b.line(ell(x, y, 25)[0], 2, WHITE); } });
      b.fill(box(-w / 2 + 18, to(0, middle(t, 0))[1], 6, 74), INK);
    }); b.line([...p[0], p[0][0]], 4, INK, { alpha: 0.8 });
  });
}
/** Where on that picture a plate is. */
export const plateAt = (t: Track, i: number): Pt => place(t, 564, 216)(t.plates![i].at, plateX(t, i) + t.plates![i].side * 40);
