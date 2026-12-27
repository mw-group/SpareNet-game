// The sheets that lie on top while the world stands still: title, pause, the lamp with what it offers, laying weight down, controls, words on boards.
// They change the save through gear/ only and never touch a body; the world fits the hero afterwards. The bag and the weapons are in ledger.ts.

import * as gear from './gear/gear';
import { FAINT, INK, type Screen } from './kit';
import { Ledger } from './ledger';
import { unkept } from './keep';
import { large, Leaf, Slip, Yard, type Bit } from './slips';
import type { Deeds } from './types';
import type { World } from './world';

type Words = [string, string, string];
/** content/items.ts and content/places.ts. */
export interface Texts { items: Record<string, { name: Words; use?: Words; text: Words }>; places: Record<string, { name?: Words; text?: Words }> }
export const named = (s: Screen, t: Texts, item: string): string => (t.items[item] ? s.pick(t.items[item].name) : item);
/** What kind of weapon it is, in a word; '' for everything else. */
export const sorted = (s: Screen, item: string): string => { const q = gear.tables().weapons[item]?.sort; return q ? s.say('sort-' + q) : ''; };
export const placed = (s: Screen, t: Texts, id: string): string => { const p = t.places[id]; return p?.name ? s.pick(p.name) : ''; };
const GRADES = ['light', 'even', 'heavy', 'pressed'];
export const gradeOf = (d: Deeds): number => GRADES.indexOf(gear.tier(d).id);
const DARK = '#4a453e', PALE = '#7d766b';

export interface Doings { resume(): void; leave(): void; /** Whether the words of the foes are shown; `turn` changes it. */ cries(turn: boolean): boolean; /** Something was worn, bought, laid down. */ changed(sound?: string): void; /** To another lamp that burns; all sheets are gone by then. */ travel?(rest: string): void }
export interface Row { label: string; note?: string; /** Why it cannot be pressed now. */ dead?: string; fn?: () => void }

/** Lines one below the other on a sheet of paper, or straight on the picture. */
export class Rows extends Leaf {
  private rows: Row[] = []; private p: Slip; private foot: Slip; private mark1: Bit; private high: number; private top: number; private size: number; private opt: { w: number; bare?: boolean; footH?: number; foot?: (p: Slip, t: number, i: number) => void };
  constructor(s: Screen, rows: Row[], back: (() => void) | null, opt: { w: number; x?: number; y?: number; veil?: number; bare?: boolean; topH?: number; top?: (p: Slip) => void; footH?: number; foot?: (p: Slip, t: number, i: number) => void; high?: number; sound?: string }) {
    super(s, back, opt.veil ?? 0.38, opt.sound); this.opt = opt; const touch = s.touch; this.high = Math.max(opt.high ?? (touch ? 76 : 58), s.finger); this.size = touch ? 31 : 25; this.top = (opt.topH ?? 24) + 0;
    const h = this.top + rows.length * this.high + 26 + (opt.footH ?? 0), x = opt.x ?? 0, { t, b } = s.edge, y = opt.y ?? (h > t - b - 20 ? (t + b) / 2 : 0), p = this.p = this.slip(x, y, opt.w, h, opt.bare ? 0 : -0.5);
    if (!opt.bare) p.card(0, 0, opt.w, h); this.mark1 = p.pic(opt.bare ? 'brush' : 'mark', 0, 0, 100, 20); opt.top?.(p); this.foot = this.slip(x, y, opt.w, h, opt.bare ? 0 : -0.5); if (back && !opt.bare) this.wayOf(p); this.fill(rows); this.come();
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

const head = (s: Screen, text: string, w: number, up = 0) => (p: Slip): void => { p.word(w / 2, 22 - up / 2, text, 32, INK, { at: 1, head: true }); p.pic('line', 40, 72 - up, w - 80, 4, 0.5); };

export function title(s: Screen, has: boolean, go: (fresh: boolean) => void): void {
  const rows: Row[] = []; if (has) rows.push({ label: s.say('goOn'), fn: () => go(false) });
  rows.push({ label: s.say(has ? 'anew' : 'begin'), fn: () => { if (!has) go(true); else ask(s, s.say('sure'), () => go(true)); } }, { label: s.say('how'), fn: () => controls(s) });
  const e = s.edge, back = new Slip(s, 0, 0, 2800, 1700, 0, 10, [0, 0, 0]); back.pic('blank', 0, 0, 2800, 1700); const w = Math.max(1280, e.r - e.l + 80), f = back.own('far-hills', 1400 - w / 2, 850 + 360 - w * 0.125, w, w * 0.125, 1); f.o = 0.9; back.all();
  const sheet = new Rows(s, rows, null, { w: 420, y: s.touch ? -98 : -118, high: s.touch ? 70 : 58, veil: 0, bare: true, sound: '' }), t = s.ctx.world.spawn({ x: 0, y: 150, image: `word-${s.lang}-title`, layer: 40 }), k = Math.min(1, (s.lang === 'en' ? 1000 : 900) / t.width) * 0.86; t.scaleX = t.scaleY = k; void sheet;
}
export function ask(s: Screen, text: string, yes: () => void): void {
  const w = 620, sheet: Rows = new Rows(s, [{ label: s.say('no'), fn: () => sheet.close() }, { label: s.say('yes'), fn: () => { sheet.close(''); yes(); } }], () => sheet.close(), { w, topH: 126, top: (p) => { const b = p.fit(w / 2, 34, w - 80, 80, text, s.touch ? 30 : 25, INK, { at: 1 }); b.y = 70; p.lay(b); }, veil: 0.45 });
}
export function controls(s: Screen): void {
  const touch = s.touch, w = touch ? 1040 : 1020, foot = touch ? 92 : 84, h = (touch ? 600 : 470) + foot, sheet = new Leaf(s, () => sheet.close(), 0.45), p = sheet.slip(0, 0, w, h, -0.4); p.card(0, 0, w, h); head(s, s.say('how'), w)(p);
  const all = ['move', 'look', 'light', 'heavy', 'guard', 'roll', 'lock', 'drink', 'use', 'toss', 'lay', 'menu'].filter((k) => s.key(k)), n = Math.ceil(all.length / 2), rh = (h - foot - 120) / n;
  all.forEach((k, i) => { const l = i < n ? 36 : w / 2 + 14, t = 96 + (i % n) * rh, cw = touch ? 190 : 178; p.pic('tab-dim', l, t + 5, cw, rh - 14); p.mid(l + 14, t + 3, cw - 28, rh - 16, s.key(k), touch ? 26 : 19); const b = p.fit(l + cw + 16, t, w / 2 - cw - 66, rh, s.say('h-' + k), touch ? 26 : 20); b.y = t + rh / 2 - 3; p.lay(b); });
  // Turning a blow aside is the one thing a key alone does not tell.
  p.pic('line', 36, h - foot - 14, w - 72, 4, 0.5); p.fit(40, h - foot, w - 80, foot - 18, s.say('h-parry', s.key('guard')), touch ? 25 : 20, DARK);
  sheet.wayOf(p); sheet.come();
}

export function pause(s: Screen, w: World, t: Texts, on: Doings): void {
  const back = (): void => { sheet.close(); on.resume(); }, W = s.touch ? 520 : 460;
  const rows = (): Row[] => [
    { label: s.say('resume'), fn: back }, { label: s.say('worn'), fn: () => { new Ledger(s, w, t, on, 'worn', () => undefined); } }, { label: s.say('bag'), fn: () => { new Ledger(s, w, t, on, 'cat-all', () => undefined); } },
    { label: s.say('put'), dead: !w.deeds.weight ? s.say('nothing') : w.hero.way !== 'ground' ? s.say('notHere') : undefined, fn: () => lay(s, w, (done) => { if (done) { sheet.close(''); on.changed('weight-left'); on.resume(); } }) },
    { label: s.say('how'), fn: () => controls(s) }, { label: s.say('cries'), note: s.say(on.cries(false) ? 'shown' : 'hidden'), fn: () => { on.cries(true); s.hear('ui-move'); sheet.fill(rows()); } }, { label: s.say('toTitle'), fn: () => { s.shutAll(); on.leave(); } },
  ];
  const sheet: Rows = new Rows(s, rows(), back, { w: W, high: s.touch ? 71 : 58, topH: s.finger > 71 ? 70 : 88, top: head(s, s.say('pause'), W, s.finger > 71 ? 14 : 0), footH: s.finger > 71 ? 18 : s.touch ? 38 : 34, foot: (p, y) => { p.fit(W / 2, y - (s.finger > 71 ? 8 : 0), W - 50, 34, s.say(unkept() ? 'notSaved' : 'saved'), s.touch ? 23 : 18, FAINT, { at: 1 }); } }); void sheet.hold('ui-ledger'); void s.take('ui-things');
}

/** All or half of what one carries, and what the steelyard would show then. */
export function lay(s: Screen, w: World, end: (done: boolean) => void): void {
  const n = w.deeds.weight, close = (): void => { sheet.close(); end(false); }, put = (k: number) => () => { sheet.close(''); w.layDown(k); end(true); }, W = 560, lost = n ? gear.leave(w.deeds, n, [0, 0, 0]).lost : 0;
  const rows: Row[] = n ? [{ label: s.say('putAll', n), fn: put(1) }, { label: s.say('putHalf', Math.round(n / 2)), dead: n < 2 ? s.say('nothing') : undefined, fn: put(0.5) }, { label: s.say('back'), fn: close }] : [{ label: s.say('nothing'), fn: close }];
  const sheet: Rows = new Rows(s, rows, close, { w: W, topH: 88, top: head(s, s.say('put'), W), footH: lost ? 176 : 104, foot: (p, y, i) => {
    const left = i === 0 ? 0 : i === 1 ? n - Math.round(n / 2) : n, share = (v: number): number => (gear.wornWeight(w.deeds) + v) / gear.bears(w.deeds); new Yard(p, 40, y, 260, true).set(share(left), share(n));
    p.fit(320, y + 14, W - 350, 36, left === n ? s.say('carry', n) : s.say('after', n, left), s.touch ? 26 : 21); if (lost && i < 2) p.fit(W / 2, y + 92, W - 70, 72, s.say('loses', lost), s.touch ? 25 : 19, '#8a2f24', { at: 1 });
  } });
}

/** At the lamp: tags on a rope, and below them the slip on which weight becomes his own. */
export function rest(s: Screen, w: World, t: Texts, on: Doings): void { new Rest(s, w, t, on); }
const STATS = ['bone', 'breath', 'shoulder', 'arm', 'hand'];
class Rest extends Leaf {
  private names: string[]; private w: World; private on: Doings; private p: Slip; private over: Slip; private foot: Slip; private tells: Bit[] = []; private next: (Bit | null)[] = []; private seal: Bit | null = null; private row = 0;
  /** Where the five lines begin, how high one is, and how much lower what stands below them lies for it. */
  private t0: number; private rh: number; private d: number;
  constructor(s: Screen, w: World, t: Texts, on: Doings) {
    super(s, () => { this.close(); on.resume(); }, 0.12); this.w = w; this.on = on; const TAGS = this.names = ['level', 'mend', 'worn', 'bag', ...(on.travel && w.lamps().length > 1 ? ['go'] : []), 'stand'], many = TAGS.length > 5, pitch = s.touch ? 128 : many ? 105 : 124, tw = s.touch ? 124 : many ? 101 : 112, th = s.finger > 74 ? 100 : 122; this.t0 = s.finger > 74 ? 20 : 28; this.rh = Math.max(74, s.finger); this.d = this.t0 + 5 * this.rh - 398; const l = s.edge.l + 40, top = 360 - 14, long = s.touch ? TAGS.length * pitch + 8 : 640, rope = this.slip(l - 5 + long / 2, top - 14, long, 24, 0, [0, 20, 0]); rope.pic('rope', 0, 0, long, 25);
    TAGS.forEach((k, i) => {
      const p = this.slip(l + (s.touch ? 62 : many ? 50 : 60) + i * pitch, top - 1 - th / 2, tw, th, [-1, 1.4, -0.8, 1, -1.6, 0.9][i], [0, 22, 3]); this.tags.push([p, p.pic('tag-dim', 0, 0, tw, th), p.pic('tag', 0, 0, tw, th)]); const word = s.say(k), size = s.lang === 'en' ? (s.touch ? 23 : 19) : s.touch ? 25 : 21, m = s.lang !== 'en' && word.length < 6 ? p.mid(6, 58, tw - 12, 48, word, size) : p.fit(tw / 2, 58, s.lang === 'en' ? tw - 14 : 88, 58, word, size, INK, { at: 1 }); m.y = th - 40; p.lay(m);
      const act = ({ level: () => this.mark(TAGS.length + this.row), mend: () => { new Ledger(s, w, t, on, 'smith', () => undefined); }, worn: () => { new Ledger(s, w, t, on, 'worn', () => undefined); }, bag: () => { new Ledger(s, w, t, on, 'cat-all', () => undefined); }, go: () => lamps(s, w, t, (id) => { this.close(''); on.travel?.(id); }), stand: () => { this.close(); on.resume(); } } as Record<string, () => void>)[k]!;
      this.place(p, 0, 0, tw, th, act, { on: (v) => { p.y = top - 1 - th / 2 - (v ? 7 : 0); p.all(); if (v) this.about(-1); } });
    });
    const h = (s.finger > 74 ? 538 : 552) + this.d, x = l + 300, y = 360 - 30 - th - h / 2, sh = this.slip(x, y, 600, h, -0.5); sh.card(0, 0, 600, h); this.over = this.slip(x, y, 600, h, -0.5); this.p = this.slip(x, y, 600, h, -0.5); this.foot = this.slip(x, y, 600, h, -0.5); this.wayOf(sh);
    this.draw(); this.mark(TAGS.length, true); this.come(); void this.hold('ui-ledger'); void s.take('ui-things');
  }
  private tags: [Slip, Bit, Bit][] = [];
  /** The five lines belong to the first tag. */
  protected turnTo(by: number): void { const n = this.names.length, i = this.at < n ? this.at : 0, to = (i + by + n) % n; this.mark(to || n + this.row); }
  /** The tag of what lies open is the light one. */
  mark(i: number, quiet = false): void { super.mark(i, quiet); this.tags.forEach(([p, a, b], n) => { a.off = n === this.at || (n === 0 && this.at >= this.names.length); b.off = !a.off; p.lay(a); p.lay(b); }); }
  show(v: boolean): void { super.show(v); if (v) { this.draw(); this.mark(this.at, true); } }
  private draw(): void {
    const s = this.s, p = this.p, d = this.w.deeds, touch = s.touch, en = s.lang === 'en'; this.loosen(); p.clear(); this.tells = []; this.next = [];
    STATS.forEach((k, i) => {
      const t = this.t0 + i * this.rh + (this.rh - 74) / 2, n = d.stats[k] ?? 0, x = en ? 196 : 104; p.word(38, t + 6, s.say(k), en ? 30 : 38, INK, { head: true });
      // Strokes in fives, as one counts sacks; when there are too many, a number.
      const step = n > 14 ? 0 : n > 9 ? 9 : 13; if (step) for (let q = 0; q <= n; q++) { const b = p.pic('tally', x + q * step + Math.floor(q / 5) * 7, t + 13, 9, 34, q === n ? 0.3 : 1, 0, 0.5); if (q === n) { this.next[i] = b; b.off = true; p.lay(b); } } else { p.number(x, t + 11, n, 30); this.next[i] = null; }
      const b = p.fit(564, t, this.room(i), 62, s.say(k + 'T'), touch ? 25 : 20, FAINT, { at: 2 }); b.y = t + 31; p.lay(b); this.tells[i] = b;
      this.place(p, 14, t - 6 - (this.rh - 74) / 2, 572, this.rh, () => this.sink(i), { loose: true, slow: true, on: (v) => { const m = this.next[i]; if (m) { m.off = !v; p.lay(m); } if (v) { this.row = i; this.about(i); } } });
    });
    p.pic('line', 36, 408 + this.d, 528, 4, 0.5);
  }
  /** How wide the words at the end of a line may be: they begin behind the strokes. */
  private room(i: number): number { const n = this.w.deeds.stats[STATS[i]] ?? 0, en = this.s.lang === 'en', step = n > 9 ? 9 : 13; return n > 14 ? 250 : Math.min(en ? 250 : 270, 564 - (en ? 196 : 104) - n * step - Math.floor(n / 5) * 7 - 22); }
  /** What a point more would be, where the game can say it in a number. */
  private gain(i: number): string {
    const s = this.s, d = this.w.deeds, k = STATS[i], more: Deeds = { ...d, stats: { ...d.stats, [k]: (d.stats[k] ?? 0) + 1 } }, a = gear.build(d), b = gear.build(more), of = (q: typeof a, e: Deeds): number => (k === 'bone' ? q.hp : k === 'breath' ? q.stamina : k === 'shoulder' ? gear.bears(e) : q.moves.light1?.damage ?? 0), u = Math.round(of(a, d)), v = Math.round(of(b, more));
    return i < 3 && u !== v ? `${s.say(k + 'T')}${s.lang === 'en' ? '\n' : '  '}${u} → ${v}` : s.say(k + 'T');
  }
  private about(i: number): void {
    const s = this.s, p = this.foot, o = this.over, d = this.w.deeds, touch = s.touch, D = this.d, at = this.t0 + i * this.rh + (this.rh - 74) / 2; p.clear(); o.clear(); this.seal = null; this.tells.forEach((b, n) => { b.off = n === i; this.p.lay(b); });
    const price = gear.levelPrice(d), can = d.weight >= price, share = (n: number): number => (gear.wornWeight(d) + n) / gear.bears(d), y = new Yard(p, 34, (s.finger > 74 ? 474 : 484) + D, 226, true);
    if (i < 0) { y.set(share(d.weight)); p.fit(40, 424 + D, 330, 48, s.say('carry', d.weight), touch ? 27 : 22); return; }
    o.pic('mark', 14, at - 5 - (this.rh - 74) / 2, 572, this.rh - 2); const b = p.fit(564, at, this.room(i), 62, this.gain(i), touch ? 25 : 20, INK, { at: 2 }); b.y = at + 31; p.lay(b);
    y.set(share(can ? d.weight - price : d.weight), share(d.weight));
    // What it takes, and where that goes.
    if (can) { p.fit(40, 415 + D, 390, 34, s.say('after', d.weight, d.weight - price), touch ? 27 : 22); p.fit(40, 446 + D, 390, 34, s.say('into', price, s.say(STATS[i]).toLowerCase()), touch ? 23 : 18, DARK); }
    else p.fit(40, 424 + D, 390, 60, s.say('price', price, d.weight), touch ? 27 : 22, DARK);
    this.seal = p.pic('seal', 452, 426 + D, 112, 112, can ? 0.32 : 0.12, 7); p.fit(442, (touch ? (s.finger > 74 ? 478 : 494) : 492) + D, 168, 44, s.press(s.say('sealIt')), touch ? 28 : 21, can ? INK : PALE, { at: 2 }); if (can) p.zone(276, 416 + D, 300, 130, () => this.sink(i));
  }
  private sink(i: number): void {
    const s = this.s, was = this.w.deeds, d = gear.raise(was, STATS[i]); if (!d) { s.hear('ui-move'); return; }
    this.w.deeds = d; this.w.changed(); this.on.changed(''); s.hear('ui-seal'); s.run(0.01, () => s.hear('grow'), 0.4);
    // The lead leaves the steelyard and goes to where the new stroke stands.
    const n = was.stats[STATS[i]] ?? 0, step = n > 9 ? 9 : 13, to = { x: (s.lang === 'en' ? 196 : 104) + n * step + Math.floor(n / 5) * 7 + 4, y: this.t0 + i * this.rh + (this.rh - 74) / 2 + 30 }, from = { x: 34 + 226 * (0.22 + 0.72 * Math.min(1.06, (gear.wornWeight(was) + was.weight) / gear.bears(was))), y: 522 + this.d };
    this.draw(); this.mark(this.names.length + i, true); const p = this.foot, bit = p.pic('stone', 0, 0, 26, 26, 1, 0, 1), seal = p.pic('seal', 452, 426 + this.d, 112, 112, 0.95, 7, 1);
    s.run(0.42, (k) => { if (!p.bits.includes(bit)) return; const e = k * k * (3 - 2 * k); bit.x = from.x + (to.x - from.x) * e; bit.y = from.y + (to.y - from.y) * e - Math.sin(e * 3.14) * 40; bit.o = Math.min(1, (1 - k) * 4); p.lay(bit); });
    s.run(0.12, (k) => { if (!p.bits.includes(seal)) return; seal.a.scaleX = seal.a.scaleY = 1.22 - 0.22 * k; seal.o = 0.3 + 0.65 * k; p.lay(seal); }); s.run(0.6, (k) => { if (!p.bits.includes(seal)) return; seal.o = 0.95 * (1 - k); p.lay(seal); }, 1.1);
  }
}

/** The name of a lamp: its sign stands in content/places.ts under what follows the area, save for the two oldest. */
const SIGN: Record<string, string> = { 'gate-lamp': 'rest-pit', 'gate-lamp2': 'rest-hall' };
const lampName = (s: Screen, t: Texts, id: string): string => placed(s, t, SIGN[id] ?? 'rest-' + id.slice(id.indexOf('-') + 1)) || s.say('lamp');
/** Along the cord to another lamp: the lands on the left, their lamps on the right. Only what burns is here, and nothing says that there is more. */
export function lamps(s: Screen, w: World, t: Texts, go: (id: string) => void): void { new Lamps(s, w, t, go); }
class Lamps extends Leaf {
  private right: Slip; private foot: Slip; private lands: string[]; private tabs: { on: Bit; off: Bit }[] = []; private open = -1; private lit: string[]; private land: (id: string) => string; private here: string; private t: Texts; private go: (id: string) => void; private W = 860; private rh: number; private left = 396;
  constructor(s: Screen, w: World, t: Texts, go: (id: string) => void) {
    super(s, () => this.close(), 0.45); this.t = t; this.go = go; const all = w.lamps(), land = (id: string): string => all.find((q) => q.id === id)?.area ?? ''; this.land = land; this.here = all.find((q) => q.here)?.id ?? ''; this.lit = all.map((q) => q.id);
    this.lands = this.lit.map(land).filter((a, i, all) => all.indexOf(a) === i); // Under a finger more lands than six lie in two rows of slips.
    const touch = s.touch, two = touch && this.lands.length * Math.max(78, s.finger) > 510, many = Math.max(3, ...this.lands.map((a) => this.lit.filter((q) => land(q) === a).length)), per = two ? Math.ceil(this.lands.length / 2) : this.lands.length, n = Math.max(per, many), tw = two ? 262 : 330; if (two) { this.W = 1060; this.left = 612; }
    const W = this.W, rh = this.rh = Math.max(Math.min(touch ? 78 : 62, (touch ? 500 : 490) / n), s.finger), H = 104 + n * rh + (touch ? 96 : 78), p = this.slip(0, 0, W, H, -0.4);
    p.card(0, 0, W, H); head(s, s.say('go'), W)(p); this.right = this.slip(0, 0, W, H, -0.4); this.foot = this.slip(0, 0, W, H, -0.4);
    this.lands.forEach((a, i) => { const y = 92 + (i % per) * rh, x = 34 + Math.floor(i / per) * (tw + 14); this.tabs.push({ off: p.pic('tab-dim', x, y + 4, tw, rh - 8), on: p.pic('tab', x, y + 4, tw, rh - 8) }); p.mid(x + 16, y, tw - 32, rh - 2, placed(s, t, 'area-' + a), touch ? 28 : 23, INK, { head: true }); this.place(p, x - 6, y, tw + 12, rh, () => this.mark(this.lands.length), { on: (on) => { if (on) { this.show1(i); this.below('choose'); } } }); });
    this.wayOf(p); const at = Math.max(0, this.lands.indexOf(land(this.here))); this.show1(at); this.mark(at, true); this.come();
  }
  private below(word: string, dead = false): void { this.foot.clear(); this.foot.deed(this.W - 26, this.foot.h - 22, this.s.say(word), dead, () => this.press()); }
  private show1(i: number): void {
    if (i === this.open) return; this.open = i; const s = this.s, p = this.right, touch = s.touch, l = this.left, w = this.W - l - 34; this.loosen(); p.clear(); this.tabs.forEach((b, n) => { b.on.off = n !== i; b.off.off = n === i; }); for (const q of this.slips) q.all();
    this.lit.filter((id) => this.land(id) === this.lands[i]).forEach((id, n) => {
      const y = 92 + n * this.rh, here = id === this.here, m = p.pic('mark', l, y + 3, w, this.rh - 6); m.off = true; p.lay(m); const b = p.fit(l + 20, y, w - (here ? 180 : 40), this.rh - 2, lampName(s, this.t, id), touch ? 29 : 24, here ? PALE : INK); b.y = y + this.rh / 2; p.lay(b); if (here) { const q = p.fit(l + w - 16, y, 150, this.rh - 2, s.say('here'), touch ? 25 : 19, FAINT, { at: 2 }); q.y = b.y; p.lay(q); }
      this.place(p, l, y, w, this.rh, () => { if (here) { s.hear('ui-move'); return; } this.close(''); this.go(id); }, { loose: true, slow: true, on: (on) => { m.off = !on; p.lay(m); if (on) this.below('goThere', here); } });
    });
  }
}

const PARTS: gear.Better[] = ['more', 'better'];
/** Whether he has something that she would take. */
export const offers = (d: Deeds): boolean => PARTS.some((of) => gear.mayBetter(d, of) > 0);
/** She holds out her hand: what makes the flask better goes over one at a time. `says`: what she says to it. `end` is told how many. */
export function give(s: Screen, w: World, t: Texts, on: Doings, says: (of: gear.Better) => string[], end: (given: number) => void): void { new Give(s, w, t, on, says, end); }
class Give extends Leaf {
  private w: World; private t: Texts; private on: Doings; private says: (of: gear.Better) => string[]; private p: Slip; private foot: Slip; private given = 0; private W = 820; private H: number; private words: Slip | null = null; private turn = 0;
  constructor(s: Screen, w: World, t: Texts, on: Doings, says: (of: gear.Better) => string[], end: (given: number) => void) {
    super(s, () => { this.close(); end(this.given); }, 0.12); this.w = w; this.t = t; this.on = on; this.says = says; const H = this.H = s.touch ? 436 : 376, y = s.edge.b + 26 + H / 2, c = this.slip(0, y, this.W, H, -0.4); c.card(0, 0, this.W, H); this.p = this.slip(0, y, this.W, H, -0.4); this.foot = this.slip(0, y, this.W, H, -0.4);
    this.wayOf(c); this.draw(); this.mark(Math.max(0, PARTS.findIndex((of) => gear.mayBetter(w.deeds, of) > 0)), true); this.come();
    const again = (): void => { const at = this.at; this.draw(); this.mark(at, true); }; void this.hold(large('flask')).then(again); void s.take('ui-things').then(again);
  }
  private draw(): void {
    const s = this.s, p = this.p, d = this.w.deeds, touch = s.touch, W = this.W, H = this.H, rh = (H - (touch ? 112 : 92)) / 2, f = gear.flask(d), t = gear.tables().flask; if (!p.alive) return; this.loosen(); p.clear(); if (s.has(large('flask'))) p.big('flask', 46, H / 2 - 66, 170); p.fit(131, 34, 190, 56, named(s, this.t, 'flask'), 32, INK, { at: 1, head: true });
    PARTS.forEach((of, i) => {
      const id = t[of].item, y = 16 + i * rh, l = 262, r = W - 34, n = f?.[of] ?? 0, have = d.bag[id] ?? 0, can = gear.mayBetter(d, of) > 0, key = of === 'more' ? 'drinks' : 'heal', u = gear.flaskHolds(f)[key], v = gear.flaskHolds(f && { ...f, [of]: n + 1 })[key], m = p.pic('mark', l - 14, y + 4, r - l + 24, rh - 8); m.off = true; p.lay(m); if (i) p.pic('line', l, y - 2, r - l, 4, 0.4);
      p.fit(l, y + 14, 300, 40, s.say('flask-' + of), touch ? 30 : 25, INK, { head: true }); p.word(r, y + 14, can ? `${u} → ${v}` : String(u), touch ? 32 : 27, INK, { at: 2 });
      // A stroke for every step, and pale ones for what is still to come.
      for (let q = 0; q < t.most; q++) p.pic('tally', l + 4 + q * 17 + Math.floor(q / 5) * 10, y + (touch ? 62 : 52), 11, 36, q < n ? 1 : 0.16, 0, 0.5);
      const z = touch ? 58 : 48, b = y + rh - z - 8; if (s.has('ui-things')) p.thing(id, l - 4, b, z, have ? 1 : 0.35); p.fit(l + z + 6, b + (touch ? 12 : 9), 250, 40, `${named(s, this.t, id)}　${have}`, touch ? 25 : 20, have ? INK : PALE);
      if (n >= t.most) p.word(r, b + (touch ? 12 : 9), s.say('noMore'), touch ? 25 : 20, PALE, { at: 2 });
      this.place(p, l - 14, y, r - l + 24, rh, () => this.hand(of, l + 20, b + z / 2), { loose: true, slow: true, on: (on) => { m.off = !on; p.lay(m); if (on) { this.foot.clear(); this.foot.deed(W - 26, H - 20, s.say('handOver'), !can, () => this.press()); } } });
    });
  }
  private hand(of: gear.Better, x: number, y: number): void {
    const s = this.s, id = gear.tables().flask[of].item; if (gear.mayBetter(this.w.deeds, of) <= 0 || !this.w.fillFlask(of)) { s.hear('ui-move'); return; }
    this.given++; this.on.changed(''); const at = this.at; this.draw(); this.mark(at, true); this.speak(this.says(of));
    const p = this.p; if (!s.has('ui-things')) return; const bit = p.thing(id, x - 25, y - 25, 50), from = { x: bit.x, y: bit.y }, to = { x: 131, y: this.H / 2 - 40 };
    s.run(0.5, (k) => { if (!p.bits.includes(bit)) return; const e = k * k * (3 - 2 * k); bit.x = from.x + (to.x - from.x) * e; bit.y = from.y + (to.y - from.y) * e; bit.o = Math.min(1, (1 - k) * 4); p.lay(bit); });
  }
  /** Her words, one after the other, on a slip of their own above the sheet. */
  private speak(lines: string[]): void {
    const s = this.s, now = ++this.turn, text = lines[0]; this.words?.go(0.2); this.words = null; if (!text) return;
    const size = s.touch ? 31 : 25, q = this.slip(0, 0, 800, 80, 0.5, [0, -14, 0.4]), b = q.word(400, 0, text, size, INK, { at: 1, w: 800 - 72, head: true }), w = q.w = Math.min(800, b.w + 80), h = q.h = b.h + 34; b.x = w / 2; b.y = h / 2 - 3; q.y = s.edge.b + 26 + this.H + 20 + h / 2; q.pic('slip', 0, 0, w, h, 1, 0, -0.2); q.all(); q.come(); this.words = q;
    if (lines.length > 1) s.run(0.01, () => { if (this.turn === now && this.p.alive) this.speak(lines.slice(1)); }, 3.4);
  }
}

/** Words on a board, or what one sees; more lines stand smaller below. Any press takes it away. `hand`: a picture of the words, written by hand, instead of the text. */
export function reading(s: Screen, text: string, done: () => void, lines: string[] = [], hand = ''): void {
  const large = !!hand;
  const back = (): void => { sheet.close(); done(); }, touch = s.touch, w = large ? 900 : 860, sheet = new Leaf(s, back, large ? 0.5 : 0.3), z = large ? 44 : touch ? 32 : 27, p = sheet.slip(0, large ? 0 : -150, w, 100, -0.5), b = hand ? p.wide(hand, w / 2, 24, w + 80) : p.word(w / 2, 48, text, z, INK, { at: 1, w: w - 130 });
  let y = b.y + b.h / 2 + (lines.length ? (hand ? 6 : 34) : 0); for (const l of lines) { const q = p.word(w / 2, y, l, touch ? 29 : 25, DARK, { at: 1 }); y += q.h + 10; }
  p.h = y + 56; const c = p.card(0, 0, w, p.h); c.a.layer = p.layer - 0.5; const bw = touch ? 176 : 156, bh = touch ? 66 : 50; p.pic('tab', w - bw + 26, p.h - bh + 20, bw, bh, 1, 1.5, 0.2); const m = p.mid(w - bw + 34, p.h - bh + 20, bw - 16, bh - 5, s.press(s.say('next')), touch ? 27 : 19); m.turn = 1.5; p.all();
  if (hand) void sheet.hold(hand); sheet.place(p, w / 2 - 1400, p.h / 2 - 900, 2800, 1800, back); sheet.come();
}
