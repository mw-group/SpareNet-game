// Toybox Golf with friends, what is seen of it: the choice of a round, the room, the others' balls, the score sheet.

import type { Actor, Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { BLUE, CREAM, GOLD, GREEN, GREY, Group, INK, L, mix, PLUM, RED, Stage } from './kit';
import { look } from './look';
import { holeCount, holeOf, nextHole, Panel, room as carpet, startMusic } from './pieces';
import { joinRound, Party, party, pickHoles, setParty, type Mate, type Start, type Stroke } from './party';
import { shoot, step, STEP, type Coat, type Hole, type Roll } from './rules';
import { hear } from './sounds';

/** The colour of each player's peg. */
export const PEGS = ['peg-red', 'peg-blue', 'peg-green', 'peg-yellow'];
const COATS: Coat[] = ['dry', 'wet', 'honey', 'magnet'];

/** Who gave no name is called "Player 3" by the server: said in the language of whoever reads it. */
const called = (s: Stage, name: string): string => { const n = /^Player (\d)$/.exec(name); return n ? s.say('player', n[1]) : name; };
export const mateName = (s: Stage, p: Party, m: Mate): string => (p.room && m.seat === p.room.me.seat ? s.say('you') : called(s, m.name));
const short = (text: string, most: number): string => (text.length > most ? text.slice(0, most - 1) + '…' : text);
const wide = (text: string): number => { let w = 0; for (const c of text) w += c < '\u2000' ? 0.55 : 1.02; return w; };
const peg = (p: Party, m: Mate): string => PEGS[p.mates.indexOf(m) % 4];

// ───────── On the board ─────────

/** The balls of the others: pale, with their peg above them; nothing touches them. */
export class Ghosts {
  private list: { m: Mate; balls: Group[]; pin: Group; roll: Roll | null; was: { x: number; y: number }; debt: number; x: number; y: number; hide: boolean }[];
  private s: Stage; private p: Party; private hole: Hole;
  constructor(s: Stage, p: Party, hole: Hole) {
    this.s = s; this.p = p; this.hole = hole;
    this.list = p.mates.map((m) => ({
      m, roll: null, was: { x: 0, y: 0 }, debt: 0, x: m.state.x, y: m.state.y, hide: false,
      balls: COATS.map((c) => { const g = new Group(s.ctx, look('ball-' + c), 5000, 0, L.ball - 2); g.fade(0.46); return g; }),
      pin: new Group(s.ctx, look(peg(p, m)), 5000, 0, L.effect - 1),
    }));
    this.list.forEach((g) => { g.pin.scale = 0.72; });
    this.rest();
  }
  /** Everybody where they lie now. */
  rest(): void { for (const g of this.list) { g.roll = null; g.x = g.m.state.x; g.y = g.m.state.y; } this.draw(); }
  private of(m: Mate) { return this.list.find((g) => g.m === m)!; }
  stroke(m: Mate, k: Stroke): void { const g = this.of(m); g.roll = shoot(k.state, k.turn, k.power); g.was = { x: k.state.x, y: k.state.y }; g.debt = 0; }
  step(dt: number): void {
    for (const g of this.list) if (g.roll) {
      g.debt = Math.min(g.debt + dt, 0.1);
      while (g.debt >= STEP && !g.roll.end) { g.debt -= STEP; g.was = { x: g.roll.x, y: g.roll.y }; step(this.hole, g.roll); }
      const jump = Math.hypot(g.roll.x - g.was.x, g.roll.y - g.was.y) > 20, k = g.roll.end || jump ? 1 : g.debt / STEP;
      g.x = mix(g.was.x, g.roll.x, k); g.y = mix(g.was.y, g.roll.y, k);
      // What their machine said counts; it is heard at about the same moment.
      if (g.roll.end) { if (g.roll.end === 'cup') this.s.fx.burst('pickup', this.hole.cup[0], this.hole.cup[1], { scale: 0.6 }); g.roll = null; }
    } else { const k = 1 - Math.exp(-dt * 8); g.x += (g.m.state.x - g.x) * k; g.y += (g.m.state.y - g.y) * k; }
    this.draw();
  }
  private draw(): void {
    const time = this.s.ctx.time.now;
    for (const g of this.list) {
      const own = g.m === this.p.man, out = g.m.gone || (this.p.done(g.m) && !g.roll), coat = g.roll?.coat ?? g.m.state.coat;
      g.balls.forEach((b, i) => b.at(own || out || COATS[i] !== coat || (!g.m.strokes && !g.roll) ? 5000 : g.x, g.y));
      // The own ball has its peg too on one device, so that it is clear whose stroke it is. At the start all lie on one spot.
      const show = !out && (own ? !this.p.room : g.m.strokes > 0);
      g.pin.at(show ? (own ? g.m.state.x : g.x) : 5000, (own ? g.m.state.y : g.y) + 34 + (own ? 3 * Math.sin(time * 2.4) : 0));
      if (own && this.busy) g.pin.at(5000, 0);
    }
  }
  /** The own ball is on its way: its peg waits. */
  busy = false;
}

/** The row of names under the board: who has how many strokes, whose stroke it is, and the clock. Returns what to do each frame. */
export function tags(s: Stage, p: Party): (dt: number) => void {
  const n = p.mates.length, w = Math.min(212, 700 / n - 8);
  const all = p.mates.map((m, i) => {
    const x = (i - (n - 1) / 2) * (w + 8), y = -634, face = s.skin('chip', x, y, w, 62, L.hud);
    const pin = new Group(s.ctx, look(peg(p, m)), x - w / 2 + 28, y + 2, L.hud + 1); pin.scale = 0.74; pin.refresh();
    const room = w - 100, full = short(mateName(s, p, m), s.lang === 'en' ? 9 : 7);
    // Four names on one row leave little room: who has none of their own is P1 to P4 there.
    const name = wide(full) * 20 > room && /^Player \d$/.test(m.name) ? 'P' + m.name.slice(-1) : full;
    const text = s.text(x - w / 2 + 46 + room / 2, y, name, Math.min(24, room / wide(name)), INK, L.hud + 1);
    const count = s.sign(x + w / 2 - 28, y + 1, '0', 28, INK, L.hud + 1);
    return { m, face, text, count, shown: '' };
  });
  const clock = s.sign(290, -506, '', 38, GOLD, L.hud + 1);
  let told = '';
  return () => {
    for (const t of all) {
      const done = p.done(t.m), show = t.m.gone ? '–' : done ? String(p.total(t.m)) : String(t.m.strokes), on = p.room ? !done && !t.m.gone : t.m === p.man && !p.complete;
      if (show !== t.shown) { t.shown = show; t.count.setText(show); }
      t.face.alpha = on ? 1 : 0.62; t.text.alpha = t.count.alpha = on ? 1 : 0.75;
    }
    const left = p.left, words = !p.complete && left < 45_000 ? `0:${String(Math.max(0, Math.min(45, Math.ceil(left / 1000)))).padStart(2, '0')}` : '';
    if (words !== told) { told = words; clock.setText(words); }
  };
}

/** What the others do, as it is heard. */
export function listen(s: Stage, p: Party, ghosts: Ghosts, note: (key: string) => void): void {
  p.onStroke = (m, k) => { ghosts.stroke(m, k); hear(s.ctx, 'hit', { volume: 0.18 }); };
  p.onRest = () => undefined;
  p.onLeft = (m) => s.shout(0, 180, s.say('hasLeft', called(s, m.name)), 36, CREAM, 1.2);
  p.onLine = (state) => {
    if (state === 'down') note('lineDown');
    if (state === 'back') note('tip' + p.hole);
    if (state === 'lost') { const q = new Panel(s, 320, s.say('lineLost')); q.button(0, -30, 380, 92, s.say('toTitle'), RED, 'title', () => { setParty(null); s.ctx.goto('title'); }); }
  };
  p.onFirst = () => { if (!p.done(p.man) && !p.complete) note('hurry'); };
  p.listen(s.ctx);
}

/** The score sheet between two holes and at the end. */
export class Sheet {
  constructor(s: Stage, p: Party) {
    const last = p.last, list = last ? p.order : p.mates, n = list.length, high = 430 + n * 74, w = 690, top = high / 2, best = p.order.filter((m) => !m.gone && p.total(m) === p.total(p.order[0]));
    const self = p.room ? p.man : null;
    const head = !last ? s.say('sheet', `${p.k + 1} / ${p.holes.length}`) : best.length > 1 ? s.say('tie') : best[0] === self ? s.say('youWin') : s.say('wins', short(mateName(s, p, best[0]), 10));
    const q = new Panel(s, high, head, w), cols = p.holes.length, left = -w / 2 + 226, right = w / 2 - 108, wideCol = (right - left) / cols, x = (i: number): number => left + (i + 0.5) * wideCol, small = Math.min(28, wideCol * 0.62);
    hear(s.ctx, last ? 'win' : 'star');
    let y = top - 104;
    p.holes.forEach((h, i) => q.sign(x(i), y, String(h), small, i > p.k ? '#a9b2c6' : INK));
    q.text(w / 2 - 70, y, s.say('sum'), 25, INK);
    list.forEach((m, i) => {
      const yy = y - 58 - i * 74, lead = last && best.includes(m), total = p.total(m);
      q.add(s.skin(lead ? 'tile' : 'chip', 0, yy, w - 44, 68, L.panel + 1));
      const pin = q.art(look(peg(p, m)), -w / 2 + 54, yy + 2, 0.8); pin.layer = L.panel + 2;
      const name = short(mateName(s, p, m), s.lang === 'en' ? 11 : 8), a = q.text(-w / 2 + 146, yy, name, Math.min(26, 136 / wide(name)), m.gone ? GREY : INK); a.layer = L.panel + 2;
      p.holes.forEach((_, k) => { const v = m.cards[k], par = v === undefined ? 0 : v - p.boards[k].par; q.sign(x(k), yy + 1, v === undefined ? (k <= p.k ? '–' : '·') : String(v), small, v === undefined ? '#a9b2c6' : par < 0 ? '#1f8a55' : par > 0 ? '#c8462f' : INK, L.panel + 2); });
      q.sign(w / 2 - 70, yy + 1, m.gone ? '–' : String(total), 34, lead ? '#b9780a' : INK, L.panel + 2);
      if (lead) s.fx.burst('confetti', 0, yy + 60, { layer: L.panel + 3 });
    });
    y -= 58 + n * 74 - 16;
    q.text(-w / 2 + 146, y, s.say('parRow'), 24, GREY);
    p.boards.forEach((b, i) => q.text(x(i), y, String(b.par), small * 0.86, GREY));
    q.text(w / 2 - 70, y, String(p.boards.slice(0, p.k + 1).reduce((a, b) => a + b.par, 0)), 25, GREY);
    const foot = -top + 76;
    if (!last) {
      if (!p.room || p.room.me.host) q.button(0, foot, 420, 96, s.say('next'), RED, 'next', () => p.next());
      if (p.room) {
        const t = q.text(0, p.room.me.host ? foot + 72 : foot + 10, '', 25, GREY);
        let told = -1;
        s.each(() => { const sec = Math.max(0, Math.ceil(p.rest / 1000)); if (sec !== told && t.alive) { told = sec; t.setText(s.say('hostNext', sec)); } });
      }
    } else if (p.room) {
      q.button(-150, foot, 320, 92, s.say('toRoom'), RED, 'room', () => s.ctx.goto('room'));
      q.button(170, foot, 260, 80, s.say('leave'), GREEN, 'leave', () => { p.room!.leave(); setParty(null); s.ctx.goto('title'); });
    } else {
      q.button(-150, foot, 320, 92, s.say('rematch'), RED, 'again', () => { void begin(s.ctx, p.mates.length, p.holes.length); });
      q.button(170, foot, 260, 80, s.say('toTitle'), GREEN, 'title', () => { setParty(null); s.ctx.goto('title'); });
    }
    if (last) { s.ctx.platform.event('level_end', { mode: p.room ? 'online' : 'one device', players: n, holes: cols }); ended = p.seed; }
  }
}
/** The round with this seed has been seen to its end here. */
let ended = -1;

let drawing = false;
/** The holes of a new round, out of those this player has opened. */
async function round(ctx: Ctx, count: number): Promise<Start> {
  const holes = pickHoles(count, nextHole(ctx), () => ctx.random.range(0, 1));
  return { holes: holes, boards: await Promise.all(holes.map((n) => holeOf(ctx, n))) };
}
/** The lengths to choose from: no longer than there are open holes. */
const lengths = (ctx: Ctx): number[] => { const open = nextHole(ctx), l = [3, 6, 9].filter((n) => n <= open); return l.length ? l : [open]; };
/** The one of them that is nearest to `n`. */
const fitting = (ctx: Ctx, n: number): number => lengths(ctx).filter((v, i) => v <= n || !i).pop()!;
/** One device: a new round. */
async function begin(ctx: Ctx, players: number, holes: number): Promise<void> {
  const start = await round(ctx, holes), names = Array.from({ length: players }, (_, i) => ({ seat: i, name: `Player ${i + 1}` }));
  setParty(new Party(start, names, null));
  ctx.platform.event('level_start', { mode: 'one device', players: players, holes: holes });
  ctx.goto('play', { friends: true });
}

// ───────── Choosing ─────────

interface Kept { players: number; holes: number }
const kept = (ctx: Ctx): Kept => ctx.save.get<Kept>('friends', { players: 2, holes: 3 });

/** Things on a page that is drawn again as a whole. */
class Page {
  private all: Actor[] = []; private groups: Group[] = [];
  private s: Stage;
  constructor(s: Stage) { this.s = s; }
  add(...a: Actor[]): Actor { this.all.push(...a); return a[0]; }
  art(name: string, x: number, y: number, scale = 1): void { const g = new Group(this.s.ctx, look(name), x, y, L.hud + 2); g.scale = scale; g.refresh(); this.groups.push(g); }
  button(x: number, y: number, w: number, h: number, label: string, color: string, tag: string, fn: () => void): void { this.add(...this.s.button(x, y, w, h, label, color, L.hud + 2, tag, fn)); }
  /** A row of small keys, one of them chosen. */
  keys(x: number, y: number, list: number[], now: number, tag: string, pick: (v: number) => void): void { list.forEach((v, i) => this.button(x + (i - (list.length - 1) / 2) * 104, y, 94, 74, String(v), v === now ? GOLD : BLUE, `${tag}-${v}`, () => pick(v))); }
  clear(): void { for (const a of this.all) if (a.alive) a.kill(); for (const g of this.groups) g.kill(); this.all = []; this.groups = []; }
}
/** Small text in a panel, never wider than `most`. */
const fit = (text: string, size: number, most: number): number => Math.min(size, most / wide(text));

export function friendsScene(ctx: Ctx): void {
  const s = new Stage(ctx), page = new Page(s), pick = kept(ctx);
  setParty(null);
  s.keys.free = true; startMusic(ctx); carpet(s);
  s.skin('banner', 0, 600, 560, 110, L.hud - 2); s.sign(0, 606, s.say('friends'), 46, CREAM, L.hud);
  s.skin('panel', 0, 226, 660, 600, L.hud); s.skin('panel', 0, -296, 660, 390, L.hud);
  s.pic('one-device', -232, 438, L.hud + 1, 1.05); s.pic('online', -232, -190, L.hud + 1, 1.05);
  for (const [key, y] of [['oneDevice', 438], ['online', -190]] as const) { const t = s.say(key); s.text(72, y, t, fit(t, 32, 400), INK, L.hud + 1); }
  s.text(-200, 316, s.say('players'), 27, INK, L.hud + 1); s.text(-200, 218, s.say('length'), 27, INK, L.hud + 1);
  if (nextHole(ctx) < holeCount(ctx)) { const t = s.say('onlyOpen'); s.text(0, -26, t, fit(t, 24, 580), GREY, L.hud + 1); }
  const draw = (): void => {
    page.clear();
    const set = (more: Partial<Kept>): void => { Object.assign(pick, more); ctx.save.set('friends', pick); draw(); };
    page.keys(104, 316, [2, 3, 4], pick.players, 'players', (v) => set({ players: v }));
    page.keys(104, 218, lengths(ctx), fitting(ctx, pick.holes), 'holes', (v) => set({ holes: v }));
    for (let i = 0; i < pick.players; i++) page.art(PEGS[i], (i - (pick.players - 1) / 2) * 64, 128, 0.95);
    page.button(0, 46, 420, 94, s.say('begin'), RED, 'start', () => { if (drawing) return; drawing = true; void begin(ctx, pick.players, fitting(ctx, pick.holes)).finally(() => { drawing = false; }); });
    page.button(0, -308, 420, 94, s.say('create'), RED, 'create', () => ctx.goto('room', { open: true }));
    page.button(0, -416, 420, 80, s.say('enterCode'), PLUM, 'code', () => ctx.goto('code'));
    page.button(0, -576, 340, 84, s.say('toTitle'), PLUM, 'title', () => ctx.goto('title'));
  };
  draw();
}

const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
export function codeScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), word = (data as { word?: string } | undefined)?.word;
  let typed = '';
  s.keys.free = true; startMusic(ctx); carpet(s);
  s.skin('banner', 0, 600, 560, 110, L.hud - 2); s.sign(0, 606, s.say('enterCode'), 44, CREAM, L.hud);
  s.skin('panel', 0, 60, 690, 900, L.hud);
  const slots = [0, 1, 2, 3, 4].map((i) => { s.skin('tile', (i - 2) * 112, 408, 100, 112, L.hud + 1); return s.sign((i - 2) * 112, 412, '', 54, INK, L.hud + 2); });
  const note = s.text(0, 318, word ? s.say(word) : '', 26, '#c8462f', L.hud + 2);
  const show = (): void => slots.forEach((t, i) => t.setText(typed[i] ?? ''));
  [...LETTERS, '<'].forEach((c, i) => s.button(-264 + (i % 6) * 105.6, 234 - Math.floor(i / 6) * 102, 98, 88, c, c === '<' ? RED : BLUE, L.hud + 2, 'key-' + c, () => {
    if (c === '<') typed = typed.slice(0, -1); else if (typed.length < 5) typed += c;
    note.setText(''); show();
    if (typed.length === 5 && c !== '<') ctx.goto('room', { code: typed });
  }));
  s.button(0, -560, 340, 84, s.say('leave'), PLUM, L.hud, 'back', () => ctx.goto('friends'));
}

// ───────── The room ─────────

const REASON = { 'no-room': 'noRoom', full: 'full', playing: 'playing', offline: 'offline' } as const;
let holes = 3;

export function roomScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), want = (data ?? {}) as { open?: boolean; code?: string }, n = net(ctx);
  s.keys.free = true; startMusic(ctx); carpet(s);
  if (n.room) { inside(s, n.room); return; }
  const wait = s.sign(0, 60, s.say('connect'), 44, CREAM, L.hud);
  holes = fitting(ctx, kept(ctx).holes);
  void (want.code ? n.join(want.code) : n.create({ max: 4 })).then((room) => { wait.kill(); inside(s, room); }, (e: NetError) => ctx.goto('code', { word: REASON[e.reason] ?? 'offline' }));
}

function inside(s: Stage, room: Room): void {
  const { ctx } = s, page = new Page(s);
  s.skin('banner', 0, 600, 560, 110, L.hud - 2); s.sign(0, 606, s.say('codeTitle'), 42, CREAM, L.hud);
  s.skin('panel', 0, 26, 690, 980, L.hud);
  s.sign(0, 424, [...room.code].join(' '), 88, GOLD, L.hud + 1);
  const t = s.say('shareCode');
  s.text(0, 340, t, fit(t, 27, 620), GREY, L.hud + 1);
  let again = false, calm = 0, count = room.peers.length;
  const tell = (): void => { if (room.me.host) room.send('holes', holes); };
  const draw = (): void => {
    page.clear(); again = false;
    const host = room.me.host, others = room.peers.filter((p) => !p.me), all = others.length > 0 && others.every((p) => p.ready && p.here);
    for (let i = 0; i < room.max; i++) {
      const p = room.peers.find((q) => q.seat === i), y = 252 - i * 92;
      page.add(s.skin(p?.me ? 'tile' : 'chip', 0, y, 620, 82, L.hud + 1)).alpha = p ? 1 : 0.5;
      page.art(PEGS[i], -262, y + 2, p ? 1 : 0.7);
      const name = p ? (p.me ? s.say('you') : called(s, p.name)) : s.say('free');
      page.add(s.text(-90, y, name, fit(name, 31, 270), p ? INK : GREY, L.hud + 2));
      if (p) { const w = p.here ? s.say(p.ready ? 'isReady' : 'notReady') : '…'; page.add(s.text(205, y, w, fit(w, 27, 170), p.ready ? '#1f8a55' : GREY, L.hud + 2)); }
    }
    page.add(s.text(-200, -146, s.say('length'), 28, INK, L.hud + 2));
    if (host) {
      page.keys(104, -146, lengths(ctx), holes, 'holes', (v) => { holes = v; ctx.save.set('friends', { ...kept(ctx), holes: v }); tell(); draw(); });
      if (nextHole(ctx) < holeCount(ctx)) { const w = s.say('onlyOpen'); page.add(s.text(0, -214, w, fit(w, 25, 600), GREY, L.hud + 2)); }
    }
    else { page.add(s.sign(0, -146, String(holes), 42, INK, L.hud + 2)); const w = s.say('hostPicks'); page.add(s.text(0, -214, w, fit(w, 25, 600), GREY, L.hud + 2)); }
    if (host) {
      if (all) page.button(0, -344, 440, 108, s.say('begin'), RED, 'start', () => { if (!drawing && room.me.host) { drawing = true; void round(ctx, holes).then((d) => { if (room.me.host && room.phase === 'lobby') room.start(d); }).finally(() => { drawing = false; }); } });
      else { const w = s.say(others.length ? 'notAll' : 'waiting'); page.add(s.text(0, -344, w, fit(w, 31, 600), INK, L.hud + 2)); }
    } else page.button(0, -344, 440, 108, s.say(room.me.ready ? 'unready' : 'ready'), room.me.ready ? PLUM : RED, 'ready', () => room.ready(!room.me.ready));
    page.button(0, -560, 340, 84, s.say('leave'), PLUM, 'leave', () => { room.leave(); setParty(null); ctx.goto('title'); });
  };
  // Drawn again a moment after news from the others, never while a finger is on a button or its press is still being shown.
  s.each((dt) => { calm = ctx.input.pointer.down ? 0 : calm + dt; if (again && calm > 0.3) draw(); });
  room.on('holes', (d, p) => { if (p.me || !p.host) return; holes = d as number; again = true; });
  room.onPeers(() => { if (room.peers.length !== count) { if (room.peers.length > count) hear(ctx, 'star', { volume: 0.6 }); count = room.peers.length; tell(); } again = true; });
  room.onHost(() => { if (room.me.host) { holes = fitting(ctx, holes); tell(); } again = true; });
  room.onLine((state) => { if (state === 'lost') ctx.goto('code', { word: 'offline' }); });
  room.onStart(() => play(ctx));
  if (room.round) {
    // Back from the last sheet before the round is closed: stay. After a reload: on with the round.
    if (ended !== room.round.seed) { play(ctx); return; }
    if (room.me.host) room.finish();
  }
  room.ready(room.me.host);
  tell(); draw();
}
function play(ctx: Ctx): void {
  joinRound(ctx);
  ctx.platform.event('level_start', { mode: 'online', players: party()!.mates.length, holes: party()!.holes.length });
  ctx.goto('play', { friends: true });
}

/** A page opened by an invite link goes straight to the room, once. */
let invited = false;
export function invitation(ctx: Ctx): string | null {
  const n = net(ctx);
  if (invited || !n.invited) return null;
  invited = true;
  return n.invited;
}
