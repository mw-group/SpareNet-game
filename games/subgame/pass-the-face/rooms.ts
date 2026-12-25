// Pass the Face On: the station (title), the shop, the notebook, the market, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, GREEN, INK, MUSTARD, RED } from './art';
import { FaceView, person } from './face';
import { clamp, easeBack, L, Stage } from './kit';
import { nameOf, showHelp, villager } from './pieces';
import { PLAIN, rain, toast } from './play';
import { canBuy, finished, load, price, PRICE, STATION, store, type Progress } from './progress';
import { CASES, dice, KINDS, PARTS, VILLAGERS } from './rules';
import { hear, music } from './sounds';
import { ENDING, OWNERS, THINGS, TOOLS, UMBRELLA } from './words';

const purse = (s: Stage, p: Progress): void => { s.sheet(230, 634, 220, 84, L.hud); s.pic('coin', 165, 634, L.hud + 1, 0.95); s.sign(252, 636, String(p.coins), 44, INK, L.hud + 1); };
const headline = (s: Stage, w: string): void => { s.sheet(-60, 634, 330, 84, L.hud); s.sign(-60, 636, w, Math.min(44, 290 / s.wide(w)), RED, L.hud + 1); };
export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = 'solo'; music(ctx); s.pic('bg-station', 0, 0, L.back); rain(s, L.back + 2, 26);
  const lines = s.say('title').split('\n'), z = Math.min(lines.length > 1 ? 118 : 190, 640 / Math.max(...lines.map((l) => s.wide(l)))), y0 = lines.length > 1 ? 560 : 510; lines.forEach((l, i) => { const a = s.sign(0, y0 - i * z * 1.05, l, z, i ? MUSTARD : CREAM, L.hud, INK); void s.run(0.4, (k) => { a.scaleX = a.scaleY = 0.85 + 0.15 * easeBack(k); }, i * 0.12); });
  // One face that everybody remembers a little differently.
  const r = dice(Math.floor(ctx.time.now * 10) + p.tries + 5), v = new FaceView(s, 0, 175, 0.82, L.plate, p.look ?? [1, 3, 4, 3, 3, 3, 3, 0], { coat: 0 }); s.pic('umb-' + Math.min(13, p.done), 235, 165, L.plate + 1, 1.05).angle = -8; let t = 1.4; s.each((dt) => { t -= dt; if (t > 0) return; t = 0.75; const q = Math.floor(r() * PARTS), f = [...v.face]; f[q] = clamp(f[q] + (r() < 0.5 ? -1 : 1), 0, KINDS - 1); if (f[q] === v.face[q]) f[q] = clamp(f[q] + (f[q] ? -1 : 1), 0, 5); v.show(f); v.hop(q); });
  const sub = s.say('subtitle'), sz = Math.min(30, 640 / s.wide(sub)), en = s.lang === 'en'; s.sheet(0, -72, 690, en ? 84 : 66, L.plate + 3); s.text(0, -72, en ? s.fold(sub, 29, 620) : sub, en ? 29 : sz, INK, L.plate + 4);
  const big = (y: number, key: string, kind: string, note: string, fn: () => void): void => { s.button(0, y, 560, 128, s.say(key), kind, L.hud, key, fn); s.sheet(150, y - 66, Math.round(s.wide(note) * 25 + 44), 44, L.hud + 1, '#fff6df'); s.text(150, y - 66, note, 25, INK, L.hud + 2); };
  big(-186, 'solo', 'red', finished(p) ? s.say('mix') : p.done ? `${s.pick(UMBRELLA[p.done].name)}  ${p.done + 1}/14` : s.say('soloSub'), () => ctx.goto(p.me ? 'play' : 'me')); big(-346, 'party', 'blue', s.say('partySub'), () => ctx.goto('party'));
  const row: [string, string, () => void][] = p.done ? [['book', 'green', () => ctx.goto('book')], ['shop', 'mustard', () => ctx.goto('shop')], ['village', 'brown', () => ctx.goto('village')]] : []; row.forEach(([k, kind, fn], i) => { s.button((i - 1) * 226, -492, 212, 96, s.say(k), kind, L.hud, k, fn); if (k === 'shop' && canBuy(p)) { const c = s.pic('coin', (i - 1) * 226 + 92, -452, L.hud + 2, 0.8); s.each(() => { c.angle = Math.sin(ctx.time.now * 2) * 12; }); } }); s.button(0, p.done ? -604 : -500, 300, 88, s.say('help'), 'brown', L.hud, 'help', () => showHelp(s, () => { s.first = 'solo'; }));
}
export function shopScene(ctx: Ctx, data?: { got?: number }): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = data?.got === undefined ? 'back' : 't' + data.got; music(ctx); s.pic('bg-desk', 0, 0, L.back); s.button(-306, 634, 90, 84, '', 'brown', L.hud, 'back', () => ctx.goto('title'), 'i-back'); headline(s, s.say('shop')); purse(s, p); if (data?.got !== undefined) hear(ctx, 'buy');
  TOOLS.forEach((q, i) => {
    const y = 430 - i * 268, v = p.up[i], last = v >= PRICE[i].length, c = price(p, i); s.sheet(0, y, 690, 250, L.plate); s.pic(['i-frame', 'i-book', 'i-tea'][i], -262, y + 24, L.plate + 1, 1.6); const nm = s.pick(q.name); s.sign(-50, y + 76, nm, Math.min(42, 300 / s.wide(nm)), RED, L.plate + 1);
    PRICE[i].forEach((_, j) => { ctx.world.spawn({ x: -262 + (j - (PRICE[i].length - 1) / 2) * 34, y: y - 78, layer: L.plate + 1, shape: { kind: 'circle', radius: 11, color: j < v ? GREEN : '#d9bd8a' } }); }); s.text(56, y - 14, s.fold(s.pick(q.steps[Math.min(v, PRICE[i].length - 1)]), 28, 480), 28, INK, L.plate + 1);
    if (last) s.text(200, y - 84, s.say('full'), 32, GREEN, L.plate + 1); else s.button(210, y - 82, 220, 80, String(c), p.coins >= c ? 'red' : 'off', L.plate + 1, 't' + i, () => { if (p.coins < c) { hear(ctx, 'nope'); return; } p.coins -= c; p.up[i]++; store(ctx, p); ctx.platform.event('upgrade', { tool: i, level: p.up[i] }); ctx.goto('shop', { got: i }); }, 'coin');
  });
  const y = -392, n = p.station; s.sheet(0, y, 690, 270, L.plate, '#e6dcb0'); s.sign(0, y + 98, s.say('station'), 38, GREEN, L.plate + 1); THINGS.forEach((q, i) => { const x = (i - 1.5) * 164, a = s.pic(['bench', 'rack', 'stove', 'box'][i], x, y + 14, L.plate + 1, 0.44); a.alpha = i < n ? 1 : i === n ? 0.6 : 0.25; const w = s.pick(q); s.text(x, y - 46, w, Math.min(26, 150 / s.wide(w)), INK, L.plate + 1); if (i < n) s.pic('tick', x + 50, y + 44, L.plate + 2, 0.8); });
  if (n < 4) s.button(0, y - 102, 240, 74, String(STATION), p.coins >= STATION ? 'red' : 'off', L.plate + 1, 't3', () => { if (p.coins < STATION) { hear(ctx, 'nope'); return; } p.coins -= STATION; p.station++; store(ctx, p); ctx.goto('shop', { got: 3 }); }, 'coin');
}
export function bookScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = 'v0'; music(ctx); s.pic('bg-desk', 0, 0, L.back); s.button(-306, 634, 90, 84, '', 'brown', L.hud, 'back', () => ctx.goto('title'), 'i-back'); headline(s, s.say('book'));
  VILLAGERS.forEach((v, i) => { const x = (i % 3 - 1) * 230, y = 420 - Math.floor(i / 3) * 268, met = !!p.old[v.id], b = s.sheet(x, y, 214, 250, L.plate, met ? CREAM : '#c9a878'); if (!met) { s.sign(x, y, '?', 80, '#a88455', L.plate + 1); return; } person(s, i, x, y + 34, 0.4, L.plate + 1); const nm = nameOf(s, i), k = (p.marks[v.id] ?? []).filter((m) => m).length; s.text(x, y - 92, nm, Math.min(28, 196 / s.wide(nm)), INK, L.plate + 2); if (k) { s.sheet(x + 82, y + 98, 48, 44, L.plate + 2, MUSTARD); s.text(x + 82, y + 98, String(k), 28, INK, L.plate + 3); } s.tappable([b], 'v' + i, 214, 250, () => villager(s, p, { who: i, done: () => { ctx.goto('book'); } })); });
}
/** The market: everybody who got an umbrella back walks here. */
export function villageScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = 'back'; music(ctx); s.pic('bg-village', 0, 0, L.back); s.button(-306, 634, 90, 84, '', 'brown', L.hud, 'back', () => ctx.goto('title'), 'i-back'); headline(s, s.say('village')); s.button(240, 634, 210, 84, s.say('self'), 'blue', L.hud, 'self', () => ctx.goto('me', { again: true })); let box: Actor[] = [];
  const say = (i: number, y: number): void => { for (const a of box) if (a.alive) a.kill(); const w = s.fold(s.pick(OWNERS[i]), 30, 600); hear(ctx, 'swap2'); const yy = clamp(y - 128, -640, 400); box = [s.sheet(0, yy, 680, 100, L.hud + 2, '#fff6df'), s.text(0, yy, w, 30, INK, L.hud + 3)]; };
  for (let i = 0; i < 14; i++) { const f = i === 13 && p.done > 13 ? p.look ?? p.me : p.people[i], x = (i % 4 - 1.5) * 172 + (i > 11 ? 172 : 0), y = 290 - Math.floor(i / 4) * 212; if (!f) { s.pic('umb-' + i, x, y - 16, L.plate, 0.5).alpha = 0.4; continue; } const b = s.sheet(x, y, 158, 196, L.plate, '#f3dcae'), v = new FaceView(s, x, y + 8, 0.33, L.plate + 1, f, { coat: (i * 5) % 12 }), at = i * 0.7; s.each(() => { v.move(x, y + 8 + Math.max(0, Math.sin(ctx.time.now * 2.2 + at)) * 6); }); s.pic('umb-' + i, x + 52, y - 70, L.plate + 2, 0.24); s.tappable([b], 'o' + i, 158, 196, () => say(i, y)); }
  ['bench', 'rack', 'stove', 'box'].forEach((n, i) => { if (i < p.station) s.pic(n, (i - 1.5) * 176, -565, L.plate, 0.5); }); if (!p.done) toast(s, s.say('noOld'));
}
export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; p.ended = true; store(ctx, p); music(ctx); hear(ctx, 'grand'); s.pic('bg-village', 0, 0, L.back); for (let i = 0; i < CASES.length; i++) { const x = (i % 5 - 2) * 138 + (i > 9 ? 69 : 0), y = 560 - Math.floor(i / 5) * 150, a = s.pic('umb-' + i, x, y + 500, L.plate, 0.66); void s.run(0.8, (k) => { a.y = y + 500 * (1 - easeBack(k) * 0.999); a.angle = Math.sin(k * 9 + i) * 10 * (1 - k); }, 0.3 + i * 0.13); }
  const v = new FaceView(s, 0, 10, 0.8, L.plate + 1, p.me ?? PLAIN, { coat: 4 }); void v; s.sheet(0, -345, 690, 240, L.hud); ENDING.forEach((q, i) => { const w = s.fold(s.pick(q), 32, 630), a = s.text(0, -270 - i * 66 - (i === 2 ? 14 : 0), w, 32, i === 2 ? RED : INK, L.hud + 1); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 2 + i * 1.3); });
  void s.wait(5.4).then(() => { s.first = 'home'; s.button(0, -560, 420, 116, s.say('home'), 'red', L.hud, 'home', () => ctx.goto('title')); }); ctx.platform.event('game_end', { tries: p.tries });
}
