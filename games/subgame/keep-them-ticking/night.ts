// One night in the shop: clocks are handed in through the window, hang on the ropes and want their tug.

import type { Actor, Ctx } from '../../../engine/api/core';
import { DIAL, pic, ready } from './art';
import { AMBER, clamp, CREAM, easeOut, Heap, INK, PAPER, SLATE, SOFT, Stage, wrap, Z } from './kit';
import { IDS, KINDS, medal, Night, NIGHTS, TEMPO, type Hung, type Id } from './rules';
import { hear } from './sounds';
import { has, load, save, settle, won } from './state';
import { behind, CLOCKS, GRANDPA } from './words';

export interface What { night?: number; own?: Id[]; long?: boolean }
const FACES = ['calm', 'soon', 'glad', 'sad', 'sleep'], GRIP = -478, TOP = 206, LOW = -396;
const BASS = [1, 0.8409, 0.6674 * 2, 0.7492 * 2];
/** The rhythm of a clock in words. */
export const beatsOf = (s: Stage, id: Id): string => (id === 'twin' ? s.say('every35') : s.say('every', KINDS[id].every));

/** A clock with its face, its hand and the notches of its spring. */
export class Figure {
  body: Actor; face: Actor; hand: Actor; dots: Actor[] = []; x: number; y: number; k: number; tx: number; ty: number; tk: number; mood = ''; hop = 0; puff = 0; lean = 0; frac = 0; fall = 0;
  constructor(readonly s: Stage, readonly id: Id, x: number, y: number, k: number, layer: number) {
    const c = s.ctx; this.x = this.tx = x; this.y = this.ty = y; this.k = this.tk = k;
    this.body = pic(c, 'c-' + id, x, y, layer); this.hand = pic(c, 'hand', x, y, layer + 0.1); this.face = pic(c, 'face-calm', x, y, layer + 0.2); this.set('calm');
  }
  set(m: string): void { if (m !== this.mood) { this.mood = m; this.face.setImage(ready(this.s.ctx, 'face-' + m)); } }
  notches(full: number, left: number): void {
    while (this.dots.length < full * 2) { const i = this.dots.length; this.dots.push(this.s.dot(0, 0, i % 2 ? 6 : 9, i % 2 ? AMBER : INK, this.body.layer + 0.3 + (i % 2) * 0.1)); }
    this.dots.forEach((d, i) => { if (i % 2) d.visible = i / 2 < left; });
  }
  tick(dt: number): void {
    const m = Math.min(1, dt * 9); this.x += (this.tx - this.x) * m; this.y += (this.ty - this.y) * m; this.k += (this.tk - this.k) * m; this.hop = Math.max(0, this.hop - dt * 3.2);
    const q = Math.sin(Math.PI * this.hop), k = this.k * (1 + this.puff * 0.13), y = this.y + q * 15 * this.k, sx = k * (1 - q * 0.05), sy = k * (1 + q * 0.07), a = this.lean, [dx, dy] = DIAL[this.id], r = (a * Math.PI) / 180;
    this.body.x = this.x; this.body.y = y; this.body.scaleX = sx; this.body.scaleY = sy; this.body.angle = a;
    const fx = this.x + (dx * Math.cos(r) - dy * Math.sin(r)) * sx, fy = y + (dx * Math.sin(r) + dy * Math.cos(r)) * sy;
    this.face.x = this.hand.x = fx; this.face.y = fy - 4 * sy; this.hand.y = fy; this.face.angle = a; this.face.scaleX = this.face.scaleY = k * (DIAL[this.id][2] / 46); this.hand.scaleX = this.hand.scaleY = k * (DIAL[this.id][2] / 37); this.hand.angle = a - this.frac * 360;
    const n = this.dots.length / 2; this.dots.forEach((d, i) => { d.x = this.x + (Math.floor(i / 2) - (n - 1) / 2) * 21 * Math.max(0.75, this.k); d.y = this.y - 118 * this.k; d.scaleX = d.scaleY = Math.max(0.75, this.k); });
  }
  all(): Actor[] { return [this.body, this.face, this.hand, ...this.dots]; }
  shade(a: number): void { for (const v of this.all()) v.alpha = a; }
  kill(): void { for (const v of this.all()) if (v.alive) v.kill(); }
}

export function nightScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), w = (data ?? { night: 0 }) as What, i = w.night ?? -1, long = !!w.long, come = w.own ?? (i >= 0 ? NIGHTS[i].come : []), tempo = i >= 0 ? TEMPO[Math.floor(i / 6)] : 104, goal = i >= 0 ? NIGHTS[i].goal : 0;
  const N = new Night({ come: come, tempo: tempo, goal: goal, have: g.have, long: long, rnd: () => ctx.random.next() }), bps = tempo / 60, X = N.ropes === 3 ? [-232, 0, 232] : [-170, 170], teach = i === 0 && !won(g, 0);
  ctx.platform.event('level_start', { level: i >= 0 ? i + 1 : long ? 'long' : 'own' }); ctx.platform.mayLeave(false);
  s.ropes = true;
  const cloth = s.box(0, 0, 2400, 2400, '#17392f', Z.top + 5);
  void s.wait(0.05).then(() => { begin(); void s.run(0.5, (k) => { cloth.alpha = 1 - k; }).then(() => cloth.kill()); });

  function begin(): void {
    // ───────── the room ─────────
    pic(ctx, 'sky-night', 0, 440, Z.back - 5); const dawn = pic(ctx, 'sky-dawn', 0, 440, Z.back - 4); dawn.alpha = 0; pic(ctx, 'room', 0, 0, Z.back);
    for (const f of FACES) ready(ctx, 'face-' + f); for (const n of ['hand', 'zzz', 'pulse', 'coin', 'finger']) ready(ctx, n); for (const id of long ? IDS : come) ready(ctx, 'c-' + id);
    const glow: Actor[] = [], grip: Actor[] = [], ropes: Actor[][] = [], pullBy = [0, 0, 0];
    X.forEach((x, r) => { ropes.push([140, -50, -240, -388].map((y) => { const a = pic(ctx, 'rope', x, y, Z.far); if (y === -388) a.scaleY = 0.72; return a; })); glow.push(pic(ctx, 'pulse', x, GRIP, Z.thing - 2, 1.25)); grip.push(pic(ctx, 'grip', x, GRIP, Z.thing + 6, 1.18)); glow[r].alpha = 0; });
    const letters = X.map((x, r) => s.text(x, GRIP + 30, 'JKL'[r], 27, CREAM, Z.thing + 7, { font: 'title', dark: true })); let device = '';

    // ───────── the upper edge ─────────
    s.panel(-40, 606, 330, 64, Z.hud, SLATE); pic(ctx, 'coin', -168, 607, Z.hud + 1, 1.15); const purse = s.text(-136, 606, '0', 34, CREAM, Z.hud + 2, { align: 'left', room: 250, font: 'title' });
    const bar = s.box(-40, 578, 300, 6, AMBER, Z.hud + 3, 3); bar.visible = goal > 0;
    const lives = [0, 1, 2].map((k) => pic(ctx, 'bell', -330 + k * 42, 606, Z.hud, 0.58));
    s.button({ x: 288, y: 604, w: 96, h: 66, label: 'II', size: 30, layer: Z.hud, tag: 'pause', go: rest }); s.onBack = rest;
    if (i >= 0) s.text(178, 606, s.say('night', i + 1), 25, CREAM, Z.hud, {});
    const board = [0, 1, 2].slice(0, X.length).map((r) => { const a = pic(ctx, 'chalk', X[r], TOP + 28, Z.thing + 8, 0.72), v = s.text(X[r], TOP + 28, '', 30, CREAM, Z.thing + 9, { room: 90, dark: true }); a.visible = v.visible = false; return { a: a, v: v }; });
    if (has(g, 'chalk') && !has(g, 'lamp')) X.forEach((x, r) => s.spot({ x: x, y: TOP + 28, w: 110, h: 64, layer: Z.thing + 8, tag: 'chalk' + r, alive: () => true, go: () => { g.chalk = r; hear(ctx, 'tap', { volume: 0.4 }); } }));
    if (has(g, 'shelf')) { pic(ctx, 'shelf', 278, 322, Z.thing); s.spot({ x: 278, y: 360, w: 150, h: 110, layer: Z.thing, tag: 'shelf', alive: () => true, go: stash }); }
    if (has(g, 'bell')) pic(ctx, 'bell', -318, 346, Z.thing, 0.7);
    s.spot({ x: -96, y: 382, w: 190, h: 200, layer: Z.thing, tag: 'counter', alive: () => !!N.counter, go: stash });
    function stash(): void { if (N.stash()) hear(ctx, 'hang', { volume: 0.6 }); }

    // ───────── what is said ─────────
    const talk = new Heap(); let said = '', calm = 0;
    function line(t: string, hold = 2.2): void { calm = hold; if (t === said) return; said = t; talk.clear(); if (!t) return; const v = wrap(t, 29, 620), n = v.split('\n').length; talk.add(s.panel(0, -592, 690, 30 + n * 36, Z.hud, PAPER)); talk.add(s.text(0, -592, v, Math.min(29, 640 / Math.max(...v.split('\n').map((q) => [...q].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.56), 0)))), INK, Z.hud + 2)); }

    // ───────── the clocks ─────────
    const views = new Map<Hung, { f: Figure; chalk: Actor; snore: Actor; near: number }>(); let guest: { f: Figure; h: Heap; time: Actor } | null = null, kept: Figure | null = null, nextUp: { f: Figure; at: number } | null = null;
    const leaving: { f: Figure; t: number; kind: string }[] = [];
    function arrange(): void {
      X.forEach((x, r) => { const on = N.hung.filter((h) => h.rope === r), n = on.length, step = Math.min(300, (TOP - 26 - LOW) / Math.max(1, n)), k = Math.min(X.length === 2 ? 1.25 : 1.08, step / 240); on.forEach((h, q) => { const v = views.get(h)!; v.f.tx = x; v.f.ty = TOP - 26 - step * (q + 0.46); v.f.tk = k; }); });
    }
    function receive(id: Id): void {
      const f = new Figure(s, id, -96, 660, 0.6, Z.thing + 1); f.ty = 382; f.tk = 0.86; f.set('calm'); f.notches(0, 0);
      const h = new Heap(); h.add(s.panel(180, 474, 344, 118, Z.thing + 2, PAPER)); h.add(s.text(180, 502, s.line(CLOCKS[id].name), 29, INK, Z.thing + 3, { font: 'body' })); h.add(s.text(180, 464, `${beatsOf(s, id)}  ${s.say('pays', KINDS[id].pay)}`, 25, SOFT, Z.thing + 3)); const time = h.add(s.box(180, 432, 300, 8, '#e0a945', Z.thing + 3, 4)); guest = { f: f, h: h, time: time };
    }
    const see = (h: Hung): { f: Figure; near: number } | undefined => views.get(h);
    function coins(x: number, y: number, n: number, chorus = false): void { for (let c = 0; c < Math.min(6, 1 + n / 4); c++) { const a = pic(ctx, 'coin', x, y, Z.effect, 0.9), sx = x + ctx.random.range(-50, 50), sy = y + ctx.random.range(20, 80); void s.run(0.55, (k) => { const m = k * k; a.x = x + (sx - x) * easeOut(Math.min(1, k * 2)) + (-168 - sx) * m; a.y = y + (sy - y) * easeOut(Math.min(1, k * 2)) + (607 - sy) * m; }, c * 0.05).then(() => { a.kill(); if (c === 0) hear(ctx, 'coin', { volume: chorus ? 0.3 : 0.14 }); }); } }

    // ───────── time ─────────
    let t = -4, was = -5, freeze = 0, frozen = 0, paused = false, ended = false, shown = -1, tugs = 0, held: { src: string; rope: number; at: number; wait: boolean; hit: boolean; done: boolean }[] = [];
    const lag = (g.delay / 1000) * bps, finger = pic(ctx, 'finger', 0, 0, Z.effect, 1.1); finger.visible = false;
    if (teach) line(s.say('hang'), 1e9); else if (ctx.input.device === 'keys' && !g.mouse) { line(s.say('mouse'), 5); g.mouse = true; save(ctx); } else if (i >= 0 && (i % 6 === 0 || ctx.random.next() < 0.35)) line(s.line(behind(GRANDPA[i % 5])), 5); else if (has(g, 'oil') && i === 7) line(s.say('oil'), 6);

    async function rest(): Promise<void> {
      if (ended || paused) return; paused = true; ctx.platform.mayLeave(true); hear(ctx, 'back');
      const a = await s.ask(s.say('pause'), i >= 0 ? `${s.say('coins', N.coins)}  ${s.say('goal', goal)}` : s.say('coins', N.coins), [s.say('go'), s.say('again'), s.say('leave')], 0);
      if (a === 1) { ctx.goto('night', w); return; } if (a === 2) { ctx.goto('street'); return; }
      ctx.platform.mayLeave(false); paused = false; freeze = 4; frozen = 5; held = [];
    }
    s.each((dt) => {
      if (letters.length && ctx.input.device !== device) { device = ctx.input.device; letters.forEach((l, r) => { l.visible = device !== 'touch'; l.setText((device === 'pad' ? (X.length === 3 ? 'XAB' : 'XB') : X.length === 3 ? 'JKL' : 'JL')[r]); }); }
      if (paused) return;
      if (freeze > 0) { freeze -= dt * bps; if (Math.ceil(freeze) < frozen) { frozen = Math.ceil(freeze); if (frozen > 0) hear(ctx, 'step1', { volume: 0.7 }); } return; }
      t += dt * bps; const j = t - lag;
      if (!ended) { input(j); for (const e of N.pass(j)) happen(e); beat(); }
      look(j, dt);
    });
    // Only so that an automatic playtest can hear the beats.
    ctx.world.spawn({ x: 0, y: 0, tags: ['night'] }).state.N = N;

    function beat(): void {
      const b = Math.floor(t); if (b === Math.floor(was)) { was = t; return; } was = t; if (N.over) return;
      hear(ctx, b % 2 ? 'step2' : 'step1', { volume: b % 4 ? 0.34 : 0.5 });
      const m = ((b % 8) + 8) % 8, root = BASS[Math.floor((((b % 32) + 32) % 32) / 8)]; if (m === 0 || m === 3 || m === 6) hear(ctx, 'bass', { volume: m ? 0.22 : 0.34, rate: root * (m === 6 ? 1.4983 : 1) });
      for (const h of N.hung) { if (has(g, 'tongue') && h.turns < 3 && KINDS[h.id].every !== 2) void s.wait(0.5 / bps).then(() => { if (h.next - (t - lag) < 0.8) hear(ctx, 'tick', { volume: 0.4 }); }); if (h.id === 'lazy' && Math.round(h.next - b) === 2) hear(ctx, 'snore', { volume: 0.5 }); }
      if (!long && b === N.beats - 32) { line(s.say('last'), 4); hear(ctx, 'dawn', { volume: 0.18, rate: 0.75 }); }
    }

    // ───────── tugging ─────────
    function input(j: number): void {
      const I = ctx.input, names = X.length === 3 ? ['rope1', 'rope2', 'rope3'] : ['rope1', 'rope3'];
      if (s.deep) return;
      for (const f of I.pointers) {
        if (f.pressed && f.y < 250 && f.y > -575 && !s.under(f.x, f.y)) down('f' + f.id, X.map((x, r) => [Math.abs(f.x - x), r]).sort((a, b) => a[0] - b[0])[0][1], j - Math.min(I.age(), 0.2) * bps);
        if (!f.down) up('f' + f.id, j);
      }
      names.forEach((n, r) => { if (I.pressed(n)) down(n, r, j - Math.min(I.age(n), 0.2) * bps); if (I.released(n)) up(n, j); });
      if (I.pressed('stash')) stash(); if (I.pressed('chalk')) { g.chalk = (g.chalk + 1) % X.length; }
      for (const h of held) if (h.wait && !h.done && !N.counter && has(g, 'oil') && j - h.at >= 1.1) { h.done = true; N.back(h.rope); }
    }
    function down(src: string, rope: number, at: number): void {
      const h = { src: src, rope: rope, at: at, wait: false, hit: false, done: false }; held.push(h); pullBy[rope] = 1;
      if (N.due(rope, at).length) { h.hit = true; tug(rope, at); } else if (N.canHang(rope) || (has(g, 'oil') && N.hung.some((v) => v.rope === rope))) h.wait = true; else tug(rope, at);
    }
    function up(src: string, j: number): void {
      const h = held.find((v) => v.src === src); if (!h) return; held = held.filter((v) => v !== h); const long = j - h.at;
      if (h.done) return;
      if (h.wait && long < 0.5) tug(h.rope, h.at); else if (h.wait || (h.hit && long >= 0.75)) N.hang(h.rope, j);
    }
    function tug(rope: number, at: number): void { pullBy[rope] = 1; N.pull(rope, at); }

    // ───────── what happened ─────────
    function happen(e: ReturnType<Night['pass']>[number]): void {
      const v = e.clock ? see(e.clock) : undefined, f = v?.f;
      if (e.k === 'arrive') { receive(e.id!); hear(ctx, 'door', { volume: 0.45 }); if (teach && N.all.length < 2) line(s.say('hang'), 1e9); }
      else if (e.k === 'gone' && guest) { leaving.push({ f: guest.f, t: 0, kind: 'up' }); guest.h.clear(); guest = null; line(s.say('gone')); }
      else if (e.k === 'stash') { hear(ctx, 'hang', { volume: 0.4 }); kept?.kill(); kept = null; if (guest) { guest.f.kill(); guest.h.clear(); guest = null; } if (N.shelf) { kept = new Figure(s, N.shelf, 278, 380, 0.45, Z.thing + 1); kept.set('sleep'); } if (N.counter) receive(N.counter.id); }
      else if (e.k === 'hang') {
        const h = e.clock!, q = guest!.f; guest!.h.clear(); guest = null; q.notches(h.full, h.wind);
        views.set(h, { f: q, chalk: s.text(0, 0, '', 30, CREAM, Z.thing + 9, { room: 60 }), snore: pic(ctx, 'zzz', 0, 0, Z.thing + 3, 0.9), near: 0 }); arrange(); hear(ctx, 'hang'); hear(ctx, 'c-' + h.id, { volume: 0.35 }); pullBy[h.rope] = 1;
        if (teach && N.all.length === 1) line(s.say('pull'), 1e9); else line(`${s.line(CLOCKS[h.id].name)}  ${beatsOf(s, h.id)}`, 1.6);
      } else if (e.k === 'hit' && f) {
        f.hop = 1; v!.near = 1.2; tugs++; hear(ctx, 'c-' + e.id, { volume: e.id === 'rain' ? 0.12 : 0.62 }); if (e.id === 'rain') hear(ctx, 'drip');
        const c = e.coins!; if (c) { s.float(f.tx, f.ty + 80 * f.tk, '+' + c, 30, AMBER, 0.25); coins(f.tx, f.ty, c); }
        s.fx.burst({ look: 'soft', count: 7, life: [0.3, 0.6], speed: [80, 190], drag: 2, size: [12, 3], color: ['#ffe08a', '#fff6df'], pickColor: true, alpha: [1, 0], glow: true }, f.tx, f.ty);
        if (teach && tugs === 5) line('');
      } else if (e.k === 'chorus') {
        const n = e.many!, same = N.all.filter((h) => h.log.some((l) => l.ok && l.beat === e.beat)).map((h) => views.get(h)?.f).filter(Boolean) as Figure[];
        hear(ctx, 'choir', { volume: Math.min(0.6, 0.12 + n * 0.09) });
        for (const q of same) { const a = pic(ctx, 'pulse', q.tx, q.ty, Z.thing - 1, 1); void s.run(0.7, (k) => { a.scaleX = a.scaleY = 0.8 + 1.1 * easeOut(k); a.alpha = 0.95 * (1 - k); }).then(() => a.kill()); }
        const x = same.reduce((a, q) => a + q.tx, 0) / Math.max(1, same.length); s.float(clamp(x, -200, 200), 250, `${s.say('chorus', n)}  +${Math.round(e.coins!)}`, Math.min(46, 28 + n * 4), AMBER, 0.5); coins(x, 180, e.coins!, true);
      } else if (e.k === 'late' && f) { f.set('sad'); v!.near = -1.5; hear(ctx, 'late', { volume: 0.5 }); s.float(f.tx, f.ty + 70 * f.tk, s.say('late'), 28, CREAM, 0.4); f.notches(0, e.clock!.wind); }
      else if (e.k === 'near' && f) { v!.near = -1.5; hear(ctx, 'dull'); s.float(f.tx, f.ty + 70 * f.tk, s.say('near'), 28, CREAM, 0.4); f.notches(0, e.clock!.wind); }
      else if (e.k === 'empty') { hear(ctx, 'dull'); s.float(X[e.rope!], GRIP + 90, s.say('empty'), 28, CREAM, 0.4); for (const h of N.hung) views.get(h)?.f.notches(0, h.wind); }
      else if (e.k === 'stop' && f) { f.notches(0, 0); f.set('sleep'); leaving.push({ f: f, t: 0, kind: 'stop' }); drop(e.clock!); hear(ctx, 'stop', { volume: 0.7 }); lives.forEach((l, k) => { if (k >= 3 - N.stops) { l.alpha = 0.22; l.angle = 24; } }); if (N.stops < 3) line(s.say('stop' + N.stops), 3.4); }
      else if (e.k === 'back' && f) { f.set('glad'); leaving.push({ f: f, t: 0, kind: 'up' }); drop(e.clock!); hear(ctx, 'back'); s.float(X[e.rope!], 120, '-5', 32, CREAM); }
      else if (e.k === 'dawn' || e.k === 'shut') finish(e.k === 'dawn');
    }
    function drop(h: Hung): void { const v = views.get(h); v?.chalk.kill(); v?.snore.kill(); views.delete(h); arrange(); }

    function look(j: number, dt: number): void {
      if (Math.floor(N.coins) !== shown) { shown = N.coins; purse.setText(goal ? `${shown} / ${goal}` : String(shown)); const k = goal ? clamp(shown / goal, 0, 1) : 0; bar.scaleX = Math.max(0.01, k); bar.x = -190 + 150 * k; }
      const late = long ? 0 : clamp((j - (N.beats - 32)) / 32, 0, 1); dawn.alpha = late * late * (ended && N.stops >= 3 ? 0.4 : 1);
      const soon = X.map(() => 0);
      views.forEach((v, h) => {
        const left = h.next - j, per = Night.after(h.id, 0, h.turns ? h.turns : 0) || 4, f = v.f; v.near = v.near > 0 ? Math.max(0, v.near - dt * 1.6) : Math.min(0, v.near + dt * 1.6);
        f.frac = ended ? 0 : clamp(1 - left / per, 0, 1.06); const p = ended ? 0 : clamp(1 - Math.abs(left), 0, 1); f.puff = p * p; soon[h.rope] = Math.max(soon[h.rope], p);
        const asleep = h.id === 'lazy' && left > 2 && !ended;
        f.set(v.near > 0 ? 'glad' : v.near < 0 ? 'sad' : asleep ? 'sleep' : left < 1.15 && !ended ? 'soon' : 'calm');
        const to = h.id === 'ship' && left < 2 && !ended ? Math.sin((2 - left) * Math.PI * 2) * 9 : h.id === 'twin' ? (h.turns % 2 ? 7 : -7) : 0; f.lean += (to - f.lean) * Math.min(1, dt * 14);
        f.tick(dt); v.snore.visible = asleep && left < 7; v.snore.x = f.x + 62 * f.k; v.snore.y = f.y + 84 * f.k + 6 * Math.sin(ctx.time.now * 2);
        const show = has(g, 'chalk') && (has(g, 'lamp') || g.chalk === h.rope) && !ended; v.chalk.visible = show; if (show) { v.chalk.x = f.x + 84 * f.k + 8; v.chalk.y = f.y - 74 * f.k; const n = String(Math.max(0, Math.ceil(left - 0.35))); if (v.chalk.state.n !== n) { v.chalk.state.n = n; v.chalk.setText(n); } }
      });
      board.forEach((b, r) => { const on = has(g, 'chalk') && (has(g, 'lamp') || g.chalk === r); b.a.visible = b.v.visible = on; b.a.alpha = 1; const q = N.hung.filter((h) => h.rope === r).map((h) => h.next - j).sort((a, c) => a - c)[0], n = q === undefined ? '-' : String(Math.max(0, Math.ceil(q - 0.35))); if (b.v.state.n !== n) { b.v.state.n = n; b.v.setText(n); } });
      X.forEach((x, r) => { pullBy[r] = Math.max(0, pullBy[r] - dt * 5); const hold = held.some((h) => h.rope === r), y = GRIP - 34 * Math.sin(Math.PI * Math.min(1, pullBy[r])) - (hold ? 16 : 0); grip[r].y += (y - grip[r].y) * Math.min(1, dt * 40); letters[r].y = grip[r].y + 34; glow[r].y = grip[r].y; glow[r].alpha = soon[r] * soon[r]; glow[r].scaleX = glow[r].scaleY = 1.6 - 0.5 * soon[r]; ropes[r][3].y = -388 + (grip[r].y - GRIP) * 0.5; });
      if (guest) { const q = held.find((h) => h.wait && !h.done && N.canHang(h.rope)), pull = q && j - q.at >= 0.5; guest.f.tx = pull ? X[q!.rope] : -96; guest.f.ty = pull ? 250 : 382; guest.f.tick(dt); const k = clamp(1 - (j - (N.counter?.since ?? j)) / 8, 0, 1); guest.time.scaleX = Math.max(0.01, k); guest.time.x = 30 + 150 * k; if (pull) line(s.say('hangGo'), 0.4); }
      kept?.tick(dt);
      if (has(g, 'bell') && !long) { const n = N.next, near = n && n.at - j <= 16 ? n : null; if ((near?.at ?? -1) !== (nextUp?.at ?? -1)) { nextUp?.f.kill(); nextUp = near ? { f: new Figure(s, near.id, -262, 366, 0.42, Z.thing), at: near.at } : null; } nextUp?.f.tick(dt); }
      for (const l of [...leaving]) { l.t += dt; const f = l.f; if (l.kind === 'up') { f.ty = 700; f.tick(dt); } else { f.tick(dt); f.lean = -12 * Math.min(1, l.t * 1.5); if (l.t > 1.1) f.ty = f.ty > 600 ? f.ty : 700; } f.shade(clamp((l.kind === 'up' ? 0.9 : 2) - l.t, 0, 1)); if (l.t > 2) { f.kill(); leaving.splice(leaving.indexOf(l), 1); } }
      calm -= dt; if (calm < 0 && said) { said = ''; talk.clear(); }
      // The first minute is shown with a finger.
      finger.visible = teach && !ended && tugs < 4;
      if (finger.visible) { const h = N.hung[0]; if (N.counter && N.all.length < 2) { const r = N.all.length ? 1 : 0, q = held.length ? 1 : (j % 2 + 2) % 2 / 2; finger.x = X[r] + 26; finger.y = GRIP - 40 + (q > 0.2 ? 0 : 26); } else if (h) { finger.x = X[h.rope] + 26; finger.y = GRIP - 40 + 60 * clamp(h.next - j, 0, 1); finger.alpha = clamp(2.4 - (h.next - j), 0, 1); } else finger.visible = false; if (N.counter) finger.alpha = 1; }
    }

    // ───────── the end ─────────
    function finish(through: boolean): void {
      ended = true; line(''); const r = settle(ctx, g, N, i), order = [...N.hung].sort((a, b) => (KINDS[a.id].every || 4) - (KINDS[b.id].every || 4));
      ctx.platform.event(through && r.ok ? 'level_end' : 'game_over', { level: i >= 0 ? i + 1 : long ? 'long' : 'own', coins: N.coins, stops: N.stops, won: r.ok }); ctx.platform.mayLeave(true); s.onBack = null;
      if (long) { const n = Math.floor(N.t); g.long = Math.max(g.long, n); save(ctx); ctx.platform.rank.submit(n, 'long'); }
      if (guest) { leaving.push({ f: guest.f, t: 0, kind: 'up' }); guest.h.clear(); guest = null; }
      let at = 0.7; if (through) for (const h of order) { const v = views.get(h)!; void s.wait(at).then(() => { v.f.hop = 1; v.near = 3; hear(ctx, 'c-' + h.id, { volume: 0.5 }); s.fx.burst({ look: 'soft', count: 6, life: [0.4, 0.8], speed: [50, 120], size: [12, 3], color: '#ffe9b0', alpha: [1, 0], glow: true }, v.f.tx, v.f.ty); }); at += 0.32; }
      void s.wait(at + 0.9).then(() => { hear(ctx, r.ok || long ? 'dawn' : 'stop', { volume: 0.6 }); ctx.goto('result', { what: w, through: through, ok: r.ok, first: r.first, add: r.add, coins: N.coins, stops: N.stops, best: N.best, beats: Math.floor(Math.min(N.t, N.beats)), rows: N.all.map((h) => ({ id: h.id, since: h.since, end: h.end, log: h.log })), medal: i >= 0 && r.ok ? medal(N.coins, goal) : 0 }); });
    }
  }
}
