// The whole river as one drawing: every landing, every stretch of water. Here one looks ahead, lays out a plan, and goes back to a landing.
import type { Actor } from '../../../engine/api/core';
import { BLUE, CREAM, FRUIT, INK, MOSS } from './art';
import { Sheet, type Stage } from './kit';
import { RIVERS } from './levels';
import type { Run } from './play';
import { reach, type River, type Water, type Way } from './rules';
import { hear } from './sounds';
import { RIVERNAMES, say, W } from './words';

/** Rows of landings, counted from the spring. */
export function depths(r: River): number[] { const d = r.ways.map(() => 0); r.ways.forEach((w, i) => { for (const v of w) d[v.to] = Math.max(d[v.to], d[i] + 1); }); return d; }
/** -1 for a landing on the left, 1 on the right, 0 alone in its row. */
export function sides(r: River): number[] { const d = depths(r), n = d.map(() => 0); d.forEach((v, i) => { const row = d.map((_q, k) => k).filter((k) => d[k] === v); n[i] = row.length < 2 ? 0 : row.indexOf(i) ? 1 : -1; }); return n; }

interface O { river: number; run: Run; lost: boolean; close: () => void; back: (at: number) => void; name: (i: number) => string; who: (g: number) => string }
export function mapSheet(s: Stage, o: O): void {
  const { ctx } = s, k = o.river, r = RIVERS[k], z = 100, t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), d = depths(r), side = sides(r), rows = Math.max(...d), top = 520, low = -330, gap = (top - low) / rows, own = ctx.save.get<string[]>('have', []);
  const at = (i: number): { x: number; y: number } => ({ x: side[i] * 172, y: low + d[i] * gap }), now = o.run.now.at, can = reach(r), path = [...o.run.trail.map((q) => q.came.at), now];
  s.box(0, 0, 720, 1280, '#f8f1e0', z); s.pic('page', 0, 0, z + 0.1);
  // Water between landings.
  const seg = (a: { x: number; y: number }, b: { x: number; y: number }, w: number, color: string, layer: number): Actor => { const l = Math.hypot(b.x - a.x, b.y - a.y), q = s.box((a.x + b.x) / 2, (a.y + b.y) / 2, l + w, w, color, layer, w / 2); q.angle = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI; return q; };
  const chips = (w: Way, i: number): void => {
    const a = at(i), b = at(w.to), slant = Math.abs(a.x - b.x) > 200, e = slant ? 0.3 : 0.5, x = a.x + (b.x - a.x) * e, y = a.y + (b.y - a.y) * e, n = w.water.length;
    w.water.forEach((v: Water, j) => {
      const cx = x + (j - (n - 1) / 2) * 54;
      s.box(cx, y, 52, 34, CREAM, z + 3, 10).alpha = 0.94;
      s.pic(v.kind === 'gorge' ? 'mGorge' : v.kind === 'lake' ? 'mLake' : v.kind === 'shoal' ? 'drop' : 'mReef', cx - 12, y, z + 4, v.kind === 'shoal' ? 0.4 : 0.44);
      s.text(cx + 13, y, String(v.n), 25, INK, z + 4, { width: 40, max: 1 });
    });
  };
  r.ways.forEach((l, i) => l.forEach((w) => { const a = at(i), b = at(w.to), live = can[now][i], done = path.some((p, j) => p === i && path[j + 1] === w.to), q = seg(a, b, 13, done ? FRUIT : BLUE, z + 1); q.alpha = done ? 0.85 : live ? 0.5 : 0.14; if (live) chips(w, i); }));
  let info = new Sheet(), extra = new Sheet(), plan: number[] | null = null;
  const show = (fn: () => void): void => { info.kill(); const below = s.sheet; s.sheet = info = new Sheet(); fn(); s.sheet = below; };
  const lay = (fn: () => void): void => { extra.kill(); const below = s.sheet; s.sheet = extra = new Sheet(); fn(); s.sheet = below; };

  // ───────── One landing ─────────

  const tell = (i: number): void => {
    lay(() => { const p = at(i), q = s.box(p.x, p.y, 84, 84, MOSS, z + 4.5, 42); q.alpha = 0.55; });
    const folk = r.guests.map((_g, g) => g).filter((g) => r.guests[g].from === i), was = path.includes(i) && i !== now;
    show(() => {
      s.plate('say', 0, -472, 700, 158, z + 5); s.pic(i === r.ways.length - 1 ? 'spotSea' : 'spotNow', -302, -430, z + 6, 0.8); s.text(-302, -430, o.name(i), 32, CREAM, z + 7, { width: 60, max: 1 });
      if (was || (i === now && o.run.trail.length + o.run.now.day > 0)) s.button(200, -588, 300, 88, t('restart', o.name(i)), z + 6, 'restart', () => o.back(i), { look: 'primary', size: 27 });
      let x = -250;
      for (const w of r.woods[i]) { s.pic(w === 'pine' ? 'treePine' : w === 'oak' ? 'treeOak' : 'treeBamboo', x + 28, -462, z + 6, 0.78); s.text(x + 28, -532, say(W[w], s.lang), 24, INK, z + 6, { width: 90, max: 1 }); x += 104; }
      if (!folk.length) s.text((x + 340) / 2, -470, (r.woods[i].length ? '' : t('village') + ' ') + t('nobody'), 26, INK, z + 6, { width: 330 - x, max: 3 });
      folk.forEach((g) => { const q = r.guests[g]; s.pic('guest' + q.who, x + 40, -452, z + 6, 0.86); s.text(x + 108, -434, '→ ' + o.name(q.to), 27, FRUIT, z + 6, { width: 80, max: 1 }); s.pic('bell', x + 88, -468, z + 6, 0.42); s.text(x + 118, -470, String(q.bells), 26, INK, z + 6, { width: 40, max: 1 }); for (let c = 0; c < q.weight; c++) s.pic('sack', x + 28 + c * 26, -526, z + 6, 0.42); x += 162; });
    });
  };
  /** What the raft must have for a stretch of water. */
  const need = (w: Way): string => { let low1 = 1, high = 9, up = 0; for (const v of w.water) { if (v.kind === 'gorge') high = Math.min(high, v.n); if (v.kind === 'lake') low1 = Math.max(low1, v.n); if (v.kind === 'shoal') up = Math.max(up, v.n); } return t('planCells', low1, high) + (up ? ' ' + t('planLift', up) : ''); };
  const drawPlan = (): void => {
    const p = plan!; lay(() => {
      for (let i = 0; i + 1 < p.length; i++) { const a = at(p[i]), b = at(p[i + 1]), w = r.ways[p[i]].find((v) => v.to === p[i + 1])!; seg(a, b, 20, '#f0a030', z + 0.9); const right = a.x + b.x > 0 || (a.x + b.x === 0 && i % 2 === 0), x = (right ? 1 : -1) * 268, y = (a.y + b.y) / 2; s.plate('yes', x, y, 172, 46, z + 4.6); s.text(x, y, need(w), 24, INK, z + 4.7, { width: 166, max: 1 }); }
      for (const w of r.ways[p[p.length - 1]]) { const q = at(w.to), a = s.box(q.x, q.y, 86, 86, '#f0a030', z + 4.4, 43); a.alpha = 0.7; }
    });
  };
  const startPlan = (): void => { const old = ctx.save.get<{ river: number; path: number[] } | null>('plan', null); plan = old && old.river === k && old.path[0] === now ? old.path : [now]; show(() => { s.plate('say', 0, -472, 700, 130, z + 5); s.pic('rope', -300, -472, z + 6); s.text(30, -472, t('planText'), 28, INK, z + 6, { width: 570, max: 3 }); }); drawPlan(); };
  const pickNode = (i: number): void => {
    if (!plan) { hear(ctx, 'tap', { volume: 0.4 }); tell(i); return; }
    const j = plan.indexOf(i), end = plan[plan.length - 1];
    if (j >= 0) plan = plan.slice(0, j + 1); else if (r.ways[end].some((w) => w.to === i)) plan = [...plan, i]; else { hear(ctx, 'nope', { volume: 0.4 }); return; }
    hear(ctx, 'tap', { volume: 0.4 }); ctx.save.set('plan', { river: k, path: plan }); drawPlan();
  };
  /** With the whistle: every way that takes somebody where they want to go. */
  const whistle = (g: number): void => {
    const to = r.guests[g].to, from = now; hear(ctx, 'reed', { volume: 0.5 }); plan = null;
    lay(() => { r.ways.forEach((l, i) => l.forEach((w) => { if (can[from][i] && can[w.to][to]) seg(at(i), at(w.to), 22, '#f0a030', z + 0.9); })); const p = at(to), q = s.box(p.x, p.y, 92, 92, FRUIT, z + 4.4, 46); q.alpha = 0.7; });
    show(() => { s.plate('say', 0, -472, 700, 130, z + 5); s.pic('guest' + r.guests[g].who, -290, -462, z + 6, 1); s.text(50, -472, t('reedText', s.lang ? o.who(g) : o.who(g).toLowerCase(), s.lang || to < r.ways.length - 1 ? o.name(to) : 'the sea'), 28, INK, z + 6, { width: 520, max: 3 }); });
  };
  r.ways.forEach((_w, i) => {
    const p = at(i), live = can[now][i], a = s.pic(i === now ? 'spotNow' : i === r.ways.length - 1 ? 'spotSea' : path.includes(i) ? 'spotWas' : 'spot', p.x, p.y, z + 5, 0.84), l = s.text(p.x, p.y, o.name(i), 32, i === now || i === r.ways.length - 1 ? CREAM : INK, z + 6, { width: 60, max: 1 }).actor;
    if (!live && !path.includes(i)) a.alpha = l.alpha = 0.4;
    s.press([a, l], 76, 76, 'node-' + i, () => pickNode(i), { quiet: true });
    // Trees and people beside it, outside.
    const out = side[i] || 1; let x = p.x + out * 58;
    if (live) { for (const w of r.woods[i]) { s.pic(w === 'pine' ? 'treePine' : w === 'oak' ? 'treeOak' : 'treeBamboo', x, p.y + 4, z + 4, 0.4); x += out * 42; } for (const g of r.guests.keys()) if (r.guests[g].from === i) { s.pic('guest' + r.guests[g].who, x, p.y + 2, z + 4, 0.44); x += out * 36; } }
    if (o.run.now.aboard.some((g) => r.guests[g].to === i)) s.pic('bell', p.x - out * 40, p.y + 28, z + 7, 0.52);
  });
  s.plate('say', 0, 592, 700, 72, z + 5); s.text(own.includes('reed') ? -150 : 0, 592, o.lost ? t('stuckTitle') : say(RIVERNAMES[k], s.lang), 34, o.lost ? '#b0482a' : INK, z + 6, { width: own.includes('reed') ? 380 : 660, max: 1 });
  // Who is on the raft: with the whistle each can be asked.
  if (own.includes('reed')) o.run.now.aboard.slice(0, 5).forEach((g, i) => { const a = s.pic('guest' + r.guests[g].who, 312 - i * 66, 596, z + 6, 0.64); s.press([a], 62, 70, 'ask-' + g, () => whistle(g), { quiet: true }); });
  s.button(own.includes('rope') ? -270 : -160, -588, own.includes('rope') ? 170 : 330, 88, own.includes('rope') ? '' : t('close'), z + 5, 'close', () => o.close(), { icon: own.includes('rope') ? 'back' : undefined, size: 29, back: true, first: !o.lost });
  if (own.includes('rope')) s.button(-80, -588, 190, 88, t('plan'), z + 5, 'plan', () => { if (plan) { plan = null; tell(now); } else startPlan(); }, { icon: 'rope', size: 28 });
  if (o.lost) { show(() => { s.plate('no', 0, -472, 700, 130, z + 5); s.pic('azhou', -296, -462, z + 6, 1); s.text(46, -472, t('stuckText'), 28, INK, z + 6, { width: 540, max: 3 }); }); for (const i of path) { const p = at(i), q = s.box(p.x, p.y, 88, 88, '#f0a030', z + 4.4, 44); q.alpha = 0.7; } } else tell(now);
}
