// One brood: put the ducklings in order, see at once what each will be like tomorrow, and go out.
// The mother walks at the right and everybody looks at the one to the right. So on every card the right column (tomorrow) stands
// next to the left column (now) of the one it copies, and the sign that changes is joined to the sign it comes from.

import type { Actor, Ctx } from '../../../engine/api/core';
import { COATS, DAYS, INK, pic, ready } from './art';
import { AMBER, CREAM, easeOut, Heap, lengthOf, LIT, NIGHT, PAPER, RED, SOFT, Stage, wrap, Z, type Button } from './kit';
import { before, BROODS, done, fits, learns, RAINS, SPARE, today, walk, type Brood, type Duck, type Kind } from './rules';
import { hear, tune } from './sounds';
import { current, dayNumber, finish, gate, has, load, once, open, save, stars, starsOf } from './state';
import { GUEST, PLACES, TOLD, type Line } from './words';

export interface What { id?: number; daily?: boolean; own?: boolean }
const FEET = -206;

/** Sky, hills, water and bank of one time of day. */
export function land(s: Stage, day: number, sunX = 380): { hills: Actor; water: Actor } { const c = s.ctx, d = DAYS[day]; s.box(0, 0, 2600, 1600, d[0], Z.back); pic(c, 'sun', sunX, 230, Z.back + 1, 1.1); const hills = pic(c, 'hills' + day, 0, 160, Z.back + 3), water = pic(c, 'water' + day, 0, -10, Z.back + 6); s.box(0, -700, 2600, 900, d[7], Z.back + 7); pic(c, 'bank' + day, 0, -190, Z.back + 8); return { hills: hills, water: water }; }

/** A duck cut from paper: body, head, two feet and the signs of its habits, each a sheet of its own. */
export class Bird {
  readonly all: Actor[]; private footA: Actor; private footB: Actor; private body: Actor; private collar: Actor; private head: Actor; private pebble: Actor; private t = Math.random() * 9; hop = 0; tilt = 0; talk = 0;
  constructor(readonly s: Stage, readonly coat: number, public look: Duck, readonly kind: Kind | 'mom', layer: number, readonly k = 1) { const c = s.ctx, m = kind === 'mom', f = m ? 1.45 : 1; this.footA = pic(c, 'foot', 0, 0, layer, k * f); this.body = pic(c, m ? 'mb' : 'b' + coat, 0, 0, layer + 1, k); this.footB = pic(c, 'foot', 0, 0, layer + 2, k * f); this.collar = pic(c, 'collar', 0, 0, layer + 3, k * (m ? 1.5 : 1)); this.head = pic(c, m ? 'mh' : 'h' + coat, 0, 0, layer + 4, k); this.pebble = pic(c, 'pebble', 0, 0, layer + 5, k * (m ? 1.25 : 1)); this.all = [this.footA, this.body, this.footB, this.collar, this.head, this.pebble]; }
  kill(): void { for (const a of this.all) a.kill(); }
  put(x: number, y: number, dt: number, going = 0): void {
    this.t += dt * (going ? (this.kind === 'quick' ? 1.4 : 1) : 1); const m = this.kind === 'mom', k = this.k, f = m ? 1.5 : 1, L = this.look, c = this.s.ctx, w = going * Math.sin(this.t * 11), idle = Math.sin(this.t * (this.kind === 'quick' ? 7 : 2)) * (going ? 0 : this.kind === 'quick' ? 2.6 : 1.2), up = (this.hop + idle + Math.abs(w) * 5 + (this.kind === 'quick' ? 7 : 0)) * k, lean = w * 5 + this.tilt;
    this.hop *= Math.exp(-dt * 5); this.tilt *= Math.exp(-dt * 4); this.talk = Math.max(0, this.talk - dt); const foot = L[0] ? 'boot' : 'foot'; for (const [a, q] of [[this.footA, 1], [this.footB, -1]] as const) { a.setImage(ready(c, foot)); a.x = x + (q * 10 + q * w * 9) * k * f; a.y = y + (13 + Math.max(0, q * w) * 8 * going) * k * f + this.hop * k * 0.7; a.angle = -q * w * 16; }
    this.body.x = x; this.body.y = y + 48 * k * f + up; this.body.angle = lean; const hx = x + (36 * f - (this.kind === 'stubborn' ? 10 : 0)) * k, hy = y + 92 * k * f + up * 1.15 + w * 2; this.collar.visible = !!L[1]; this.collar.x = x + 31 * k * f; this.collar.y = y + 68 * k * f + up; this.collar.angle = lean - 14;
    // Whoever calls has the beak open; whoever copies no one looks away.
    this.head.x = hx; this.head.y = hy + (m ? 8 * k : 0); this.head.angle = lean * 0.6 - (this.talk > 0 ? 9 : 0); this.head.scaleX = this.kind === 'stubborn' ? -1 : 1; this.head.setImage(ready(c, m ? (L[2] ? 'mH' : 'mh') : (L[2] ? 'H' : 'h') + this.coat)); this.pebble.visible = !!L[3]; this.pebble.x = hx - 3 * k; this.pebble.y = hy + (m ? 58 : 33) * k; this.pebble.angle = lean;
  }
}

/** A row of signs, for a basket or a bubble. */
export function signs(s: Stage, h: Heap, d: (boolean | null)[], x: number, y: number, size: number, layer: number, down = false, gap = 1.06): Actor[] { return d.map((v, i) => { const X = x + (down ? 0 : i * size * gap), Y = y - (down ? i * size * gap : 0); return h.add(v === null ? s.dot(X, Y, size * 0.11, '#b5b0a4', layer) : pic(s.ctx, (v ? 't' : 'o') + i, X, Y, layer, size / 60)); }); }

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), w = (data ?? { id: 1 }) as What, number = dayNumber(), b: Brood = w.daily ? today(number) : w.own ? { ...BROODS[0], ...g.own!, id: 0, days: 0, way: [] } : BROODS[w.id! - 1], n = b.ducks.length, H = b.mom.length, limit = w.own ? 9 : b.days + SPARE, scene = w.daily ? number % 4 : w.own ? 1 : Math.floor((b.id - 1) / 6), coat = (i: number): number => (w.daily || w.own ? i % 6 : (b.id - 1) % 6 === 2 && i >= 0 ? 2 : (b.id - 1) % 6);
  const L = land(s, scene, 470), music = tune(ctx); s.busy = true; ctx.platform.mayLeave(true); ctx.platform.event('level_start', { level: w.daily ? 'daily' : w.own ? 'own' : b.id });
  // ───────── the far side: the place, and the people who walk along ─────────
  const far: Actor[] = b.id ? [pic(ctx, 'p' + b.id, -440, 128, Z.back + 4, 1.15)] : [pic(ctx, 'p' + (1 + (number % 24)), -440, 128, Z.back + 4, 1.15)]; const people: { a: Actor; n: string }[] = []; if (b.id >= 3) { people.push({ a: pic(ctx, 'am0', 250, 100, Z.back + 5, 0.86), n: 'am' }, { a: pic(ctx, 'xm0', 178, 94, Z.back + 5, 0.86), n: 'xm' }); if (b.id >= 18) people.push({ a: pic(ctx, 'kid0', 116, 88, Z.back + 5, 0.86), n: 'kid' }); } const tufts = [0, 1, 2, 3, 4, 5].map((i) => { const a = pic(ctx, ['pebble', 'p1', 'pebble', 'p1', 'pebble', 'pebble'][i], -600 + i * 236, -118 - (i % 3) * 8, Z.far, i % 2 && i < 4 ? 0.42 : 1.1); return a; });

  // ───────── who stands where ─────────
  const gap = n >= 5 ? 184 : n === 4 ? 200 : 226, slot = (i: number): number => (gap * n) / 2 - gap * i + (n >= 5 ? 14 : 0), mom = new Bird(s, 0, b.mom, 'mom', Z.thing, 0.86); let ducks = b.ducks.map((d) => d.slice()), order = ducks.map((_, i) => i); if (b.id !== 13) order.reverse();
  const birds = ducks.map((d, i) => new Bird(s, coat(i), d, b.kind[i], Z.thing + 4 + i * 6, 1.06)), X = ducks.map((_, i) => slot(order.indexOf(i) + 1)); let hist: { d: Duck[]; o: number[] }[] = [], pick = order[0], grab: { id: number; dx: number; far: number } | null = null, going = 0, busy = false, over = false, books: { d: Duck[]; o: number[]; h: typeof hist }[] = [], book = 0; const tags = ducks.map(() => -1), marks: (Actor | null)[] = ducks.map(() => null);
  const size = H === 4 ? 47 : 56, tall = H * size + 48, top = 14 + tall / 2, glasses = has(g, 'glasses');
  const cards = new Heap(), links = new Heap(), baskets = new Heap(), stones = new Heap(), bar = new Heap(), hint = new Heap(); let seen: { x: number; a: Actor[]; id: number }[] = [];

  /** Cards over everybody: now, tomorrow (and the day after with the long glasses), and what comes from whom. */
  function plan(): void {
    cards.clear(); links.clear(); seen = []; if (over) return; const next = walk(b.mom, ducks, b.kind, order), then = glasses ? walk(b.mom, next, b.kind, order) : null, half = size / 2 + 2, wide = (glasses ? 3 : 2) * (size + 4) + 14;
    const mx = slot(0), momA: Actor[] = [cards.add(s.panel(mx, top - tall / 2, size + 22, tall, Z.water, PAPER)), cards.add(s.text(mx, top - 19, s.say('mom'), Math.min(24, (size + 30) / Math.max(1, lengthOf(s.say('mom'), 1))), SOFT, Z.water + 2)), ...signs(s, cards, b.mom, mx, top - 40 - size / 2 + 2, size, Z.water + 2, true, 1)]; void momA;
    order.forEach((id, i) => {
      const x0 = slot(i + 1), a: Actor[] = [], cx = (k: number): number => x0 + (k - (glasses ? 1 : 0.5)) * (size + 4), on = pick === id, add = (q: Actor): void => { a.push(cards.add(q)); }; add(s.panel(x0, top - tall / 2, wide, tall, Z.water, on && ctx.input.device !== 'touch' ? { ...PAPER, border: { color: AMBER, width: 6 } } : PAPER)); add(s.box(cx(1), top - tall / 2 - 1, size + 4, tall - 12, '#ffe08a', Z.water + 1, 12));
      ['now', 'then', ...(glasses ? ['later'] : [])].forEach((k, j) => add(s.text(cx(j), top - 19, s.say(k), Math.min(24, (size + 6) / Math.max(1, lengthOf(s.say(k), 1))), j === 1 ? INK : SOFT, Z.water + 2))); const y0 = top - 40 - size / 2 + 2; for (const [j, d] of [ducks[id], next[id], ...(then ? [then[id]] : [])].entries()) for (const q of signs(s, cards, d, cx(j), y0, size - 5, Z.water + 3, true, size / (size - 5))) a.push(q); for (const q of a.slice(-H * (glasses ? 1 : 0) || a.length)) if (glasses) q.alpha = 0.7;
      // The sign that will change is larger and joined to where it comes from.
      const learnt = learns(ducks[id], i ? ducks[order[i - 1]] : b.mom, b.kind[id]), front = i ? slot(i) - (glasses ? 1 : 0.5) * (size + 4) : mx; for (const r of learnt) { const y = y0 - r * size, x1 = cx(1) + half, x2 = front - half; links.add(s.box((x1 + x2) / 2, y, Math.max(8, x2 - x1 + 10), 9, RED, Z.water + 2, 4)); links.add(s.dot(cx(1), y, half + 3, RED, Z.water + 2)); }
      if (b.kind[id]) { const t = s.say(b.kind[id]), q = Math.min(26, (gap - 30) / lengthOf(t, 1)); add(s.panel(x0, -240, lengthOf(t, q) + 28, 40, Z.hud, NIGHT)); add(s.text(x0, -240, t, q, CREAM, Z.hud + 2, { dark: true })); } seen.push({ x: x0, a: a, id: id });
    });
    wants(next); steps();
  }
  /** Baskets: what the guests want. A basket that will fit tomorrow shines. */
  const guest = (i: number): number => (b.id * 3 + i * 3 + (w.daily ? number : 0)) % 8, bw = 104 + H * 54, bx = (i: number): number => -500 + bw / 2 + i * (bw + 12);
  function wants(next: Duck[]): void {
    baskets.clear(); const f = fits(next, b.want), h = fits(ducks, b.want); b.want.forEach((q, i) => { const x = bx(i), ok = f[i] !== null; baskets.add(s.panel(x, 300, bw, 92, Z.hud, ok ? LIT : PAPER)); const p = baskets.add(pic(ctx, 'g' + guest(i), x - bw / 2 + 48, 304, Z.hud + 2, 0.54)); void p; signs(s, baskets, q, x - bw / 2 + 118, 300, 50, Z.hud + 2); if (h[i] !== null) baskets.add(s.box(x, 260, bw - 30, 7, RED, Z.hud + 3, 3)); });
  }
  b.want.forEach((q, i) => s.spot({ x: bx(i), y: 300, w: bw, h: 92, layer: Z.hud, tag: 'basket' + i, alive: () => !over, go: () => { hear(ctx, 'tap', { volume: 0.5 }); if (has(g, 'stream')) void yesterday(q); else if (b.id) say(s.line(GUEST[b.id - 1]), 4); } }));
  function steps(): void { stones.clear(); if (w.own) return; const k = Math.min(1, 5 / limit); for (let i = 0; i < limit; i++) { const x = 606 - (limit - 1 - i) * 62 * k; stones.add(pic(ctx, i < hist.length ? 'step-gone' : i === hist.length ? 'step-now' : 'step', x, 306, Z.hud, 0.82 * k + 0.05)); stones.add(s.text(x, 307, String(i + 1), 26, INK, Z.hud + 2, { font: 'title', dark: true })).alpha = i > hist.length ? 0.55 : 1; if (i === b.days - 1) stones.add(pic(ctx, 'star', x, 266, Z.hud + 1, 0.55)); } }

  // ───────── words ─────────
  let hintT = 0, hintNow = ''; function say(t: string, stay = 3): void { hintT = stay; if (hintNow === t) return; hintNow = t; hint.clear(); const q = wrap(t, 30, 860), rows = q.split('\n'), m = Math.max(...rows.map((r) => lengthOf(r, 30))) * 1.04 + 60; hint.add(s.panel(0, 206, m, 30 + rows.length * 38, Z.effect + 2, NIGHT)); hint.add(s.text(0, 206, q, 30, CREAM, Z.effect + 4, { dark: true })); }
  s.each((dt) => { if (hintT > 0 && (hintT -= dt) <= 0) { hint.clear(); hintNow = ''; } });

  // ───────── buttons ─────────
  let out: Button | null = null; function buttons(): void {
    bar.clear(); const add = (k: Button): Button => { for (const a of k.all) bar.add(a); return k; }; let x = -560; const small = (label: string, tag: string, go: () => void, off = false, wide = 150): void => { add(s.button({ x: x + wide / 2 - 60, y: -312, w: wide, h: 72, label: label, size: 27, layer: Z.hud, tag: tag, off: off, go: go })); x += wide + 12; };
    small(s.say('undo'), 'undo', undo, !hist.length, 168); small(s.say('redo'), 'redo', redo, !hist.length && !books.length, 168); if (has(g, 'tags') && b.want.length > 1) small(s.say('tag'), 'tagit', tagIt, false, 120); if (has(g, 'books')) small(s.say('book', book + 1), 'book', swap, false, 140); if ((g.rains[b.id] ?? 0) >= RAINS && b.way.length && !hist.length && b.id) small(s.say('help'), 'help', help, false, 220);
    out = add(s.button({ x: 498, y: -308, w: 252, h: 84, label: s.say('go'), size: 38, main: true, layer: Z.hud, tag: 'go', go: () => void leave() }));
  }
  const back = (): void => { if (busy) return; music.stop(); ctx.goto(w.daily ? 'pond' : w.own ? 'own' : 'map', { id: b.id }); }; s.button({ x: -580, y: 304, w: 88, h: 74, label: '<', size: 38, layer: Z.hud, tag: 'back', go: back }); s.onBack = back;
  function undo(): void { if (busy || !hist.length) return; const h = hist.pop()!; ducks = h.d; order = h.o.slice(); hear(ctx, 'page', { volume: 0.5 }); dress(); buttons(); plan(); }
  function redo(): void { if (busy) return; if (hist.length) { ducks = hist[0].d; order = hist[0].o.slice(); } hist = []; hear(ctx, 'page', { volume: 0.5 }); dress(); buttons(); plan(); }
  function swap(): void { if (busy) return; books[book] = { d: ducks, o: order.slice(), h: hist.slice() }; book = 1 - book; const q = books[book] ?? { d: b.ducks.map((d) => d.slice()), o: order.slice(), h: [] }; ducks = q.d; order = q.o.slice(); hist = q.h.slice(); hear(ctx, 'page', { volume: 0.6 }); dress(); buttons(); plan(); }
  function tagIt(): void { if (busy) return; tags[pick] = tags[pick] + 1 >= b.want.length ? -1 : tags[pick] + 1; marks[pick]?.kill(); marks[pick] = tags[pick] < 0 ? null : pic(ctx, 'g' + guest(tags[pick]), 0, 0, Z.tree + 4, 0.36); hear(ctx, 'move', { volume: 0.6 }); }
  function help(): void { if (busy) return; order = b.way[0].slice(); hear(ctx, 'mother', { volume: 0.6 }); plan(); }
  const dress = (): void => { birds.forEach((q, i) => { q.look = ducks[i]; }); };
  async function yesterday(want: Duck): Promise<void> {
    const h = new Heap(), rows = before(want), was = s.onBack, high = 150 + rows.length * 74, close = (): void => { h.clear(); s.deep--; s.onBack = was; }; s.deep++; s.onBack = close; h.add(s.box(0, 0, 2400, 2400, '#182544a0', Z.shade)); h.add(s.panel(0, 0, 760, high, Z.menu, PAPER)); h.add(s.text(-170, high / 2 - 48, s.say('was'), Math.min(30, 360 / lengthOf(s.say('was'), 1)), INK, Z.menu + 2)); signs(s, h, want, 60, high / 2 - 48, 46, Z.menu + 2); h.add(s.text(-190, high / 2 - 104, s.say('me'), 26, SOFT, Z.menu + 2)); h.add(s.text(190, high / 2 - 104, s.say('ahead'), 26, SOFT, Z.menu + 2));
    rows.forEach((r, i) => { const y = high / 2 - 156 - i * 72, x0 = (H - 1) * 30; signs(s, h, r.me, -190 - x0, y, 57, Z.menu + 2); signs(s, h, r.ahead, 190 - x0, y, 57, Z.menu + 2); h.add(s.text(0, y, '←', 40, RED, Z.menu + 2)); }); const k = s.button({ x: 325, y: high / 2 - 44, w: 72, h: 66, label: 'X', size: 28, layer: Z.menu + 2, tag: 'close', go: close }); for (const a of k.all) h.add(a); s.lead('close');
  }

  // ───────── hands ─────────
  function place(id: number, to: number): void { const at = order.indexOf(id); if (at === to || to < 0 || to >= n) return; order.splice(at, 1); order.splice(to, 0, id); hear(ctx, 'move', { volume: 0.5, rate: 1 + to * 0.06 }); told(); plan(); }
  s.onGround = (x, y) => { if (busy || over || y > top || y < -262) return; let best = -1, d = 100; order.forEach((id) => { if (Math.abs(x - X[id]) < d) { d = Math.abs(x - X[id]); best = id; } }); if (best < 0) return; pick = best; grab = { id: best, dx: X[best] - x, far: 0 }; hear(ctx, 'lift', { volume: 0.4 }); plan(); };
  let pushed = 0, steer = 0; function hands(dt: number): void {
    const I = ctx.input, p = I.pointer; if (grab) { if (!p.down) { grab.far < 14 && (birds[grab.id].hop = 14); if (grab.far < 14 && ducks[grab.id][2]) hear(ctx, 'quack', { volume: 0.5, rate: 0.9 + grab.id * 0.08 }); grab = null; hear(ctx, 'drop', { volume: 0.4 }); } else { const x = Math.max(slot(n) - 60, Math.min(slot(1) + 60, p.x + grab.dx)); grab.far = Math.max(grab.far, Math.abs(x - X[grab.id])); X[grab.id] = x; place(grab.id, Math.max(0, Math.min(n - 1, Math.round((slot(1) - x) / gap)))); } }
    if (I.device === 'touch' || s.deep) return; const st = I.stick('walk'), dir = Math.abs(st.x) > 0.55 ? Math.sign(st.x) : 0; steer -= dt;
    if (s.busy) { if (dir && (dir !== pushed || steer < 0)) { steer = dir !== pushed ? 0.4 : 0.18; const at = order.indexOf(pick); if (I.down('hold')) { place(pick, at - dir); birds[pick].hop = 10; } else { const to = Math.max(0, Math.min(n - 1, at - dir)); if (to !== at) { pick = order[to]; hear(ctx, 'move', { volume: 0.4 }); plan(); } } } if (I.pressed('ok')) void leave(); if (I.pressed('undo')) undo(); if (I.pressed('redo')) redo(); if (Math.abs(st.y) > 0.7 && !dir) { s.busy = false; s.lead(st.y > 0 ? 'basket0' : 'go'); } }
    else if (s.at && Math.abs(st.y) > 0.7 && ((s.at.y > 100 && st.y < 0) || (s.at.y < -200 && st.y > 0)) && steer < 0) { s.busy = true; s.at = null; steer = 0.4; } pushed = dir;
  }
  let told1 = false; function told(): void { if (b.id === 1 && !told1 && !g.days[1]) { told1 = true; hand?.kill(); hand = null; say(s.say('first'), 4); } }

  // ───────── out for a day ─────────
  async function leave(): Promise<void> {
    if (busy || over) return; busy = true; grab = null; hint.clear(); hintNow = ''; hand?.kill(); hand = null; const next = walk(b.mom, ducks, b.kind, order); hist.push({ d: ducks, o: order.slice() }); hear(ctx, 'mother', { volume: 0.45 }); await s.run(0.2, (k) => { for (const c of seen) for (const a of c.a) a.alpha = 1 - k; }); cards.clear(); links.clear(); seen = [];
    going = 1; let step = 0; const dusk = s.box(0, 0, 2600, 1600, '#223066', Z.tree + 8); dusk.alpha = 0; const x0 = [L.hills, ...far, ...people.map((p) => p.a), ...tufts].map((a) => a.x), speed = [30, ...far.map(() => 120), ...people.map(() => 40), ...tufts.map(() => 560)]; let was = 0;
    await s.run(1.7, (k) => { const e = k * k * (3 - 2 * k); [L.hills, ...far, ...people.map((p) => p.a), ...tufts].forEach((a, i) => { const back = i === 0 ? Math.sin(e * Math.PI) * 30 : speed[i] * (i > far.length + people.length ? e : Math.sin(e * Math.PI)); let x = x0[i] - back; if (i > far.length + people.length) while (x < -720) x += 1440; a.x = x; }); people.forEach((p, i) => p.a.setImage(ready(ctx, p.n + (Math.floor(k * 12 + i * 0.4) % 2)))); dusk.alpha = 0.3 * e; if (k * 1.7 > step * 0.09) { step++; hear(ctx, 'pat', { volume: 0.16 + 0.1 * Math.random(), rate: 0.8 + ((step * 7) % 5) * 0.12 }); } was = k; }); void was; going = 0; people.forEach((p) => p.a.setImage(ready(ctx, p.n + '0')));
    // The one behind lifts its foot just like the one ahead, a little late and not quite right.
    let k = 0; for (const id of order) { const l = learns(ducks[id], k ? ducks[order[k - 1]] : b.mom, b.kind[id]); if (l.length) { const ahead = k ? birds[order[k - 1]] : mom, me = birds[id]; ahead.hop = 12; ahead.tilt = 8; const x = X[id]; void s.wait(0.13).then(() => { me.hop = 20; me.tilt = -13; me.look = next[id]; hear(ctx, l.includes(2) && next[id][2] ? 'quack' : l.includes(0) ? 'splash' : 'learn', { volume: 0.45, rate: 0.9 + id * 0.07 }); l.forEach((r, i) => { const a = pic(ctx, (next[id][r] ? 't' : 'o') + r, x, FEET + 150, Z.effect, 1.25); void s.run(0.75, (q) => { a.y = FEET + 150 + 62 * easeOut(Math.min(1, q * 1.6)) + i * 66; a.scaleX = a.scaleY = 0.4 + 0.6 * easeOut(Math.min(1, q * 4)); a.alpha = q > 0.75 ? (1 - q) * 4 : 1; }).then(() => a.kill()); }); }); await s.wait(0.24); } k++; }
    ducks = next; await s.wait(0.55); dress(); if (done(ducks, b.want)) { await handOver(); dusk.kill(); return; } void s.run(0.4, (q) => { dusk.alpha = 0.3 * (1 - q); }).then(() => dusk.kill());
    if (hist.length >= limit) { await rain(); return; } busy = false; buttons(); plan(); if (b.id === 3 && hist.length === 1 && once(ctx, g, 'order')) say(s.say('order'), 4);
  }
  async function rain(): Promise<void> {
    say(s.say('rain'), 3.4); hear(ctx, 'rain', { volume: 0.6 }); g.rains[b.id] = (g.rains[b.id] ?? 0) + 1; save(ctx); ctx.platform.event('level_end', { level: b.id, sent: false }); const cloud = pic(ctx, 'cloud', -900, 250, Z.effect - 2, 2.4), drops: Actor[] = []; for (let i = 0; i < 46; i++) drops.push(pic(ctx, 'drop', -640 + ((i * 367) % 1280), 0, Z.effect - 3, 1)); let t = 0; await s.run(2.4, (k) => { t = k * 2.4; cloud.x = -900 + 900 * easeOut(Math.min(1, k * 2)) + 1100 * Math.max(0, k - 0.75) * 4; drops.forEach((a, i) => { a.y = 340 - ((t * 760 + i * 131) % 700); a.alpha = Math.min(1, k * 5, (1 - k) * 5); }); }); cloud.kill(); for (const a of drops) a.kill(); busy = false; redo();
  }
  async function handOver(): Promise<void> {
    over = true; const f = fits(ducks, b.want) as number[], days = hist.length; baskets.clear(); stones.clear(); bar.clear(); music.quiet(true); const at = b.want.map((_, i) => (i - (b.want.length - 1) / 2) * 236 - 40); const bk = f.map((_, i) => pic(ctx, 'basket', at[i], 420, Z.tree, 1)), gs = f.map((_, i) => pic(ctx, 'g' + guest(i), at[i] + 58, 480, Z.tree - 1, 0.9));
    await s.run(0.5, (k) => { bk.forEach((a, i) => { a.y = 420 - 330 * easeOut(k); gs[i].y = a.y + 82; }); }); hear(ctx, 'basket', { volume: 0.6 });
    for (let i = 0; i < f.length; i++) { const me = birds[f[i]], x = X[f[i]]; hear(ctx, 'quack', { volume: 0.6, rate: 1 + i * 0.12 }); await s.run(0.42, (k) => { jump[f[i]] = { x: x + (at[i] - 10 - x) * k, y: FEET + (100 - FEET - 6) * k + Math.sin(k * Math.PI) * 90 }; }); me.all.forEach((a, q) => { a.layer = Z.tree - 1 + q * 0.01; }); hear(ctx, 'basket', { volume: 0.5, rate: 1.1 }); }
    hear(ctx, 'mother', { volume: 0.6 }); await s.wait(0.35); hear(ctx, 'done', { volume: 0.6 }); const left = ducks.filter((_, i) => !f.includes(i)), star = starsOf(g, b.id); let fish = 0; if (w.daily) { if (g.daily !== number) { g.streak = g.daily === number - 1 ? g.streak + 1 : 1; g.daily = number; g.dailyBest = days; g.fish += 3; fish = 3; } else g.dailyBest = Math.min(g.dailyBest, days); save(ctx); } else if (b.id) fish = finish(ctx, g, b, days, left);
    ctx.platform.event('level_end', { level: w.daily ? 'daily' : b.id, sent: true, days: days }); const best = w.own ? true : days <= b.days, win = w.own ? 0 : best ? 2 : 1, H2 = s.lang; void H2; const tell: Line | undefined = star === 0 && b.id ? TOLD[b.id] : undefined;
    const p = s.panel(0, -188, 1000, 300, Z.hud, PAPER); void p; const title = s.say('fit'); s.text(-466, -92, title, 48, INK, Z.hud + 2, { align: 'left', font: 'title' }); if (win) for (let i = 0; i < 2; i++) { const a = pic(ctx, i < win ? 'star' : 'star-off', 300 + i * 84, -92, Z.hud + 2, 1.25); if (i < win) { a.visible = false; void s.wait(0.25 + i * 0.3).then(() => { a.visible = true; hear(ctx, 'star', { volume: 0.5, rate: 1 + i * 0.12 }); void s.run(0.3, (k) => { a.scaleX = a.scaleY = 1.6 - 0.6 * easeOut(k); }); }); } }
    const note = `${s.say('days', days)}   ${best ? s.say('quickest') : s.say('slower', b.days)}`; s.text(-466, -148, note, 30, best ? RED : SOFT, Z.hud + 2, { align: 'left' }); if (fish) { pic(ctx, 'fish', 316, -150, Z.hud + 2, 0.9); s.text(384, -150, '+' + fish, 34, INK, Z.hud + 2, { font: 'title' }); } if (tell) s.text(0, -206, wrap(s.line(tell), 27, 920), 27, SOFT, Z.hud + 2); else if (w.daily) s.text(0, -206, s.say('tomorrow'), 28, SOFT, Z.hud + 2);
    const to = current(g), list: [string, string, () => void][] = w.daily ? [[s.say('pond'), 'pond', () => ctx.goto('pond')]] : w.own ? [[s.say('own'), 'own', () => ctx.goto('own')], [s.say('pond'), 'pond', () => ctx.goto('pond')]] : [...(b.id < 24 && open(g, b.id + 1) ? [[s.say('next'), 'next', () => ctx.goto('play', { id: b.id + 1 })] as [string, string, () => void]] : [[s.say(b.id === 24 ? 'pond' : 'map'), 'next', () => ctx.goto(b.id === 24 ? 'pond' : 'map', { id: to })] as [string, string, () => void]]), [s.say('again'), 'again', () => ctx.goto('play', { id: b.id })], [s.say('map'), 'map', () => ctx.goto('map', { id: b.id })]];
    if (!w.daily && !w.own && b.id < 24 && !open(g, b.id + 1)) s.text(384, -206, s.say('needs', `${stars(g)} / ${gate(b.id + 1)}`), 28, RED, Z.hud + 3).visible = !tell; s.busy = false; list.forEach(([t, k, go], i) => s.button({ x: (i - (list.length - 1) / 2) * 312, y: -286, w: 292, h: 80, label: t, size: 32, main: i === 0, layer: Z.hud + 2, tag: k, go: () => { music.stop(); go(); } })); s.lead(list[0][1]); s.onBack = () => { music.stop(); list[list.length - 1][2](); };
  }

  // ───────── every frame ─────────
  const jump: Record<number, { x: number; y: number }> = {}; let time = 0; s.each((dt) => {
    time += dt; if (!busy && !over) hands(dt); L.water.x = Math.sin(time * 0.4) * 26; mom.put(slot(0), FEET, dt, going); order.forEach((id, i) => { const goal = slot(i + 1), held = grab?.id === id; if (!held) X[id] += (goal - X[id]) * Math.min(1, dt * 13); const j = jump[id]; birds[id].put(j ? j.x : X[id], j ? j.y : FEET + (held ? 22 : 0), dt, j ? 0 : going || (Math.abs(goal - X[id]) > 6 && !held ? 0.8 : 0)); const m = marks[id]; if (m) { m.x = X[id] - 22; m.y = FEET + 86; m.visible = !over; } if (pick === id && s.busy && ctx.input.device !== 'touch') { ring.visible = !busy && !over; ring.x = X[id]; ring.y = FEET - 14; } });
    if (hand) { const k = (time % 2.4) / 2.4, a = X[order[0]], c = slot(2); hand.x = a + (c - a) * Math.min(1, Math.max(0, (k - 0.2) * 1.8)) + 14; hand.y = FEET + 20; hand.alpha = Math.min(1, k * 8, (1 - k) * 6); }
  });
  const ring = s.box(0, 0, 110, 9, AMBER, Z.far + 2, 4); ring.visible = false; let hand: Actor | null = b.id === 1 && !g.days[1] ? pic(ctx, 'hand', 0, 0, Z.effect, 0.9) : null; hand && (hand.angle = 12);
  buttons(); plan(); if (b.id === 1 && !g.days[1]) say(s.say('drag'), 6); else if (ctx.input.device === 'keys' && b.id === 2 && once(ctx, g, 'keys')) say(s.say('keys'), 6); else if (b.id && !g.days[b.id]) say(s.line(GUEST[b.id - 1]), 4.5); else if (b.id) say(s.line(PLACES[b.id - 1]), 2); void out; void COATS;
  // Only so that an automatic playtest can follow.
  ctx.world.spawn({ x: 0, y: 0, tags: ['brood'], update: (a) => { a.state.order = order; a.state.busy = busy; a.state.over = over; a.state.day = hist.length; a.state.xs = order.map((_, i) => slot(i + 1)); a.state.way = b.way; } });
}
