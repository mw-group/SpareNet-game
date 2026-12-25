// The workshop: somebody comes in, says a word, and the garment is changed in at most three pieces of work. Then the thread is cut and a photograph taken.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, cuffAt, DYES, hemAt, HOLD, INK, MOSS, RED, SW } from './art';
import { easeOut, Sheet, Stage } from './kit';
import { CLOTH, CRAFTS, CUFF, CUT, CUT2, HANDS, HEM, HIGH, LEARN, LEN, LOW, misses, refusal, replay, sewn, SLEEVE, TONE, TRIM, UNLINE, work, type State, type Wish } from './rules';
import { hear } from './sounds';
import { dressed, finished, fresh, HOME, keep, kept, kindOf, moodOf, offAt, owners, spools, stateAt, who, type Kept, type Now, type Run } from './store';
import { CRAFT, END, GARMENT, MEASURE, OFF, say, W } from './words';

const X = -178, Y = 176, K = 1.12;

/** A photograph of one owner: place, person, garment as it really was. */
export function photo(s: Stage, k: Kept, g: number, r: Run, i: number, x: number, y: number, size: number, layer: number): void {
  const w = who(k, g, i, s.lang), [a, b] = w.face, off = offAt(k, g, r, i).length; s.pic(`b${a}-${b}`, x, y, layer, size); dressed(s, k, g, r, i, x - 8 * size, y - 4 * size, 0.88 * size, layer + 0.2, w.year, moodOf(off)); if (g < HOME) s.pic('p-' + HOLD[g][i], x + 112 * size, y - 120 * size, layer + 0.6, 1.15 * size);
}
export const caption = (k: Kept, g: number, r: Run, i: number, L: number): string => { const off = offAt(k, g, r, i); if (!off.length) return who(k, g, i, L).end; const m = off[0], v = stateAt(r, i)[m], want = owners(k, g)[i].wish[m]!; return OFF[m][v > want[1] ? 1 : 0][L]; };

/** Wishes in few signs: measure and its range. */
function wishes(s: Stage, w: Wish, x: number, y: number, layer: number, step: number, cols: number, size: number): void {
  let n = 0; w.forEach((r, m) => { if (!r) return; const u = x + (n % cols) * step, v = y - Math.floor(n / cols) * 36; n++; s.pic('m' + m, u, v, layer, 0.46); if (m === TONE) { for (let t = r[0]; t <= r[1]; t++) s.box(u + 32 + (t - r[0]) * 24, v, 21, 21, DYES[0][t], layer, 4); return; } const text = m === CLOTH ? `${r[0]}+` : r[0] === r[1] ? String(r[0]) : `${r[0]}–${r[1]}`; s.text(u + 18, v, text, size, INK, layer, { align: 'left', width: 60 }); });
}

class Desk {
  readonly s: Stage; readonly k: Kept; readonly now: Now; private L: number; private part = new Sheet(); private said = new Sheet(); private hint: Actor | null = null;
  /** On paper: the next owner is tried, nothing of it counts. */
  private trying: number[] | null = null; private pull: { kind: 'hem' | 'cuff'; to: number } | null = null; private lines: Actor[] = [];
  constructor(readonly ctx: Ctx) {
    const s = this.s = new Stage(ctx), k = this.k = kept(ctx); this.L = s.lang; s.menu = false; if (!k.now) { k.now = fresh(0); keep(ctx, k); ctx.platform.event('level_start', { level: 1 }); } this.now = k.now;
    ctx.platform.mayLeave(false); clear(ctx, 'desk'); ctx.audio.music('work', { volume: 0.42, fade: 1 }); s.pic('desk', 0, 0, 0);
    s.button(-312, 588, 76, 76, '', 5, 'menu', () => this.pause(), { icon: 'menu', back: true }); s.button(312, 588, 76, 76, '', 5, 'album', () => this.leave('album', { g: this.now.g }), { icon: 'book' }); s.plate('chip', 0, -420, 706, 54, 5);
    ctx.world.spawn({ x: 0, y: 0, update: () => { if (s.depth || s.calm > 0) { this.stopPull(); return; } const { input } = ctx; if (input.pressed('go')) this.snip(); else if (input.pressed('undo')) this.undo(); else if (input.pressed('album')) this.leave('album', { g: this.now.g }); this.drag(); } });
    this.show(true); const first = this.now.g === 0 && this.now.gen === 0 && !finished(k, 0); this.speak(first ? this.t('first') : this.now.gen === 1 && this.now.g === 0 ? this.t('drag') : this.now.gen < 7 && this.now.gen % 3 === 2 ? this.t('look', who(k, this.now.g, this.now.gen + 1, this.L).name) : this.t('hands'));
    if (first) this.aim();
  }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  private leave(to: string, data?: unknown): void { this.k.now = this.now; keep(this.ctx, this.k); void this.ctx.goto(to, data); }
  private speak(text: string): void { this.said.kill(); this.said = new Sheet(); const b = this.s.sheet; this.s.sheet = this.said; this.s.text(0, -420, text, 27, INK, 6, { width: 686, max: 1 }); this.s.sheet = b; }
  private aim(): void { const a = this.s.pic('point', 0, 0, 30, 1); this.hint = a; const at = (): { x: number; y: number } => { const l = this.ctx.world.find('craft-' + UNLINE); return l[l.length - 1] ?? { x: 0, y: 0 }; }; let c = 0; const up = (): void => { void this.s.run(1.6, (q) => { if (a.alive) { a.x = at().x + 30; a.y = at().y - 46 + Math.sin(q * Math.PI) * 12; } }).then(() => { if (a.alive && c++ < 40) up(); }); }; up(); }

  private get gen(): number { return this.now.gen + (this.trying ? 1 : 0); }
  private get way(): number[] { return this.trying ?? this.now.ways[this.now.gen]; }
  /** The run as it stands with the work in hand. */
  private get run(): Run { if (!this.trying) return this.now; const ways = this.now.ways.slice(); ways[this.gen] = this.trying; return { ways: ways, trims: this.now.trims.map((t, i) => (i === this.gen ? [-1, -1, -1] : t)) }; }
  private get state(): State { return stateAt(this.run, this.gen); }
  private get known(): number[] { return this.now.g === 0 && !finished(this.k, 0) ? LEARN[this.gen] : [0, 1, 2, 3, 4, 5, 6, 7]; }

  private show(come = false): void {
    const s = this.s, k = this.k, { g } = this.now, i = this.gen, at = s.where(), w = who(k, g, i, this.L), own = owners(k, g), st = this.state, wish = own[i].wish, off = misses(st, wish), left = HANDS - this.way.length; this.part.kill(); this.part = new Sheet(); const below = s.sheet; s.sheet = this.part;
    s.plate(this.trying ? 'paper' : 'chip', 0, 588, 520, 66, 4); s.print(0, 588, this.trying ? this.t('trying', w.name) : `${GARMENT[kindOf(k, g)][this.L]}   ${w.year}`, 38, INK, 5, 490);
    s.plate('card', 0, 500, 706, 92, 4); s.text(0, 500, w.hi, 29, INK, 5, { width: 670, max: 2 });
    // Where hem and cuffs should end is laid on the wall behind the figure.
    const zone = (r: [number, number] | null, f: (v: number) => [number, number][], wide: number, one: number): void => { if (!r) return; const a = f(r[0]), b = f(r[1]); a.forEach(([x, y], q) => { const c = s.pic('band', X + ((x + b[q][0]) / 2) * K, Y - ((y + b[q][1]) / 2) * K, 1, 1); c.scaleX *= wide / 100; c.scaleY *= (Math.abs(y - b[q][1]) * K + one) / 100; }); };
    zone(wish[LEN], (v) => [[0, hemAt(v)]], 290, 20); zone(wish[SLEEVE], (v) => { const [x, y] = cuffAt(v); return [[x + 6, y], [-x - 6, y]]; }, 64, 16);
    const fig = dressed(s, k, g, this.run, i, X, Y, K, 2, null, off.length ? 1 : 0); if (come) { const x0 = fig.map((a) => a.x); void s.run(0.45, (q) => fig.forEach((a, n) => { a.x = x0[n] - (1 - easeOut(q)) * 90; a.alpha = q; })); } s.plate('chip', X, -96, 190, 44, 3); s.print(X, -96, w.name, 30, INK, 4, 180);
    // Five measures, each with its marks; the green ones are wished for.
    s.plate('card', 190, 302, 326, 292, 4); // On the very first coat a measure comes when somebody wishes it for the first time.
    const rows = [0, 1, 2, 3, 4].filter((m) => this.known.length > 6 || own.slice(0, i + 1).some((o) => o.wish[m])), step = Math.min(84, 280 / rows.length); for (const m of rows) { const y = 302 + ((rows.length - 1) / 2 - rows.indexOf(m)) * step, r = wish[m], ok = r && !off.includes(m); const ic = s.pic('m' + m, 54, y, 5, 0.66); if (!r) ic.alpha = 0.45; if (m === CLOTH) { s.print(146, y, String(st[CLOTH]), 34, r && !ok ? RED : INK, 5, 60); if (r) s.print(222, y, `≥ ${r[0]}`, 28, ok ? MOSS : INK, 5, 80); } else { const lo = LOW[m], n = HIGH[m] - lo + 1, cw = Math.min(40, 212 / n); for (let v = lo; v <= HIGH[m]; v++) { const x = 92 + (v - lo + 0.5) * cw, want = r && v >= r[0] && v <= r[1], here = v === st[m]; s.box(x, y, cw - 4, want ? 34 : 22, m === TONE ? DYES[kindOf(k, g)][v] : want ? '#a9c088' : '#e0d5bb', 5, 4); if (want && m === TONE) s.box(x, y - 22, cw - 4, 6, '#8fae6a', 5, 2); if (here) { s.box(x, y, 16, 16, r && !ok ? RED : INK, 6, 8); s.box(x, y, 8, 8, CREAM, 6.1, 4); } } } if (r) s.pic(ok ? 'tick' : 'm' + m, 330, y, 5, ok ? 0.6 : 0.01); }
    // Who comes after.
    const see = k.folder ? 4 : 2, next = own.map((_q, n) => n).slice(i + 1, i + 1 + see); if (next.length) next.forEach((n, q) => { const o = own[n], p = who(k, g, n, this.L), wide = see === 2, x = 108 + (q % 2) * 164, y = wide ? 34 : 88 - Math.floor(q / 2) * 114, h = wide ? 222 : 110; s.plate(q ? 'off' : 'card', x, y, 160, h, 4); if (wide) { s.pic(`h${p.face[0]}-${p.face[1]}-1`, x - 44, y + 68, 5, 0.6); s.print(x + 32, y + 68, String(p.year), 28, INK, 5, 80); wishes(s, o.wish, x - 50, y + 12, 5, 0, 1, 27); } else { s.print(x, y + 38, String(p.year), 25, INK, 5, 120); wishes(s, o.wish, x - 60, y + 6, 5, 76, 2, 24); } });
    // The box of cloth, the needles, one step back.
    s.plate('card', 0, -160, 706, 66, 4); s.text(-340, -160, this.t('cloth'), 26, INK, 5, { width: 80, align: 'left' }); sewn(replay(this.run.ways.slice(0, i + 1)).ways).box.slice(-12).forEach((c, n) => s.box(-252 + n * 27, -160, 34, 40, DYES[kindOf(k, g)][c & 7], 5 + n * 0.02, 3)); if (!st[CLOTH]) s.box(-210, -160, 60, 4, '#c4b89d', 5, 2);
    for (let n = 0; n < HANDS; n++) s.pic(n < left ? 'needle' : 'needleOff', 122 + n * 44, -160, 5, 0.72); s.button(304, -160, 84, 60, '', 5, 'undo', () => this.undo(), { icon: 'undo', look: this.way.length ? undefined : 'dull' });
    const list = this.known, wide = list.length > 4 ? 4 : list.length, two = list.length > 4; list.forEach((c, n) => {
      const row = two ? Math.floor(n / Math.ceil(list.length / 2)) : 0, m = two ? Math.ceil(list.length / 2) : wide, w0 = Math.min(220, 706 / m), x = ((n % m) - ((two && row ? list.length - m : m) - 1) / 2) * w0, y = two ? -243 - row * 98 : -290, h = two ? 95 : 150, no = !left || refusal(st, c) > 0, gain = CRAFTS[c][2]; const face = s.plate(no ? 'off' : 'card', x, y, w0 - 8, h, 5), a = s.pic('craft' + c, x - w0 * (two ? 0.24 : 0.17), y + (two ? 14 : 26), 6, two ? 0.86 : 1.1); if (no) a.alpha = 0.4;
      if (gain) { s.pic('m4', two ? x + w0 * 0.12 : x + w0 * 0.17, y + (two ? 18 : 30), 6, 0.5); s.print(two ? x + w0 * 0.31 : x + w0 * 0.36, y + (two ? 18 : 30), (gain > 0 ? '+' : '−') + Math.abs(gain), 28, gain > 0 ? MOSS : RED, 6, 50); } s.print(x, y - h / 2 + (two ? 19 : 26), CRAFT[c][this.L], two ? 25 : 29, no ? '#8a8071' : INK, 6, w0 - 18); s.press([face], w0 - 8, h, 'craft-' + c, () => this.craft(c), { quiet: true, first: !n });
    });
    // Handles right on the cloth for whoever would rather pull.
    if (left && (list.includes(CUT) || list.includes(HEM))) s.pic('hem', X + 64, Y - hemAt(st[LEN]) * K - 6, 4, 0.62); if (left && (list.includes(TRIM) || list.includes(CUFF))) { const [x, y] = cuffAt(st[SLEEVE]); s.pic('cuff', X - (x + 14) * K, Y - y * K, 4, 0.56); }
    const good = !off.length; if (this.trying) s.button(0, -520, 420, 96, this.t('fold'), 5, 'fold', () => this.paper(), { size: 38, icon: 'paper' });
    else { s.button(0, -520, 420, 104, this.t('give'), 5, 'give', () => this.snip(), { look: good ? 'primary' : 'soft', size: 40 }); if (k.paper && i < 7) s.button(-286, -520, 130, 96, this.t('paper'), 5, 'paper', () => this.paper(), { icon: 'paper', stack: true, size: 24 }); s.button(286, -520, 130, 96, this.t('trims'), 5, 'trims', () => this.trims(), { icon: 'flower', stack: true, size: 24 }); }
    s.sheet = below; if (at) s.focus(at); if (good && !come && this.way.length && !this.trying) this.speak(this.t('good'));
  }

  private craft(c: number): boolean {
    if (this.hint?.alive) this.hint.kill(); const st = this.state, no = this.way.length >= HANDS ? 3 : refusal(st, c);
    if (no) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(no === 3 ? this.t('hands') : no === 2 ? this.t('short', -CRAFTS[c][2], st[CLOTH]) : END[c][this.L]); return false; }
    this.way.push(c); hear(this.ctx, ['cut', 'cut', 'cut', 'sew', 'sew', 'dye', 'sew', 'rip'][c], { volume: 0.7 }); if (!this.trying) { this.k.now = this.now; keep(this.ctx, this.k); } this.speak(CRAFT[c][this.L] + (CRAFTS[c][2] ? `   ${this.t('cloth')} ${CRAFTS[c][2] > 0 ? '+' : '−'}${Math.abs(CRAFTS[c][2])}` : '')); this.show(); return true;
  }
  private undo(): void { if (!this.way.length) { hear(this.ctx, 'nope', { volume: 0.4 }); return; } this.way.pop(); hear(this.ctx, 'page', { volume: 0.5 }); this.speak(this.t('hands')); this.show(); if (!this.trying) { this.k.now = this.now; keep(this.ctx, this.k); } }
  private paper(): void { hear(this.ctx, 'page', { volume: 0.6 }); this.trying = this.trying ? null : []; this.speak(this.t(this.trying ? 'paperText' : 'hands')); this.show(); }

  // ───────── Pulling hem and cuffs ─────────
  private stopPull(): void { this.lines.forEach((a) => { if (a.alive) a.kill(); }); this.lines = []; this.pull = null; }
  private drag(): void {
    const p = this.ctx.input.pointer, st = this.state, list = this.known, s = this.s, [cx, cy] = cuffAt(st[SLEEVE]);
    if (p.pressed && this.way.length < HANDS) { const hem = Y - hemAt(st[LEN]) * K; if (list.includes(CUT) && Math.abs(p.x - X) < 120 && Math.abs(p.y - hem) < 34) this.pull = { kind: 'hem', to: st[LEN] }; else if (list.includes(TRIM) && Math.abs(Math.abs(p.x - X) - cx * K) < 40 && Math.abs(p.y - (Y - cy * K)) < 36) this.pull = { kind: 'cuff', to: st[SLEEVE] }; }
    if (!this.pull) return; const free = HANDS - this.way.length, hem = this.pull.kind === 'hem', m = hem ? LEN : SLEEVE, from = st[m];
    if (p.down) {
      let best = from, near = 1e9; for (let v = LOW[m]; v <= HIGH[m]; v++) { const y = Y - (hem ? hemAt(v) : cuffAt(v)[1]) * K, d = Math.abs(p.y - y), steps = v < from ? (hem ? (list.includes(CUT2) ? Math.ceil((from - v) / 2) : from - v) : from - v) : v - from, can = steps <= free && (v <= from || (list.includes(hem ? HEM : CUFF) && st[CLOTH] >= (v - from) * (hem ? 3 : 2))); if (can && d < near) { near = d; best = v; } }
      if (best !== this.pull.to || !this.lines.length) { this.lines.forEach((a) => a.kill()); const below = s.sheet; s.sheet = this.part; this.pull.to = best; if (hem) { const a = s.pic('dash', X, Y - hemAt(best) * K, 8, 1); this.lines = [a]; } else { const [x, y] = cuffAt(best); this.lines = [-1, 1].map((f) => { const a = s.pic('dash', X + f * x * K, Y - y * K, 8, 0.24); a.scaleY *= 3; a.angle = f * -10; return a; }); } s.sheet = below; } return;
    }
    const to = this.pull.to; this.stopPull(); let v = from; while (v !== to) { const c = v > to ? (hem ? (v - to >= 2 && list.includes(CUT2) ? CUT2 : CUT) : TRIM) : hem ? HEM : CUFF; if (!work(this.state, c) || !this.craft(c)) return; v += CRAFTS[c][1]; }
  }

  // ───────── Trimmings ─────────
  private trims(): void {
    const { s, k, now } = this, mine = now.trims[now.gen]; if (s.depth) return;
    s.open((close) => {
      const L = 40; let part = new Sheet(); const outer = s.sheet; s.plate('veil', 0, 0, 980, 1700, L); s.print(0, 560, this.t('trims'), 46, INK, L + 1, 600); s.text(0, 500, this.t('stays'), 27, '#6d6154', L + 1, { width: 660, max: 1 });
      const show = (): void => {
        const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part; dressed(s, k, now.g, now, now.gen, 0, 250, 0.98, L + 2, null, 0); let y = -40;
        ([['motifs', 'motif', 0], ['buttons', 'button', 1], ['threads', 'thread', 2]] as [string, string, 0 | 1 | 2][]).forEach(([list, pic, q]) => { const l = k[list as 'motifs']; if (!l.length) return; l.forEach((id, n) => { const x = ((n % 8) - 3.5) * 86, v = y - Math.floor(n / 8) * 84, f = s.plate(mine[q] === id ? 'good' : 'card', x, v, 80, 78, L + 2); s.pic(pic + id, x, v, L + 3, 0.9); s.press([f], 80, 78, `${pic}-${id}`, () => { mine[q] = mine[q] === id ? -1 : id; hear(this.ctx, 'sew', { volume: 0.5 }); show(); }, { quiet: true }); }); y -= Math.ceil(l.length / 8) * 84 + 10; });
        if (y === -40) s.text(0, -120, this.t('none'), 30, INK, L + 2, { width: 600, max: 2 }); s.sheet = outer; outer.actors.push(...part.actors); if (at) s.focus(at);
      };
      show(); s.button(0, -566, 360, 96, this.t('close'), L + 3, 'close', () => { keep(this.ctx, k); close(); this.show(); }, { look: 'primary', size: 38, back: true, first: true });
    });
  }

  // ───────── The photograph ─────────
  private snip(): void {
    const { s, ctx, k, now } = this; if (s.depth) return; if (this.trying) { this.paper(); return; } if (this.hint?.alive) this.hint.kill(); now.ways = replay(now.ways).ways; now.done = Math.max(now.done, now.gen + 1); k.now = now; keep(ctx, k); hear(ctx, 'snip', { volume: 0.9 });
    this.page(now.gen, false);
  }
  /** One page of the album. When an earlier year was changed, the pages after it turn by themselves until somebody is no longer satisfied. */
  private page(i: number, quick: boolean): void {
    const { s, k, now, ctx } = this, w = who(k, now.g, i, this.L), off = offAt(k, now.g, now, i).length;
    s.open((close) => {
      const L = 40; s.plate('veil', 0, 0, 980, 1700, L); s.plate('photo', 0, 112, 676, 760, L + 1); photo(s, k, now.g, now, i, 0, 262, 640 / SW, L + 2); s.print(0, -2, this.t('year', w.year, w.name), 44, INK, L + 3, 600); s.text(0, -84, caption(k, now.g, now, i, this.L), 30, INK, L + 3, { width: 600, max: 2 });
      const n = spools(off); for (let q = 0; q < 4; q++) { const a = s.pic(q < n ? 'spool' : 'spoolOff', (q - 1.5) * 76, -190, L + 3, 1); if (q < n && !quick) { a.alpha = 0; void s.run(0.2, (z) => { a.alpha = z; if (z === 1) hear(ctx, 'spool', { volume: 0.5, rate: 0.95 + q * 0.06 }); }, 0.7 + q * 0.22); } } hear(ctx, 'page', { volume: 0.7 });
      const on = (): void => this.onward(i, close); if (quick) { void s.run(0.9, () => { /* the page lies open */ }).then(on); return; }
      s.button(0, -376, 440, 108, this.t('next'), L + 3, 'next', on, { look: 'primary', size: 42, first: true, back: true });
    });
  }
  private onward(i: number, close: () => void): void {
    const { k, now, ctx } = this; if (i === 7) { this.finish(); return; } const n = i + 1; now.gen = n;
    if (now.done > n) { if (!offAt(k, now.g, now, n).length) { close(); this.page(n, true); return; } } else { now.ways[n] = []; }
    k.now = now; keep(ctx, k); ctx.goto('desk');
  }
  private finish(): void {
    const { k, now, ctx } = this, got = Array.from({ length: 8 }, (_v, i) => spools(offAt(k, now.g, now, i).length)), fit = got.filter((v) => v === 4).length, old = k.books[now.g], was = old?.got.filter((v) => v === 4).length ?? 0, run = { ways: now.ways, trims: now.trims }, better = !old || fit >= [0, 1, 2, 3, 4, 5, 6, 7].filter((i) => !offAt(k, now.g, old, i).length).length; void was;
    k.books[now.g] = { ...(better ? run : { ways: old.ways, trims: old.trims }), got: got.map((v, i) => Math.max(v, old?.got[i] ?? 0)), runs: (old?.runs ?? 0) + 1, full: !!old?.full || fit === 8 }; k.now = null; keep(ctx, k); ctx.platform.event('level_end', { level: now.g + 1, fits: fit }); ctx.platform.rank.submit(Object.values(k.books).reduce((a, b) => a + b.got.reduce((x, y) => x + y, 0), 0));
    void ctx.platform.ads.break().then(() => ctx.goto('album', { g: now.g, end: true, run: run }));
  }
  private pause(): void {
    const s = this.s; if (s.depth) return;
    s.open((close) => { const L = 40; s.plate('veil', 0, 0, 980, 1700, L); s.plate('card', 0, 0, 600, 620, L + 1); s.print(0, 236, this.t('menu'), 50, INK, L + 2, 520); s.text(0, 160, this.t('safe'), 27, '#6d6154', L + 2, { width: 520, max: 2 }); s.button(0, 56, 500, 104, this.t('on'), L + 2, 'on', close, { look: 'primary', size: 38, back: true, first: true }); s.button(0, -72, 500, 96, this.t('shelf'), L + 2, 'shelf', () => this.leave('shelf'), { size: 34 }); s.button(0, -190, 500, 96, this.t('fresh'), L + 2, 'fresh', () => { this.k.now = fresh(this.now.g); keep(this.ctx, this.k); this.ctx.goto('desk'); }, { size: 34 }); });
  }
}
export function deskScene(ctx: Ctx): void { new Desk(ctx); }
