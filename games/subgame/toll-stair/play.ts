// One trip on the stairs: a fight on every landing, a door that takes one thing after it (or gives one, on the way up).

import type { Actor } from '../../../engine/api/core';
import { C, faceOf, wallOf } from './art';
import { boxes, GROUND, L, Leaf, num, Scene } from './common';
import { beat, begin, bells, copy, deal, FOES as KINDS, GIVE_UP, HEAL, HEAL_UP, health, leave, offer, over, QUIET, sides, skill, take, turn, type Card, type Done, type Fight, type FoeId, type SkillId, type Trip } from './rules';
import { hear } from './sounds';
import { clamp, easeBack, easeOut, Heap } from './stage';
import { DOORS, DOORS_UP, FINDS, FOES, NAMES, TEXTS, YOU } from './words';

interface Body { img: Actor; bubble: Actor; num: Actor; bar: Actor[]; hp: Actor; beats: Actor; shell?: Actor; fire: Actor; x: number; k: number; hop: number; hurt: number; gone: number; shown: number }
export interface End { up: boolean; floors: number; done: boolean; gain: number; seal: SkillId | ''; left: { id: SkillId; floor: number }[]; cards: Card[] }
const FEET = GROUND - 24, DOOR = GROUND - 62;

export class Climb {
  private s: Scene; private trip: Trip; private f!: Fight; private bodies: Body[] = []; private leaves: Leaf[] = [];
  private state: 'fight' | 'door' | 'side' | 'gift' | 'busy' = 'busy'; private cur = -1; private hover = -1; private held: { i: number; x: number; y: number; far: boolean } | null = null; private last = { x: 1e9, y: 1e9 }; private stick = false;
  private wall: Actor; private wallNo = -1; private bar: Actor[] = []; private barNum: Actor; private barShown = -1; private ghost: Actor; private lamp: Actor;
  private head = new Heap(); private marks = new Heap(); private marked = ''; private tip = new Heap(); private tipText = ''; private hintT = 0; private talkers: Actor[] = [];
  private door: Actor | null = null; private slot: Actor | null = null; private chosen = -1; private gifts: Leaf[] = []; private shuffle: { kill(): void } | null = null; private sheet: Heap | null = null; private fast = false; private rest = 0; private lesson: boolean; private below = new Heap(); private arrows = new Heap(); private slow = 0; private finger: Actor;

  constructor(s: Scene, trip: Trip) {
    this.s = s; this.trip = trip; this.lesson = !trip.up && s.kept.trips === 0;
    const { art } = s;
    s.steer = false;
    this.wall = s.pic(art.get('wall-0'), 0, 0, L.back);
    s.plate('note', 0, -104, 672, 50, L.hud); this.bar = [s.box(0, -104, 654, 32, C.red, L.hud + 2, 3)]; this.ghost = s.box(0, -104, 10, 32, C.ink, L.hud + 3, 2); this.ghost.visible = false; this.ghost.alpha = 0.45;
    s.box(0, -104, 654, 32, C.ink, L.hud + 1, 3); this.barNum = s.text(0, -103, '', 30, C.paper, L.hud + 4);
    this.lamp = s.pic(art.get('spot'), 0, 0, L.card - 1); this.lamp.visible = false; this.finger = s.pic(art.get('finger'), 0, 0, L.talk + 6); this.finger.visible = false;
    s.button({ x: 312, y: 590, w: 72, h: 70, icon: art.get('pause'), iconSize: 38, layer: L.hud, tag: 'pause', go: () => this.pause() });
    s.onGround = (x, y) => this.press(x, y);
    s.each((dt) => this.tick(dt));
    s.ctx.platform.event('level_start', { level: (trip.up ? 'up ' : '') + (trip.floor + 1) });
    if (trip.atDoor) { this.scenery(); this.row(trip.cards, false); void (trip.up ? this.gift() : this.toll()); } else void this.floor();
  }
  private keep(): void { this.s.kept.trip = JSON.parse(JSON.stringify(this.trip)) as Trip; this.s.save(); }
  private get kind(): FoeId { return this.trip.crowd[this.trip.floor]; }
  private get depth(): number { return this.trip.up ? 9 - this.trip.floor : this.trip.floor; }

  // ───────── the landing ─────────

  private scenery(): void {
    const { s } = this, n = wallOf(this.depth); this.head.clear();
    if (n !== this.wallNo) { this.wallNo = n; this.wall.kill(); this.wall = s.pic(s.art.get('wall-' + n), 0, 0, L.back); }
    for (const a of s.tag(-222, 590, s.word('floor', this.depth + 1), 32, L.hud, 'dark', 260)) this.head.add(a);
  }
  /** Puts the cards into the field. */
  private row(cards: Card[], fight: boolean): void {
    const bs = boxes(cards), st = fight ? this.f : { hp: this.trip.hp, max: this.trip.max, last: 0, horn: false };
    while (this.leaves.length > cards.length) this.leaves.pop()!.kill();
    cards.forEach((c, i) => { let l = this.leaves[i]; if (!l || l.id !== c.id || l.dead) { const old = this.leaves.findIndex((v, k) => k > i && v.id === c.id); if (old >= 0) { l = this.leaves[old]; this.leaves.splice(old, 1); this.leaves.splice(i, 0, l); } else { l?.kill(); l = new Leaf(this.s, c.id); this.leaves[i] = l; } } l.set(bs[i], fight ? c : { ...c, down: false }, st); });
    while (this.leaves.length > cards.length) this.leaves.pop()!.kill();
  }
  private async floor(): Promise<void> {
    const { s, trip } = this, { art } = s; this.state = 'busy'; if (!trip.fight) trip.from = trip.hp; this.keep(); this.scenery(); s.ctx.audio.music(this.depth > 4 ? 'deep' : 'stairs', { volume: 0.38, fade: 3 });
    for (const b of this.bodies) this.drop(b); this.bodies = [];
    this.f = trip.fight ? copy(trip.fight) : begin(this.kind, this.lesson && !trip.floor ? this.few(trip.cards) : trip.cards, trip.hp, trip.max); trip.hp = this.f.hp; this.row(this.f.cards, true);
    const n = this.f.foes.length, k = [1.02, 0.78, 0.6, 0.5][n - 1], gap = [0, 300, 220, 166][n - 1];
    for (const a of s.tag(0, 510, s.line(FOES[this.kind]), 32, L.hud, 'note', 520)) this.head.add(a);
    this.f.foes.forEach((o, i) => {
      const x = (i - (n - 1) / 2) * gap, w = Math.min(200, 186 * k + 40), y = FEET - 30, b: Body = { img: s.pic(art.get(faceOf(this.kind)), x, FEET + 150 * k, L.foe + i), bubble: s.pic(art.get('beat'), 0, 0, L.foe + 6), num: s.sign(0, 0, '', 46, C.ink, L.foe + 7), bar: [s.box(x, y, w, 34, C.paper, L.foe + 3, 5), s.box(x, y, w - 6, 28, C.ink, L.foe + 4, 3), s.box(x, y, w - 6, 28, C.red, L.foe + 5, 3)], hp: s.text(x, y + 1, '', 30, C.paper, L.foe + 6), beats: s.text(x, y - 38, '', 28, C.paper, L.foe + 6), fire: s.pic(art.get('g-burn'), x - w / 2, y + 38, L.foe + 6), x: x, k: k, hop: 0, hurt: 0, gone: 0, shown: -1 };
      if (o.shell) b.shell = s.pic(art.get('shell'), x + w / 2 - 4, y + 38, L.foe + 6);
      if (this.kind === 'you' && !trip.up) { const v = this.trip.cards[0], p = s.pic(art.get(s.kept.last || v.id), x + 118, FEET + 104, L.foe + 1, { width: 92, height: 92 }); this.head.add(p); }
      this.bodies.push(b);
    });
    hear(s.ctx, 'step', { volume: 0.5 });
    await s.run(0.35, (t) => { for (const b of this.bodies) { b.img.y = FEET + 150 * b.k - 40 * (1 - easeOut(t)); b.img.alpha = t; } });
    if (this.kind === 'you' && !trip.up) await this.say(s.line(YOU[0]), 1.8);
    if (trip.floor === 0 && !trip.shuffled && !trip.up && !this.lesson) this.shuffle = s.button({ x: 60, y: 590, w: 250, h: 70, label: s.word('shuffle'), size: 27, layer: L.hud, tag: 'shuffle', go: () => this.again() });
    this.state = 'fight'; this.marked = '';
    if (this.lesson && trip.floor === 0) this.hint(s.word('hintTap'), 30);
    else if (this.kind === 'you' && trip.cards.length === 1 && QUIET.includes(trip.cards[0].id)) this.hint(s.word('hintQuiet'), 6);
    else if (this.f.foes[0].shell && !s.kept.told.includes('shell')) { s.kept.told.push('shell'); s.save(); this.hint(s.word('hintShell'), 6); }
  }
  /** The very first fight is learnt with four things; all ten are there at the door. */
  private few(cards: Card[]): Card[] { const is = (c: Card, k: 'hit' | 'guard'): boolean => skill(c.id).kind === k, out: Card[] = [], add = (c?: Card): void => { if (c && !out.includes(c) && out.length < 4) out.push(c); }; add(cards.find((c) => c.id === 'punch') ?? cards.find((c) => is(c, 'hit'))); add(cards.find((c) => c.id === 'arms') ?? cards.find((c) => is(c, 'guard'))); for (const c of cards.filter((v) => is(v, 'hit'))) if (out.length < 3) add(c); cards.forEach(add); return cards.filter((c) => out.includes(c)); }
  private drop(b: Body): void { for (const a of [b.img, b.bubble, b.num, ...b.bar, b.hp, b.beats, b.fire]) a.kill(); b.shell?.kill(); }
  private again(): void { const { trip, s } = this; if (trip.shuffled || this.f.turn || this.state !== 'fight') return; trip.shuffled = true; trip.cards = deal(s.kept.steps, () => s.ctx.random.range(0, 1)); this.shuffle?.kill(); this.shuffle = null; hear(s.ctx, 'page', { volume: 0.6 }); this.f = begin(this.kind, trip.cards, trip.hp, trip.max); this.row(this.f.cards, true); this.keep(); this.marked = ''; }

  // ───────── a turn ─────────

  private async use(i: number): Promise<void> {
    const { s } = this, { ctx } = s, c = this.f.cards[i];
    if (this.state !== 'fight' || !c) return;
    if (c.down) { hear(ctx, 'nope', { volume: 0.4 }); this.hint(s.word('hintTurn'), 3); return; }
    this.state = 'busy'; this.fast = false; this.shuffle?.kill(); this.shuffle = null; this.cur = this.cur >= 0 ? i : -1; this.hover = -1; this.clearMarks(); this.finger.visible = false; this.hint('', 0);
    const before = this.f.hp, d: Done = turn(this.f, i); this.trip.fight = over(this.f) ? null : copy(this.f); if (!over(this.f)) { this.trip.hp = this.f.hp; this.keep(); this.trip.hp = before; } const leaf = this.leaves[i], q = (): number => this.fast ? 0.4 : 1, sk = skill(c.id), front = this.bodies[d.hits[0]?.foe ?? 0];
    let hp = before;
    // The card leaps up, the heavier the slower.
    const heavy = clamp(c.w / 8, 0, 1); await s.run((0.16 + heavy * 0.14) * q(), (k) => { leaf.dy = 90 * easeOut(k); leaf.dx = ((front?.x ?? 0) - leaf.box.x) * 0.25 * k; leaf.tilt = -4 * k; });
    if (d.hits.length) {
      hear(ctx, 'hit' + (c.w < 2 ? 1 : c.w < 4 ? 2 : c.w < 7 ? 3 : 4), { volume: 0.55 + heavy * 0.3 });
      for (const h of d.hits) { const b = this.bodies[h.foe]; b.hurt = 1; this.burst(b, '−' + num(h.hp), 44 + heavy * 26); }
    } else if (d.hits.length === 0 && (sk.hit || sk.all || sk.echo || sk.sulk)) this.burst(this.bodies[0], '0', 44);
    if (d.block) { hear(ctx, 'guard', { volume: 0.55 }); this.pop(-190, -40, 'g-block', num(d.block)); }
    if (d.less) this.pop(-60, -40, 'g-less', num(d.less));
    if (d.heal > 0.04) { hear(ctx, 'heal', { volume: 0.5 }); hp += d.heal; this.setBar(hp); this.pop(200, -40, 'g-heal', num(d.heal)); }
    if (d.self) { hp -= d.self; this.setBar(hp); }
    if (this.f.horn) { hear(ctx, 'horn', { volume: 0.5 }); }
    if (sk.crack) for (const b of this.bodies) { b.shell?.kill(); b.shell = undefined; }
    await s.wait(0.3 * q());
    void s.run(0.2, (k) => { leaf.dy = 90 * (1 - k); leaf.dx *= 1 - k; leaf.tilt = -4 * (1 - k); }).then(() => { leaf.dy = leaf.dx = leaf.tilt = 0; });
    if (!d.fresh) this.row(this.f.cards, true); else { const all = this.f.cards.map((v) => ({ ...v, down: v === c })); this.row(all, true); }
    hear(ctx, 'page', { volume: 0.3 });
    if (d.burns.length) { hear(ctx, 'burn', { volume: 0.4 }); for (const b of d.burns) { this.bodies[b.foe].hurt = 0.6; this.burst(this.bodies[b.foe], '−' + num(b.hp), 38); } await s.wait(0.32 * q()); }
    for (const t of d.strikes) {
      const b = this.bodies[t.foe]; if (!t.raw && !t.back) continue;
      const loss = t.hp; await s.run(0.16 * q(), (k) => { b.hop = Math.sin(k * Math.PI); });
      if (loss > 0.04) { hp -= loss; hear(ctx, 'ouch' + (1 + t.foe % 3), { volume: clamp(0.35 + loss / 20, 0, 0.8) }); this.setBar(hp); this.pop(60 + t.foe * 40, -44, '', '−' + num(loss)); } else hear(ctx, 'guard', { volume: 0.4 });
      if (t.back) { b.hurt = 1; this.burst(b, '−' + num(t.back), 42); hear(ctx, 'hit2', { volume: 0.4 }); }
      await s.wait(0.16 * q());
    }
    this.setBar(this.f.hp);
    for (const i2 of d.dead) if (!this.bodies[i2].gone) { const b = this.bodies[i2]; b.gone = 0.001; hear(ctx, 'fall', { volume: 0.6 }); void s.run(0.7, (k) => { b.gone = k; }); }
    if (d.fresh) { await s.wait(0.12); this.row(this.f.cards, true); hear(ctx, 'fresh', { volume: 0.45 }); }
    const e = over(this.f);
    if (e === 'won') { await s.wait(0.5); await this.won(); return; }
    if (e === 'lost') { await s.wait(0.4); this.fell(); return; }
    this.state = 'fight'; this.marked = '';
    if (this.lesson && this.trip.floor === 0) { const now = this.f.turn; await s.wait(0.9); if (this.state !== 'fight' || this.f.turn !== now) return; const heavyNow = Math.max(...this.f.foes.map(beat)) >= 5, arms = this.f.cards.findIndex((v) => v.id === 'arms' && !v.down); if (heavyNow && arms >= 0) { this.hint(s.word('hintGuard'), 30); this.leaves[arms].lift = 14; } else if (this.f.turn === 1) this.hint(s.word('hintTurn'), 6); }
  }
  private setBar(v: number): void { this.trip.hp = v; }
  private burst(b: Body, text: string, size: number): void { const { s } = this, y0 = FEET + 170 * b.k, st = s.pic(s.art.get('star'), b.x, y0, L.mark), t = s.sign(b.x, y0, text, size, C.paper, L.mark + 1, { line: C.ink, width: 9 }); void s.run(0.7, (k) => { st.scaleX = st.scaleY = (0.6 + 0.5 * easeOut(Math.min(1, k * 3))) * (size / 46); st.alpha = k < 0.35 ? 1 : Math.max(0, 1 - (k - 0.35) * 4); t.y = y0 + 40 * easeOut(k); t.alpha = k < 0.7 ? 1 : (1 - k) / 0.3; }).then(() => { st.kill(); t.kill(); }); }
  private pop(x: number, y: number, icon: string, text: string): void { const { s } = this, all: Actor[] = [s.sign(x + 24, y, text, 42, C.paper, L.talk, { line: C.ink, width: 9 })]; if (icon) all.push(s.pic(s.art.get(icon), x - 26, y, L.talk, { width: 48, height: 48 })); void s.run(0.9, (k) => { for (const a of all) { a.y = y + 34 * easeOut(k); a.alpha = k < 0.7 ? 1 : (1 - k) / 0.3; } }).then(() => { for (const a of all) a.kill(); }); }
  private async won(): Promise<void> {
    const { s, trip } = this, { ctx } = s; ctx.platform.event('level_end', { level: (trip.up ? 'up ' : '') + (trip.floor + 1), won: true, hp: Math.round(this.f.hp) });
    for (const l of this.leaves) l.lift = 0;
    s.kept.deepest = Math.max(s.kept.deepest, trip.up ? 0 : trip.floor + 1);
    for (const b of this.bodies) this.drop(b); this.bodies = []; this.head.clear(); this.scenery();
    if (trip.floor === 9) { await this.bottom(); return; }
    const heal = Math.min(trip.max - trip.hp, trip.up ? HEAL_UP : HEAL); trip.hp = Math.min(trip.max, this.f.hp + heal); if (heal > 0.04) { hear(ctx, 'heal', { volume: 0.4 }); this.pop(200, -40, 'g-heal', num(heal)); }
    trip.atDoor = true; if (trip.up) trip.offer = offer(trip.cards, () => ctx.random.range(0, 1)); this.keep(); await (trip.up ? this.gift() : this.toll());
  }

  // ───────── the door ─────────

  private showDoor(): void { const { s } = this; this.door = s.pic(s.art.get('door'), 0, DOOR + 206, L.door); this.door.scaleX = this.door.scaleY = 0.92; hear(s.ctx, 'door', { volume: 0.4 }); }
  private async toll(): Promise<void> {
    const { s, trip } = this; this.state = 'busy'; this.showDoor(); this.row(trip.cards, false); this.keep();
    this.slot = s.pic(s.art.get('slot'), 0, DOOR + 128, L.door + 1); this.slot.alpha = 0; await s.run(0.3, (k) => { if (this.slot) this.slot.alpha = k; });
    void this.say(s.line(DOORS[trip.floor][0]), 3.2);
    // The later doors say who waits below.
    if (trip.floor >= 6) { const text = [1, 2].filter((k) => trip.floor + k < 10).map((k) => { const id = trip.crowd[trip.floor + k]; return s.word('next', s.line(FOES[id])) + '  ' + KINDS[id].one[0].beats.join('·'); }).join('\n'); for (const a of s.tag(64, 584, text, 24, L.hud, 'dark', 412)) this.below.add(a); }
    this.state = 'door'; this.chosen = -1; this.marked = '';
    if (trip.floor === 0 && s.kept.trips === 0 || !s.kept.told.includes('door')) { this.hint(s.word('hintDoor'), 30); if (!s.kept.told.includes('door')) { s.kept.told.push('door'); s.save(); } }
  }
  private put(i: number): void {
    const { s, trip } = this; if (this.state !== 'door') return;
    this.chosen = i; this.state = 'side'; hear(s.ctx, 'slot', { volume: 0.6 }); const st = { hp: trip.hp, max: trip.max, last: 0, horn: false }, bs = boxes(trip.cards);
    this.leaves[i].dx = this.leaves[i].dy = 0; this.leaves[i].set({ x: 0, y: DOOR + 128, w: 132, h: 176 }, { ...trip.cards[i], down: false }, st);
    const can = sides(trip.cards, i); this.arrows.clear();
    for (const d of can) { const k = i + d; this.leaves[k].set(bs[k], { ...trip.cards[k], w: trip.cards[k].w + trip.cards[i].w, down: false }, st, 'warm'); this.leaves[k].lift = 12; }
    trip.cards.forEach((_, k) => { if (k !== i && !can.includes(k - i as -1 | 1)) this.leaves[k].dim = true; });
    this.cur = this.cur >= 0 ? i + can[can.length - 1] : -1; this.marked = ''; this.hint(s.word('hintSide'), 99);
  }
  private takeBack(): void { const { trip, s } = this; if (this.state !== 'side') return; hear(s.ctx, 'page', { volume: 0.4 }); for (const l of this.leaves) { l.lift = 0; l.hidden = l.dim = false; } this.row(trip.cards, false); this.cur = this.cur >= 0 ? this.chosen : -1; this.chosen = -1; this.state = 'door'; this.marked = ''; this.hint('', 0); }
  private async give(d: -1 | 1): Promise<void> {
    const { s, trip } = this, i = this.chosen, id = trip.cards[i].id, { ctx } = s; this.state = 'busy'; this.hint('', 0); this.clearMarks();
    const gone = this.leaves[i], to = this.leaves[i + d]; hear(ctx, 'give', { volume: 0.6 });
    // Its weight goes over: a few marks fly from the slot to the neighbour.
    const bits = Array.from({ length: 7 }, () => s.pic(s.art.get('g-hit'), 0, DOOR + 128, L.talk)); await s.run(0.5, (k) => { bits.forEach((b, j) => { const t = clamp(k * 1.5 - j * 0.07, 0, 1); b.x = (to.box.x) * t + Math.sin(j * 2.4) * 40 * Math.sin(t * Math.PI); b.y = DOOR + 128 + (to.box.y - DOOR - 128) * t * t; b.visible = t > 0 && t < 1; }); gone.tilt = 0; }); for (const b of bits) b.kill();
    trip.left.push({ id: id, floor: trip.floor }); trip.cards = leave(trip.cards, i, d); this.leaves.splice(i, 1); for (const l of this.leaves) { l.lift = 0; l.hidden = l.dim = false; }
    this.row(trip.cards, false); to.lift = 26; void s.run(0.4, (k) => { to.lift = 26 * (1 - easeBack(k)); }).then(() => { to.lift = 0; });
    void s.run(0.35, (k) => { gone.lift = -30 * k; if (k > 0.9) gone.hidden = true; }).then(() => gone.kill());
    void this.say(s.line(DOORS[trip.floor][1]), 1.5); await s.wait(1.15); await this.through();
  }
  private async gift(): Promise<void> {
    const { s, trip } = this; this.state = 'busy'; this.showDoor(); this.row(trip.cards, false); void this.say(s.line(DOORS_UP), 2.4); this.keep();
    const st = { hp: trip.hp, max: trip.max, last: 0, horn: false }; this.gifts = trip.offer.map((id, i) => { const l = new Leaf(s, id); l.set({ x: i ? 124 : -124, y: DOOR + 186, w: 216, h: 268 }, { id: id, w: GIVE_UP, down: false }, st, 'warm'); return l; });
    this.hint(s.word('hintTake'), 6); await s.wait(0.3); this.state = 'gift'; this.cur = this.cur >= 0 ? 0 : -1; this.marked = '';
  }
  private async accept(i: number): Promise<void> {
    const { s, trip } = this; if (this.state !== 'gift') return; this.state = 'busy'; this.clearMarks(); hear(s.ctx, 'give', { volume: 0.6 }); trip.cards = take(trip.cards, trip.offer[i]); const l = this.gifts[i], other = this.gifts[1 - i]; this.gifts = []; this.leaves.push(l); this.row(trip.cards, false); void s.run(0.3, (k) => { other.lift = -30 * k; }).then(() => other.kill()); await s.wait(0.7); await this.through();
  }
  private async through(): Promise<void> {
    const { s, trip } = this, d = this.door, sl = this.slot; this.door = this.slot = null; this.below.clear(); hear(s.ctx, 'open', { volume: 0.5 });
    trip.floor++; trip.atDoor = false; this.keep(); this.shutTalk();
    const veil = s.box(0, 270, 760, 760, C.ink, L.hud + 8); veil.alpha = 0;
    await s.run(0.5, (k) => { if (d) { d.scaleX = 0.92 * (1 - k * 0.9); d.x = -125 * k; } if (sl) { sl.alpha = 1 - k; } veil.alpha = clamp(k * 2 - 1, 0, 1); }); d?.kill(); sl?.kill();
    this.scenery(); void s.run(0.4, (k) => { veil.alpha = 1 - k; }, 0.1).then(() => veil.kill()); await this.floor();
  }

  // ───────── the end of a trip ─────────

  private fell(): void {
    const { s, trip } = this; s.ctx.platform.event('level_end', { level: (trip.up ? 'up ' : '') + (trip.floor + 1), won: false }); hear(s.ctx, 'lost', { volume: 0.6 });
    if (!trip.again) { this.close(false); return; }
    const h = this.veil(420, 60), y = 60; h.add(s.sign(0, y + 140, s.word('lost'), 44, C.ink, L.sheet + 1));
    h.add(s.button({ x: 0, y: y + 30, w: 440, h: 108, label: s.word('again'), note: s.word('againNote'), kind: 'main', color: C.paper, size: 34, layer: L.sheet + 1, tag: 'retry', go: () => { h.clear(); s.deep--; this.sheet = null; trip.again = false; trip.fight = null; trip.hp = trip.from; for (const l of this.leaves) l.lift = 0; void this.floor(); } }));
    h.add(s.button({ x: 0, y: y - 96, w: 440, h: 88, label: s.word('giveUp'), size: 28, layer: L.sheet + 1, tag: 'give-up', go: () => { h.clear(); s.deep--; this.sheet = null; this.close(false); } })); s.lead('retry');
  }
  private close(done: boolean, seal: SkillId | '' = ''): void {
    const { s, trip } = this, { kept } = s, floors = done ? 10 : trip.floor, gain = bells(floors, done);
    kept.bells += gain; kept.trip = null; if (!trip.up) { kept.trips++; if (trip.cards.length) kept.last = trip.cards[0].id; } if (done && trip.up) { kept.ups++; } if (done && trip.again) kept.clean++;
    s.save(); const e: End = { up: trip.up, floors: floors, done: done, gain: gain, seal: seal, left: trip.left, cards: trip.cards }; s.ctx.goto('end', e);
  }
  private async bottom(): Promise<void> {
    const { s, trip } = this, { kept, ctx } = s;
    if (trip.up) { hear(ctx, 'found', { volume: 0.6 }); await s.wait(0.8); this.close(true); return; }
    const id = trip.cards[0].id, kind = skill(id).kind;
    for (const l of [YOU[1], YOU[2]]) await this.say(s.line(l), 2.6);
    const p = s.pic(s.art.get('find-' + kind), 0, 250, L.mark); p.scaleX = p.scaleY = 0; hear(ctx, 'found', { volume: 0.7 });
    await s.run(0.8, (k) => { p.scaleX = p.scaleY = 1.5 * easeBack(k); p.y = 120 + 130 * k; });
    const fresh = !kept.seals.includes(id); if (fresh) kept.seals.push(id); if (!kept.finds.includes(kind)) kept.finds.push(kind); s.save();
    const t = s.tag(0, 480, s.line(FINDS[kind]), 29, L.talk); await this.tapOr(9); for (const a of t) a.kill(); this.close(true, fresh ? id : '');
  }

  // ───────── talking and hints ─────────

  private skip: (() => void) | null = null;
  /** Goes on after a while, or at once when somebody taps. */
  private tapOr(time: number): Promise<void> { return new Promise((done) => { let ok = false; const go = (): void => { if (ok) return; ok = true; this.skip = null; done(); }; void this.s.wait(0.35).then(() => { if (!ok) this.skip = go; }); void this.s.wait(time).then(go); }); }
  private shutTalk(): void { for (const a of this.talkers) if (a.alive) a.kill(); this.talkers = []; }
  private async say(text: string, time: number): Promise<void> { this.shutTalk(); const all = this.s.tag(0, 512, text, 30, L.talk); this.talkers = all; await this.tapOr(time); for (const a of all) if (a.alive) a.kill(); }
  private hint(text: string, time: number): void { this.hintT = time; this.tell(text); }
  private tell(text: string): void { if (text === this.tipText) return; this.tipText = text; this.tip.clear(); if (text) for (const a of this.s.tag(0, -38, text, 27, L.hud + 5, 'dark', 690)) this.tip.add(a); }

  // ───────── the hand ─────────

  private at(x: number, y: number): number { return this.leaves.findIndex((l) => !l.hidden && Math.abs(x - l.box.x) <= l.box.w / 2 + 4 && Math.abs(y - l.box.y) <= l.box.h / 2 + 5); }
  private press(x: number, y: number): void {
    if (this.s.deep) return; this.cur = -1;
    if (this.skip) { this.skip(); if (this.state === 'busy') return; }
    if (this.state === 'busy') { this.fast = true; return; }
    if (this.state === 'gift') { const g = this.gifts.findIndex((l) => Math.abs(x - l.box.x) < l.box.w / 2 && Math.abs(y - l.box.y) < l.box.h / 2); if (g >= 0) void this.accept(g); return; }
    const i = this.at(x, y);
    if (this.state === 'side') { if (i === this.chosen || i < 0 && y > -80) this.takeBack(); else if (i >= 0) void this.give((i - this.chosen) as -1 | 1); return; }
    if (i >= 0) { this.held = { i: i, x: x, y: y, far: false }; hear(this.s.ctx, 'move', { volume: 0.35 }); }
  }
  private hold(): void {
    const h = this.held, p = this.s.ctx.input.pointer; if (!h) return; const l = this.leaves[h.i]; if (!l) { this.held = null; return; }
    const dx = p.x - h.x, dy = p.y - h.y; if (Math.hypot(dx, dy) > 16) h.far = true;
    if (this.state === 'door') { if (h.far) { l.dx = dx; l.dy = dy; } else l.lift = 14; if (!p.down) { this.held = null; l.lift = 0; if (!h.far || p.y > -90) { l.dx = l.dy = 0; this.put(h.i); } else void this.s.run(0.15, (k) => { l.dx = dx * (1 - k); l.dy = dy * (1 - k); }); } return; }
    const on = this.at(p.x, p.y) === h.i; l.lift = on ? 14 : 0;
    if (!p.down) { this.held = null; l.lift = 0; if (on) void this.use(h.i); }
  }
  private keys(): void {
    const { input } = this.s.ctx, st = input.stick('move'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.stick; this.stick = push;
    const ok = input.pressed('use') || input.pressed('go');
    if (this.skip && ok) { this.skip(); if (this.state === 'busy') return; }
    if (this.state === 'busy') { if (ok) this.fast = true; return; }
    if (input.pressed('undo') && this.state === 'side') { this.takeBack(); return; }
    if (input.pressed('shuffle') && this.shuffle) { this.again(); return; }
    if (fresh) {
      hear(this.s.ctx, 'move', { volume: 0.3 });
      if (this.state === 'gift') this.cur = this.cur < 0 ? 0 : st.x > 0 ? 1 : 0;
      else if (this.state === 'side') { const can = sides(this.trip.cards, this.chosen), want = st.x > 0 || st.y < 0 ? 1 : -1; if (can.includes(want)) this.cur = this.chosen + want; }
      else if (this.cur < 0) this.cur = Math.max(0, this.state === 'fight' ? this.f.cards.findIndex((c) => !c.down) : 0);
      else { const a = this.leaves[this.cur].box; let best = -1, far = 1e9; this.leaves.forEach((l, i) => { if (i === this.cur || this.state === 'fight' && this.f.cards[i].down) return; const x = l.box.x - a.x, y = l.box.y - a.y, along = x * st.x + y * st.y, side = Math.abs(x * st.y - y * st.x); if (along > 12 && along + side * 2 < far) { far = along + side * 2; best = i; } }); if (best >= 0) this.cur = best; }
    } else if (ok) {
      if (this.cur < 0) this.cur = this.state === 'fight' ? Math.max(0, this.f.cards.findIndex((c) => !c.down)) : this.state === 'side' ? this.chosen + sides(this.trip.cards, this.chosen)[0] : 0;
      else if (this.state === 'fight') void this.use(this.cur); else if (this.state === 'door') this.put(this.cur); else if (this.state === 'side') void this.give((this.cur - this.chosen) as -1 | 1); else void this.accept(this.cur);
    }
  }

  // ───────── all the time ─────────

  private clearMarks(): void { this.marks.clear(); this.marked = 'x'; this.ghost.visible = false; }
  /** What the card under the finger, the mouse or the choice would do. */
  private preview(): void {
    const { s } = this, i = this.held ? this.held.i : this.cur >= 0 ? this.cur : this.hover, sig = `${this.state}/${i}/${this.f?.turn}/${this.trip.floor}`;
    if (sig === this.marked) return; this.marked = sig; this.marks.clear(); this.ghost.visible = false;
    if (this.state === 'gift') { const id = this.trip.offer[i]; this.tell(this.cur >= 0 && id ? s.line(NAMES[id]) + (s.lang === 'en' ? ': ' : '：') + s.line(TEXTS[id]) : this.hintT > 0 ? this.tipText : ''); return; }
    if (this.state !== 'fight' && this.state !== 'door') return;
    const c = (this.state === 'fight' ? this.f.cards : this.trip.cards)[i];
    if (!c) { if (this.hintT <= 0) this.tell(''); return; }
    if (this.hintT <= 0 || this.state === 'fight' && !this.lesson) { this.hintT = 0; this.tell(s.line(NAMES[c.id]) + (s.lang === 'en' ? ': ' : '：') + s.line(TEXTS[c.id])); }
    if (this.state !== 'fight' || c.down) return;
    const f = copy(this.f), d = turn(f, i);
    this.f.foes.forEach((o, k) => { const loss = o.hp - f.foes[k].hp, b = this.bodies[k]; if (loss < 0.04 || !b) return; const dead = d.dead.includes(k), y = FEET + 96 * b.k; for (const a of [s.plate('main', b.x, y, 118, 66, L.mark), s.sign(b.x, y, '−' + num(loss), dead ? 42 : 38, C.paper, L.mark + 1)]) this.marks.add(a); });
    const diff = f.hp - this.f.hp; if (Math.abs(diff) > 0.04) { const text = (diff > 0 ? '+' : '−') + num(Math.abs(diff)); this.marks.add(s.plate(diff > 0 ? 'note' : 'dark', 268, -104, 104, 62, L.hud + 6)); this.marks.add(s.sign(268, -103, text, 34, diff > 0 ? '#2f7a4f' : C.paper, L.hud + 7)); if (diff < 0) { const w = 654 * Math.min(this.f.hp, -diff) / this.f.max, end = -327 + 654 * this.f.hp / this.f.max; this.ghost.visible = true; this.ghost.scaleX = w / 10; this.ghost.x = end - w / 2; } }
  }
  private tick(dt: number): void {
    const { s } = this, { input } = s.ctx, p = input.pointer; this.slow += dt; this.rest -= dt;
    if (this.barShown !== this.trip.hp) { const v = this.barShown < 0 ? this.trip.hp : this.barShown + (this.trip.hp - this.barShown) * Math.min(1, dt * 10); this.barShown = Math.abs(v - this.trip.hp) < 0.05 ? this.trip.hp : v; const k = clamp(this.barShown / this.trip.max, 0, 1); this.bar[0].scaleX = Math.max(0.001, k); this.bar[0].x = -327 * (1 - k); this.barNum.setText(`${s.word('strength')} ${Math.max(0, Math.ceil(this.barShown - 0.05))}/${this.trip.max}`); }
    if (!s.deep && this.rest <= 0) {
      this.hold();
      if (input.device !== 'touch') { this.keys(); if (input.device === 'keys' && (p.x !== this.last.x || p.y !== this.last.y)) { if (this.last.x < 1e8) { this.hover = this.at(p.x, p.y); this.cur = -1; } this.last = { x: p.x, y: p.y }; } }
      if (input.pressed('pause')) this.pause();
    }
    this.bodies.forEach((b, i) => this.body(b, i, dt));
    this.preview();
    const on = this.cur >= 0 && !s.deep && this.state !== 'busy' ? (this.state === 'gift' ? this.gifts : this.leaves)[this.cur] : undefined; (this.state === 'gift' ? this.gifts : this.leaves).forEach((l) => { if (this.state !== 'side' && !this.held && this.state !== 'busy') l.lift = l === on ? 20 : this.lesson && l.lift === 14 && l.id === 'arms' && this.hintT > 0 ? 14 : 0; });
    if (this.state === 'side') this.leaves.forEach((l, i) => { if (i !== this.chosen && !l.hidden) l.lift = i === this.cur ? 26 : 10; });
    if (this.hintT > 0) { this.hintT -= dt; if (this.hintT <= 0) { this.tell(''); this.marked = ''; } }
    this.teach();
  }
  private body(b: Body, i: number, dt: number): void {
    const o = this.f.foes[i], t = this.slow + i * 1.7, y = FEET + 150 * b.k, gone = b.gone; b.hurt = Math.max(0, b.hurt - dt * 4);
    b.img.scaleX = b.k * (1 + 0.1 * b.hurt); b.img.scaleY = b.k * (1 + Math.sin(t * 1.6) * 0.008 - 0.12 * b.hurt); b.img.y = y - 150 * b.k * 0.12 * b.hurt - 34 * b.hop - 60 * gone; b.img.angle = -gone * 24; if (gone || b.img.alpha < 1 && this.state !== 'busy') b.img.alpha = 1 - gone;
    const live = o.hp > 0, bt = beat(o), at = Math.min(292, b.x + 122 * b.k); b.bubble.visible = b.num.visible = live && this.state !== 'busy' || live && b.hop > 0; b.bubble.x = b.num.x = at; b.bubble.y = y + 160 * b.k; b.num.y = b.bubble.y - 1; b.bubble.scaleX = b.bubble.scaleY = Math.max(0.78, b.k) * (bt >= 9 ? 1.18 : 1); const hard = bt >= 9 ? 'beat-hard' : 'beat'; if (b.shown !== o.i * 1000 + bt) { b.shown = o.i * 1000 + bt; b.num.setText(String(bt)); b.bubble.setImage(this.s.art.get(hard)); const list = o.beats.length > 1 ? o.beats.map((_, k) => o.beats[(o.i + k) % o.beats.length]).slice(1, 4) : []; b.beats.setText(list.length ? (this.s.lang === 'en' ? 'then ' : this.s.lang === 'ja' ? '次 ' : '再 ') + list.join(' · ') : ''); }
    const w = b.bar[2], k = clamp(o.hp / o.max, 0, 1), full = Math.min(200, 186 * b.k + 40) - 6; w.scaleX += (Math.max(0.001, k) - w.scaleX) * Math.min(1, dt * 12); w.x = b.x - full / 2 * (1 - w.scaleX); b.hp.setText(num(Math.max(0, o.hp))); for (const a of [...b.bar, b.hp, b.beats]) a.visible = live; b.fire.visible = live && o.burn > 0; if (b.shell) b.shell.visible = live && o.shell > 0;
  }
  /** The very first trip: a fingertip shows what to touch, until it has been done once. */
  private teach(): void {
    const show = this.lesson && !this.s.deep && !this.held && (this.state === 'fight' && this.trip.floor === 0 && this.f.turn === 0 || this.state === 'door' && this.trip.floor === 0); this.finger.visible = show; if (!show) return;
    const t = this.slow % 2.4, l = this.leaves[this.state === 'fight' ? 0 : Math.min(9, this.leaves.length - 1)]; if (!l) return; const k = this.state === 'door' ? easeOut(clamp((t - 0.5) / 1.1, 0, 1)) : 0; this.finger.x = l.box.x + 24 + (0 - l.box.x) * k; this.finger.y = l.box.y - 34 + (DOOR + 110 - l.box.y) * k + (this.state === 'fight' ? 10 * Math.sin(t * 5) : 0); this.finger.alpha = t > 2.1 ? 0 : 1;
  }
  private veil(h: number, y = 0): Heap { const { s } = this, heap = new Heap(); this.sheet = heap; this.held = null; s.deep++; const v = heap.add(s.box(0, 0, 1700, 1700, C.ink, L.shade)); v.alpha = 0.6; heap.add(s.plate('card', 0, y, 540, h, L.sheet)); return heap; }
  private pause(): void {
    const { s } = this; if (this.sheet || s.deep) return; const h = this.veil(500); s.ctx.platform.mayLeave(true);
    const close = (): void => { h.clear(); this.sheet = null; s.deep--; s.ctx.platform.mayLeave(false); this.rest = 0.25; s.onBack = null; };
    h.add(s.sign(0, 190, s.word('rest'), 46, C.ink, L.sheet + 1)); h.add(s.text(0, 128, s.wrapped(s.word('kept'), 26, 450), 26, C.ink, L.sheet + 1));
    h.add(s.button({ x: 0, y: 40, w: 420, h: 100, label: s.word('resume'), kind: 'main', color: C.paper, size: 36, layer: L.sheet + 1, tag: 'resume', go: close }));
    h.add(s.button({ x: 0, y: -78, w: 420, h: 90, label: s.word('stop'), size: 30, layer: L.sheet + 1, tag: 'stop', go: () => s.ctx.goto('title') }));
    h.add(s.button({ x: 0, y: -186, w: 420, h: 84, label: s.word('giveUp'), size: 28, layer: L.sheet + 1, tag: 'give-up', go: () => { h.clear(); this.sheet = null; s.deep--; s.onBack = null; this.close(false); } })); s.lead('resume'); s.onBack = close;
  }
}
/** Sets out: a new trip, or the one that waits. */
export function setOut(s: Scene, up: boolean): Trip {
  const { kept } = s, roll = (): number => s.ctx.random.range(0, 1), max = health(kept.steps), first = kept.trips === 0 && !up, order: SkillId[] = ['punch', 'sweep', 'arms', 'tap', 'gate', 'breath', 'hammer', 'ash', 'borrow', 'ember'], pick = <T>(a: T[]): T => a[Math.floor(roll() * a.length)];
  const crowd = (['sill', 'rings'] as FoeId[]), rest = ([['stool', 'cranes'], ['letterbox', 'counter'], ['slippers', 'pole'], ['boiler', 'twins'], ['clock', 'umbrellas'], ['mill', 'abacus'], ['chair', 'drums'], ['lamp', 'hall'], ['you']] as FoeId[][]).map(pick), all = [first ? 'sill' as FoeId : pick(crowd), ...rest];
  if (!up) return { up: false, floor: 0, hp: max, max: max, cards: first ? order.map((id) => ({ id: id, w: 1, down: false })) : deal(kept.steps, roll), crowd: all, again: true, shuffled: false, left: [], offer: [], atDoor: false, from: max, fight: null };
  const strong = (Object.keys(NAMES) as SkillId[]).filter((id) => !QUIET.includes(id)), own = kept.seals.filter((id) => strong.includes(id));
  return { up: true, floor: 0, hp: max, max: max, cards: [{ id: pick(own.length ? own : strong), w: 14, down: false }], crowd: all.reverse(), again: true, shuffled: true, left: [], offer: [], atDoor: false, from: max, fight: null };
}
