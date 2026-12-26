// The sheets that lie on top while the world stands still: title, pause, the lamp with what it offers, laying weight down, controls, words on boards.
// They change the save through gear/ only and never touch a body; the world fits the hero afterwards. The bag and the weapons are in ledger.ts.

import * as gear from './gear/gear';
import { FAINT, INK, type Screen } from './kit';
import { Ledger } from './ledger';
import { Leaf, Slip, Yard, type Bit } from './slips';
import type { Deeds } from './types';
import type { World } from './world';

type Words = [string, string, string];
/** content/items.ts and content/places.ts. */
export interface Texts { items: Record<string, { name: Words; use?: Words; text: Words }>; places: Record<string, { name?: Words; text?: Words }> }
export const named = (s: Screen, t: Texts, item: string): string => (t.items[item] ? s.pick(t.items[item].name) : item);
export const placed = (s: Screen, t: Texts, id: string): string => { const p = t.places[id]; return p?.name ? s.pick(p.name) : ''; };
const GRADES = ['light', 'even', 'heavy', 'pressed'];
export const gradeOf = (d: Deeds): number => GRADES.indexOf(gear.tier(d).id);
const DARK = '#4a453e', PALE = '#7d766b';

export interface Doings { resume(): void; leave(): void; /** Whether the words of the foes are shown; `turn` changes it. */ cries(turn: boolean): boolean; /** Something was worn, bought, laid down. */ changed(sound?: string): void }
export interface Row { label: string; note?: string; /** Why it cannot be pressed now. */ dead?: string; fn?: () => void }

/** Lines one below the other on a sheet of paper, or straight on the picture. */
export class Rows extends Leaf {
  private rows: Row[] = []; private p: Slip; private foot: Slip; private mark1: Bit; private high: number; private top: number; private size: number; private opt: { w: number; bare?: boolean; footH?: number; foot?: (p: Slip, t: number, i: number) => void };
  constructor(s: Screen, rows: Row[], back: (() => void) | null, opt: { w: number; x?: number; y?: number; veil?: number; bare?: boolean; topH?: number; top?: (p: Slip) => void; footH?: number; foot?: (p: Slip, t: number, i: number) => void; high?: number; sound?: string }) {
    super(s, back, opt.veil ?? 0.38, opt.sound); this.opt = opt; const touch = s.touch; this.high = opt.high ?? (touch ? 76 : 58); this.size = touch ? 31 : 25; this.top = (opt.topH ?? 24) + 0;
    const h = this.top + rows.length * this.high + 26 + (opt.footH ?? 0), x = opt.x ?? 0, y = opt.y ?? 0, p = this.p = this.slip(x, y, opt.w, h, opt.bare ? 0 : -0.5);
    if (!opt.bare) p.card(0, 0, opt.w, h); this.mark1 = p.pic(opt.bare ? 'brush' : 'mark', 0, 0, 100, 20); opt.top?.(p); this.foot = this.slip(x, y, opt.w, h, opt.bare ? 0 : -0.5); if (back && !opt.bare) this.way(x + opt.w / 2 + (touch ? 62 : 44), y + h / 2 - (touch ? 60 : 44)); this.fill(rows); this.come();
  }
  private made: Bit[] = [];
  fill(rows: Row[]): void {
    const at = Math.min(this.at, rows.length - 1), p = this.p, w = this.opt.w, was = p.bits.length; this.loosen(); p.drop(...this.made); this.rows = rows; const from = p.bits.length; void was;
    rows.forEach((r, i) => {
      const t = this.top + i * this.high, c = r.dead ? PALE : INK, h = this.high;
      if (this.opt.bare) { const b = p.mid(0, t, w, h, r.label, this.size + 3, c); this.wide[i] = b.w; } else { p.mid(0, t, r.note ? w * 0.6 : w, h, r.label, this.size, c); if (r.note) p.mid(w * 0.58, t, w * 0.38, h, r.note, this.size - 5, FAINT); }
      this.place(p, 12, t, w - 24, h, () => { if (r.dead) { this.why = r.dead; this.below(); this.s.hear('ui-move'); } else r.fn?.(); }, { loose: true, on: (on) => { if (on) { this.why = ''; this.under(i); this.below(); } } });
    });
    this.made = p.bits.slice(from); this.mark(Math.max(0, at), true);
  }
  private wide: number[] = [];
  private under(i: number): void { const m = this.mark1, t = this.top + i * this.high, p = this.p, h = this.high; m.x = this.opt.w / 2; if (this.opt.bare) { m.y = t + h - 7; m.a.scaleX = (this.wide[i] + 24) / 100; m.a.scaleY = 0.62; } else { m.y = t + h / 2; m.a.scaleX = (this.opt.w - 34) / 100; m.a.scaleY = (h - 6) / 20; } p.lay(m); }
  private why = '';
  private below(): void { const p = this.foot, t = this.top + this.rows.length * this.high + 10; p.clear(); if (this.why) p.fit(this.opt.w / 2, t, this.opt.w - 60, (this.opt.footH ?? 0) + 6, this.why, this.s.touch ? 25 : 19, DARK, { at: 1 }); else this.opt.foot?.(p, t, this.at); }
}

const head = (s: Screen, text: string, w: number) => (p: Slip): void => { p.word(w / 2, 22, text, 32, INK, { at: 1, head: true }); p.pic('line', 40, 72, w - 80, 4, 0.5); };

export function title(s: Screen, has: boolean, go: (fresh: boolean) => void): void {
  const rows: Row[] = []; if (has) rows.push({ label: s.say('goOn'), fn: () => go(false) });
  rows.push({ label: s.say(has ? 'anew' : 'begin'), fn: () => { if (!has) go(true); else ask(s, s.say('sure'), () => go(true)); } }, { label: s.say('how'), fn: () => controls(s) });
  const e = s.edge, back = new Slip(s, 0, 0, 2800, 1700, 0, 10, [0, 0, 0]); back.pic('blank', 0, 0, 2800, 1700); const w = Math.max(1280, e.r - e.l + 80), f = back.own('far-hills', 1400 - w / 2, 850 + 360 - w * 0.125, w, w * 0.125, 1); f.o = 0.9; back.all();
  const sheet = new Rows(s, rows, null, { w: 420, y: s.touch ? -98 : -118, high: s.touch ? 70 : 58, veil: 0, bare: true, sound: '' }), t = s.ctx.world.spawn({ x: 0, y: 150, image: `word-${s.lang}-title`, layer: 40 }), k = Math.min(1, 900 / t.width) * 0.86; t.scaleX = t.scaleY = k; void sheet;
}
export function ask(s: Screen, text: string, yes: () => void): void {
  const w = 620, sheet: Rows = new Rows(s, [{ label: s.say('no'), fn: () => sheet.close() }, { label: s.say('yes'), fn: () => { sheet.close(''); yes(); } }], () => sheet.close(), { w, topH: 126, top: (p) => { const b = p.fit(w / 2, 34, w - 80, 80, text, s.touch ? 30 : 25, INK, { at: 1 }); b.y = 70; p.lay(b); }, veil: 0.45 });
}
export function controls(s: Screen): void {
  const touch = s.touch, w = touch ? 1040 : 1020, h = touch ? 640 : 470, sheet = new Leaf(s, () => sheet.close(), 0.45), p = sheet.slip(0, 0, w, h, -0.4); p.card(0, 0, w, h); head(s, s.say('how'), w)(p);
  const all = ['move', 'look', 'light', 'heavy', 'guard', 'roll', 'lock', 'drink', 'use', 'toss', 'lay', 'menu'].filter((k) => s.key(k)), n = Math.ceil(all.length / 2), rh = (h - 120) / n;
  all.forEach((k, i) => { const l = i < n ? 36 : w / 2 + 14, t = 96 + (i % n) * rh, cw = touch ? 190 : 178; p.pic('tab-dim', l, t + 5, cw, rh - 14); p.mid(l + 8, t + 3, cw - 16, rh - 16, k === 'menu' && touch ? 'Ⅱ' : s.key(k), touch ? 26 : 19); const b = p.fit(l + cw + 16, t, w / 2 - cw - 66, rh, s.say('h-' + k), touch ? 26 : 20); b.y = t + rh / 2 - 3; p.lay(b); });
  sheet.way(w / 2 + 20, h / 2 - 40); sheet.come();
}

export function pause(s: Screen, w: World, t: Texts, on: Doings): void {
  const back = (): void => { sheet.close(); on.resume(); }, W = s.touch ? 520 : 460;
  const rows = (): Row[] => [
    { label: s.say('resume'), fn: back }, { label: s.say('worn'), fn: () => { new Ledger(s, w, t, on, 'worn', () => undefined); } }, { label: s.say('bag'), fn: () => { new Ledger(s, w, t, on, 'cat-all', () => undefined); } },
    { label: s.say('put'), dead: !w.deeds.weight ? s.say('nothing') : w.hero.way !== 'ground' ? s.say('notHere') : undefined, fn: () => lay(s, w, (done) => { if (done) { sheet.close(''); on.changed('weight-left'); on.resume(); } }) },
    { label: s.say('how'), fn: () => controls(s) }, { label: s.say('cries'), note: s.say(on.cries(false) ? 'shown' : 'hidden'), fn: () => { on.cries(true); s.hear('ui-move'); sheet.fill(rows()); } }, { label: s.say('toTitle'), fn: () => { s.shutAll(); on.leave(); } },
  ];
  const sheet: Rows = new Rows(s, rows(), back, { w: W, high: s.touch ? 71 : 58, topH: 88, top: head(s, s.say('pause'), W), footH: s.touch ? 38 : 34, foot: (p, y) => { p.fit(W / 2, y, W - 50, 34, s.say('saved'), s.touch ? 23 : 18, FAINT, { at: 1 }); } }); void sheet.hold('ui-ledger'); void s.take('ui-things');
}

/** All or half of what one carries, and what the steelyard would show then. */
export function lay(s: Screen, w: World, end: (done: boolean) => void): void {
  const n = w.deeds.weight, close = (): void => { sheet.close(); end(false); }, put = (k: number) => () => { sheet.close(''); w.layDown(k); end(true); }, W = 560, lost = n ? gear.leave(w.deeds, n, [0, 0, 0]).lost : 0;
  const rows: Row[] = n ? [{ label: s.say('putAll', n), fn: put(1) }, { label: s.say('putHalf', Math.round(n / 2)), dead: n < 2 ? s.say('nothing') : undefined, fn: put(0.5) }, { label: s.say('back'), fn: close }] : [{ label: s.say('nothing'), fn: close }];
  const sheet: Rows = new Rows(s, rows, close, { w: W, topH: 88, top: head(s, s.say('put'), W), footH: lost ? 176 : 104, foot: (p, y, i) => {
    const left = i === 0 ? 0 : i === 1 ? n - Math.round(n / 2) : n, share = (v: number): number => (gear.wornWeight(w.deeds) + v) / gear.bears(w.deeds); new Yard(p, 40, y, 260, true).set(share(left), share(n));
    p.fit(320, y + 14, W - 350, 60, left === n ? s.say('carry', n) : s.say('after', n, left), s.touch ? 26 : 21); if (lost && i < 2) p.fit(W / 2, y + 92, W - 70, 72, s.say('loses', lost), s.touch ? 25 : 19, '#8a2f24', { at: 1 });
  } });
}

/** At the lamp: tags on a rope, and below them the slip on which weight becomes his own. */
export function rest(s: Screen, w: World, t: Texts, on: Doings): void { new Rest(s, w, t, on); }
const STATS = ['bone', 'breath', 'shoulder', 'arm', 'hand'], TAGS = ['level', 'mend', 'worn', 'bag', 'stand'];
class Rest extends Leaf {
  private w: World; private on: Doings; private p: Slip; private over: Slip; private foot: Slip; private tells: Bit[] = []; private next: (Bit | null)[] = []; private seal: Bit | null = null; private row = 0;
  constructor(s: Screen, w: World, t: Texts, on: Doings) {
    super(s, () => { this.close(); on.resume(); }, 0.12); this.w = w; this.on = on; const l = s.edge.l + 40, top = 360 - 14, rope = this.slip(l + 315, top - 14, 640, 24, 0, [0, 20, 0]); rope.pic('rope', 0, 0, 640, 25);
    TAGS.forEach((k, i) => {
      const p = this.slip(l + 60 + i * 124, top - 62, 112, 122, [-1, 1.4, -0.8, 1, -1.6][i], [0, 22, 3]); this.tags.push([p, p.pic('tag-dim', 0, 0, 112, 122), p.pic('tag', 0, 0, 112, 122)]); const word = s.say(k), size = s.lang === 'en' ? (s.touch ? 23 : 19) : s.touch ? 25 : 21, m = s.lang !== 'en' && word.length < 6 ? p.mid(6, 58, 100, 48, word, size) : p.fit(56, 58, 96, 58, word, size, INK, { at: 1 }); m.y = 82; p.lay(m);
      const act = [(): void => this.mark(TAGS.length + this.row), (): void => { new Ledger(s, w, t, on, 'smith', () => undefined); }, (): void => { new Ledger(s, w, t, on, 'worn', () => undefined); }, (): void => { new Ledger(s, w, t, on, 'cat-all', () => undefined); }, (): void => { this.close(); on.resume(); }][i];
      this.place(p, 0, 0, 112, 122, act, { on: (v) => { p.y = top - 62 - (v ? 7 : 0); p.all(); if (v) this.about(-1); } });
    });
    const x = l + 300, y = 360 - 152 - 276, sh = this.slip(x, y, 600, 552, -0.5); sh.card(0, 0, 600, 552); this.over = this.slip(x, y, 600, 552, -0.5); this.p = this.slip(x, y, 600, 552, -0.5); this.foot = this.slip(x, y, 600, 552, -0.5); this.way(x + 340, y + 222, () => { this.close(); on.resume(); });
    this.draw(); this.mark(TAGS.length, true); this.come(); void this.hold('ui-ledger'); void s.take('ui-things');
  }
  private tags: [Slip, Bit, Bit][] = [];
  /** The tag of what lies open is the light one. */
  mark(i: number, quiet = false): void { super.mark(i, quiet); this.tags.forEach(([p, a, b], n) => { a.off = n === this.at || (n === 0 && this.at >= TAGS.length); b.off = !a.off; p.lay(a); p.lay(b); }); }
  show(v: boolean): void { super.show(v); if (v) { this.draw(); this.mark(this.at, true); } }
  private draw(): void {
    const s = this.s, p = this.p, d = this.w.deeds, touch = s.touch, en = s.lang === 'en'; this.loosen(); p.clear(); this.tells = []; this.next = [];
    STATS.forEach((k, i) => {
      const t = 28 + i * 74, n = d.stats[k] ?? 0, x = en ? 196 : 104; p.word(38, t + 6, s.say(k), en ? 30 : 38, INK, { head: true });
      // Strokes in fives, as one counts sacks; when there are too many, a number.
      const step = n > 14 ? 0 : n > 9 ? 9 : 13; if (step) for (let q = 0; q <= n; q++) { const b = p.pic('tally', x + q * step + Math.floor(q / 5) * 7, t + 13, 9, 34, q === n ? 0.3 : 1, 0, 0.5); if (q === n) { this.next[i] = b; b.off = true; p.lay(b); } } else { p.number(x, t + 11, n, 30); this.next[i] = null; }
      const b = p.fit(564, t, en ? 250 : 270, 62, s.say(k + 'T'), touch ? 25 : 20, FAINT, { at: 2 }); b.y = t + 31; p.lay(b); this.tells[i] = b;
      this.place(p, 14, t - 6, 572, 74, () => this.sink(i), { loose: true, slow: true, on: (v) => { const m = this.next[i]; if (m) { m.off = !v; p.lay(m); } if (v) { this.row = i; this.about(i); } } });
    });
    p.pic('line', 36, 408, 528, 4, 0.5);
  }
  /** What a point more would be, where the game can say it in a number. */
  private gain(i: number): string {
    const s = this.s, d = this.w.deeds, k = STATS[i], more: Deeds = { ...d, stats: { ...d.stats, [k]: (d.stats[k] ?? 0) + 1 } }, a = gear.build(d), b = gear.build(more), of = (q: typeof a, e: Deeds): number => (k === 'bone' ? q.hp : k === 'breath' ? q.stamina : k === 'shoulder' ? gear.bears(e) : q.moves.light1?.damage ?? 0), u = Math.round(of(a, d)), v = Math.round(of(b, more));
    return i < 3 && u !== v ? `${s.say(k + 'T')}${s.lang === 'en' ? '\n' : '  '}${u} → ${v}` : s.say(k + 'T');
  }
  private about(i: number): void {
    const s = this.s, p = this.foot, o = this.over, d = this.w.deeds, touch = s.touch; p.clear(); o.clear(); this.seal = null; this.tells.forEach((b, n) => { b.off = n === i; this.p.lay(b); });
    const price = gear.levelPrice(d), can = d.weight >= price, share = (n: number): number => (gear.wornWeight(d) + n) / gear.bears(d), y = new Yard(p, 34, 484, 226, true);
    if (i < 0) { y.set(share(d.weight)); p.fit(40, 424, 330, 48, s.say('carry', d.weight), touch ? 27 : 22); return; }
    o.pic('mark', 14, 28 + i * 74 - 5, 572, 72); const b = p.fit(564, 28 + i * 74, s.lang === 'en' ? 250 : 270, 62, this.gain(i), touch ? 25 : 20, INK, { at: 2 }); b.y = 28 + i * 74 + 31; p.lay(b);
    y.set(share(can ? d.weight - price : d.weight), share(d.weight));
    // What it takes, and where that goes.
    if (can) { p.fit(40, 415, 390, 34, s.say('after', d.weight, d.weight - price), touch ? 27 : 22); p.fit(40, 446, 390, 34, s.say('into', price, s.say(STATS[i]).toLowerCase()), touch ? 23 : 18, DARK); }
    else p.fit(40, 424, 390, 60, s.say('price', price, d.weight), touch ? 27 : 22, DARK);
    this.seal = p.pic('seal', 452, 426, 112, 112, can ? 0.32 : 0.12, 7); p.fit(442, touch ? 494 : 492, 168, 44, touch ? s.say('sealIt') : `${s.key('use')}　${s.say('sealIt')}`, touch ? 28 : 21, can ? INK : PALE, { at: 2 }); if (can) p.zone(276, 416, 300, 130, () => this.sink(i));
  }
  private sink(i: number): void {
    const s = this.s, was = this.w.deeds, d = gear.raise(was, STATS[i]); if (!d) { s.hear('ui-move'); return; }
    this.w.deeds = d; this.w.changed(); this.on.changed(''); s.hear('ui-seal'); s.run(0.01, () => s.hear('grow'), 0.4);
    // The lead leaves the steelyard and goes to where the new stroke stands.
    const n = was.stats[STATS[i]] ?? 0, step = n > 9 ? 9 : 13, to = { x: (s.lang === 'en' ? 196 : 104) + n * step + Math.floor(n / 5) * 7 + 4, y: 28 + i * 74 + 30 }, from = { x: 34 + 226 * (0.22 + 0.72 * Math.min(1.06, (gear.wornWeight(was) + was.weight) / gear.bears(was))), y: 522 };
    this.draw(); this.mark(TAGS.length + i, true); const p = this.foot, bit = p.pic('stone', 0, 0, 26, 26, 1, 0, 1), seal = p.pic('seal', 452, 426, 112, 112, 0.95, 7, 1);
    s.run(0.42, (k) => { if (!p.bits.includes(bit)) return; const e = k * k * (3 - 2 * k); bit.x = from.x + (to.x - from.x) * e; bit.y = from.y + (to.y - from.y) * e - Math.sin(e * 3.14) * 40; bit.o = Math.min(1, (1 - k) * 4); p.lay(bit); });
    s.run(0.12, (k) => { if (!p.bits.includes(seal)) return; seal.a.scaleX = seal.a.scaleY = 1.22 - 0.22 * k; seal.o = 0.3 + 0.65 * k; p.lay(seal); }); s.run(0.6, (k) => { if (!p.bits.includes(seal)) return; seal.o = 0.95 * (1 - k); p.lay(seal); }, 1.1);
  }
}

/** Words on a board, or what one sees; more lines stand smaller below. Any press takes it away. `hand`: a picture of the words, written by hand, instead of the text. */
export function reading(s: Screen, text: string, done: () => void, lines: string[] = [], hand = ''): void {
  const large = !!hand;
  const back = (): void => { sheet.close(); done(); }, touch = s.touch, w = large ? 900 : 860, sheet = new Leaf(s, back, large ? 0.5 : 0.3), z = large ? 44 : touch ? 32 : 27, p = sheet.slip(0, large ? 0 : -150, w, 100, -0.5), b = hand ? p.wide(hand, w / 2, 24, w + 80) : p.word(w / 2, 48, text, z, INK, { at: 1, w: w - 130 });
  let y = b.y + b.h / 2 + (lines.length ? (hand ? 6 : 34) : 0); for (const l of lines) { const q = p.word(w / 2, y, l, touch ? 29 : 25, DARK, { at: 1 }); y += q.h + 10; }
  p.h = y + 56; const c = p.card(0, 0, w, p.h); c.a.layer = p.layer - 0.5; const bw = touch ? 176 : 156, bh = touch ? 66 : 50; p.pic('tab', w - bw + 26, p.h - bh + 20, bw, bh, 1, 1.5, 0.2); const m = p.mid(w - bw + 34, p.h - bh + 20, bw - 16, bh - 5, touch ? s.say('next') : `${s.key('use')}　${s.say('next')}`, touch ? 27 : 19); m.turn = 1.5; p.all();
  if (hand) void sheet.hold(hand); sheet.place(p, w / 2 - 1400, p.h / 2 - 900, 2800, 1800, back); sheet.come();
}
