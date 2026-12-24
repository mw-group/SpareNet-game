// Swap or Not, the title, the calendar of three seasons, closing time.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK, TOMATO } from './art';
import { easeBack, easeInOut, L, mix, Stage } from './kit';
import { KINDS, showHelp } from './pieces';
import { begun, key, load, morning, now, store } from './progress';
import { DAYS, order } from './rules';
import { hear, music, tone } from './sounds';
import { ENDING, KEEPER, SEASON } from './words';

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = now(p), old = begun(p), season = to?.season ?? p.at;
  s.menu = true; s.first = 'start'; music(ctx); s.pic('wall-' + season, 0, 0, L.back);
  // The great drum with everything in it
  const K = 1.42, cy = -8; s.pic('drum', 0, cy, L.drum, K); s.pic('glass', 0, cy, L.drum + 4, K);
  const all = KINDS[season].map((k, i) => s.pic('bud-' + k, 0, 0, L.drum + 1 + (i % 3) * 0.5, 1.25));
  s.each(() => { const t = ctx.time.now * 1.5; all.forEach((q, i) => { const w = t + i * 1.05, r = 128 - 40 * Math.max(0, Math.sin(w + 0.6)); q.x = -Math.cos(w) * r; q.y = cy + Math.sin(w) * r; q.angle = w * 57; }); });
  // The name, and two socks that change places over and over
  const lines = s.say('title').split('\n'), z = Math.min(150, 620 / Math.max(...lines.map((l) => s.wide(l)))), bang = s.pic('bang', 0, 482, L.mark, 2.35); bang.scaleY = 1.62;
  lines.forEach((l, i) => { const a = s.sign(i ? 26 : -26, 482 + (0.5 - i) * z * 1.08, l, z, i ? TOMATO : '#ffffff', L.mark + 1, INK); a.angle = 4; void s.run(0.4, (k) => { a.scaleX = a.scaleY = easeBack(k); }, i * 0.18); });
  const u = s.pic('sock-' + KINDS[season][0], 0, 0, L.mark + 2, 0.95), v = s.pic('sock-' + KINDS[season][1], 0, 0, L.mark + 2, 0.95);
  s.each(() => { const t = ctx.time.now % 3.2, k = t < 0.35 ? easeInOut(t / 0.35) : t < 1.6 ? 1 : t < 1.95 ? 1 - easeInOut((t - 1.6) / 0.35) : 0, h = Math.sin(k * Math.PI) * 46; u.x = mix(-190, 190, k); v.x = mix(190, -190, k); u.y = 206 + h; v.y = 206 - h; u.angle = -h * 0.3; v.angle = h * 0.3; });
  // The woman of the shop
  s.pic('who-0', -222, -262, L.mark + 3, 1.05); const line = s.fold(s.pick(KEEPER[(p.day[0] + p.day[1] + p.day[2]) % 3]), 31, 350); s.speech(410, 150, -140, L.mark + 3, 122, -232); s.text(122, -210, line, 31, INK, L.mark + 4);
  const sub = s.say('subtitle'), zs = Math.min(32, 600 / s.wide(sub)); s.sheet(0, -402, 690, 64, L.hud, '#ffe28a'); s.text(0, -402, sub, zs, INK, L.hud + 1);
  s.button(0, -502, 560, 112, old ? s.say(to ? 'goOn' : 'calendar') : s.say('start'), 'red', L.hud, 'start', () => { if (to) ctx.goto('play', to); else ctx.goto('calendar', {}); });
  if (old && to) { s.button(-144, -616, 272, 88, s.say('calendar'), 'dark', L.hud, 'calendar', () => ctx.goto('calendar', { season: season })); s.button(144, -616, 272, 88, s.say('help'), 'green', L.hud, 'help', () => showHelp(s, () => { s.first = 'start'; })); }
  else s.button(0, -616, 400, 88, s.say('help'), 'green', L.hud, 'help', () => showHelp(s, () => { s.first = 'start'; }));
}

export function calendarScene(ctx: Ctx, data?: { season?: number }): void {
  const s = new Stage(ctx), p = load(ctx), n = data?.season ?? now(p)?.season ?? p.at, to = p.day[n];
  s.menu = true; s.first = 'd' + Math.min(DAYS - 1, to); music(ctx); s.pic('wall-' + n, 0, 0, L.back);
  s.button(-302, 640, 92, 80, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back'); const all = p.ended[0];
  if (all) SEASON.forEach((q, i) => { const name = s.pick(q); s.button(-128 + i * 186, 640, 172, 80, name, i === n ? 'red' : 'dark', L.hud, 't' + i, () => { if (i !== n) ctx.goto('calendar', { season: i }); }); });
  else { s.sheet(62, 640, 560, 76, L.hud, TOMATO); s.sign(62, 641, `${s.pick(SEASON[n])}  ${p.gold.filter((g) => g.startsWith(n + '-')).length} / ${DAYS}`, 42, CREAM, L.hud + 1, INK); }
  for (let i = 0; i < 15; i++) {
    const x = (i % 3 - 1) * 232, y = 486 - Math.floor(i / 3) * 184, done = i < DAYS && i < to, here = i === to, gold = p.gold.includes(key(n, i));
    if (i === DAYS) { s.sheet(x, y, 212, 164, L.water, '#cfeef0'); const r = s.say('record', p.rope).split('\n'); s.text(x, y + 38, r[0], Math.min(27, 190 / s.wide(r[0])), INK, L.water + 1); s.sign(x, y - 22, r[1], Math.min(60, 180 / s.wide(r[1])), TOMATO, L.water + 1, INK); continue; }
    const card = s.sheet(x, y, 212, 164, L.water, gold ? '#ffe14d' : here ? '#ffffff' : done ? CREAM : '#b9b2c4'), parts: Actor[] = [card, s.sign(x - 72, y + 50, String(i + 1), 40, done || here ? INK : '#4a4460', L.water + 1)];
    if (done || here) { parts.push(s.pic(`who-${i + 1}${done ? '-glad' : ''}`, x + 36, y + 14, L.water + 1, 0.48)); const t = done ? `${p.best[key(n, i)]?.[0] ?? 0}/${order(n, i)}` : String(order(n, i)); parts.push(s.sign(x - 46, y - 56, t, 34, INK, L.water + 2, CREAM)); if (gold) parts.push(s.pic('star', x + 82, y - 52, L.water + 2, 0.95)); s.tappable(parts, 'd' + i, 212, 164, () => ctx.goto('play', { season: n, day: i })); }
    if (here) { const h = s.pic('hand', x - 74, y - 8, L.mark, 0.8); s.each(() => { h.x = x - 78 + 6 * Math.sin(ctx.time.now * 3); }); }
  }
  // The shelf, with what is on it this morning
  const has = morning(p, n, Math.min(DAYS - 1, to)).shelf; s.sheet(0, -520, 690, 176, L.water, '#c98a4e');
  for (let r = 0; r < 2; r++) ctx.world.spawn({ x: 0, y: -524 - r * 74, layer: L.water + 1, shape: { kind: 'rect', width: 650, height: 8, color: INK, radius: 3 } });
  for (let i = 0; i < Math.min(20, has); i++) s.pic('roll-' + KINDS[n][(i * 5 + 1) % (to < 5 ? 3 : 6)], -292 + (i % 10) * 65, -486 - Math.floor(i / 10) * 74, L.water + 2, 0.72);
  if (!has) s.text(0, -486, s.say('howGold'), Math.min(30, 640 / s.wide(s.say('howGold'))), CREAM, L.water + 2);
  s.button(0, -656, 480, 72, to < DAYS ? s.say('goOn') : s.say('back'), 'red', L.hud, 'go', () => { if (to < DAYS) ctx.goto('play', { season: n, day: to }); else ctx.goto('title'); });
}

export function endScene(ctx: Ctx, data?: { season?: number }): void {
  const s = new Stage(ctx), n = data?.season ?? 0, p = load(ctx); s.menu = true; music(ctx); p.ended[n] = true; store(ctx, p); s.pic('wall-' + n, 0, 0, L.back);
  const drum = s.pic('drum', 0, 470, L.drum, 0.95); s.pic('glass', 0, 470, L.drum + 4, 0.95); const inside = KINDS[n].map((k, i) => s.pic('bud-' + k, 0, 0, L.drum + 1, 0.85 + (i % 2) * 0.05)); void drum;
  // The drum runs out
  let w = 0, v = 3; s.each((dt) => { v = Math.max(0, v - dt * 0.5); w += v * dt; inside.forEach((q, i) => { const u = w + i * 1.05, low = 1 - Math.min(1, v), x = -Math.cos(u) * 84, y = Math.sin(u) * 84; q.x = mix(x, (i - 2.5) * 30, low); q.y = 470 + mix(y, -72 + (i % 2) * 26, low); q.angle = u * 57 * (1 - low); }); });
  // Everyone comes for their socks
  for (let i = 1; i < 15; i++) { const r = Math.floor((i - 1) / 5), c = (i - 1) % 5, x = (c - (r === 2 ? 1.5 : 2)) * 142, y = 170 - r * 150, a = s.pic(`who-${i}-glad`, x, y, L.water + r * 3, 0.66), o = s.pic('roll-' + KINDS[n][i % 6], x + 34, y - 62, L.water + r * 3 + 1, 0.6); a.visible = o.visible = false; void s.run(0.35, (k) => { a.visible = o.visible = true; const q = easeBack(k); a.scaleX = a.scaleY = 0.66 * q; o.scaleX = o.scaleY = 0.6 * q; }, 0.5 + i * 0.3).then(() => { tone(ctx, (i - 1) % 10 + 1, 0.4); }); }
  s.sheet(0, -430, 680, 250, L.hud); ENDING[n].forEach((l, i) => { const t = s.pick(l), a = s.text(0, -358 - i * 70, t, Math.min(38, 620 / s.wide(t)), i === 2 ? '#b8261f' : INK, L.hud + 1); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 2 + i * 1.5); });
  void s.wait(6).then(() => { if (n === 2) { const o = s.pic('sock-11', 250, -290, L.top, 0.9); void s.run(0.5, (k) => { o.scaleX = o.scaleY = 0.9 * easeBack(k); }); } hear(ctx, 'gold', { volume: 0.6 }); s.first = 'end'; s.button(0, -628, 460, 100, s.say('close'), 'red', L.hud, 'end', () => ctx.goto('calendar', { season: n })); });
  ctx.platform.event('game_end', { season: n + 1, gold: p.gold.length, run: p.rope });
}
