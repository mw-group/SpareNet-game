// The bag is a ledger: things as small ink pictures on the left page, what the marked one is on the right page, kinds as slips along the edge.
// What is worn bears a seal. The same book lies open when a weapon is reinforced.

import * as gear from './gear/gear';
import { FAINT, INK, L, type Screen } from './kit';
import { gradeOf, named, sorted, type Doings, type Texts } from './menu';
import { large, Leaf, Stroke, Yard, type Bit, type Slip } from './slips';
import type { Deeds } from './types';
import { keepsOff, pace, weigh } from './weigh';
import type { World } from './world';

const SLOTS: gear.Slot[] = ['right', 'left', 'head', 'body', 'arms', 'legs', 'ring1', 'ring2'];
const KINDS = ['worn', 'cat-all', 'cat-arms', 'cat-shields', 'cat-clothes', 'cat-charms', 'cat-things', 'cat-papers'] as const;
type Kind = (typeof KINDS)[number] | 'smith';
const PAPERS = new Set(['bearer-terms', 'weigher-rules', 'zero-sheet', 'list-monday', 'slip-returned', 'letter-up', 'needle-reports', 'prop-orders', 'mason-bills', 'notch-board', 'slip-street', 'hem-notes', 'neighbours', 'gate-short', 'square-order', 'seventeen', 'turns', 'fifth-street', 'put-it-here']);
const held = (d: Deeds): string[] => Object.keys(d.bag).filter((id) => d.bag[id] > 0);
function kindOf(id: string): Kind { const s = gear.slotOf(id); return !s ? (PAPERS.has(id) ? 'cat-papers' : 'cat-things') : s === 'right' ? 'cat-arms' : s === 'left' ? 'cat-shields' : s === 'ring1' ? 'cat-charms' : 'cat-clothes'; }
const W = 1010, H = 666, DARK = '#4a453e', PALE = '#7d766b';

export class Ledger extends Leaf {
  private w: World; private t: Texts; private did: Doings; private kind: Kind; private slot: gear.Slot | null = null; private page = 0; private grid: Slip; private side: Slip; private tabs: Slip[] = []; private list: { id: string; slot?: gear.Slot }[] = []; private big = ''; private cols: number; private rows: number;
  constructor(s: Screen, w: World, t: Texts, did: Doings, kind: Kind, back: () => void) {
    super(s, () => { if (this.slot && this.kind !== 'worn') this.open('worn', SLOTS.indexOf(this.slot)); else { this.close(); back(); } }); this.w = w; this.t = t; this.did = did; this.kind = kind; const touch = s.touch, x = kind === 'smith' ? 0 : 14;
    this.cols = touch ? 4 : 5; this.rows = touch ? 4 : 5;
    if (kind !== 'smith') KINDS.forEach((k, i) => {
      const far = Math.max(touch ? 72 : 66, s.finger), h = far - (touch ? 10 : 14), p = this.slip(x - W / 2 - 38, (far > 72 ? 4 * far - 5 : H / 2 - 66) - h / 2 - i * far, 116, h, 0, [60, 0, 0]); p.layer = L.sheet - 0.8; this.tabs.push(p);
      this.place(p, touch ? -36 : -8, touch ? -5 : -4, touch ? 144 : 116, h + (touch ? 10 : 8), () => this.open(k), { on: (on) => { p.x = x - W / 2 - (this.kind === k ? 48 : on ? 44 : 38); p.all(); } });
    });
    // The book and the pictures of the things may still be on their way: then they come when they are there.
    const book = this.slip(x, 0, W, H), bind = (): void => { if (book.alive) book.own('ui-ledger', -W * 24 / 1475, -H * 24 / 985, W * (1 + 48 / 1475), H * (1 + 48 / 985), -0.5); }, there = s.has('ui-ledger') && s.has('ui-things'); if (there) bind(); void Promise.all([this.hold('ui-ledger'), s.take('ui-things')]).then(() => { if (there || !book.alive) return; bind(); this.open(this.kind, this.at - Math.max(0, this.places.findIndex((p) => p.loose))); });
    this.grid = this.slip(x, 0, W, H); this.side = this.slip(x, 0, W, H); this.wayOf(book); this.labels(); this.open(kind); this.come();
  }
  private labels(): void { this.tabs.forEach((p, i) => { const on = KINDS[i] === this.kind, z = p.bits.filter((b) => b.a.layer !== p.layer + 3); p.drop(...z); const more = this.s.touch ? 28 : 0; p.pic(on ? 'tab' : 'tab-dim', -more, 0, 128 + more, p.h); p.mid(8 - more, 0, 88 + more, p.h - 4, this.s.say(KINDS[i]), this.s.touch ? 25 : 19); p.x = -W / 2 + 14 - (on ? 48 : 38); p.all(); }); }
  protected turnTo(by: number): void { if (this.kind === 'smith') return; const i = KINDS.indexOf(this.kind); this.slot = null; this.open(KINDS[(i + by + KINDS.length) % KINDS.length]); }
  /** Another kind, or the same after something changed. */
  private open(kind: Kind, at = 0): void {
    if (kind !== this.kind) { if (kind === 'worn') this.slot = null; this.page = 0; this.kind = kind; this.labels(); this.s.hear('ui-page'); }
    const d = this.w.deeds, fits = (id: string): boolean => { const q = gear.slotOf(id); return !this.slot || q === this.slot || (q === 'ring1' && this.slot === 'ring2'); };
    if (kind === 'worn') this.list = SLOTS.map((k) => ({ id: d.worn[k] ?? '', slot: k }));
    else { const order = (id: string): number => KINDS.indexOf(kindOf(id) as (typeof KINDS)[number]) * 10 + SLOTS.indexOf(gear.slotOf(id) ?? 'ring2'), rank = (id: string): number => gear.SORTS.indexOf(gear.tables().weapons[id]?.sort ?? 'spear'); this.list = held(d).filter((id) => (kind === 'cat-all' || (kind === 'smith' ? !!gear.tables().weapons[id] : kindOf(id) === kind)) && fits(id)).sort((a, b) => order(a) - order(b) || rank(a) - rank(b)).map((id) => ({ id })); }
    // Fingers where there were keys, or the other way round: fewer pictures go on a page, and the one he had stays marked.
    const side = this.s.touch ? 4 : 5; if (side !== this.cols) { const i = this.page * this.cols * this.rows + Math.max(0, at); this.cols = this.rows = side; if (kind !== 'worn') { this.page = Math.floor(i / side ** 2); if (at >= 0) at = i % side ** 2; } }
    const per = this.cols * this.rows; if (at >= 0) this.page = Math.min(this.page, Math.max(0, Math.ceil(this.list.length / per) - 1)); this.draw(); const n = this.places.findIndex((p) => p.loose), to = Math.min(n + at, this.places.length - 1);
    if (n >= 0) this.mark(to, true); else { this.mark(Math.max(0, KINDS.indexOf(this.kind as 'worn')), true); this.about(null); }
  }
  private draw(): void {
    const s = this.s, g = this.grid, d = this.w.deeds, touch = s.touch, x0 = 50, y0 = touch ? 92 : 98, per = this.cols * this.rows, pages = Math.max(1, Math.ceil(this.list.length / per)), worn = this.kind === 'worn'; this.loosen(); g.clear();
    const smith = this.kind === 'smith', b = g.fit(56, 38, smith ? 204 : 380, 44, s.say(smith ? 'mend' : this.slot && !worn ? this.slot : worn ? 'worn' : 'bag'), touch ? 32 : 28, INK, { head: true }); b.y = 58; g.lay(b);
    // Beside the title; when the slip for the next page lies there, below the prices.
    if (smith) { const st = gear.tables().improve.item, l = pages > 1 ? W / 2 + 42 : 268, t = pages > 1 ? 588 : 38; g.pic('stone', l, t, 34, 34); g.number(l + 38, t + 4, d.weight, 25); g.thing(st, l + 104, t - 6, 44); g.number(l + 156, t + 4, d.bag[st] ?? 0, 25); }
    if (pages > 1) { const w = touch ? 170 : 130, h = touch ? 56 : 40, l = 470 - w, t = 34; g.pic('tab', l, t, w, h); g.mid(l, t, w, h - 4, `${s.say('nextPage')}  ${this.page + 1} / ${pages}`, touch ? 23 : 17); g.zone(l, t - (touch ? 18 : 10), w, h + (touch ? 30 : 20), () => { this.page = (this.page + 1) % pages; s.hear('ui-page'); this.open(this.kind, 0); }); }
    const cols = worn ? 4 : this.cols, cw = 424 / cols, ch = worn ? (touch ? 270 : 262) : (touch ? 142 : 108), z = Math.min(cw - 10, worn ? 100 : touch ? 98 : 74);
    this.list.slice(worn ? 0 : this.page * per, worn ? 8 : (this.page + 1) * per).forEach(({ id, slot }, i) => {
      const l = x0 + (i % cols) * cw, t = y0 + Math.floor(i / cols) * ch, ix = l + (cw - z) / 2, iy = t + (worn ? 50 : 4);
      if (slot) g.mid(l + 5, t + 4, cw - 10, 34, s.say(slot), touch ? 24 : 18, FAINT);
      if (id && s.has('ui-things')) { g.thing(id, ix, iy, z); if (d.bag[id] > 1) g.number(l + cw - 2, iy + z - (touch ? 22 : 18), d.bag[id], touch ? 24 : 18, true); if (d.up[id]) { g.pic('tab', ix - 14, iy + z - 17, 38, 25); g.pic('n+', ix - 9, iy + z - 18, 13, 26); g.number(ix + 3, iy + z - 17, d.up[id], 18); } if (!worn && gear.wears(d, id)) g.pic('worn', l + cw - (touch ? 40 : 32), t - 4, touch ? 36 : 30, touch ? 36 : 30, 1, -9); }
      else g.pic('ring', ix + z * 0.2, iy + z * 0.2, z * 0.6, z * 0.6, 0.28);
      const under = g.pic('brush', l + 4, iy + z + (worn ? 6 : 1), cw - 8, touch ? 16 : 12); under.off = true; g.lay(under);
      this.place(g, l, t, cw, worn ? 170 : ch - 4, () => this.choose(id, slot), { loose: true, slow: true, on: (on) => { under.off = !on; g.lay(under); if (on) this.about(id || null, slot); } });
    });
    if (!this.list.length) g.word(x0 + 8, y0 + 20, s.say('empty'), touch ? 26 : 20, FAINT);
    if (worn) this.load(g, x0 + 4, 566, 412);
  }
  /** What he carries against what he can bear, in words. */
  private load(g: Slip, l: number, t: number, w: number): void { const d = this.w.deeds; g.fit(l, t, w, 60, `${this.s.say('burden')}  ${gear.wornWeight(d) + d.weight} / ${gear.bears(d)}　${this.s.say('b' + gradeOf(d))}`, this.s.touch ? 26 : 20, DARK); }

  /** What pressing it would do: the thing in its place, and the hero as he would be then. */
  private then(id: string): { word: string; deeds: Deeds } | null {
    const d = this.w.deeds; if (this.kind === 'worn') return { word: this.s.say('change'), deeds: d };
    const own = gear.slotOf(id); if (!own) return null;
    const on = SLOTS.find((k) => d.worn[k] === id); if (on && (!this.slot || on === this.slot)) return { word: this.s.say('putOff'), deeds: gear.wear(d, on, '') };
    const to = this.slot ?? (own === 'ring1' && d.worn.ring1 && !d.worn.ring2 ? 'ring2' : own); return { word: this.s.say(own === 'right' || own === 'left' ? 'hold' : own === 'ring1' ? 'hang' : 'putOn'), deeds: gear.wear(d, to, id) };
  }
  private choose(id: string, slot?: gear.Slot): void {
    if (this.kind === 'smith') { this.work(id); return; }
    if (this.kind === 'worn' && slot) { this.slot = slot; const k: Kind = slot === 'right' ? 'cat-arms' : slot === 'left' ? 'cat-shields' : slot.startsWith('ring') ? 'cat-charms' : 'cat-clothes'; this.open(k); return; }
    const q = id ? this.then(id) : null; if (!q) return; const from = this.slot, i = this.at - this.places.findIndex((p) => p.loose); this.w.deeds = q.deeds; this.w.changed(); this.did.changed('gear'); if (from) this.open('worn', SLOTS.indexOf(from)); else this.open(this.kind, i);
  }

  // ───────── The right page ─────────
  
  private about(id: string | null, slot?: gear.Slot): void {
    const s = this.s, p = this.side, d = this.w.deeds, touch = s.touch, x = W / 2 + 46, w = W / 2 - 104; p.clear(); this.drop(); this.big = id ?? '';
    if (!id) { if (slot) { p.word(x, 58, s.say(slot), touch ? 34 : 32, INK, { head: true }); p.word(x, 112, s.say('none'), touch ? 26 : 20, FAINT); this.button(x, w, s.say('change')); } return; }
    const i = this.t.items[id], z = touch ? 150 : 166, own = gear.slotOf(id), cut = (d as gear.Cuts).cuts?.[id], off = keepsOff(d, id), q = this.then(id);
    this.sharp(id, s.has('ui-things') ? p.thing(id, x + w - z + 6, 36, z) : null, z);
    const work = touch && this.kind === 'smith', kind = gear.tables().weapons[id]?.sort;
    // Four words with their numbers are too much for one line on a phone: there the weight is told up here, in a line of its own.
    const up = touch && !!kind && !!q && !work && !this.slot && this.kind !== 'worn', more = up ? gear.wornWeight(q!.deeds) - gear.wornWeight(d) : 0, beside = more ? ` (${s.say(more < 0 ? 'd-less' : 'd-more')}${Math.abs(more)})` : ''; p.fit(x, work ? 40 : touch ? 46 : 58, w - z - 4, work ? 74 : 84, named(s, this.t, id), touch ? 34 : 32, INK, { head: true });
    const under = p.fit(x, work ? 116 : touch ? 136 : 146, w - z - 4, 58, [sorted(s, id) || (own && off?.word !== 'w-keeps' ? s.say(own) : ''), d.up[id] ? `+${d.up[id]}` : '', own ? (up ? '\n' : '') + s.say('weighs', gear.weightOf(id, d)) + beside : '', off ? `${s.say(off.word)} ${off.n}%` : '', cut ? s.say(cut === 'lead' ? 'isLead' : 'isHollow') : ''].filter(Boolean).join('　').replace('　\n', '\n'), touch ? 25 : 19, FAINT);
    if (kind && under.h < 44 && !work) p.pic('k-' + kind, x, touch ? 171 : 176, touch ? 128 : 112, touch ? 35 : 31);
    if (this.kind === 'smith') { this.price(id, x, w); return; }
    // While he looks for another weapon it is held against the one in his hand; its tale stands in the bag.
    const weighed = this.slot === 'right' && this.kind !== 'worn' && !!kind;
    const use = i?.use ? p.fit(x, touch ? 208 : 218, w, weighed ? (touch ? 88 : 78) : touch ? 120 : 108, s.pick(i.use), touch ? 27 : 20) : null, y = use ? Math.max(use.y + use.h / 2 + 14, touch ? 290 : weighed ? 300 : 312) : touch ? 214 : 226;
    // In the bag there is room for one line: what would change for him, above the steelyard.
    // On a phone one short word goes to the right of the steelyard, so that the tale above keeps its size.
    const low = touch ? 482 : 484, right = touch && (up || own === 'ring1'), tells = !weighed && this.kind !== 'worn' && q && own ? p.fit(right ? x + w : x, 0, right ? w - 262 : w, touch ? 36 : 50, weigh(s, d, q.deeds, { heavy: !up }), touch ? 24 : 18, INK, right ? { at: 2 } : {}) : null; if (tells) { tells.y = right ? 528 : low - 4 - tells.h / 2; p.lay(tells); }
    p.pic('line', x, y, w, 4, 0.5); if (weighed) this.against(id, x, y + (touch ? 9 : 14), w); else if (i) p.fit(x, y + 14, w, (tells && !right ? low - tells.h - 10 : own ? low : 600) - y - 16, s.pick(i.text), touch ? 25 : 19, DARK, {});
    if (!own || !q) return;
    const now = gear.burden(d), to = gear.burden(q.deeds), a = gradeOf(d), b = gradeOf(q.deeds), yw = touch ? 250 : 280, yd = new Yard(p, x, touch ? 492 : 494, yw, true); yd.set(to, now);
    p.fit(x, touch ? 574 : 584, 256, 42, (a === b ? s.say('b' + a) : `${s.say('b' + a)} → ${s.say('b' + b)}`) + (this.kind !== 'worn' ? '　' + pace(s, d, q.deeds) : ''), touch ? 26 : 20, a === b ? DARK : INK); this.button(x, w, q.word);
  }
  /** What it is like in the hand: how quick, how far, how hard, how heavy, as he is now. */
  private feel(id: string): number[] | null { const d = gear.wear(this.w.deeds, 'right', id), m = gear.build(d).moves.light1; return m ? [1 / (m.next ?? m.free), m.reach, m.damage, gear.weightOf(id, d)] : null; }
  /** Four strokes of ink, long or short among all weapons there are; the thin line below each is the weapon he holds. */
  private against(id: string, x: number, t: number, w: number): void {
    const s = this.s, p = this.side, touch = s.touch, h = touch ? 37 : 39, now = this.w.deeds.worn.right, me = this.feel(id), it = now && now !== id ? this.feel(now) : null; if (!me) return;
    const all = Object.keys(gear.tables().weapons).map((k) => this.feel(k)).filter((v) => !!v), l = x + (touch ? 104 : 88), off = it ? (touch ? 96 : 78) : 0, long = w - (l - x) - off;
    ['quick', 'far', 'hard', 'heavy'].forEach((k, i) => {
      const y = t + i * h, of = all.map((v) => v[i]), lo = Math.min(...of), hi = Math.max(...of), share = (v: number): number => 0.16 + 0.84 * (hi > lo ? (v - lo) / (hi - lo) : 1), b = p.fit(x, y, l - x - 8, h, s.say('w-' + k), touch ? 26 : 19, DARK);
      b.y = y + h / 2; p.lay(b); new Stroke(p, 'grey', l, y + (it ? 5 : 10), long, 17).set(share(me[i])); if (it) { p.pic('line', l, y + 26, long * share(it[i]), 5, 0.75); const [text, same] = this.apart(i, me[i], it[i]), q = p.fit(x + w, y, off - 8, h, text, touch ? 25 : 19, same ? PALE : INK, { at: 2 }); q.y = y + h / 2; p.lay(q); }
    });
    if (it) p.fit(x + w, t + 4 * h - (touch ? 6 : 2), w, touch ? 34 : 26, s.say('w-now', named(s, this.t, now!)), touch ? 22 : 16, FAINT, { at: 2 });
  }
  /** How much more or less than the one in his hand: how quick in hundredths, how far in metres, how hard and how heavy as they are. */
  private apart(i: number, a: number, b: number): [text: string, same: boolean] {
    const s = this.s, by = i === 0 ? Math.round((a / b - 1) * 100) : i === 1 ? Math.round((a - b) * 10) / 10 : Math.round(a - b), sign = s.say(by < 0 ? 'd-less' : 'd-more'), n = Math.abs(by);
    return by === 0 ? [s.say('d-same'), true] : [i === 0 ? s.say('d-share', n, sign) : i === 1 ? s.say('d-metre', n.toFixed(1), sign) : sign + n, false];
  }
  /** The picture in the common file is small: the large one is fetched and laid over it. */
  private sharp(id: string, small: Bit | null, z: number): void {
    const p = this.side, name = large(id), l = W / 2 + 46 + W / 2 - 104 - z + 6; this.showing = name; const turn = ++this.turns; void this.s.take(name).then(() => { if (this.turns !== turn || !p.alive) return; p.big(id, l, 36, z); if (small) { small.off = true; p.lay(small); } }).catch(() => undefined);
  }
  /** Which large picture is held, and how many have been asked for. */
  private showing = ''; private turns = 0;
  private drop(): void { this.turns++; if (this.showing) this.s.give(this.showing); this.showing = ''; }
  kill(): void { this.drop(); super.kill(); }
  private button(x: number, w: number, text: string, dead = false): void {
    this.side.deed(x + w + 12, this.s.touch ? 630 : 622, text, dead, () => this.press());
  }

  // ───────── Reinforcing ─────────
  /** Four strokes for the steps that are done, and what the next one costs. */
  private price(id: string, x: number, w: number): void {
    const s = this.s, p = this.side, d = this.w.deeds, touch = s.touch, most = gear.tables().improve.max, n = d.up[id] ?? 0, stud = gear.tables().improve.item, z = touch ? 42 : 40;
    for (let i = 0; i < most; i++) { p.thing(stud, x + i * (z + 6), touch ? 176 : 214, z, i < n ? 1 : 0.2); }
    const rows = this.acts(id);
    if (touch) { this.pressed(id, rows, x, w); return; }
    const h = rows.length > 4 ? 47 : rows.length > 3 ? 54 : 62;
    rows.forEach((r, i) => { const y = 276 + i * h, c = r.dead ? PALE : INK; if (i === this.row && this.deep) p.pic('mark', x - 14, y - 4, w + 26, h - 4); const b = p.fit(x, y + 10, r.note ? w * (r.label.length < 4 ? 0.2 : 0.52) : w, h - 14, r.label, 23, c); b.y = y + h / 2 - 5; p.lay(b); if (r.note) { const q = p.fit(x + w, y + 10, w * (r.label.length < 4 ? 0.78 : 0.46), h - 14, r.note, 19, r.dead ? PALE : FAINT, { at: 2 }); q.y = y + h / 2 - 5; p.lay(q); } p.zone(x - 14, y - 4, w + 26, h - 2, () => { if (this.deep && this.row === i) this.press(); else { this.deep = true; this.row = i; s.hear('ui-move', 0.7); this.about(id); } }); });
    const tell = rows[this.deep ? this.row : 0]?.tell; if (tell) { const all = tell.split('\n'), one = 19 * 1.7, full = this.list.length > this.cols * this.rows, end = full ? 588 : 652; let y = 276 + rows.length * h + 8; all.forEach((q, i) => { const last = i === all.length - 1, b = p.fit(x, y, w - (rows.length > 3 && last ? 136 : 0), last ? Math.max(one, Math.min(112, end - y)) : one, q, 19, DARK); y += Math.max(all.length > 2 || !last ? one : 0, b.h + 5); }); }
    this.button(x, w, s.say(this.deep ? rows[this.row]?.does ?? 'nail' : 'choose'), this.deep && rows[this.row]?.dead);
  }
  /** The same for a finger: what belongs together lies side by side, so that each is large enough. A finger marks, the slip does it. */
  private pressed(id: string, rows: ReturnType<Ledger['acts']>, x: number, w: number): void {
    const s = this.s, p = this.side, h = Math.max(74, Math.min(86, s.finger)), y0 = 226, half = (w - 10) / 2, lines: number[][] = [];
    rows.forEach((r, i) => { const last = lines[lines.length - 1]; if (r.pair && last?.length === 1 && rows[last[0]].pair) last.push(i); else lines.push([i]); });
    lines.forEach((of, n) => of.forEach((i, k) => {
      const r = rows[i], y = y0 + n * h, two = of.length > 1, l = x + k * (half + 10), long = two ? half : w, c = r.dead ? PALE : INK, note = two ? undefined : r.note, on = this.deep && this.row === i;
      p.pic(on ? 'tab' : 'tab-dim', l - 10, y + 3, long + 16, h - 6, on ? 1 : 0.55); const b = note ? p.fit(l + 6, y, w * (r.label.length < 4 ? 0.2 : 0.46), h - 14, r.label, 27, c) : p.fit(l + long / 2 - 2, y, long - 8, h - 8, r.label, 25, c, { at: 1 }); b.y = y + h / 2 - 2; p.lay(b);
      if (note) { const q = p.fit(x + w - 8, y, w * (r.label.length < 4 ? 0.74 : 0.46), h - 14, note, 25, r.dead ? PALE : FAINT, { at: 2 }); q.y = b.y; p.lay(q); }
      p.zone(l - 10, y, long + 18, h, () => { if (this.deep && this.row === i) return; this.deep = true; this.row = i; s.hear('ui-move', 0.7); this.about(id); });
    }));
    const r = rows[this.deep ? this.row : 0], y = y0 + lines.length * h + 6, tell = [this.deep && r?.pair ? r.note : '', r?.tell].filter(Boolean).join('\n'); if (tell) p.fit(x, y, w, 576 - y, tell, 24, DARK);
    this.button(x, w, s.say(this.deep ? r?.does ?? 'nail' : 'choose'), this.deep && r?.dead);
  }
  /** Whether the hand is on the right page, and on which line of it. */
  private deep = false; private row = 0;
  private acts(id: string): { label: string; note?: string; /** The word on the slip that does it. */ does?: string; /** May lie beside another one. */ pair?: boolean; dead: boolean; tell?: string; to: () => Deeds | null }[] {
    const s = this.s, d = this.w.deeds, p = gear.improvePrice(d, id), n = (d.up[id] ?? 0) + 1, cost = p ? s.say('rivets', p.stuff, p.weight) : '', cut = gear.mayCut(d, id), un = cut || (d as gear.Cuts).cuts?.[id] ? s.say('cutUndo') : '', I = gear.tables().improve,
      short = p ? [p.stuff - (d.bag[I.item] ?? 0), p.weight - d.weight] : [0, 0], lack = [short[0] > 0 ? s.say('lackStud', short[0]) : '', short[1] > 0 ? s.say('lackWeight', short[1]) : ''].filter(Boolean).join('　'),
      // As he would strike with it in his hand; how he walks changes only if he holds it already.
      brings = (to: (q: gear.Cuts) => Partial<gear.Cuts>): string => { const a = gear.wear(d, 'right', id) as gear.Cuts; return weigh(s, a, { ...a, ...to(a) }, { walk: gear.wears(d, id), same: false }) + '\n'; }, up = (cut?: gear.Cut): string => brings((q) => ({ up: { ...q.up, [id]: n }, ...(cut ? { cuts: { ...q.cuts, [id]: cut } } : {}) }));
    return [{ label: p ? `+${n}` : s.say('full'), note: cost, dead: !gear.improve(d, id), tell: (p ? up() : '') + (lack || un), to: () => gear.improve(this.w.deeds, id) },
      ...(p && cut ? (['lead', 'hollow'] as const).map((c) => ({ label: s.say(c === 'lead' ? 'cutLead' : 'cutHollow', n), note: cost, pair: true, dead: !gear.improve(d, id, c), tell: up(c) + s.say(c === 'lead' ? 'cutLeadT' : 'cutHollowT'), to: () => gear.improve(this.w.deeds, id, c) })) : []),
      ...this.trade(id), { pair: true, label: s.say('undo'), note: s.say('weighing', '', I.undo), dead: !gear.undo(d, id), tell: (d.up[id] ? brings((q) => ({ up: { ...q.up, [id]: 0 }, cuts: {} })) : '') + un, to: () => gear.undo(this.w.deeds, id) }];
  }
  /** The work in the weapon he holds goes over to this one, and this one's to his; both are told as they would be then. */
  private trade(id: string): { label: string; note: string; does: string; pair: boolean; dead: boolean; tell: string; to: () => Deeds | null }[] {
    const s = this.s, d = this.w.deeds, now = d.worn.right; if (!now || now === id || !gear.tables().weapons[now]) return [];
    const then = gear.swap(d, now, id), of = (q: gear.Cuts, k: string): string => `+${q.up[k] ?? 0}${q.cuts?.[k] ? ' ' + s.say(q.cuts[k] === 'lead' ? 'isLead' : 'isHollow') : ''}`, line = (k: string): string => `${named(s, this.t, k)}  ${of(d, k)}${then ? ` → ${of(then, k)}` : ''}`;
    return [{ label: s.say('swap'), note: s.say('weighing', '', gear.tables().improve.swap), does: 'change', pair: true, dead: !then, tell: `${line(id)}\n${line(now)}`, to: () => gear.swap(this.w.deeds, now, id) }];
  }
  private work(id: string): void {
    if (!this.deep) { this.deep = true; this.row = 0; this.s.hear('ui-move'); this.about(id); return; }
    const d = this.acts(id)[this.row]?.to(); if (!d) return; this.w.deeds = d; this.w.changed(); this.s.hear('ui-coin'); this.did.changed(''); this.row = Math.min(this.row, this.acts(id).length - 1); const i = this.at - this.places.findIndex((p) => p.loose); this.open('smith', i);
  }
  mark(i: number, quiet = false): void { if (!quiet) this.deep = false; super.mark(i, quiet); }
  steer(dt: number): void {
    if (this.kind === 'smith' && this.deep) {
      const { input } = this.s.ctx, y = input.stick('move').y, id = this.list[this.page * this.cols * this.rows + this.at - this.places.findIndex((p) => p.loose)]?.id; this.wait -= dt;
      if (Math.abs(y) > 0.5) { if (this.wait <= 0 && id) { this.wait = 0.22; const n = this.acts(id).length; this.row = (this.row + (y > 0 ? -1 : 1) + n) % n; this.s.hear('ui-move', 0.7); this.about(id); } } else this.wait = 0;
      if (input.pressed('use')) this.press(); else if (input.pressed('menu') || (input.device === 'pad' && input.pressed('roll')) || input.stick('move').x < -0.6) { this.deep = false; if (id) this.about(id); }
      return;
    }
    super.steer(dt);
  }
  private wait = 0;
  /** Over the lower or the upper edge of the pictures lies the next page: a slip to press is of no use to keys and gamepads. */
  protected step(dx: number, dy: number): void {
    const per = this.cols * this.rows, pages = Math.ceil(this.list.length / per), n = this.places.findIndex((p) => p.loose), i = this.at - n, last = this.places.length - n - 1, row = (k: number): number => Math.floor(k / this.cols);
    if (this.kind === 'worn' || pages < 2 || n < 0 || i < 0 || !dy || row(i) !== (dy > 0 ? row(last) : 0)) { super.step(dx, dy); return; }
    this.page = (this.page + dy + pages) % pages; this.s.hear('ui-page'); this.open(this.kind, (i % this.cols) + (dy > 0 ? 0 : per - this.cols));
  }
}
