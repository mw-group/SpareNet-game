// The rules without any picture: bars, rope passes, cards, tricks, points, and how the computer's children jump and turn.
// Time is counted in beats of the song. A jump, a duck, a trick or a card is a small piece of data with the beat it happened at,
// so another machine could send the same data later.

export type Kind = 'J' | 'D';
export interface Pass { at: number; kind: Kind }
export interface Card { id: string; pt: number; hard: number; bars: number; pass: [number, Kind][]; ghost?: number[]; lane: number }
const J = (...l: number[]): [number, Kind][] => l.map((q) => [q, 'J']);
/** Beats inside the card at which the rope is under the feet (J) or at the height of the head (D). `ghost`: a jump here is a jump for nothing. */
export const CARDS: Card[] = [
  { id: 'slow', pt: 1, hard: 0.6, bars: 1, pass: J(2), ghost: [0], lane: 0 },
  { id: 'low', pt: 1, hard: 0.7, bars: 1, pass: J(0, 2, 3), lane: 0 },
  { id: 'fast', pt: 2, hard: 1, bars: 1, pass: J(0, 1, 2, 3), lane: 0 },
  { id: 'skip', pt: 2, hard: 1.2, bars: 1, pass: J(0), ghost: [2], lane: 2 },
  { id: 'high', pt: 2, hard: 1.1, bars: 1, pass: [[0, 'D'], [2, 'D']], lane: 3 },
  { id: 'behind', pt: 3, hard: 1.6, bars: 1, pass: J(0, 1.5, 3), lane: 4 },
  { id: 'reverse', pt: 3, hard: 1.7, bars: 1, pass: J(1, 3), ghost: [2], lane: 6 },
  { id: 'hold', pt: 3, hard: 1.8, bars: 1, pass: J(0.5, 2.5), lane: 7 },
  { id: 'double', pt: 4, hard: 2, bars: 2, pass: J(0, 1, 2, 3, 4, 5, 6, 7), lane: 5 },
  { id: 'updown', pt: 4, hard: 2.2, bars: 1, pass: [[0, 'J'], [1, 'D'], [2, 'J'], [3, 'D']], lane: 8 },
  { id: 'chain', pt: 4, hard: 2.3, bars: 1, pass: J(0, 0.5, 1, 3), lane: 9 },
  { id: 'cross', pt: 5, hard: 2.8, bars: 1, pass: J(0, 1.75, 3.5), lane: 11 },
  { id: 'patter', pt: 5, hard: 2.6, bars: 1, pass: J(0, 0.5, 1, 1.5, 2), lane: 10 },
  { id: 'finale', pt: 6, hard: 3.2, bars: 2, pass: [], lane: 12 },
];
export const cardOf = (id: string): Card => CARDS.find((c) => c.id === id)!;
export interface Trick { id: string; cost: number; len: number; pt: number }
/** `len` in beats. `foot` counts with the next pass, `pal` takes a whole bar two bars later, `hat` has to be caught again. */
export const TRICKS: Trick[] = [
  { id: 'clap', cost: 60, len: 0.5, pt: 1 }, { id: 'half', cost: 80, len: 1, pt: 1.5 }, { id: 'squat', cost: 110, len: 1, pt: 1.5 }, { id: 'touch', cost: 140, len: 1, pt: 2 }, { id: 'foot', cost: 180, len: 0, pt: 1 },
  { id: 'cross', cost: 220, len: 1, pt: 2 }, { id: 'pal', cost: 270, len: 0.5, pt: 3 }, { id: 'hat', cost: 320, len: 0.8, pt: 3 }, { id: 'copy', cost: 380, len: 1, pt: 1 }, { id: 'bow', cost: 440, len: 3.4, pt: 6 },
];
export const trickOf = (id: string): Trick => TRICKS.find((t) => t.id === id)!;
/** Seconds before and after the moment in which a jump counts. */
export const WINDOW = 0.12;
export const FORCE = 8, LASTFORCE = 4, TWICE = 0.5;

export class Dice { constructor(private s: number) { this.s = (s | 0) || 1; } next(): number { this.s = (Math.imul(this.s ^ (this.s >>> 15), 0x2c1b3c6d) + 0x9e3779b9) | 0; let t = this.s; t = Math.imul(t ^ (t >>> 12), 0x297a2d39); return ((t ^ (t >>> 15)) >>> 0) / 4294967296; } int(n: number): number { return Math.floor(this.next() * n); } bell(): number { return (this.next() + this.next() + this.next() + this.next() - 2) * 1.7; } }
/** The chance that somebody with this rope score gets through a card of this difficulty. */
export const chance = (skill: number, hard: number): number => 1 / (1 + Math.exp(-1.6 * (skill - hard)));

export interface Seat { who: string; human: number; skill: number; fear: string[]; tricks: string[]; force: number; cards: string[]; hides?: boolean }
export interface Conf { seats: Seat[]; bpm: number; seed: number; /** Seats in the order they turn the rope. */ turns: number[]; sit: number; uneven?: boolean; cat?: boolean }
export interface Bar { kind: 'line' | 'free' | 'turn' | 'cat' | 'rest' | 'bow'; turn: number; card?: string; part?: number; pair?: [string, string]; hidden?: boolean; pass: Pass[]; ghost: number[] }
export type Event = { e: 'jump' | 'duck' | 'stray' | 'air' | 'fooled' | 'trip'; who: number; at: number; off?: number; kind?: Kind; mark?: string } | { e: 'trick' | 'done' | 'lost' | 'catch' | 'pal' | 'hand'; who: number; at: number; id: string; pt?: number } | { e: 'card'; at: number; id: string; by: number; tripped: number[]; passed: number[]; pt: number } | { e: 'place'; by: number; bar: number; id: string; at: number } | { e: 'turn'; turn: number; at: number } | { e: 'end'; at: number };
interface Body { sit: number; air: number; trick: { id: string; from: number; to: number; pt: number } | null; foot: number; onFoot: boolean; hat: number; hand: number; last: string; bowed: boolean; judged: Set<number>; plan: { at: number; do: 'jump' | 'duck' | 'trick'; id?: string }[]; away: number; used: Record<string, number>; before: Record<string, number>; bow: number; stop: boolean }
interface Run { id: string; bar: number; by: number; fail: Set<number>; out: Set<number>; end: number; done: boolean }
export type Refusal = 'late' | 'force' | 'clash' | 'twice' | 'full' | '';

export const INTRO = 4, LONG = 8, GAP = 2, BOW = 2;
export const barsOf = (turns: number): number => INTRO + turns * LONG + (turns - 1) * GAP + BOW;

export class Match {
  readonly bars: Bar[] = []; readonly points: number[]; readonly body: Body[]; readonly dice: Dice; readonly win: number;
  events: Event[] = []; force = 0; turn = -1; hiddenUsed = false; private placed: Record<string, number> = {}; pair: [string, string] = ['fast', 'skip'];
  readonly runs: Run[] = []; private planned = -1; now = 0; over = false; readonly seen: Record<string, [number, number]> = {}; readonly stat: { good: number[]; trips: number[]; tricks: number[]; best: { who: number; id: string; pt: number } | null; worst: { by: number; id: string; pt: number } | null; caught: { by: number; id: string; who: number }[]; clean: number[] };
  constructor(readonly conf: Conf) {
    const n = conf.seats.length; this.dice = new Dice(conf.seed); this.win = (WINDOW * conf.bpm) / 60; this.points = Array(n).fill(0); const z = (): number[] => Array(n).fill(0);
    this.stat = { good: z(), trips: z(), tricks: z(), best: null, worst: null, caught: [], clean: z() };
    this.body = conf.seats.map(() => ({ sit: -9, air: -9, trick: null, foot: 0, onFoot: false, hat: -1, hand: -1, last: '', bowed: false, judged: new Set<number>(), plan: [], away: -1, used: {}, before: {}, bow: 0, stop: false }));
    const put = (kind: Bar['kind'], turn: number, count: number): void => { for (let i = 0; i < count; i++) this.bars.push({ kind: kind, turn: turn, pass: [], ghost: [] }); };
    put('line', 0, 2); put('free', 0, 2);
    conf.turns.forEach((_s, t) => { if (t) { put('rest', t, 1); put('free', t, 1); } for (let i = 0; i < LONG; i++) put(conf.cat && i === 4 ? 'cat' : 'turn', t, 1); }); put('rest', conf.turns.length, 1); put('bow', conf.turns.length, 1);
    this.bars.forEach((_b, i) => this.lay(i));
  }
  get length(): number { return this.bars.length * 4; }
  startOf(turn: number): number { return this.bars.findIndex((b) => b.turn === turn && (b.kind === 'turn' || b.kind === 'cat')); }
  /** Who turns the rope at this beat. */
  turnerAt(beat: number): number { const b = this.bars[Math.max(0, Math.min(this.bars.length - 1, Math.floor(beat / 4)))]; return b.turn < this.conf.turns.length ? this.conf.turns[b.turn] : -1; }
  jumpers(turn: number): number[] { return this.conf.seats.map((_s, i) => i).filter((i) => i !== this.conf.turns[turn]); }
  private lay(i: number): void {
    const b = this.bars[i], at = i * 4; b.pass = []; b.ghost = []; const plain = this.conf.uneven ? [0, 1.75] : [0, 2];
    if (b.kind === 'free' || (b.kind === 'turn' && !b.card)) b.pass = plain.map((q) => ({ at: at + q, kind: 'J' }));
    else if (b.kind === 'bow') b.pass = [0, 1, 2].map((q) => ({ at: at + q, kind: 'J' }));
    else if (b.card) { const c = b.card === 'finale' ? cardOf(b.pair![b.part!]) : cardOf(b.card), k = b.card === 'finale' ? 0 : b.part!; b.pass = c.pass.filter(([q]) => q >= k * 4 && q < k * 4 + 4).map(([q, kind]) => ({ at: at + q - k * 4, kind: kind })); b.ghost = (c.ghost ?? []).filter((q) => q >= k * 4 && q < k * 4 + 4).map((q) => at + q - k * 4); }
  }
  // ───────── turning the rope ─────────
  /** What is wrong with putting this card into that bar; nothing if it fits. */
  why(id: string, bar: number): Refusal {
    const c = cardOf(id), t = this.turn; if (bar < Math.floor(this.now / 4) + 2) return 'late'; if (c.pt > this.force) return 'force'; if ((this.placed[id] ?? 0) >= 2) return 'twice';
    for (let k = 0; k < c.bars; k++) { const b = this.bars[bar + k]; if (!b || b.kind !== 'turn' || b.turn !== t || b.card) return 'full'; }
    const [a, z] = id === 'finale' ? this.pair : [id, id]; return this.meet(this.lastOf(bar - 1), cardOf(a).pass[0], bar) && this.meetNext(z, c.bars, bar) ? '' : 'clash';
  }
  private lastOf(bar: number): Pass | null { for (let i = bar; i >= Math.max(0, bar - 2); i--) { const p = this.bars[i].pass; if (p.length) return p[p.length - 1]; } return null; }
  private meet(last: Pass | null, [q, kind]: [number, Kind], bar: number): boolean { if (!last) return true; const gap = bar * 4 + q - last.at; return gap >= (last.kind === kind ? 0.5 : 1); }
  private meetNext(id: string, bars: number, bar: number): boolean { const p = cardOf(id).pass, [q, kind] = p[p.length - 1], cb = cardOf(id).bars, n = this.bars[bar + bars]?.pass[0]; return !n || n.at - (bar * 4 + (bars - cb) * 4 + q) >= (n.kind === kind ? 0.5 : 1); }
  /** The nearest bar that takes the card, or -1. */
  spot(id: string): number { for (let b = Math.floor(this.now / 4) + 2; b < this.bars.length; b++) if (!this.why(id, b)) return b; return -1; }
  place(id: string, bar: number, hidden = false): boolean {
    if (this.why(id, bar)) return false; const c = cardOf(id); if (hidden && this.hiddenUsed) hidden = false; if (hidden) this.hiddenUsed = true;
    for (let k = 0; k < c.bars; k++) { const b = this.bars[bar + k]; b.card = id; b.part = k; b.hidden = hidden; if (id === 'finale') b.pair = this.pair; this.lay(bar + k); }
    this.force -= c.pt; this.placed[id] = (this.placed[id] ?? 0) + 1; const by = this.conf.turns[this.turn]; this.runs.push({ id: id, bar: bar, by: by, fail: new Set(), out: new Set(), end: (bar + c.bars) * 4 - 0.3, done: false }); this.events.push({ e: 'place', by: by, bar: bar, id: id, at: this.now }); if (id === 'finale') this.roll(); return true;
  }
  private roll(): void { const l = CARDS.filter((c) => c.bars === 1 && c.pt >= 2 && c.pt <= 4 && (this.conf.seats[this.conf.turns[this.turn]]?.cards ?? []).includes(c.id)); for (let i = 0; i < 40; i++) { const a = l[this.dice.int(l.length)], b = l[this.dice.int(l.length)]; if (!a || !b || a === b) continue; const [q, k] = a.pass[a.pass.length - 1], [r, m] = b.pass[0]; if (4 + r - q >= (k === m ? 0.5 : 1)) { this.pair = [a.id, b.id]; return; } } }
  private open(turn: number): void {
    this.turn = turn; const s = this.conf.seats[this.conf.turns[turn]]; this.force = FORCE + s.force + (turn === this.conf.turns.length - 1 ? LASTFORCE : 0); this.placed = {}; this.hiddenUsed = false; this.roll(); this.events.push({ e: 'turn', turn: turn, at: this.now });
    for (const b of this.body) { b.before = b.used; b.used = {}; b.bowed = false; b.last = ''; b.hand = -1; }
    this.wish = s.human < 0 ? this.choose(s, turn) : [];
  }
  private wish: string[] = [];
  /** A computer child looks at who jumps, guesses their chances, and takes cards that pay; it does not calculate perfectly. */
  private choose(s: Seat, turn: number): string[] {
    const out: string[] = []; let left = this.force; const js = this.jumpers(turn), guess = (id: string): number => js.reduce((n, i) => { const q = this.conf.seats[i], [t, f] = this.seen[i + id] ?? [0, 0], p = chance(q.human >= 0 ? s.skill : q.skill, cardOf(id).hard + (q.human < 0 && q.fear.includes(id) ? 0.3 : 0)); return n + (p * 2 + t - f) / (2 + t); }, 0) / js.length;
    for (let i = 0; i < 9 && left > 0; i++) {
      const l = s.cards.filter((id) => cardOf(id).pt <= left && out.filter((q) => q === id).length < 2); if (!l.length) break;
      const w = l.map((id) => { const c = cardOf(id), p = guess(id); return Math.exp(0.7 * ((2 + c.pt) * (1 - p) - 0.75 * c.pt * p)) * (out.includes(id) ? 0.4 : 1); }); let r = this.dice.next() * w.reduce((a, b) => a + b, 0), k = 0; while (k < l.length - 1 && (r -= w[k]) > 0) k++;
      out.push(l[k]); left -= cardOf(l[k]).pt;
    }
    return out;
  }
  // ───────── jumping ─────────
  private passesNear(beat: number, reach: number): Pass[] { const a = Math.max(0, Math.floor((beat - reach) / 4)), z = Math.min(this.bars.length - 1, Math.floor((beat + reach) / 4)); return this.bars.slice(a, z + 1).flatMap((b) => b.pass).filter((p) => Math.abs(p.at - beat) <= reach); }
  /** A bar that does not count: lining up, changing places, or before the first turn. */
  private loose(at: number): boolean { const k = this.bars[Math.min(this.bars.length - 1, Math.floor(at / 4))].kind; return k === 'free' || k === 'line' || k === 'rest'; }
  private runAt(at: number): Run | undefined { const i = Math.floor(at / 4), b = this.bars[i]; return b?.card ? this.runs.find((r) => i >= r.bar && i < r.bar + cardOf(r.id).bars) : undefined; }
  act(who: number, what: 'jump' | 'duck', beat: number): void {
    const b = this.body[who]; if (this.over || who === this.turnerAt(beat) || beat < b.sit || beat < b.air || (b.trick && beat < b.trick.to)) return;
    const kind: Kind = what === 'jump' ? 'J' : 'D', near = this.passesNear(beat, this.win).filter((p) => !b.judged.has(p.at)).sort((p, q) => Math.abs(p.at - beat) - Math.abs(q.at - beat))[0];
    if (near) { b.judged.add(near.at); if (near.kind !== kind) { this.trip(who, near.at, beat, 'wrong'); return; } this.clear(who, near, beat - near.at); return; }
    if (what === 'duck') { b.air = beat + 0.3; this.events.push({ e: 'stray', who: who, at: beat, kind: 'D' }); return; }
    const run = this.runAt(beat), fake = this.bars[Math.floor(beat / 4)]?.ghost.concat(this.bars[Math.floor(beat / 4) + 1]?.ghost ?? []).some((g) => Math.abs(g - beat) < 0.5), late = this.runAt(beat + 0.5);
    b.air = beat + (0.45 * this.conf.bpm) / 60; const r = run && this.bars[Math.floor(beat / 4)].ghost.some((g) => Math.abs(g - beat) < 0.5) ? run : late;
    if (fake && r && !r.fail.has(who)) { r.fail.add(who); this.events.push({ e: 'fooled', who: who, at: beat }); return; }
    this.events.push({ e: 'stray', who: who, at: beat, kind: 'J' });
  }
  private clear(who: number, p: Pass, off: number): void {
    const b = this.body[who], bar = this.bars[Math.floor(p.at / 4)]; this.events.push({ e: p.kind === 'J' ? 'jump' : 'duck', who: who, at: p.at, off: off, kind: p.kind }); b.air = p.at + 0.12; if (b.away >= 0 && p.at > b.away) b.away = -1;
    if (Math.abs(off) < this.win * 0.4) this.stat.good[who]++; if (this.loose(p.at)) return; this.stat.clean[who]++;
    if (bar.kind === 'turn' && !bar.card) this.points[who] += 1;
    if (bar.kind === 'bow' && ++b.bow === 3) { this.points[who] += 3; this.events.push({ e: 'done', who: who, at: p.at, id: 'curtain', pt: 3 }); }
    if (b.onFoot && p.kind === 'J') { b.onFoot = false; b.foot++; const pt = b.foot % 3 === 0 ? 4 : 1; this.points[who] += pt; this.stat.tricks[who]++; this.note(who, 'foot', pt); this.events.push({ e: 'done', who: who, at: p.at, id: 'foot', pt: pt }); } else b.foot = 0;
  }
  private note(who: number, id: string, pt: number): void { if (!this.stat.best || pt > this.stat.best.pt) this.stat.best = { who: who, id: id, pt: pt }; }
  private trip(who: number, at: number, beat: number, mark: string): void {
    const b = this.body[who], loose = this.loose(at), bar = this.bars[Math.floor(at / 4)]; if (b.trick) { this.events.push({ e: 'lost', who: who, at: beat, id: b.trick.id }); b.trick = null; } b.onFoot = false; b.foot = 0; b.hat = -1; b.away = -1;
    if (loose || bar.kind === 'bow') { b.air = beat + 0.4; this.events.push({ e: 'trip', who: who, at: at, mark: 'free' }); return; }
    b.sit = at + this.conf.sit + 0.1; this.stat.trips[who]++; const run = this.runAt(at), by = this.conf.turns[bar.turn]; b.hand = -1; if (run) run.fail.add(who); else this.points[by] += half(2 / this.jumpers(bar.turn).length); this.events.push({ e: 'trip', who: who, at: at, mark: run ? run.id : mark });
  }
  /** Starts a trick; false if there is no room for it just now. */
  trick(who: number, id: string, beat: number): boolean {
    const b = this.body[who], t = trickOf(id), n = this.conf.seats.length; if (this.over || who === this.turnerAt(beat) || beat < b.sit || b.air > beat + 0.25 || (b.trick && beat < b.trick.to)) return false;
    const kind = this.bars[Math.floor(beat / 4)]?.kind; if (kind === 'line' || kind === 'bow') return false; if (id === 'bow' && b.bowed) return false;
    let len = t.len, pt = t.pt, what = id;
    if (id === 'hat' && b.hat >= 0) { if (Math.abs(b.hat - beat) > 0.75) return false; b.hat = -1; b.trick = { id: 'catch', from: beat, to: beat + 0.5, pt: this.again(b, 'hat', 3) }; this.events.push({ e: 'trick', who: who, at: beat, id: 'catch' }); return true; }
    if (id === 'copy') { const near = this.conf.seats.map((_s, i) => i).filter((i) => i !== who).sort((p, q) => Math.abs(p - who) - Math.abs(q - who))[0], l = Object.entries(this.body[near]?.before ?? {}).filter(([k]) => !'copy pal hat foot bow'.includes(k)).sort((p, q) => q[1] - p[1])[0]; what = l ? l[0] : 'clap'; len = trickOf(what).len; pt = trickOf(what).pt + 1; }
    if (id === 'foot') { if (b.onFoot) return false; b.onFoot = true; this.events.push({ e: 'trick', who: who, at: beat, id: 'foot' }); return true; }
    if (id === 'pal') { if (n < 3 || b.hand >= 0) return false; const bar = Math.floor(beat / 4) + 2; if (this.bars[bar]?.kind !== 'turn' || this.bars[bar].turn !== this.turn) return false; b.hand = bar; this.events.push({ e: 'hand', who: who, at: beat, id: 'pal' }); }
    if (what === 'touch' && this.runAt(beat)?.id === 'low') len = 1.5;
    if (what === 'bow') b.bowed = true; if (what === 'half') b.away = beat;
    b.trick = { id: what, from: beat, to: beat + len, pt: id === 'hat' || id === 'pal' ? 0 : this.again(b, id, pt) }; if (id === 'hat') b.hat = beat + 4; this.events.push({ e: 'trick', who: who, at: beat, id: what }); return true;
  }
  /** The same trick twice running is worth half. */
  private again(b: Body, id: string, pt: number): number { const v = b.last === id ? half(pt * TWICE) : pt; b.last = id; return v; }

  // ───────── the clock ─────────
  /** Runs everything up to this beat. Actions of the players must have been handed in before. */
  update(beat: number): void {
    if (this.over) return; const cur = Math.floor(beat / 4);
    while (this.planned < cur + 1 && this.planned < this.bars.length - 1) { this.planned++; this.barOpens(this.planned); }
    this.now = Math.max(this.now, beat);
    const todo = this.body.flatMap((b, who) => b.plan.filter((p) => p.at <= beat).map((p) => ({ ...p, who: who }))).sort((a, b) => a.at - b.at);
    if (todo.length) for (const b of this.body) b.plan = b.plan.filter((p) => p.at > beat);
    for (const p of todo) { if (p.do === 'trick') { if (this.sure(p.who, p.at)) this.trick(p.who, p.id!, p.at); } else this.act(p.who, p.do, p.at); }
    this.conf.seats.forEach((_s, who) => {
      const b = this.body[who];
      if (b.trick && beat >= b.trick.to) { const t = b.trick; b.trick = null; if (t.pt && !this.loose(t.from)) { this.points[who] += t.pt; this.stat.tricks[who]++; b.used[t.id] = (b.used[t.id] ?? 0) + 1; this.note(who, t.id, t.pt); this.events.push({ e: 'done', who: who, at: t.to, id: t.id, pt: t.pt }); } }
      if (b.hat >= 0 && beat > b.hat + 0.75) { b.hat = -1; this.events.push({ e: 'lost', who: who, at: beat, id: 'hat' }); }
      for (const p of this.passesNear(beat - this.win - 1, 1)) {
        if (b.judged.has(p.at) || p.at + this.win > beat || who === this.turnerAt(p.at)) continue; b.judged.add(p.at); if (p.at < b.sit) { const r = this.runAt(p.at); if (r) r.out.add(who); continue; }
        if (p.kind === 'D' && b.trick?.id === 'squat' && b.trick.from <= p.at + this.win) { this.clear(who, p, 0); continue; } this.trip(who, p.at, beat, 'miss');
      }
    });
    for (const r of this.runs) if (!r.done && beat >= r.end + this.win) this.settle(r);
    if (cur >= 1) this.palsAt(cur - 1); if (beat >= this.length) { this.over = true; this.events.push({ e: 'end', at: beat }); }
  }
  private settle(r: Run): void {
    r.done = true; const c = cardOf(r.id), js = this.jumpers(this.bars[r.bar].turn), tripped = js.filter((i) => r.fail.has(i)), passed = js.filter((i) => !r.fail.has(i) && !r.out.has(i)), pt = half(((2 + c.pt) * tripped.length) / js.length);
    this.points[r.by] += pt; for (const i of passed) this.points[i] += c.pt * 1.5; for (const i of js) { const s = (this.seen[i + r.id] ??= [0, 0]); s[0]++; if (r.fail.has(i)) { s[1]++; this.stat.caught.push({ by: r.by, id: r.id, who: i }); } }
    if (pt && (!this.stat.worst || pt > this.stat.worst.pt)) this.stat.worst = { by: r.by, id: r.id, pt: pt }; this.events.push({ e: 'card', at: r.end, id: r.id, by: r.by, tripped: tripped, passed: passed, pt: pt });
  }
  private palDone = -1;
  private palsAt(bar: number): void { if (bar <= this.palDone) return; this.palDone = bar; const l = this.body.map((b, i) => (b.hand === bar ? i : -1)).filter((i) => i >= 0); for (const i of l) this.body[i].hand = -1; if (l.length < 2) return; for (const i of l) { this.points[i] += 3; this.stat.tricks[i]++; this.events.push({ e: 'done', who: i, at: bar * 4 + 4, id: 'pal', pt: 3 }); } }
  // ───────── the computer's children ─────────
  private sure(who: number, at: number): boolean { return at > this.body[who].sit; }
  /** One bar before it begins everybody makes up their mind about it. */
  private barOpens(i: number): void {
    const bar = this.bars[i], { dice } = this, conf = this.conf;
    const t = conf.turns.findIndex((_q, k) => this.startOf(k) - 1 === i || (k === 0 && i === 0)); if (t >= 0 && t > this.turn) this.open(t);
    // Turning: a card in about every second bar, two bars ahead.
    const s = this.turn >= 0 ? conf.seats[conf.turns[this.turn]] : null;
    if (s && s.human < 0 && this.wish.length) { const from = this.startOf(this.turn), left = from + LONG - (i + 1), need = this.wish.reduce((n, id) => n + cardOf(id).bars, 0); if (i + 1 >= from && dice.next() < Math.min(1, (need + 1) / Math.max(1, left))) for (let k = 0; k < this.wish.length; k++) { const id = this.wish[k], keep = this.now; this.now = Math.max(this.now, 0); if (!this.why(id, i + 1)) { this.place(id, i + 1, !!s.hides && cardOf(id).pt >= 3 && dice.next() < 0.5); this.wish.splice(k, 1); this.now = keep; break; } this.now = keep; } }
    if (bar.kind === 'line' || bar.kind === 'rest') return;
    conf.seats.forEach((q, who) => {
      if (q.human >= 0 || conf.turns[bar.turn] === who) return; const b = this.body[who]; if (bar.card && bar.part) return;
      const span = bar.card ? cardOf(bar.card).bars : 1, bars = this.bars.slice(i, i + span), pass = bars.flatMap((v) => v.pass), ghost = bars.flatMap((v) => v.ghost), after = this.bars[i + span]?.pass[0]?.at ?? pass[pass.length - 1]?.at + 4;
      const swing = (at: number): number => at + dice.bell() * 0.05; let bad = -1, fooled = -1;
      if (bar.card) { const c = cardOf(bar.card), again = this.runs.filter((r) => r.id === bar.card && r.bar < i && r.bar >= this.startOf(bar.turn)).length, p = chance(q.skill, c.hard + (q.fear.includes(c.id) ? 0.5 : 0) - 0.5 * again + (bar.hidden ? 0.3 : 0)); if (dice.next() > p) { if (ghost.length && dice.next() < 0.75) fooled = ghost[0]; else bad = dice.int(pass.length); } }
      else if (bar.kind === 'turn') pass.forEach((_p, k) => { if (dice.next() > chance(q.skill, -1.4)) bad = k; });
      if (fooled >= 0) b.plan.push({ at: swing(fooled), do: 'jump' });
      pass.forEach((p, k) => {
        if (k !== bad) b.plan.push({ at: swing(p.at), do: p.kind === 'J' ? 'jump' : 'duck' });
        // A trick in the free beat, if there is room.
        const next = pass[k + 1]?.at ?? after, room = next - p.at - 0.3 - this.win; if (bar.kind !== 'turn' || k === bad || (fooled >= 0 && fooled > p.at) || dice.next() > Math.min(0.7, 0.2 + 0.18 * q.skill)) return;
        const l = q.tricks.filter((id) => id !== 'copy' && (id === 'pal' ? conf.seats.length > 2 && dice.next() < 0.25 : id === 'hat' ? false : trickOf(id).len <= room) && (id !== b.last || dice.next() < 0.3)); if (l.length) { const id = l.reduce((m, v) => (dice.next() < 0.5 && trickOf(v).pt > trickOf(m).pt ? v : m), l[dice.int(l.length)]); b.plan.push({ at: p.at + 0.2 + dice.next() * 0.1, do: 'trick', id: id }); }
      });
    });
    // Somebody next to a raised hand usually says yes.
    this.body.forEach((b, who) => { if (b.hand > i - 1 && b.hand >= i) this.body.forEach((o, k) => { if (k !== who && o.hand < 0 && conf.seats[k].human < 0 && conf.turns[this.turn] !== k && !this.body.some((v, m) => m !== who && v.hand === b.hand) && dice.next() < 0.45 + 0.15 * conf.seats[k].skill) { o.hand = b.hand; this.events.push({ e: 'pal', who: k, at: this.now, id: 'pal' }); } }); });
  }
  /** First place, or level with it. */
  won(who: number): boolean { return this.points[who] >= Math.max(...this.points) - 0.001; }
}
export const half = (v: number): number => Math.round(v * 2) / 2;

// ───────── the twelve lanes ─────────
export interface Lane { id: string; foes: { who: string; fear: string[]; add?: number }[]; skill: number; need: number; bpm: number; reward: number; sit: number; tricks: number; hides?: boolean; uneven?: boolean; cat?: boolean }
const L = (id: string, foes: [string, string, number?][], skill: number, need: number, bpm: number, tricks: number, more: Partial<Lane> = {}): Lane => ({ id: id, foes: foes.map(([who, f, add]) => ({ who: who, fear: [f], add: add ?? 0 })), skill: skill, need: need, bpm: bpm, tricks: tricks, reward: 0, sit: 2, ...more });
export const LANES: Lane[] = [
  L('home', [['bean', 'fast']], 0.35, 1, 124, 1), L('sheets', [['lefty', 'skip']], 0.5, 1, 124, 1), L('bikes', [['lefty', 'fast'], ['righty', 'high']], 0.75, 1, 126, 2), L('cats', [['minnow', 'high'], ['specs', 'behind']], 0.95, 1, 126, 2, { cat: true }),
  L('tofu', [['minnow', 'high'], ['specs', 'behind'], ['bighead', 'double']], 1.15, 1, 128, 3), L('stage', [['rose', 'reverse'], ['plum', 'fast'], ['peach', 'skip']], 1.3, 2, 128, 3), L('eaves', [['aqing', 'slow'], ['granny', 'hold']], 1.6, 1, 130, 4, { hides: true }), L('steps', [['shorty', 'updown'], ['lanky', 'double'], ['capkid', 'skip']], 1.55, 1, 130, 5, { hides: true, uneven: true }),
  L('ferry', [['eldest', 'chain'], ['third', 'slow'], ['fourth', 'behind']], 1.85, 1, 132, 6, { hides: true, sit: 3 }), L('school', [['captain', 'hold'], ['runner', 'updown'], ['whistle', 'low']], 2.06, 1, 136, 7, { hides: true }), L('lanterns', [['liang', 'cross']], 2.15, 2, 132, 8, { hides: true }), L('temple', [['bean', 'finale', -0.1], ['aqing', 'slow'], ['liang', 'cross', 0.1]], 2.2, 2, 134, 9, { hides: true }),
];
LANES.forEach((l, i) => { l.reward = 15 + 4 * (i + 1); });
/** Cards known when lane n (0 to 11) is played: those of all lanes up to and including it. */
export const cardsAt = (n: number): string[] => CARDS.filter((c) => c.lane <= n + 1).map((c) => c.id);
/** The player's own cards: a card is his after its lane was won. */
export const ownCards = (won: number): string[] => CARDS.filter((c) => c.lane <= won).map((c) => c.id);
/** Every fourth trick learned gives one more force, at the fourth and the eighth. */
export const forceOf = (tricks: number): number => (tricks >= 4 ? 1 : 0) + (tricks >= 8 ? 1 : 0);
/** Two at the rope take turns twice, more take turns once. `last`: the player turns last. */
export const orderOf = (n: number, last: boolean): number[] => { const l = Array.from({ length: n }, (_v, i) => i), o = last ? [...l.slice(1), 0] : l; return n === 2 ? [...o, ...o] : o; };
/** Everybody has three tricks in the pocket; the computer's children take what they can do without a partner's cap. */
const foeTricks = (n: number): string[] => TRICKS.slice(0, n).filter((t) => t.id !== 'hat' && t.id !== 'copy').slice(-3).map((t) => t.id);
export function confOf(n: number, me: { tricks: string[]; won: number; learned: number; skill?: number }, seed: number, last: boolean): Conf {
  const l = LANES[n], d = new Dice(seed + 77);
  return { bpm: l.bpm, seed: seed, sit: l.sit, uneven: l.uneven, cat: l.cat, turns: orderOf(l.foes.length + 1, last), seats: [{ who: 'me', human: me.skill === undefined ? 0 : -1, skill: me.skill ?? 1, fear: [], tricks: me.tricks, force: forceOf(me.learned), cards: ownCards(me.won) }, ...l.foes.map((f): Seat => ({ who: f.who, human: -1, skill: l.skill + (f.add ?? 0) + d.bell() * 0.1, fear: f.fear, tricks: foeTricks(l.tricks), force: 0, cards: cardsAt(n), hides: l.hides }))] };
}
/** Stickers after a match. */
export const pay = (points: number, n: number, first: boolean): number => Math.round(points / 2) + (first ? LANES[n].reward : 0);
export const CLOTHES: { id: string; part: 'top' | 'shoe' | 'cap'; cost: number }[] = ([['top', [60, 80, 90, 110, 120, 140, 160, 200]], ['shoe', [60, 70, 80, 100, 110, 130, 150, 180]], ['cap', [60, 80, 100, 110, 130, 150, 170, 200]]] as ['top' | 'shoe' | 'cap', number[]][]).flatMap(([part, l]) => l.map((c, i) => ({ id: part + i, part: part, cost: c })));
export const COIN = 50;

// ───────── a hundred turns together ─────────
/** No song: the children count. Every twenty turns it gets two beats a minute faster, from 120. */
export const paceOf = (turns: number): number => 120 + 2 * Math.floor(turns / 20);
export class Hundred {
  readonly pass: Pass[] = []; readonly mark: { at: number; id: string; bars: number }[] = []; count = 0; private bar = 1; over = false; readonly dice: Dice; private lastCard = '';
  constructor(seed: number, private cards: string[]) { this.dice = new Dice(seed); }
  /** Lays bars until `beat`; cards come by the usual rules, about every third bar, harder ones later. */
  upTo(beat: number): void {
    while (this.bar * 4 < beat) { const at = this.bar * 4, n = this.pass.length, top = Math.min(5, 1 + n / 30), last = this.pass[n - 1]; const l = this.cards.map(cardOf).filter((c) => c.pt <= top && c.id !== this.lastCard && c.id !== 'finale' && c.pass.length && (!last || at + c.pass[0][0] - last.at >= (last.kind === c.pass[0][1] ? 0.5 : 1)));
      const c = n > 8 && l.length && this.dice.next() < 0.38 ? l[this.dice.int(l.length)] : null, cut = last && at - last.at < (last.kind === 'J' ? 0.5 : 1); this.lastCard = c?.id ?? '';
      if (c) { for (const [q, k] of c.pass) this.pass.push({ at: at + q, kind: k }); this.mark.push({ at: at, id: c.id, bars: c.bars }); this.bar += c.bars; } else { for (const q of cut ? [2] : [0, 2]) this.pass.push({ at: at + q, kind: 'J' }); this.bar++; } }
  }
}
