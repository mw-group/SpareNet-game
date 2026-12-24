// A game on the screen: whom to ask, with which card, over which corner, and the neighbour doing the same.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, SUITS } from './art';
import { Heap, L, Scene, type Game, type Mode } from './common';
import { copy, extras, left, moves, play, solve, stepsOf, think, walk, type Move, type Side, type State, type Walk } from './rules';
import { hear } from './sounds';
import { clamp, ease, easeBack, easeOut } from './stage';
import { PEOPLE, THINGS, type Word } from './words';
import { ending, ENDINGS, HOUSES, matPlaces, open, withMat } from './yards';

/** The yard lies between these heights. */
const TOP = 412, FOOT = -226;
type Dir = -1 | 0 | 1;
const DIRS: Dir[] = [0, -1, 1];

/** One guest: his picture, and the mark of one who was asked last. */
class Guest {
  readonly a: Actor; x: number; y: number; up = 0; lean = 0; gone = false; private t: number; private pose = ''; private nap = 0; private name: string; private table: Table;
  constructor(table: Table, side: Side, i: number, x: number, y: number) {
    const { s, k } = table, suit = side ? -1 : s.kept.suit; this.table = table; this.name = (side ? 'g' : 'm') + (i % 4) + (suit >= 0 ? '-' + SUITS[suit] : ''); this.x = x; this.y = y; this.t = i * 2.3 + side * 1.1; this.nap = 5 + ((i * 7 + side * 3) % 9);
    this.a = s.ctx.world.spawn({ x: x, y: y, image: s.art.get(this.name), size: { width: 110 * k, height: 130 * k }, layer: L.body, tags: [side ? 'hat' : 'scarf', (side ? 'g' : 'm') + i] });
  }
  tick(dt: number): void {
    const { k } = this.table; this.t += dt; this.nap -= dt; const yawn = this.nap < 0 && this.nap > -1.3 && !this.name.includes('-') ? '-yawn' : ''; if (this.nap < -1.3) this.nap = 9 + (this.t * 13) % 11; if (yawn !== this.pose && !this.gone) { this.pose = yawn; this.a.setImage(this.table.s.art.get(this.name + yawn)); }
    this.a.x = this.x; this.a.y = this.y + 17 * k + this.up; this.a.angle = this.lean; this.a.scaleY = this.gone ? this.a.scaleY : 1 + Math.sin(this.t * 1.7) * 0.012; this.a.layer = L.body + (TOP - this.y) / 100;
  }
}

class Table {
  readonly s: Scene; readonly g: Game; st: State; k = 1; private cs = 100; private guests: [Guest[], Guest[]] = [[], []]; private phase: 'wait' | 'mine' | 'busy' | 'mat' | 'over' = 'wait'; private who = -1; private card = 0; private dir: Dir | 9 = 9; private quick = false; private asked = 0;
  private yard = new Heap(); private marks = new Heap(); private hand = new Heap(); private bar = new Heap(); private tip = new Heap(); private sheet: Heap | null = null; private tipLeft = 0; private pushed = false; private held = false; private finger: Actor | null = null; private spots: { d: Dir; x: number; y: number; w: Walk }[] = []; private seen: Map<string, number> = new Map();

  constructor(s: Scene) {
    this.s = s; this.g = s.kept.game!; const { art, ctx } = s; s.pic(art.get('lane'), 0, 0, L.sky, { width: 720, height: 1280 }); this.st = this.g.st ? copy(this.g.st) : this.fresh();
    s.steer = false; s.onBack = () => this.pause(); s.onGround = (x, y) => this.press(x, y); ctx.platform.mayLeave(false); s.each((dt) => this.tick(dt)); s.warm(['spot', 'print', 'shoe', 'lost', 'scarf', 'hat', 'win-0', 'win-1', `who-${this.g.n % 16}-sleep`, ...[0, 1, 2, 3].flatMap((i) => [`g${i}-yawn`, `m${i}-yawn`])]); void this.begin();
  }
  private get alone(): boolean { return this.g.mode !== 'duo'; }
  /** The very first game shows one thing after the other. */
  private get easy(): boolean { return this.g.mode === 'house' && this.g.n === 0 && !this.s.kept.won[0]; }
  private fresh(): State { const { g, s } = this; return g.mode === 'end' ? ending(g.n) : open(g.n, g.mode === 'second' ? 1 : g.mode === 'duo' ? s.kept.duoFirst as Side : 0); }
  private X(p: number): number { return (p % this.st.yard.w - (this.st.yard.w - 1) / 2) * this.cs; }
  private Y(p: number): number { return (TOP + FOOT) / 2 + ((this.st.yard.h - 1) / 2 - Math.floor(p / this.st.yard.w)) * this.cs; }

  // ───────── the yard ─────────

  private async begin(): Promise<void> {
    const { s, g } = this, { ctx } = s; this.lay(); ctx.platform.event('level_start', { level: g.n + 1, mode: g.mode });
    if (g.mode === 'house' || g.mode === 'second') { if (!g.st && !this.easy) { await this.knock(); } } else if (g.mode === 'end') this.say('endIs');
    if (!g.st) this.keep(); await s.wait(0.35);
    if (g.mode === 'house' && g.n) { if (g.n > 2 && s.tell('is-mat')) this.say('mat'); else if (this.st.yard.floor.includes('#') && s.tell('is-pot')) this.say('pot'); else if (s.tell('is-slant')) this.say('slant'); }
    void this.turn();
  }
  private lay(): void {
    const { s, yard, st } = this, { art } = s, { w, h, floor } = st.yard; yard.clear(); for (const side of this.guests) for (const v of side) v.a.kill(); this.cs = Math.min(150, 660 / w, (TOP - FOOT) / h); this.k = this.cs / 104; const { cs, k } = this, wide = w * cs, top = this.Y(0) + cs / 2, low = this.Y(w * h - 1) - cs / 2;
    for (let p = 0; p < w * h; p++) { const x = this.X(p), y = this.Y(p); yard.add(s.pic(art.get('tile-' + (p % w + Math.floor(p / w)) % 2), x, y, L.floor, { width: cs, height: cs })); if (floor[p] === '~') yard.add(s.pic(art.get('mat'), x, y, L.floor + 1, { width: cs, height: cs })); if (floor[p] === '#') yard.add(s.pic(art.get('pot'), x, y + 12 * k, L.body + (TOP - y) / 100, { width: 92 * k, height: 110 * k })); }
    for (const y of [top + 11, low - 11]) yard.add(s.pic(art.get('gate'), 0, y, L.floor + 1, { width: wide, height: 20 }));
    this.guests = [0, 1].map((side) => st.at[side].map((p, i) => { const v = new Guest(this, side as Side, i, p < 0 ? 0 : this.X(p), p < 0 ? 0 : this.Y(p)); if (p < 0) { v.gone = true; v.a.visible = false; } return v; })) as [Guest[], Guest[]];
  }
  private keep(): void { this.g.st = copy(this.st); this.s.save(); }

  // ───────── before the game: the neighbour at the window ─────────

  private knock(): Promise<void> {
    const { s, g } = this, { art, kept } = s, who = PEOPLE[g.n], own = kept.own; hear(s.ctx, 'bell', { volume: 0.35 });
    return new Promise((done) => {
      s.deep = 1; const h = this.sheet = new Heap(), top = L.sheet; h.add(s.veil(0.72)); const hang = 90; h.add(s.pic(art.get('win-1'), 0, 330 + hang, top, { width: 330, height: 412 })); h.add(s.pic(art.get('who-' + g.n), 0, 300 + hang, top + 1, { width: 264, height: 299 }));
      h.add(s.plate('paper', 0, 46 + hang, 660, 236, top + 2)); h.add(s.text(0, 128 + hang, s.line(who.name), 28, C.wine, top + 3)); h.add(s.text(0, 40 + hang, s.wrapped(s.line(g.mode === 'second' && kept.second[g.n] ? who.again : who.hello), 38, 590), 38, C.ink, top + 3));
      let pick = own.includes(kept.thing) ? kept.thing : ''; const row = new Heap(), all = own.length ? ['', ...own] : [];
      const draw = (): void => {
        row.clear(); if (!all.length) return; row.add(s.text(0, -112, s.word('bring'), 28, C.cream, top + 1)); all.forEach((t, i) => { const x = (i - (all.length - 1) / 2) * 164; row.add(s.button({ x: x, y: -206, w: 148, h: 140, kind: pick === t ? 'main' : 'button', icon: t ? art.get(t) : art.get('bell'), iconSize: 104, layer: top + 1, tag: 'bring-' + (t || 'none'), go: () => { pick = t; draw(); s.lead('begin'); } })); });
        const text = pick ? `${s.line(THINGS[pick].name)}: ${s.line(THINGS[pick].text)}` : s.word(kept.bells[g.n] || g.mode === 'second' ? 'none' : 'noneIs'); for (const a of s.tag(0, -334, text, 27, top + 1, 'dark', 670)) row.add(a);
      };
      draw(); s.onBack = () => s.ctx.goto('street'); h.add(s.button({ x: 0, y: all.length ? -480 : -250, w: 440, h: 128, label: s.word('start'), size: 48, kind: 'main', layer: top + 1, tag: 'begin', go: () => {
        row.clear(); this.shut(); s.onBack = () => this.pause(); kept.thing = pick; g.bare = !pick; g.thing = pick; s.save(); if (pick !== 'own') { done(); return; }
        g.thing = ''; this.phase = 'mat'; this.say('putMat'); for (const p of matPlaces(this.st)) { const m = this.marks.add(s.ctx.world.spawn({ x: this.X(p), y: this.Y(p), image: art.get('ask'), size: { width: this.cs, height: this.cs }, layer: L.mark, tags: ['place'] })); m.alpha = 0.9; } this.at = matPlaces(this.st)[0]; this.placed = done; this.ghost();
      } })); s.lead('begin');
    });
  }
  /** The own mat before the game: a place, and what to do when it lies. */
  private at = -1; private placed: (() => void) | null = null; private shadow: Actor | null = null;
  private ghost(): void { this.shadow?.kill(); this.shadow = this.s.pic(this.s.art.get('mat'), this.X(this.at), this.Y(this.at), L.floor + 2, { width: this.cs, height: this.cs }); this.shadow.alpha = 0.6; }
  private putMat(p: number): void { if (!matPlaces(this.st).includes(p)) return; this.shadow?.kill(); this.shadow = null; this.marks.clear(); this.st = withMat(this.st, p); this.phase = 'wait'; hear(this.s.ctx, 'mat', { volume: 0.6 }); this.tip.clear(); this.lay(); const go = this.placed; this.placed = null; go?.(); }

  // ───────── words, bars ─────────

  private say(w: Word, n: string | number = '', m: string | number = '', kind = 'paper'): void { this.tip.clear(); for (const a of this.s.tag(0, -306, this.s.word(w, n, m), 29, L.tip, kind, 690)) this.tip.add(a); this.tipLeft = 6; }
  private speak(text: string): void {
    const { s } = this, t = s.wrapped(text, 28, 500), h = Math.max(88, t.split('\n').length * 38 + 26); this.tip.clear(); this.tip.add(s.plate('paper', 0, -306, 690, h, L.tip)); this.tip.add(s.pic(s.art.get('who-' + this.face), -286, -298, L.tip + 1, { width: 84, height: 95 })); this.tip.add(s.text(44, -305, t, 28, C.ink, L.tip + 1)); this.tipLeft = 5; hear(s.ctx, 'talk' + s.ctx.random.int(1, 3), { volume: 0.22, rate: 0.8 + (this.face * 5 % 8) / 10 });
  }
  private get face(): number { return this.g.mode === 'end' ? 15 : this.g.n; }
  private top(): void {
    const { s, bar, st, g } = this, { art } = s, duo = g.mode === 'duo'; bar.clear(); bar.add(s.button({ x: -306, y: 588, w: 84, h: 80, icon: art.get('bars'), iconSize: 44, layer: L.hud, tag: 'pause', go: () => this.pause() })); bar.add(s.sign(-246, 588, g.mode === 'end' ? `${s.word('ends')} ${g.n + 1}/${ENDINGS}` : s.line(PEOPLE[g.n].yard), 38, C.cream, L.hud, { align: 'left' }));
    if (this.easy && this.asked < 1) return;
    // The neighbour's side: what is still in his hand, and how far his guests have to go. The same for the player below.
    for (const side of [1, 0] as Side[]) {
      const y = side ? 494 : -588, n = left(st, side), on = duo && st.turn === side; bar.add(s.plate(on ? 'main' : side ? 'theirs' : 'mine', side ? 0 : -186, y, side ? 696 : 324, 92, L.hud)); const x = side ? -218 : -308, ink = on ? C.ink : C.cream; if (side) { if (duo) bar.add(s.pic(art.get('hat'), -300, y, L.hud + 1, { width: 74, height: 74 })); else bar.add(s.pic(art.get('who-' + this.face), -300, y + 8, L.hud + 1, { width: 96, height: 109 })); } bar.add(s.pic(art.get(side ? 'hat' : 'scarf'), duo && side ? -230 : x + (side ? 0 : 0), y, L.hud + 1, { width: 62, height: 62 })); bar.add(s.text(x + 42, y, s.word('left', n), 31, n <= 3 ? on ? C.wine : C.must : ink, L.hud + 1, { align: 'left' }));
      if (side && (!duo || st.turn === 0)) st.hand[1].forEach((c, i) => { const cx = 312 - (st.hand[1].length - 1 - i) * 64; bar.add(s.plate('card', cx, y, 56, 72, L.hud + 1)); bar.add(s.sign(cx, y, String(c), 42, C.wine, L.hud + 2)); });
    }
    if (duo && st.turn) st.hand[0].forEach((c, i) => { const cx = 60 + i * 64; bar.add(s.plate('card', cx, -588, 56, 72, L.hud + 1)); bar.add(s.sign(cx, -588, String(c), 42, C.deep, L.hud + 2)); });
    if (g.thing && this.phase === 'mine') bar.add(s.button({ x: 108, y: -588, w: 108, h: 92, icon: art.get(g.thing), iconSize: 80, kind: this.quick ? 'main' : 'button', layer: L.hud, tag: 'thing', go: () => this.pocket() }));
    if (this.alone && g.mode !== 'end' && !this.easy && this.phase === 'mine' && g.past.length && g.backs > 0) { bar.add(s.button({ x: 268, y: -588, w: 160, h: 92, icon: art.get('undo'), iconSize: 60, label: String(g.backs), size: 40, layer: L.hud, tag: 'undo', go: () => this.back() })); }
  }
  private cards(): void {
    const { s, hand, st } = this, { art } = s; hand.clear(); if (this.phase !== 'mine' || this.easy && this.asked < 1 && this.who < 0) return; const deck = st.yard.deck, mine = [...st.hand[st.turn]], big = Math.max(...mine), step = Math.min(160, 680 / deck.length); let was = -1;
    // Played cards leave an empty place, so that one sees what comes back.
    deck.forEach((c, i) => {
      const x = (i - (deck.length - 1) / 2) * step, at = mine.indexOf(c), here = at >= 0; if (here) mine.splice(at, 1); if (!here) { hand.add(s.plate('none', x, -440, 132, 132, L.hud - 2)).alpha = 0.6; return; } const twin = c === was; was = c; if (this.quick && c !== big) return; const on = c === this.card && !twin, y = on ? -426 : -440;
      hand.add(s.button({ x: x, y: y, w: 136, h: 150, kind: on ? 'up' : 'card', layer: L.hud, tag: 'card' + c, go: () => { this.card = c; hear(s.ctx, 'card', { volume: 0.4 }); this.cards(); this.aim(); } })); hand.add(s.sign(x, y + 18, String(this.quick ? 1 : c), 82, C.ink, L.hud + 2)); for (let j = 0; j < (this.quick ? 1 : c); j++) hand.add(s.pic(art.get('shoe'), x + (j - ((this.quick ? 1 : c) - 1) / 2) * 27, y - 48, L.hud + 2, { width: 34, height: 34 }));
    });
  }

  // ───────── a turn ─────────

  private async turn(): Promise<void> {
    const { s, g } = this, { st } = this; this.who = -1; this.dir = 9; this.quick = false; this.marks.clear(); this.keep(); if (st.won >= 0) { await this.over(); return; }
    const all = moves(st); if (!all.length) { this.phase = 'busy'; this.top(); this.cards(); await s.wait(0.4); this.say(st.turn && this.alone ? 'stuckT' : 'stuck'); await s.wait(1.6); this.st = play(st, null); void this.turn(); return; }
    if (st.turn && this.alone) { this.phase = 'busy'; this.top(); this.cards(); await s.wait(0.55); await this.act(this.answer(all)); return; }
    this.phase = 'mine'; const hand = st.hand[st.turn]; if (!hand.includes(this.card)) this.card = this.easy ? hand[hand.length - 1] : hand[0]; this.top(); this.cards(); this.aim(); this.hint();
  }
  /** What the neighbour does. In an ending he makes no mistake and holds out as long as he can. */
  private answer(all: Move[]): Move {
    const { st, g, s } = this, r = s.ctx.random; if (g.mode === 'end') { let best = all[0], b = -1e9; for (const m of all) { const v = -solve(play(st, m), this.seen), w = v > 0 ? 1000 - v : -v; if (w > b) { b = w; best = m; } } return best; }
    const h = HOUSES[g.n]; return r.next() < h.slips ? r.pick(all) : think(st, h.sees, r.next())!;
  }
  private hint(): void {
    const { s, g, st } = this, { told } = s.kept; if (!this.alone) { this.say(st.turn ? 'duoTheirs' : 'duoMine', '', '', 'dark'); return; } if (g.mode === 'end') return;
    if (!told.includes('first')) { this.say(s.ctx.input.device === 'touch' ? 'first' : 'first'); const v = this.guests[1][1]; this.finger = s.pic(s.art.get('finger'), v.x + 34, v.y - 60, L.top, { width: 84, height: 103 }); let t = 0; const f = this.finger; s.each((dt) => { t += dt; f.y = v.y - 62 - Math.abs(Math.sin(t * 2.2)) * 16; }, () => f.alive); return; }
    if (this.asked > 0 && s.tell('aim')) { this.say('aim'); return; } if (this.asked > 1 && s.tell('empty')) { this.say('empty'); return; } if (this.asked > 2 && s.ctx.input.device !== 'touch' && s.tell('keys')) { this.say('keys'); return; } if (st.last[0] >= 0 && st.at[1][st.last[0]] >= 0 && g.n > 0 && s.tell('twice')) this.say('twice');
  }
  /** The three ways the chosen guest can go with the chosen card. */
  private aim(): void {
    const { s, marks, st, cs, k } = this, { art } = s, other = (1 - st.turn) as Side; marks.clear(); this.spots = []; if (this.phase !== 'mine') return; const last = st.last[st.turn];
    this.guests[other].forEach((v, i) => {
      if (v.gone) return; if (i === last) { const y = v.y + 78 * k; marks.add(s.plate('main', v.x + 34 * k, y, 60, 42, L.num)); marks.add(s.text(v.x + 34 * k, y, '+1', 30, C.ink, L.num + 1)); }
      if (i !== this.who && DIRS.every((d) => !walk(st, other, i, 1, d).path.length)) return; const m = marks.add(s.pic(art.get('ask'), v.x, v.y, L.mark, { width: cs, height: cs })); m.alpha = this.who < 0 ? 0.95 : i === this.who ? 1 : 0.35; if (i === this.who) { const b = marks.add(s.box(v.x, v.y, cs * 0.9, cs * 0.9, C.must, L.mark - 1, 8)); b.alpha = 0.35; }
    });
    if (this.who < 0) return; const steps = stepsOf(st, { who: this.who, card: this.card, dir: 0, quick: this.quick });
    for (const d of DIRS) {
      const w = walk(st, other, this.who, steps, d); if (!w.path.length) continue; const end = w.path[w.path.length - 1], col = end < 0 ? w.path.length > 1 ? w.path[w.path.length - 2] : st.at[other][this.who] : end, x = this.X(col), y = end >= 0 ? this.Y(end) : other ? this.Y(st.yard.w * (st.yard.h - 1)) - cs / 2 - 14 : this.Y(0) + cs / 2 + 14, on = this.dir === d; this.spots.push({ d: d, x: x, y: y, w: w });
      for (const p of w.path.slice(0, -1)) marks.add(s.pic(art.get('print'), this.X(p) - cs * 0.3, this.Y(p) - cs * 0.28, L.mark + 1, { width: 34 * k, height: 34 * k })); const hgt = end < 0 ? 62 : cs * 0.96, sp = marks.add(s.ctx.world.spawn({ x: x, y: y, image: art.get('spot'), size: { width: cs * 0.96, height: hgt }, layer: end < 0 ? L.num : L.mark + 2, tags: ['go', 'go' + d] })); void s.run(0.16, (q) => { if (sp.alive) sp.scaleX = sp.scaleY = 0.7 + 0.3 * easeBack(q); }); if (on) marks.add(s.box(x, y, cs * 1.04, hgt + 8, C.cream, sp.layer - 0.5, 10));
      // Steps he will really take, and steps that come to nothing.
      const n = w.path.length, lay = sp.layer + 1, z = Math.max(38, cs * 0.34), two = w.lost > 0 && end >= 0, y1 = two ? y + cs * 0.2 : y; marks.add(s.pic(art.get('shoe'), x - cs * 0.17, y1, lay, { width: z, height: z })); marks.add(s.text(x + cs * 0.2, y1, String(n), Math.max(34, cs * 0.34), C.ink, lay)); if (two) { marks.add(s.pic(art.get('lost'), x - cs * 0.17, y - cs * 0.2, lay, { width: z, height: z })); marks.add(s.text(x + cs * 0.2, y - cs * 0.2, String(w.lost), Math.max(34, cs * 0.34), C.wine, lay)); }
    }
    const at = this.spots.find((v) => v.d === this.dir); if (at) this.say(at.w.lost ? 'walks' : 'walks0', at.w.path.length, at.w.lost, 'dark');
  }
  private choose(i: number): void { const { s } = this; this.who = i; this.dir = 9; this.finger?.kill(); this.finger = null; hear(s.ctx, 'tap', { volume: 0.5 }); this.cards(); this.aim(); if (!this.spots.length) { this.say('blocked'); return; } if (s.kept.told.includes('first')) return; s.tell('first'); this.say('place'); const v = this.spots[0], f = this.finger = s.pic(s.art.get('finger'), v.x + 26, v.y - 60, L.top, { width: 84, height: 103 }); let t = 0; s.each((dt) => { t += dt; f.y = v.y - 66 - Math.abs(Math.sin(t * 2.2)) * 16; }, () => f.alive); }
  private go(d: Dir): void { if (this.phase !== 'mine' || this.who < 0) return; const m: Move = { who: this.who, card: this.card, dir: d, ...(this.quick ? { quick: true } : {}) }, { g } = this; if (this.alone) { g.past.push({ st: copy(this.st), thing: g.thing, wasted: g.wasted }); if (g.past.length > 3) g.past.shift(); } if (this.quick) g.thing = ''; void this.act(m); }
  private pocket(): void {
    const { s, g, st } = this; if (this.phase !== 'mine' || !g.thing) return; if (s.tell('use-' + g.thing)) { const v = THINGS[g.thing]; this.tip.clear(); for (const a of s.tag(0, -306, s.line(v.text), 28, L.tip, 'paper', 690)) this.tip.add(a); this.tipLeft = 6; if (g.thing === 'tea') return; }
    if (g.thing === 'quick') { this.quick = !this.quick; this.card = this.quick ? Math.max(...st.hand[0]) : st.hand[0][0]; hear(s.ctx, 'card', { volume: 0.4 }); this.top(); this.cards(); this.aim(); return; } g.past.push({ st: copy(st), thing: g.thing, wasted: g.wasted }); if (g.past.length > 3) g.past.shift(); g.thing = ''; void this.act(extras(st, 'tea')[0]);
  }
  private back(): void { const { g, s } = this, v = g.past.pop(); if (!v || g.backs < 1) { hear(s.ctx, 'nope', { volume: 0.4 }); return; } g.backs--; this.st = copy(v.st); g.thing = v.thing; g.wasted = v.wasted; hear(s.ctx, 'undo', { volume: 0.5 }); this.tip.clear(); this.lay(); void this.turn(); }

  /** Carries a move out, step by step. */
  private async act(m: Move): Promise<void> {
    const { s, g, st, k } = this, { ctx } = s, me = st.turn, other = (1 - me) as Side; this.phase = 'busy'; this.finger?.kill(); this.finger = null; this.marks.clear(); this.hand.clear(); if (this.tipLeft < 4.5) this.tip.clear();
    if (m.tea) { hear(ctx, 'tea', { volume: 0.6 }); const cups = this.guests[other].filter((v) => !v.gone).map((v) => s.pic(s.art.get('tea'), v.x, v.y + 80 * k, L.num, { width: 60 * k, height: 60 * k })); await s.run(0.4, (q) => { for (const c of cups) c.scaleX = c.scaleY = easeBack(q); }); await s.wait(0.9); for (const c of cups) c.kill(); this.st = play(st, m); this.top(); void this.turn(); return; }
    const w = walk(st, other, m.who, stepsOf(st, m), m.dir), v = this.guests[other][m.who];
    // The neighbour's card comes down to the guest it is meant for.
    if (me && this.alone) { const a = s.plate('card', 280, 494, 72, 92, L.air + 20), b = s.sign(280, 494, String(m.card), 52, C.wine, L.air + 21), to = [v.x + (v.x > 200 ? -70 : 70) * k, v.y + 46 * k]; hear(ctx, 'card', { volume: 0.4 }); await s.run(0.38, (q) => { for (const o of [a, b]) { o.x = 280 + (to[0] - 280) * ease(q); o.y = 494 + (to[1] - 494) * ease(q); } }); await s.wait(0.3); a.kill(); b.kill(); }
    let i = 0; for (const p of w.path) {
      const x0 = v.x, y0 = v.y, out = p < 0, x1 = out ? v.x : this.X(p), y1 = out ? v.y + (other ? -1 : 1) * this.cs * 0.72 : this.Y(p), side = i++ % 2 ? 1 : -1; hear(ctx, 'step' + (1 + i % 3), { volume: 0.4 }); if (out) v.gone = true;
      await s.run(0.23, (q) => { v.x = x0 + (x1 - x0) * ease(q); v.y = y0 + (y1 - y0) * ease(q); v.up = Math.sin(q * Math.PI) * 13 * k; v.lean = side * 5 * Math.sin(q * Math.PI); if (out) { v.a.alpha = 1 - q; v.a.scaleX = v.a.scaleY = 1 - 0.35 * q; } });
    }
    if (v.gone) { v.a.visible = false; hear(ctx, 'door', { volume: 0.5 }); } else if (w.why === 'mat') hear(ctx, 'mat', { volume: 0.5 });
    if (w.lost) { hear(ctx, w.why === 'mat' ? 'mat' : 'block', { volume: 0.35 }); if (!me && this.alone || !this.alone) hear(ctx, 'laugh' + ctx.random.int(1, 3), { volume: 0.25 }); if (!me) g.wasted += w.lost; const y = v.y + 82 * k, a = s.pic(s.art.get('lost'), v.x - 24, y, L.num, { width: 58, height: 58 }), b = s.text(v.x + 26, y, String(w.lost), 46, C.cream, L.num, { line: C.night, width: 9 }); void s.run(1.1, (q) => { a.y = b.y = y + 26 * easeOut(q); a.alpha = b.alpha = q > 0.7 ? (1 - q) / 0.3 : 1; }).then(() => { a.kill(); b.kill(); }); await s.run(0.34, (q) => { v.lean = Math.sin(q * Math.PI) * 6; }); }
    this.st = play(st, m); if (!me) this.asked++; this.top(); await s.wait(0.12); const { told } = s.kept;
    if (g.mode === 'end' && !me && this.st.won < 0) { await s.wait(0.05); if (solve(this.st, this.seen) > 0) { this.wrong(); return; } }
    if (!me && w.lost && this.alone && g.mode !== 'end') { if (!told.includes('lostStep')) { s.tell('lostStep'); this.say('lostStep'); await s.wait(1.4); } else if (w.lost > 1 && ctx.random.chance(0.4)) { this.speak(s.line(PEOPLE[g.n].waste)); await s.wait(0.9); } } void this.turn();
  }

  // ───────── the player's hand ─────────

  private press(x: number, y: number): void {
    const { st, s, cs } = this; if (s.deep) return; const c = Math.round(x / cs + (st.yard.w - 1) / 2), r = Math.round((st.yard.h - 1) / 2 + ((TOP + FOOT) / 2 - y) / cs), p = c < 0 || r < 0 || c >= st.yard.w || r >= st.yard.h ? -1 : r * st.yard.w + c; if (this.phase === 'mat') { if (p >= 0) this.putMat(p); return; } if (this.phase !== 'mine') return;
    const to = this.spots.find((v) => Math.abs(v.x - x) < cs / 2 && Math.abs(v.y - y) < (v.w.path[v.w.path.length - 1] < 0 ? 44 : cs / 2)); if (to) { this.go(to.d); return; } if (p < 0) return; const other = (1 - st.turn) as Side, i = st.at[other].indexOf(p); if (i >= 0) { this.held = true; if (i !== this.who) this.choose(i); else { this.who = -1; this.aim(); } return; }
    const own = st.at[st.turn].indexOf(p); if (own >= 0) { hear(s.ctx, 'nope', { volume: 0.4 }); if (this.finger) { s.tell('own'); } this.say('own'); const v = this.guests[st.turn][own]; void s.run(0.9, (q) => { v.lean = Math.sin(q * Math.PI * 2) * 6; }); }
  }
  private tick(dt: number): void {
    for (const side of this.guests) for (const v of side) v.tick(dt); if (this.tipLeft > 0 && !this.s.deep) { this.tipLeft -= dt; if (this.tipLeft <= 0 && this.s.kept.told.includes('first')) this.tip.clear(); } const { input } = this.s.ctx, v = input.stick('move'), dx = Math.abs(v.x) > 0.6 ? Math.sign(v.x) : 0, dy = Math.abs(v.y) > 0.6 && !dx ? Math.sign(v.y) : 0, on = !!(dx || dy), fresh = on && !this.pushed; this.pushed = on; if (this.s.deep) return;
    if (this.phase === 'mat') { const all = matPlaces(this.st); if (fresh && dx) { this.at = all[(all.indexOf(this.at) + dx + all.length) % all.length]; hear(this.s.ctx, 'move', { volume: 0.35 }); this.ghost(); } if (input.pressed('use')) this.putMat(this.at); return; } if (this.phase !== 'mine') return;
    // Drawn from the guest to a square: the finger comes up there.
    if (this.held && !input.pointer.down) { this.held = false; const { x, y } = input.pointer, to = this.spots.find((o) => Math.abs(o.x - x) < this.cs / 2 && Math.abs(o.y - y) < this.cs / 2); if (to) { this.go(to.d); return; } }
    if (fresh && dx) this.shift(dx); if (fresh && dy) { const all = [...new Set(this.st.hand[this.st.turn])].sort(); if (!this.quick && all.length > 1) { this.card = all[(all.indexOf(this.card) + dy + all.length) % all.length]; hear(this.s.ctx, 'card', { volume: 0.4 }); this.cards(); this.aim(); this.first(); } } if (input.pressed('next')) this.first(1); if (input.pressed('undo')) { if (this.alone && this.g.mode !== 'end' && !this.easy) this.back(); } if (input.pressed('pocket')) this.pocket(); if (input.pressed('use')) { if (this.who < 0) this.shift(1); else if (this.dir === 9) this.first(); else this.go(this.dir); }
  }
  /** Keys: the next guest who can walk, from left to right. */
  private shift(dx: number): void { const { st } = this, other = (1 - st.turn) as Side, all = st.at[other].map((p, i) => ({ p: p, i: i })).filter((v) => v.p >= 0 && DIRS.some((d) => walk(st, other, v.i, 1, d).path.length)).sort((a, b) => a.p % st.yard.w - b.p % st.yard.w || a.p - b.p); if (!all.length) return; const j = all.findIndex((v) => v.i === this.who); this.choose(all[j < 0 ? dx > 0 ? 0 : all.length - 1 : (j + dx + all.length) % all.length].i); this.first(); }
  private first(by = 0): void { if (!this.spots.length) return; const all = [...this.spots].sort((a, b) => a.d - b.d), j = all.findIndex((v) => v.d === this.dir); this.dir = (j < 0 ? this.spots[0] : all[(j + by) % all.length]).d; hear(this.s.ctx, 'move', { volume: 0.35 }); this.aim(); }

  // ───────── sheets ─────────

  private shut(): void { this.sheet?.clear(); this.sheet = null; this.s.deep = 0; }
  private pause(): void {
    const { s, g } = this; if (s.deep || this.phase !== 'mine') return; s.deep = 1; const h = this.sheet = new Heap(), top = L.sheet; h.add(s.veil(0.7)); h.add(s.plate('paper', 0, 20, 560, 560, top)); h.add(s.sign(0, 210, s.word('pause'), 54, C.ink, top + 1)); s.ctx.platform.mayLeave(true); const close = (): void => { this.shut(); s.onBack = () => this.pause(); s.ctx.platform.mayLeave(false); }; s.onBack = close;
    h.add(s.button({ x: 0, y: 92, w: 440, h: 116, label: s.word('back'), size: 42, kind: 'main', layer: top + 1, tag: 'back', go: close })); h.add(s.button({ x: 0, y: -40, w: 440, h: 100, label: s.word('again'), size: 34, layer: top + 1, tag: 'again', go: () => set(s, g.mode, g.n) })); h.add(s.button({ x: 0, y: -160, w: 440, h: 100, label: s.word('leave'), size: 34, layer: top + 1, tag: 'leave', go: () => s.ctx.goto(g.mode === 'end' ? 'ends' : 'street') })); s.lead('back');
  }
  /** In an ending: the neighbour would win from here. */
  private wrong(): void { const { s } = this; hear(s.ctx, 'nope', { volume: 0.5 }); this.phase = 'over'; this.speak(s.word('endNo')); this.tipLeft = 1e9; this.hand.add(s.button({ x: 0, y: -450, w: 400, h: 116, label: s.word('think'), size: 40, kind: 'main', layer: L.hud, tag: 'think', go: () => set(s, 'end', this.g.n) })); s.steer = true; s.lead('think'); s.onBack = () => s.ctx.goto('ends'); }

  private async over(): Promise<void> {
    const { s, g, st } = this, { ctx, kept, art } = s, won = st.won === 0, n = g.n; this.phase = 'over'; this.tip.clear(); this.hand.clear(); this.bar.clear(); let gain = 0, bell = false; kept.game = null;
    if (g.mode === 'house') { if (won) { gain = kept.won[n] ? 1 : 3; kept.won[n] = true; if (g.bare && !kept.bells[n]) { kept.bells[n] = true; bell = n > 0; } } else gain = 1; } if (g.mode === 'second') { gain = won && !kept.second[n] ? 2 : 1; if (won) kept.second[n] = true; } if (g.mode === 'end' && won && !kept.ends[n]) { kept.ends[n] = true; gain = 1; } if (g.mode === 'duo') kept.duoFirst = 1 - kept.duoFirst; kept.cakes += gain; s.save(); ctx.platform.event('level_end', { level: n + 1, won: won, mode: g.mode }); if (!won && g.mode === 'house') ctx.platform.event('game_over', { won: false });
    // One lamp goes out, and then the two windows are seen side by side.
    hear(ctx, 'lamp', { volume: 0.5 }); const v = s.veil(0); await s.run(0.7, (q) => { v.alpha = 0.86 * ease(q); }); hear(ctx, won || !this.alone ? 'won' : 'lost', { volume: 0.55 }); s.deep = 1; const top = L.sheet, duo = g.mode === 'duo', f = this.face, mineDark = won, y = 300;
    s.pic(art.get(mineDark ? 'win-0' : 'win-1'), -170, y, top, { width: 292, height: 365 }); s.pic(art.get(won ? 'win-1' : 'win-0'), 170, y, top, { width: 292, height: 365 }); s.pic(art.get('scarf'), -170, y - 218, top + 2, { width: 92, height: 92 }); if (!mineDark) { s.pic(art.get('tea'), -170, y - 60, top + 1, { width: 170, height: 170 }); } if (duo) { s.pic(art.get('hat'), 170, y - 218, top + 2, { width: 92, height: 92 }); if (won) s.pic(art.get('tea'), 170, y - 60, top + 1, { width: 170, height: 170 }); } else { s.pic(art.get('who-' + f + (won ? '' : '-sleep')), 170, y - 24, top + 1, { width: 230, height: 261 }); if (won) s.pic(art.get('tea'), 262, y - 146, top + 2, { width: 92, height: 92 }); }
    const big = s.sign(0, 14, s.word(duo ? won ? 'duoWonM' : 'duoWonT' : won ? 'won' : 'lost'), duo ? s.lang === 'en' ? 32 : 36 : 78, C.must, top + 2); void s.run(0.4, (q) => { big.scaleX = big.scaleY = 0.8 + 0.2 * easeBack(q); }); s.text(0, -66, duo ? '' : s.word(won ? g.mode === 'end' ? 'endYes' : 'wonIs' : 'lostIs', g.wasted), 31, C.cream, top + 2);
    if (this.alone && g.mode !== 'end') { const p = PEOPLE[n], t = s.wrapped(s.line(g.mode === 'second' && won ? p.again : won ? p.loses : p.wins), 32, 580); s.plate('paper', 0, -180, 660, t.split('\n').length * 44 + 52, top + 1); s.text(0, -180, t, 32, C.ink, top + 2); }
    if (gain) { const x = bell ? -230 : -40; s.pic(art.get('sweet'), x, -308, top + 2, { width: 84, height: 84 }); s.text(x + 76, -308, '+' + gain, 44, C.cream, top + 2); if (bell) { s.pic(art.get('bell'), -60, -308, top + 2, { width: 84, height: 84 }); s.text(-8, -308, s.wrapped(s.word('bellGot'), 24, 330), 24, C.cream, top + 2, { align: 'left' }); } }
    if (!kept.told.includes('pantry') && kept.cakes >= 5 && g.mode === 'house') { s.tell('pantry'); }
    const last = g.mode === 'house' && won && kept.won.filter(Boolean).length === 16 && !kept.ended, more = won && !duo && (g.mode === 'end' ? n + 1 < ENDINGS : n < 15), home = g.mode === 'end' ? 'ends' : 'street'; if (last) { s.button({ x: 0, y: -450, w: 460, h: 128, label: s.word('back'), size: 46, kind: 'main', layer: top + 2, tag: 'next', go: () => ctx.goto('end') }); s.lead('next'); return; }
    s.button({ x: 0, y: -430, w: 460, h: 124, label: s.word(more ? g.mode === 'end' ? 'nextEnd' : 'next' : won && !duo ? 'toStreet' : 'retry'), size: 46, kind: 'main', layer: top + 2, tag: 'next', go: () => { if (won && !duo && !more) ctx.goto(home); else set(s, g.mode, more ? n + 1 : n); } }); const can = kept.cakes >= 5 && kept.own.length < 3 && this.alone; if (!(won && !more) || duo) s.button({ x: can ? -122 : 0, y: -560, w: can ? 230 : 300, h: 92, label: s.word('toStreet'), size: 28, layer: top + 2, tag: 'home', go: () => ctx.goto(home) }); if (can) s.button({ x: 122, y: -560, w: 230, h: 92, label: s.word('pantry'), icon: art.get('sweet'), size: 28, layer: top + 2, tag: 'pantry', go: () => ctx.goto('pantry') }); s.lead('next'); s.onBack = () => ctx.goto(home);
  }
}

/** Opens a new game and goes there. */
export function set(s: Scene, mode: Mode, n: number, go = true): void { s.kept.game = { mode: mode, n: n, thing: '', bare: true, backs: 3, wasted: 0, st: null, past: [] }; s.save(); if (go) s.ctx.goto('game'); }
export function game(ctx: Ctx): void { const s = new Scene(ctx, 'evening'); if (!s.kept.game) set(s, 'house', clamp(s.kept.won.filter(Boolean).length, 0, 15), false); void new Table(s); }
