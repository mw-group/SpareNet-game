// One climb: the queue on the road, swapping by drag or keys, what will happen shown over the heads, the front acts.

import type { Actor } from '../../../engine/api/core';
import { C, roadAt } from './art';
import { Fig, L, LANDS, place, Scene } from './common';
import { AGAIN, ahead, ALLIES, copy, FEWER, FLAG_PAY, FOES, GOLD, isAlly, line, LONGEST, maySwap, mix, OTHERS, over, PASS, pay, REST, STAGES, turn, WHOLE, type AllyId, type Done, type Id, type Queue } from './rules';
import { hear } from './sounds';
import { clamp, easeBack, Heap, lengthOf } from './stage';
import { BONK, JOIN, LEAVE, LORD, NAMES, OOPS, PLACES, told, type Line } from './words';

export interface Trip { n: number; team: (AllyId | null)[]; cloud?: boolean }
interface Mark { a: Actor[]; fig: Fig; dx: number; dy: number }

/** The queue of stage n with this team on its free places. */
export function fill(n: number, team: (AllyId | null)[]): (Id | null)[] { let i = 0; return STAGES[n].queue.map((id) => isAlly(id) ? team[i++] ?? null : id); }
export const atFirst = (n: number): AllyId[] => STAGES[n].queue.filter(isAlly);
/** Who is seen for the first time at stage n. */
const isNew = (n: number, id: Id): boolean => STAGES.findIndex((s) => s.queue.includes(id)) === n;

export class Play {
  private s: Scene; private trip: Trip; private q: Queue; private figs = new Map<number, Fig>();
  private past: Queue[] = []; private stepped = false; private sat = false; private busy = true; private fast = false; private ended = false; private turns = 0;
  /** Held by finger or mouse: which key, where it began, how long; and which swap it would be. */
  private held: { key: number; x: number; t: number } | null = null; private cand = -1; private looked = -1; private lookT = 0;
  /** Keys: whom the choice is on, and whether he has been picked up. */
  private cur = -1; private armed = false; private ring: Actor; private stickWas = 0;
  private marks: Mark[] = []; private dots: Actor[] = []; private links: [Fig, Fig][] = []; private seen = ''; private lamp: Actor;
  private info = new Heap(); private infoText = ''; private count: Actor; private hint: Actor[] = []; private hintText = ''; private hintT = 0;
  private finger: Actor; private lesson: boolean; private news: Id[]; private sheet: Heap | null = null; private group = 1; private keyNo = 100; private rest = 0;

  constructor(s: Scene, trip: Trip) {
    this.s = s; this.trip = trip;
    const { art, ctx, kept } = s, { n } = trip, cloud = !!trip.cloud, acts = kept.uses;
    this.q = cloud ? mix(line(trip.team, acts), 1, kept.trips, this.keyNo) : line(fill(n, trip.team), acts);
    this.keyNo += 10;
    s.pic(art.get('land-' + (cloud ? 'high' : LANDS[n])), 0, 0, L.back);
    s.steer = false;
    this.lamp = ctx.world.spawn({ x: 0, y: 0, image: art.get('front'), layer: L.mark + 4, tags: ['front'] }); this.ring = s.pic(art.get('place'), 0, 0, L.foot + 1); this.ring.visible = false; this.finger = s.pic(art.get('finger'), 0, 0, L.talk + 5); this.finger.visible = false;
    this.lesson = !cloud && n === 0 && !(kept.flags[0] & PASS);
    this.news = cloud ? [] : [...new Set(this.q.q.map((o) => o.id))].filter((id) => isNew(n, id) || isAlly(id) && ALLIES[id].from === n + 1);
    s.button({ x: -588, y: 312, w: 72, h: 68, icon: art.get('pause'), iconSize: 36, layer: L.hud, tag: 'pause', go: () => this.pause() });
    const name = cloud ? s.word('clouds') : `${n + 1}  ${s.line(PLACES[n])}`, half = lengthOf(name, 34) / 2;
    s.tag(-520 + half + 28, 312, name, 34);
    this.count = s.text(476, 312, '', 32, C.ink, L.hud + 1);
    s.plate('note', 495, 312, 250, 66, L.hud);
    if (!cloud) s.pic(art.get('pole-gold'), 598, 312, L.hud + 1, { width: 25, height: 54 });
    s.button({ x: 508, y: -292, w: 230, h: 104, label: s.word('go'), kind: 'main', color: C.cream, size: 46, layer: L.hud, tag: 'go', go: () => { void this.step(-1); } });
    s.button({ x: -508, y: -292, w: 230, h: 92, label: s.word('back'), icon: art.get('undo'), iconSize: 46, size: 30, layer: L.hud, tag: 'undo', go: () => this.undo() });
    s.onGround = (x, y) => this.press(x, y);
    s.each((dt) => this.tick(dt), () => true);
    this.lineUp(true);
    ctx.platform.event('level_start', { level: cloud ? 'clouds' : n + 1 });
    void s.wait(0.9).then(() => this.greet()).then(() => { this.busy = false; this.seen = ''; });
  }

  // ───────── the queue on the road ─────────

  private fig(key: number): Fig | undefined { return this.figs.get(key); }
  /** Makes everybody who is in the queue and lets them walk to their places. */
  private lineUp(first = false, order?: number[]): void {
    const q = this.q.q, keys = order ?? q.map((o) => o.key), n = keys.length;
    keys.forEach((key, i) => {
      const o = q.find((v) => v.key === key), p = place(i, n);
      let f = this.figs.get(key);
      if (!f && o) { f = new Fig(this.s, key, o.id); this.figs.set(key, f); f.jump(first ? p.x - 1250 - i * 30 : p.x - 700, p.k); f.hp = o.hp; f.max = o.max; }
      if (!f) return;
      f.toX = p.x; f.toK = p.k; f.level = i % 9 + 1;
      if (o && !order) { f.hp = o.hp; f.max = o.max; f.again = !!o.again; f.tired = this.q.tired.includes(key); }
    });
  }
  private quick(): number { return this.fast ? 0.35 : 1; }
  private async greet(): Promise<void> {
    const { s, trip } = this;
    if (trip.cloud) { await this.banner(s.word('wave', this.group)); return; }
    const joins = this.lesson ? [] : this.news.filter(isAlly).filter((a) => ALLIES[a].from === trip.n + 1 && a !== 'carrier').slice(0, 1);
    for (const a of joins) { const f = [...this.figs.values()].find((v) => v.id === a); if (f && !s.kept.told.includes(a)) { s.kept.told.push(a); s.save(); hear(s.ctx, 'twice', { volume: 0.5 }); void this.speak(f, JOIN[a], 3.4); } }
    if (trip.n === 14) { const f = [...this.figs.values()].find((v) => v.id === 'lord'); if (f) void this.speak(f, LORD[0], 3); }
    if (trip.n === 1) this.advise(s.word('hintHerb'), 9); else if (trip.n === 2) this.advise(s.word('hintLook'), 9);
  }
  private async banner(text: string): Promise<void> { const { s } = this, a = s.sign(0, 190, text, 64, C.cream, L.talk, { line: C.ink, width: 9 }); await s.run(0.35, (k) => { a.scaleX = a.scaleY = 0.6 + 0.4 * easeBack(k); a.alpha = k; }); void s.run(0.4, (k) => { a.alpha = 1 - k; }, 0.9).then(() => a.kill()); }
  private async speak(f: Fig, l: Line, time = 1.5): Promise<void> {
    const { s } = this, t = s.wrapped(s.line(l), 28, 420), a = s.tag(0, 0, t, 28, L.talk), wide = 150;
    s.each(() => { const x = clamp(f.x, -620 + wide + 60, 620 - wide - 60), y = Math.min(238, f.top + 58); for (const v of a) if (v.alive) { v.x = x; v.y = y; } }, () => a[0].alive);
    await s.run(0.16, (k) => { for (const v of a) v.alpha = k; });
    await s.wait(time); for (const v of a) v.kill();
  }

  // ───────── what will happen, over the heads ─────────

  private preview(): void {
    const { s } = this, q = this.q, look = this.looked >= 0 ? q.q.findIndex((o) => o.key === this.looked) : -1, cand = this.cand >= 0 && maySwap(q, this.cand) ? this.cand : -1, state = this.busy || this.ended ? 'none' : `${q.turn}/${q.q.map((o) => o.key + ':' + o.hp).join()}/${look}/${cand}`;
    if (state === this.seen) return;
    this.seen = state;
    for (const m of this.marks) for (const a of m.a) a.kill();
    this.marks = []; this.links = [];
    if (state === 'none') { this.wire(); return; }
    // Somebody further back is shown as if everybody before him had gone to the back.
    const base = look > 0 && cand < 0 ? { ...copy(q), q: [...copy(q).q.slice(look), ...copy(q).q.slice(0, look)] } : q, p = ahead(base, cand), from = this.fig(p.by);
    const { art } = s;
    for (const [key, hp] of p.hits) {
      const f = this.fig(key); if (!f) continue;
      const pic = s.pic(art.get(hp < 0 ? 'bad' : hp > 0 ? 'good' : 'none'), 0, 0, L.mark), num = s.sign(0, 0, hp > 0 ? '+' + hp : hp < 0 ? '−' + -hp : '0', 34, hp ? '#ffffff' : C.ink, L.mark + 1), all = [pic, num];
      this.marks.push({ a: all, fig: f, dx: 0, dy: 34 });
      if (from && f !== from) this.links.push([from, f]);
    }
    const side = (keys: Set<number>, icon: string, dx: number): void => { for (const key of keys) { const f = this.fig(key); if (!f) continue; const has = p.hits.has(key); this.marks.push({ a: [s.pic(art.get(icon), 0, 0, L.mark + 2)], fig: f, dx: has ? dx : 0, dy: has ? 40 : 30 }); if (from && !has) this.links.push([from, f]); } };
    side(p.sent, 'away', -56); side(p.twice, 'twice', 54);
    this.wire();
    const who = cand >= 0 ? this.fig(p.by) : this.fig(look >= 0 ? this.looked : q.q[0].key), o = who && q.q.find((v) => v.key === who.key);
    if (o) this.tell(o.id, o.act, !this.lesson && q.turn === 0 && look < 0 && cand < 0 && this.news.includes(o.id));
  }
  private wire(): void { while (this.dots.length < this.links.length * 7) this.dots.push(this.s.pic(this.s.art.get('arc'), 0, 0, L.arc)); }
  private follow(): void {
    for (const m of this.marks) for (const a of m.a) { a.x = m.fig.x + m.fig.off + m.dx; a.y = m.fig.top + m.dy - (m.a.length > 1 && a === m.a[1] ? -1 : 0); }
    this.dots.forEach((d, i) => {
      const l = this.links[Math.floor(i / 7)]; d.visible = !!l; if (!l) return;
      const [a, b] = l, k = (i % 7 + 1) / 8, x0 = a.x + a.off, x1 = b.x + b.off, y0 = a.top + 16, y1 = b.top + 66, h = 26 + Math.abs(x1 - x0) * 0.1;
      d.x = x0 + (x1 - x0) * k; d.y = Math.min(268, y0 + (y1 - y0) * k + Math.sin(k * Math.PI) * h);
    });
    const front = this.q.q[0], f = front && !this.busy && !this.ended ? this.fig(this.cand >= 0 && maySwap(this.q, this.cand) ? (this.cand === 0 ? this.q.q[1].key : front.key) : front.key) : undefined;
    this.lamp.visible = !!f; if (!f) this.lamp.y = 900; else { this.lamp.x = f.x + f.off; const hit = this.marks.some((m) => m.fig === f); this.lamp.y = f.top + (hit ? 86 : 32); }
  }
  /** The plate at the bottom: who it is and what he does when in front. */
  private tell(id: Id, act: number, fresh = false): void {
    const { s } = this, text = id + act + fresh;
    if (this.infoText === text) return;
    this.infoText = text; this.info.clear();
    const a = isAlly(id) ? ALLIES[id].acts[act] : FOES[id].act, w = 740, x = 0, y = -292, words = told(a, s.lang);
    this.info.add(s.plate('note', x, y, w, 112, L.hud));
    const face = this.info.add(s.pic(s.art.get(id), x - w / 2 + 58, y + 2, L.hud + 1)), k = isAlly(id) || !FOES[id].big ? 0.56 : 0.42; face.scaleX = face.scaleY = k;
    const size = lengthOf(words, 34) < w - 150 ? 34 : 28, t = s.wrapped(words, size, w - 150);
    this.info.add(s.text(x - w / 2 + 116, y + 28, (fresh ? s.word('newcomer') : '') + s.line(NAMES[id]), 28, fresh ? '#c4491f' : isAlly(id) ? '#b0611a' : '#336a82', L.hud + 1, { align: 'left' }));
    this.info.add(s.text(x - w / 2 + 116, y - (t.includes('\n') ? 21 : 18), t, t.includes('\n') ? 26 : size, C.ink, L.hud + 1, { align: 'left' }));
  }
  private advise(text: string, time = 3): void { if (this.hintText !== text) { for (const a of this.hint) a.kill(); this.hint = text ? this.s.tag(0, 236, this.s.wrapped(text, 30, 1050), 30, L.hud, 'dark') : []; this.hintText = text; } this.hintT = time; }

  // ───────── the hand ─────────

  private at(x: number, y: number): number {
    let best = -1, far = 1e9; const n = this.q.q.length, gap = place(0, n).gap;
    this.q.q.forEach((o, i) => { const f = this.fig(o.key); if (!f) return; const d = Math.abs(x - f.x); if (d < Math.max(gap / 2, 46) && y > f.y - 70 && y < f.top + 80 && d < far) { far = d; best = i; } });
    return best;
  }
  private press(x: number, y: number): void {
    if (this.s.deep) return;
    if (this.busy) { this.fast = true; return; }
    if (this.ended) return;
    this.cur = -1; this.armed = false;
    const i = this.at(x, y);
    if (i < 0) { this.looked = -1; return; }
    const key = this.q.q[i].key;
    this.held = { key: key, x: x, t: 0 }; this.looked = key; this.lookT = 0; hear(this.s.ctx, 'move', { volume: 0.3 });
  }
  private drag(dt: number): void {
    const { input } = this.s.ctx, h = this.held;
    if (!h) return;
    const i = this.q.q.findIndex((o) => o.key === h.key), f = this.fig(h.key), n = this.q.q.length, gap = place(0, n).gap, dx = clamp(input.pointer.x - h.x, -gap, gap);
    h.t += dt;
    if (i < 0 || !f) { this.held = null; return; }
    const want = Math.abs(dx) < gap * 0.36 ? -1 : dx > 0 ? i - 1 : i, there = want >= 0 && want + 1 < n, may = there && maySwap(this.q, want);
    if (want !== this.cand && there && !may) { this.advise(this.s.word('hintTired')); hear(this.s.ctx, 'nope', { volume: 0.4 }); }
    if (may && want !== this.cand) hear(this.s.ctx, 'move', { volume: 0.35 });
    this.cand = there ? want : -1;
    for (const v of this.figs.values()) v.pull = 0;
    f.pull = there && !may || !there ? dx * 0.2 : dx; f.level = 12;
    if (may) { const o = this.fig(this.q.q[want === i ? i + 1 : i - 1].key); if (o) o.pull = -Math.sign(dx) * gap * 0.92; }
    if (input.pointer.down) return;
    const swap = may ? want : -1; this.drop();
    if (swap >= 0) void this.step(swap); else if (Math.abs(dx) < 14) this.looked = h.key;
  }
  private drop(): void { this.held = null; this.cand = -1; this.looked = -1; for (const f of this.figs.values()) f.pull = 0; }
  private keys(): void {
    const { input } = this.s.ctx, x = input.stick('move').x, now = Math.abs(x) > 0.55 ? Math.sign(x) : 0, fresh = now !== this.stickWas && now !== 0, n = this.q.q.length;
    this.stickWas = now;
    if (this.busy) { if (input.pressed('use') || input.pressed('go')) this.fast = true; return; }
    if (this.ended || this.s.deep) return;
    if (fresh) {
      if (this.armed) this.letGo(); else hear(this.s.ctx, 'move', { volume: 0.35 });
      this.cur = this.cur < 0 ? (now > 0 ? 0 : 1) : clamp(this.cur - now, 0, n - 1); this.looked = this.q.q[this.cur].key; this.lookT = 0;
    }
    if (input.pressed('use')) {
      if (this.cur < 0) { this.cur = 0; this.looked = this.q.q[0].key; }
      else if (this.armed) { const c = this.cand; this.letGo(); void this.step(c); return; }
      else {
        const want = Math.min(this.cur, n - 2);
        if (!maySwap(this.q, want)) { this.advise(this.s.word('hintTired')); hear(this.s.ctx, 'nope', { volume: 0.4 }); }
        else { this.armed = true; this.cand = want; const g = place(0, n).gap, a = this.fig(this.q.q[want].key), b = this.fig(this.q.q[want + 1].key); if (a) a.pull = -g * 0.92; if (b) b.pull = g * 0.92; hear(this.s.ctx, 'move', { volume: 0.4 }); this.advise(this.s.word('hintArm')); }
      }
    }
    if (input.pressed('go')) { this.letGo(); void this.step(-1); }
    else if (input.pressed('undo')) { if (this.armed) this.letGo(); else this.undo(); }
  }
  private letGo(): void { this.armed = false; this.cand = -1; for (const f of this.figs.values()) f.pull = 0; }

  // ───────── a turn ─────────

  private async step(swap: number): Promise<void> {
    if (this.busy || this.ended) return;
    const { s } = this, { ctx } = s, before = this.q.q.map((o) => o.key);
    this.busy = true; this.fast = false; this.looked = -1; this.cur = -1; this.held = null; this.finger.visible = false;
    this.past.push(copy(this.q)); this.turns++;
    const wasHp = new Map(this.q.q.map((o) => [o.key, o.hp])), done = turn(this.q, swap);
    let order = before;
    for (const f of this.figs.values()) { f.pull = 0; f.tired = false; }
    if (swap >= 0) {
      order = [...before]; [order[swap], order[swap + 1]] = [order[swap + 1], order[swap]];
      const a = this.fig(order[swap]), b = this.fig(order[swap + 1]);
      // What was dragged stays where the hand left it.
      for (const f of [a, b]) if (f) { f.x += f.off; f.off = 0; }
      if (a) void s.run(0.3 * this.quick(), (k) => { a.dip = -16 * Math.sin(k * Math.PI); });
      hear(ctx, 'swap', { volume: 0.6 }); this.lineUp(false, order); await s.wait(0.32 * this.quick());
    }
    const me = this.fig(done[0]?.by ?? order[0]);
    if (me) me.again = false;
    for (const d of done) order = await this.show(d, order, wasHp);
    // He walks past everybody to the back.
    if (me && !me.dead && order.includes(me.key) && order.length > 1) {
      order = [...order.filter((k) => k !== me.key), me.key]; me.face = -1; me.level = 14; this.lineUp(false, order);
      const from = me.x, to = me.toX, far = 0.5 * this.quick(); me.still = true;
      await s.run(far, (k) => { me.x = from + (to - from) * k; me.dip = -50 * Math.sin(k * Math.PI); });
      me.still = false; me.dip = 0; me.face = 1;
    } else if (me) me.face = 1;
    this.lineUp();
    if (this.over()) { this.busy = false; await this.end(); return; }
    await s.wait(0.12 * this.quick());
    this.busy = false; this.seen = '';
    if (this.lesson && this.q.turn === 2 && swap >= 0) this.advise(s.word('hintGood'), 5);
  }
  private over(): 'won' | 'lost' | null { return over(this.q); }
  /** Shows what one act did; gives back who still stands, in order. */
  private async show(d: Done, order: number[], hp: Map<number, number>): Promise<number[]> {
    const { s } = this, { ctx } = s, me = this.fig(d.by);
    if (!me) return order;
    me.face = -1; me.lean = 0;
    const touched = [...d.hits.map((h) => h.key), ...d.twice, ...d.sent].map((k) => this.fig(k)).filter((f): f is Fig => !!f && f !== me);
    await s.run(0.16 * this.quick(), (k) => { me.up = 26 * Math.sin(k * Math.PI); me.squash = k > 0.8 ? 0.6 : 0; }); me.up = 0;
    // Something small flies over to everybody who is meant.
    if (touched.length) {
      const fly = [...new Set(touched)].map((f) => ({ f: f, a: s.pic(s.art.get('arc'), me.x, me.top, L.mark) })); for (const v of fly) v.a.scaleX = v.a.scaleY = 2;
      await s.run(0.22 * this.quick(), (k) => { for (const { f, a } of fly) { a.x = me.x + (f.x - me.x) * k; a.y = me.top - 40 + (f.top - 40 - me.top + 40) * k + Math.sin(k * Math.PI) * 70; } }); for (const v of fly) v.a.kill();
    }
    let i = 0;
    for (const h of d.hits) {
      const f = this.fig(h.key); if (!f) continue;
      const now = (hp.get(h.key) ?? f.hp) + h.hp; hp.set(h.key, now); f.hp = Math.max(0, now);
      if (h.hp < 0) { f.squash = 1; f.lean = 7; hear(ctx, (isAlly(f.id) ? 'ouch' : 'bonk') + (1 + (h.key + i) % 3), { volume: 0.55, rate: 1 + 0.06 * i }); const b = s.pic(s.art.get('bump'), f.x, f.top - 26, L.mark); void s.run(0.3, (k) => { b.scaleX = b.scaleY = 0.5 + k * 0.7; b.alpha = 1 - k; }).then(() => b.kill()); } else if (h.hp > 0) { f.squash = -0.5; hear(ctx, 'heal', { volume: 0.5 }); }
      const n = s.sign(f.x, f.top + 20, h.hp > 0 ? '+' + h.hp : h.hp < 0 ? '−' + -h.hp : '0', 50, h.hp < 0 ? '#ffd9c2' : '#d9ffd2', L.talk, { line: h.hp < 0 ? '#9c2f17' : '#26652f', width: 8 }), y = f.top + 16; void s.run(0.75, (k) => { n.y = y + 46 * k; n.alpha = k < 0.6 ? 1 : (1 - k) / 0.4; }).then(() => n.kill());
      i++;
    }
    for (const k of d.twice) { const f = this.fig(k); if (f) { f.again = true; f.squash = -0.6; hear(ctx, 'twice', { volume: 0.55 }); } }
    this.chat(d, me);
    await s.wait((d.hits.length || d.twice.length ? 0.4 : 0.15) * this.quick());
    for (const k of d.gone) this.leave(k);
    let left = order.filter((k) => !d.gone.includes(k));
    if (d.sent.length) {
      hear(ctx, 'send', { volume: 0.55 });
      for (const k of d.sent) { left = [...left.filter((v) => v !== k), k]; const f = this.fig(k); if (f) { f.face = -1; f.level = 14; void s.run(0.45, (t) => { f.dip = -44 * Math.sin(t * Math.PI); }).then(() => { f.dip = 0; f.face = 1; }); } }
      this.lineUp(false, left); await s.wait(0.42 * this.quick());
    } else if (d.gone.length) { this.lineUp(false, left); await s.wait(0.25 * this.quick()); }
    return left;
  }
  /** Somebody may say something: not every time. */
  private chat(d: Done, me: Fig): void {
    const hurt = d.hits.filter((h) => h.hp < 0).map((h) => this.fig(h.key)).filter((f): f is Fig => !!f), helped = d.hits.filter((h) => h.hp > 0).map((h) => this.fig(h.key)), t = this.turns;
    if (isAlly(me.id)) { if (hurt.some((f) => isAlly(f.id)) || helped.some((f) => f && !isAlly(f.id))) void this.speak(me, OOPS[me.id], 1.5); }
    else { const mate = hurt.find((f) => !isAlly(f.id)); if (mate && t % 2 === 0 && !d.gone.includes(mate.key)) void this.speak(mate, mate.id === 'lord' ? LORD[1] : BONK[t % 8 >> 1], 1.2); }
  }
  private leave(key: number): void {
    const { s } = this, f = this.fig(key); if (!f) return;
    this.figs.delete(key); f.badge = false; f.face = -1; f.still = true;
    if (isAlly(f.id)) {
      // Ours sit down on the grass above the road.
      this.sat = true; hear(s.ctx, 'sit', { volume: 0.6 }); const x0 = f.x, k0 = f.k; f.level = -8;
      void s.run(0.7, (k) => { f.up = 66 * k; f.k = f.toK = k0 + (0.6 - k0) * k; f.squash = 0.9 * k; f.x = x0 - 24 * k; }).then(() => { s.each(() => { f.squash = 0.9; }, () => !f.dead); const z = s.pic(s.art.get('tired'), 0, 0, L.fig - 7); s.each(() => { z.x = f.x + 34; z.y = f.top - 6; if (f.dead) z.kill(); }, () => z.alive); });
      this.seated.push(f);
    } else {
      hear(s.ctx, 'leave' + (1 + key % 3), { volume: 0.55 }); const x0 = f.x;
      if (key % 2 === 0 || f.big) void this.speak(f, f.id === 'lord' ? LORD[2] : LEAVE[key % 8 >> 1], 1.3);
      const p = s.pic(s.art.get('poof'), f.x, f.y + 20, L.fig - 1); void s.run(0.5, (k) => { p.scaleX = p.scaleY = 0.6 + k * 0.7; p.alpha = 1 - k; }).then(() => p.kill());
      f.level = 15; void s.run(1.5, (k) => { f.x = x0 - 620 * k * k - 60 * k; f.dip = -54 * Math.min(1, k * 4); f.alpha = k < 0.7 ? 0.999 : (1 - k) / 0.3; f.lean = -5; }).then(() => f.kill());
    }
  }
  private seated: Fig[] = [];
  private undo(): void {
    if (this.busy || !this.past.length) { hear(this.s.ctx, 'nope', { volume: 0.4 }); return; }
    this.q = this.past.pop()!; this.stepped = true; this.turns = Math.max(0, this.turns - 1); this.drop(); this.letGo();
    for (const f of this.seated) f.kill(); this.seated = [];
    hear(this.s.ctx, 'undo', { volume: 0.5 });
    const n = this.q.q.length; this.q.q.forEach((o, i) => { if (!this.figs.has(o.key)) { const f = new Fig(this.s, o.key, o.id), p = place(i, n); f.jump(p.x, p.k); this.figs.set(o.key, f); } });
    this.sat = !this.trip.cloud && this.q.q.filter((o) => isAlly(o.id)).length < this.trip.team.filter(Boolean).length;
    if (this.sat) { const have = this.q.q.map((o) => o.key); fill(this.trip.n, this.trip.team).forEach((id, key) => { if (id && isAlly(id) && !have.includes(key)) { const f = new Fig(this.s, key, id); f.jump(-560 + key * 90, 0.6); f.badge = false; f.up = 66; f.level = -8; f.still = true; this.seated.push(f); } }); }
    this.lineUp(); this.seen = '';
  }

  // ───────── all the time ─────────

  private tick(dt: number): void {
    const { s } = this, { input } = s.ctx;
    this.rest -= dt;
    if (!s.deep && !this.ended && this.rest <= 0) { this.drag(dt); if (input.device !== 'touch') this.keys(); if (input.pressed('pause')) this.pause(); else if (input.pressed('look') && !this.busy) { this.looked = this.q.q[Math.max(0, this.cur)]?.key ?? -1; this.lookT = -4; } }
    if (this.looked >= 0 && !this.held && this.cur < 0) { this.lookT += dt; if (this.lookT > 3.2) { this.looked = -1; this.lookT = 0; } }
    const on = this.cur >= 0 && !this.busy && !this.ended && this.q.q[this.cur] ? this.fig(this.q.q[this.cur].key) : undefined;
    this.ring.visible = !!on; if (on) { this.ring.x = on.x + on.off; this.ring.y = on.y; this.ring.scaleX = this.ring.scaleY = on.size * 1.25; }
    this.preview(); this.follow();
    const text = this.trip.cloud ? s.word('wave', this.group) : `${s.word('turns')} ${this.turns}/${STAGES[this.trip.n].gold}`; if (this.shownCount !== text) { this.shownCount = text; this.count.setText(text); this.count.alpha = !this.trip.cloud && (this.stepped || this.turns > STAGES[this.trip.n].gold) ? 0.45 : 1; }
    if (this.hintT > 0) { this.hintT -= dt; if (this.hintT <= 0) this.advise('', 0); }
    this.teach();
  }
  private shownCount = '';
  /** The very first climb: Go once, then one swap. */
  private teach(): void {
    if (!this.lesson || this.ended || this.stepped) { this.finger.visible = false; return; }
    const { s } = this, t = s.ctx.time.now, idle = !this.busy && !this.held && !s.deep && this.cand < 0;
    if (this.q.turn === 0) {
      if (idle) this.advise(s.word('hintFront'), 0.3); this.finger.visible = idle;
      const k = 0.5 + 0.5 * Math.sin(t * 4); this.finger.x = 560; this.finger.y = -330 + 14 * k; this.finger.layer = L.hud + 6;
    } else if (this.q.turn === 1) {
      const f = this.q.q[1] && this.fig(this.q.q[1].key); if (!f) return;
      if (!this.busy && !this.armed) this.advise(s.word('hintDrag'), 0.3); this.finger.visible = idle; const k = Math.min(1, t % 2.2 / 1.3), gap = place(0, this.q.q.length).gap;
      this.finger.x = f.x + 10 - gap * k * k * (3 - 2 * k); this.finger.y = f.y + 44; this.finger.alpha = t % 2.2 > 1.8 ? 0 : 1;
    } else this.finger.visible = false;
  }

  // ───────── rest and end ─────────

  private pause(): void {
    if (this.sheet || this.ended) return;
    const { s } = this, h = new Heap(); this.sheet = h;
    this.drop(); this.letGo(); s.deep++; s.ctx.platform.mayLeave(true);
    const close = (): void => { h.clear(); this.sheet = null; s.deep--; s.ctx.platform.mayLeave(false); this.rest = 0.25; s.onBack = null; };
    const veil = h.add(s.box(0, 0, 1700, 1000, C.ink, L.shade)); veil.alpha = 0.55;
    h.add(s.plate('sheet', 0, 0, 480, 470, L.sheet)); h.add(s.sign(0, 176, s.word('rest'), 44, C.ink, L.sheet + 1));
    h.add(s.button({ x: 0, y: 82, w: 370, h: 92, label: s.word('resume'), kind: 'main', color: C.cream, size: 34, layer: L.sheet + 1, tag: 'resume', go: close }));
    h.add(s.button({ x: 0, y: -28, w: 370, h: 84, label: s.word('again'), size: 30, layer: L.sheet + 1, tag: 'again', go: () => this.leaveFor('again') }));
    h.add(s.button({ x: 0, y: -132, w: 370, h: 84, label: s.word('map'), size: 30, layer: L.sheet + 1, tag: 'map', go: () => this.leaveFor('map') }));
    s.lead('resume'); s.onBack = close;
  }
  private leaveFor(where: 'again' | 'map' | 'next'): void {
    const { ctx } = this.s, { trip } = this;
    if (where === 'map') ctx.goto('map', { n: trip.n });
    else if (where === 'next') ctx.goto(trip.n === 14 ? 'gate' : 'pick', { n: trip.n + 1 });
    else if (trip.cloud) ctx.goto('pick', { cloud: true });
    else ctx.goto('pick', { n: trip.n, team: trip.team });
  }
  private async end(): Promise<void> {
    const { s, trip } = this, { ctx, kept, art } = s, won = this.over() === 'won', n = trip.n;
    this.ended = true; this.advise('', 0); this.finger.visible = false; this.info.clear(); this.seen = '';
    if (trip.cloud && won) {
      // The next group pushes in between.
      this.past = []; for (const o of this.q.q) o.hp = Math.min(o.max, o.hp + REST);
      hear(ctx, 'flag', { volume: 0.6 }); kept.far = Math.max(kept.far, this.group); kept.farTeam = kept.far === this.group ? trip.team.filter((a): a is AllyId => !!a) : kept.farTeam; s.save();
      this.group++; await s.wait(0.5); this.q = mix(this.q, this.group, kept.trips, this.keyNo); this.keyNo += 10; this.turns = 0; this.lineUp(); void this.banner(s.word('wave', this.group)); await s.wait(0.9); this.ended = false; this.busy = false; this.infoText = ''; return;
    }
    ctx.platform.event('level_end', { level: trip.cloud ? 'clouds' : n + 1, won: won, turns: this.turns });
    hear(ctx, won ? 'won' : 'lost', { volume: 0.7 });
    const y = 236, text = trip.cloud ? s.word('cloudEnd', this.group - 1) : s.word(won ? 'won' : this.q.turn >= LONGEST ? 'stuck' : 'lost'), head = s.tag(0, y, text, 36, L.talk, 'dark'); for (const a of head) a.alpha = 0; void s.run(0.4, (k) => { for (const a of head) a.alpha = k; });
    const old = kept.flags[n] ?? 0; let coins = 0;
    if (trip.cloud) { kept.trips++; s.save(); }
    else if (won) {
      const first = atFirst(n), slots = first.length, team = trip.team.filter((a): a is AllyId => !!a), whole = team.length === slots, others = team.filter((a) => !first.includes(a)).length >= 2;
      const now = (whole ? PASS | (this.sat ? 0 : WHOLE) | (others ? OTHERS : 0) | (!this.stepped && this.turns <= STAGES[n].gold ? GOLD : 0) : FEWER) | (old & PASS);
      const fresh = [WHOLE, OTHERS].filter((b) => now & b && !(old & b)).length + (now & PASS && !(old & PASS) ? 1 : 0);
      coins = (old & PASS ? AGAIN : pay(n)) + fresh * FLAG_PAY; kept.flags[n] = old | now; kept.coins += coins; if (whole) kept.teams[n] = [...trip.team]; s.save();
      await this.plant(now, old);
    }
    // Buttons stand where Go and Step back were, so that the hand need not travel.
    const more = won && !trip.cloud, h = new Heap(), under = L.hud + 6; for (const a of head) h.add(a);
    await s.wait(more ? 0.2 : 0.8);
    h.add(s.plate('sheet', 0, -292, 1262, 132, L.hud + 4));
    if (coins) { h.add(s.pic(art.get('coin'), -270, -292, L.hud + 5, { width: 58, height: 58 })); h.add(s.sign(-232, -292, '+' + coins, 42, C.ink, L.hud + 5, { align: 'left' })); hear(ctx, 'flag', { volume: 0.4 }); }
    if (more) { h.add(s.button({ x: 470, y: -292, w: 296, h: 100, label: s.word(n === 14 ? 'gateAgain' : 'next'), kind: 'main', color: C.cream, size: 36, layer: under, tag: 'next', go: () => this.leaveFor('next') })); h.add(s.button({ x: 176, y: -292, w: 260, h: 92, label: s.word('again'), size: 30, layer: under, tag: 'again', go: () => this.leaveFor('again') })); }
    else h.add(s.button({ x: 470, y: -292, w: 296, h: 100, label: s.word('again'), kind: 'main', color: C.cream, size: 36, layer: under, tag: 'again', go: () => this.leaveFor('again') }));
    if (!won && this.past.length) h.add(s.button({ x: 0, y: -292, w: 300, h: 92, label: s.word('back'), icon: art.get('undo'), iconSize: 46, size: 30, layer: under, tag: 'undo-end', go: () => { h.clear(); this.ended = false; this.busy = false; s.steer = false; this.infoText = ''; this.undo(); } }));
    h.add(s.button({ x: -478, y: -292, w: 270, h: 92, label: s.word('map'), size: 30, layer: under, tag: 'map', go: () => this.leaveFor('map') }));
    s.steer = true; s.lead(won && !trip.cloud ? 'next' : 'again');
  }
  /** Everybody walks a little further and plants the flags beside the road. */
  private async plant(now: number, old: number): Promise<void> {
    const { s } = this, n = this.trip.n, few = !(now & (WHOLE | OTHERS | GOLD)) && !!(now & FEWER);
    const list: [string, number, string][] = few ? [['f-fewer', FEWER, s.word('flagFewer')]] : [['f-pass', PASS, s.word('flagPass')], ['f-whole', WHOLE, s.word('flagWhole')], ['f-others', OTHERS, s.word('flagOthers')]], gold = !!(now & GOLD);
    // Wide words need wide spaces.
    const ours = this.q.q, m = ours.length; ours.forEach((o, i) => { const f = this.fig(o.key); if (f) { f.toX = 560 - i * Math.min(116, 420 / m); f.toK = 0.94; f.badge = false; f.again = f.tired = false; } });
    await s.wait(0.5);
    for (let i = 0; i < list.length; i++) {
      const [pic, bit, text] = list[i], has = !!(now & bit), x = few ? -300 : -520 + i * 232, y = roadAt(x) + 14, size = 1.5, pole = s.pic(s.art.get(gold ? 'pole-gold' : 'pole'), x, y + 50, L.fig + 16), f = s.pic(s.art.get(has ? pic : 'f-none'), x + 32, y + 92, L.fig + 17), t = s.tag(x, y - 46, s.wrapped(text, 24, 222), 24, L.fig + 18);
      if (!has) { f.alpha = 0.6; }
      hear(s.ctx, has ? 'flag' : 'move', { volume: 0.5, rate: 1 + i * 0.12 });
      await s.run(0.28, (k) => { const v = easeBack(k) * size; pole.scaleX = pole.scaleY = v; f.scaleX = f.scaleY = v; for (const a of t) a.alpha = k; });
    }
    if (gold) { const t = s.tag(-290, roadAt(-290) + 208, s.word('flagGold', STAGES[n].gold), 27, L.fig + 18, 'on'); if (!(old & GOLD)) hear(s.ctx, 'learn', { volume: 0.5 }); void s.run(0.3, (k) => { for (const a of t) a.alpha = k; }); }
  }
}
