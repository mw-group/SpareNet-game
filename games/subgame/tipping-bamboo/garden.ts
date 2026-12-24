// The garden from above, where all finished corners go on by themselves; what the moss is exchanged for; the tea room.

import type { Actor, Ctx } from '../../../engine/api/core';
import { COURSE, forget, pic, ready, SEASONS, SPOT } from './art';
import { leaveCorner } from './corner';
import { AMBER, CREAM, easeOut, H, Heap, INK, PALE, Stage, wrap, Z, type Button } from './kit';
import { at as partAt, Flow, GOODS, open, settled, WAYS } from './rules';
import { hear } from './sounds';
import { buy, count, grow, has, load, rate, returned, save, toneOf, type Saved } from './state';
import { CORNERS, GOOD, GUESTS } from './words';

export const today = (): number => Math.floor((Date.now() / 60000 - new Date().getTimezoneOffset()) / 1440);
const settle = (ctx: Ctx, s: Stage, then: () => void): void => {
  const cloth = s.box(0, 0, 2400, 2400, '#1d2a22', Z.top + 5);
  void s.wait(0.05).then(() => { then(); void s.run(0.6, (k) => { cloth.alpha = 1 - k; }).then(() => cloth.kill()); });
};
/** The ground for a season; the ones not shown are given back. */
function ground(ctx: Ctx, g: Saved): Actor { for (const q of SEASONS) if (q !== g.season) forget(ctx, 'map-' + q); leaveCorner(ctx); return pic(ctx, 'map-' + g.season, 0, 0, Z.back); }
function dark(s: Stage, g: Saved): void { if (g.night) s.box(0, 0, 1200, 1800, '#0a1530', Z.far).alpha = 0.55; }
/** Leaves, snow or the light of an evening, a little now and then. */
function air(s: Stage, g: Saved): void {
  let wait = 0;
  s.each((dt) => {
    wait -= dt; if (wait > 0) return;
    const x = s.ctx.random.range(-380, 380);
    if (g.night) { wait = 0.7; s.fx.burst({ look: 'soft', count: 1, life: [3, 5], speed: [6, 20], size: [15, 9], color: '#e8f0a0', alpha: [0, 0.8, 0.3, 0.8, 0], glow: true }, x, s.ctx.random.range(-520, 460)); }
    else if (g.season === 'maple') { wait = 0.8; s.fx.burst({ look: 'leaf', count: 1, life: [6, 9], speed: [50, 90], angle: -80, spread: 40, size: [22, 18], color: ['#c4502a', '#d98d3a'], pickColor: true, alpha: [0, 1, 1, 0], spin: [30, 90] }, x, H / 2 + 20); }
    else if (g.season === 'snow') { wait = 0.16; s.fx.burst({ look: 'soft', count: 1, life: [7, 11], speed: [50, 90], angle: -90, spread: 30, size: [11, 9], color: '#ffffff', alpha: [0, 0.9, 0.9, 0] }, x, H / 2 + 20); }
    else wait = 9;
  });
}

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx);
  settle(ctx, s, () => {
    ground(ctx, g); dark(s, g); air(s, g);
    s.box(0, 0, 1200, 1800, '#121b14', Z.far + 1).alpha = 0.34;
    ctx.audio.loop(g.night ? 'night' : 'day', { volume: 0.4 });
    s.sign(0, 372, s.say('title'), s.lang === 'en' ? 52 : 88, CREAM, Z.hud); s.text(0, 288, s.say('tagline'), 27, CREAM, Z.hud);
    // One bamboo that fills, tips, and starts again: the whole game in one picture.
    const glow = pic(ctx, 'glow', 60, -196, Z.thing, 3.4); glow.alpha = 0.35;
    pic(ctx, 'pipe', -40, 176, Z.tree + 2, 1.7); pic(ctx, 'knock', -190, -76, Z.tree, 1.5); pic(ctx, 'legs', -78, -50, Z.tree, 1.75); pic(ctx, 'bowl', 44, -206, Z.tree, 1.9);
    const tube = pic(ctx, 'tube8', -78, 0, Z.tree + 1, 1.75); let t = 2, second = 0; tube.angle = 15;
    ready(ctx, 'drop'); ready(ctx, 'stream'); ready(ctx, 'ring');
    s.each((dt) => {
      const was = t; t += dt; second += dt;
      if (second > 1) { second = 0; const d = pic(ctx, 'drop', 27, 160, Z.tree, 1.4); void s.run(0.22, (k) => { d.y = 160 - 140 * k * k; }).then(() => d.kill()); hear(ctx, 'drip', { volume: 0.14 }); }
      if (t > 6) t = 0;
      if (was > t) { hear(ctx, 'pour', { volume: 0.12 }); const a = pic(ctx, 'stream', 44, -60, Z.water, 1); a.scaleX = 1.7; void s.run(0.5, (k) => { a.scaleY = 1.75 * (1 - k * k); a.y = -90 - 70 * k * k; }, 0.12).then(() => a.kill()); void s.wait(0.32).then(() => { hear(ctx, 'bowl', { volume: 0.4, rate: 0.5 }); for (let i = 0; i < 3; i++) { const r = pic(ctx, 'ring', 44, -190, Z.tree + 1, 1); r.alpha = 0; void s.run(1.6, (k) => { r.scaleX = r.scaleY = 0.4 + 1.5 * easeOut(k); r.alpha = 0.8 * (1 - k); }, i * 0.3).then(() => r.kill()); } s.fx.burst('splash', 44, -180, { scale: 0.5, color: PALE }); }); }
      tube.angle = t < 0.16 ? 4 - 37 * (t / 0.16) ** 2 : t < 0.5 ? -33 : t < 0.68 ? -33 + 48 * ((t - 0.5) / 0.18) ** 2 : t < 0.82 ? 15 - Math.sin(((t - 0.68) / 0.14) * Math.PI) * 4 : 15 - 11 * ((t - 0.82) / 5.2);
      if (was < 0.68 && t >= 0.68) hear(ctx, 'knock', { volume: 0.55, rate: 0.82 });
    });
    s.button({ x: 0, y: -424, w: 420, h: 96, label: s.say('start'), main: true, size: 34, layer: Z.hud, tag: 'start', go: () => (g.done[0] ? ctx.goto('garden') : ctx.goto('corner', { corner: 0 })) });
    s.lead('start');
  });
}

export function gardenScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), away = returned(g);
  ctx.platform.mayLeave(true);
  settle(ctx, s, () => {
    ground(ctx, g); dark(s, g); air(s, g); ctx.audio.loop(g.night ? 'night' : 'day', { volume: g.season === 'snow' ? 0.22 : 0.4 });
    for (const n of ['ring', 'glow']) ready(ctx, n);
    const may = open(g.done), n = count(g);
    g.done.forEach((done, i) => {
      const { x, y } = SPOT(i);
      pic(ctx, done ? 'spot-done' : may[i] ? 'spot-open' : 'spot-shut', x, y, Z.thing + i * 0.01, may[i] ? 0.95 : 0.8);
      if (may[i]) s.text(x, y - 48, s.line(CORNERS[i].name), s.lang === 'en' ? 18 : 21, done ? '#e3e8c8' : CREAM, Z.hud);
      if (!done && may[i]) { const a = pic(ctx, 'glow', x, y + 4, Z.thing + 1, 0.8); s.each(() => { a.alpha = 0.45 + 0.3 * Math.sin(ctx.time.now * 1.6 + i); }); }
      s.spot({ x: x, y: y - 8, w: 150, h: 118, layer: Z.thing, tag: done ? 'done' : may[i] ? 'open' : '', alive: () => true, go: () => { if (may[i]) { hear(ctx, 'tap'); ctx.goto('corner', { corner: i }); } else { hear(ctx, 'nope', { volume: 0.4 }); s.float(x, y + 30, s.say('locked'), 23, AMBER); } } });
    });
    if (g.night && has(g, 'lamp')) for (const [x, y] of [[-318, 508], [316, -404], [-322, -330]]) { pic(ctx, 'lantern', x, y, Z.thing + 2, 0.8); const l = pic(ctx, 'glow', x, y + 22, Z.thing + 3, 1.6); l.alpha = 0.8; }
    else if (has(g, 'lamp')) for (const [x, y] of [[-318, 508], [316, -404], [-322, -330]]) pic(ctx, 'lantern', x, y, Z.thing + 2, 0.8);
    // Two carp follow the stream and turn when the slowest bowl rings.
    const koi: { a: Actor; at: number; way: number }[] = has(g, 'koi') ? [0, 1].map((k) => ({ a: pic(ctx, 'koi', 0, 0, Z.thing - 1, 0.55), at: 30 + k * 60, way: k ? -1 : 1 })) : [];
    s.each((dt) => { for (const f of koi) { f.at += f.way * dt * 1.3; if (f.at < 8 || f.at > COURSE.length - 20) { f.way *= -1; f.at = Math.max(8, Math.min(COURSE.length - 20, f.at)); } const i = Math.floor(f.at), k = f.at - i, p = COURSE[i], q = COURSE[i + 1]; f.a.x = p.x + (q.x - p.x) * k; f.a.y = p.y + (q.y - p.y) * k; const to = (Math.atan2((q.y - p.y) * f.way, (q.x - p.x) * f.way) * 180) / Math.PI; let d = to - f.a.angle; d -= Math.round(d / 360) * 360; f.a.angle += d * Math.min(1, dt * 4); } });
    let slow = { corner: -1, way: '', every: 0 };
    g.done.forEach((v, i) => { if (v) for (const [w, b] of Object.entries(settled(g.trees[i], 400))) if (b && b.every > slow.every) slow = { corner: i, way: w, every: b.every }; });

    const moss = s.text(-330, 596, '', 34, CREAM, Z.hud, { align: 'left', font: 'title', room: 380 }); let shown = -1;
    s.text(-330, 556, s.say('perMin', Math.round(rate(g) * 60)), 21, '#d5dfb0', Z.hud, { align: 'left' });
    // Everything that runs is heard, each corner from its own place, and never more than a few at once.
    let budget = 0;
    s.each((dt) => {
      budget = Math.min(4, budget + dt * 6);
      for (const r of grow(ctx, g, dt)) {
        const { x, y } = SPOT(r.corner);
        if (r.kind === 'ring') {
          const t = g.trees[r.corner], p = partAt(t, r.way), late = ctx.random.next() * 0.25;
          const a = pic(ctx, 'ring', x + 6, y + 4, Z.thing + 2, 0.5); a.alpha = 0; void s.run(1.6, (k) => { a.scaleX = a.scaleY = 0.4 + 1.4 * easeOut(k); a.alpha = 0.85 * (1 - k); }, late).then(() => a.kill());
          if (budget >= 1) { budget--; void s.wait(late).then(() => hear(ctx, 'bowl', { volume: 0.1 + r.m * 0.02, rate: toneOf(r.m, p?.note, p?.soft) })); }
          if (r.corner === slow.corner && r.way === slow.way) for (const f of koi) f.way *= -1;
        } else if (budget >= 2.5) { budget--; hear(ctx, 'knock', { volume: 0.12, rate: 1.1 }); }
      }
      const m = Math.floor(g.moss); if (m !== shown) { shown = m; const v = s.say('moss', m); moss.setText(v); }
    });
    // Who wrote the wishes comes to sit.
    if (has(g, 'chairs')) {
      const who = [0, 1, 2].sort((a, b) => ((a + today()) % 3) - ((b + today()) % 3)).slice(0, 2);
      who.forEach((w, k) => {
        const x = k ? 128 : -210, y = -452; pic(ctx, 'chair', x, y, Z.thing + 3, 0.95); pic(ctx, 'guest' + w, x, y + 48, Z.thing + 4, 0.72); let said = 0, bubble: Heap | null = null;
        s.spot({ x: x, y: y + 34, w: 130, h: 150, layer: Z.thing + 4, tag: 'guest', alive: () => true, go: () => {
          bubble?.clear(); const h = (bubble = new Heap()), t = wrap(s.line(GUESTS[w][said++ % GUESTS[w].length]), 25, 400), rows = t.split('\n').length; hear(ctx, 'tap', { volume: 0.4 });
          h.add(s.panel(k ? 60 : -80, y + 168, 460, 44 + rows * 34, Z.hud + 3)); h.add(s.text(k ? 60 : -80, y + 168, t, 25, INK, Z.hud + 4)); void s.wait(5).then(() => h.clear());
        } });
      });
    }
    // ───────── the lower edge ─────────
    const below: { label: string; tag: string; go: () => void }[] = [{ label: s.say('goods'), tag: 'goods', go: () => ctx.goto('goods') }];
    if (n >= 6) below.push({ label: s.say('day'), tag: 'day', go: () => ctx.goto('corner', { day: today() }) });
    if (n >= 12) below.push({ label: s.say('free'), tag: 'free', go: () => ctx.goto('corner', { free: true }) });
    if (has(g, 'tea')) below.push({ label: s.say('tea'), tag: 'tea', go: () => ctx.goto('tea') });
    const w = Math.min(330, 690 / below.length - 8);
    below.forEach((b, i) => s.button({ x: (i - (below.length - 1) / 2) * (w + 8), y: -582, w: w, h: 80, label: b.label, size: 25, main: i === 0 && GOODS.some((v) => !has(g, v.id) && g.moss >= v.cost), layer: Z.hud, tag: b.tag, go: b.go }));
    s.button({ x: 288, y: 588, w: 120, h: 62, label: s.say('photo'), size: 23, layer: Z.hud, tag: 'photo', go: () => { void ctx.platform.photo({ name: 'garden' }); } });
    s.onBack = () => { save(ctx); ctx.goto('title'); };
    s.lead(n < 24 ? 'open' : 'goods');
    if ((data as { all?: boolean } | undefined)?.all) void s.ask(s.say('sound'), s.say('stone'), [s.say('shut')]);
    else if (away > 0) { hear(ctx, 'grow', { volume: 0.8 }); void s.ask(s.say('moss', '+' + away), s.say('back'), [s.say('shut')]); }
  });
}

/** Twelve things that are had for moss: a shelf with a thing on every board. */
export function goodsScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap();
  ctx.platform.mayLeave(true); ctx.audio.loop(g.night ? 'night' : 'day', { volume: 0.25 });
  settle(ctx, s, () => {
    ground(ctx, g); s.box(0, 0, 1200, 1800, '#18211ad8', Z.far);
    s.sign(30, 588, s.say('goods'), 40, CREAM, Z.hud); s.button({ x: -300, y: 588, w: 84, h: 64, label: '<', size: 34, layer: Z.hud, tag: 'back', go: () => ctx.goto('garden') }); s.onBack = () => ctx.goto('garden');
    const moss = s.text(0, 532, '', 27, '#d5dfb0', Z.hud); let shown = -1;
    s.each((dt) => { grow(ctx, g, dt); const m = Math.floor(g.moss); if (m !== shown) { shown = m; moss.setText(`${s.say('moss', m)} · ${s.say('perMin', Math.round(rate(g) * 60))}`); if (s.deep === 0 && GOODS.some((v) => !has(g, v.id) && m >= v.cost && !could.has(v.id))) draw(); } });
    const could = new Set<string>();
    const draw = (): void => {
      h.clear(); could.clear();
      GOODS.forEach((v, i) => {
        const y = 466 - i * 92, own = has(g, v.id), can = g.moss >= v.cost, w = GOOD[v.id]; if (can) could.add(v.id);
        h.add(s.box(0, y, 690, 84, own ? '#4b5b36' : '#2d382e', Z.hud, 10)); h.add(s.box(0, y - 43, 690, 4, '#6a5238', Z.hud + 1));
        h.add(s.text(-326, y + 17, s.line(w.name), 27, own ? CREAM : '#dcd6c0', Z.hud + 1, { align: 'left' }));
        const t = s.line(w.text), size = Math.min(20, 470 / Math.max(1, [...t].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.5), 0)));
        h.add(s.text(-326, y - 17, t, Math.max(15.5, size), '#b9c0a4', Z.hud + 1, { align: 'left' }));
        const season = v.id === 'maple' || v.id === 'snow', on = season ? g.season === v.id : g.night;
        if (!own) h.add(s.button({ x: 268, y: y, w: 140, h: 64, label: String(v.cost), main: can, off: !can, size: 27, layer: Z.hud + 2, tag: can ? 'buy' : 'dear', go: () => { if (buy(ctx, g, v.id)) { ctx.platform.event('buy', { what: v.id }); hear(ctx, 'solved', { volume: 0.5 }); s.fx.burst({ look: 'leaf', count: 18, life: [0.7, 1.4], speed: [60, 190], drag: 2, size: [15, 5], color: ['#9bb657', '#c9d68c'], pickColor: true, alpha: [0, 1, 0], spin: [40, 160] }, 268, y); draw(); } } }));
        else if (season || v.id === 'lamp') h.add(s.button({ x: 268, y: y, w: 140, h: 64, label: s.say(on ? 'off' : 'on'), size: 24, layer: Z.hud + 2, tag: 'switch', go: () => { if (season) g.season = on ? 'summer' : (v.id as 'maple' | 'snow'); else g.night = !on; save(ctx); draw(); } }));
        else h.add(s.text(268, y, s.say('yours'), 22, '#c9d68c', Z.hud + 1));
      });
    };
    draw(); s.lead('buy');
  });
}

/** From inside, everything begins together from a dry start. After twelve minutes all of it falls in one moment. */
export function teaScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), all = count(g) === 24, flows = WAYS.map((t, i) => (g.done[i] ? new Flow(t) : null)), bed = ctx.audio.loop(g.night ? 'night' : 'day', { volume: 0.16 });
  ctx.platform.mayLeave(true); void bed;
  settle(ctx, s, () => {
    pic(ctx, 'tea', 0, 0, Z.back); for (const n of ['ring', 'glow', 'spot-done']) ready(ctx, n);
    const at = (i: number): { x: number; y: number } => { const p = SPOT(i); return { x: p.x * 0.8, y: p.y * 0.88 + 88 }; };
    flows.forEach((f, i) => { if (f) { const p = at(i); pic(ctx, 'spot-done', p.x, p.y, Z.thing, 0.55); } });
    s.box(0, 0, 1200, 1800, '#0c1218', Z.thing + 1).alpha = 0.18;
    const clock = s.text(0, -560, '0:00', 44, CREAM, Z.hud, { font: 'title' }); s.text(0, -500, all ? s.say('together') : s.say('tea'), 25, '#d9cfae', Z.hud);
    s.button({ x: -300, y: 588, w: 84, h: 64, label: '<', size: 34, layer: Z.hud, tag: 'back', go: () => ctx.goto('garden') }); s.onBack = () => ctx.goto('garden');
    let part = 0, t = 0, budget = 0, hold = 0; const quick: Button = s.button({ x: 180, y: 588, w: 300, h: 62, label: s.say('hurry'), size: 24, layer: Z.hud, tag: 'hurry', go: () => { hold = 2; } });
    s.each((dt) => {
      grow(ctx, g, dt); const p = ctx.input.pointer; hold = Math.max(0, hold - dt);
      const fast = !s.deep && (hold > 0 || ctx.input.down('hurry') || (p.down && (Math.hypot((p.x - quick.spot.x) / 150, (p.y - quick.spot.y) / 34) < 1.2 || p.y < 500))) && !(all && t % 720 >= 712); // the last seconds always take their time
      budget = Math.min(5, budget + dt * 7); part += dt * (fast ? 10 : 1);
      while (part >= 1) {
        part--; t++; clock.setText(`${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`); let rang = 0, bells = 0;
        flows.forEach((f, i) => {
          const r = f ? f.tick().filter((d) => d.k === 'ring') : []; if (!r.length) return; rang++; bells += r.length;
          const q = at(i), a = pic(ctx, 'ring', q.x, q.y + 6, Z.thing + 2, 0.4); a.alpha = 0; void s.run(1.6, (k) => { a.scaleX = a.scaleY = 0.3 + 1.2 * easeOut(k); a.alpha = 0.9 * (1 - k); }).then(() => a.kill());
          if (budget >= 1) { budget--; hear(ctx, 'bowl', { volume: 0.12 + r[0].m * 0.015, rate: toneOf(r[0].m) }); }
        });
        if (rang === 24) whole(bells);
      }
    });
    function whole(bells: number): void {
      const first = !g.all; g.all = true; save(ctx); ctx.platform.event('all_together', { bowls: bells, first: first });
      [0.5, 0.6674, 0.7491, 1, 1.3348, 1.4983].forEach((r, i) => hear(ctx, 'bowl', { volume: 0.5 - i * 0.05, rate: r }));
      flows.forEach((_, i) => { const q = at(i), a = pic(ctx, 'glow', q.x, q.y, Z.thing + 3, 0.9); a.alpha = 0; void s.run(6, (k) => { a.alpha = Math.sin(Math.PI * Math.min(1, k * 1.4 > 1 ? 0.5 + (k - 0.714) * 1.75 : k * 0.7)) * 0.95; }).then(() => a.kill()); });
      const w = s.sign(0, 0, s.say('sound'), 64, CREAM, Z.hud + 5), v = s.text(0, -60, s.say('gathered'), 26, CREAM, Z.hud + 5); w.alpha = v.alpha = 0;
      void s.run(1.2, (k) => { w.alpha = v.alpha = k; }, 0.8).then(() => s.run(2, (k) => { w.alpha = v.alpha = 1 - k; }, 6)).then(() => { w.kill(); v.kill(); });
    }
    s.lead('back');
  });
}
