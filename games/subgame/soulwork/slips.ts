// Papers of the customs gate: slips, tags on a rope, the ledger, strokes of ink, seals and the small steelyard. Everything flat is laid on one of these.
// All small pictures lie in one file (art/ui/atlas.py makes it), so that all that is painted is one draw; each piece of text is one more.
// The things of the bag have a file of their own, fetched with the first sheet; the large pictures are there only while they are shown (Screen.take).

import type { Actor, TextDef } from '../../../engine/api/core';
import { INK, L, type Lying, type Screen } from './kit';
import { LANGS } from './langs';
import { BIG, FILLS, SPOTS, THINGS } from './ui-atlas';

/** Pictures with a file of their own; the large ones are fetched when they are first shown. */
export const UI_NOW: Record<string, string> = { 'ui-card': 'ui/card.png', 'ui-pad': 'ui/pad.png', 'ui-pad-big': 'ui/pad-big.png', 'ui-stick': 'ui/stick.png', 'ui-knob': 'ui/knob.png' };
const WORDS = ['title', 'place', 'field', 'pillar', 'dead', 'lit', 'won', 'end'];
export const UI_LATER: Record<string, string> = {
  'ui-ledger': 'ui/ledger.png', ...Object.fromEntries(THINGS.map((t) => [`big-${t}`, `ui/big/${t}.png`])),
  ...Object.fromEntries(LANGS.flatMap((l) => WORDS.map((w) => [`word-${l}-${w}`, `ui/words/${l}-${w}.png`]))),
};
/** The large picture of a thing. */
export const large = (id: string): string => 'big-' + (THINGS.includes(id) ? id : 'blank-slips');

/** A picture or words on a slip: where its middle lies from the upper left corner of the slip, y downwards. */
export interface Bit { a: Actor; x: number; y: number; w: number; h: number; turn: number; o: number; off?: boolean; /** Says what it says anew, and stays within so much. */ again?: () => string; room?: number; at?: number }
type Words = Partial<TextDef> & { /** 0: x is the left edge, 1: the middle, 2: the right edge. */ at?: 0 | 1 | 2; w?: number; head?: boolean; o?: number };

/** Some things that lie, turn, come and go together. Measures from its upper left corner, y downwards, in pixels of the screen of 1280 x 720. */
export class Slip {
  readonly bits: Bit[] = []; w: number; h: number; x: number; y: number; turn: number; layer: number; alive = true;
  /** How far it has come: 0 not there yet, 1 lies still. */
  private k = 1; private seen = true; private s: Screen; private from: [number, number, number];
  constructor(s: Screen, x: number, y: number, w: number, h: number, turn = 0, layer = L.sheet, from: [x: number, y: number, turn: number] = [0, -26, 1.5]) { this.s = s; this.x = x; this.y = y; this.w = w; this.h = h; this.turn = turn; s.slips.add(this); this.layer = layer; this.from = from; }

  private put(a: Actor, x: number, y: number, w: number, h: number, turn: number, o: number): Bit { const b: Bit = { a, x, y, w, h, turn, o }; this.bits.push(b); this.lay(b); return b; }
  /** A piece of the common file. For a paper the measures are those of the paper; its shadow reaches beyond. */
  pic(name: string, l: number, t: number, w: number, h: number, o = 1, turn = 0, up = 0): Bit {
    const [sheet, , fw, fh, mx, my] = SPOTS[name], W = w * fw / (fw - 2 * mx), H = h * fh / (fh - 2 * my);
    return this.put(this.s.ctx.world.spawn({ x: 0, y: 0, sheet: { name: sheet, anim: name }, size: { width: W, height: H }, layer: this.layer + up }), l + w / 2, t + h / 2, w, h, turn, o);
  }
  /** A thing as a small picture; what has none yet is a bundle of slips. */
  thing(id: string, l: number, t: number, z: number, o = 1): Bit { return this.pic(SPOTS['t-' + id] ? 't-' + id : 't-blank-slips', l, t, z, z, o); }
  /** A picture as wide as this, as high as it wants to be; `x` is its middle. */
  wide(name: string, x: number, t: number, w: number): Bit { const a = this.s.ctx.world.spawn({ x: 0, y: 0, image: name, layer: this.layer + 1 }), k = w / a.width, h = a.height * k; a.scaleX = a.scaleY = k; return this.put(a, x, t + h / 2, w, h, 0, 1); }
  /** The large picture of a thing; it has to be there. */
  big(id: string, l: number, t: number, z: number): Bit { return this.own(large(id), l - z * (BIG - 1) / 2, t, z * BIG, z); }
  /** A picture with a file of its own. */
  own(name: string, l: number, t: number, w: number, h: number, up = 0): Bit { return this.put(this.s.ctx.world.spawn({ x: 0, y: 0, image: name, size: { width: w, height: h }, layer: this.layer + up }), l + w / 2, t + h / 2, w, h, 0, 1); }
  /** A sheet of any size whose corners keep theirs. */
  card(l: number, t: number, w: number, h: number): Bit {
    const m = 20 * 0.6; return this.put(this.s.skin.panel({ x: 0, y: 0, width: w + 2 * m, height: h + 2 * m, layer: this.layer, style: { image: 'ui-card', inset: 72, scale: 0.6 } }), l + w / 2, t + h / 2, w, h, 0, 1);
  }
  word(x: number, t: number, text: string, size: number, color = INK, m: Words = {}): Bit {
    const { at = 0, w, head, o = 1, ...more } = m, again = this.s.again.get(text);
    if (w) text = this.s.lang === 'en' ? parted(text, w / size, head ? 'title' : 'body', at === 1) : held(text, w / size);
    const a = this.s.text(0, 0, text, size, color, this.layer + 1, { align: (['left', 'center', 'right'] as const)[at], ...(w ? { width: w } : {}), ...(head ? { font: this.s.head } : {}), ...more });
    const W = w ?? a.width, b = this.put(a, w || at === 1 ? (w ? (at === 0 ? x + W / 2 : at === 1 ? x : x - W / 2) : x) : at === 0 ? x + W / 2 : x - W / 2, t + a.height / 2, W, a.height, 0, o); if (again) { b.again = again; b.at = w ? 1 : at; if (w) b.room = w; } return b;
  }
  /** He has taken up something else to play with: keys are called by their names there. */
  rename(): void {
    for (const b of this.bits) if (b.again) {
      const text = b.again(); this.s.again.set(text, b.again); b.a.scaleX = b.a.scaleY = 1; b.a.setText(text);
      const w = b.a.width; if (b.at !== 1) { b.x += (b.at ? -1 : 1) * (w - b.w) / 2; b.w = w; } if (b.room && w > b.room) b.a.scaleX = b.a.scaleY = b.room / w; this.lay(b);
    }
  }
  /** The same, made smaller until it is no higher than `h` and no line is wider than `w`. */
  fit(x: number, t: number, w: number, h: number, text: string, size: number, color = INK, m: Words = {}): Bit {
    for (let z = this.whole(text, size, w, m); ; z -= 1) { const b = this.word(x, t, text, z, color, { ...m, w }); if (b.h <= h + 2 || z <= size * 0.62) return b; this.drop(b); }
  }
  /** The size at which the longest word still fits into one line: none is ever broken. */
  private whole(text: string, size: number, w: number, m: Words): number {
    const long = text.split(/[\s　]+/).filter((q) => /^[!-~]+$/.test(q)).sort((a, b) => b.length - a.length)[0]; if (!long || long.length * size * 0.7 < w) return size;
    const b = this.word(0, 0, long, size, INK, { head: m.head }), k = b.w; this.drop(b); return k > w ? size * w / k * 0.98 : size;
  }
  /** One line in the middle of a field. */
  mid(l: number, t: number, w: number, h: number, text: string, size: number, color = INK, m: Words = {}): Bit {
    let b = this.word(l + w / 2, t, text, size, color, { ...m, at: 1 }); if (b.w > w) { const z = /[\s　]/.test(text) ? Math.min(this.whole(text, size, w, m), Math.max(size * 0.7, size * w / b.w)) : size * w / b.w; this.drop(b); b = this.word(l + w / 2, t, text, z, color, { ...m, at: 1, ...(b.w * z / size > w + 1 ? { w } : {}) }); }
    b.y = t + h / 2; b.room = w; this.lay(b); return b;
  }
  /** Digits out of the common file: they cost no draw of their own. */
  number(x: number, t: number, n: number, size: number, right = false): Bit[] {
    const c = String(n), d = size * 0.56, x0 = right ? x - d * c.length : x; return [...c].map((q, i) => this.pic('n' + q, x0 + i * d - (size * 0.7 - d) / 2, t, size * 0.7, size * 1.4));
  }
  /** The slip that says what a press does now: on every sheet it lies in the lower right corner, `r` and `b` from the upper left one. */
  deed(r: number, b: number, text: string, dead: boolean, fn: () => void): void {
    const s = this.s, touch = s.touch, w = touch ? 150 : 128, h = touch ? 74 : 56, l = r - w, t = b - h; this.pic(dead ? 'tab-dim' : 'tab', l, t, w, h, dead ? 0.7 : 1);
    this.mid(l + 8, t, w - 16, h - 6, s.press(text), touch ? 29 : 20, dead ? '#7d766b' : INK); this.zone(l - 6, t - 8, w + 12, h + 16, fn);
  }
  /** A place to press. It is seen by nobody. */
  zone(l: number, t: number, w: number, h: number, fn: () => void): Bit {
    const a = this.s.ctx.world.spawn({ x: 0, y: 0, hit: { kind: 'rect', width: w, height: h }, layer: this.layer + 3 }); a.onTap(() => { if (this.alive && this.seen) fn(); }); return this.put(a, l + w / 2, t + h / 2, w, h, 0, 1);
  }
  drop(...bits: Bit[]): void { for (const b of bits) { b.a.kill(); const i = this.bits.indexOf(b); if (i >= 0) this.bits.splice(i, 1); } }
  clear(): void { this.drop(...[...this.bits]); if (!this.alive) this.s.slips.delete(this); }

  lay(b: Bit): void {
    const e = 1 - (1 - this.k) ** 3, r = (this.turn + this.from[2] * (1 - e)) / 57.29578, c = Math.cos(r), n = Math.sin(r), x = b.x - this.w / 2, y = this.h / 2 - b.y;
    b.a.x = this.x + this.from[0] * (1 - e) + x * c - y * n; b.a.y = this.y + this.from[1] * (1 - e) + x * n + y * c; if (b.turn || r) b.a.angle = b.turn + r * 57.29578;
    b.a.alpha = b.o * Math.min(1, this.k * 1.6); b.a.visible = this.seen && !b.off;
  }
  all(): void { for (const b of this.bits) this.lay(b); }
  show(on: boolean): void { this.seen = on; this.all(); }
  get shown(): boolean { return this.seen; }
  /** Laid down quickly: a hand's breadth of way and a small turn, then it lies still. */
  come(wait = 0, span = 0.17): this { this.k = 0; this.all(); this.s.run(span, (k) => { if (this.alive) { this.k = k; this.all(); } }, wait); return this; }
  /** Taken away; nothing on it can be pressed any more. */
  go(span = 0.11): void { if (!this.alive) return; this.alive = false; if (!this.seen) { this.clear(); this.gone?.(); return; } this.s.run(span, (k) => { this.k = 1 - k; this.all(); if (k >= 1) { this.clear(); this.gone?.(); } }); }
  /** Told when it has been taken away. */
  gone: (() => void) | null = null;
}

/** Says that files are on their way, after `wait` seconds, with a stroke that grows if one knows how far they are. */
export class Fetching {
  private s: Screen; private slip: Slip | null = null; private stroke: Bit | null = null; private share = 0; private over = false; private up: number;
  /** `up`: how far above the lower edge. */
  constructor(s: Screen, wait: number, up = s.touch ? 92 : 80) {
    this.s = s; this.up = up; s.run(0.01, () => { if (!this.over && !this.slip) this.show(); }, wait);
  }
  private show(): void {
    const s = this.s, touch = s.touch, w = 340, h = touch ? 66 : 54, p = this.slip = new Slip(s, 0, s.edge.b + this.up, w, h, 0, L.big, [0, -6, 0]);
    p.mid(0, 0, w, h - 12, s.say('fetching'), touch ? 28 : 21, INK, { head: true }); p.pic('line', 0, h - 9, w, 5, 0.16); this.stroke = p.pic('line', 0, h - 9, w, 5, 0.85, 0, 1); this.far(this.share); p.come(0, 0.4);
  }
  /** How much of it is there, 0 to 1. It never goes back. */
  far(share: number): void { this.share = Math.max(this.share, share); const b = this.stroke; if (!b || !this.slip) return; b.off = this.share < 0.01; b.a.scaleX = Math.max(0.01, this.share); b.x = 170 * this.share; this.slip.lay(b); }
  gone(): void { this.over = true; this.slip?.go(0.2); this.slip = null; }
}

/** What must not begin a line, and what must not end one. The engine knows the first five of them only. */
const CLOSE = '。，、？！”’』」）…：；', KNOWN = '。，、？！', OPEN = '“‘『「（';
/** How wide a sign is, measured in whole ones. */
const wide = (q: string): number => (q > '\u2e80' || '“”…—'.includes(q) ? 1 : 0.58);
/** The same for Latin letters, in hundredths, from the space to the tilde, as the engine measures them: the two faces English is written in. */
const LATIN = {
  body: [22,34,52,57,57,94,71,30,36,36,44,57,30,36,30,39,57,57,57,57,57,57,57,57,57,57,30,30,57,57,57,48,97,62,67,65,70,60,54,70,74,31,55,66,56,83,73,75,65,75,66,61,52,73,55,89,60,48,61,36,39,36,57,56,62,57,63,52,63,57,35,58,62,29,29,57,30,94,62,62,63,63,41,48,40,62,55,83,53,54,49,36,28,36,57],
  title: [25,40,39,78,70,89,76,28,45,45,45,75,35,40,35,50,59,59,59,59,59,59,59,59,59,59,39,39,78,75,78,56,90,77,69,72,82,67,61,78,84,41,46,72,67,95,78,82,62,82,71,59,69,76,75,100,76,69,64,45,50,45,56,50,39,54,61,54,61,55,39,55,64,34,38,59,35,92,63,62,61,61,44,45,37,63,57,85,57,59,48,45,25,45,70],
};
/** Where the lines turn, hardly more of them than there must be: the way that costs least. `at`: how far each piece reaches, `gap`: what is not seen at the end of a line, `cost`: of a turn before that piece, `alone`: of a last line that begins there, `loose`: of a line left empty. */
function turns(at: readonly number[], gap: number, room: number, cost: (i: number) => number, alone: (from: number) => number, loose = 12): number[] {
  interface Way { at: number; sum: number; cuts: number[] }
  const n = at.length - 1; let ways: Way[] = [{ at: 0, sum: 0, cuts: [] }], few: Way | null = null;
  for (let row = 0; row < 12 && ways.length; row++) {
    const next = new Map<number, Way>(); let best: Way | null = null;
    for (const w of ways) for (let i = w.at + 1; i <= n && at[i] - at[w.at] - gap <= room; i++) {
      const slack = 1 - (at[i] - at[w.at] - gap) / room, sum = w.sum + (i === n ? slack * slack * loose / 3 + alone(w.at) : slack * slack * 12 + cost(i)); if (sum === Infinity) continue;
      if (i === n) { if (!best || sum < best.sum) best = { at: i, sum, cuts: w.cuts }; } else if (!((next.get(i)?.sum ?? Infinity) <= sum)) next.set(i, { at: i, sum, cuts: [...w.cuts, i] });
    }
    // One line more only where a word would be torn otherwise.
    if (few) return best && best.sum + 3 < few.sum ? best.cuts : few.cuts; if (best && best.sum < 9) return best.cuts; few = best; ways = [...next.values()];
  }
  return few?.cuts ?? [];
}
/** Japanese: best after a mark, else before a word that begins with a kanji, never inside a word if that can be helped. */
function japanese(c: string[], room: number): number[] {
  const kana = (q: string): boolean => q >= '\u3041' && q <= '\u309f', at = [0], n = c.length; for (const q of c) at.push(at[at.length - 1] + wide(q)); if (at[n] <= room) return [];
  return turns(at, 0, room, (i) => {
    const p = c[i - 1], q = c[i]; if (CLOSE.includes(q) || OPEN.includes(p) || (/[!-~]/.test(p) && /[!-~]/.test(q))) return Infinity;
    if ('。？！　'.includes(p)) return 0; if (p === '、') return 1.5; if (CLOSE.includes(p)) return kana(q) ? 8 : 3; if (OPEN.includes(q)) return 2;
    if (!kana(p) || p === 'っ') return 10; if (p === 'を') return 2; if (kana(q)) return 'おご'.includes(q) && !kana(c[i + 1] ?? 'あ') ? 3 : 'はがにでともへ'.includes(p) ? 7 : 9; return 'おごこ'.includes(p) ? 8 : /[こそあど]の$/.test(c.slice(0, i).join('')) ? 5 : 'のはがにでともへやたてるいな'.includes(p) ? 3 : 5;
  }, (from) => (n - from < Math.min(5, room / 4) ? 5 : 0));
}
/** English: only between words, so that no quotation mark is left behind and nothing is parted at its hyphen; rather after a full stop; and no short word stands alone in the last line. `middle`: the lines are set around the middle and come out about as long as each other. `room`: heights of a sign in a line. What is set apart by wide spaces is only parted there. */
export function parted(text: string, room: number, face: keyof typeof LATIN, middle: boolean): string {
  const w = LATIN[face], long = (t: string): number => [...t].reduce((n, q) => n + (w[q.charCodeAt(0) - 32] ?? 100), 0) / 100; room *= 0.996;
  return text.split('\n').map((line) => {
    const by = line.includes('　') ? '　' : ' ', gap = long(by), c = line.split(by), at = [0], ends = (i: number): boolean => /[.?!]"?$/.test(c[i] ?? ''); for (const q of c) at.push(at[at.length - 1] + long(q) + gap); if (at[c.length] - gap <= room) return line;
    const cuts = turns(at, gap, room, (i) => (ends(i - 1) ? 0 : (/[,:;]"?$/.test(c[i - 1]) ? 0.7 : 1.6) + (ends(i) ? 2 : 0) + (ends(i - 2) ? 1.5 : 0)), (from) => (c.slice(from).join(' ').length < 12 ? 4 : 0), middle ? 12 : 0);
    return [0, ...cuts].map((k, i) => c.slice(k, cuts[i] ?? c.length).join(by)).join('\n');
  }).join('\n');
}
/** Chinese and Japanese: a closing mark never stands alone at the head of a line; the sign before it goes down with it. `room`: signs in a line. Text without the fault stays as it is. */
export function held(text: string, room: number): string {
  let out = '', bad = false;
  for (const [n, line] of text.split('\n').entries()) {
    const c = [...line]; let from = 0, sum = 0; if (n) out += '\n';
    if (/[\u3041-\u309f]/.test(line)) { for (const j of japanese(c, room)) { out += c.slice(from, j).join('') + '\n'; from = j; bad = true; } out += c.slice(from).join(''); continue; }
    for (let i = 0; i < c.length; i++) {
      sum += wide(c[i]); if (sum <= room || i === from) continue;
      let j = i; while (j > from + 1 && (CLOSE.includes(c[j]) || OPEN.includes(c[j - 1]) || (/[!-~]/.test(c[j]) && /[!-~]/.test(c[j - 1])))) j--;
      if (j !== i && CLOSE.includes(c[i]) && !KNOWN.includes(c[i])) bad = true;
      out += c.slice(from, j).join('') + '\n'; from = j; sum = 0; i = j - 1;
    }
    // One or two signs left over take their neighbours down with them.
    if (from && c.length - from < 3 && c.length > 8) { let j = c.length - 4; while (j > 1 && (CLOSE.includes(c[j]) || OPEN.includes(c[j - 1]) || (/[!-~]/.test(c[j]) && /[!-~]/.test(c[j - 1])))) j--; out = out.slice(0, out.length - (from - j) - 1) + '\n' + c.slice(j, from).join(''); bad = true; }
    out += c.slice(from).join('');
  }
  return bad ? out : text;
}

/** A stroke that has dried out from the right. */
export class Stroke {
  private b: Bit; private p: Slip; private n = ''; private l: number; private w: number; private name: 'red' | 'grey';
  constructor(p: Slip, name: 'red' | 'grey', l: number, t: number, w: number, h: number, o = 1) { this.p = p; this.name = name; this.l = l; this.w = w; this.b = p.pic(name + '0', l, t, w, h, o); }
  set(k: number): void {
    // The next longer one of those that are painted, drawn together a little.
    k = Math.max(0, Math.min(1, k)); let i = 0; while (i < FILLS.length - 1 && FILLS[i + 1] >= k) i++;
    const n = this.name + i, q = k / FILLS[i]; if (n !== this.n) { this.n = n; this.b.a.play(n); }
    this.b.off = k <= 0; this.b.a.scaleX = Math.max(0.001, q); this.b.x = this.l + this.w * q / 2; this.p.lay(this.b);
  }
  set o(v: number) { this.b.o = v; }
}

/** The steelyard: the stone slides out along the rod with what one carries; past a mark one is a grade heavier. */
export class Yard {
  private p: Slip; private rod: Bit; private stone: Bit; private was: Bit | null = null; private l: number; private t: number; private w: number;
  constructor(p: Slip, l: number, t: number, w: number, ghost = false) {
    this.p = p; this.l = l; this.t = t; this.w = w; this.rod = p.pic('rod', l, t, w, w * 0.264); const z = w * 0.105; if (ghost) this.was = p.pic('stone', l, t, z, z, 0.34); this.stone = p.pic('stone', l, t, z, z);
  }
  /** Shares of what he can bear. */
  set(k: number, was = k): void {
    const tilt = -Math.min(1.25, k) * 4.5, r = tilt / 57.29578, px = this.w * 0.18, py = this.w * 0.127, to = (b: Bit, x: number, y: number): void => { b.x = this.l + px + (x - px) * Math.cos(r) + (y - py) * Math.sin(r); b.y = this.t + py - (x - px) * Math.sin(r) + (y - py) * Math.cos(r); this.p.lay(b); };
    this.rod.turn = tilt; to(this.rod, this.w / 2, this.w * 0.132);
    const at = (v: number): number => this.w * (0.22 + 0.72 * Math.min(1.06, Math.max(0, v))); to(this.stone, at(k), this.w * 0.145); if (this.was) { this.was.off = Math.abs(was - k) < 0.004; to(this.was, at(was), this.w * 0.145); }
  }
}

/** Something on a sheet that can be marked and pressed. */
export interface Place { slip: Slip; x: number; y: number; w: number; h: number; press: () => void; /** What is shown while it is marked. */ on?: (on: boolean) => void; /** A finger only marks it; it is pressed with the slip that says so. */ slow?: boolean; /** Goes with the content, not with the frame. */ loose?: boolean }

/** A sheet that takes the hands: papers, places to press, one of them marked, a way back. */
export class Leaf implements Lying {
  readonly s: Screen; protected slips: Slip[] = []; protected places: Place[] = []; at = 0; private held = 0; private born = true; private alive = true; private shown = true; private back: (() => void) | null;
  /** `veil`: how dark it gets behind. */
  constructor(s: Screen, back: (() => void) | null, veil = 0.38, sound = 'ui-open') {
    this.s = s; this.back = back; if (veil) { const v = this.slip(0, 0, 2800, 1700, 0, [0, 0, 0]); v.pic('dark', 0, 0, 2800, 1700, veil, 0, -1); } s.sheet(this); if (sound) s.hear(sound);
  }
  slip(x: number, y: number, w: number, h: number, turn = 0, from?: [number, number, number]): Slip { const p = new Slip(this.s, x, y, w, h, turn, L.sheet, from); this.slips.push(p); return p; }
  /** Everything laid so far comes in. */
  come(): void { for (const p of this.slips) p.come(); }
  place(slip: Slip, l: number, t: number, w: number, h: number, press: () => void, more: Partial<Place> = {}): Place {
    const p: Place = { slip, x: l + w / 2, y: t + h / 2, w, h, press, ...more }; this.places.push(p);
    slip.zone(l, t, w, h, () => { if (!this.shown || !this.alive) return; const i = this.places.indexOf(p); if (i < 0) return; if (this.at !== i) { this.mark(i); if (p.slow) return; } else if (p.slow && this.s.touch) return; p.press(); }); return p;
  }
  /** The places whose content is made anew go. */
  loosen(): void { this.places = this.places.filter((p) => !p.loose); }
  mark(i: number, quiet = false): void { this.places[this.at]?.on?.(false); this.at = Math.max(0, Math.min(this.places.length - 1, i)); this.places[this.at]?.on?.(true); if (!quiet) this.s.hear('ui-move', 0.7); }
  press(): void { this.places[this.at]?.press(); }
  /** The same for every sheet: at the upper right corner of its paper. */
  wayOf(p: Slip): void { this.way(p.x + p.w / 2 + 45, p.y + p.h / 2 - 60); }
  /** The slip that leads back, at the upper right of a paper. */
  way(x: number, y: number, back = this.back): void {
    if (!back) return; const t = this.s.touch, w = t ? 118 : 104, h = t ? 62 : 44, p = this.slip(x, y, w, h, 1.2, [24, 0, 2]); p.pic('tab', 0, 0, w, h); p.mid(6, 0, w - 12, h - 4, this.s.leave(), t ? 26 : 17); p.zone(-8, -12, w + 16, h + 24, () => { if (this.shown) back(); });
  }
  show(on: boolean): void { this.shown = on; for (const p of this.slips) p.show(on); this.born = true; }
  protected step(dx: number, dy: number): void {
    const here = this.places[this.at]; if (!here) return; const X = (p: Place): number => p.slip.x - p.slip.w / 2 + p.x, Y = (p: Place): number => -p.slip.y - p.slip.h / 2 + p.y;
    let best = -1, least = 1e9; const x = X(here), y = Y(here);
    this.places.forEach((p, i) => { if (p === here) return; const u = X(p) - x, v = Y(p) - y, far = u * dx + v * dy, off = Math.max(0, Math.abs(u * dy + v * dx) - (dx ? p.h : p.w) * 0.3); if (far < 8) return; const n = far + off * 3; if (n < least) { least = n; best = i; } });
    // Past the end one begins again at the other.
    if (best < 0) { let most = 8; this.places.forEach((p, i) => { const u = X(p) - x, v = Y(p) - y, far = -(u * dx + v * dy), off = Math.abs(u * dy + v * dx); if (off < 30 && far > most) { most = far; best = i; } }); }
    if (best >= 0) this.mark(best);
  }
  steer(dt: number): void {
    if (!this.alive) return; const { input } = this.s.ctx; if (this.born) { this.born = false; return; }
    const { x, y } = input.stick('move');
    if (Math.max(Math.abs(x), Math.abs(y)) > 0.5 && this.places.length) { this.held -= dt; if (this.held <= 0) { this.held = this.held < -0.5 ? 0.36 : 0.13; if (Math.abs(x) > Math.abs(y)) this.step(Math.sign(x), 0); else this.step(0, -Math.sign(y)); } } else this.held = -1;
    if (input.pressed('use')) this.press(); else if (input.pressed('menu') || (input.device === 'pad' && input.pressed('roll'))) this.back?.(); else if (input.device === 'pad') { if (input.pressed('light')) this.turnTo(1); else if (input.pressed('guard')) this.turnTo(-1); }
  }
  /** The shoulder buttons of a gamepad: the next tab. */
  protected turnTo(_by: number): void { /* a sheet without tabs */ }
  private holds: string[] = [];
  /** A large picture is kept as long as this sheet lies there. */
  hold(name: string): Promise<void> { this.holds.push(name); return this.s.take(name); }
  kill(): void { this.alive = false; for (const p of this.slips) p.go(); for (const n of this.holds) this.s.give(n); this.holds = []; }
  close(sound = 'ui-close'): void { if (!this.alive) return; if (sound) this.s.hear(sound); this.s.shut(this); }
}
