// One song at the rope: the beat comes from the song, the rules (rules.ts) decide, this file shows it and hands the presses in.
// Above everything the beat band: marks come from the right, on the line is now. Whoever turns sees eight squares instead and puts cards in.

import type { Actor, Ctx, Track } from '../../../engine/api/core';
import { pic, PICS, ready, tag } from './art';
import { BARE, Doll, Rope, STAND, trickPose, turnsOf, type Pose } from './figures';
import { clamp, CREAM, DEEP, easeOut, INK, lengthOf, LIT, MAIN, PAPER, RED, Stage, WOOD, Z } from './kit';
import { cardOf, cardsAt, CARDS, confOf, FORCE, forceOf, LANES, LASTFORCE, LONG, Match, orderOf, ownCards, trickOf, TRICKS, type Conf, type Event } from './rules';
import { hear, songOf } from './sounds';
import { hand, load, once, save, type Ask } from './state';
import { FLOOR, Street } from './street';
import { CARD_WORDS, LANE_WORDS, PEOPLE, TRICK_WORDS } from './words';

export const LEFT = -418, POST = 408;
export const fit = (t: string, z: number, w: number): number => Math.min(z, w / Math.max(1, lengthOf(t, 1.05)));
export const nameOf = (s: Stage, who: string): string => (who === 'me' ? s.say('you') : who === 'pal' ? s.say('pal') : s.line(PEOPLE[who]));
/** Edges of what a thumb can reach. */
export const reach = (ctx: Ctx): { l: number; r: number } => { const w = Math.max(1280, ctx.screen.full.width) / 2, q = ctx.screen.safe; return { l: -Math.min(w, 860) + Math.max(14, q.left), r: Math.min(w, 860) - Math.max(14, q.right) }; };

export type Do = 'jump' | 'duck' | 'trick';
/** Large round things to press while jumping; several fingers at once. */
export class Pad { readonly all: Actor[] = []; private face: Actor; private words: Actor[] = []; private y0: number; on = true; private t = 1;
  constructor(private s: Stage, readonly what: Do, readonly slot: number, readonly x: number, readonly y: number, readonly r: number, icon: string, word: string, key: string) {
    this.y0 = y; const n = what === 'jump' ? 'bt-jump' : what === 'duck' ? 'bt-duck' : 'bt-trick'; this.face = pic(s.ctx, n, x, y, Z.hud, (r * 2) / (PICS[n].size[0] - 16)); this.all.push(this.face);
    if (icon) { const i = pic(s.ctx, icon, x, y + 6, Z.hud + 1, r / 52); this.all.push(i); } if (word) this.words.push(s.text(x, y - r * 0.46, word, fit(word, 28, r * 1.5), what === 'trick' ? INK : CREAM, Z.hud + 2)); if (key) { const w = lengthOf(key, 24) + 22; this.words.push(s.box(x, y + r - 2, w, 32, DEEP, Z.hud + 3, 8), s.text(x, y + r - 2, key, 24, CREAM, Z.hud + 4)); } this.all.push(...this.words);
    const mark = s.ctx.world.spawn({ x: x, y: y, tags: ['pad', what + slot] }); s.each((dt) => { this.t = Math.min(1, this.t + dt * 6); this.face.scaleX = this.face.scaleY = 0.9 + 0.1 * easeOut(this.t); }, () => mark.alive); this.all.push(mark);
  }
  hit(): void { this.t = 0; } inside(x: number, y: number): boolean { return this.on && Math.hypot(x - this.x, y - this.y0) < this.r * 1.18; }
  show(on: boolean): void { this.on = on; for (const a of this.all) a.visible = on; }
}

/** Marks coming from the right to the line. */
export class Band {
  readonly x0 = -318; readonly unit = 62; readonly y: number; private marks = new Map<string, Actor>(); private frame: Actor[] = [];
  constructor(private s: Stage, y = 300) { this.y = y; this.frame.push(s.panel(20, y, 830, 92, Z.hud, DEEP), s.box(this.x0, y, 6, 84, '#fff3b8', Z.hud + 2, 3)); for (let i = 1; i < 12; i++) { const b = s.box(0, y, 2, 40, '#6f94a0', Z.hud + 1); b.state.i = i; this.frame.push(b); } }
  show(on: boolean): void { for (const a of this.frame) a.visible = on; if (!on) { for (const a of this.marks.values()) a.kill(); this.marks.clear(); } }
  draw(beat: number, list: { key: string; at: number; pic: string; k?: number; dy?: number; word?: string }[]): void {
    const live = new Set<string>(); for (const a of this.frame) if (a.state.i) { const at = Math.floor(beat / 1) + (a.state.i as number), x = this.x0 + (at - beat) * this.unit; a.x = x; a.scaleY = at % 4 ? 0.5 : 1.7; a.visible = x < 420; }
    for (const q of list) { const x = this.x0 + (q.at - beat) * this.unit; if (x > 418 || beat > q.at + 0.3) continue; live.add(q.key); let a = this.marks.get(q.key); if (!a) { a = q.word ? this.s.text(x, 0, q.word, 24, '#ffdf9a', Z.hud + 4) : pic(this.s.ctx, q.pic, x, 0, Z.hud + (q.dy ? 4 : 5), q.k ?? 1); this.marks.set(q.key, a); } a.x = Math.max(this.x0, x) + (q.word ? 30 + lengthOf(q.word, 24) / 2 : q.dy ? 6 : 0); a.y = this.y + (q.dy ?? -12); a.alpha = x > 380 ? (418 - x) / 38 : 1; if (!q.word) a.scaleX = a.scaleY = x <= this.x0 ? 1.35 : 1; }
    for (const [k, a] of this.marks) if (!live.has(k)) { a.kill(); this.marks.delete(k); }
  }
}

export function twoConf(ask: Ask, g: { tricks: string[]; pocket: string[]; wins: number[] }, seed: number): Conf {
  const lane = LANES[ask.lane], won = wonOf(g.wins), cpu = ['bean', 'minnow'].slice(0, ask.cpu ?? 0), pocket = pocketOf(g, true).slice(0, 2), n = 2 + cpu.length, cards = ownCards(won), order = orderOf(n, false);
  return { bpm: lane.bpm, seed: seed, sit: lane.sit, uneven: lane.uneven, cat: lane.cat, turns: order, seats: [...['me', 'pal'].map((who, i) => ({ who: who, human: i, skill: 1, fear: [], tricks: pocket, force: 1, cards: cards })), ...cpu.map((who) => ({ who: who, human: -1, skill: Math.max(0.6, lane.skill), fear: [], tricks: TRICKS.slice(0, 3).map((t) => t.id), force: 1, cards: cardsAt(ask.lane) }))] };
}
export const wonOf = (wins: number[]): number => { let n = 0; while (n < 12 && wins[n] >= LANES[n].need) n++; return n; };
/** Two at one machine always have something to do with their hands. */
export const pocketOf = (g: { tricks: string[]; pocket: string[] }, two = false): string[] => { const l = g.pocket.filter((t) => g.tricks.includes(t)); for (const t of g.tricks) if (l.length < 3 && !l.includes(t)) l.push(t); return two ? [...l, ...['clap', 'half'].filter((t) => !l.includes(t))] : l; };

interface Card { id: string; x: number; y: number; w: number; h: number; all: Actor[] }
/** The hand of the one who turns, and the eight squares of the song. */
class Table {
  private cells: { box: Actor; all: Actor[] }[] = []; private head: Actor; private cards: Card[] = []; private pips: Actor[] = []; private info: Actor[] = []; at = 0; private grab: { id: number; card: Card; t: number; x: number; y: number; moved: boolean; ghost: Actor | null; hidden: boolean } | null = null; private sign = ''; private frame: Actor[] = []; private ring: Actor; readonly cw: number; private held = 0;
  constructor(private s: Stage, private m: Match, readonly seat: number, readonly turn: number, private rect: { x: number; w: number }, private y: number, private compact: boolean, private hides: boolean, private keys: string, private told: (r: string) => void) {
    this.cw = compact ? 72 : 102; const x0 = compact ? 0 : 10; for (let i = 0; i < LONG; i++) { const x = x0 + (i - 3.5) * this.cw; this.cells.push({ box: pic(s.ctx, tag(this.cw - 6, compact ? 58 : 92, DEEP), x, y, Z.hud), all: [] }); } this.head = s.box(0, y, 6, compact ? 62 : 98, '#fff3b8', Z.hud + 9, 3);
    const l = m.conf.seats[seat].cards, rows = compact && l.length > 7 ? 2 : 1, per = Math.ceil(l.length / rows), w = Math.min(compact ? 80 : 118, (rect.w - 8) / per), h = compact ? 88 : 128; this.ring = pic(s.ctx, tag(w + 6, h + 10, MAIN), 0, 0, Z.hud);
    l.forEach((id, i) => { const row = Math.floor(i / per), cx = rect.x + ((i % per) - (Math.min(per, l.length - row * per) - 1) / 2) * w, cy = -360 + h / 2 + 14 + (rows - 1 - row) * (h + 4), c: Card = { id: id, x: cx, y: cy, w: w, h: h, all: [] }; c.all.push(pic(s.ctx, tag(w - 8, h - 6, PAPER, true), cx, cy, Z.hud + 1), pic(s.ctx, 'c-' + id, cx, cy + (compact ? 6 : 14), Z.hud + 2, Math.min(1, (w - 14) / 84))); const pt = s.text(cx, cy - h / 2 + (compact ? 20 : 26), String(cardOf(id).pt), compact ? 24 : 28, RED, Z.hud + 3); c.all.push(pt); this.cards.push(c); const mark = s.ctx.world.spawn({ x: cx, y: cy, tags: ['card', id] }); c.all.push(mark); });
    this.at = 0; this.words();
  }
  private words(): void { for (const a of this.info) a.kill(); this.info = []; if (this.compact) return; const c = this.cards[this.at]; if (!c) return; const { s } = this, id = c.id, t = `${s.line(CARD_WORDS[id].name)}　${s.line(CARD_WORDS[id].how)}`, z = fit(t, 26, 880), w = lengthOf(t, z) * 1.05 + 44; const y = this.cards[0].y + this.cards[0].h / 2 + 30; this.info.push(s.panel(this.rect.x, y, w, 46, Z.hud, DEEP), s.text(this.rect.x, y, t, z, CREAM, Z.hud + 2)); }
  private pick(i: number): void { if (i === this.at) return; this.at = i; this.words(); hear(this.s.ctx, 'move', { volume: 0.4 }); }
  private start(): number { return this.m.startOf(this.turn); }
  private put(id: string, bar: number, hidden: boolean): void { const { m, s } = this, b = bar < 0 ? m.spot(id) : bar, why = b < 0 ? (m.why(id, Math.max(this.start(), Math.floor(m.now / 4) + 2)) || 'full') : m.why(id, b); if (why || b < 0) { hear(s.ctx, 'nope', { volume: 0.5 }); this.told(why || 'full'); return; } if (hidden && m.hiddenUsed) hidden = false; m.place(id, b, hidden); hear(s.ctx, hidden ? 'hide' : 'place', { volume: 0.7 }); }
  /** Key presses of the one who turns. */
  key(what: 'left' | 'right' | 'put' | 'hide'): void { if (this.grab) return; const n = this.cards.length; if (what === 'left') this.pick((this.at + n - 1) % n); else if (what === 'right') this.pick((this.at + 1) % n); else this.put(this.cards[this.at].id, -1, what === 'hide' && this.hides); }
  touch(dt: number, open: boolean): void {
    const { ctx } = this.s; for (const f of ctx.input.pointers) {
      if (f.pressed && open && !this.grab) { const i = this.cards.findIndex((c) => Math.abs(f.x - c.x) <= c.w / 2 && Math.abs(f.y - c.y) <= c.h / 2 + 6); if (i >= 0) { this.pick(i); this.grab = { id: f.id, card: this.cards[i], t: 0, x: f.x, y: f.y, moved: false, ghost: null, hidden: false }; } }
      const g = this.grab; if (!g || g.id !== f.id) continue; if (f.down) { if (Math.hypot(f.x - g.x, f.y - g.y) > 26) g.moved = true; if (g.moved || g.t > 0.4) { g.ghost ??= pic(ctx, 'c-' + g.card.id, f.x, f.y, Z.top, 1.1); g.ghost.x = f.x; g.ghost.y = f.y + 26; } }
      else { this.grab = null; g.ghost?.kill(); const row = this.cells.findIndex((c) => Math.abs(g.ghost && g.moved ? f.x - c.box.x : 1e9) < this.cw / 2); if (!g.moved) this.put(g.card.id, -1, g.hidden); else if (f.y > g.card.y + g.card.h * 0.7) { const near = row >= 0 && Math.abs(f.y - this.y) < 130; this.put(g.card.id, near ? this.start() + row : -1, g.hidden); } }
    }
    const g = this.grab; if (g) { g.t += dt; if (!g.hidden && g.t > 0.45 && !g.moved && this.hides && !this.m.hiddenUsed) { g.hidden = true; hear(ctx, 'hide', { volume: 0.5 }); this.s.float(g.card.x, g.card.y + 90, this.s.say('hide'), 28, CREAM, 0.5); } }
  }
  draw(beat: number, open: boolean): void {
    const { m, s } = this, from = this.start(), sig = m.bars.slice(from, from + LONG).map((b) => (b.card ?? '') + (b.hidden ? '-' : '') + b.kind).join(), x0 = this.cells[0].box.x - this.cw / 2; this.head.x = x0 + clamp((beat - from * 4) / 4, 0, LONG) * this.cw; this.head.visible = beat >= from * 4; this.held += 1;
    if (sig !== this.sign) { this.sign = sig; this.cells.forEach((c, i) => { for (const a of c.all) a.kill(); c.all = []; const b = m.bars[from + i], x = c.box.x; if (b.kind === 'cat') c.all.push(pic(s.ctx, 'cat', x, this.y, Z.hud + 2, this.compact ? 0.4 : 0.6)); else if (b.card) { const two = b.card === 'finale' ? b.pair![b.part!] : b.card; c.all.push(pic(s.ctx, tag(this.cw - 10, this.compact ? 54 : 88, b.hidden ? WOOD : LIT), x, this.y, Z.hud + 1), pic(s.ctx, 'c-' + two, x, this.y, Z.hud + 2, this.compact ? 0.6 : 0.88)); if (b.hidden) c.all.push(pic(s.ctx, 'eye1', x + this.cw * 0.28, this.y - 26, Z.hud + 3, 0.7)); } else for (const p of b.pass) c.all.push(s.dot(x0 + ((p.at - from * 4) / 4) * this.cw + 10, this.y, 5, '#7fa3ad', Z.hud + 1)); }); }
    const now = Math.floor(beat / 4) + 2 - from; this.cells.forEach((c, i) => { c.box.alpha = i < now && !m.bars[from + i].card ? 0.45 : 1; });
    const total = FORCE + m.conf.seats[this.seat].force + (this.turn === m.conf.turns.length - 1 ? LASTFORCE : 0); if (!this.pips.length) for (let i = 0; i < total; i++) { const x = this.compact ? this.rect.x + (i - (total - 1) / 2) * 24 : this.cards[0].x + this.rect.w * 0 - this.cards[0].w / 2 + 14 + i * 27, y = this.compact ? this.cards[0].y + this.cards[0].h / 2 + 24 : this.cards[0].y + this.cards[0].h / 2 + 76; this.pips.push(pic(s.ctx, 'force', x, y, Z.hud + 1, 0.95)); } this.pips.forEach((a, i) => { a.setImage(ready(s.ctx, i < m.force ? 'force' : 'force0')); });
    this.cards.forEach((c, i) => { const can = open && cardOf(c.id).pt <= m.force; for (const a of c.all) a.alpha = can ? 1 : 0.42; if (i === this.at) { this.ring.x = c.x; this.ring.y = c.y + 2; } }); this.ring.visible = open && s.ctx.input.device !== 'touch';
  }
  end(): void { for (const c of this.cells) { c.box.kill(); for (const a of c.all) a.kill(); } for (const c of this.cards) for (const a of c.all) a.kill(); for (const a of [...this.pips, ...this.info, ...this.frame, this.head, this.ring]) a.kill(); this.grab?.ghost?.kill(); }
}

interface Motion { jump: number; long: number; high: number; duck: number; trick: { id: string; t: number; len: number } | null; fall: number; stray: number; glad: number }
export const still = (): Motion => ({ jump: 9, long: 0.36, high: 46, duck: 9, trick: null, fall: 9, stray: 9, glad: 9 });
/** What a child looks like just now, from what it did last. */
export function poseOf(q: Motion, sit: boolean, beat: number, oneFoot = false, arms = false): { pose: Partial<Pose>; ease: number } {
  if (sit) return { pose: { sink: 46, legL: 62, legR: 62, armL: 40, armR: 40, nod: 5 * Math.sin(beat * 3), face: 'ouch', y: q.fall < 0.18 ? 18 * (1 - q.fall / 0.18) : 0 }, ease: 0.45 };
  if (q.duck < 0.32) return { pose: { sink: 56, armL: 150, armR: 150, legL: 22, legR: 22, nod: 8, face: 'up' }, ease: 0.7 };
  if (q.jump < q.long) { const k = q.jump / q.long, u = Math.sin(k * Math.PI); return { pose: { y: q.high * u, sink: 14 * u, armL: 60 + 40 * u, armR: 60 + 40 * u, legL: oneFoot ? 4 : 20 * u, legR: 20 * u, face: q.trick ? 'glad' : 'up' }, ease: 0.7 }; }
  if (q.trick) { const k = q.trick.t / q.trick.len; return { pose: trickPose(q.trick.id, clamp(k, 0, 1)), ease: 0.55 }; }
  if (q.stray < 0.4) return { pose: { lean: 10 * Math.sin(q.stray * 22), armL: 100, armR: 60, face: 'ouch' }, ease: 0.5 };
  const b = Math.abs(Math.sin(beat * Math.PI)); return { pose: { ...STAND, sink: 5 - 5 * b, armL: arms ? 100 : 16 + 8 * b, armR: arms ? 100 : 16 + 8 * b, legR: oneFoot ? 38 : 3, face: q.glad < 1.2 ? 'glad' : 'calm' }, ease: 0.35 };
}

export function ropeScene(ctx: Ctx, d: Partial<Ask> = {}): void {
  const s = new Stage(ctx), g = load(ctx), ask: Ask = { mode: d?.mode ?? 'lane', lane: d?.lane ?? 0, cpu: d?.cpu ?? 0 }, two = ask.mode === 'two', L = LANES[ask.lane], won = wonOf(g.wins), pocket = pocketOf(g, two), first = !two && g.games === 0; ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: ask.lane + 1, two: two }); s.busy = true;
  const seed = 1 + Math.floor(ctx.random.next() * 1e6), conf = two ? twoConf(ask, g, seed) : confOf(ask.lane, { tricks: pocket, won: won, learned: g.tricks.length }, seed, first || g.last), m = new Match(conf), n = conf.seats.length, place = new Street(s, ask.lane), edge = reach(ctx), hides = two || won >= 6;
  // Who stands where: the one who turns at the left, the others in a row; a new one takes the place of the last.
  const row = n === 2 ? [0] : n === 3 ? [-105, 105] : [-190, 0, 190], spot: number[] = Array(n).fill(0) as number[]; let turner = conf.turns[0]; { const rest = conf.seats.map((_q, i) => i).filter((i) => i !== turner), me = rest.indexOf(0); if (n === 4 && me >= 0) { rest.splice(me, 1); rest.splice(1, 0, 0); } rest.forEach((i, k) => (spot[i] = row[k])); spot[turner] = LEFT; }
  const big = n === 4 ? 1.06 : 1.16, dolls = conf.seats.map((q, i) => new Doll(s, q.who, spot[i], FLOOR, q.human === 0 ? Z.me : Z.jump + (i % 2) * 0, big * (q.human === 0 ? 1.04 : 1), q.who === 'me' ? g.worn : BARE)), move = conf.seats.map(still), ring = conf.seats.map((q) => (q.human >= 0 ? pic(ctx, 'ring', 0, FLOOR - 2, Z.shade + 3, 0.86) : null)); if (two && ring[1]) ring[1].alpha = 0.75;
  pic(ctx, 'pole', POST + 14, FLOOR + 250, Z.prop + 4); const tie = { x: POST, y: FLOOR + 92 }; pic(ctx, 'knot', tie.x + 6, tie.y, Z.prop + 6); const rope = new Rope(s), other = new Rope(s, '#ffb870'); other.show(false);
  // Name and points under the feet.
  const plate = conf.seats.map((q, i) => { const nm = nameOf(s, q.who), w = q.human >= 0 ? 164 : 150; return { base: s.panel(spot[i], FLOOR - 62, w, 62, Z.hud - 4, q.human >= 0 ? LIT : PAPER), name: s.text(spot[i], FLOOR - 48, nm, fit(nm, 24, w - 18), INK, Z.hud - 2), pt: s.text(spot[i], FLOOR - 74, '0', 28, q.human >= 0 ? RED : INK, Z.hud - 2), seen: 0, covered: false }; }); if (two) plate.forEach((p, i) => { const x = edge.r - 100, y = 306 - i * 70; p.base.x = p.name.x = p.pt.x = x; p.base.y = y; p.name.y = y + 14; p.pt.y = y - 12; });
  const band = new Band(s, two ? 312 : 300), pads: { seat: number; pad: Pad }[] = [], keys = ctx.input.device === 'keys';
  const word = { jump: s.say('jump'), duck: s.say('duck') };
  if (two) [0, 1].forEach((h) => { const x = h ? edge.r : edge.l, q = h ? -1 : 1, k = h ? ['↑', '↓', '←', '→'] : ['W', 'S', 'A', 'D']; pads.push({ seat: h, pad: new Pad(s, 'jump', h, x + q * 92, -262, 84, 'bt-up', word.jump, keys ? k[0] : '') }, { seat: h, pad: new Pad(s, 'duck', h, x + q * 254, -284, 64, 'bt-down', word.duck, keys ? k[1] : '') }); pocket.slice(0, 2).forEach((t, i) => pads.push({ seat: h, pad: new Pad(s, 'trick', h * 10 + i, x + q * (376 + i * 112), -298, 50, 't-' + t, '', keys ? k[2 + i] : '') })); });
  else { pads.push({ seat: 0, pad: new Pad(s, 'jump', 0, edge.r - 112, -238, 102, 'bt-up', word.jump, keys ? 'Space' : '') }, { seat: 0, pad: new Pad(s, 'duck', 0, edge.r - 304, -268, 76, 'bt-down', word.duck, keys ? '↓' : '') }); pocket.forEach((t, i) => pads.push({ seat: 0, pad: new Pad(s, 'trick', i, edge.l + 68 + i * 134, -286, 58, 't-' + t, '', keys ? 'XCV'[i] : '') })); if (ask.lane < 2 && !g.told.includes('high')) pads[1].pad.show(false); }
  pic(ctx, 'bt-trick', edge.l + 44, 312, Z.hud, 0.55); pic(ctx, 'pause', edge.l + 44, 313, Z.hud + 1, 1).state.dark = 1; s.spot({ x: edge.l + 44, y: 312, w: 84, h: 84, layer: Z.hud, tag: 'back', go: () => void rest(), alive: () => !over }); s.onBack = () => void rest();
  let song: Track | null = ctx.audio.track(songOf(ask.lane), { trim: true, volume: 0.8 }), beat = -2, over = false, table: Table | null = null, resting = false, help = -9, tip: Actor[] = [], tipTill = 0, stirred = 0, doubt = 0, clears = 0;
  const say = (key: string, seconds = 5, text = s.say(key)): void => { for (const a of tip) a.kill(); const z = fit(text, 32, 860), w = lengthOf(text, z) * 1.05 + 56, y = two ? 216 : 214; tip = [s.panel(10, y, w, 60, Z.hud + 10, PAPER), s.text(10, y, text, z, INK, Z.hud + 12)]; tipTill = ctx.time.now + seconds; }, tell = (key: string, seconds = 5): void => { if (once(ctx, g, key)) say(key, seconds); };
  const rest = async (): Promise<void> => { if (resting || over) return; resting = true; const k = await ctx.ui.dialog({ title: s.say('paused'), text: s.say('pausedD'), buttons: [s.say('resume'), s.say('restart'), s.say('leave')], back: 0 }); resting = false; if (k === 0) { help = beat + 4; return; } over = true; song?.stop(0.2); if (k === 1) ctx.goto('rope', ask); else ctx.goto('map'); };
  const seatNow = (): number => m.turnerAt(Math.max(0, beat)), seconds = (b: number): number => (b * 60) / conf.bpm;
  if (first) { tell('tutJump', 9); } else say('', 3.4, `${s.line(LANE_WORDS[ask.lane === undefined ? 'home' : L.id].song)}`);

  const show = (e: Event): void => {
    if (e.e === 'jump') { const q = move[e.who], b = m.bars[Math.floor(e.at / 4)], next = m.bars.slice(Math.floor(e.at / 4), Math.floor(e.at / 4) + 2).flatMap((v) => v.pass).find((p) => p.at > e.at), gap = seconds((next?.at ?? e.at + 2) - e.at); q.long = Math.min(0.36, gap * 0.82); q.high = 46 * Math.min(1, q.long / 0.3) * (b.card === 'low' ? 0.62 : 1); q.jump = 0; q.duck = 9; if (conf.seats[e.who].human >= 0) { clears++; hear(ctx, 'hop', { volume: 0.3 }); if (Math.abs(e.off ?? 1) < m.win * 0.35) spark(e.who); if (clears === 3) tell('tutGood', 3); if (clears >= 5 && pocket.length) tell('tutTrick', 6); } }
    else if (e.e === 'duck') { move[e.who].duck = 0; if (conf.seats[e.who].human >= 0) { hear(ctx, 'duck', { volume: 0.35 }); if (Math.abs(e.off ?? 1) < m.win * 0.35) spark(e.who); } }
    else if (e.e === 'stray') { const q = move[e.who]; if (e.kind === 'D') q.duck = 0; else { q.jump = 0; q.long = 0.34; q.high = 34; } }
    else if (e.e === 'fooled') { const q = move[e.who]; q.jump = 0; q.long = 0.34; q.high = 40; q.stray = -0.3; s.float(dolls[e.who].x, FLOOR + 236, s.say('fooled'), 30, CREAM); hear(ctx, 'fooled', { volume: 0.55 }); }
    else if (e.e === 'trip') { const q = move[e.who]; q.trick = null; if (e.mark === 'free') { q.stray = 0; if (conf.seats[e.who].human >= 0 && ++doubt === 2) say('tutJump', 6); return; } q.fall = 0; q.jump = 9; hear(ctx, 'trip', { volume: conf.seats[e.who].human >= 0 ? 0.7 : 0.45 }); const f = pic(ctx, 'dust', dolls[e.who].x, FLOOR + 14, Z.effect); void s.run(0.4, (k) => { f.scaleX = f.scaleY = 0.7 + 0.6 * k; f.alpha = 1 - k; }).then(() => f.kill()); s.float(dolls[e.who].x, FLOOR + 220, s.say('tangled'), 30, CREAM); }
    else if (e.e === 'trick') { const q = move[e.who], len = e.id === 'catch' ? 0.5 : e.id === 'foot' ? 0 : trickOf(e.id).len; if (len) q.trick = { id: e.id, t: 0, len: seconds(len) }; if (e.id === 'hat') fly(e.who); if (conf.seats[e.who].human >= 0) hear(ctx, e.id === 'clap' ? 'clap' : 'whoosh', { volume: 0.45 }); else if (e.id === 'clap') hear(ctx, 'clap', { volume: 0.22 }); }
    else if (e.e === 'hand') { move[e.who].trick = { id: 'pal', t: 0, len: seconds(2) }; s.float(dolls[e.who].x, FLOOR + 230, s.line(TRICK_WORDS.pal.name), 28, CREAM); } else if (e.e === 'pal') move[e.who].trick = { id: 'pal', t: 0, len: seconds(1.5) };
    else if (e.e === 'done') { if (e.pt) { const h = conf.seats[e.who].human >= 0; s.float(dolls[e.who].x + 34, FLOOR + 214, `+${e.pt}`, h ? 38 : 26, h ? '#ffe08a' : CREAM, h ? 0.5 : 0.25); if (h) { hear(ctx, 'point', { volume: 0.4, rate: 1 + Math.min(0.5, e.pt * 0.06) }); if (e.pt >= 3) hear(ctx, 'cheer', { volume: 0.3 }); } } if (e.id === 'curtain') move[e.who].glad = 0; }
    else if (e.e === 'lost' && conf.seats[e.who].human >= 0 && e.id === 'hat') hear(ctx, 'fooled', { volume: 0.4 });
    else if (e.e === 'card') { const c = cardOf(e.id), h = conf.seats[e.by].human >= 0; if (e.pt) { s.float(dolls[e.by].x + 20, FLOOR + 220, `+${e.pt}`, h ? 38 : 30, h ? '#ffe08a' : CREAM, 0.5); if (h) { hear(ctx, 'point', { volume: 0.5 }); move[e.by].glad = 0; for (const w of e.tripped) if (conf.seats[w].fear.includes(e.id) && !g.fears.includes(conf.seats[w].who)) g.fears.push(conf.seats[w].who); g.coins[e.id] = (g.coins[e.id] ?? 0) + e.tripped.length; } } for (const i of e.passed) { const y = conf.seats[i].human >= 0; s.float(dolls[i].x + 30, FLOOR + 214, `+${c.pt * 1.5}`, y ? 38 : 26, y ? '#ffe08a' : CREAM, y ? 0.5 : 0.25); if (y) hear(ctx, 'point', { volume: 0.4 }); } if (h && !two) tell('tutPay', 6); }
    else if (e.e === 'place' && conf.seats[e.by].human < 0 && !two) { const b = m.bars[e.bar]; if (!b.hidden) { if (b.pass.some((p) => p.kind === 'D')) { if (!g.told.includes('high')) { g.told.push('high'); pads[1].pad.show(true); say('tutDuck', 7); } } else if (b.ghost.length) tell('tutGhost', 7); } }
    else if (e.e === 'end') void finish();
  };
  const spark = (who: number): void => { const a = pic(ctx, 'stars', dolls[who].x, FLOOR + 8, Z.effect, 0.8); void s.run(0.3, (k) => { a.scaleX = 0.8 + 0.7 * k; a.y = FLOOR + 8 + 14 * k; a.alpha = 1 - k; }).then(() => a.kill()); };
  const fly = (who: number): void => { const a = pic(ctx, 'hatfly', dolls[who].x + 30, 0, Z.effect, 0.9), t = seconds(4); void s.run(t, (k) => { a.x = dolls[who].x + 34; a.y = dolls[who].headY + 40 + 210 * 4 * k * (1 - k); a.angle = k * 720; if (m.body[who].hat < 0 && k < 0.95) a.alpha = Math.max(0, a.alpha - 0.05); if (k > 0.8 && k < 0.82 && conf.seats[who].human >= 0) s.float(a.x, FLOOR + 236, s.say('catcher'), 28, CREAM, 0.3); }).then(() => a.kill()); };
  const finish = async (): Promise<void> => { over = true; song?.stop(1.4); song = null; for (const p of pads) p.pad.show(false); await s.wait(0.9); g.games++; save(ctx); hand.out = { ...ask, match: m, bars: m.bars.length }; ctx.goto('result'); };
  const press = (seat: number, what: Do, slot: number, at: number): void => {
    if (seatNow() === seat && !['free', 'rest'].includes(m.bars[Math.max(0, Math.floor(beat / 4))]?.kind)) return; const p = pads.find((q) => q.seat === seat && q.pad.what === what && (what !== 'trick' || q.pad.slot % 10 === slot)); p?.pad.hit(); if (what === 'trick') { const id = pocket[slot]; if (!id) return; if (m.body[seat].hat >= 0 && id !== 'hat') { /* the cap is still up there; other tricks are fine */ } if (id === 'pal' && n < 3) { say('nopal', 2); return; } m.trick(seat, id, at); } else m.act(seat, what, at);
  };
  let slapped = -1, flipped = -9;
  // Only so that an automatic playtest can find the match and the beat.
  const probe = ctx.world.spawn({ x: 0, y: 0, tags: ['match'] }); probe.state.m = m; probe.state.beat = (): number => beat;

  s.each((dt) => {
    if (over && !song) { beat += (dt * conf.bpm) / 60; } else if (song) { if (song.state === 'playing') beat = Math.max(beat, (song.time * conf.bpm) / 60); else if (song.state === 'ended') beat += (dt * conf.bpm) / 60; }
    const { input } = ctx, back = (name?: string): number => beat - (input.age(name) * conf.bpm) / 60, now = seatNow(), t = m.turn, mine = t >= 0 ? conf.seats[conf.turns[t]].human : -1, from = t >= 0 ? m.startOf(t) : 0, hold = mine >= 0 && (beat >= (from - 2) * 4 || t === 0) && beat < (from + LONG) * 4, open = hold && Math.floor(beat / 4) + 2 < from + LONG;
    if (hold && !table && !over) { const c = conf.turns[t], x = two ? (mine ? edge.r - 300 : edge.l + 300) : 0; table = new Table(s, m, c, t, { x: x, w: two ? 590 : Math.min(1240, edge.r - edge.l) }, two ? 240 : 300, two, hides, '', (r) => { say(r === 'late' ? 'late' : r === 'force' ? 'poor' : r, 2); }); if (!two) band.show(false); for (const p of pads) if (p.seat === c) p.pad.show(false); s.sk && hear(ctx, 'bell', { volume: 0.4 }); if (!two) { if (!g.told.includes('tutTurn')) tell('tutTurn', 8); else say(hides && !g.told.includes('tutHide') ? 'tutHide' : 'turnIn', 3); if (hides) once(ctx, g, 'tutHide'); } }
    if (!hold && table) { table.end(); table = null; band.show(true); for (const p of pads) if (p.pad.what !== 'duck' || g.told.includes('high') || two || ask.lane >= 2) p.pad.show(true); if (!over && beat < m.length - 9) say('jumpIn', 2.4); }
    // Fingers and mouse.
    for (const f of input.pointers) if (f.pressed) for (const p of pads) if (p.pad.inside(f.x, f.y)) { press(p.seat, p.pad.what, p.pad.slot % 10, back()); break; }
    table?.touch(dt, open);
    // Keys and gamepad.
    if (!over) {
      if (two) [['keyW', 'keyS', 'keyA', 'keyD'], ['up', 'down', 'left', 'right']].forEach(([u, q, l, r], h) => { if (table && mine === h) { if (open) { if (input.pressed(l)) table.key('left'); if (input.pressed(r)) table.key('right'); if (input.pressed(u) || (h === 0 && input.pressed('space'))) table.key('put'); if (input.pressed(q)) table.key('hide'); } } else { if (input.pressed(u)) press(h, 'jump', 0, back(u)); if (input.pressed(q)) press(h, 'duck', 0, back(q)); if (input.pressed(l)) press(h, 'trick', 0, back(l)); if (input.pressed(r)) press(h, 'trick', 1, back(r)); } });
      else if (table) { if (open) { const push = input.stick('walk').x, side = Math.abs(push) > 0.6 ? Math.sign(push) : 0; if (side && side !== stirred) table.key(side < 0 ? 'left' : 'right'); stirred = side; for (const [k, a] of [['keyA', 'left'], ['keyD', 'right'], ['space', 'put'], ['up', 'put'], ['keyW', 'put'], ['ok', 'put'], ['t1', 'hide']] as [string, 'left'][]) if (input.pressed(k)) table.key(a); } }
      else { for (const k of ['space', 'up', 'keyW']) if (input.pressed(k)) { press(0, 'jump', 0, back(k)); break; } for (const k of ['down', 'keyS']) if (input.pressed(k)) { press(0, 'duck', 0, back(k)); break; } ['t1', 't2', 't3'].forEach((k, i) => { if (input.pressed(k)) press(0, 'trick', i, back(k)); }); }
    }
    // Right after a rest the rope is kind for a bar.
    if (beat < help) for (const b of m.bars.slice(Math.floor(Math.max(0, beat) / 4), Math.floor(Math.max(0, beat) / 4) + 2)) for (const p of b.pass) if (beat >= p.at) conf.seats.forEach((q, i) => { if (q.human >= 0 && i !== m.turnerAt(p.at)) m.act(i, p.kind === 'J' ? 'jump' : 'duck', p.at); });
    if (beat >= 0) m.update(beat); const ev = m.events; m.events = []; for (const e of ev) show(e);

    // ───────── the picture ─────────
    const b = Math.max(0, beat), bar = m.bars[Math.min(m.bars.length - 1, Math.floor(b / 4))], who = seatNow(); place.beat(b, dt);
    if (who >= 0 && who !== turner) { const old = turner, free = spot[who]; turner = who; spot[who] = LEFT; spot[old] = free; if (two || conf.seats[who].human < 0) hear(ctx, 'bell', { volume: 0.25 }); if (t === conf.turns.length - 1 && !two) say('last', 3.4); }
    move.forEach((q, i) => { for (const k of ['jump', 'duck', 'fall', 'stray', 'glad'] as const) q[k] += dt; if (q.trick && (q.trick.t += dt) >= q.trick.len) q.trick = null; const dl = dolls[i], far = spot[i] - dl.x, going = Math.abs(far) > 4; if (going) dl.x += Math.sign(far) * Math.min(Math.abs(far), dt * Math.max(260, Math.abs(far) * 3.4)); dl.layer(conf.seats[i].human === 0 ? Z.me : Z.jump);
      const body = m.body[i], sits = b < body.sit - 0.25 && b > 1; let { pose, ease } = poseOf(q, sits, b, body.onFoot, false); if (going) pose = { y: 10 * Math.abs(Math.sin(ctx.time.now * 16)), armL: 40 + 40 * Math.sin(ctx.time.now * 16), armR: 40 - 40 * Math.sin(ctx.time.now * 16), lean: -Math.sign(far) * 8, face: 'glad' }; if (i === who && !going) { const a = rope.angle * (Math.PI / 180); pose = { armR: 78 - 34 * Math.cos(a), armL: 24, lean: -3 + 3 * Math.cos(a), sink: 4 + 4 * Math.cos(a), legL: 10, legR: 10, face: q.glad < 1.4 ? 'glad' : 'calm' }; ease = 0.8; } if (body.hand === Math.floor(b / 4)) { pose.armL = 88; pose.armR = 88; } dl.set(pose, 1 - Math.pow(1 - ease, dt * 60)); const r = ring[i]; if (r) { r.x = dl.x; r.visible = i !== who; }
      const p = plate[i]; if (!two) { p.base.x = p.name.x = p.pt.x = dl.x; p.base.visible = p.name.visible = p.pt.visible = !table; } const v = m.points[i]; const cover = !two && !over && t === conf.turns.length - 1 && b >= from * 4; if (v !== p.seen || cover !== p.covered) { p.seen = v; p.covered = cover; p.pt.setText(cover ? '· · ·' : String(Math.round(v * 10) / 10)); } });
    const turns = turnsOf(m, b, 0), odd = turnsOf(m, b, 1), start = dolls[turner].hand, idle = bar.kind === 'line' || bar.kind === 'rest' || bar.kind === 'cat' || over; rope.draw(Math.abs(dolls[turner].x - LEFT) < 30 ? start : { x: LEFT + 30, y: FLOOR + 80 }, tie, FLOOR, b, turns, idle && !(bar.kind === 'cat' && b % 4 < 0.5)); const pair = odd.length > 0 && b > odd[0].at - 1.2 && b < odd[odd.length - 1].at + 0.6; other.show(pair); if (pair) other.draw(start, tie, FLOOR, b, odd);
    const blind = !two && m.body[0].away >= 0; rope.alpha(blind ? 0.12 : 1);
    // The slap of the rope on the ground is the clearest sound of all. A sound takes a moment to come out, so it is sent off early.
    const ahead = b + (0.045 * conf.bpm) / 60, hit = turns.concat(odd).filter((q) => q.at <= ahead && q.at > slapped).sort((p, q) => q.at - p.at)[0]; if (hit && !over && hit.at > ahead - 0.5) { slapped = hit.at; hear(ctx, hit.duck ? 'high' : 'slap', { volume: 0.6 }); }
    // Beat band.
    if (!table || two) { const list: { key: string; at: number; pic: string; k?: number; dy?: number; word?: string }[] = [], c0 = Math.floor(b / 4), only = two ? -1 : 0; for (let i = Math.max(0, c0 - 1); i < Math.min(m.bars.length, c0 + 5); i++) { const v = m.bars[i]; if (only === 0 && m.turnerAt(i * 4) === 0 && v.kind !== 'free') continue; const dark = v.hidden && b < i * 4 - 4; if (dark) { if (!v.part) list.push({ key: 'q' + i, at: i * 4 + 0.4, pic: 'm-q', k: 1.3 }, { key: 'qe' + i, at: i * 4 + 0.4, pic: 'eye1', k: 0.62 }); continue; } const next = v.pass.find((p) => p.at > b)?.at; v.pass.forEach((p) => { if (blind && p.at === next && p.at - b < 2.2) return; list.push({ key: 'p' + p.at, at: p.at, pic: p.kind === 'J' ? 'm-J' : 'm-D' }); }); v.ghost.forEach((q) => list.push({ key: 'x' + q, at: q, pic: 'm-x' })); if (v.card && (!v.part || v.card === 'finale')) { const id = v.card === 'finale' ? v.pair![v.part!] : v.card; list.push({ key: 'c' + i, at: i * 4, pic: 'c-' + id, k: 0.5, dy: 24 }, { key: 'w' + i, at: i * 4, pic: '', word: s.line(CARD_WORDS[id].name), dy: 24 }); } if (v.kind === 'cat') list.push({ key: 'cat' + i, at: i * 4 + 2, pic: 'cat', k: 0.6, dy: -2 }); } band.draw(b, list); }
    table?.draw(b, open);
    if (ask.lane === 1 && t >= 0) { const q = b / 4 - m.startOf(t); place.cover(q >= 1.75 && q < 4); } if (conf.cat) { place.walk(bar.kind === 'cat' ? (b % 4) / 4 : 0); if (bar.kind === 'cat' && flipped !== Math.floor(b / 4)) { flipped = Math.floor(b / 4); say('cat', 1.8); hear(ctx, 'meow', { volume: 0.4 }); } } if (PICS && ask.lane === 10) place.light(Math.floor((b / m.length) * 10));
    if (bar.kind === 'rest' && bar.turn === conf.turns.length && flipped !== 999) { flipped = 999; say('bow', 3); }
    if (tip.length && ctx.time.now > tipTill) { for (const a of tip) a.kill(); tip = []; }
  });
}
export { CARDS };
