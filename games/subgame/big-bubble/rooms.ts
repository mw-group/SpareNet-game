// Big Bubble, Little Bubble, the title, the fourteen waters, the pearl shop, the photographs, the last evening.
import type { Actor, Ctx } from '../../../engine/api/core';
import { NAVY, radius, SUN, WHITE } from './art';
import { easeBack, L, mix, Panel, Stage } from './kit';
import { showHelp } from './pieces';
import { load, next, open, PHOTO, store, wares } from './progress';
import { PLACES, PRICE } from './rules';
import { hear, music, tone } from './sounds';
import { ENDING, GUEST, PLACE, SAYS, THING, THING_DOES } from './words';

const rider = (s: Stage, kind: number, x: number, y: number, k: number, layer = L.mark): Actor[] => [s.pic(`guest-${kind}-glad`, x, y, layer, k * 0.92), s.pic('bub-ride', x, y, layer + 1, k * 0.86)];
const drift = (s: Stage, all: Actor[], seed: number, x: number, y: number): void => { s.each(() => { const t = s.ctx.time.now, u = x + 10 * Math.sin(t * 0.5 + seed * 2.1), v = y + 12 * Math.sin(t * 0.7 + seed); for (const a of all) if (a.alive) { a.x = u; a.y = v; } }); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), begun = Object.keys(p.done).length > 0 || Object.keys(p.lost).length > 0;
  s.menu = true; s.first = 'start';
  music(ctx, p.ended ? 'moon' : 'lake');
  s.pic('bg-map', 0, 0, L.back);
  // The frog has just blown the bubble with the name in it.
  const big = s.pic('bub-ride', 0, 330, L.bubble, 2.55), lines = s.say('title').split('\n'), z = Math.min(108, 520 / Math.max(...lines.map((l) => s.wide(l))));
  void s.run(0.7, (k) => { big.scaleX = big.scaleY = 2.55 * easeBack(k); });
  lines.forEach((l, i) => { const y = 330 + (0.5 - i) * z * 1.14, a = s.sign(0, y, l, z, i ? SUN : WHITE, L.hud, NAVY); a.alpha = 0; void s.run(0.35, (k) => { a.alpha = k; }, 0.4 + i * 0.12); });
  const sub = s.say('subtitle'), sz = Math.min(31, 600 / s.wide(sub)); s.sheet(0, 6, s.wide(sub) * sz + 64, 64, L.hud); s.text(0, 6, sub, sz, NAVY, L.hud + 1);
  [[2, -285, 560, 0.62], [7, 290, 590, 0.7], [4, -300, 130, 0.6], [6, 296, 120, 0.62]].forEach(([g, x, y, k], i) => drift(s, rider(s, g, x, y, k), i * 1.7, x, y));
  const frog = s.pic('frog', 0, -150, L.frog, 1.3); let t = 0, was = 0; const small = s.pic('bub-1', 0, 0, L.bubble + 2); small.visible = false;
  s.each((dt) => { t = (t + dt) % 3.4; const n = t < 0.5 ? 0 : t < 1.7 ? Math.min(4, 1 + Math.floor((t - 0.5) / 0.3)) : 0; frog.setImage(s.art.need(n ? 'frog-' + n : 'frog')); if (t < was) small.visible = false; was = t; if (t > 1.7) { small.visible = true; small.setImage(s.art.need('bub-4')); const k = (t - 1.7) / 1.7; small.x = 170 * k; small.y = -80 + 40 * Math.sin(k * 5) + 60 * k; small.scaleX = small.scaleY = 0.5; small.alpha = Math.min(1, 4 * (1 - k)); } });
  s.button(0, -330, 480, 116, begun ? s.say(to < 0 ? 'map' : 'goOn') : s.say('start'), 'red', L.hud, 'start', () => { if (to < 0) ctx.goto('map'); else ctx.goto('play', { n: to }); });
  const more: [string, string][] = begun ? [...(to < 0 ? [] : [['map', 'dark']] as [string, string][]), ['help', 'plain'], ['shop', 'lamp'], ['album', 'green']] : [['help', 'dark']];
  if (more.length === 3) more.push(['night', 'dark']);
  more.forEach(([q, c], i) => s.button(more.length < 2 ? 0 : (i % 2 - 0.5) * 336, -460 - (i >> 1) * 112, more.length < 2 ? 480 : 316, 96, s.say(q), c, L.hud, q, () => { if (q === 'help') showHelp(s, () => { s.first = 'start'; }); else if (q === 'night') ctx.goto('play', { night: true }); else ctx.goto(q); }));
}

const head = (s: Stage, name: string, pearls: number, to: string): Actor => { s.button(-302, 640, 92, 84, '', 'dark', L.hud, 'back', () => s.ctx.goto(to), 'i-back'); s.sheet(-22, 640, 420, 80, L.hud); s.sign(-22, 641, name, Math.min(42, 370 / s.wide(name)), NAVY, L.hud + 1); s.sheet(280, 640, 154, 80, L.hud); s.pic('pearl', 236, 641, L.hud + 1, 0.95); return s.sign(302, 641, String(pearls), 36, NAVY, L.hud + 1); };

export function mapScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p);
  s.menu = true; s.first = 'w' + Math.max(0, to);
  music(ctx); s.pic('bg-map', 0, 0, L.back); head(s, s.say('map'), p.pearls, 'title');
  const spot = (i: number): [number, number] => [((i % 4) - 1.5) * 174, 470 - Math.floor(i / 4) * 236];
  PLACES.forEach((_q, i) => {
    const [x, y] = spot(i), can = open(p, i), a = s.pic(can ? 'spot-' + i : 'spot-shut', x, y, L.water, can ? 0.84 : 0.7);
    if (can) { const name = s.pick(PLACE[i]), f = s.lang === 'en' ? s.fold(name, 24, 168) : name; s.sheet(x, y - 98, 166, f.includes('\n') ? 62 : 42, L.water + 1); s.text(x, y - 98, f, Math.min(25, 152 / Math.max(...f.split('\n').map((l) => s.wide(l)))), NAVY, L.water + 2); s.tappable([a], 'w' + i, 160, 170, () => ctx.goto('play', { n: i })); }
    if (p.done[i] === 2) s.pic('crown', x, y + 76, L.mark, 0.8); else if (p.done[i]) s.pic('pearl', x + 56, y + 52, L.mark, 0.85);
    if (i === to) { const f = s.pic('frog', x - 54, y + 48, L.mark, 0.52); s.each(() => { f.y = y + 48 + 5 * Math.sin(ctx.time.now * 2.4); }); }
  });
  if (p.ended) {
    const [x, y] = [87 + 87, 470 - 3 * 236], a = s.sheet(x, y - 6, 320, 170, L.water, '#1c2a6e'), m = s.pic('pearl', x - 96, y + 18, L.water + 1, 1.5), b = s.sign(x + 40, y + 24, s.say('night'), Math.min(44, 190 / s.wide(s.say('night'))), WHITE, L.water + 1), c = s.text(x, y - 52, s.say('nightBest', p.night), 26, '#cfe0ff', L.water + 1);
    s.tappable([a, m, b, c], 'night', 320, 170, () => { const q = new Panel(s, 620, 500, s.say('night')); s.first = 'play'; q.text(0, 70, s.fold(s.say('nightHow'), 32, 540), 32); q.text(0, -30, s.fold(s.say('nightSame'), 30, 540), 30, 'center', '#e23d6a'); q.button(-145, -160, 260, 100, s.say('back'), 'dark', 'ok', () => q.close()).button(145, -160, 260, 100, s.say('start'), 'red', 'play', () => ctx.goto('play', { night: true })); });
  }
  s.button(-168, -520, 320, 104, s.say('shop'), 'lamp', L.hud, 'shop', () => ctx.goto('shop')); s.button(168, -520, 320, 104, s.say('album'), 'green', L.hud, 'album', () => ctx.goto('album'));
}

export function shopScene(ctx: Ctx, data?: { then?: number }): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true; const left = wares(p).find(([, c]) => c <= p.pearls); s.first = left ? 't' + PRICE.findIndex(([t]) => t === left[0]) : 'go';
  music(ctx); s.pic('bg-map', 0, 0, L.back); const purse = head(s, s.say('shop'), p.pearls, 'map');
  let shown: Actor[] = [];
  const draw = (): void => {
    for (const a of shown) if (a.alive) a.kill(); shown = [];
    PRICE.forEach(([thing, cost], i) => {
      const y = 460 - i * 244, have = !!(p.things & thing), can = p.pearls >= cost, name = s.pick(THING[i]);
      shown.push(s.sheet(0, y, 680, 222, L.water), s.pic('thing-' + i, -248, y, L.water + 1, 1.05), s.sign(65, y + 74, name, Math.min(42, 440 / s.wide(name)), NAVY, L.water + 1));
      let z = 28, f = s.fold(s.pick(THING_DOES[i]), z, 470); if (f.split('\n').length > 2) { z = 26; f = s.fold(s.pick(THING_DOES[i]), z, 490); } shown.push(s.text(65, y + 6, f, z, NAVY, L.water + 1));
      if (have) shown.push(s.sign(65, y - 72, s.say('have'), 34, '#12795f', L.water + 1));
      else { shown.push(s.pic('pearl', -110, y - 70, L.water + 1, 0.95), s.sign(-50, y - 70, String(cost), 40, NAVY, L.water + 1)); if (can) shown.push(...s.button(180, y - 68, 230, 76, s.say('buy'), 'red', L.water + 1, 't' + i, () => { p.pearls -= cost; p.things |= thing; store(ctx, p); purse.setText(String(p.pearls)); hear(ctx, 'buy'); s.fx.burst({ image: s.art.need('spark'), count: 16, speed: [120, 380], life: [0.4, 0.9], size: [40, 8], alpha: [1, 0] }, -248, y); ctx.platform.event('item_buy', { item: i }); s.first = 'go'; draw(); })); else shown.push(s.text(170, y - 70, s.say('poor', cost - p.pearls), 28, '#5f7f9c', L.water + 1)); }
    });
  };
  draw();
  const to = data?.then ?? next(p); s.button(0, -590, 480, 108, s.say(to >= 0 ? 'goOn' : 'back'), 'green', L.hud, 'go', () => { if (to >= 0) ctx.goto('play', { n: to }); else ctx.goto('map'); });
}

export function albumScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true; s.first = 'g0'; music(ctx); s.pic('bg-map', 0, 0, L.back); head(s, s.say('album'), p.pearls, 'map');
  GUEST.forEach((g, i) => {
    const x = (i % 3 - 1) * 230, y = 420 - Math.floor(i / 3) * 316, has = p.photo.includes(i), a = s.sheet(x, y, 214, 296, L.water, has ? '#fffaf0' : '#d5ecf6'), all = [a]; s.sheet(x, y + 34, 186, 200, L.water + 1, has ? '#7fd4f2' : '#a9cfe0');
    if (has) rider(s, i, x, y + 36, 0.9, L.water + 2); else { const b = s.pic('guest-' + i, x, y + 34, L.water + 2, 1.05); b.alpha = 0.55; all.push(b); }
    const name = s.pick(g); s.text(x, y - 90, name, Math.min(27, 190 / s.wide(name)), NAVY, L.water + 2); s.text(x, y - 124, has ? s.say('have') : `${p.row[i]} / ${PHOTO}`, 25, has ? '#12795f' : NAVY, L.water + 2);
    s.tappable(all, 'g' + i, 214, 296, () => { tone(ctx, i % 8 + 1); if (!has) return; const q = new Panel(s, 600, 640, name), t = s.fold(s.pick(SAYS[i]), 34, 500); s.first = 'ok'; q.add(s.sheet(0, 40, 380, 320, L.panel + 1, '#7fd4f2'), ...rider(s, i, 0, 40, 1.35, L.panel + 2)); q.text(0, -160, t, 34); q.button(0, -250, 300, 92, s.say('ok'), 'red', 'ok', () => q.close()); });
  });
  const f = s.fold(s.say('photoHow'), 29, 620); s.sheet(0, -560, 680, f.includes('\n') ? 104 : 72, L.hud); s.text(0, -560, f, 29, NAVY, L.hud + 1);
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; music(ctx, 'moon'); p.ended = true; store(ctx, p);
  s.pic('bg-13', 0, 0, L.back);
  const frog = s.pic('frog', 0, -550, L.frog, 1.1); s.each(() => { frog.scaleY = 1.1 * (1 + 0.014 * Math.sin(ctx.time.now * 2)); });
  // Everyone rises past the moon, one after the other.
  [[-240, 560], [230, 590], [-110, 440], [130, 420], [-270, 330], [270, 330], [-140, 210], [150, 200], [0, 300]].forEach(([x, y], i) => { const all = rider(s, i, x, -800, 0.86); for (const a of all) a.visible = false; void s.run(3.2, (k) => { for (const a of all) { a.visible = true; a.x = x + 30 * Math.sin(k * 5 + i); a.y = mix(-760, y, 1 - (1 - k) * (1 - k)); } }, 0.4 + i * 0.7).then(() => { tone(ctx, i % 8 + 1, 0.5); const t0 = ctx.time.now; s.each(() => { for (const a of all) if (a.alive) { a.y = y + 10 * Math.sin((ctx.time.now - t0) * 0.8); a.x = x + 30 * Math.sin(5 + i); } }); }); });
  s.sheet(0, -150, 650, 240, L.hud); ENDING.forEach((l, i) => { const t = s.pick(l), a = s.text(0, -84 - i * 66, t, Math.min(36, 590 / s.wide(t)), i === 2 ? '#e23d6a' : NAVY, L.hud + 1); a.alpha = 0; void s.run(0.8, (k) => { a.alpha = k; }, 2 + i * 1.8); });
  void s.wait(7).then(async () => { frog.setImage(s.art.need('frog-4')); const b = s.pic('bub-4', 0, -430, L.mark, 0.1); await s.run(1, (k) => { b.scaleX = b.scaleY = k * 114 / radius(4) * 0.86; }); frog.setImage(s.art.need('frog')); void s.run(5, (k) => { b.y = mix(-430, 60, k); frog.y = mix(-550, 60, k * k); frog.layer = L.mark - 1; b.y = Math.max(b.y, frog.y); }); s.first = 'end'; s.button(0, -620, 440, 104, s.say('close'), 'red', L.hud, 'end', () => { music(ctx); ctx.goto('title'); }); });
  ctx.platform.event('game_end', { photos: p.photo.length });
}
