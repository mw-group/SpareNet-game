// Everything around the nights: the shop front, the street with its thirty windows, the paper chart after a night, the
// things for the shop, the book of clocks, a night of one's own, the sound delay, and the last tug.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { AMBER, clamp, CREAM, easeOut, Heap, INK, PAPER, PALE, SLATE, SOFT, Stage, wrap, Z } from './kit';
import { beatsOf, Figure, type What } from './night';
import { fromCode, GOODS, IDS, KINDS, meet, NIGHTS, toCode, type Id } from './rules';
import { hear } from './sounds';
import { buy, current, has, load, medalOf, met, open, save, won } from './state';
import { behind, CLOCKS, FINAL, GOOD, GRANDPA, STREETS, YU, type Line } from './words';

/** The scene is set up behind a calm cloth, which then fades. */
function settle(s: Stage, then: () => void): void { const cloth = s.box(0, 0, 2400, 2400, '#17392f', Z.top + 5); void s.wait(0.05).then(() => { then(); void s.run(0.45, (k) => { cloth.alpha = 1 - k; }).then(() => cloth.kill()); }); }
/** A steady tick from the shop, so that silence is never quite empty. */
function steps(s: Stage, bpm: number): void { let t = 0, n = 0; s.each((dt) => { t += (dt * bpm) / 60; if (t >= 1) { t--; n++; hear(s.ctx, n % 2 ? 'step1' : 'step2', { volume: 0.12 }); } }); }
const head = (s: Stage, text: string, to = 'street'): void => { s.sign(-24, 596, text, 46, CREAM, Z.hud); s.button({ x: -298, y: 596, w: 92, h: 70, label: '<', size: 36, layer: Z.hud, tag: 'back', go: () => s.ctx.goto(to) }); s.onBack = () => s.ctx.goto(to); };
/** Somebody says something: the girl at the left, or Grandpa behind his door without a picture. */
function speak(s: Stage, h: Heap, l: Line, x: number, y: number, w: number, layer: number, size = 28): number { const t = wrap(s.line(l), size, w - 64), n = t.split('\n').length, tall = 40 + n * size * 1.36; h.add(s.panel(x, y, w, tall, layer, PAPER)); h.add(s.text(x, y, t, size, INK, layer + 1)); return tall; }

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx);
  settle(s, () => {
    pic(ctx, 'sky-night', 0, 440, Z.back - 5); pic(ctx, 'room', 0, 0, Z.back);
    s.panel(0, 430, 640, 196, Z.hud, SLATE); s.sign(0, 462, s.say('title'), s.lang === 'en' ? 70 : s.lang === 'ja' ? 74 : 104, AMBER, Z.hud + 1); s.text(0, 372, s.say('tagline'), 28, CREAM, Z.hud + 1);
    // Three clocks on their ropes, each with its own beat, ringing whenever they are due.
    const row: [Id, number, number][] = [['kitchen', -220, 4], ['mantel', 4, 6], ['ball', 226, 3]]; let t = 0;
    const figs = row.map(([id, x, every], i) => { for (const y of [140, -50, -240]) pic(ctx, 'rope', x, y, Z.far); pic(ctx, 'grip', x, -350, Z.thing, 1.1); const f = new Figure(s, id, x, -20 - (i % 2) * 90, 1.18, Z.thing + 1); f.notches(3, 3); return { f: f, every: every, near: 0 }; });
    s.each((dt) => { const was = t; t += dt * 1.5; if (Math.floor(t) !== Math.floor(was)) hear(ctx, Math.floor(t) % 2 ? 'step2' : 'step1', { volume: 0.16 }); for (const q of figs) { const p = (t % q.every) / q.every; if (Math.floor(t / q.every) !== Math.floor(was / q.every)) { q.f.hop = 1; q.near = 1; hear(ctx, 'c-' + q.f.id, { volume: 0.16 }); } q.near = Math.max(0, q.near - dt * 1.4); const left = (1 - p) * q.every; q.f.frac = p; q.f.puff = clamp(1 - left, 0, 1) ** 2; q.f.set(q.near > 0 ? 'glad' : left < 1.1 ? 'soon' : 'calm'); q.f.tick(dt); } });
    pic(ctx, 'yu-glad', -206, -500, Z.tree, 0.82);
    s.button({ x: 108, y: -470, w: 400, h: 112, label: s.say('start'), main: true, size: 40, layer: Z.hud, tag: 'start', go: () => (g.best[0] ? ctx.goto('street') : tale(s, 0, () => ctx.goto('night', { night: 0 }))) });
    s.button({ x: 108, y: -582, w: 400, h: 76, label: s.say('settings'), size: 28, layer: Z.hud, tag: 'tune', go: () => ctx.goto('tune') });
    s.lead('start');
  });
}
/** What one more person remembers about the tower. */
function tale(s: Stage, r: number, then: () => void): void { const g = load(s.ctx); if (g.told.includes(r)) { then(); return; } g.told.push(r); save(s.ctx); void s.ask(s.line(STREETS[r].name), s.line(STREETS[r].tale), [s.say('go')]).then(then); }

export function streetScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), now = current(g);
  ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, 'street', 0, 0, Z.back); steps(s, 60);
    STREETS.forEach((st, r) => {
      const y = 330 - r * 178, may = open(g, r * 6);
      const name = s.line(st.name); s.box(-344 + (name.length * (s.lang === 'en' ? 15 : 27) + 36) / 2, y + 86, name.length * (s.lang === 'en' ? 15 : 27) + 36, 40, '#0d1433cc', Z.thing + 5, 20); s.text(-328, y + 86, name, 26, may ? AMBER : '#aab3d6', Z.thing + 6, { align: 'left', dark: true });
      for (let k = 0; k < 6; k++) {
        const i = r * 6 + k, x = -290 + k * 116, can = open(g, i), done = won(g, i);
        pic(ctx, done ? 'house-lit' : can ? 'house-now' : 'house-dark', x, y + 4, Z.thing + r, 1.02);
        const n = s.text(x, y - 10, String(i + 1), 30, done || can ? INK : '#8b95c4', Z.thing + r + 0.5, { font: 'title' }); n.scaleX = 0.95;
        if (done) pic(ctx, 'medal' + medalOf(g, i), x + 34, y - 52, Z.thing + r + 0.6, 0.66);
        if (i === now) { const a = pic(ctx, 'pulse', x, y - 6, Z.thing + r - 0.1, 1); s.each(() => { a.alpha = 0.6 + 0.4 * Math.sin(ctx.time.now * 2.4); a.scaleX = a.scaleY = 1 + 0.08 * Math.sin(ctx.time.now * 2.4); }); }
        s.spot({ x: x, y: y - 4, w: 112, h: 128, layer: Z.thing, tag: i === now ? 'now' : 'n' + (i + 1), alive: () => true, go: () => { if (!can) { hear(ctx, 'nope'); s.float(x, y + 40, s.say('locked'), 28, CREAM); return; } hear(ctx, 'tap'); sheet(i); } });
      }
    });
    s.button({ x: -298, y: 596, w: 92, h: 70, label: '<', size: 36, layer: Z.hud, tag: 'back', go: () => ctx.goto('title') }); s.onBack = () => ctx.goto('title');
    s.panel(222, 596, 210, 66, Z.hud, SLATE); pic(ctx, 'coin', 146, 597, Z.hud + 1, 1.1); s.text(236, 596, String(g.box), 32, CREAM, Z.hud + 1, { font: 'title' });
    const low: [string, string, () => void][] = [[s.say('shop'), 'shop', () => ctx.goto('shop')], [s.say('book'), 'book', () => ctx.goto('book')]];
    if (won(g, 17)) low.push([s.say('own'), 'own', () => ctx.goto('own')]); if (won(g, 29)) low.push([s.say('long'), 'long', () => ctx.goto('night', { long: true })]);
    const w = 700 / low.length - 10, can = GOODS.some((v) => !has(g, v.id) && g.box >= v.cost);
    low.forEach(([label, tag, go], i) => s.button({ x: (i - (low.length - 1) / 2) * (w + 10), y: -556, w: w, h: 92, label: label, size: 29, main: tag === 'shop' && can, layer: Z.hud, tag: tag, go: go }));
    s.lead('now');
  });
  /** What a night brings, before it begins: who comes, in which order, and how much it needs. */
  function sheet(i: number): void {
    const go = (): void => {
      const h = new Heap(), n = NIGHTS[i], back = s.onBack; s.deep++; const shut = (): void => { h.clear(); s.deep--; s.onBack = back; }; s.onBack = shut;
      h.add(s.box(0, 0, 2400, 2400, '#060a1cb0', Z.shade)); h.add(s.panel(0, 20, 670, 620, Z.menu)); h.add(s.sign(0, 270, s.say('night', i + 1), 54, INK, Z.menu + 1));
      h.add(s.text(0, 206, `${s.say('goal', n.goal)}${g.best[i] ? '   ' + s.say('best', g.best[i]) : ''}`, 30, SOFT, Z.menu + 1));
      n.come.forEach((id, k) => { const four = Math.min(4, n.come.length), r = Math.floor(k / 4), in_ = r ? n.come.length - 4 : four, x = ((k % 4) - (in_ - 1) / 2) * 154, y = n.come.length > 4 ? 116 - r * 156 : 40; h.add(pic(ctx, 'c-' + id, x, y, Z.menu + 1, 0.56)); h.add(s.text(x, y - 74, id === 'twin' ? '3·5' : String(KINDS[id].every), 26, SOFT, Z.menu + 1)); });
      h.add(s.button({ x: 90, y: -218, w: 380, h: 96, label: s.say('start'), main: true, size: 34, layer: Z.menu + 2, tag: 'play', go: () => ctx.goto('night', { night: i }) }));
      h.add(s.button({ x: -216, y: -218, w: 180, h: 96, label: s.say('back'), size: 27, layer: Z.menu + 2, tag: 'shut', go: shut })); s.lead('play');
    };
    if (i % 6 === 0) tale(s, i / 6, go); else go();
  }
}

interface Row { id: Id; since: number; end?: number; log: { beat: number; ok: boolean }[] }
interface Result { what: What; through: boolean; ok: boolean; first: boolean; add: number; coins: number; stops: number; best: number; beats: number; rows: Row[]; medal: number }
export function resultScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), r = data as Result, i = r.what.night ?? -1, long = !!r.what.long, good = r.ok || long || (i < 0 && r.through);
  ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, good && !long ? 'sky-dawn' : 'sky-night', 0, 440, Z.back - 5); pic(ctx, 'room', 0, 0, Z.back);
    s.panel(0, 556, 690, 112, Z.hud, PAPER); s.sign(0, 562, long ? s.say('held', r.beats) : !r.through ? s.say('closed') : r.ok || i < 0 ? s.say('dawn') : s.say('short', NIGHTS[i].goal - r.coins), s.lang === 'zh' ? 52 : s.lang === 'ja' ? 40 : 46, INK, Z.hud + 1);
    // The whole night on one strip of paper: a row for each clock, a dot for each tug.
    const rows = long ? r.rows.slice(-8) : r.rows, m = rows.length, step = Math.min(84, 470 / Math.max(1, m)), top = 200, from = long ? Math.max(0, r.beats - 128) : 0, len = long ? Math.min(128, r.beats) : Math.max(96, r.beats), X = (b: number): number => -232 + ((b - from) / len) * 540;
    if (m) s.panel(0, top - (m * step) / 2 - 6, 690, m * step + 44, Z.thing, PAPER);
    rows.forEach((q, k) => {
      const y = top - 6 - step * (k + 0.5); pic(ctx, 'c-' + q.id, -290, y, Z.thing + 1, Math.min(0.38, step / 225)); const a = X(Math.max(from, q.since)), b = X(Math.min(from + len, q.end ?? r.beats)); s.box((a + b) / 2, y, Math.max(4, b - a), 3, '#cdb487', Z.thing + 1);
      q.log.filter((l) => l.beat >= from).forEach((l) => { if (l.ok) s.dot(X(l.beat), y, 5, '#3f9a78', Z.thing + 2); else { s.dot(X(l.beat), y, 10, '#e0523f', Z.thing + 3); s.box(X(l.beat), y, 11, 3, CREAM, Z.thing + 4); } });
      if (q.end !== undefined) { const c = X(q.end), v = s.box(c, y, 5, Math.min(40, step * 0.7), INK, Z.thing + 3, 2); v.angle = 12; }
    });
    // Three numbers, counted up, and what the shop gets.
    const y = -352; s.panel(0, y, 690, 92, Z.hud, SLATE); pic(ctx, 'coin', -300, y, Z.hud + 1, 1.3); const c = s.text(-268, y, '0', 40, CREAM, Z.hud + 1, { align: 'left', room: 150, font: 'title' });
    let shown = -1; void s.run(0.9, (k) => { const v = Math.round(r.coins * easeOut(k)); if (v !== shown) { shown = v; c.setText(String(v)); } }, 0.4);
    s.text(-20, y, r.best > 1 ? s.say('most', r.best) : '', 25, PALE, Z.hud + 1); s.text(218, y, s.say('toShop', r.add), 25, AMBER, Z.hud + 1);
    if (r.medal) { const a = pic(ctx, 'medal' + r.medal, 290, 548, Z.hud + 4, 1.5); a.visible = false; void s.wait(1.2).then(() => { a.visible = true; hear(ctx, 'buy'); s.fx.burst({ look: 'soft', count: 22, life: [0.5, 1.1], speed: [90, 260], drag: 2, size: [14, 3], color: ['#ffe08a', '#fff'], pickColor: true, alpha: [1, 0], glow: true }, 290, 548); void s.run(0.35, (k) => { a.scaleX = a.scaleY = 1 + 0.6 * (1 - easeOut(k)); }); }); }
    pic(ctx, good ? 'yu-glad' : 'yu-oh', -252, 352, Z.thing - 1, 0.74); const said = new Heap(), word = good ? YU[(r.coins + i + 4) % YU.length] : GRANDPA[(r.coins + i + 5) % GRANDPA.length]; speak(s, said, good ? word : behind(word), 70, 386, 470, Z.thing, 27);
    const last = i === 29 && r.ok && !g.ended, next = r.ok && i < 29;
    s.button({ x: next || last ? -230 : 170, y: -540, w: next || last ? 210 : 330, h: 96, label: s.say('again'), main: !next && !last, size: 29, layer: Z.hud, tag: 'again', go: () => ctx.goto('night', r.what) });
    if (long) s.button({ x: 170, y: -440, w: 330, h: 78, label: s.say('rank'), size: 27, layer: Z.hud, tag: 'rank', go: () => ctx.platform.rank.show('long') });
    if (next || last) s.button({ x: 194, y: -540, w: 300, h: 104, label: s.say('next'), main: true, size: 33, layer: Z.hud, tag: 'next', go: () => { if (last) { g.ended = true; save(ctx); ctx.goto('final'); } else if ((i + 1) % 6 === 0) tale(s, (i + 1) / 6, () => ctx.goto('night', { night: i + 1 })); else ctx.goto('night', { night: i + 1 }); } });
    s.button({ x: next || last ? -40 : -170, y: -540, w: next || last ? 150 : 310, h: 96, label: s.say(next || last ? 'back' : 'street'), size: 27, layer: Z.hud, tag: 'street', go: () => ctx.goto(i < 0 && !long ? 'own' : 'street') }); s.onBack = () => ctx.goto('street');
    s.lead(next || last ? 'next' : 'again');
    if (r.first && GOODS.some((v) => !has(g, v.id) && g.box >= v.cost)) s.button({ x: 0, y: -440, w: 690, h: 78, label: `${s.say('shop')}  ${s.say('shopCoins', g.box)}`, size: 28, layer: Z.hud, tag: 'shop', go: () => ctx.goto('shop') });
  });
}

/** Ten things that make the shop easier to keep: a wall with hooks and price tags. */
export function shopScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, 'room', 0, -760, Z.back, 1.6); s.box(0, 0, 1400, 2000, '#17392f', Z.back + 1).alpha = 0.55; head(s, s.say('shop')); steps(s, 60);
    s.panel(254, 596, 176, 64, Z.hud, SLATE); pic(ctx, 'coin', 194, 597, Z.hud + 1); const box = s.text(262, 596, '', 30, CREAM, Z.hud + 1, { room: 120, font: 'title' });
    const draw = (): void => {
      h.clear(); box.setText(String(g.box));
      GOODS.forEach((v, i) => {
        const x = i % 2 ? 176 : -176, y = 430 - Math.floor(i / 2) * 226, own = has(g, v.id), can = g.box >= v.cost, t = wrap(s.line(GOOD[v.id].text), 25, 300);
        h.add(s.panel(x, y, 336, 210, Z.thing, own ? { ...PAPER, color: '#e2efd2', color2: '#c6dcb4' } : PAPER)); h.add(s.text(x, y + 76, s.line(GOOD[v.id].name), 30, INK, Z.thing + 1)); h.add(s.text(x, y + 14, t, t.split('\n').length > 2 ? 24 : 25, SOFT, Z.thing + 1));
        if (own) h.add(s.text(x, y - 72, s.say('yours'), 27, '#3f7a55', Z.thing + 1)); else h.add(s.button({ x: x, y: y - 68, w: 200, h: 60, label: String(v.cost), main: can, off: !can, size: 30, layer: Z.thing + 2, tag: can ? 'buy' : 'dear', go: () => { if (buy(ctx, g, v.id)) { ctx.platform.event('buy', { what: v.id }); hear(ctx, 'buy'); s.fx.burst({ look: 'soft', count: 20, life: [0.5, 1], speed: [80, 220], drag: 2, size: [13, 3], color: ['#ffe08a', '#fff6df'], pickColor: true, alpha: [1, 0], glow: true }, x, y); draw(); } } }));
      });
    };
    draw(); s.lead('buy');
  });
}

/** Fifteen clocks; a hundred good tugs give the brass stamp and the table of whom it meets when. */
export function bookScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), know = met(g); ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, 'room', 0, -760, Z.back, 1.6); s.box(0, 0, 1400, 2000, '#17392f', Z.back + 1).alpha = 0.55; head(s, s.say('book')); steps(s, 60);
    IDS.forEach((id, i) => {
      const x = (i % 3 - 1) * 232, y = 428 - Math.floor(i / 3) * 232, ok = know.includes(id), n = g.hits[id] ?? 0; s.panel(x, y, 220, 218, Z.thing, ok ? PAPER : SLATE); const a = pic(ctx, 'c-' + id, x, y + 18, Z.thing + 1, 0.7); if (!ok) a.alpha = 0.16; else pic(ctx, 'face-' + (n >= 100 ? 'glad' : 'calm'), x, y + 12, Z.thing + 2, 0.6).visible = false;
      s.text(x, y - 84, ok ? (id === 'twin' ? '3·5' : String(KINDS[id].every)) : '?', 28, ok ? INK : PALE, Z.thing + 2, { font: 'title' }); if (n >= 100) pic(ctx, 'medal3', x + 80, y + 66, Z.thing + 3, 0.8);
      s.spot({ x: x, y: y, w: 218, h: 216, layer: Z.thing, tag: ok ? 'clock' : 'unmet', alive: () => true, go: () => { if (ok) { hear(ctx, 'c-' + id, { volume: 0.6 }); page(id); } else { hear(ctx, 'nope'); s.float(x, y, s.say('unmet'), 28, CREAM); } } });
    }); s.lead('clock');
  });
  function page(id: Id): void {
    const h = new Heap(), back = s.onBack, n = g.hits[id] ?? 0; s.deep++; s.onBack = () => { h.clear(); s.deep--; s.onBack = back; };
    h.add(s.box(0, 0, 2400, 2400, '#06140fb0', Z.shade)); h.add(s.panel(0, 0, 680, 1060, Z.menu)); h.add(pic(ctx, 'c-' + id, -210, 380, Z.menu + 1, 1.15)); h.add(s.text(110, 450, s.line(CLOCKS[id].name), 38, INK, Z.menu + 1)); h.add(s.text(110, 392, wrap(s.line(CLOCKS[id].line), 27, 380), 27, SOFT, Z.menu + 1));
    h.add(s.text(110, 318, `${beatsOf(s, id)}\n${s.say('pays', KINDS[id].pay)}   ${s.say('winds', KINDS[id].wind + (has(g, 'spring') ? 1 : 0) + (has(g, 'spring2') ? 1 : 0))}`, 28, INK, Z.menu + 1));
    h.add(s.box(0, 238, 560, 26, '#d9c393', Z.menu + 1, 13)); const k = Math.min(1, n / 100); if (k > 0) h.add(s.box(-280 + 280 * k, 238, Math.max(26, 560 * k), 26, '#e0a945', Z.menu + 2, 13)); h.add(s.text(0, 238, `${Math.min(n, 100)} / 100  ${s.say('stamp')}`, 24, INK, Z.menu + 3));
    h.add(s.text(0, 188, s.say('meets'), 29, INK, Z.menu + 1));
    if (n >= 100) IDS.filter((v) => v !== id).forEach((v, i) => { const x = (i % 5 - 2) * 124, y = 96 - Math.floor(i / 5) * 164, ok = know.includes(v); const a = h.add(pic(ctx, 'c-' + v, x, y, Z.menu + 1, 0.48)); if (!ok) a.alpha = 0.2; h.add(s.text(x, y - 68, ok ? s.say('beats', meet(id, v)) : '?', 24, SOFT, Z.menu + 1)); }); else h.add(s.text(0, 20, `${s.say('stamp')}: 100`, 28, SOFT, Z.menu + 1));
    h.add(s.button({ x: 0, y: -450, w: 320, h: 92, label: s.say('back'), main: true, size: 31, layer: Z.menu + 2, tag: 'shut', go: () => s.onBack?.() })); s.lead('shut');
  }
}

/** Up to seven clocks in an order of one's own, and the word that brings the same night to a friend. */
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(), know = met(g); ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, 'street', 0, 0, Z.back); head(s, s.say('own')); s.panel(0, 502, 690, 98, Z.thing, SLATE); s.text(0, 502, wrap(s.say('ownNote'), 26, 640), 26, CREAM, Z.thing + 1);
    IDS.forEach((id, i) => { const x = (i % 5 - 2) * 138, y = 372 - Math.floor(i / 5) * 146, ok = know.includes(id); s.panel(x, y, 130, 138, Z.thing, ok ? PAPER : SLATE); const a = pic(ctx, 'c-' + id, x, y + 12, Z.thing + 1, 0.46); if (!ok) a.alpha = 0.2; s.text(x, y - 50, id === 'twin' ? '3·5' : String(KINDS[id].every), 24, ok ? INK : PALE, Z.thing + 2); s.spot({ x: x, y: y, w: 134, h: 142, layer: Z.thing, tag: 'pick', alive: () => true, go: () => { if (ok && g.own.length < 7) { g.own.push(id); hear(ctx, 'c-' + id, { volume: 0.5 }); save(ctx); draw(); } else hear(ctx, 'nope'); } }); });
    s.panel(0, -120, 690, 170, Z.thing, PAPER);
    const draw = (): void => {
      h.clear(); g.own.forEach((id, k) => { const x = (k - 3) * 94, a = h.add(pic(ctx, 'c-' + id, x, -112, Z.thing + 1, 0.52)); s.spot({ x: x, y: -116, w: 92, h: 150, layer: Z.thing + 2, tag: 'out', alive: () => a.alive, go: () => { g.own.splice(k, 1); hear(ctx, 'back', { volume: 0.5 }); save(ctx); draw(); } }); });
      const some = g.own.length > 0; h.add(s.panel(0, -262, 500, 84, Z.thing, SLATE)); h.add(s.text(0, -262, some ? toCode(g.own) : '…', 42, AMBER, Z.thing + 1, { font: 'body' }));
      h.add(s.button({ x: 130, y: -560, w: 400, h: 104, label: s.say('play'), main: true, off: !some, size: 34, layer: Z.hud, tag: 'play', go: () => ctx.goto('night', { own: [...g.own] }) })); h.add(s.button({ x: -218, y: -560, w: 220, h: 104, label: s.say('clear'), size: 29, layer: Z.hud, tag: 'clear', go: () => { g.own = []; save(ctx); draw(); } }));
    };
    draw(); s.text(0, -350, s.say('enter'), 27, CREAM, Z.thing);
    const field = ctx.ui.input({ anchor: 'center', dy: -412, width: 420, height: 64, size: 30, max: 12, placeholder: 'GHJ…', onEnter: (t) => { const c = fromCode(t); if (c) { g.own = c; save(ctx); field.value = ''; hear(ctx, 'buy'); draw(); } else { hear(ctx, 'nope'); s.float(0, -470, s.say('wrong'), 28, AMBER); } } });
    s.lead('pick');
  });
}

/** Eight taps with the steps tell how late the sound arrives on this device. */
export function tuneScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true);
  settle(s, () => {
    pic(ctx, 'room', 0, 0, Z.back); pic(ctx, 'sky-night', 0, 440, Z.back - 5); head(s, s.say('settings'), 'title');
    s.panel(0, 200, 660, 110, Z.hud, PAPER); s.text(0, 200, s.say('tune'), 32, INK, Z.hud + 1); const f = new Figure(s, 'kitchen', 0, -20, 1.2, Z.thing); s.panel(0, -210, 420, 80, Z.hud, SLATE); const v = s.text(0, -210, s.say('tuned', g.delay), 32, CREAM, Z.hud + 1, { room: 400 });
    let t = 0, taps: number[] = []; const every = 0.75, show = (): void => { v.setText(s.say('tuned', g.delay)); save(ctx); };
    s.each((dt) => { const was = t; t += dt; if (Math.floor(t / every) !== Math.floor(was / every)) { hear(ctx, 'step1', { volume: 0.9 }); hear(ctx, 'tick', { volume: 0.5 }); } f.frac = 0; f.tick(dt); });
    s.button({ x: 0, y: -340, w: 440, h: 130, label: s.say('tap'), main: true, size: 42, layer: Z.hud, tag: 'tap', go: () => undefined });
    const hit = (): void => { const p = (t - Math.min(ctx.input.age(), 0.2)) / every, d = (p - Math.round(p)) * every * 1000; f.hop = 1; taps.push(d); if (taps.length >= 8) { const q = [...taps].sort((a, b) => a - b); g.delay = Math.round(clamp((q[3] + q[4]) / 2, -60, 300) / 5) * 5; taps = []; show(); hear(ctx, 'buy'); } };
    s.each(() => { const p = ctx.input.pointer; if ((p.pressed && Math.abs(p.x) < 220 && Math.abs(p.y + 340) < 70) || ctx.input.pressed('rope1') || ctx.input.pressed('rope2') || ctx.input.pressed('rope3')) hit(); });
    s.button({ x: -170, y: -500, w: 300, h: 88, label: s.say('less'), size: 29, layer: Z.hud, tag: 'less', go: () => { g.delay = clamp(g.delay - 5, -60, 300); show(); } }); s.button({ x: 170, y: -500, w: 300, h: 88, label: s.say('more'), size: 29, layer: Z.hud, tag: 'more', go: () => { g.delay = clamp(g.delay + 5, -60, 300); show(); } });
    s.lead('tap');
  });
}

/** The tug that was forgotten twenty years ago. */
export function finalScene(ctx: Ctx): void {
  const s = new Stage(ctx); ctx.platform.mayLeave(true);
  settle(s, () => {
    s.box(0, 0, 1600, 2200, '#141d43', Z.back - 9); const night = pic(ctx, 'sky-night', -190, 90, Z.back, 1.9), day = pic(ctx, 'sky-dawn', -190, 90, Z.back + 1, 1.9), up = s.box(0, 1120, 1600, 1500, '#8fc3e2', Z.back - 8); s.box(0, -800, 1600, 1160, '#17213f', Z.back + 2); day.alpha = 0; up.alpha = 0; void night;
    const h = new Heap(); let done = false; speak(s, h, STREETS[4].tale, 0, 440, 660, Z.hud, 30);
    const cord = [-250, -60].map((y) => pic(ctx, 'rope', 0, y - 150, Z.thing - 1)); const grip = pic(ctx, 'grip', 0, -400, Z.thing, 1.7), glow = pic(ctx, 'pulse', 0, -400, Z.thing - 1, 2.4); s.each(() => { glow.alpha = done ? 0 : 0.5 + 0.35 * Math.sin(ctx.time.now * 2); });
    s.spot({ x: 0, y: -400, w: 260, h: 320, layer: Z.thing, tag: 'pull', alive: () => !done, go: () => {
      done = true; hear(ctx, 'hang'); void s.run(0.6, (k) => { grip.y = -400 - 70 * Math.sin(Math.PI * k); });
      void s.wait(1.1).then(async () => {
        h.clear(); void s.run(5, (k) => { day.alpha = k; up.alpha = k; });
        for (let i = 0; i < 6; i++) { hear(ctx, 'tower', { volume: 0.8 }); if (i > 1) hear(ctx, 'choir', { volume: 0.2 }); const a = pic(ctx, 'pulse', 182, 208, Z.thing, 1); void s.run(1.8, (k) => { a.scaleX = a.scaleY = 0.6 + 5 * easeOut(k); a.alpha = 0.8 * (1 - k); }).then(() => a.kill()); if (i === 1) speak(s, h, FINAL, 0, 440, 660, Z.hud, 30); await s.wait(1.5); }
        void s.run(0.4, (k) => { for (const a of [...cord, grip]) a.alpha = 1 - k; }); pic(ctx, 'yu-glad', -196, -420, Z.thing + 2, 1); s.panel(0, -170, 660, 100, Z.hud, PAPER); s.sign(0, -168, s.say('end'), 40, INK, Z.hud + 1); s.text(120, -300, s.say('long'), 34, AMBER, Z.hud); s.text(120, -350, wrap(s.say('longNote'), 26, 380), 26, CREAM, Z.hud); s.button({ x: 130, y: -520, w: 360, h: 104, label: s.say('street'), main: true, size: 33, layer: Z.hud, tag: 'street', go: () => ctx.goto('street') }); s.lead('street');
      });
    } }); s.lead('pull'); ready(ctx, 'yu-glad');
  });
}
