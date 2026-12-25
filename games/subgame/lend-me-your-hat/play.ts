// One evening on the square: borrowing by drag, by taps or by keys, and the parades that leave while one already looks for the next.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, INK, MUSTARD, NAVY, PH, TOMATO, W as WIDE } from './art';
import { clamp, easeBoth, easeOut, Stage } from './kit';
import { album, candy, FAVOUR, frontHome, lends, march, MYSELF, NIGHTS, open, orderWorth, refuses, SUNDAY, swap, teams, type Night, type Person, type Square } from './rules';
import { hear } from './sounds';
import { OWN, say, THINGS, W } from './words';

/** Which evening: 0 to 11, 12 Sunday, 13 with oneself on the square. */
export interface Order { n: number }
export interface Kept { best: number[]; stars: number[]; candy: number; own: number[]; on: (number | null)[]; album: number[]; me: number }
export const kept = (ctx: Ctx): Kept => ({ best: [], stars: [], candy: 0, own: [], on: [null, null, null], album: [], me: 0, ...ctx.save.get<Partial<Kept>>('all', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
export const starsOf = (k: Kept): number => k.stars.reduce((a, b) => a + (b ?? 0), 0);

const L = { back: 0, mark: 2, people: 3, street: 14, hold: 20, bar: 24, text: 25, float: 30, veil: 40, over: 41, top: 42 };
const BASE = 6;

/** Everything a person consists of on the screen. */
export class Doll {
  body: Actor; face: Actor; things: Actor[]; extra: Actor | null = null; zzz: Actor | null = null;
  x = 0; y = 0; lift = [0, 0, 0]; tilt = 0; hop = 0; gone = false;
  constructor(readonly s: Stage, readonly who: Person, readonly scale: number, public layer: number, own?: (number | null)[]) {
    const at = (name: string, d: number): Actor => s.pic(name, 0, 0, layer + d, scale);
    this.body = at('body' + (who.what === 4 ? 7 : who.what === 3 ? 6 : who.id % BASE), 0);
    this.things = who.wear.map((k, p) => at(own && own[p] !== null ? 'own' + own[p] : `w${p}-${k}`, [0.06, 0.04, 0.02][p]));
    if (own) this.things.forEach((a, p) => { if (own[p] === null) a.visible = false; });
    this.face = at(who.what === 1 ? 'face1' : who.what === 3 ? 'face3' : 'face0', 0.05);
    if (who.what === 2) this.extra = at('tied', 0.07);
    if (who.what === 3) this.extra = at('star', 0.045);
    if (who.what === 1) this.zzz = s.pic('zzz', 0, 0, layer + 0.08, 0.6 * scale);
  }
  get all(): Actor[] { return [this.body, this.face, ...this.things, ...(this.extra ? [this.extra] : []), ...(this.zzz ? [this.zzz] : [])]; }
  look(name: string): void { if (this.face.alive) this.face.setImage(name); }
  rest(): void { this.look(this.who.what === 1 ? 'face1' : this.who.what === 3 ? 'face3' : 'face0'); }
  dress(p: number, k: number): void { this.things[p].setImage(`w${p}-${k}`); }
  deep(layer: number): void { const d = layer - this.layer; this.layer = layer; for (const a of this.all) a.layer += d; }
  place(): void {
    for (const a of this.all) { if (!a.alive) return; a.x = this.x; a.y = this.y + this.hop; a.angle = this.tilt; }
    this.things.forEach((a, p) => { a.y += this.lift[p]; });
    if (this.zzz) { this.zzz.x += 34 * this.scale; this.zzz.y += 58 * this.scale; }
  }
  kill(): void { this.gone = true; for (const a of this.all) if (a.alive) a.kill(); }
}
/** The player's own figure, dressed out of the trunk. */
export function me(s: Stage, k: Kept, x: number, y: number, scale: number, layer: number): Doll {
  const d = new Doll(s, { wear: [0, 0, 0], what: 4, id: 0 }, scale, layer, k.on); d.x = x; d.y = y; d.place(); return d;
}

class Evening {
  readonly s: Stage;
  readonly night: Night;
  readonly q: Square;
  readonly k: Kept;
  private dolls = new Map<number, Doll>();
  private cw: number; private ch: number; private size: number; private mid = 0;
  private busy = true;
  private over = false;
  private favours = 0;
  private counts = { teams: 0, longest: 0, mine: 0 };
  private hud: Actor[] = [];
  private bar!: Actor; private barText!: Actor; private count!: Actor;
  private speech: Actor[] = [];
  private chips: Actor[][] = [];
  private stopper: Actor[] = [];
  /** Somebody chosen by a tap or by keys, and which of his things. */
  private at = -1; private part = -1; private marks: Actor[] = []; private cards: Actor[] = [];
  private grip: { cell: number; part: number; x: number; y: number; pic: Actor; moved: boolean } | null = null;
  private stick = 0; private idle = 0; private hint = -1; private hand: Actor | null = null; private lane = 0; private clock = 0; private since = 0; private shown = 0; private own: Doll | null = null;
  /** Tells an automatic playtest who stands where. */
  private note: Actor | null = null;
  private saidPassed = false; private saidLast = false; private taught: number;

  constructor(readonly ctx: Ctx, readonly o: Order) {
    const s = this.s = new Stage(ctx), k = this.k = kept(ctx), n = o.n;
    s.menu = false;
    this.night = n === 12 ? SUNDAY : n === 13 ? MYSELF : NIGHTS[n];
    this.taught = ctx.save.get('taught', 0);
    const wear = [0, 1, 2].map((p) => { const i = k.on[p], v = i === null ? this.night.kinds[p][0] : OWN[i].kind; return this.night.kinds[p].includes(v) ? v : this.night.kinds[p][0]; }) as [number, number, number];
    let q: Square, go = 0;
    // On the very first evening a hat is among the things that help.
    do q = open(this.night, 0, (Math.floor(ctx.random.next() * 1e9) + go * 77) >>> 0, n === 13 ? wear : undefined); while (this.taught === 0 && n === 0 && !lends(q).some((l) => l.part === 0) && ++go < 40);
    this.q = q;
    clear(ctx, 'square'); s.pic('square', 0, 0, L.back); s.pic('street', 0, -478, L.back + 1);
    this.cw = Math.min(117, 706 / this.night.cols); this.ch = Math.min(146, 812 / this.night.rows); this.size = Math.min(this.cw / 101, this.ch / 122); this.mid = this.night.orders ? -12 : 22;
    this.q.people.forEach((a, c) => { const d = this.doll(a, c), p = this.spot(c), wait = 0.1 + (this.night.rows - Math.floor(c / this.night.cols)) * 0.05 + (c % this.night.cols) * 0.02; d.x = p.x; d.y = p.y + 900; d.place(); void s.run(0.4, (t) => { d.y = p.y + 900 * (1 - easeOut(t)); d.place(); }, wait); });
    for (let c = 0; c < q.people.length; c++) { const p = this.spot(c), a = s.box(p.x, p.y, this.cw, this.ch, '#ffffff', L.mark - 1); a.alpha = 0; s.press([a], this.cw - 18, this.ch - 18, 'cell-' + c, () => this.choose(c), { keys: true, first: c === Math.floor(q.people.length / 2) }); ctx.world.spawn({ x: p.x, y: p.y, tags: ['cell', 'cell-' + c] }); }
    if (n !== 13) this.own = me(s, k, 318, -478, 0.92, L.street);
    this.top();
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.05)) });
    ctx.audio.music(n === 11 ? 'last' : 'square', { volume: 0.4, fade: 1 });
    ctx.platform.event('level_start', { level: n + 1 });
    const news = n === 12 ? W.nSun : n === 13 ? W.nMe : W['n' + n];
    if (news) this.speak(say(news, s.lang)); else if (n === 0) this.speak(this.t(this.taught ? 'third' : 'first'));
    void s.run(0.01, () => undefined, 0.85).then(() => { this.busy = false; this.sign(); });
  }
  private sign(): void { this.note?.kill(); this.note = this.ctx.world.spawn({ x: 0, y: 0, tags: ['who', this.q.people.map((w) => [...w.wear, w.what].join('')).join()] }); }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.s.lang, ...v); }
  private doll(a: Person, cell: number): Doll { const d = new Doll(this.s, a, this.size, L.people + Math.floor(cell / this.night.cols), a.what === 4 ? this.k.on : undefined); this.dolls.set(a.id, d); if (a.what === 4) d.things.forEach((x, p) => { if (this.k.on[p] === null) { x.visible = true; d.dress(p, a.wear[p]); } }); return d; }
  spot(c: number): { x: number; y: number } { const { cols, rows } = this.night; return { x: ((c % cols) - (cols - 1) / 2) * this.cw, y: this.mid + ((rows - 1) / 2 - Math.floor(c / cols)) * this.ch }; }
  private cellAt(x: number, y: number): number { const { cols, rows } = this.night, i = Math.floor(x / this.cw + cols / 2), j = Math.floor(rows / 2 - (y - this.mid) / this.ch); return i < 0 || j < 0 || i >= cols || j >= rows ? -1 : j * cols + i; }

  // ───────── Above and below the square ─────────

  private top(): void {
    const { s, night, q, o } = this;
    s.button(-312, 586, 80, 80, '', L.bar, 'pause', () => this.pause(), { icon: 'menu', back: true });
    s.plate('card', -178, 586, 172, 92, L.bar); s.pic('lend', -226, 588, L.text, 0.95); this.count = s.print(-140, 588, o.n === 12 ? '∞' : String(q.left), 50, INK, L.text, 90);
    if (o.n >= 12) { s.plate('dark', 132, 586, 420, 84, L.bar); s.print(132, 588, this.t(o.n === 12 ? 'sunday' : 'myself'), 34, CREAM, L.text, 390); if (o.n === 13) { this.barText = s.print(300, 588, '0', 40, MUSTARD, L.text, 90); } return; }
    s.plate('dark', 132, 586, 420, 92, L.bar); const gx = this.barX(night.goal);
    s.box(132, 562, 380, 24, '#1b264a', L.bar + 0.2, 12); this.bar = s.box(132, 562, 380, 24, MUSTARD, L.bar + 0.4, 12); this.barText = s.print(-10, 604, '0', 34, CREAM, L.text, 110);
    s.pic('starOff', gx, 564, L.text, 0.62); s.pic('starOff', 322, 564, L.text, 0.62); this.hud = [s.pic('starOn', gx, 564, L.text + 0.1, 0.72), s.pic('starOn', 322, 564, L.text + 0.1, 0.72)]; this.hud.forEach((a) => { a.visible = false; });
    s.print(Math.min(gx, 222), 604, String(night.goal), 26, '#cdd6f0', L.text, 90); s.print(304, 604, String(night.full), 26, '#cdd6f0', L.text, 90);
    this.fillBar(0);
    const list = q.orders, w = 224;
    list.forEach((r, i) => { const x = (i - (list.length - 1) / 2) * (w + 8), y = 494, face = s.plate('chip', x, y, w, 74, L.bar), a = s.pic(`w${r.part}-${r.kind}`, x - 72, y + (r.part === 0 ? -29 : r.part === 1 ? 11 : 38), L.text, 0.72), b = s.text(x + 36, y, say(THINGS[r.part][r.kind], s.lang), 25, INK, L.text, { width: 140, max: 2 }).actor; this.chips.push([face, a, b]); });
  }
  private barX(v: number): number { return 132 - 190 + 380 * clamp(v / this.night.full, 0, 1); }
  private fillBar(v: number): void { if (!this.bar) return; const k = clamp(v / this.night.full, 0.001, 1); this.bar.scaleX = k; this.bar.x = 132 - 190 + 190 * k; }
  private speak(text: string): void {
    for (const a of this.speech) if (a.alive) a.kill();
    const s = this.s, n = s.sheet.actors.length;
    s.plate('chip', 0, -590, 700, 88, L.bar); s.text(0, -590, text, 29, INK, L.text, { width: 664, max: 2 });
    this.speech = s.sheet.actors.slice(n);
  }
  private score(): void {
    const { s, q, o, night } = this;
    if (o.n !== 12) this.count.setText(String(Math.max(0, q.left)));
    if (o.n === 13) { this.barText.setText(String(this.counts.mine)); return; }
    if (o.n === 12) return;
    const from = this.shown, to = q.score; this.shown = to;
    void s.run(0.5, (k) => { const v = from + (to - from) * easeOut(k); this.fillBar(v); this.barText.setText(String(Math.round(v))); });
    [night.goal, night.full].forEach((g, i) => { if (to >= g && !this.hud[i].visible) { this.hud[i].visible = true; hear(this.ctx, 'chime', { volume: 0.6, rate: 1 + i * 0.12 }); const a = this.hud[i], z = a.scaleX; void s.run(0.4, (k) => { a.scaleX = a.scaleY = z * (1.7 - 0.7 * easeOut(k)); }); } });
    q.orders.forEach((r, i) => { const c = this.chips[i]; if (r.done && c[1].alpha === 1) { c[1].alpha = c[2].alpha = 0.35; s.pic('tick', c[0].x + 40, c[0].y, L.text + 1, 1.2); } });
  }

  // ───────── Borrowing ─────────

  private why(r: number): string { return this.t(r === 1 ? 'asleep' : r === 2 ? 'stuck' : r === 3 ? 'same' : 'far'); }
  private nod(cell: number): void { const d = this.dolls.get(this.q.people[cell].id); if (d) void this.s.run(0.35, (k) => { d.tilt = Math.sin(k * Math.PI * 2) * 5; d.place(); }); }
  /** Which of the three things the finger is on. */
  private partAt(c: number, y: number): number { if (!this.taught && this.o.n === 0) return 0; const v = (y - this.spot(c).y) / (this.size * PH); return v > 0.155 ? 0 : v > -0.2 ? 1 : 2; }

  private async lend(a: number, b: number, p: number): Promise<void> {
    const { q, s } = this, r = refuses(q, a, b, p);
    this.unmark();
    if (r) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(this.why(r)); this.nod(b >= 0 && r !== 4 && q.people[b]?.what ? b : a); return; }
    this.busy = true; this.note?.kill(); this.note = null; this.idle = 0; this.hint = -1; this.hand?.kill(); this.hand = null;
    const x = this.dolls.get(q.people[a].id)!, y = this.dolls.get(q.people[b].id)!, side = Math.abs(a - b) === 1;
    const lent = say(THINGS[p][q.people[a].wear[p]], s.lang); q.left--; swap(q, a, b, p);
    hear(this.ctx, 'swap', { volume: 0.7 });
    x.look('face4'); y.look('face4'); for (const d of [x, y]) d.lift[p] = 0;
    x.things[p].layer += 6; y.things[p].layer += 6;
    // The two things pass each other in the air, and both necks go short when they land.
    await s.run(0.3, (k) => { const e = easeBoth(k), up = Math.sin(k * Math.PI) * 34, one = x.things[p], two = y.things[p], z = p === 0 ? 1 : 0.6; one.x = x.x + (y.x - x.x) * e + (side ? 0 : up * z); one.y = x.y + (y.y - x.y) * e + (side ? up * z : 0); two.x = y.x + (x.x - y.x) * e - (side ? 0 : up * z); two.y = y.y + (x.y - y.y) * e - (side ? up * z * 0.3 : 0); });
    x.things[p].layer -= 6; y.things[p].layer -= 6; x.dress(p, q.people[a].wear[p]); y.dress(p, q.people[b].wear[p]); x.things[p].visible = y.things[p].visible = true; x.place(); y.place(); hear(this.ctx, 'pop', { volume: 0.5 });
    await s.run(0.14, (k) => { for (const d of [x, y]) { d.hop = -7 * Math.sin(k * Math.PI); d.place(); } });
    x.rest(); y.rest(); this.score();
    const any = await this.waves();
    if (!any) this.speak(this.t('nothing', lent));
    else if (!this.taught && this.o.n === 0) { this.taught = 1; this.ctx.save.set('taught', 1); this.speak(this.t('two')); }
    await this.settle();
  }
  /** Parades leave until nobody has company any more. */
  private async waves(): Promise<boolean> {
    const { q, s, night } = this; let any = false;
    for (let w = 0; w < 40; w++) {
      const list = teams(q); if (!list.length) break;
      any = true;
      // First what they have alike comes forward, so that one sees why.
      const cells = list.map((t) => t.cells.map((c) => this.dolls.get(q.people[c].id)!)), glow = list.flatMap((t) => t.cells.map((c) => { const p = this.spot(c), a = s.pic('spot', p.x, p.y, L.mark, Math.min(this.cw / 118, this.ch / 132)); a.alpha = 0; return a; }));
      hear(this.ctx, 'drum', { volume: 0.7, rate: 1 + Math.min(4, w) * 0.08 });
      await s.run(0.36, (k) => { const e = Math.sin(k * Math.PI); glow.forEach((a) => { a.alpha = Math.min(1, k * 3); }); list.forEach((t, i) => cells[i].forEach((d) => { for (const p of t.same) d.lift[p] = 11 * e; d.place(); })); });
      glow.forEach((a) => a.kill());
      const st = march(q, w, orderWorth(this.o.n))!, k = this.k;
      st.teams.forEach((t, i) => {
        const mid = t.cells.map((c) => this.spot(c)).reduce((a, b) => ({ x: a.x + b.x / t.cells.length, y: a.y + b.y / t.cells.length }), { x: 0, y: 0 });
        this.float(mid.x, mid.y, '+' + st.points[i], st.points[i] >= 60 ? 58 : 46);
        this.counts.teams++; this.counts.longest = Math.max(this.counts.longest, t.cells.length); if (t.mine) this.counts.mine++;
        st.gone[i].forEach((a) => { if (a.what !== 3 && a.what !== 4) { const v = album(a.wear); if (!k.album.includes(v)) k.album.push(v); } });
        this.parade(cells[i], st.gone[i]);
      });
      if (st.twice) { this.speak(this.t('twice')); hear(this.ctx, 'cheer', { volume: 0.6 }); }
      for (const r of st.orders) { this.speak(this.t('struck', say(THINGS[r.part][r.kind], s.lang), orderWorth(this.o.n))); hear(this.ctx, 'cheer', { volume: 0.7 }); }
      if (st.woke.length) hear(this.ctx, 'wake', { volume: 0.5 });
      this.score();
      await this.fall(st.from, st.woke);
      void night;
    }
    return any;
  }
  private float(x: number, y: number, text: string, size: number): void { const a = this.s.print(clamp(x, -270, 270), y, text, size, '#fff4dd', L.float, 260, TOMATO); void this.s.run(0.9, (k) => { a.y = y + 70 * easeOut(k); a.alpha = k < 0.6 ? 1 : 1 - (k - 0.6) / 0.4; }).then(() => a.kill()); }
  /** They hop down to the street in front and walk off, one of them half a beat late. */
  private parade(list: Doll[], who: Person[]): void {
    const s = this.s, lane = this.lane++ % 2, late = Math.floor(this.ctx.random.next() * list.length), order = list.slice().sort((a, b) => b.x - a.x || a.y - b.y);
    order.forEach((d, i) => {
      const mine = d.who.what === 4, fx = d.x, fy = d.y, tx = 90 - i * 84, ty = -458 - lane * 26, wait = i * 0.06; d.look('face2'); d.lift = [0, 0, 0]; if (d.zzz) d.zzz.visible = false;
      this.dolls.delete(d.who.id); d.deep(L.street + 1 + lane + (list.length - i) * 0.09);
      void s.run(0.45, (k) => { const e = easeBoth(k); d.x = fx + (tx - fx) * e; d.y = fy + (ty - fy) * e; d.hop = Math.sin(k * Math.PI) * 40; d.place(); }, wait)
        .then(() => s.run(1.9 - i * 0.04, (k) => { const beat = k * 9 + (i === late ? 0.5 : 0); d.x = tx + 640 * k; d.hop = Math.abs(Math.sin(beat * Math.PI)) * 13; d.tilt = Math.sin(beat * Math.PI) * 6; d.place(); }))
        .then(() => d.kill());
      void mine;
    });
    void who; for (let i = 0; i < 4; i++) void s.run(0.01, () => undefined, 0.5 + i * 0.22).then(() => hear(this.ctx, 'step', { volume: 0.4, rate: i % 2 ? 0.94 : 1.06 }));
  }
  private async fall(from: number[], woke: number[]): Promise<void> {
    const { q, s, night } = this, moves: { d: Doll; x: number; y0: number; y1: number }[] = [];
    q.people.forEach((a, c) => {
      const p = this.spot(c); let d = this.dolls.get(a.id);
      if (!d) { d = this.doll(a, c); d.x = p.x; d.y = this.spot(c % night.cols).y - from[c] * this.ch; d.place(); }
      if (d.y !== p.y) moves.push({ d: d, x: p.x, y0: d.y, y1: p.y });
      d.deep(L.people + Math.floor(c / night.cols));
      if (woke.includes(a.id)) { d.zzz?.kill(); d.zzz = null; d.look('face4'); const e = d; void s.run(0.01, () => undefined, 0.8).then(() => e.rest()); }
    });
    if (moves.length) await s.run(0.34, (k) => { for (const m of moves) { const e = k < 0.8 ? (k / 0.8) ** 1.6 : 1; m.d.x = m.x; m.d.y = m.y0 + (m.y1 - m.y0) * e; m.d.hop = k > 0.8 ? -5 * Math.sin(((k - 0.8) / 0.2) * Math.PI) : 0; m.d.place(); } });
  }
  /** After every borrowing: is it over, can anybody still help anybody? */
  private async settle(): Promise<void> {
    const { q, o, night } = this;
    keep(this.ctx, this.k);
    if (o.n !== 12 && q.left <= 0) { this.close(); return; }
    for (let g = 0; g < 12 && !lends(q).length; g++) {
      this.speak(this.t('front')); const home = frontHome(q); hear(this.ctx, 'step', { volume: 0.5 });
      home.forEach((a) => { const d = this.dolls.get(a.id); if (d && !q.people.includes(a)) { this.dolls.delete(a.id); void this.s.run(0.6, (k) => { d.y -= 9; for (const x of d.all) if (x.alive) x.alpha = 1 - k; d.place(); }).then(() => d.kill()); } });
      await this.fall(q.people.map((_a, c) => (c < night.cols ? -1 : c - night.cols)), []); await this.waves(); this.score();
    }
    if (o.n < 12) {
      if (q.score >= night.goal && !this.saidPassed) { this.saidPassed = true; this.speak(this.t('passed')); this.stopper = this.s.button(-272, -478, 158, 84, this.t('stop'), L.street + 5, 'stop', () => { if (!this.busy && !this.over) this.close(); }, { look: 'primary', size: 30 }); }
      else if (q.left === 3 && !this.saidLast) { this.saidLast = true; this.speak(this.t('last')); }
    }
    this.busy = false; this.sign();
  }

  // ───────── Choosing by taps and keys ─────────

  private unmark(): void { for (const a of [...this.marks, ...this.cards]) if (a.alive) a.kill(); this.marks = []; this.cards = []; this.at = -1; this.part = -1; this.s.steer = false; }
  choose(c: number): void {
    if (this.busy || this.over) return;
    this.idle = 0;
    if (this.at >= 0 && this.part >= 0 && c !== this.at) { const a = this.at, p = this.part; if (refuses(this.q, a, c, p) !== 4) { void this.lend(a, c, p); return; } }
    if (c === this.at) { this.unmark(); return; }
    const who = this.q.people[c];
    if (who.what === 1) { this.unmark(); hear(this.ctx, 'nope', { volume: 0.4 }); this.speak(this.t('asleep')); this.nod(c); return; }
    this.unmark(); this.at = c; this.since = this.clock; hear(this.ctx, 'tap', { volume: 0.5 });
    const p = this.spot(c), s = this.s; this.marks.push(s.pic('spot', p.x, p.y, L.mark, Math.min(this.cw / 118, this.ch / 132)));
    this.s.steer = this.ctx.input.device !== 'touch';
    this.strip(); this.speak(this.t('pick'));
    if (s.steer) this.take(who.what === 2 ? 1 : 0);
  }
  /** The three things of the chosen one, large, on the street. */
  private strip(): void {
    const s = this.s, who = this.q.people[this.at], n = s.sheet.actors.length;
    for (const a of this.cards) if (a.alive) a.kill();
    s.box(0, -478, 1060, 150, '#2c3b68', L.hold - 2).alpha = 0.93;
    who.wear.forEach((k, p) => { const x = (p - 1) * 234, on = this.part === p, no = p === 0 && who.what === 2, face = s.plate(on ? 'picked' : 'card', x, -478, 222, 132, L.hold - 1), own = who.what === 4 && this.k.on[p] !== null && OWN[this.k.on[p]!].kind === k ? 'own' + this.k.on[p] : '', a = own ? s.pic(own, x, -478, L.hold, 1.7) : s.pic(`big-w${p}-${k}`, x, -478, L.hold, 0.72); a.y += (p === 0 ? -44 : p === 1 ? 20 : 52) * 1.72; if (no) { a.alpha = 0.4; s.pic('lock', x + 78, -452, L.hold + 0.5, 0.7); } s.press([face, a], 222, 132, 'part-' + p, () => this.take(p), { quiet: true }); });
    this.cards = s.sheet.actors.slice(n);
  }
  private take(p: number): void {
    if (this.at < 0) return;
    const who = this.q.people[this.at], s = this.s;
    if (p === 0 && who.what === 2) { hear(this.ctx, 'nope', { volume: 0.4 }); this.speak(this.t('stuck')); return; }
    this.part = p; hear(this.ctx, 'tap', { volume: 0.4 }); this.strip(); this.speak(this.t('give'));
    for (const a of this.marks.slice(1)) a.kill(); this.marks.length = 1;
    const { cols } = this.night, me0 = this.spot(this.at);
    for (const [c, x, y, turn] of [[this.at - 1, -1, 0, 180], [this.at + 1, 1, 0, 0], [this.at - cols, 0, 1, 90], [this.at + cols, 0, -1, -90]] as const) if (c >= 0 && c < this.q.people.length && !refuses(this.q, this.at, c, p)) { const q = this.spot(c); this.marks.push(s.pic('spot', q.x, q.y, L.mark, Math.min(this.cw / 118, this.ch / 132))); this.marks[this.marks.length - 1].alpha = 0.6; const a = s.pic('arrow', me0.x + (x * this.cw) / 2, me0.y + (y * this.ch) / 2, L.hold - 3, 0.62); a.angle = turn; this.marks.push(a); }
  }

  // ───────── Every frame ─────────

  private tick(dt: number): void {
    const { ctx, s, q } = this, inp = ctx.input, ptr = inp.pointer; this.clock += dt;
    if (s.depth > 0) { this.grip?.pic.kill(); this.grip = null; return; }
    if (this.own) { this.own.hop = Math.abs(Math.sin(this.clock * 1.6)) * 4; this.own.place(); }
    this.fingers(ptr);
    const st = inp.stick('walk'), dir = Math.hypot(st.x, st.y) < 0.6 ? 0 : Math.abs(st.x) > Math.abs(st.y) ? (st.x > 0 ? 1 : 2) : st.y > 0 ? 3 : 4, fresh = dir !== this.stick ? dir : 0; this.stick = dir;
    if (this.at >= 0 && !this.busy) {
      // With keys: 1, 2, 3 or Space change the thing, an arrow gives it away.
      for (let p = 0; p < 3; p++) if (inp.pressed('part' + (p + 1))) { s.steer = true; this.take(p); }
      if (s.steer) {
        if (inp.pressed('back')) { const p = this.spot(this.at); this.unmark(); s.focus(p); return; }
        if (inp.pressed('use') && this.clock > this.since + 0.06 && this.part >= 0) { let p = (this.part + 1) % 3; if (p === 0 && q.people[this.at].what === 2) p = 1; this.take(p); }
        if (fresh && this.part >= 0) { const c = this.at + [0, 1, -1, -this.night.cols, this.night.cols][fresh], from = this.at, ok = c >= 0 && c < q.people.length && refuses(q, from, c, this.part) !== 4; void this.lend(from, ok ? c : from, this.part); s.focus(this.spot(ok ? c : from)); return; }
      }
    }
    // Who hesitates gets a glance, no answer; on the first evenings a pair lifts the thing that would help.
    if (!this.busy && !this.over && !this.grip) this.idle += dt;
    if (this.idle > 5 && this.at < 0 && !this.over) {
      const list = lends(q), first = !this.taught && this.o.n === 0, l = (first ? list.filter((x) => x.part === 0) : [])[0] ?? list[Math.floor(this.clock) % Math.max(1, list.length)];
      this.idle = 0; if (!l) return;
      const a = this.dolls.get(q.people[l.a].id), b = this.dolls.get(q.people[l.b].id);
      if (this.o.n < 2) for (const d of [a, b]) { if (d) void s.run(1.1, (k) => { d.lift[l.part] = Math.abs(Math.sin(k * Math.PI * 2)) * 14; d.place(); }); }
      else if (a) { a.look('face4'); void s.run(1.4, (k) => { a.tilt = Math.sin(Math.min(1, k * 3) * 1.57) * (l.b === l.a + 1 ? -9 : 6) * (k > 0.8 ? (1 - k) * 5 : 1); a.place(); }).then(() => { a.tilt = 0; if (!a.gone) { a.rest(); a.place(); } }); }
    }
    if (!this.taught && this.o.n === 0 && !this.busy && !this.hand && !this.grip && this.at < 0 && this.hint !== -2) this.point();
  }
  /** On the very first evening a hand shows the movement. */
  private point(): void {
    const l = lends(this.q).find((x) => x.part === 0); if (!l) { this.hint = -2; return; }
    const a = this.spot(l.a), b = this.spot(l.b), s = this.s, h = this.hand = s.pic('hand', a.x, a.y, L.hold + 3, 0.8), up = 0.25 * PH * this.size, w = this.q.people[l.a].wear[0], g = s.pic('w0-' + w, a.x, a.y, L.hold + 2, this.size * 1.12); g.alpha = 0;
    void s.run(1.7, (k) => { if (!h.alive) { if (g.alive) g.kill(); return; } const e = easeBoth(clamp((k - 0.2) / 0.5, 0, 1)); h.x = a.x + (b.x - a.x) * e + 14; h.y = a.y + (b.y - a.y) * e + up - 40; g.x = a.x + (b.x - a.x) * e; g.y = a.y + (b.y - a.y) * e + 10; g.alpha = k > 0.12 && k < 0.8 ? 0.95 : 0; h.alpha = k > 0.85 ? (1 - k) / 0.15 : Math.min(1, k * 8); }).then(() => { if (g.alive) g.kill(); if (h.alive) h.kill(); void s.run(0.01, () => undefined, 0.7).then(() => { if (this.hand === h) this.hand = null; }); });
  }
  private fingers(ptr: { x: number; y: number; down: boolean; pressed: boolean }): void {
    const s = this.s;
    if (ptr.pressed && !this.busy && !this.over && s.calm <= 0 && !this.grip) {
      const c = this.cellAt(ptr.x, ptr.y);
      if (c >= 0) { const p = this.partAt(c, ptr.y), who = this.q.people[c]; this.grip = { cell: c, part: p, x: ptr.x, y: ptr.y, moved: false, pic: s.pic(`big-w${p}-${who.wear[p]}`, ptr.x, ptr.y, L.hold + 1, 0.5) }; this.grip.pic.visible = false; }
      return;
    }
    const g = this.grip; if (!g) return;
    const dx = ptr.x - g.x, dy = ptr.y - g.y, far = Math.hypot(dx, dy), who = this.q.people[g.cell], shift = (g.part === 0 ? -44 : g.part === 1 ? 14 : 50) * 1.2;
    if (ptr.down) {
      if (!g.moved && far > 16) {
        g.moved = true; this.unmark(); this.hand?.kill(); this.hand = null;
        if (who.what === 1 || (who.what === 2 && g.part === 0)) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(this.t(who.what === 1 ? 'asleep' : 'stuck')); this.nod(g.cell); g.pic.kill(); this.grip = null; return; }
        g.pic.visible = true; hear(this.ctx, 'pop', { volume: 0.5 }); const d = this.dolls.get(who.id); if (d) d.things[g.part].alpha = 0.25;
      }
      if (g.moved) { g.pic.x = ptr.x; g.pic.y = ptr.y + shift + 34; const c = this.goalOf(g.cell, dx, dy); if (this.marks[0]?.alive) this.marks[0].kill(); this.marks = []; if (c >= 0) { const p = this.spot(c); this.marks.push(s.pic('spot', p.x, p.y, L.mark, Math.min(this.cw / 118, this.ch / 132))); } }
      return;
    }
    g.pic.kill(); this.grip = null;
    if (!g.moved) { this.choose(g.cell); return; }
    const d = this.dolls.get(who.id); if (d) d.things[g.part].alpha = 1;
    const c = this.goalOf(g.cell, dx, dy); this.unmark();
    if (c < 0) { hear(this.ctx, 'tap', { volume: 0.3 }); if (far > 60) this.speak(this.t('far')); return; }
    if (!this.busy) void this.lend(g.cell, c, g.part);
  }
  /** A fling in one of four directions is enough. */
  private goalOf(c: number, dx: number, dy: number): number { if (Math.hypot(dx, dy) < 42) return -1; const { cols, rows } = this.night, side = Math.abs(dx) > Math.abs(dy), x = (c % cols) + (side ? Math.sign(dx) : 0), y = Math.floor(c / cols) - (side ? 0 : Math.sign(dy)); return x < 0 || y < 0 || x >= cols || y >= rows ? -1 : y * cols + x; }

  // ───────── The end of an evening ─────────

  private close(): void {
    const { s, q, o, night, k, ctx } = this, short = night.goal - q.score, price = FAVOUR[this.favours];
    this.over = true; this.unmark();
    if (o.n < 12 && short > 0 && short <= 30 && price !== undefined && k.candy >= price) {
      s.open((close) => {
        s.plate('veil', 0, 0, 1060, 1760, L.veil); s.plate('card', 0, 0, 620, 420, L.over); s.print(0, 140, this.t('favour'), 50, INK, L.top, 560); s.text(0, 74, this.t('favour2', short), 30, '#6a6480', L.top, { width: 540 });
        s.button(0, -20, 420, 100, String(price), L.top, 'favour', () => { close(); k.candy -= price; keep(ctx, k); this.favours++; q.left++; hear(ctx, 'coin'); this.over = false; this.score(); this.busy = false; }, { look: 'primary', icon: 'candy', size: 44, first: true });
        s.button(0, -138, 420, 84, this.t('no'), L.top, 'enough', () => { close(); this.result(); }, { size: 30, back: true });
      });
      return;
    }
    void s.run(0.01, () => undefined, 0.9).then(() => this.result());
  }
  private result(): void {
    const { s, q, o, night, k, ctx } = this, n = o.n, L2 = s.lang;
    ctx.platform.mayLeave(true);
    if (n === 13) {
      const better = this.counts.mine > k.me; if (better) k.me = this.counts.mine; keep(ctx, k); ctx.platform.event('level_end', { level: 14, joined: this.counts.mine });
      s.open(() => { s.plate('veil', 0, 0, 1060, 1760, L.veil); s.plate('card', 0, 0, 640, 720, L.over); const d = me(s, k, 0, 170, 2, L.top); void d; s.text(0, -30, this.t('joined', this.counts.mine), 38, INK, L.top, { width: 560, max: 2 }); s.text(0, -106, this.t('best', k.me), 30, '#6a6480', L.top); s.button(0, -196, 440, 96, this.t('again'), L.top, 'again', () => ctx.goto('square', o), { look: 'primary', size: 38, first: true }); s.button(0, -300, 440, 80, this.t('list'), L.top, 'list', () => ctx.goto('nights'), { size: 30, back: true }); });
      return;
    }
    const pass = q.score >= night.goal, full = q.score >= night.full, sweets = candy(q.score, n, pass), firstEnd = n === 11 && pass && !k.stars[11];
    k.candy += sweets; k.best[n] = Math.max(k.best[n] ?? 0, q.score); k.stars[n] = Math.max(k.stars[n] ?? 0, full ? 2 : pass ? 1 : 0); for (let i = 0; i < 12; i++) { k.best[i] = k.best[i] ?? 0; k.stars[i] = k.stars[i] ?? 0; } keep(ctx, k);
    ctx.platform.event('level_end', { level: n + 1, won: pass, full: full, score: q.score }); ctx.platform.rank.submit(k.best.reduce((a, b) => a + b, 0));
    hear(ctx, pass ? 'cheer' : 'drum', { volume: 0.8 });
    s.open(() => {
      s.plate('veil', 0, 0, 1060, 1760, L.veil); s.plate(full ? 'done' : 'card', 0, 0, 660, 930, L.over);
      s.print(0, 384, this.t(full ? 'house' : pass ? 'win' : 'lose'), 58, INK, L.top, 600);
      [0, 1].forEach((i) => { const on = i ? full : pass, a = s.pic(on ? 'starOn' : 'starOff', (i - 0.5) * 120, 280, L.top, 1.6); if (on) { const z = a.scaleX; a.scaleX = a.scaleY = 0.01; void s.run(0.4, (t) => { a.scaleX = a.scaleY = z * (t < 0.7 ? easeOut(t / 0.7) * 1.15 : 1.15 - 0.15 * ((t - 0.7) / 0.3)); }, 0.35 + i * 0.35).then(() => hear(ctx, 'chime', { volume: 0.5, rate: 1 + i * 0.15 })); } });
      const num = s.print(0, 176, '0', 76, pass ? TOMATO : NAVY, L.top, 400); void s.run(0.7, (t) => num.setText(String(Math.round(q.score * easeOut(t)))), 0.1);
      s.text(0, 110, pass ? this.t('teams', this.counts.teams) + '　' + this.t('longest', this.counts.longest) : this.t('lose2', night.goal - q.score), 28, '#6a6480', L.top, { width: 600, max: 1 });
      s.plate('chip', 0, 36, 260, 74, L.top - 0.5); s.pic('candy', -58, 36, L.top, 0.9); s.print(34, 36, '+' + sweets, 40, INK, L.top, 150);
      const who = new Doll(s, { wear: [night.kinds[0][n % night.kinds[0].length], night.kinds[1][n % 3], night.kinds[2][n % 3]], what: n > 6 && n % 3 === 1 ? 3 : 0, id: n }, 1.15, L.top); who.x = -240; who.y = -92; who.look(pass ? 'face2' : 'face0'); who.place();
      s.plate('dark', 66, -92, 460, 112, L.top - 0.5); s.text(66, -92, firstEnd ? this.t('allDone') : say(W['d' + ((n + (pass ? 0 : 5)) % 12)], L2), 29, CREAM, L.top, { width: 420, max: 3 });
      if (pass && n < 11) { s.button(0, -230, 480, 108, this.t('next'), L.top, 'next', () => { void ctx.platform.ads.break().then(() => ctx.goto('square', { n: n + 1 })); }, { look: 'primary', size: 42, first: true }); s.button(-160, -348, 290, 84, this.t('again'), L.top, 'again', () => ctx.goto('square', o), { size: 29 }); s.button(160, -348, 290, 84, this.t('list'), L.top, 'list', () => ctx.goto('nights'), { size: 29, back: true }); }
      else { s.button(0, -230, 480, 108, this.t(pass ? 'list' : 'again'), L.top, pass ? 'list' : 'again', () => (pass ? ctx.goto('nights') : ctx.goto('square', o)), { look: 'primary', size: 42, first: true }); s.button(0, -348, 340, 84, this.t(pass ? 'again' : 'list'), L.top, pass ? 'again' : 'list', () => (pass ? ctx.goto('square', o) : ctx.goto('nights')), { size: 29, back: true }); }
    });
  }
  private pause(): void {
    const { s, ctx, o } = this; if (this.over) return;
    ctx.platform.mayLeave(true); this.unmark();
    s.open((close) => {
      s.plate('veil', 0, 0, 1060, 1760, L.veil); s.pic('drum', 0, 250, L.top, 2.2); s.print(0, 130, this.t('pause'), 52, CREAM, L.top, 600);
      s.button(0, 10, 440, 100, this.t('resume'), L.top, 'resume', close, { look: 'primary', size: 38, first: true, back: true });
      s.button(0, -108, 440, 86, this.t('reset'), L.top, 'reset', () => ctx.goto('square', o), { size: 30 }); s.button(0, -214, 440, 86, this.t('list'), L.top, 'list', () => ctx.goto('nights'), { size: 30 });
    }, () => ctx.platform.mayLeave(false));
  }
}
export function squareScene(ctx: Ctx, o?: Order): void { void WIDE; new Evening(ctx, o ?? { n: 0 }); }
