// Around the nights: title, the street with its windows, the cupboard, what happens when a night is lost, and the tales between houses.

import type { Ctx } from '../../../engine/api/core';
import { FRONTS, pic, PYJAMAS } from './art';
import { AMBER, CREAM, Heap, INK, lengthOf, LIT, NIGHT, PAPER, SOFT, Stage, wrap, Z } from './kit';
import type { Lost, Way } from './play';
import { NIGHTS, SHOP, Watch } from './rules';
import { hear } from './sounds';
import { House } from './stage';
import { buy, load, PYJAMA, save, type Saved } from './state';
import { GOODS, TALES, WORDS } from './words';

const back = (s: Stage, go: () => void): void => { s.onBack = go; s.button({ x: -578, y: 316, w: 96, h: 68, label: '<', size: 38, layer: Z.hud, tag: 'back', go: go }); };
const purse = (s: Stage, g: Saved): { set(): void } => { s.panel(548, 316, 156, 68, Z.hud, PAPER); pic(s.ctx, 'coin', 502, 317, Z.hud + 2, 1); const t = s.text(566, 317, String(g.coins), 34, INK, Z.hud + 2, { room: 100 }); return { set: () => t.setText(String(g.coins)) }; };
const fit = (t: string, size: number, room: number): number => Math.min(size, room / Math.max(1, lengthOf(t, 1)));

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), n = { ...NIGHTS[7], sky: [] }, list = [0, 1, 2, 3, 4, 5, 7], w = new Watch(n, 2), house = new House(s, n, list, g.wears, 2, false); w.list = list; for (const i of [0, 3]) w.left[i] = w.whole[i] = 1e5; let t = 0, k = 0; w.people[0].x = 4.4; w.people[1].x = 6; ctx.platform.mayLeave(true);
  // The house keeps itself awake: somebody always runs to the next thing, he comes up a little and goes back.
  s.each((dt) => { t += dt; if (t > 3.4) { t = 0; const e = [5, 2, 7, 1, 4, 5][k++ % 6], p = w.people[k % 2]; if (!w.on(e)) p.order.errand = { thing: e, off: false }; } w.t = 1; w.turns = 0; w.step(Math.min(dt, 0.05)); w.steps = [1, 2, 3, 2, 1, 0][Math.floor(ctx.time.now / 3) % 6]; w.over = ''; house.show(w, dt, ctx.time.now, [], -1); });
  const name = s.say('title'), k0 = s.lang === 'en' ? 1.22 : 1, size = fit(name, 92, 940 / k0), line = s.say('tagline'), ls = fit(line, 30, 900), y = 280; s.panel(0, y - size / 2 - 46, lengthOf(line, ls) + 60, 60, Z.hud, PAPER); s.panel(0, y, lengthOf(name, size) * k0 + 90, size + 44, Z.hud + 1, { ...NIGHT, radius: 26, border: { color: CREAM, width: 5 } }); s.text(0, y + 4, name, size, AMBER, Z.hud + 3, { font: 'title', dark: true }); s.text(0, y - size / 2 - 50, line, ls, INK, Z.hud + 3);
  const go = (): void => { if (g.at === 0) ctx.goto('play', { i: 0 }); else ctx.goto('street'); }; s.button({ x: 0, y: -262, w: 480, h: 104, label: s.say('start'), size: 42, main: true, layer: Z.hud + 4, tag: 'start', go: go }); s.lead('start'); s.onGround = () => { hear(ctx, 'tap', { volume: 0.6 }); go(); };
}

const X = [-412, 24, 416], BASE = -232, BIG = 1.1;
export function streetScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), now = Math.min(23, g.at); pic(ctx, 'sky', 0, 0, Z.back); pic(ctx, 'street', 0, -260, Z.far); ctx.platform.mayLeave(true); back(s, () => ctx.goto('title')); purse(s, g); pic(ctx, 'moon', -300, 280, Z.back + 2, 1.1);
  FRONTS.forEach(([, h, list], f) => {
    const y0 = BASE + (h / 2) * BIG, shut = g.at < f * 8; pic(ctx, 'front' + f, X[f], y0, Z.thing, BIG).alpha = shut ? 0.55 : 1;
    list.forEach(([x, y], j) => {
      const i = f * 8 + j, wx = X[f] + x * BIG, wy = y0 + y * BIG, done = g.best[i] >= 0, open = i <= g.at, here = i === g.at, q = pic(ctx, here ? 'win-now' : done ? 'win-on' : 'win-off', wx, wy, Z.thing + 1 + (here ? 1 : 0), f === 1 && !here ? 0.84 : 1); if (!open) q.alpha = 0.6; if (here) s.each(() => { q.scaleX = q.scaleY = 1 + 0.05 * Math.sin(ctx.time.now * 2.4); });
      if (open) s.text(wx, wy + 1, String(done ? g.best[i] : i + 1), here ? 30 : 27, done ? INK : CREAM, Z.thing + 3, { dark: true });
      s.spot({ x: wx, y: wy, w: f === 1 ? 52 : 68, h: 66, layer: Z.thing + 4, tag: 'n' + i, alive: () => true, go: () => { hear(ctx, open ? 'tap' : 'nope', { volume: 0.6 }); if (open) ctx.goto('play', { i: i }); } });
    });
  });
  // How many keep watch tonight, and with which keys.
  const key = s.say('people'), z = fit(key, 28, 230), kw = lengthOf(key, z), x0 = -616 + 24 + kw + 44, gap = Math.min(70, (500 - kw - 90) / 3); s.panel(-366, -304, 500, 88, Z.hud, PAPER); s.text(-592 + kw / 2, -303, key, z, INK, Z.hud + 2);
  const heap = new Heap(), help = new Heap(), draw = (): void => {
    heap.clear(); help.clear(); for (let k = 0; k < 4; k++) heap.add(pic(ctx, `k${k}-${g.wears[k]}s`, x0 + k * gap, -302, Z.hud + 3, 0.62)).alpha = k < g.people ? 1 : 0.28; if (g.people === 1) return;
    const l = ctx.input.device === 'touch' ? [s.say('touch')] : [`1   ${s.say('keysA')}`, `2   ${s.say('keysB')}`, ...(g.people > 2 ? [`3 4   ${s.say('keysC')}`] : [])], q = Math.min(...l.map((v) => fit(v, 26, 820))), w = Math.max(...l.map((v) => lengthOf(v, q))) + 60; help.add(s.panel(-20, 334 - l.length * 17, w, l.length * 34 + 26, Z.hud + 1, PAPER)); l.forEach((v, j) => help.add(s.text(-20, 334 - l.length * 17 + ((l.length - 1) / 2 - j) * 34, v, q, INK, Z.hud + 3)));
  };
  draw(); for (let k = 0; k < 4; k++) s.spot({ x: x0 + k * gap, y: -304, w: gap, h: 84, layer: Z.hud + 4, tag: 'p' + (k + 1), alive: () => true, go: () => { g.people = k + 1; save(ctx); hear(ctx, 'move', { volume: 0.6 }); draw(); } });
  s.button({ x: 40, y: -304, w: 240, h: 84, label: s.say('cupboard'), size: 34, layer: Z.hud, tag: 'cupboard', go: () => ctx.goto('shop') });
  if (g.ended) s.button({ x: 408, y: -304, w: 440, h: 84, label: s.say('week'), size: 34, main: true, note: g.weekBest >= 0 ? s.say('weekN', g.weekBest) : undefined, layer: Z.hud, tag: 'go', go: () => ctx.goto('play', { week: true }) }); else s.button({ x: 408, y: -304, w: 440, h: 84, label: s.say('night', now + 1), size: 38, main: true, layer: Z.hud, tag: 'go', go: () => ctx.goto('play', { i: now }) }); s.lead('go');
}

export function shopScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); let who = 0, turn = 0; pic(ctx, 'sky', 0, 0, Z.back); s.panel(0, -20, 1130, 540, Z.far, { ...PAPER, color: '#c98a58', color2: '#c98a58' }); s.box(0, -36, 1080, 10, INK, Z.far + 3); back(s, () => ctx.goto('street')); const p = purse(s, g); s.panel(0, 316, 420, 68, Z.hud, PAPER); s.text(0, 317, s.say('cupboard'), 38, INK, Z.hud + 2, { font: 'title' });
  const poor = (x: number, y: number, need: number): void => { hear(ctx, 'nope', { volume: 0.5 }); s.float(x, y, s.say('left', need), 32, INK); };
  const draw = (): void => {
    const mine = ++turn; h.clear(); p.set();
    SHOP.forEach((q, i) => {
      const x = -404 + i * 269, n = g.kit[q.id], [a, b] = GOODS[q.id].map((v) => s.line(v)); h.add(s.panel(x, 110, 250, 262, Z.thing, PAPER)); h.add(pic(ctx, q.id, x - 60, 184, Z.thing + 2, 1.05)); for (let k = 0; k < 2; k++) { h.add(s.dot(x + 24 + k * 48, 184, 18, INK, Z.thing + 1)); h.add(s.dot(x + 24 + k * 48, 184, 13, k < n ? AMBER : '#d8c4a4', Z.thing + 2)); }
      h.add(s.text(x, 120, a, fit(a, 29, 224), INK, Z.thing + 2)); h.add(s.text(x, 84, b, fit(b, 25, 224), SOFT, Z.thing + 2)); if (n >= 2) { h.add(s.text(x, 26, s.say('full'), 28, '#3f7a42', Z.thing + 2)); return; }
      const c = q.cost[n]; h.add(s.button({ x: x, y: 26, w: 200, h: 68, label: '    ' + c, size: 32, main: g.coins >= c, layer: Z.thing + 3, tag: 'buy' + i, go: () => { if (!buy(ctx, g, i)) { poor(x, 80, c - g.coins); return; } hear(ctx, 'buy', { volume: 0.7 }); ctx.platform.event('item_buy', { item: q.id, step: g.kit[q.id] }); draw(); } })); h.add(pic(ctx, 'coin', x - 42, 28, Z.thing + 6, 0.8));
    });
    // Pyjamas: choose who, then tap a cloth.
    for (let k = 0; k < 4; k++) { const x = -488 + k * 76; h.add(s.panel(x, -170, 72, 128, Z.thing, k === who ? LIT : { ...PAPER, color: '#e2b98c', color2: '#e2b98c' })); h.add(pic(ctx, `k${k}-${g.wears[k]}s`, x, -166, Z.thing + 2, 0.84)); s.spot({ x: x, y: -170, w: 74, h: 128, layer: Z.thing, tag: 'who' + k, alive: () => turn === mine, go: () => { who = k; hear(ctx, 'move', { volume: 0.6 }); draw(); } }); }
    for (let c = 0; c < PYJAMAS; c++) {
      const x = -130 + c * 88, own = g.owns.includes(c); h.add(s.panel(x, -170, 82, 128, Z.thing, g.wears[who] === c ? LIT : PAPER)); h.add(pic(ctx, `k${who}-${c}s`, x, own ? -166 : -184, Z.thing + 2, own ? 0.84 : 0.66)); if (!own) { h.add(pic(ctx, 'coin', x - 18, -128, Z.thing + 3, 0.6)); h.add(s.text(x + 14, -128, String(PYJAMA), 26, INK, Z.thing + 3)); }
      s.spot({ x: x, y: -170, w: 84, h: 128, layer: Z.thing, tag: 'cloth' + c, alive: () => turn === mine, go: () => { if (!own) { if (g.coins < PYJAMA) { poor(x, -90, PYJAMA - g.coins); return; } g.coins -= PYJAMA; g.owns.push(c); hear(ctx, 'buy', { volume: 0.6 }); } else hear(ctx, 'tap', { volume: 0.5 }); g.wears[who] = c; save(ctx); draw(); } });
    }
    h.add(s.text(-374, -70, s.say('pyj'), 30, INK, Z.thing + 2)); h.add(s.text(178, -70, s.say('shared'), 28, INK, Z.thing + 2));
  };
  draw(); s.button({ x: 0, y: -312, w: 420, h: 78, label: data ? s.say('on') : s.say('street'), size: 36, main: true, layer: Z.hud, tag: 'done', go: () => (data ? ctx.goto('play', data) : ctx.goto('street')) }); s.lead('done');
}

export function lostScene(ctx: Ctx, data?: unknown): void {
  const d = (data as Lost | undefined) ?? { by: 'empty', way: { i: 0 }, quiet: [40, 52] }, s = new Stage(ctx), g = load(ctx), e = d.by === 'empty', l = s.say(d.by), k0 = s.lang === 'en' ? 1.22 : 1, z = fit(l, 44, 760 / k0), lx = e ? 210 : 130; ctx.platform.mayLeave(true); pic(ctx, e ? 'room-e' : 'room-f', 0, 0, Z.back);
  const a = e ? pic(ctx, 'gent-sit', 90, -118, Z.thing, 1.35) : pic(ctx, 'furry-up', 240, 24, Z.back + 1, 1.15); s.each(() => { a.scaleY = 1 + 0.014 * Math.sin(ctx.time.now * 1.6); });
  for (let k = 0; k < g.people; k++) pic(ctx, `k${k}-${g.wears[k]}s`, e ? 196 + k * 62 : [20, 470, -60, 550][k], e ? -52 : -140, Z.thing + 1, e ? 0.95 : 1.15);
  s.panel(lx, 286, lengthOf(l, z) * k0 + 80, 92, Z.hud, PAPER); s.text(lx, 288, l, z, INK, Z.hud + 2, { font: 'title' });
  if (e) { const at = s.line(WORDS.span).replace('#a', String(d.quiet[0])).replace('#b', String(d.quiet[1])), t = wrap(s.say('noteS', at), 30, 560); s.panel(220, 146, 620, 124, Z.hud, { ...PAPER, color: '#ffffff', color2: '#ffffff', radius: 6 }).angle = -1.5; s.text(220, 147, t, 30, INK, Z.hud + 2).angle = -1.5; }
  s.panel(-520, 286, 150, 66, Z.hud, PAPER); pic(ctx, 'coin', -558, 287, Z.hud + 2, 1); s.text(-502, 287, '+6', 34, INK, Z.hud + 2);
  s.button({ x: 190, y: -302, w: 380, h: 84, label: s.say('again'), size: 36, main: true, layer: Z.hud, tag: 'again', go: () => ctx.goto('play', d.way as Way) }); s.button({ x: -160, y: -302, w: 280, h: 84, label: s.say('cupboard'), size: 34, layer: Z.hud, tag: 'cupboard', go: () => ctx.goto('shop', d.way) }); s.button({ x: -460, y: -302, w: 280, h: 84, label: s.say('street'), size: 32, layer: Z.hud, tag: 'street', go: () => ctx.goto('street') }); s.onBack = () => ctx.goto('street'); s.lead('again');
}

export function taleScene(ctx: Ctx, data?: unknown): void {
  const at = (data as number | undefined) ?? 8, s = new Stage(ctx), g = load(ctx), lines = TALES[at], end = at === 24, h = new Heap(), count = end ? 4 : Math.max(2, g.people); ctx.platform.mayLeave(true); pic(ctx, end ? 'room-end' : 'room-m', 0, 0, Z.back); hear(ctx, 'morning', { volume: 0.7 });
  pic(ctx, end ? 'gent-hello' : 'gent-walk', end ? 40 : 330, end ? -58 : -110, Z.thing, end ? 0.9 : 1.3).scaleX = end ? 1 : -1; if (end) { const f = pic(ctx, 'furry', -400, -170, Z.thing - 1, 1); s.each(() => { f.scaleY = 1 + 0.04 * Math.sin(ctx.time.now * 1.4); }); } for (let k = 0; k < count; k++) pic(ctx, `k${k}-${g.wears[k]}${end ? 'y' : 's'}`, (end ? -190 : -60) + k * 74, -130, Z.thing + 1, 1.15);
  let k = 0; const show = (): void => { h.clear(); const z = 34, t = wrap(s.line(lines[k]), z, 890), rows = t.split('\n').length; h.add(s.panel(0, 268, Math.min(980, lengthOf(s.line(lines[k]), z) + 90), rows * 44 + 40, Z.hud, PAPER)); h.add(s.text(0, 269, t, z, INK, Z.hud + 2)); }; show();
  const next = (): void => { if (++k < lines.length) { hear(ctx, 'move', { volume: 0.6 }); show(); return; } if (!end) { ctx.goto('street'); return; } g.ended = true; save(ctx); ctx.platform.event('game_complete', { nights: 24 }); void s.ask(s.say('thanks'), s.say('toWeek'), [s.say('on')], 0).then(() => ctx.goto('street')); };
  s.button({ x: 0, y: -290, w: 340, h: 88, label: s.say('on'), size: 38, main: true, layer: Z.hud, tag: 'next', go: next }); s.lead('next'); s.onBack = next;
}
