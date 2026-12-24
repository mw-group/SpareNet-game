// The table: a row of cards, one cut that is dragged, and the three cards it would bring to the front. An evening in a street
// (guests, lamps, marks) and a riddle are played on the same table.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C, cardName, wishName, type Mood } from './art';
import { Heap, L, Scene, type Run } from './common';
import { after, asks, GUESTS, helped, LAMPS, moves, RIDDLES, score, shuffled, STREETS, TEACH, TURNS, WAYS, type Ask, type Card, type Mark, type Move, type Way } from './rules';
import { hear } from './sounds';
import { ease, easeBack, easeOut } from './stage';
import { MARK_WORDS, STREET_NAMES, VOICES, WAY_WORDS, wishText } from './words';

const X0 = 116, ROW = [-100, -264], FRONT = C.lamp, BACK = C.cyan, SHOW: [number, number][] = [[-256, 128], [-102, 128], [52, 128], [206, 128]];
/** What the two kinds of evening share: cards, cut, piles, the shuffle itself. */
abstract class Table {
  protected readonly ctx: Ctx; protected row: Card[]; protected cards = new Map<number, Actor>(); protected cut: Move = { way: 'riffle', k: 6, first: 0 }; protected open = false; protected readonly show: number; /** The three that were shown go to the back of the row. */ protected away = true;
  private strips: Actor[] = []; private line: Actor; private grip: Actor; protected preview = new Heap(); private lower = new Heap(); protected tip = new Heap(); private pushed = 0; private drag = false; protected sheet: Heap | null = null; private quick = 1; protected knob = true; protected ahead = true; protected dots: Actor[] = [];
  constructor(readonly s: Scene, row: Card[], show: number, street: number) {
    const { art, ctx, kept } = s; this.ctx = ctx; this.row = row; this.show = show; s.pic(art.get('street-' + street), 0, 0, L.sky, Art.size('street-0')); s.pic(art.get('cloth-' + kept.cloth), 0, 248 - 450, L.ground, Art.size('cloth-0'));
    this.line = s.pic(art.get('cut'), 0, 0, L.cut, { width: 14, height: 176 }); this.grip = s.pic(art.get('grip'), 0, 0, L.cut + 1, { width: 72, height: 58 }); this.line.visible = this.grip.visible = false; this.lay();
    s.steer = false; ctx.platform.mayLeave(false); s.onBack = () => this.pause(); s.onGround = (x, y) => { if (!this.open) { this.quick = 0.35; return; } if (y < 60 && y > -350) { this.drag = true; this.follow(x, y); } }; s.each((dt) => this.tick(dt));
  }
  protected abstract ways(): Way[];
  protected abstract judge(three: Card[]): void;
  protected abstract pause(): void;
  protected abstract done(all: Card[], m: Move): Promise<void>;
  protected at(i: number): [number, number] { const n = this.row.length, per = 6, r = Math.floor(i / per), long = Math.min(per, n - r * per); return [(i % per - (n > per ? per - 1 : long - 1) / 2) * X0, n > per ? ROW[r] : -180]; }
  private lay(): void { for (const a of this.cards.values()) a.kill(); this.cards.clear(); this.row.forEach((c, i) => { const [x, y] = this.at(i); this.cards.set(c.id, this.s.pic(this.s.art.get(cardName(c)), x, y, L.card, { width: 108, height: 150 })); }); for (const a of this.strips) a.kill(); this.strips = this.row.map((_, i) => { const [x, y] = this.at(i), b = this.s.box(x, y - 80, 104, 9, FRONT, L.card - 1); b.visible = false; return b; }); }
  protected face(c: Card): void { this.cards.get(c.id)?.setImage(this.s.art.get(cardName(c))); }

  private follow(x: number, y: number): void {
    const n = this.row.length; let best = this.cut.k, far = 1e9; for (let k = 1; k < n; k++) { const [u, v] = this.edge(k), d = Math.abs(x - u) + Math.abs(y - v) * 2.2; if (d < far) { far = d; best = k; } } if (best !== this.cut.k) { this.cut = { ...this.cut, k: best }; hear(this.ctx, 'tick', { volume: 0.35, rate: 0.9 + best * 0.03 }); this.look(); }
  }
  private edge(k: number): [number, number] { const [x, y] = this.at(k - 1); return [x + X0 / 2, y]; }
  private tick(dt: number): void {
    const { input } = this.ctx; if (!this.open || this.s.deep) return; if (this.drag) { if (input.pointer.down) this.follow(input.pointer.x, input.pointer.y); else this.drag = false; }
    const st = input.stick('move'), h = Math.abs(st.x) > 0.6 ? Math.sign(st.x) : 0, v = Math.abs(st.y) > 0.6 ? Math.sign(st.y) : 0; this.pushed -= dt; if (!h && !v) this.pushed = 0; else if (this.pushed <= 0) { this.pushed = this.pushed < -0.5 ? 0.3 : 0.2; if (h) { const k = Math.max(1, Math.min(this.row.length - 1, this.cut.k + h)); if (k !== this.cut.k) { this.cut = { ...this.cut, k: k }; hear(this.ctx, 'tick', { volume: 0.35 }); this.look(); } } else if (this.knob) this.flip(v > 0 ? 0 : 1); }
    if (input.pressed('use')) void this.shuffle(); if (input.pressed('way')) { const all = this.ways(); this.pick(all[(all.indexOf(this.cut.way) + 1) % all.length]); } (['w1', 'w2', 'w3', 'w4'] as const).forEach((a, i) => { if (input.pressed(a) && this.ways().includes(WAYS[i])) this.pick(WAYS[i]); });
  }
  private flip(f: 0 | 1): void { if (this.cut.first === f || this.cut.way === 'cut') return; this.cut = { ...this.cut, first: f }; hear(this.ctx, 'flip', { volume: 0.4 }); this.look(); this.controls(false); }
  private pick(w: Way): void { if (this.cut.way === w && w === 'riffle') return; this.cut = { ...this.cut, way: this.cut.way === w ? 'riffle' : w }; hear(this.ctx, 'flip', { volume: 0.4 }); this.look(); this.controls(false); }

  /** The player may choose. */
  protected begin(): void { if (!this.ways().includes(this.cut.way)) this.cut.way = 'riffle'; this.cut = { ...this.cut, k: Math.min(this.cut.k, this.row.length - 1) }; this.open = true; this.quick = 1; this.look(); this.controls(); }
  /** Lights the piles and lays out what this cut would show. */
  protected look(): void {
    const { s, cut, row, preview } = this, { art } = s; preview.clear(); const [x, y] = this.edge(cut.k); this.line.visible = this.grip.visible = true; this.line.x = this.grip.x = Math.min(x, 342); this.line.y = y; this.grip.y = y + 96; this.grip.x = Math.min(x, 322);
    row.forEach((c, i) => { const tuck = cut.way === 'tuck' && i === 0, front = cut.way === 'tuck' ? i > 0 && i <= cut.k : i < cut.k; this.strips[i].kill(); const [u, v] = this.at(i); this.strips[i] = s.box(u, v - 82, 104, 10, tuck ? C.cream : front ? FRONT : BACK, L.card - 1); const a = this.cards.get(c.id)!; a.y = v + (front ? 0 : -3); });
    const all = shuffled(row, cut), top = all.slice(0, this.show); top.forEach((c, i) => {
      const [u, v] = SHOW[i], at = row.indexOf(c), [p, q] = this.at(at), front = this.strips[at], tone = cut.way === 'tuck' && at === 0 ? C.cream : at < cut.k + (cut.way === 'tuck' ? 1 : 0) ? FRONT : BACK; void front;
      const y1 = v - 100, y2 = q + 75, len = Math.hypot(u - p, y1 - y2), a = preview.add(s.box((u + p) / 2, (y1 + y2) / 2, len, 6, tone, L.card - 2)); a.angle = Math.atan2(y1 - y2, u - p) * 180 / Math.PI; a.alpha = 0.75; preview.add(s.pic(art.get(cardName(c)), u, v, L.show, { width: 144, height: 200 })); preview.add(s.box(u, v + 106, 138, 8, tone, L.show)); });
    if (this.ahead && this.show === 3) { preview.add(s.text(256, 208, s.word('soon'), 25, C.cream, L.show)); all.slice(3, 5).forEach((c, i) => { preview.add(s.pic(art.get(cardName(c)), 210 + i * 92, 124, L.show, { width: 86, height: 120 })).alpha = 0.85; }); }
    this.judge(top);
  }
  /** Buttons under the row: which pile falls first, how to shuffle, and the shuffle. */
  protected controls(fresh = true): void {
    const { s, lower, cut } = this, { art } = s, ways = this.ways(); lower.clear(); const put = (o: Parameters<Scene['button']>[0]): void => { const v = lower.add(s.button(o)); if (!fresh || o.tag !== 'shuffle') v.spot.born = -9; };
    const more = ways.length > 1; if (this.knob) ([0, 1] as const).forEach((f) => put({ x: f ? 174 : -174, y: -402, w: 336, h: 82, kind: cut.way === 'cut' ? 'soft' : cut.first === f ? f ? 'back' : 'main' : 'soft', color: cut.way !== 'cut' && cut.first === f ? C.black : C.cream, label: s.word(f ? 'back' : 'front'), size: 29, layer: L.hud, tag: f ? 'back' : 'front', go: () => this.flip(f) }));
    if (more) { const w = 688 / ways.length; ways.forEach((v, i) => { const x = (i - (ways.length - 1) / 2) * w, on = cut.way === v; put({ x: x, y: -495, w: w - 10, h: 96, kind: on ? 'main' : 'button', layer: L.hud, tag: 'way-' + v, go: () => this.pick(v) }); lower.add(s.pic(art.get('way-' + v), x, -478, L.hud + 2, { width: 51, height: 45 })); lower.add(s.text(x, -518, s.line(WAY_WORDS[v].name), 25, on ? C.black : C.cream, L.hud + 2)); }); }
    put({ x: 0, y: more || this.advice ? -592 : -540, w: 500, h: more || this.advice ? 82 : 120, kind: 'lit', color: C.black, label: s.word('shuffle'), size: 46, layer: L.hud, tag: 'shuffle', go: () => { void this.shuffle(); } }); s.lead('shuffle');
  }
  protected advice = false;
  /** A line of advice: under the piles while choosing, or where there is room. */
  protected hint(t: string, y = -494): void { this.tip.clear(); const was = this.advice; this.advice = !!t && y === -494; if (t) for (const a of this.s.tag(0, y, t, 28, L.tip, 'dark', 700)) this.tip.add(a); if (this.open && was !== this.advice) this.controls(); }
  protected clearLow(): void { this.lower.clear(); }

  protected async shuffle(): Promise<void> {
    if (!this.open) return; const { s, ctx, row, cut } = this; this.open = false; this.drag = false; this.lower.clear(); this.preview.clear(); this.hint(''); this.line.visible = this.grip.visible = false; for (const a of this.strips) a.visible = false; for (const d of this.dots) d.kill(); this.dots = [];
    const all = shuffled(row, cut), from = new Map(row.map((c) => { const a = this.cards.get(c.id)!; return [c.id, [a.x, a.y] as [number, number]]; })), first = cut.way === 'tuck' ? row[0].id : -1, order = cut.way === 'tuck' ? [...row.slice(1), row[0]] : row; hear(ctx, 'gather', { volume: 0.5 });
    // Two piles in the hands.
    const hand = new Map<number, [number, number]>(); order.forEach((c, i) => { const front = i < cut.k; hand.set(c.id, [front ? -170 + i * 9 : 100 + (i - cut.k) * 9, -180 + (front ? 14 : -14)]); this.cards.get(c.id)!.layer = L.fly + (front ? 20 - i : 40 - i); });
    await s.run(0.26, (k) => { const e = ease(k); for (const c of row) { const a = this.cards.get(c.id)!, [x, y] = from.get(c.id)!, [u, v] = hand.get(c.id)!; a.x = x + (u - x) * e; a.y = y + (v - y) * e + (c.id === first ? 120 * Math.sin(k * Math.PI) : 0); } });
    // They fall in turn, one after the other; the first ones are shown.
    const shown = this.away ? 3 : 0, slot = (i: number): [number, number] => i < shown ? SHOW[i] : this.at(i - shown); await Promise.all(all.map((c, i) => { const a = this.cards.get(c.id)!, [x, y] = hand.get(c.id)!, [u, v] = slot(i), big = i < shown ? 1.33 : 1; return s.run(0.24 * this.quick, (k) => { const e = easeOut(k); a.x = x + (u - x) * e; a.y = y + (v - y) * e + 36 * Math.sin(k * Math.PI); a.angle = 9 * Math.sin(k * Math.PI) * (i % 2 ? 1 : -1); a.scaleX = a.scaleY = 1 + (big - 1) * e; if (k >= 1) a.layer = i < shown ? L.show : L.card; }, i * (i < 3 ? 0.13 : 0.05) * this.quick + (i >= 3 ? 0.24 * this.quick : 0)).then(() => hear(ctx, 'card', { volume: i < 3 ? 0.6 : 0.2, rate: i < 3 ? 0.75 + c.n * 0.1 : 1 })); }));
    this.row = shown ? after(all) : all; await this.done(all, cut);
  }
  /** The shown three go to the back of the row. */
  protected async back(): Promise<void> { const { s, row } = this, n = row.length; hear(this.ctx, 'gather', { volume: 0.3 }); await Promise.all(row.slice(-3).map((c, i) => { const a = this.cards.get(c.id)!, [x, y] = [a.x, a.y], [u, v] = this.at(n - 3 + i); return s.run(0.26, (k) => { const e = ease(k); a.x = x + (u - x) * e; a.y = y + (v - y) * e; a.scaleX = a.scaleY = 1.33 - 0.33 * e; if (k >= 1) a.layer = L.card; }, i * 0.05); })); }
  protected shut(): void { this.sheet?.clear(); this.sheet = null; this.s.deep = 0; this.s.onBack = () => this.pause(); }
  protected stop(again: () => void, home: string): void {
    const { s } = this; if (s.deep || !this.open) return; s.deep = 1; const h = this.sheet = new Heap(), top = L.sheet; h.add(s.veil(0.7)); h.add(s.plate('dark', 0, 20, 570, 580, top)); h.add(s.sign(0, 214, s.word('pause'), s.lang === 'en' ? 44 : 58, C.lamp, top + 1)); s.ctx.platform.mayLeave(true); const close = (): void => { this.shut(); s.ctx.platform.mayLeave(false); }; s.onBack = close;
    h.add(s.button({ x: 0, y: 92, w: 460, h: 116, label: s.word('resume'), size: 42, kind: 'main', color: C.black, layer: top + 1, tag: 'resume', go: close })); h.add(s.button({ x: 0, y: -40, w: 460, h: 100, label: s.word('restart'), size: 31, layer: top + 1, tag: 'again', go: again })); h.add(s.button({ x: 0, y: -160, w: 460, h: 100, label: s.word('leave'), size: 31, layer: top + 1, tag: 'leave', go: () => s.ctx.goto(home) })); s.lead('resume');
  }
}

// ───────── an evening in a street ─────────

class Evening extends Table {
  private guest: Actor | null = null; private top = new Heap(); private talk = new Heap(); private bar = new Heap(); private lamps: Actor[] = []; private lit = new Heap(); private pickMark: Mark = '';
  constructor(s: Scene) {
    const r = s.kept.run!; super(s, r.row, 3, r.street); for (let i = 0; i < LAMPS; i++) this.lamps.push(s.pic(s.art.get(i < r.lamps ? 'lamp-1' : 'lamp-0'), 160 + i * 74, 584, L.hud, { width: 68, height: 88 })); s.button({ x: -308, y: 590, w: 84, h: 78, icon: s.art.get('bars'), iconSize: 44, layer: L.hud, tag: 'pause', go: () => this.pause() });
    s.warm(['finger', 'star', 'star-0', 'grip', ...STREETS[r.street].guests.flatMap((g) => [`p${g}-calm`, `p${g}-glad`, `p${g}-sad`])]); void this.start();
  }
  private get r(): Run { return this.s.kept.run!; }
  private get who(): number { return STREETS[this.r.street].guests[this.r.guest]; }
  private get need(): number { return STREETS[this.r.street].need[this.r.guest]; }
  protected ways(): Way[] { return ['riffle', ...this.r.left]; }
  protected pause(): void { this.stop(() => walk(this.s, this.r.street), 'streets'); }
  private new(t: string): boolean { return !this.s.kept.told.includes(t); }

  private async start(): Promise<void> { const { s, r } = this; if (!r.begun) { await this.hello(); r.begun = true; s.save(); s.ctx.platform.event('level_start', { level: r.street + 1 }); } if (r.marking) { await this.come(false); this.marks(); return; } await this.come(true); this.turn(); }
  /** Who comes tonight, and how much each of them wants. */
  private hello(): Promise<void> {
    const { s, r } = this, { art } = s, st = STREETS[r.street], h = this.sheet = new Heap(), top = L.sheet, n = st.guests.length, wide = n > 6 ? 4 : 3; if (!r.street && !s.kept.gold.length && !r.losses) return Promise.resolve().then(() => this.shut()); s.deep = 1; h.add(s.veil(0.55)); h.add(s.plate('dark', 0, 20, 690, 1010, top)); h.add(s.sign(0, 446, s.line(STREET_NAMES[r.street]), 58, C.lamp, top + 1)); h.add(s.text(0, 372, s.word('tonight'), 29, C.cream, top + 1));
    st.guests.forEach((g, i) => { const x = (i % wide - (Math.min(wide, n - Math.floor(i / wide) * wide) - 1) / 2) * (wide > 3 ? 160 : 200), y = 238 - Math.floor(i / wide) * 236; h.add(s.pic(art.get(`p${g}-calm`), x, y, top + 1, { width: 144, height: 180 })); h.add(s.text(x, y - 114, s.word('need', st.need[i]), 26, C.lamp, top + 1)); });
    const l = r.losses ? s.word(r.losses > 1 ? 'dots' : 'lostIs') : r.street > 0 && r.fresh ? s.word('tWay', s.line(WAY_WORDS[r.fresh as Way].name)) + '\n' + s.line(WAY_WORDS[r.fresh as Way].text) : ''; if (l) h.add(s.text(0, -240, s.wrapped(l, 27, 600), 27, C.cream, top + 1)); return new Promise((ok) => { h.add(s.button({ x: 0, y: -392, w: 460, h: 128, label: s.word('begin'), size: 44, kind: 'main', color: C.black, layer: top + 1, tag: 'begin', go: () => { this.shut(); ok(); } })); s.lead('begin'); s.onBack = () => s.ctx.goto('streets'); });
  }
  private async come(talk: boolean): Promise<void> {
    const { s } = this; this.guest?.kill(); const a = this.guest = s.pic(s.art.get(`p${this.who}-calm`), -500, 418, L.guest, { width: 288, height: 360 }); if (talk) { this.speak(s.line(VOICES[this.who].hello)); this.score(); } await s.run(0.36, (k) => { a.x = -500 + 286 * easeOut(k); a.y = 418 + 10 * Math.abs(Math.sin(k * 9)); }); a.y = 418; if (talk) await s.wait(this.r.turn ? 0 : 0.9);
  }
  private mood(m: Mood): void { this.guest?.setImage(this.s.art.get(`p${this.who}-${m}`)); }
  private speak(t: string): void { const { s, talk } = this; talk.clear(); if (!t) return; const w = s.wrapped(t, 29, 340), k = w.split('\n').length; talk.add(s.plate('paper', 150, 420, 400, k * 40 + 44, L.talk)); talk.add(s.text(150, 420, w, 29, C.black, L.talk + 1)); }
  /** Stars so far, and shuffles that are left. */
  private score(): void { const { s, bar, r } = this, n = Math.max(this.need, r.have), z = Math.min(40, 440 / n); bar.clear(); bar.add(s.plate('dark', -60, 256, 588, 54, L.hud)); for (let i = 0; i < n; i++) bar.add(s.pic(s.art.get(i < r.have ? 'star' : 'star-0'), -330 + z * (i + 0.5), 256, L.hud + 1, { width: z, height: z })); bar.add(s.text(172, 256, `${r.have}/${this.need}`, 30, C.lamp, L.hud + 1)); bar.add(s.plate('dark', 296, 256, 118, 54, L.hud)); bar.add(s.text(296, 256, s.word('left', TURNS - r.turn), 24, C.cream, L.hud + 1)); }
  private wishes(): void {
    const { s, top, r } = this, { art } = s; top.clear(); this.speak(''); const next = r.turn < TURNS - 1 && !this.new('t3'); if (next) { top.add(s.plate('dark', 150, 318, 392, 56, L.hud)); top.add(s.text(38, 318, s.word('next'), 25, C.lilac, L.hud + 1)); [r.next.big, r.next.small].forEach((w, i) => top.add(s.pic(art.get(wishName(w)), 180 + i * 104, 318, L.hud + 1, { width: 88, height: 45 }))); } void top;
  }
  private turn(): void {
    const { s, r } = this, first = this.new('t1'); this.mood('calm'); this.score(); this.knob = !first; this.ahead = !this.new('t2'); this.wishes(); if (first) this.cut = { way: 'riffle', k: 7, first: 0 }; if (r.losses > 1) this.point(); this.begin(); const say = first ? 't1' : this.new('t2') ? 't2' : this.new('t3') ? 't3' : this.new('t4') ? 't4' : ''; this.hint(say ? s.word(say as 't1') : ''); if (say) s.tell(say);
    if (first) { const f = s.pic(s.art.get('finger'), 0, 0, L.tip + 2, { width: 84, height: 104 }); let t = 0; s.each((dt) => { t = (t + dt) % 2.6; const k = ease(Math.min(1, t / 1.6)); f.x = -206 + 232 * k; f.y = -200 + 164 * k; if (!this.open || this.cut.k === 3 || this.ctx.input.pointer.down) f.kill(); }, () => f.alive); s.ctx.platform.event('tutorial_begin'); }
  }
  /** After two lost evenings: a dot where a cut is worth three now. */
  private point(): void { const ok = new Set(moves(12, ['riffle']).filter((m) => score(this.r.ask, shuffled(this.row, m).slice(0, 3)).sum > 2).map((m) => m.k)); for (const k of ok) { const [x, y] = this.at(k - 1); this.dots.push(this.s.dot(Math.min(x + 58, 344), y - 92, 9, C.pink, L.cut)); } }
  protected judge(three: Card[]): void {
    const { s, lit, r } = this, { art } = s, v = score(r.ask, three); lit.clear(); ([['big', 520, 96], ['small', 414, 96]] as const).forEach(([k, y, h]) => { const on = v[k], w = r.ask[k]; lit.add(s.plate(on ? 'lit' : 'dark', 150, y, 392, h, L.hud)); lit.add(s.pic(art.get(wishName(w)), 58, y, L.hud + 1, { width: 134, height: 68 })); lit.add(s.text(236, y, s.wrapped(s.line(wishText(w)), 26, 206), 26, on ? C.black : C.cream, L.hud + 1)); const n = k === 'big' ? 2 + (on ? v.extra : 0) : 1, z = Math.min(34, 76 / n); for (let i = 0; i < n; i++) lit.add(s.pic(art.get('star'), -38, y + (i - (n - 1) / 2) * z, L.hud + 2, { width: 38, height: 38 })); }); if (this.new('t1b') && !this.new('t1') && v.big) { this.hint(s.word('t1b')); s.tell('t1b'); }
  }
  protected async done(all: Card[]): Promise<void> {
    const { s, r, ctx } = this, three = all.slice(0, 3), v = score(r.ask, three); this.judge(three); if (this.cut.way !== 'riffle') { const w = this.cut.way; r.left = r.left.filter((x) => x !== w); this.cut.way = 'riffle'; } r.row = this.row; r.have += v.sum; r.turn++; r.ask = r.next; r.next = asks(this.who, () => ctx.random.next(), r.ask); s.save();
    if (v.sum) { this.mood('glad'); hear(ctx, v.sum > 2 ? 'three' : 'wish', { volume: 0.55 }); const at = r.have - v.sum, z = Math.min(40, 440 / Math.max(this.need, r.have)); for (let i = 0; i < v.sum; i++) { const a = s.pic(s.art.get('star'), -38, i < 2 && v.big ? 520 : 414, L.fly + 60, { width: 48, height: 48 }), y = a.y, u = -330 + z * (at + i + 0.5); void s.run(0.42, (k) => { const e = ease(k); a.x = -38 + (u + 38) * e; a.y = y + (256 - y) * e + 60 * Math.sin(k * Math.PI); }, 0.1 + i * 0.1).then(() => { a.kill(); hear(ctx, 'star', { volume: 0.4, rate: 1 + i * 0.12 }); if (i === v.sum - 1) this.score(); }); } await s.wait(0.72 + v.sum * 0.1); } else { this.mood('sad'); this.score(); this.hint(s.word('none')); hear(ctx, 'nope', { volume: 0.4 }); await s.wait(0.9); this.hint(''); }
    await this.back(); this.lit.clear(); if (r.turn < TURNS) { this.turn(); return; } await this.leaves();
  }
  private async leaves(): Promise<void> {
    const { s, r, ctx } = this, ok = r.have >= this.need, v = VOICES[this.who]; this.top.clear(); this.mood(ok ? 'glad' : 'sad'); this.speak(s.line(ok ? v.glad : v.sad)); hear(ctx, ok ? 'happy' : 'sad', { volume: 0.55 });
    if (!ok) { r.lamps--; const a = this.lamps[r.lamps]; await s.wait(0.5); this.hint(s.word('sad')); await s.run(0.5, (k) => { a.alpha = 1 - k; }); a.setImage(s.art.get('lamp-0')); await s.run(0.3, (k) => { a.alpha = k; }); hear(ctx, 'out', { volume: 0.5 }); r.worst = this.who; }
    s.save(); await new Promise<void>((go) => { let t = 0, on = true; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: L.tip + 5, tag: 'talk', alive: () => on, go: () => { if (t > 0.5) { on = false; go(); } } }); s.steer = true; s.each((dt) => { t += dt; if (on && t > 3.2) { on = false; go(); } }, () => on); }); s.steer = false; this.hint(''); this.speak('');
    if (r.lamps < 1 || r.guest === STREETS[r.street].guests.length - 1) { this.finish(); return; } r.marking = true; s.save(); this.marks();
  }
  /** Every guest leaves a mark, and it goes on a card of one's choice. */
  private marks(): void {
    const { s } = this, h = new Heap(), all: Mark[] = ['glow', 'any', 'end']; let on: Card | null = null; const ring = s.box(0, 0, 122, 164, C.lamp, L.card - 1, 4); ring.visible = false; s.steer = true; this.pickMark = ''; this.bar.clear();
    const draw = (): void => { h.clear(); this.hint(s.word(this.pickMark ? 'markOn' : 'markIs'), 26); all.forEach((m, i) => h.add(s.button({ x: (i - 1) * 226, y: 150, w: 210, h: 156, kind: this.pickMark === m ? 'main' : 'button', color: this.pickMark === m ? C.black : C.cream, icon: undefined, layer: L.hud, tag: 'm-' + m, go: () => { this.pickMark = m; draw(); } }))); all.forEach((m, i) => { h.add(s.pic(s.art.get('mark-' + m), (i - 1) * 226, 172, L.hud + 2, { width: 84, height: 84 })); h.add(s.text((i - 1) * 226, 104, s.line(MARK_WORDS[m].name), 28, this.pickMark === m ? C.black : C.cream, L.hud + 2)); }); if (this.pickMark) { const t = s.wrapped(s.line(MARK_WORDS[this.pickMark].text), 28, 640); h.add(s.plate('dark', 0, -416, 700, 104, L.hud)); h.add(s.text(0, -416, t, 28, C.cream, L.hud + 1)); } if (on && this.pickMark) h.add(s.button({ x: 0, y: -546, w: 500, h: 120, kind: 'lit', color: C.black, label: s.word('markYes'), size: 38, layer: L.hud, tag: 'stick', go: end })); };
    const end = (): void => { if (!on || !this.pickMark) return; on.mark = this.pickMark; this.face(on); hear(this.ctx, 'mark', { volume: 0.55 }); live = false; ring.kill(); h.clear(); this.hint(''); s.steer = false; const r = this.r; r.marking = false; r.guest++; r.turn = 0; r.have = 0; this.meet(); s.save(); const g = this.guest; if (g) void s.run(0.3, (k) => { g.x = -214 - 300 * k; }); void s.wait(0.32).then(() => this.come(true)).then(() => this.turn()); }; let live = true;
    this.row.forEach((c, i) => { const [x, y] = this.at(i); s.spot({ x: x, y: y, w: 112, h: 156, layer: L.card, tag: 'card' + i, alive: () => live, go: () => { if (c.mark) { hear(this.ctx, 'nope', { volume: 0.4 }); this.hint(s.word('marked'), 26); return; } on = c; ring.visible = true; ring.x = x; ring.y = y; hear(this.ctx, 'tick', { volume: 0.4 }); if (!this.pickMark) { this.hint(s.word('markIs'), 26); return; } draw(); } }); }); draw(); s.lead('m-glow'); this.mood(this.r.have >= this.need ? 'glad' : 'calm');
  }
  private meet(): void { const r = this.r, g = STREETS[r.street].guests[r.guest], dice = (): number => this.ctx.random.next(); r.ask = asks(g, dice); r.next = asks(g, dice, r.ask); r.left = known(this.s, r.street); }

  private finish(): void {
    const { s, r, ctx } = this, { kept, art } = s, won = r.lamps > 0, n = r.street, st = STREETS[n], first = won && !kept.lamps[n], gold = won && r.lamps === LAMPS && !kept.gold[n], gain = won ? first ? st.guests.length : 2 : 0; kept.run = null; if (won) { kept.lamps[n] = Math.max(kept.lamps[n] ?? 0, r.lamps); if (gold) kept.gold[n] = true; kept.coins += gain; kept.losses[n] = 0; } else kept.losses[n] = r.losses + 1; s.save(); ctx.platform.event('level_end', { level: n + 1, won: won, lamps: r.lamps }); if (!won) ctx.platform.event('game_over', { won: false });
    s.steer = true; s.deep = 1; s.veil(0.62); hear(ctx, won ? 'won' : 'lost', { volume: 0.55 }); const top = L.sheet; s.plate('dark', 0, 20, 690, 1060, top); const t = s.sign(0, 452, s.word(won ? 'won' : 'lost'), 78, won ? C.lamp : C.cyan, top + 1); void s.run(0.35, (k) => { t.scaleX = t.scaleY = 0.8 + 0.2 * easeBack(k); }); for (let i = 0; i < LAMPS; i++) s.pic(art.get(i < r.lamps ? 'lamp-1' : 'lamp-0'), (i - 1) * 150, 308, top + 1, { width: 124, height: 160 });
    s.text(0, 188, s.wrapped(won ? s.word('wonIs', st.guests.length, r.lamps) : s.word('lostIs'), 30, 590), 30, C.cream, top + 1); if (!won && r.worst >= 0) { s.pic(art.get(`p${r.worst}-sad`), 0, 10, top + 1, { width: 173, height: 216 }); s.text(0, -132, s.word('hard', s.line(VOICES[r.worst].name)), 28, C.lamp, top + 1); }
    if (won) { s.pic(art.get('coin'), -50, 84, top + 1, { width: 72, height: 72 }); s.text(30, 84, '+' + gain, 44, C.lamp, top + 1); if (gold) { s.pic(art.get('plaque-gold'), 0, -34, top + 1, { width: 200, height: 150 }); s.sign(0, -34, s.line(STREET_NAMES[n]), Math.min(40, 170 / Math.max(1, s.line(STREET_NAMES[n]).length) * (s.lang === 'en' ? 1.5 : 1)), C.lamp, top + 2); s.text(0, -134, s.word('gold'), 27, C.cream, top + 1); } else st.guests.forEach((g, i, all) => s.pic(art.get(`p${g}-glad`), (i - (all.length - 1) / 2) * 78, -44, top + 1, { width: 77, height: 96 })); }
    const teach = won ? (Object.keys(TEACH) as Way[]).find((w) => TEACH[w]!.after === n && !kept.ways.includes(w) && kept.coins >= TEACH[w]!.price) : undefined, last = won && n === 9 && !kept.ended, on = (): void => { if (last) ctx.goto('end'); else if (won && n < 9) walk(s, n + 1); else if (won) ctx.goto('streets'); else walk(s, n); };
    if (teach) { s.button({ x: 0, y: -222, w: 560, h: 116, kind: 'button', icon: art.get('way-' + teach), iconSize: 88, label: s.word('learn', s.line(WAY_WORDS[teach].name)), note: undefined, size: 34, layer: top + 1, tag: 'learn', go: () => { kept.coins -= TEACH[teach]!.price; kept.ways.push(teach); kept.fresh = teach; s.save(); hear(ctx, 'learn', { volume: 0.55 }); on(); } }); }
    s.button({ x: 0, y: -346, w: 480, h: 118, label: s.word(last ? 'resume' : won && n < 9 ? 'onward' : won ? 'home' : 'again'), size: 42, kind: 'main', color: C.black, layer: top + 1, tag: 'next', go: on }); if (!last) s.button({ x: 0, y: -458, w: 380, h: 84, label: s.word('home'), size: 28, layer: top + 1, tag: 'home', go: () => ctx.goto('streets') }); s.lead(teach ? 'learn' : 'next'); s.onBack = () => ctx.goto('streets');
  }
}
const known = (s: Scene, street: number): Way[] => WAYS.filter((w) => s.kept.ways.includes(w) && TEACH[w]!.after < street);
/** Begins an evening in a street and goes there. */
export function walk(s: Scene, n: number, go = true): void { const { kept, ctx } = s, dice = (): number => ctx.random.next(), g = STREETS[n].guests[0], tour = n === 0 && !kept.told.includes('t1'), ask: Ask = tour ? { big: 'peak', small: 'head0' } : asks(g, dice), losses = kept.losses[n] ?? 0; kept.run = { street: n, guest: 0, turn: 0, row: helped(losses), lamps: LAMPS, have: 0, left: known(s, n), ask: ask, next: asks(g, dice, ask), losses: losses, begun: false, marking: false, worst: -1, fresh: kept.fresh }; kept.fresh = ''; s.save(); if (go) ctx.goto('street'); }
export function street(ctx: Ctx): void { const s = new Scene(ctx, 'evening'); if (!s.kept.run) walk(s, Math.min(9, s.kept.lamps.filter(Boolean).length), false); new Evening(s); }

// ───────── a riddle ─────────

let now = 0;
const rowOf = (n: number): Card[] => RIDDLES[n].row.map(([s, v], i) => ({ id: i, s: s, n: v, mark: '' }));
class Puzzle extends Table {
  private times = RIDDLES[now].turns; private bar = new Heap();
  constructor(s: Scene) {
    super(s, rowOf(now), RIDDLES[now].want.length === 4 ? 4 : 3, now % 10); const q = RIDDLES[now], { art } = s, n = q.want.length; s.button({ x: -308, y: 590, w: 84, h: 78, icon: art.get('left'), iconSize: 44, layer: L.hud, tag: 'home', go: () => s.ctx.goto('riddles') }); s.sign(0, 588, `${s.word('riddles')} ${now + 1}`, 50, C.lamp, L.hud, { line: C.black, width: 10 }); s.plate('dark', 0, 398, 660, 270, L.hud); s.text(0, 508, s.word('want'), 29, C.lamp, L.hud + 1); q.want.forEach(([k, v], i) => s.pic(art.get(cardName({ id: 0, s: k, n: v, mark: '' })), (i - (n - 1) / 2) * 146, 384, L.hud + 1, { width: 126, height: 175 })); this.ahead = false; this.away = false; this.count(); if (this.told()) this.hint(s.word('riddlesIs')); this.begin();
  }
  private told(): boolean { return this.s.tell('riddle'); }
  private count(): void { this.bar.clear(); for (const a of this.s.tag(236, 590, this.s.word('times', this.times), 27, L.hud)) this.bar.add(a); }
  protected ways(): Way[] { return ['riffle']; }
  protected judge(): void { /* the eye does it */ }
  protected pause(): void { this.stop(() => this.s.ctx.goto('riddle'), 'riddles'); }
  protected async done(all: Card[]): Promise<void> {
    const { s } = this, q = RIDDLES[now], { kept } = s; this.times--; this.count(); if (this.times) { this.begin(); return; } const ok = q.want.every(([k, v], i) => all[i].s === k && all[i].n === v); await s.wait(0.3); s.steer = true; hear(s.ctx, ok ? 'won' : 'sad', { volume: 0.5 }); if (ok) { kept.solved[now] = true; s.save(); s.ctx.platform.event('level_end', { level: 'riddle ' + (now + 1), won: true }); for (let i = 0; i < q.want.length; i++) { const a = this.cards.get(all[i].id)!; void s.run(0.4, (k) => { a.scaleX = a.scaleY = 1 + 0.14 * Math.sin(k * Math.PI); a.y = this.at(i)[1] + 24 * Math.sin(k * Math.PI); }, i * 0.1); } }
    this.hint(s.word(ok ? 'solved' : 'unsolved'), 128); const every = kept.solved.filter(Boolean).length === RIDDLES.length; if (ok && every && !kept.sign) { kept.sign = true; s.save(); const t = s.wrapped(s.word('sign'), 30, 600); s.plate('paper', 0, 140, 680, 150, L.tip); s.text(0, 140, t, 30, C.black, L.tip + 1); } s.button({ x: 0, y: -448, w: 480, h: 124, kind: 'main', color: C.black, label: s.word(ok ? now < 11 ? 'nextR' : 'home' : 'undo'), size: 42, layer: L.hud, tag: 'next', go: () => { if (ok) { if (now > 10) { s.ctx.goto('riddles'); return; } now++; } s.ctx.goto('riddle'); } }); s.lead('next');
  }
}
export function riddle(ctx: Ctx): void { new Puzzle(new Scene(ctx, 'evening')); }
export const setRiddle = (n: number): void => { now = n; };
export { GUESTS };
