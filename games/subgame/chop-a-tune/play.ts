// One guest, one tune: listening, cutting, frying.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { FACES, PAL, food, forget, once, pic, type Veg } from './art';
import { EXTRA, SLIP, burnt, heard, judge, scrap, times, total, where, type Piece, type Verdict } from './rules';
import { load, store, type Dish, type Kept } from './state';
import { Singer, panSinger, voiceOf } from './sounds';
import { baseOf, kindsOf, type Tune } from './tunes';
import { Page, sk, write } from './ui';
import { GUESTS, T, langOf, say, type Lang, type Line } from './words';

const BOARD = { x: 0, y: 22, w: 928, h: 194 }, PAN = { x: -92, y: -160, w: 760, h: 142, inner: 690 }, KNOB = { x: 392, y: -148 };
/** The slowest and the fastest fire, in seconds per beat. */
const SLOW = 0.9, FAST = 0.4;

interface Bit extends Piece { image: string; actor: Actor; tag: Actor[] }
interface Row { base: Veg; size: number; bits: Bit[]; y: number; half: number; kinds: Veg[] }
interface Guest { body: Actor; mouth: Actor; brows: Actor[]; hands: Actor[]; voice: Singer; x: number; open: string; shut: string; since: number; sings: boolean; beard: boolean }
interface Cue { t: number; fn: () => void }

/** A guest at the far edge of the counter. */
export function seat(ctx: Ctx, who: string, x: number, y: number, scale: number, layer: number): Guest {
  const v = FACES[who], s = (a: Actor): Actor => { a.scaleX = a.scaleY = scale; return a; };
  const body = s(ctx.world.spawn({ x, y, image: pic(ctx, 'p.' + who), layer }));
  const my = v.marks.includes('cat') ? -30 : v.marks.includes('donkey') ? -40 : -25;
  const mouth = s(ctx.world.spawn({ x, y: y + my * scale, image: pic(ctx, 'smile'), layer: layer + 1 }));
  const brows = [-1, 1].map((q) => { const b = s(ctx.world.spawn({ x: x + q * 17 * scale, y: y + 9 * scale, image: pic(ctx, 'brow'), layer: layer + 1 })); b.scaleX *= -q; return b; });
  if (/cap|straw|hat|towel|band/.test(v.marks)) for (const b of brows) b.y -= 1.5;
  const hands = [-1, 1].map((q) => { const h = s(ctx.world.spawn({ x: x + q * 44 * scale, y: y - 74 * scale, image: pic(ctx, 'h.' + who), layer: layer + 2 })); h.scaleX *= q; return h; });
  const [name, base] = voiceOf(who);
  return { body, mouth, brows, hands, voice: new Singer(ctx, name, base, 0.62), x, open: pic(ctx, 'mouth'), shut: pic(ctx, 'smile'), since: 0, sings: false, beard: false };
}
export function sing(g: Guest, degree: number | null): void {
  g.mouth.setImage(degree === null ? g.shut : g.open); g.sings = degree !== null;
  const h = g.hands[1], down = g.body.y - 74 * g.body.scaleY;
  if (degree === null) { g.voice.off(); void h.tween({ y: down + 20 }, 0.07, 'out'); } else { g.voice.on(degree); void h.tween({ y: down }, 0.05, 'in'); }
}

export class Kitchen {
  private rows: Row[] = [];
  private guests: Guest[] = [];
  private cues: Cue[] = []; private clock = 0;
  private stage: 'arrive' | 'cut' | 'fry' | 'done' | 'free' = 'arrive';
  private knife: Actor; private shade: Actor; private knob: Actor; private flame: Actor; private shoe: Actor | null = null; private spoon: Actor | null = null;
  private at = 5; private row = 0; private drag = false; private seenX = 1e9; private keysUsed = false; private speedy = 0;
  private cell = 46; private left = -430; private marks: { a: Actor; u: number }[] = [];
  private heat: number; private beat = 0; private foot = 0; private turning = 0;
  private fire: { a: Actor; row: number }[] = []; private frying: { t: number; span: number } | null = null;
  private fxs: Fx; private oil: Loop | null = null;
  private help: Actor[] = []; private band: Actor[] = []; private talk: Actor[] = []; private history: { got: { len: number; loud: boolean }[][]; ok: boolean[][]; scale: number[] }[] = [];
  private heardOnce = 0; private cuts = 0; private kept: Kept; private lang: Lang; private chalk: Actor | null = null; private humB: Actor[] = [];
  private panSing: Singer[] = [];
  page: Page | null = null;

  constructor(private ctx: Ctx, readonly tune: Tune, readonly mode: 'guest' | 'carrot' | 'free', private leave: (next: boolean) => void) {
    this.kept = load(ctx); this.lang = langOf(ctx); this.fxs = fx(ctx, { layer: 60 });
    this.heat = ctx.save.get('chop.heat', 0.6);
    const add = (n: string, x: number, y: number, layer: number): Actor => ctx.world.spawn({ x, y, image: pic(ctx, n), layer });
    add('bg', 0, 0, -50);
    if (mode !== 'free') {
      const who = [tune.who, ...(tune.second ? [tune.second] : [])];
      this.guests = who.map((w, i) => seat(ctx, w, -392 + i * 118, 196, who.length > 1 ? 0.76 : 0.92, 4 + i * 4));
      for (const g of this.guests) g.body.onTap(() => { if (this.stage === 'cut') this.hum(); });
      const bowl = add('bowl' + this.kept.bowl, who.length > 1 ? -196 : -296, 152, 14); bowl.scaleX = bowl.scaleY = 0.8; this.bowl = bowl;
      this.shoe = add('shoe', KNOB.x - 74, KNOB.y - 30, 20);
    }
    add('board', BOARD.x, BOARD.y, 0); const p = add('pan', PAN.x, PAN.y, 0); p.scaleX = PAN.w / 926;
    this.shade = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3, height: 90, color: '#2a1420' }, layer: 28 }); this.shade.alpha = 0.55;
    this.knife = add('knife', 0, 0, 30);
    this.knob = add('knob', KNOB.x, KNOB.y, 20); this.flame = add('flame', KNOB.x - 74, KNOB.y + 26, 20);
    this.knob.onTap(() => undefined);
    write(ctx, KNOB.x, KNOB.y + 58, say(T.fire, this.lang), 17, PAL.cream, 21);
    this.panButton = sk.button({ x: KNOB.x - 18, y: -236, width: 168, height: 48, label: say(T.pan, this.lang), style: { color: '#e2624c', color2: '#cb4636', edgeColor: '#8e2c24', edge: 6, radius: 20 }, layer: 40, onTap: () => this.fry() });
    if (mode !== 'free') this.humButton();
    this.newRoots(true);
    if (mode === 'free') { this.stage = 'free'; this.hint(T.hPan, 4); }
    else { this.speak(GUESTS[tune.no - 1][1]); ctx.time.after(0.9, () => { if (this.stage === 'arrive') { this.stage = 'cut'; this.hum(); } }); }
    ctx.platform.event('level_start', { level: tune.no, mode });
  }
  private bowl: Actor | null = null;
  private panButton: { disabled: boolean; visible: boolean };

  private humButton(): void {
    const x = this.guests.length > 1 ? -148 : -240, b = sk.button({ x: x + 14, y: 146, width: 58, height: 44, icon: pic(this.ctx, 'ear'), iconSize: 38, style: 'side', layer: 16, onTap: () => { if (this.stage === 'cut') this.hum(); } });
    this.humB = [b.actor];
  }

  // ───────── The board ─────────

  private newRoots(first = false): void {
    this.sweep(); this.cuts = 0; this.row = 0;
    const n = this.tune.rows.length, extra = EXTRA[this.kept.tools.long];
    const longest = Math.max(...this.tune.rows.map(total)), whole = longest * (1 + extra);
    this.cell = 880 / Math.max(17.8, whole);
    this.left = -(whole * this.cell) / 2;
    this.rows = this.tune.rows.map((r, i) => {
      const size = total(r) * (1 + extra), base = baseOf(r), row: Row = { base, size, bits: [], half: n > 1 ? 25 : 40, y: n > 1 ? (i ? -10 : 74) : 34, kinds: this.mode === 'free' ? ['r', 't', 'c', 'l'] : kindsOf(r) };
      row.bits = [this.bit(row, 0, size, base)];
      return row;
    });
    if (first || !this.marks.length) {
      const lv = this.kept.tools.board, at = lv === 0 ? [] : lv === 1 ? [0.5] : [0.25, 0.5, 0.75];
      for (const q of at) { const a = this.ctx.world.spawn({ x: 0, y: BOARD.y - 2, shape: { kind: 'rect', width: q === 0.5 ? 4 : 2.5, height: 178, color: '#9a6236' }, layer: 1 }); a.alpha = 0.5; this.marks.push({ a, u: longest * q }); }
    }
    this.at = this.rows[0].size * 0.5;
    this.place();
  }
  private look(row: Row, from: number, to: number, kind: Veg, done = false): string {
    const w = Math.max(8, (to - from) * this.cell - (from > 0 || to < row.size ? 2 : 0));
    const thick = (u: number): number => (row.base === 'c' ? row.half * (1.12 - (0.56 * u) / row.size) : row.half) * (kind === 't' ? 0.92 : 1);
    return once(this.ctx, food(kind, w, thick(from), thick(to), from <= 0, to >= row.size - 0.01, done));
  }
  private bit(row: Row, from: number, to: number, kind: Veg): Bit {
    const w = (to - from) * this.cell, image = this.look(row, from, to, kind), actor = this.ctx.world.spawn({ x: 0, y: 0, image, layer: 10 });
    const b: Bit = { from, to, kind, image, actor, tag: [] };
    if (row.kinds.length > 1) {
      const a = sk.panel({ x: 0, y: 0, width: Math.max(26, Math.min(64, w - 6)), height: 30, style: 'side', layer: 12 }), i = this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, 'swap'), layer: 13 }); i.scaleX = i.scaleY = 0.62;
      b.tag = [a, i];
    }
    return b;
  }
  /** Golden once the fire has been there. */
  private brown(r: Row, b: Bit): void { const n = this.look(r, b.from, b.to, b.kind, true); b.actor.setImage(n); forget(this.ctx, b.image); b.image = n; }
  private drop(b: Bit): void { b.actor.kill(); for (const t of b.tag) t.kill(); forget(this.ctx, b.image); }
  private sweep(): void { for (const r of this.rows) for (const b of r.bits) this.drop(b); this.rows = []; for (const f of this.fire) f.a.kill(); this.fire = []; }
  private X(u: number): number { return this.left + u * this.cell; }
  private U(x: number): number { return (x - this.left) / this.cell; }
  /** Puts everything on the board where it belongs. */
  private place(): void {
    for (const r of this.rows) for (const b of r.bits) {
      const x = this.X((b.from + b.to) / 2); b.actor.x = x; b.actor.y = r.y;
      for (const t of b.tag) { t.x = x; t.y = r.y - r.half - (this.rows.length > 1 ? 14 : 26); }
    }
    for (const m of this.marks) m.a.x = this.X(m.u);
  }
  /** The piece whose right end lies under the knife: there the knife shaves instead of cutting. */
  private edge(): Bit | null { const r = this.rows[this.row]; let best: Bit | null = null, near = Math.min(11, this.cell * 0.32) / this.cell; for (const b of r?.bits ?? []) { const d = Math.abs(b.to - this.at); if (d < near) { near = d; best = b; } } return best; }

  private cut(): void {
    const r = this.rows[this.row], e = this.edge();
    if (e) { this.shave(e); return; }
    const slip = SLIP[this.kept.tools.knife], g = (this.ctx.random.next() + this.ctx.random.next() + this.ctx.random.next() - 1.5) * 2, u = this.at + g * slip;
    const i = r.bits.findIndex((b) => u > b.from + 0.18 && u < b.to - 0.18);
    this.knife.y += 0; this.dip = 1;
    if (i < 0) { this.ctx.audio.play('chop2', { volume: 0.3 }); return; }
    const old = r.bits[i], tail = i === r.bits.length - 1 && old.to - u < scrap(this.tune.rows[this.row]) && this.mode !== 'free';
    this.ctx.audio.play(this.cuts++ % 2 ? 'chop' : 'chop2', { volume: 0.8 });
    const made = tail ? [this.bit(r, old.from, u, old.kind)] : [this.bit(r, old.from, u, old.kind), this.bit(r, u, old.to, old.kind)];
    if (tail) this.fall(u, old.to, r);
    this.drop(old); r.bits.splice(i, 1, ...made); this.place();
    this.fxs.burst({ look: 'dot', count: 5, life: [0.2, 0.45], speed: [60, 170], gravity: 500, size: [7, 3], color: r.base === 'c' ? '#ffb070' : '#fffdf0' }, this.X(u), r.y);
    this.lesson();
  }
  private fall(from: number, to: number, r: Row): void { const b = this.bit(r, from, to, r.bits[r.bits.length - 1].kind); for (const t of b.tag) t.kill(); b.actor.x = this.X((from + to) / 2); b.actor.y = r.y; void b.actor.tween({ y: r.y - 60, x: b.actor.x + 30, angle: -70, alpha: 0 }, 0.5, 'in').then(() => { b.actor.kill(); forget(this.ctx, b.image); }); }
  private shave(b: Bit): void {
    const r = this.rows[this.row], len = Math.min(0.25, (b.to - b.from) * 0.4);
    if (b.to - b.from < 0.6) return;
    this.dip = 0.6; this.ctx.audio.play('peel', { volume: 0.7 });
    const i = r.bits.indexOf(b), n = this.bit(r, b.from, b.to - len, b.kind);
    this.fxs.burst({ look: 'paper', count: 2, life: [0.4, 0.7], speed: [40, 110], gravity: 420, size: [16, 12], color: r.base === 'c' ? '#f2843a' : '#f7f5ea', spin: [60, 200] }, this.X(b.to), r.y);
    this.drop(b); r.bits[i] = n; this.at = n.to; this.place();
  }
  private swap(r: Row, b: Bit): void {
    const k = r.kinds[(r.kinds.indexOf(b.kind) + 1) % r.kinds.length], i = r.bits.indexOf(b), n = this.bit(r, b.from, b.to, k);
    this.drop(b); r.bits[i] = n; this.place(); this.ctx.audio.play('pop-' + k, { volume: 0.6 });
    n.actor.scaleY = 0.8; void n.actor.tween({ scaleY: 1 }, 0.2, 'back');
  }

  // ───────── Hearing ─────────

  private start(cues: Cue[]): void { this.cues = cues.sort((a, b) => a.t - b.t); this.clock = -0.12; }
  hum(): void {
    this.hush(); const c: Cue[] = [], q = this.tune.beat / 4, again = this.heardOnce++ > 0; let end = 0;
    this.tune.rows.forEach((row, i) => {
      const g = this.guests[i] ?? this.guests[0]; let t = 0, n = 0;
      for (const s of heard(row.map((x) => x.len), row.map((x) => x.kind))) {
        const len = s.len * q;
        if (s.loud) { const d = this.tune.pitch[i][n++]; c.push({ t, fn: () => sing(g, d) }, { t: t + len - Math.min(0.07, len * 0.3), fn: () => sing(g, null) }); }
        t += len;
      }
      end = Math.max(end, t);
    });
    const lv = this.kept.tools.spoon;
    if (again && lv) { const step = lv > 1 ? Math.min(...this.tune.rows.flat().map((n) => (n.kind === 'l' ? n.len / 2 : n.len))) * q : this.tune.beat; for (let t = 0; t < end - 0.01; t += step) c.push({ t, fn: () => this.knock() }); }
    this.start(c); this.foot = 0; this.beat = 0;
    if (!again) this.ctx.time.after(0.4, () => this.lesson());
  }
  private knock(): void {
    this.ctx.audio.play('spoon', { volume: 0.5 });
    const s = (this.spoon ??= this.ctx.world.spawn({ x: this.guests.length > 1 ? -100 : -180, y: 150, image: pic(this.ctx, 'spoon'), layer: 15 }));
    s.angle = 0; s.scaleX = s.scaleY = 0.72; void s.tween({ angle: 16 }, 0.06, 'out').then(() => s.tween({ angle: 0 }, 0.09));
  }
  private hush(): void { this.cues = []; for (const g of this.guests) { g.voice.off(); if (g.sings) sing(g, null); } for (const s of this.panSing) s.off(); this.panSing = []; }

  // ───────── Frying ─────────

  private fry(): void {
    if ((this.stage !== 'cut' && this.stage !== 'free') || this.page) return;
    if (this.rows.every((r) => r.bits.length < 2)) { this.ctx.audio.play('chop2', { volume: 0.2 }); this.hint(this.ctx.input.device === 'touch' ? T.hCutTouch : this.ctx.input.device === 'pad' ? T.hCutPad : T.hCutKeys, 4); return; }
    this.hush(); this.stage = 'fry'; this.panButton.disabled = true; this.unhelp(); this.ctx.audio.play('pour', { volume: 0.7 });
    this.oil = this.ctx.audio.loop('oil', { volume: 0.35 });
    const tempo = this.tempo(), cues: Cue[] = [], n = this.rows.length; let span = 0;
    this.rows.forEach((r, i) => {
      const lens = times(r.bits, r.base, r.size), sum = lens.reduce((a, b) => a + b, 0), whole = this.mode === 'free' ? sum : total(this.tune.rows[i]), q = ((whole / sum) * tempo) / 4;
      const px = r.bits.reduce((s, b) => s + (b.to - b.from), 0) * this.cell, k = Math.min(1, PAN.inner / px), y = PAN.y - 4 + (n > 1 ? (i ? -27 : 27) : 0); let x = PAN.x - (px * k) / 2, t = 0;
      const sings = panSinger(this.ctx, r.base, i), tones = new Map<Veg, Singer>(); this.panSing.push(sings);
      const singer = (v: Veg): Singer => { let s = tones.get(v); if (!s) { s = v === r.base ? sings : panSinger(this.ctx, v, i); tones.set(v, s); this.panSing.push(s); } return s; };
      let note = 0; const pitch = this.tune.pitch[i];
      const f = this.ctx.world.spawn({ x, y: PAN.y - 40, image: pic(this.ctx, 'glow'), layer: 11 }); f.scaleX = 1.1; f.scaleY = n > 1 ? 0.62 : 0.95; f.alpha = 0; this.fire.push({ a: f, row: i }); f.y = y;
      r.bits.forEach((b, j) => {
        const w = (b.to - b.from) * this.cell * k, to = x + w / 2; x += w;
        for (const g of b.tag) g.kill(); b.tag = [];
        void b.actor.tween({ x: to, y, scaleX: k, scaleY: Math.min(1, k * 1.1) * (n > 1 ? 0.95 : 0.9) }, 0.42 + j * 0.02, 'in-out');
        const len = lens[j] * q, hop = (side: number): void => { const a = b.actor, h = n > 1 ? 12 : 20; void a.tween({ y: y + h, angle: side * 4 }, 0.07, 'out').then(() => a.tween({ y, angle: 0 }, 0.13, 'in')); this.fxs.burst({ look: 'smoke', count: 2, life: [0.4, 0.7], speed: [20, 50], angle: 90, spread: 50, size: [14, 34], color: '#fff2dc', alpha: [0, 0.35, 0] }, to, y + 20); };
        const sound = (at: number, l: number, side: number): void => { const d = pitch[Math.min(note, pitch.length - 1)] ?? 0; note++; const s = singer(b.kind); cues.push({ t: at, fn: () => { for (const o of tones.values()) o.off(0.02); this.ctx.audio.play('pop-' + b.kind, { volume: 0.75 }); s.on(d); hop(side); } }, { t: at + l - Math.min(0.05, l * 0.25), fn: () => s.off() }); };
        if (b.kind === 'l') { sound(t, len / 2, 1); sound(t + len / 2, len / 2, -1); } else if (b.kind === 't') cues.push({ t, fn: () => { b.actor.scaleY *= 0.96; } }); else sound(t, len, ((j % 2) * 2 - 1));
        cues.push({ t: t + Math.min(len * 0.6, 0.2), fn: () => this.brown(r, b) });
        t += len;
      });
      span = Math.max(span, t);
    });
    this.start(cues); this.clock = -0.85; this.frying = { t: 0, span };
    this.knife.visible = this.shade.visible = false;
  }
  private tempo(): number { return SLOW + (FAST - SLOW) * this.heat; }

  private finish(): void {
    this.frying = null; for (const s of this.panSing) s.off(); this.oil?.stop(0.5); this.oil = null; for (const f of this.fire) void f.a.tween({ alpha: 0 }, 0.3);
    if (this.mode === 'free') { this.ctx.time.after(0.4, () => { this.newRoots(); this.stage = 'free'; this.panButton.disabled = false; this.knife.visible = this.shade.visible = true; }); return; }
    const dish = this.rows.map((r) => ({ lens: times(r.bits, r.base, r.size), kinds: r.bits.map((b) => b.kind) })), v = judge(this.tune, dish, this.tempo() / this.tune.beat);
    this.stage = 'done'; this.keep(v, dish);
    this.ctx.platform.event('level_end', { level: this.tune.no, won: v.passed, stars: v.stars, share: Math.round(v.share * 100) });
    this.ctx.time.after(0.25, () => this.show(v));
  }
  private keep(v: Verdict, rows: Dish['rows']): void {
    const k = load(this.ctx), id = (this.mode === 'carrot' ? 'c' : '') + this.tune.no;
    k.coins += v.coins; k.dishes++; k.stars[id] = Math.max(k.stars[id] ?? 0, v.stars);
    if (v.passed && this.mode === 'guest') k.at = Math.max(k.at, Math.min(46, this.tune.no + 1));
    const old = k.worst[this.tune.no];
    if (v.share < 0.999 && (!old || v.share < old.share)) k.worst[this.tune.no] = { rows: rows.map((r) => ({ lens: r.lens.map((x) => Math.round(x * 100) / 100), kinds: r.kinds })), share: Math.round(v.share * 1000) / 1000 };
    this.kept = k; store(this.ctx, k);
  }

  // ───────── The answer ─────────

  private speak(l: Line): void {
    this.quiet(); const two = this.guests.length > 1, x0 = two ? -190 : -290, w = 400 - x0 - 20, x = x0 + w / 2;
    const t = write(this.ctx, x, 214, say(l, this.lang), 21, PAL.ink, 18, { wrap: w - 40 }), p = sk.panel({ x, y: 214, width: w, height: Math.max(54, t.height + 24), style: 'talk', layer: 17 });
    this.talk = [t, p]; for (const a of this.talk) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.2); }
  }
  private quiet(): void { for (const a of [...this.talk, ...this.band]) a.kill(); this.talk = []; this.band = []; }

  /** Both tunes as strips under each other, the last tries below as thin lines. */
  private strips(v: Verdict): void {
    this.quiet();
    const two = this.guests.length > 1, x0 = two ? -56 : -148, w = 400 - x0, n = v.rows.length, tall = n > 1 || this.history.length > 0, put = (x: number, y: number, ww: number, h: number, color: string, layer = 20, alpha = 1): void => { const a = this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width: Math.max(1.5, ww), height: h, radius: Math.min(h / 2, 5, Math.max(1, ww / 2)), color }, layer }); a.alpha = alpha; this.band.push(a); };
    this.band.push(sk.panel({ x: (x0 + 400) / 2 - 46, y: tall ? 194 : 216, width: w + 122, height: tall ? 136 : 84, style: 'dark', layer: 18 }));
    const bar = (list: { len: number; loud: boolean }[], scale: number, y: number, h: number, color: (i: number) => string, whole: number, layer: number, alpha: number): void => { let x = x0; const k = w / whole; list.forEach((s, i) => { const l = s.len * scale * k; if (s.loud) put(x + l / 2, y, l - 2.5, h, color(i), layer, alpha); else put(x + l / 2, y, l - 2.5, 2.5, color(i), layer, alpha); x += l; }); };
    v.rows.forEach((r, i) => {
      const whole = r.want.reduce((s, q) => s + q.len, 0), y = n > 1 ? 246 - i * 48 : 234, h = n > 1 ? 14 : 22;
      bar(r.want, 1, y, h, () => PAL.cream, whole, 20, 1); bar(r.got, r.scale, y - h - 5, h, (q) => (r.ok[q] ? '#8fd06a' : '#ff9a4a'), whole, 20, 1);
      this.history.slice(-2).forEach((o, q, all) => { if (o.got[i]) bar(o.got[i], o.scale[i], y - h * 2 - 9 - (all.length - 1 - q) * 8, 4, (z) => (o.ok[i][z] ? '#8fd06a' : '#ff9a4a'), whole, 20, 0.5); });
      if (i === 0) { this.band.push(write(this.ctx, x0 - 14 - 34, y, say(T.theirs, this.lang), 15, PAL.cream, 20, { room: 84 }), write(this.ctx, x0 - 14 - 34, y - h - 5, say(T.yours, this.lang), 15, PAL.cream, 20, { room: 84 })); }
    });
    this.history.push({ got: v.rows.map((r) => r.got), ok: v.rows.map((r) => r.ok), scale: v.rows.map((r) => r.scale) });
  }
  private show(v: Verdict): void {
    this.strips(v); for (const a of this.humB) a.visible = false; const p = (this.page = new Page(this.ctx, 70)), lang = this.lang;
    for (const g of this.guests) {
      const y = g.body.y;
      if (v.passed) { for (const b of g.brows) void b.tween({ y: b.y + 5 }, 0.25, 'back'); void g.body.tween({ y: y - 5 }, 0.16).then(() => g.body.tween({ y }, 0.2)); }
      else { g.mouth.setImage(pic(this.ctx, 'wry')); g.shut = pic(this.ctx, 'wry'); void g.body.tween({ angle: -7 }, 0.3); g.brows.forEach((b, i) => void b.tween({ y: b.y + (i ? 5 : -1) }, 0.3)); }
    }
    if (this.bowl && v.passed) void this.bowl.tween({ y: 138 }, 0.35, 'back');
    this.ctx.audio.play(v.stars === 3 ? 'best' : v.passed ? 'good' : 'soso', { volume: 0.8 });
    const said = write(this.ctx, 0, 104, say(v.passed ? T.yes : T.no, lang), 32, v.passed ? '#8a2e24' : PAL.ink, 74, { font: 'title', room: 800 }); p.keep(said);
    for (let i = 0; i < 3; i++) { const a = p.image(-200 + i * 48, 46, pic(this.ctx, i < v.stars ? 'onion' : 'onion0'), i < v.stars ? 0.2 : 1); if (i < v.stars) this.ctx.time.after(0.25 + i * 0.16, () => { if (a.alive) void a.tween({ scaleX: 1.1, scaleY: 1.1 }, 0.28, 'back'); }); }
    p.image(6, 46, pic(this.ctx, 'coin')); p.text(24, 46, '+' + v.coins, 25, PAL.ink, { align: 'left' }); this.ctx.audio.play('coin', { volume: 0.5 });
    const off = v.rows.find((r) => r.got.filter((s) => s.loud).length !== r.want.filter((s) => s.loud).length), g = off ? off.got.filter((s) => s.loud).length - off.want.filter((s) => s.loud).length : 0;
    // What to change comes first: the number of hops, then the first piece that is off, then the fire.
    const at = v.rows.find((r) => r.ok.includes(false)), q = at ? at.ok.indexOf(false) : -1, same = at && at.want.length === at.got.length;
    const tip = g > 0 ? say(T.crowd, lang, g) : g < 0 ? say(T.few, lang, -g) : at && same ? say(at.got[q].len * at.scale > at.want[q].len ? T.fat : T.thin, lang, at.got[q].piece + 1) : !v.heatOk ? say(this.tempo() < this.tune.beat ? T.hot : T.slow, lang) : '';
    if (tip) p.text(0, 6, tip, 21, '#6a4636', { room: 820 }); else p.text(0, 6, '“' + say(GUESTS[this.tune.no - 1][2], lang).replace(/^[“「"]|[”」"]$/g, '') + '”', 21, '#6a4636', { room: 860 });
    if (!v.heatOk) this.chalkMark();
    const go = (fn: () => void) => () => { p.kill(); this.page = null; fn(); };
    if (v.passed) { p.button(-205, -42, 190, 46, say(T.again, lang), go(() => this.retry())); p.button(10, -42, 210, 50, say(T.next, lang), () => this.leave(true), 'main', 24); p.button(225, -42, 190, 46, say(T.street, lang), () => this.leave(false)); p.first(1); }
    else { p.button(-110, -42, 230, 50, say(T.again, lang), go(() => this.retry()), 'main', 24); p.button(130, -42, 200, 46, say(T.street, lang), () => this.leave(false)); }
    if (this.ctx.input.device !== 'touch') p.point();
  }
  private chalkMark(): void { if (this.chalk) return; const h = (this.tune.beat - SLOW) / (FAST - SLOW), a = 130 - h * 260, r = (a * Math.PI) / 180; this.chalk = this.ctx.world.spawn({ x: KNOB.x - Math.sin(r) * 48, y: KNOB.y + Math.cos(r) * 48, shape: { kind: 'circle', radius: 5, color: '#ffe9a8' }, layer: 22 }); }
  private retry(): void {
    this.quiet(); for (const a of this.humB) a.visible = true; for (const g of this.guests) { g.shut = pic(this.ctx, 'smile'); g.mouth.setImage(g.shut); void g.body.tween({ angle: 0 }, 0.2); const y = g.body.y + 9 * g.body.scaleY; g.brows.forEach((b) => void b.tween({ y }, 0.2)); }
    this.newRoots(); this.stage = 'cut'; this.panButton.disabled = false; this.knife.visible = this.shade.visible = true; this.ctx.platform.event('level_start', { level: this.tune.no, mode: this.mode }); this.hum();
  }

  // ───────── Short lessons, each once ─────────

  private hint(l: Line, seconds = 6): void {
    this.unhelp(); const t = write(this.ctx, PAN.x, -249, say(l, this.lang), 20, PAL.cream, 42, { room: 730 }), p = sk.panel({ x: PAN.x, y: -249, width: t.width * t.scaleX + 36, height: 36, style: 'dark', layer: 41 });
    this.help = [t, p]; const mine = this.help; this.ctx.time.after(seconds, () => { if (this.help === mine) this.unhelp(); });
  }
  private unhelp(): void { for (const a of this.help) a.kill(); this.help = []; }
  private lesson(): void {
    if (this.mode === 'free') return;
    const no = this.tune.no, d = this.ctx.input.device, seen = this.kept.seen, once = (id: string, l: Line, s = 9): boolean => { if (seen.includes(id)) return false; seen.push(id); const k = load(this.ctx); k.seen = seen; store(this.ctx, k); this.hint(l, s); return true; };
    if (no >= 10 && this.rows.some((r) => r.kinds.includes('t')) && once('tofu', T.hTofu, 14)) return;
    if (no >= 19 && this.rows.some((r) => r.base === 'c') && once('carrot', T.hCarrot, 14)) return;
    if (no >= 30 && this.rows.some((r) => r.kinds.includes('l')) && once('lotus', T.hLotus, 14)) return;
    if (this.rows.length > 1 && once('two', T.hTwo, 14)) return;
    if (!this.cuts) { if (once('cut', d === 'touch' ? T.hCutTouch : d === 'pad' ? T.hCutPad : T.hCutKeys, 30)) return; }
    else if (this.cuts === 1) once('long', T.hLong, 7); else if (this.cuts >= 2 && once('pan', T.hPan, 7)) return;
    else if (no >= 2 && this.cuts >= 2 && once('peel', T.hPeel, 9)) return; else if (no >= 3 && this.cuts >= 2) once('fire', T.hFire, 9);
  }

  // ───────── Every frame ─────────

  private dip = 0;
  update(dt: number): void {
    const { input } = this.ctx, cutting = (this.stage === 'cut' || this.stage === 'free') && !this.page;
    this.clock += dt;
    // A cue is let go in the frame nearest to its moment, not in the first one after it.
    while (this.cues.length && this.cues[0].t <= this.clock + dt * 0.5) this.cues.shift()!.fn();
    this.flicker(dt);
    if (this.frying) {
      const t = this.clock, s = this.frying.span;
      for (const f of this.fire) {
        const r = this.rows[f.row], lens = times(r.bits, r.base, r.size), sum = lens.reduce((a, b) => a + b, 0); let left = Math.max(0, Math.min(1, t / s)) * sum, i = 0;
        while (i < lens.length - 1 && left > lens[i]) left -= lens[i++];
        const b = r.bits[i], b0 = burnt(r.base, b.from / r.size), u = where(r.base, b0 + left / r.size) * r.size;
        f.a.x = b.actor.x + ((u - (b.from + b.to) / 2) * this.cell) * b.actor.scaleX; f.a.alpha = t < 0 ? Math.max(0, 1 + t * 2) * 0.7 : 0.7;
      }
      if (t > s + 0.25) this.finish();
    }
    this.page?.update(dt);
    if (!cutting) return;
    this.turn(dt);
    const p = input.pointer, onBoard = Math.abs(p.x) < 470 && p.y < BOARD.y + 108 && p.y > BOARD.y - 112;
    if (p.pressed && onBoard) {
      const hit = this.tagAt(p.x, p.y);
      if (hit) { this.swap(hit.r, hit.b); this.row = this.rows.indexOf(hit.r); return; }
      this.drag = true; this.keysUsed = false;
      if (this.rows.length > 1) this.row = Math.abs(p.y - this.rows[0].y) <= Math.abs(p.y - this.rows[1].y) ? 0 : 1;
    }
    const moved = Math.abs(p.x - this.seenX) > 0.5; this.seenX = p.x;
    if (this.drag || (moved && onBoard && input.device === 'keys' && !p.down)) {
      this.keysUsed = false; this.at = this.U(p.x);
      if (!this.drag && this.rows.length > 1) this.row = Math.abs(p.y - this.rows[0].y) <= Math.abs(p.y - this.rows[1].y) ? 0 : 1;
    }
    if (this.drag && !p.down) { this.drag = false; if (onBoard) this.cut(); }
    // Keys and gamepad.
    const v = input.stick('move');
    if (Math.abs(v.x) > 0.15) { this.keysUsed = true; this.speedy = Math.min(1, this.speedy + dt * 1.1); const pad = input.device === 'pad' ? Math.abs(v.x) ** 2 : 0.18 + this.speedy * 0.82; this.at += (Math.sign(v.x) * pad * dt * 520) / this.cell; } else this.speedy = 0;
    if (this.rows.length > 1 && Math.abs(v.y) > 0.6 && Math.abs(v.x) < 0.4) this.row = v.y > 0 ? 0 : 1;
    const r = this.rows[this.row], end = Math.max(...r.bits.map((b) => b.to));
    this.at = Math.max(0.1, Math.min(end, this.at));
    if (input.pressed('cut')) this.cut();
    if (input.pressed('shave')) { const b = r.bits.find((q) => this.at >= q.from && this.at <= q.to + 0.3); if (b) this.shave(b); }
    if (input.pressed('swap')) { const b = r.bits.find((q) => this.at >= q.from && this.at <= q.to + 0.01); if (b && r.kinds.length > 1) this.swap(r, b); }
    if (input.pressed('hum') && this.stage === 'cut') this.hum();
    if (input.pressed('pan')) { this.fry(); return; }
    // The knife: its shadow lies on the root and is what one aims by.
    const e = this.edge(), x = this.X(e ? e.to : this.at); this.dip = Math.max(0, this.dip - dt * 6);
    this.shade.x = x; this.shade.y = r.y; this.shade.scaleY = (r.half * 2 + 12) / 90; this.shade.alpha = e ? 0.25 : 0.6; this.shade.visible = this.knife.visible = Math.abs(x) < 470;
    this.knife.x = x; this.knife.angle = e ? -16 : 0; this.knife.scaleX = this.knife.scaleY = this.rows.length > 1 ? 0.72 : 0.92;
    this.knife.y = r.y - (this.rows.length > 1 ? 42 : 62) + (1 - Math.min(1, this.dip * 1.4)) * 4 - this.dip * 9; this.knife.alpha = this.drag || this.keysUsed || input.device !== 'touch' ? 1 : 0.55;
  }
  private tagAt(x: number, y: number): { r: Row; b: Bit } | null { for (const r of this.rows) if (r.kinds.length > 1) for (const b of r.bits) { const t = b.tag[0]; if (t && Math.abs(y - t.y) < 18 && Math.abs(x - t.x) < Math.max(20, t.width / 2 + 5)) return { r, b }; } return null; }
  private turn(dt: number): void {
    const { input } = this.ctx, p = input.pointer, near = Math.hypot(p.x - KNOB.x, p.y - KNOB.y) < 58; let d = 0;
    if (p.pressed && near) this.turning = 1; if (!p.down) this.turning = 0;
    if (this.turning) { const a = Math.atan2(p.x - KNOB.x, p.y - KNOB.y) * (180 / Math.PI); if (Math.hypot(p.x - KNOB.x, p.y - KNOB.y) > 12) { const h = Math.max(0, Math.min(1, (a + 130) / 260)); this.heat = Math.abs(h - this.heat) > 0.6 ? this.heat : h; } }
    if (input.down('hotter')) d = 1; if (input.down('cooler')) d = -1; d *= dt * 0.45;
    if (input.pressed('more')) d = 0.04; if (input.pressed('less')) d = -0.04;
    if (d) this.heat = Math.max(0, Math.min(1, this.heat + d));
  }
  /** The flame breathes in the pace of the fire; the shoe taps in the pace of the guest. */
  private flicker(dt: number): void {
    this.knob.angle = 130 - this.heat * 260;
    this.beat = (this.beat + dt / this.tempo()) % 1; const f = 0.5 + 0.5 * Math.cos(this.beat * Math.PI * 2); this.flame.scaleY = 0.72 + 0.3 * f; this.flame.scaleX = 0.8 + 0.08 * (1 - f); this.flame.y = KNOB.y + 22 + 6 * f;
    if (!this.shoe) return;
    const was = this.foot; this.foot = (this.foot + dt / this.tune.beat) % 1; const up = Math.sin(Math.min(1, this.foot / 0.9) * Math.PI) ** 2; this.shoe.angle = up * 17; this.shoe.y = KNOB.y - 34 + up * 4;
    if (this.foot < was && this.stage === 'cut' && !this.cues.length) this.ctx.audio.play('foot', { volume: 0.22 });
  }
  /** Stops all sound, for the pause sheet and on leaving. */
  end(): void { this.hush(); this.oil?.stop(0.1); this.oil = null; this.ctx.save.set('chop.heat', Math.round(this.heat * 100) / 100); }
  get busy(): boolean { return this.stage === 'fry'; }
  dispose(): void { this.end(); this.page?.kill(); this.page = null; this.sweep(); }
}
