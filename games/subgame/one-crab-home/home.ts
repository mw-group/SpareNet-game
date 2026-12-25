// One home: the tide brings, the things are put in place, and when the marks are enough he dares to move.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, pic, room, sizeOf } from './art';
import { Board, type Loose, type Press } from './board';
import { INK, TINT } from './look';
import { PAINT, SHELLS, enough, free, freeWait, taken, thing, total, wash, worth, type Kind, type Put } from './rules';
import { keep, open, type Kept } from './state';
import { Page, broken, langOf, say, sk, write, type Lang } from './ui';
import { CRAB, EIGHT, GOODS, HOMES, KINDS, T, TENANTS } from './words';

const MOUTH = -262, OFFER = -408, HIGH = -575, LOW = -930;
export class Home {
  private k: Kept; private lang: Lang; private board: Board; private wave: Actor; private crab: Actor; private mood = ''; private bubble: { kill(): void }[] = []; private head: { kill(): void }[] = []; private under: { kill(): void }[] = []; private past: string[] = []; private hand: Actor | null = null; private age = 0; private sheet: Page | null = null; private coming = false; private room: Actor;
  constructor(private ctx: Ctx, private leave: (where: 'pack' | 'end') => void) {
    const k = (this.k = open(ctx)), i = k.home, s = SHELLS[i], cols = s.grid[0].length, rows = s.grid.length, c = Math.min(128, Math.floor(600 / cols), Math.floor(480 / rows)); this.lang = langOf(ctx);
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'beach'), layer: -50 }); this.room = ctx.world.spawn({ x: 0, y: 95, image: room(ctx, i, k.painted[i], c), layer: 0 }); this.wave = ctx.world.spawn({ x: 0, y: LOW, image: pic(ctx, 'wave'), layer: 18 });
    this.crab = ctx.world.spawn({ x: -282, y: 392, image: pic(ctx, 'scared'), layer: 16 });
    this.board = new Board(ctx, s, 0, 95, c, { place: (id, p, from) => this.place(id, p, from), away: (id, x, y, from) => this.away(id, y, from), tap: (id, tag) => this.tapped(id, tag), tell: (w) => this.tell(say(w === 'full' ? T.full : T.stuckTurn, this.lang), 2.4) }); this.board.kind = s.need[0]; this.board.puts = k.all;
    this.refresh(); if (k.round === 0 && !k.offers) { if (!k.seen.includes('home' + i)) { k.seen.push('home' + i); this.tell(say(HOMES[s.id][1], this.lang), 4); ctx.time.after(i ? 2.6 : 1.2, () => this.tide()); } else this.tide(); } else if (k.offers) this.tide(true); else if (k.round < 2) this.tide(); else this.choices();
  }
  get busy(): boolean { return this.sheet !== null; }

  // ───────── What stands around ─────────
  tell(text: string, seconds = 3.4, who: 'crab' | 'eight' | '' = ''): void {
    for (const a of this.bubble) a.kill(); const { ctx, lang } = this, t = write(ctx, 66, 0, broken(text, 16), 30, INK, 52, { wrap: lang === 0 ? 500 : 560 }), h = t.height + 34, y = Math.min(412, 466 - h / 2); t.y = y; const w = Math.max(200, t.width + 56), b = sk.panel({ x: 66, y, width: Math.min(560, w), height: h, style: 'talk', layer: 50 }), list: { kill(): void }[] = [t, b];
    if (who === 'eight') { const e = ctx.world.spawn({ x: 292, y: y - h / 2 - 40, image: pic(ctx, 'eight'), layer: 51 }); e.scaleX = e.scaleY = 0.55; list.push(e); } this.bubble = list; ctx.time.after(seconds, () => { if (this.bubble === list) { for (const a of list) a.kill(); this.bubble = []; } });
  }
  private header(): void {
    const { ctx, k, lang } = this, s = SHELLS[k.home], [kind, n] = s.need, v = total(s, k.all, kind), room = free(s, k.all), done = enough(s, k.all); for (const a of this.head) a.kill(); const h: { kill(): void }[] = (this.head = []), im = (x: number, y: number, name: string, sc: number, layer = 22): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, name), layer }); a.scaleX = a.scaleY = sc; h.push(a); return a; };
    h.push(sk.panel({ x: -50, y: 548, width: 590, height: 150, style: 'card', layer: 20 }), write(ctx, -322, 590, say(HOMES[s.id][0], lang), 34, INK, 22, { font: 'title', align: 'left', room: 330 })); im(118, 590, 'sand', 1.1); h.push(write(ctx, 144, 590, String(k.sand), 30, INK, 22, { align: 'left' }));
    im(-300, 527, 'mark' + kind, 1.3); h.push(write(ctx, -262, 528, `${v} / ${n}`, 40, done || v >= n ? '#2f8a5a' : TINT[kind], 22, { align: 'left' })); const w = 230, q = Math.min(1, v / n); h.push(sk.panel({ x: 20, y: 530, width: w, height: 26, style: 'slot', layer: 21 }));
    if (q > 0.06) h.push(sk.panel({ x: 20 - w / 2 + (w * q) / 2, y: 530, width: w * q, height: 22, style: { color: v >= n ? '#4fb87a' : TINT[kind], radius: 11, edge: 0 }, layer: 22 })); h.push(write(ctx, 146, 530, say(KINDS[kind], lang), 27, INK, 22, { align: 'left', room: 90 })); if (s.empty) h.push(write(ctx, 20, 494, say(T.roomLeft, lang, s.empty) + `  ${room} / ${s.empty}`, 24, room >= s.empty ? '#2f8a5a' : '#b0503c', 22, { room: 420 }));
    const mood = done ? 'happy' : v > n * 0.45 ? 'peek' : 'scared'; if (mood !== this.mood) { this.mood = mood; this.crab.setImage(pic(ctx, mood)); this.crab.scaleX = 0.6; this.crab.scaleY = 0.8; void this.crab.tween({ scaleX: 0.72, scaleY: 0.72 }, 0.3, 'back'); if (done) ctx.audio.play('ready', { volume: 0.7 }); }
  }
  private refresh(pop = ''): void {
    const { k } = this, list: Loose[] = k.mouth.map((id, i) => { const [w, h] = sizeOf(id), m = Math.min(1.05, 150 / (w * CELL), 96 / (h * CELL)); return { id, x: (i - (k.mouth.length - 1) / 2) * 170, y: MOUTH, scale: m, turn: 0, tag: 'mouth' }; });
    if (k.offers && this.shown) k.offers.forEach((id, i) => { const [w, h] = sizeOf(id), m = Math.min(1.3, 190 / (w * CELL), 124 / (h * CELL)); list.push({ id, x: (i - (k.offers!.length - 1) / 2) * 232, y: OFFER, scale: m, turn: 0, tag: 'offer' }); });
    this.board.puts = k.all; this.board.loose = list; this.board.draw(pop); this.header(); keep(this.ctx, k);
  }
  private shown = false;
  private snap(): void { const { all, mouth, offers, round, sand } = this.k; this.past.push(JSON.stringify({ all, mouth, offers, round, sand })); }
  back(): void { if (this.board.holding || this.coming) return; const q = this.past.pop(); if (!q) { this.ctx.audio.play('no', { volume: 0.4 }); return; } Object.assign(this.k, JSON.parse(q)); this.ctx.audio.play('undo', { volume: 0.6 }); if (this.k.offers) { this.shown = true; void this.wave.tween({ y: HIGH }, 0.5, 'out'); this.labels(); } this.refresh(); this.choices(); }

  // ───────── The tide ─────────
  private tide(again = false): void {
    const { ctx, k, lang } = this, i = k.home; if (this.coming) return; this.coming = true; this.board.buttonsAre([]); this.clear();
    if (!again) { const from = i >= 7 ? k.tenants.map((t, n) => [t, n] as const).filter((q) => q[0] && q[0].m < 4) : [], who = from.length ? ctx.random.pick(from) : null; k.offers = wash(i, k.round, [...k.all.map((p) => p.id), ...k.mouth], () => ctx.random.next(), who ? (who[0]!.m as Kind) : null); k.sender = who && k.offers.some((id) => thing(id).pts[who[0]!.m] >= 3) ? [k.offers.find((id) => thing(id).pts[who[0]!.m] >= 3)!, who[1]] : null; k.sand += 2; this.past = []; }
    if (!k.offers!.length) { k.offers = null; k.round++; this.coming = false; this.choices(); return; }
    ctx.audio.play('tide', { volume: 0.7 }); void this.wave.tween({ y: HIGH }, 1, 'out').then(() => { if (!this.wave.alive) return; this.coming = false; this.shown = true; ctx.audio.play('roll', { volume: 0.6 }); this.refresh(); for (const id of k.offers ?? []) { const a = this.board.actor(id); if (a) { const y = a.y; a.y = y - 130; void a.tween({ y }, 0.5, 'back'); } } this.labels(); this.choices(); this.board.aim((k.offers!.length - 1) * -116, OFFER);
      const first = i === 0 && k.round < 2; this.tell(say(first && k.round === 0 ? T.drag : first ? T.nail : k.round === 0 && i === 1 ? T.pick : T.pick, lang), first ? 9 : 2.6); if (first && k.round === 0) { this.hand?.kill(); this.hand = ctx.world.spawn({ x: 0, y: OFFER, image: pic(ctx, 'hand'), layer: 70 }); this.age = 0; } });
  }
  private clear(): void { for (const a of this.under) a.kill(); this.under = []; }
  private labels(): void {
    const { ctx, k, lang } = this; this.clear(); const want = SHELLS[k.home].need[0], n = k.offers!.length;
    k.offers!.forEach((id, i) => {
      const x = (i - (n - 1) / 2) * 232, q = thing(id), l = [0, 1, 2, 3].filter((e) => q.pts[e]); this.under.push(sk.panel({ x, y: -524, width: 222, height: 102, style: 'talk', layer: 21 }), write(ctx, x, -499, say(GOODS[id][0], lang), 27, INK, 25, { room: 204 }));
      l.forEach((e, j) => { const px = x + (j - (l.length - 1) / 2) * 68; const a = ctx.world.spawn({ x: px - 14, y: -546, image: pic(ctx, 'mark' + e), layer: 25 }); a.scaleX = a.scaleY = e === want ? 1 : 0.8; a.alpha = e === want ? 1 : 0.75; this.under.push(a, write(ctx, px + 16, -546, String(q.pts[e]), e === want ? 33 : 27, e === want ? TINT[e] : '#8a6a58', 25, {})); });
      if (k.sender?.[0] === id) { const a = write(ctx, x, -328, say(T.sent, lang, say(TENANTS[k.sender[1]][0], lang)), 24, '#a8482c', 26, { room: 204 }); this.under.push(a, sk.panel({ x, y: -330, width: Math.min(224, a.width * a.scaleX + 28), height: 38, style: 'talk', layer: 25 })); }
    });
  }
  private choose(id: string): void {
    const { ctx, k } = this; const rest = k.offers!.filter((q) => q !== id); k.offers = null; k.round++; this.shown = false; this.clear(); ctx.audio.play('ebb', { volume: 0.55 }); this.hand?.kill(); this.hand = null;
    for (const q of rest) { const a = this.board.actor(q); if (!a) continue; const g = ctx.world.spawn({ x: a.x, y: a.y, image: pic(ctx, q), layer: 19 }); g.scaleX = g.scaleY = a.scaleX; void g.tween({ y: a.y - 380, alpha: 0.2, angle: 20 }, 0.9, 'in').then(() => g.kill()); } void this.wave.tween({ y: LOW }, 1.1, 'in-out');
    if (!k.seen.includes(id)) { k.seen.push(id); this.tell(say(GOODS[id][1], this.lang), 3.6); }
  }
  private later(): void { const { k } = this; if (k.round < 2) { if (k.home === 0 && k.mouth.length) return; this.coming = true; this.ctx.time.after(1.3, () => { this.coming = false; if (this.board.holding) this.ctx.time.after(1.5, () => this.tide()); else this.tide(); }); } }

  // ───────── Putting things ─────────
  private place(id: string, p: Put, from: string): void {
    const { k } = this, s = SHELLS[k.home], kind = s.need[0]; this.snap(); k.all = [...k.all.filter((q) => q.id !== id), p]; k.mouth = k.mouth.filter((q) => q !== id); if (from === 'offer') this.choose(id); this.board.warn(null); this.refresh(id); this.choices();
    const w = worth(s, k.all, kind).find((q) => q.id === id); if (w?.pts) for (let n = 0; n < Math.min(w.pts, 12); n++) this.ctx.time.after(0.25 + n * 0.09, () => this.ctx.audio.play('claw', { volume: 0.35 }));
    if (w?.twice && w.pts) { this.ctx.audio.play('twice', { volume: 0.7 }); if (!k.seen.includes('twice')) { k.seen.push('twice'); this.tell(say(T.twice, this.lang), 4); } } else if (k.home === 1 && !k.seen.includes('turn') && k.round === 2) { k.seen.push('turn'); this.tell(say(this.ctx.input.device === 'touch' ? T.turn : T.turnK, this.lang), 4); }
    if (k.round < 2 && !k.offers && !this.coming) this.later();
  }
  private away(id: string, y: number, from: string): void {
    const { k, ctx } = this; if (id === 'bed' || from === 'offer' || (from === 'mouth' && y > -340)) { this.refresh(); return; } this.snap(); k.all = k.all.filter((q) => q.id !== id); k.mouth = k.mouth.filter((q) => q !== id);
    if (y < -340 && !k.offers) { ctx.audio.play('ebb', { volume: 0.4 }); this.tell(say(T.gone, this.lang, say(GOODS[id][0], this.lang)), 2.6); } else k.mouth.push(id); this.refresh(); this.choices();
  }
  private tapped(id: string, tag: string): void {
    if (tag === 'offer') { this.snap(); this.choose(id); this.k.mouth.push(id); }
    const p = this.board.any(id); if (p) { if (tag !== 'offer') this.snap(); this.k.mouth = this.k.mouth.filter((q) => q !== id); this.k.all = [...this.k.all, p]; this.ctx.audio.play('put' + thing(id).size); } else this.tell(say(T.full, this.lang), 2.4);
    this.refresh(id); this.choices(); if (this.k.round < 2 && !this.k.offers && !this.coming) this.later();
  }

  // ───────── What to do next ─────────
  private choices(): void {
    const { ctx, k, lang } = this, s = SHELLS[k.home], out: Press[] = []; if (this.coming) { this.board.buttonsAre([]); return; } const undo: Press = { x: 306, y: 498, w: 92, h: 60, label: say(T.undo, lang), style: 'side', size: 24, fn: () => this.back() }; if (this.past.length) out.push(undo);
    if (k.offers) { if (k.home > 0 && k.sand >= 2) out.push({ x: 0, y: -608, w: 300, h: 56, label: say(T.not, lang) + '  2', style: 'sea', size: 26, icon: 'sand', fn: () => { k.sand -= 2; k.offers = null; this.shown = false; this.clear(); this.refresh(); ctx.audio.play('ebb', { volume: 0.5 }); void this.wave.tween({ y: LOW }, 0.6, 'in').then(() => { k.sand -= 2; this.tide(); }); } }); }
    else if (k.round >= 2) {
      const done = enough(s, k.all), lost = freeWait(k.all, k.waited) ? null : taken(s, k.all, s.need[0]); this.board.warn(lost);
      const calm = k.home === 0 && done && !k.ended; if (!calm) out.push({ x: -176, y: -420, w: 330, h: 104, label: say(T.wait, lang), style: 'sea', size: 31, fn: () => this.wait() }); out.push({ x: calm ? 0 : 176, y: -420, w: 330, h: 104, label: say(T.run, lang), style: done ? 'main' : 'dull', size: 36, fn: () => this.go() });
      if (k.painted[k.home] < 0 && k.home > 0) out.push({ x: 0, y: -540, w: 330, h: 74, label: `${say(T.paint, lang)}  ${PAINT[k.home]}`, style: k.sand >= PAINT[k.home] ? 'side' : 'dull', size: 27, icon: 'sand', fn: () => this.brush() });
      if (done && !k.seen.includes('ready' + k.home)) { k.seen.push('ready' + k.home); this.tell(k.home === 0 ? say(T.ready, lang) : say(k.home % 2 ? EIGHT[k.home] : CRAB[(k.home / 2) % CRAB.length], lang), 5.5, k.home && k.home % 2 ? 'eight' : 'crab'); this.board.aim(calm ? 0 : 176, -420); }
    }
    this.board.buttonsAre(out);
  }
  private brush(): void {
    const { ctx, k } = this, i = k.home; if (k.sand < PAINT[i]) { ctx.audio.play('no', { volume: 0.5 }); this.tell(say(T.poor, this.lang), 2.2); return; } k.sand -= PAINT[i]; k.painted[i] = (i * 5 + ctx.random.int(0, 11)) % 12; ctx.audio.play('paint'); this.room.setImage(room(ctx, i, k.painted[i], this.board.c)); this.room.alpha = 0.3; void this.room.tween({ alpha: 1 }, 0.5); this.refresh(); this.choices();
  }
  private go(): void {
    const { ctx, k, lang } = this, s = SHELLS[k.home], v = total(s, k.all, s.need[0]); if (enough(s, k.all)) { k.best[k.home] = Math.max(k.best[k.home], v); keep(ctx, k); this.leave(k.home === 11 ? 'end' : 'pack'); return; }
    ctx.audio.play('no', { volume: 0.5 }); this.tell(v < s.need[1] ? say(T.short, lang, s.need[1] - v) : say(T.shortRoom, lang, s.empty), 3.4);
  }
  private wait(): void {
    const { ctx, k, lang } = this, s = SHELLS[k.home], gone = freeWait(k.all, k.waited) ? [] : [taken(s, k.all, s.need[0]), ...k.mouth.slice(0, -1)].filter((q): q is string => !!q);
    const doIt = (): void => { this.shut(); k.waited++; for (const id of gone) { const a = this.board.actor(id); if (a) { const g = ctx.world.spawn({ x: a.x, y: a.y, image: pic(ctx, id), layer: 17 }); g.scaleX = g.scaleY = a.scaleX; g.angle = a.angle; void g.tween({ x: a.x * 0.5, y: -700, angle: a.angle + 50 }, 1.5, 'in').then(() => g.kill()); } k.all = k.all.filter((p) => p.id !== id); k.mouth = k.mouth.filter((q) => q !== id); } this.past = []; this.board.warn(null); this.refresh(); this.board.buttonsAre([]); ctx.time.after(gone.length ? 0.5 : 0, () => this.tide()); };
    if (!gone.length) { if (freeWait(k.all, k.waited)) this.tell(say(T.waitFree, lang), 2); doIt(); return; }
    const p = (this.sheet = new Page(ctx, 100)); p.shade(0.45); p.panel(0, 40, 600, 380); p.text(0, 175, say(T.wait, lang), 38, INK, { font: 'title', room: 540 }); gone.slice(0, 3).forEach((id, i, l) => { const [w, h] = sizeOf(id); p.image((i - (l.length - 1) / 2) * 180, 88, pic(ctx, id), Math.min(1, 160 / (w * CELL), 90 / (h * CELL))); }); p.text(0, 6, say(T.waitAsk, lang, gone.map((id) => say(GOODS[id][0], lang)).join(lang === 0 ? ', ' : '、')), 28, INK, { wrap: 540 }); p.button(-146, -90, 270, 88, say(T.wait, lang), doIt, 'sea', 28); p.button(146, -90, 270, 88, say(T.no, lang), () => this.shut(), 'side', 30); p.back = () => this.shut(); p.first(1).point(); this.board.busy = true;
  }
  private shut(): void { this.sheet?.kill(); this.sheet = null; this.ctx.time.after(0.12, () => { this.board.busy = false; }); }
  update(dt: number): void {
    this.age += dt; if (this.sheet) { this.sheet.update(dt); return; } if (this.ctx.input.pressed('undo') && !this.board.holding) this.back(); this.board.update(dt);
    const h = this.hand; if (h) { if (this.board.holding) h.visible = false; else { h.visible = true; const u = (this.age % 2.6) / 2.6, bed = this.k.all.find((p) => p.id === 'bed')!, [bx, by] = this.board.middle(bed), e = Math.min(1, Math.max(0, (u - 0.2) / 0.5)), q = e * e * (3 - 2 * e); h.x = 26 + (bx + this.board.c - 26 + 26) * q; h.y = OFFER - 40 + (by - this.board.c - OFFER) * q; h.alpha = u < 0.1 ? u * 10 : u > 0.85 ? (1 - u) / 0.15 : 1; } }
  }
  kill(): void { this.sheet?.kill(); }
}
