// Around the ringing: title, the coast with its six towers, the shelf, all orders and letters from other towns, sound timing.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { CREAM, easeOut, INK, lengthOf, LIT, NIGHT, PAPER, RED, SOFT, Stage, Z } from './kit';
import { fit, wall } from './play';
import { GOODS, STAGES } from './rules';
import { hear } from './sounds';
import { load, save, type Saved } from './state';
import { NIGHTS, THINGS, TOWERS } from './words';

const purse = (s: Stage, g: Saved): Actor => { s.panel(530, 312, 170, 64, Z.hud, PAPER); pic(s.ctx, 'coin', 476, 312, Z.hud + 2); return s.text(546, 312, String(g.money), 30, INK, Z.hud + 2, { room: 110 }); };
const head = (s: Stage, t: string, go: () => void): void => { s.onBack = go; s.button({ x: -580, y: 312, w: 92, h: 72, label: '<', size: 40, layer: Z.hud, tag: 'back', go: go }); const z = fit(t, 44, 560); s.panel(0, 312, lengthOf(t, z) + 90, 72, Z.hud, LIT); s.text(0, 314, t, z, INK, Z.hud + 2, { font: 'title' }); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); wall(ctx, g.at > 17 ? 5 : Math.min(5, Math.floor(g.at / 3))); let gone = false; const leave = (to: string, d?: unknown): void => { gone = true; ctx.goto(to, d); };
  // Four bells go through their orders behind the title, once every few seconds.
  const xs = [-520, -400, 400, 520], who = [0, 7, 2, 5], folk = xs.map((x, i) => { s.box(x, 20, 4, 420, '#a58a66', Z.far + 2); const b = pic(ctx, i === 1 ? 'bell-me' : 'bell' + (4 + i), x, 206, Z.far + 4, 1), p = pic(ctx, `r${who[i]}-0`, x - 32, -132, Z.thing, 0.95); return { b: b, p: p, i: i }; });
  const name = s.say('title'), z = fit(name, 104, 600); s.panel(0, 132, Math.max(560, lengthOf(name, z) + 90), z + 70, Z.hud, PAPER); s.text(0, 136, name, z, INK, Z.hud + 2, { font: 'title' }); const l = s.say('tagline'), q = fit(l, 32, 600); s.panel(0, 30, lengthOf(l, q) + 60, 60, Z.hud + 1, LIT); s.text(0, 30, l, q, INK, Z.hud + 3);
  let order = [0, 1, 2, 3], k = 0; void (async () => { await s.wait(0.6); while (!gone) { for (const i of order) { if (gone) return; const f = folk[i]; f.p.setImage(ready(ctx, `r${who[i]}-2`)); hear(ctx, 'bell' + (4 + i), { volume: 0.3 }); void s.run(0.9, (v) => { if (f.b.alive) f.b.angle = 18 * Math.sin(v * Math.PI * 2) * (1 - v); }); await s.wait(0.42); if (gone) return; f.p.setImage(`r${who[i]}-0`); await s.wait(0.32); } await s.wait(0.5); order = k++ % 2 ? [order[0], order[2], order[1], order[3]] : [order[1], order[0], order[3], order[2]]; } })();
  const played = g.told.includes('taught'); s.button({ x: 0, y: -120, w: 430, h: 112, label: s.say('start'), size: 46, main: true, layer: Z.hud, tag: 'start', go: () => (played ? leave('map') : leave('play', { n: 0 })) }); s.button({ x: 0, y: -240, w: 330, h: 80, label: s.say('lag'), size: 30, layer: Z.hud, tag: 'lag', go: () => leave('lag') }); s.lead('start');
}

/** Six towers with three windows each; every window is an evening. */
export function mapScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); pic(ctx, 'coast', 0, 0, Z.back); purse(s, g); head(s, s.say('map'), () => ctx.goto('title'));
  for (let i = 0; i < 6; i++) { const x = -515 + i * 206, y = -22; pic(ctx, 'tower' + i, x, y, Z.thing, 1.12).alpha = g.at >= i * 3 ? 1 : 0.55; for (let q = 0; q < 3; q++) { const n = i * 3 + q, wy = y + (-162 + q * 112) * 1.12, open = n <= g.at; if (!open) continue; const now = n === g.at; const p = s.panel(x, wy, 82, 86, Z.thing + 2, now ? LIT : PAPER); p.alpha = now ? 1 : 0.94; s.text(x, wy + 2, String(n + 1), 38, now ? RED : INK, Z.thing + 4); if (g.silver[n]) pic(ctx, 'silver', x + 44, wy - 30, Z.thing + 5, 0.6); if (g.empty[n]) pic(ctx, 'hand', x - 44, wy - 30, Z.thing + 5, 0.55); s.spot({ x: x, y: wy, w: 120, h: 118, layer: 1, tag: 'night' + n, alive: () => true, go: () => { hear(ctx, 'tap', { volume: 0.5 }); ctx.goto('prep', { n: n }); } }); } }
  const now = Math.min(17, g.at), t = `${s.line(TOWERS[Math.floor(now / 3)])}　${now + 1}  ${s.line(NIGHTS[now])}`, z = fit(t, 28, 470); s.panel(-330, -322, 520, 62, Z.hud, PAPER); s.text(-330, -322, t, z, INK, Z.hud + 2); s.button({ x: 100, y: -320, w: 250, h: 78, label: s.say('shelf'), size: 30, main: GOODS.some((v) => !g.goods.includes(v.id) && v.cost <= g.money), layer: Z.hud, tag: 'shelf', go: () => ctx.goto('shelf') }); s.button({ x: 410, y: -320, w: 340, h: 78, label: s.say('whole'), size: 30, layer: Z.hud, tag: 'more', go: () => ctx.goto('more') }); s.lead('night' + now);
}

export function shelfScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); wall(ctx, 1); const money = purse(s, g); head(s, s.say('shelf'), () => ctx.goto('map'));
  GOODS.forEach((q, i) => { const x = -492 + (i % 5) * 246, y = i < 5 ? 126 : -178, own = g.goods.includes(q.id), [nm, what] = THINGS[q.id].map((v) => s.line(v)); s.panel(x, y, 236, 292, Z.thing, own ? LIT : PAPER); pic(ctx, 'g-' + q.id, x, y + 92, Z.thing + 2, 0.92); s.text(x, y + 30, nm, fit(nm, 29, 214), INK, Z.thing + 2); s.text(x, y - 28, what, 24, SOFT, Z.thing + 2, { width: 218 }); if (own) { s.text(x, y - 108, s.say('have'), 28, INK, Z.thing + 2); return; } const lack = q.cost - g.money; s.button({ x: x, y: y - 104, w: 180, h: 66, label: '　' + q.cost, size: 30, main: lack <= 0, layer: Z.thing + 3, tag: 'buy-' + q.id, go: () => { if (lack > 0) { hear(ctx, 'nope', { volume: 0.5 }); s.float(x, y - 40, s.say('lack', lack), 28, RED, 1.1); return; } g.money -= q.cost; g.goods.push(q.id); save(ctx); money.setText(String(g.money)); hear(ctx, 'buy', { volume: 0.6 }); void s.wait(0.4).then(() => ctx.goto('shelf')); } }); pic(ctx, 'coin', x - 34, y - 101, Z.thing + 6, 0.8); });
}

/** All orders of five and of six bells, the board with the dates, and the letters of the last three weeks. */
export function moreScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), open = g.at >= STAGES.length, week = Math.floor((Date.now() / 86400000 + 3) / 7); ctx.platform.mayLeave(true); wall(ctx, 5); head(s, s.say('whole'), () => ctx.goto('map'));
  const cell = (x: number, t: string, sub: string, foot: string, on: boolean, tag: string, go: () => void): void => { s.panel(x, 20, 380, 420, Z.thing, on ? PAPER : NIGHT); s.text(x, 176, t, fit(t, 40, 340), on ? INK : CREAM, Z.thing + 2, { font: 'title' }); s.text(x, 60, on ? sub : s.say('wholeLock'), 28, on ? INK : CREAM, Z.thing + 2, { width: 330 }); if (foot) s.text(x, -60, foot, 26, RED, Z.thing + 2, { width: 340 }); if (on) s.button({ x: x, y: -132, w: 290, h: 84, label: s.say('start'), size: 32, main: true, layer: Z.thing + 3, tag: tag, go: go }); };
  cell(-410, '5 × 120', s.say('wholeN'), g.whole5 ? s.say('board', g.whole5) : '', open, 'five', () => ctx.goto('prep', { whole: 5 })); const part = Math.min(5, g.part6); cell(0, '6 × 720', s.say('wholeS'), g.whole6 ? s.say('board', g.whole6) : open ? s.say('part', part + 1) : '', open, 'six', () => ctx.goto('prep', { whole: 6, part: part }));
  s.panel(410, 20, 380, 420, Z.thing, PAPER); const t = s.say('week'); s.text(410, 176, t, fit(t, 40, 340), INK, Z.thing + 2, { font: 'title' }); s.text(410, 112, s.say('weekN'), 26, SOFT, Z.thing + 2, { width: 340 }); for (let i = 0; i < 3; i++) { const w = week - i, day = new Date((w * 7 - 3) * 86400000).toISOString().slice(5, 10).replace('-', '/'); s.button({ x: 410, y: 34 - i * 88, w: 290, h: 76, label: g.weeks.includes(w) ? `${day}  ○` : day, size: 32, main: i === 0, layer: Z.thing + 3, tag: 'week' + i, go: () => ctx.goto('prep', { week: w }) }); } s.lead(open ? 'five' : 'week0');
}

/** Eight taps with a bell; the middle one of the differences is kept. */
export function lagScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); wall(ctx, 0); const end = (): void => ctx.goto('title'); head(s, s.say('lag'), end); const bell = pic(ctx, 'bell4', 0, 90, Z.thing, 2), l = s.say('lagN'); s.panel(0, -130, lengthOf(l, 32) + 60, 70, Z.hud, LIT); s.text(0, -130, l, 32, INK, Z.hud + 1); const got: number[] = []; let t = -1, k = -1, over = false; const dots = Array.from({ length: 8 }, (_, i) => s.dot(-140 + i * 40, -210, 10, '#e4d5b7', Z.hud)); s.busy = true;
  const tap = (): void => { if (over || t < 0.4) return; const near = Math.round(t); got.push(t - near); dots[got.length - 1].kill(); s.dot(-140 + (got.length - 1) * 40, -210, 12, RED, Z.hud + 1); if (got.length < 8) return; over = true; s.busy = false; const m = got.slice().sort((a, b) => a - b), v = Math.round(((m[3] + m[4]) / 2) * 1000); g.lag = Math.max(-150, Math.min(300, v)); save(ctx); const e = s.say('lagE', g.lag); s.panel(0, -300, lengthOf(e, 32) + 60, 70, Z.hud, PAPER); s.text(0, -300, e, 32, INK, Z.hud + 2); void s.wait(1.8).then(end); };
  s.onGround = tap; s.each((dt) => { if (over) return; t += dt; if (Math.floor(t) > k && t >= 0) { k = Math.floor(t); hear(ctx, 'bell4', { volume: 0.7 }); void s.run(0.8, (q) => { bell.angle = 16 * Math.sin(q * Math.PI * 2) * (1 - easeOut(q)); }); } if (ctx.input.pressed('hold')) tap(); });
}
