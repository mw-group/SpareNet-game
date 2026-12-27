// The end of the journey, the part of it that is paper (docs/ENDING.md): the slip that is held for three seconds, the two answers, the slip of the
// pause while the pictures run, the receipt after them, and the thanks after that. The pictures themselves are in shots.ts.
//
//   const hold = new Hold(s, () => shots.hold());             // one for the whole game
//   hold.update(dt, spot, input.down('use'))                  // every frame; spot: 'release' | 'lastpin' | 'ahead' while he stands there and has read or heard what there is, else ''
//                                                             // → 'done' once it was held long enough, 'again' if he wants to read it once more
//   hold.k                                                    // 0 to 1: from the first moment on the rest of the screen goes away
//   const last = new Last(stand, 'given', people, save, home) // the journey is kept first, then the pictures, the receipt and the thanks; home: to the title
//   last.update(dt)                                           // every frame in place of the world; Screen.update goes on as always
//
// Not in the game yet: play.ts has to hold both (10).

import { INK, FAINT, L, PAPER, type Screen } from './kit';
import { Rows } from './menu';
import { Reel, type Stand } from './shots';
import { Leaf, Slip, Stroke, type Bit } from './slips';
import type { End } from './sound/shots';
import { Folk, type People } from './talk';
import type { Deeds } from './types';

// ───────── Held for three seconds ─────────
export type Spot3 = 'release' | 'lastpin' | 'ahead';
const LONG = 3, BACK = 0.5, TAP = 0.3, TRIES = 3;
/** The ink soaks into the slip from the left; let go, it dries again. Nobody is asked whether he is sure: these three seconds are the question. */
export class Hold {
  k = 0;
  private s: Screen; private sounds: () => { stop(): void }; private slip: Slip | null = null; private ink: Stroke | null = null; private under: Bit | null = null; private veil; private spot = ''; private said = '';
  private armed = false; private long = 0; private tries = 0; private told = 0; private heard: { stop(): void } | null = null; private over = false;
  constructor(s: Screen, sounds: () => { stop(): void }) { this.s = s; this.sounds = sounds; const { full } = s.ctx.screen; this.veil = s.box(0, 0, full.width * 1.5, full.height * 1.5, PAPER, L.hud - 2); this.veil.alpha = 0; }
  update(dt: number, spot: Spot3 | '', down: boolean): 'done' | 'again' | '' {
    if (spot !== this.spot) { this.spot = spot; this.armed = this.over = false; this.tries = this.told = this.long = 0; if (!spot) this.quiet(); }
    // The press that closed what he has read is not the one that counts.
    if (!down) this.armed = true; const holds = down && this.armed && !!spot && !this.over; let out: 'done' | 'again' | '' = '';
    if (holds) { if (!this.long) this.heard = this.sounds(); this.long += dt; this.k = Math.min(1, this.k + dt / LONG); if (this.k >= 1) { this.over = true; this.long = 0; this.heard = null; out = 'done'; } }
    else {
      if (this.long) { this.quiet(); const tap = this.long < TAP; this.long = 0; if (tap && this.tries >= TRIES) { this.tries = 0; out = 'again'; } else { this.tries++; this.told = 2; } }
      if (!this.over) this.k = Math.max(0, this.k - dt / BACK);
    }
    this.told -= dt; this.draw(); return out;
  }
  private quiet(): void { this.heard?.stop(); this.heard = null; }
  private draw(): void {
    this.veil.alpha = this.k * 0.42; const s = this.s, touch = s.touch, more = this.tries >= TRIES, said = this.spot && !this.over ? [this.spot, more, touch, s.ctx.input.device].join() : '';
    if (said !== this.said) {
      const was = this.slip, small = was && more && this.said.startsWith(this.spot + ','); this.said = said; this.slip = this.ink = null; this.under = null; if (small) was.clear(), was.go(0.01); else was?.go();
      if (said) {
        const size = touch ? 30 : 22, h = size * 2 + 8, first = s.press(s.say('holdOn')), q = new Slip(s, touch ? -26 : 0, touch ? Math.max(-304, s.edge.b + 40) : -318, 200, h, 0.4, L.hud, [0, -16, 1]);
        const a = q.word(0, 0, first, size, INK, { at: 1, head: true }), b = q.word(0, 0, s.say('hold-' + this.spot), size, INK, { at: 1, head: true }), aw = a.w, bw = b.w, c = more ? q.word(0, 0, s.say('holdRead'), size * 0.76, FAINT, { at: 1 }) : null, w0 = aw + bw + 92, w = Math.max(w0, c ? c.w + 44 : 0), x = (w - w0) / 2; q.drop(a, b, ...(c ? [c] : [])); q.w = w; if (more) q.h = h + size * 1.35;
        q.pic('slip', 0, 0, w, q.h); this.ink = new Stroke(q, 'grey', 12, 6, w - 24, h - 14, 0.5); this.under = q.pic('brush', 30 + x, h - 17, aw + 4, 9, 0); q.mid(32 + x, 0, aw, h - 5, first, size, INK, { head: true }); q.mid(60 + aw + x, 0, bw, h - 5, s.say('hold-' + this.spot), size, INK, { head: true });
        if (more) q.mid(20, h - 12, w - 40, size * 1.4, s.say('holdRead'), size * 0.76, FAINT); q.y += (q.h - h) / 2; this.slip = q; if (small) q.all(); else { q.come(0, 0.25); s.hear('ui-page', 0.8); }
      }
    }
    this.ink?.set(this.k); if (this.under && this.slip) { this.under.o = this.told > 0 && !this.long ? Math.min(1, this.told * 2) * 0.9 : 0; this.slip.lay(this.under); }
  }
  kill(): void { this.quiet(); this.slip?.go(); this.slip = null; this.veil.kill(); }
}

// ───────── The one question ─────────
/** Two slips of the same size, and none of them is marked: he has to reach for one first. Nothing leads back, and there is no hurry. */
export class Answers extends Leaf {
  private t = 0; private two: Slip[]; private done: (i: 0 | 1) => void; private asked: Slip; private rest: number[]; private chosen = false;
  constructor(s: Screen, ask: string, answers: [string, string], done: (i: 0 | 1) => void) {
    super(s, null, 0, ''); this.done = done; const touch = s.touch, size = touch ? 34 : 27, h = size * 2 + 26, y = s.edge.b + 26 + h / 2, gap = 34;
    // They lie left of the middle: who asks stands right of it, and his face stays free.
    const wide = Math.max(...answers.map((a) => this.width(a, size))) + 90, all = Math.max(wide * 2 + gap, this.width(ask, size) + 110), x = Math.max(s.edge.l + 26 + all / 2, s.edge.r * 0.08 - all / 2);
    this.asked = this.sized(ask, x, y + h + 26, size, -0.4);
    this.two = answers.map((a, i) => { const q = this.slip(x + (i ? 1 : -1) * (wide + gap) / 2, y, wide, h, 0, [0, -24, 0]); q.pic('slip', 0, 0, wide, h); q.mid(24, 0, wide - 48, h - 6, a, size, INK, { head: true }); this.place(q, 0, -8, wide, h + 16, () => this.choose(i as 0 | 1), { on: (on) => { if (!this.chosen) { q.y = this.rest[i] + (on ? 12 : 0); q.all(); } } }); return q; });
    this.rest = this.two.map((q) => q.y); this.at = -1; this.asked.come(); s.hear('ui-slip', 0.7); for (const q of this.two) q.come(1, 0.25);
  }
  private width(text: string, size: number): number { const q = new Slip(this.s, 0, 0, 10, 10), b = q.word(0, 0, text, size, INK, { at: 1, head: true }), w = b.w; q.clear(); return w; }
  private sized(text: string, x: number, y: number, size: number, turn: number): Slip { const w = this.width(text, size) + 110, h = size * 2 + 30, q = this.slip(x, y, w, h, turn, [0, -20, 0.8]); q.pic('slip', 0, 0, w, h); q.mid(30, 0, w - 60, h - 6, text, size, INK, { head: true }); return q; }
  private choose(i: 0 | 1): void {
    // A finger that still pressed the line before does not answer.
    if (this.chosen || this.t < 1.8) return; this.chosen = true; this.s.hear('ui-page', 0.8); this.two[1 - i].go(0.25); this.asked.go(0.25); void this.s.ctx.time.wait(0.5).then(() => { this.close(''); this.done(i); });
  }
  steer(dt: number): void { this.t += dt; const { input } = this.s.ctx, x = input.stick('move').x; if (this.chosen || this.t < 1) return; if (Math.abs(x) > 0.5) { const i = x > 0 ? 1 : 0; if (i !== this.at) this.mark(i); } if (input.pressed('use') && this.at >= 0) this.press(); }
}
/** Asked, answered, and what is said to it read. The answer is kept as a mark and is of no use anywhere. */
export async function asks(s: Screen, ends: Stand['ends'], d: Deeds, save: () => void): Promise<void> {
  const i = await new Promise<0 | 1>((then) => { new Answers(s, s.pick(ends.ask), [s.pick(ends.no), s.pick(ends.little)], then); }), mark = i ? 'said-little' : 'said-no', size = s.touch ? 34 : 27; if (!d.done.includes(mark)) { d.done.push(mark); save(); }
  const q = new Slip(s, 0, 0, 200, size * 2 + 30, -0.4, L.big, [0, -20, 0.8]), text = s.pick(ends[i ? 'littleThen' : 'noThen']), b = q.word(0, 0, text, size, INK, { at: 1, head: true }), w = b.w + 110; q.drop(b); q.w = w; q.y = s.edge.b + 24 + q.h / 2; q.pic('slip', 0, 0, w, q.h); q.mid(30, 0, w - 60, q.h - 6, text, size, INK, { head: true }); q.come(); s.hear('ui-slip', 0.6);
  // In the time of the slips, so that it waits with them.
  await new Promise<void>((then) => { s.run(3, (k) => { if (k >= 1) then(); }); }); q.go();
}

// ───────── The receipt ─────────
/** Who is one and the same, wherever he is met. */
const same = (who: string): string => who.replace(/-(field|street|foundry|beam)$/, '');
interface Line { who: string; gift: string; gone: boolean }
/** Everybody he has talked with, in the order he met them; the first thing each of them gave him, and whether that one is still there. */
export function met(people: People, d: Deeds): Line[] {
  const all = Object.entries(people.people), folk = new Folk(people), out: Line[] = [];
  for (const id of d.done) for (const [who, p] of all) {
    const t = p.talks.find((q) => q.id === id); if (!t) continue; let l = out.find((q) => q.who === same(who));
    if (!l) { const as = all.filter(([k]) => same(k) === same(who)); out.push((l = { who: same(who), gift: '', gone: as.every(([k]) => folk.parted(k, d)) })); } l.gift ||= t.gives ?? '';
  }
  return out;
}
/** Who signs, by what he has done. */
const SIGNS: Record<End, string> = { given: '', cut: 'bowls', stood: 'ahead' };
const EACH = 0.4, COMES = 0.7;
export class Receipt extends Leaf {
  private rows: { bits: Bit[]; o: number[]; k: number }[] = []; private t = -0.9; private p: Slip; private ready = false; private done: () => void; private foot: () => void;
  constructor(s: Screen, people: People, d: Deeds, end: End, done: () => void) {
    super(s, null, 0, ''); this.done = done; const back = this.slip(0, 0, 2800, 1700, 0, [0, 0, 0]); back.pic('blank', 0, 0, 2800, 1700);
    const touch = s.touch, names = met(people, d).slice(0, 12), two = names.length > (touch ? 6 : 8), per = two ? Math.ceil(names.length / 2) : names.length, rh = touch ? 46 : 40, size = touch ? 27 : 22, W = two ? 900 : 560, list = Math.max(4, per) * rh, min = Math.floor(d.time / 60);
    // It is as high as its lines, and what is signed lies at its lower edge.
    const facts = [min ? s.say('endTime', Math.floor(min / 60), min % 60) : '', s.say('endFalls', d.deaths), s.say('endWeight', d.weight)].filter(Boolean), fh = touch ? 36 : 31, top = 96, line = top + list + 12, sign = line + 16 + facts.length * fh + 10, H = sign + 104, p = this.p = this.slip(0, 0, W, H, -0.6, [0, -34, 1.2]); p.card(0, 0, W, H);
    p.word(W / 2, 24, s.say('receipt'), touch ? 40 : 36, INK, { at: 1, head: true });
    const row = (fn: () => void): void => { const n = p.bits.length; fn(); const bits = p.bits.slice(n); this.rows.push({ bits, o: bits.map((b) => b.o), k: 0 }); for (const b of bits) { b.o = 0; p.lay(b); } }, cw = two ? (W - 120) / 2 : W - 96;
    names.forEach((n, i) => row(() => { const x = 48 + (two && i >= per ? cw + 24 : 0), y = top + (i % per) * rh, b = p.fit(x, y, cw - 52, rh - 4, s.say('who-' + n.who), size, INK, { head: true, o: n.gone ? 0.45 : 1 }); b.y = y + rh / 2 - 2; p.lay(b); if (n.gift) p.thing(n.gift, x + cw - 40, y - 1, rh - 2, n.gone ? 0.6 : 1); }));
    row(() => { p.pic('line', 40, line, W - 80, 4, 0.5); facts.forEach((f, i) => p.fit(48, line + 18 + i * fh, W - 96, fh, f, size - 2, FAINT)); });
    row(() => {
      p.pic('seal', 48, sign + 4, 74, 74, 0.9, -7); const l = two ? W - 510 : 150, long = W - 80 - l, who = SIGNS[end], a = p.word(l, sign + 28, s.say('signed'), size - 5, FAINT); p.pic('line', l, sign + 66, long, 4, 0.6);
      if (who) { const b = p.mid(l + a.w + 14, sign + 16, long - a.w - 18, 48, s.say('who-' + who), size + 5, INK, { head: true }); b.turn = -1.6; p.lay(b); }
    });
    this.foot = () => { p.deed(W + 26, H + 26, s.say('keep'), false, () => this.press()); p.all(); }; this.place(p, W / 2 - 1400, H / 2 - 900, 2800, 1800, () => this.press()); this.come(); s.hear('ui-slip', 0.7);
  }
  /** Before all of it is there a press brings the rest at once. */
  press(): void { if (!this.ready) { this.t = 99; return; } this.s.hear('ui-coin', 0.8); this.done(); }
  steer(dt: number): void {
    super.steer(dt); if (this.ready) return; this.t += dt; this.rows.forEach((r, i) => { const k = Math.max(0, Math.min(1, (this.t - i * EACH) / COMES)); if (k === r.k) return; r.k = k; r.bits.forEach((b, j) => { b.o = r.o[j] * k * (2 - k); this.p.lay(b); }); });
    if (this.t >= (this.rows.length - 1) * EACH + COMES) { this.ready = true; this.foot(); }
  }
}

// ───────── Thanks ─────────
const NAME = 'word-en-title';
/** After the receipt: the name of the game and a word of thanks, nobody's name (the user's word, 12-27). It goes by itself, or with a press. */
export class Thanks extends Leaf {
  private t = 0; private done: (() => void) | null;
  /** `lettered`: the English name stands there as on the title screen, its picture is here. */
  constructor(s: Screen, done: () => void, lettered = false) {
    super(s, null, 0, ''); this.done = done; const back = this.slip(0, 0, 2800, 1700, 0, [0, 0, 0]); back.pic('blank', 0, 0, 2800, 1700); back.all();
    const k = s.touch ? 1.16 : 1, w = 620 * k, h = 300 * k, p = this.slip(0, 0, w, h, -0.6, [0, -24, 0.8]); p.card(0, 0, w, h);
    if (lettered) p.wide(NAME, w / 2, 66 * k, 500 * k); else p.word(w / 2, 84 * k, s.say('ours'), 46 * k, INK, { at: 1, head: true }); p.pic('line', 170 * k, 166 * k, w - 340 * k, 4, 0.5); p.word(w / 2, 192 * k, s.say('thanks'), 24 * k, FAINT, { at: 1, head: true });
    this.place(p, w / 2 - 1400, h / 2 - 900, 2800, 1800, () => this.press()); p.come(0.2, 0.7); s.hear('ui-slip', 0.6);
  }
  /** The press that put the receipt away is not one for this. */
  press(): void { if (this.t < 1.2 || !this.done) return; const f = this.done; this.done = null; f(); }
  steer(dt: number): void { super.steer(dt); this.t += dt; if (this.t > 8) this.press(); }
}

// ───────── All of it ─────────
export class Last {
  private q: Stand; private reel: Reel; private people: People; private end: End; private home: () => void; private seen: boolean; private paused = false; private sheet: Leaf | null = null; /** The small pictures on the receipt. */ private there = false; private lettered = false;
  /** The journey is kept with this ending in it before the first picture: whoever leaves in the middle stands at the last lamp again. */
  constructor(q: Stand, end: End, people: People, save: () => void, home: () => void) {
    void q.s.take('ui-things').then(() => { this.there = true; }); if (q.s.lang === 'en') void q.s.take(NAME).then(() => { this.lettered = true; }); const d = q.world.deeds, mark = 'ended-' + end; this.q = q; this.end = end; this.people = people; this.home = home; this.seen = d.done.includes(mark); if (!this.seen) d.done.push(mark); save(); this.reel = new Reel({ ...q, ask: q.ask ?? (async () => { while (this.paused) await q.ctx.time.wait(0.1); /* Never on top of the slip he has halted it with. */ await asks(q.s, q.ends, d, save); }) }, end, this.seen);
  }
  update(dt: number): void {
    if (this.sheet || this.paused) return; const { s, ctx } = this.q;
    if (s.pulled() || ctx.input.pressed('menu')) { this.pause(); return; }
    this.reel.update(dt); if (this.reel.done && this.there) this.sheet = new Receipt(s, this.people, this.q.world.deeds, this.end, () => { this.sheet = new Thanks(s, () => { s.shutAll(); s.give('ui-things'); this.home(); }, this.lettered); });
  }
  private pause(): void {
    this.paused = true; const s = this.q.s, on = (): void => { sheet.close(); this.paused = false; };
    const sheet: Rows = new Rows(s, [{ label: s.say('lookOn'), fn: on }, ...(this.seen ? [{ label: s.say('skip'), fn: () => { on(); this.reel.skip(); } }] : [])], on, { w: s.touch ? 420 : 360, veil: 0.2 });
  }
  stop(): void { this.reel.stop(); }
}
