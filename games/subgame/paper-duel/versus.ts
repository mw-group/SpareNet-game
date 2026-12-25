// Paper Duel, two people against each other: choosing the cards, the match, its end. On one device the desk turns
// to whoever plays and the hands stay covered while it is passed on; online every machine shows its own player below.
//
// Nothing changes the match but a Move that has come in through `inbox`. Online the moves of both arrive there in the
// same order on both machines, one's own moves too, so both see the same match, also after opening the page again.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type Room } from '../../../engine/api/net';
import { Duel, other, type Event, type Move, type Seat, type View } from './duel';
import * as FX from './effects';
import { BLUE, clamp, CREAM, easeBack, easeOut, GOLD, Group, H, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { look } from './look';
import { CARD_H, CARD_W, deskTop, draw, guards, lookUp, makeCard, moveArt, Panel, showDuelHelp, startMusic, stick } from './pieces';
import { cardOf, costOf, DUEL, FOLDS, PLACES, type Beast, type Card } from './rules';
import { hear } from './sounds';
import { cardName, duelText, wrap } from './words';

export interface Match { seed: number; first: Seat; wins: [number, number] }
/** A match on one device, kept so that a closed page does not end it. */
export interface Kept { match: Match; moves: Move[] }

const PLACE_X = [-230, 0, 230];
/** The own row and strip below, the friend's above. */
const ROW_Y = [112, 398];
const STRIP_Y = [-92, 628];
const HAND_Y = -415;
const BACKS_Y = 560;
const MID_Y = 256;
/** Seconds for a turn online, for a card before the match, for a turn after one that ran out without a card, and how long the other machine waits before it ends the turn. */
const TURN = 60, PICK = 40, SHORT = 20, GRACE = 14;
const MINT = '#8fe0a8', SKY = '#a9c8ff', PINK = '#ff8a7a';

interface BeastView { card: Card; group: Group; str: Actor; might: Actor; creases: Group | null; count: number; tag: Actor; leap: number; hop: number; hurt: number; fear: number }
interface HandView { card: Card; group: Group; up: number; x: number; y: number; toX: number; toY: number; scale: number }

class Versus {
  private s: Stage;
  private duel: Duel;
  /** Who sits below. */
  private seat: Seat;
  private table: View;
  private inbox: Move[] = [];
  private busy = false;
  /** A panel of a one-device match, or the sheet that covers the hands, stops everything. */
  private covered = false;
  /** A move is on its way to the other machine and back. */
  private sent = -1;
  private born = 0;
  private alive = true;
  private limit = TURN;
  private left = TURN;
  private lastCall = 99;
  private played = false;
  /** Who let the last turn run out without a card. */
  private idle = [false, false];
  private missing = false;
  private panel: Panel | null = null;
  private ending = false;
  private gone = false;
  private moves: Move[] = [];

  private ctx: Ctx;
  private match: Match;
  private room: Room | null;

  constructor(ctx: Ctx, match: Match, room: Room | null, moves: Move[] = []) {
    this.ctx = ctx; this.match = match; this.room = room;
    this.s = new Stage(ctx);
    startMusic(ctx);
    this.duel = new Duel(match.seed, match.first);
    this.seat = room ? (room.round!.players.findIndex((p) => p.me) === 1 ? 1 : 0) : 0;
    this.table = this.duel.view();
    deskTop(this.s);
    if (room) this.connect(room);
    for (const m of moves) { this.duel.apply(m); this.moves.push(m); }
    ctx.platform.event('level_start', { mode: room ? 'online' : 'duo' });
    this.left = this.limit = this.duel.phase === 'pick' ? PICK : TURN;
    if (room) this.drawPick(); else this.nextPicker();
  }

  // ───────── The line ─────────
  private connect(room: Room): void {
    this.ctx.save.set('room', room.code);
    room.on('move', (d) => this.inbox.push(d as Move));
    room.onGone(() => {
      this.gone = true;
      if (this.duel.phase !== 'over') { this.duel.give(other(this.seat)); void this.finish(); } else if (this.panel && this.ending) this.result();
    });
    room.onPeers(() => { this.missing = room.peers.some((p) => !p.here); });
    room.onLine((l) => {
      this.missing = l === 'down';
      if (l === 'lost') { this.gone = true; if (this.duel.phase !== 'over') { this.duel.give(this.seat); void this.finish(); } else if (this.panel && this.ending) this.result(); }
    });
    room.onStart(() => this.ctx.goto('versus'));
  }
  private act(m: Move): void {
    if (this.room) { this.sent = this.duel.count; this.room.send('move', m); } else this.inbox.push(m);
  }
  private name(seat: Seat): string { return this.room ? this.s.say(seat === this.seat ? 'you' : 'friend') : this.s.say(seat ? 'p2' : 'p1'); }

  // ───────── The clock of the match ─────────
  update(dt: number): void {
    if (!this.alive) return;
    this.born += dt;
    if (!this.busy && !this.covered && this.inbox.length) this.take();
    this.tickClock(dt);
    if (this.board) this.board(dt);
  }

  private take(): void {
    // Opened again, or away for a while: what was missed is not played out piece by piece.
    const again = !!this.room && this.born < 0.6 && !!this.room.round && this.room.now() - this.room.round.at > 4000;
    const quick = again || this.inbox.filter((m) => m.kind === 'end').length > 1;
    while (this.inbox.length) {
      const m = this.inbox.shift()!, was = this.duel.phase, turn = this.duel.now;
      const list = this.duel.apply(m);
      if (!list) { if (m.kind !== 'pick' && m.n < this.duel.count && this.sent < this.duel.count) this.sent = -1; continue; }
      this.sent = -1;
      if (!this.room) { this.moves.push(m); this.ctx.save.set('duo', { match: this.match, moves: this.moves } satisfies Kept); }
      if (was === 'pick') {
        if (m.kind === 'pick' && m.seat === this.seat) { this.left = this.limit = PICK; if (this.duel.phase === 'pick') { if (this.room) this.drawPick(); else this.nextPicker(); } }
        if (this.duel.phase === 'pick') continue;
        this.left = this.limit = TURN;
        if (!this.room) { this.pass(this.duel.now, () => { this.openBoard(); void this.playOut(list); }); return; }
        this.openBoard();
        if (quick) { this.show(this.duel.view()); this.ready(); continue; }
        void this.playOut(list);
        return;
      }
      if (m.kind === 'end') { this.idle[turn] = !!m.late; this.limit = this.idle[this.duel.now] ? SHORT : TURN; this.played = false; this.left = this.limit; this.lastCall = 99; } else { this.played = true; if (this.limit === SHORT) { this.left += TURN - SHORT; this.limit = TURN; } }
      if (quick && this.duel.phase === 'play' && this.inbox.length) continue;
      if (quick) { this.show(this.duel.view()); if (this.phaseOver()) { void this.finish(); return; } this.ready(); continue; }
      void this.playOut(list);
      return;
    }
  }
  private phaseOver(): boolean { return this.duel.phase === 'over'; }

  private tickClock(dt: number): void {
    if (!this.room || this.busy || this.missing || this.duel.phase === 'over' || this.inbox.length) return;
    this.left -= dt;
    const mine = this.duel.phase === 'pick' ? this.duel.picked[this.seat].length < DUEL.picks : this.duel.now === this.seat;
    if (mine && this.left < 10 && this.left > 0 && Math.ceil(this.left) < this.lastCall) { this.lastCall = Math.ceil(this.left); if (this.lastCall % 3 === 0) hear(this.ctx, 'pick', { volume: 0.4 }); }
    if (this.left > (mine ? 0 : -GRACE)) return;
    // Time is up. The other machine says so too, in case this one sleeps.
    this.left = mine ? 5 : 0;
    if (this.duel.phase === 'pick') {
      const seat = mine ? this.seat : other(this.seat), at = this.duel.picked[seat].length;
      if (at < DUEL.picks) this.act({ n: 0, kind: 'pick', seat: seat, at: at, card: mine ? this.chosenPick : 0 });
    } else this.act({ n: this.duel.count, kind: 'end', late: !this.played });
  }

  // ───────── Before the match: both choose from the same cards ─────────
  private pickParts: { kill: () => void }[] = [];
  private chosenPick = 0;
  private clearPick(): void { for (const p of this.pickParts) p.kill(); this.pickParts = []; }
  private keep<T extends Actor>(...all: T[]): void { for (const a of all) this.pickParts.push({ kill: () => { if (a.alive) a.kill(); } }); }

  /** One device: whoever has not chosen yet, else on to the match. */
  private nextPicker(): void {
    const d = this.duel;
    if (d.phase !== 'pick') { this.pass(d.now, () => { this.openBoard(); this.show(d.view()); this.ready(); }); return; }
    const who: Seat = d.picked[0].length < DUEL.picks ? 0 : 1, at = d.picked[who].length;
    if (at === 0 || this.born < 0.1) { this.clearPick(); this.pass(who, () => this.drawPick()); return; }
    this.drawPick();
  }

  private drawPick(): void {
    this.clearPick();
    const { s, ctx, duel: d, seat } = this, at = d.picked[seat].length, mine = d.picked[seat];
    this.chosenPick = 0;
    if (s.pad || s.led) s.lead(-226, 200);
    const done = at >= DUEL.picks;
    const note = s.text(0, 512, s.say('sameCards'), 25, GOLD, L.hud);
    let down = false;
    this.keep(s.sign(0, 580, done ? s.say('friendPicks') : s.say('pickOne', `${at + 1} / ${DUEL.picks}`), s.lang === 'en' ? 38 : 46, CREAM, L.hud), note);
    // What has been taken so far lies in a row below.
    mine.forEach((c, i) => { const g = makeCard(s, d.offers[i][c], (i - (DUEL.picks - 1) / 2) * 118, -520, L.card); g.scale = 0.66; g.refresh(); this.pickParts.push(g); });
    if (this.room) { const b = s.box(0, 462, 300, 8, GOLD, L.hud, 4); this.keep(b); const e = { on: true }; this.pickParts.push({ kill: () => { e.on = false; } }); s.each(() => { if (!e.on) return; b.scaleX = done ? 0 : clamp(this.left / this.limit, 0, 1); if (down !== this.missing) { down = this.missing; note.setText(s.say(down ? 'lineDown' : 'sameCards')); } }); }
    this.keep(...s.icon('btn-pause', 306, 640, 1, L.hud, 'pause', () => this.menu()));
    if (done) return;
    const cards = d.offers[at], info = s.text(0, -132, '', 26, INK, L.hud + 1);
    this.keep(info, s.skin('note', 0, -132, 690, 160, L.hud));
    const mark = (): void => info.setText(cardName(cards[this.chosenPick], s.lang) + '\n' + wrap(duelText(cards[this.chosenPick], s.lang), 25));
    let up = 0, on = true, taken = 0;
    const rings = cards.map((_, i) => s.box(-226 + i * 226, 200, 232, 340, GOLD, L.desk, 28));
    const views = cards.map((c, i) => {
      const x = -226 + i * 226, g = makeCard(s, c, x, 195, L.card, ['card', c.id]), area = s.box(x, 200, 214, 340, '#ffffff', L.card + 1);
      area.alpha = 0.004;
      s.spot(area, () => { if (taken || this.covered) return; hear(ctx, 'pick', { volume: 0.85 }); this.chosenPick = i; up = 0; mark(); }, { w: 0, enter: true, next: 'take' });
      this.keep(area, ctx.world.spawn({ x: x, y: 195, tags: ['button', 'pick-' + i] }));
      this.pickParts.push(g);
      return g;
    });
    this.keep(...rings);
    this.pickParts.push({ kill: () => { on = false; } });
    s.each((dt) => {
      if (!on) return;
      views.forEach((g, i) => {
        const me = i === this.chosenPick;
        g.scale += ((me ? 1.45 : 1.25) - g.scale) * Math.min(1, dt * 12);
        if (me) { up = Math.min(1, up + dt / 0.5); lookUp(g, up); } else lookUp(g, 0);
        g.at(-226 + i * 226, 200 + (me ? 5 : 0) + 2.5 * Math.sin(ctx.time.now * 1.1 + i * 1.4));
        rings[i].alpha = me ? 0.85 : 0;
      });
    });
    mark();
    this.keep(...s.button(0, -290, 440, 100, s.say('take'), RED, L.hud, 'take', () => {
      if (taken || this.covered) return;
      taken = 1;
      hear(ctx, 'draw', { volume: 0.85 });
      this.act({ n: 0, kind: 'pick', seat: this.seat, at: at, card: this.chosenPick });
    }));
  }

  // ───────── Passing the device on ─────────
  private pass(to: Seat, then: () => void): void {
    const { s } = this;
    this.covered = true;
    this.seat = to;
    s.depth++;
    const all: Actor[] = [s.pic('bg-desk', 0, 0, L.shade)];
    all[0].onTap(() => undefined);
    all.push(s.pic('card-back', 0, 210, L.panel, 1.5), s.sign(0, -30, s.say('passTo'), 34, CREAM, L.panel), s.sign(0, -100, this.name(to), 72, GOLD, L.panel), s.text(0, -180, s.say('passNote'), 25, CREAM, L.panel));
    all.push(...s.button(0, -310, 440, 100, s.say('ready'), RED, L.panel, 'ready', () => { for (const a of all) if (a.alive) a.kill(); s.depth--; this.covered = false; then(); }));
    hear(this.ctx, 'turn', { volume: 0.7 });
  }

  // ───────── The board ─────────
  private board: ((dt: number) => void) | null = null;
  private show: (v: View) => void = () => undefined;
  private playEvent: (e: Event) => Promise<void> = async () => undefined;
  private ready: () => void = () => undefined;
  /** Everything of the old view goes when the device changes hands. */
  private turnRound: () => void = () => undefined;

  private wait(t: number): Promise<void> { return this.s.run(t, () => undefined); }

  private async playOut(list: Event[]): Promise<void> {
    this.busy = true;
    const { duel: d } = this;
    for (const e of list) {
      // On one device the next hand stays covered: its cards come after the device has been passed on.
      if (!this.room && e.what === 'turn' && e.seat !== this.seat) { await this.wait(0.5); break; }
      await this.playEvent(e);
      if (!this.alive) return;
    }
    if (d.phase === 'over') { this.show(d.view()); await this.finish(); return; }
    if (!this.room && d.now !== this.seat) {
      this.pass(d.now, () => { this.turnRound(); this.show(d.view()); this.busy = false; this.ready(); });
      return;
    }
    this.show(d.view());
    this.busy = false;
    this.ready();
  }

  private openBoard(): void {
    this.clearPick();
    if (this.board) { this.turnRound(); return; }
    const { s, ctx } = this;
    const sound = (name: string, volume = 0.95): void => hear(ctx, name, { volume: volume });
    const row = (seat: Seat): 0 | 1 => (seat === this.seat ? 0 : 1);
    const low = (): Seat => this.seat;
    const myTurn = (): boolean => !this.busy && !this.covered && this.sent < 0 && this.duel.phase === 'play' && this.duel.now === this.seat;

    // ── the two rows ──
    const labels = ROW_Y.map((y, r) => PLACE_X.map((x, i) => {
      s.pic('slot', x, y, L.desk);
      if (!r) ctx.world.spawn({ x: x, y: y, tags: ['button', 'place-' + i] });
      return s.text(x, y, r ? '' : s.say('empty'), 25, CREAM, L.desk + 2);
    }));
    const glow = PLACE_X.map((x) => { const a = s.box(x, ROW_Y[0], 200, 250, GOLD, L.desk + 1, 20); a.alpha = 0; return a; });

    // ── the two strips ──
    const badge = (x: number, y: number): { set: (n: number) => void; bump: () => void } => {
      const all = [s.pic('shield', x, y, L.hud + 2), s.sign(x, y - 1, '0', 27, CREAM, L.hud + 3)];
      return { set: (n) => { all[1].setText(String(n)); for (const a of all) a.visible = n > 0; }, bump: () => { void s.run(0.24, (k) => { for (const a of all) a.scaleX = a.scaleY = 1 + 0.22 * Math.sin(k * Math.PI); }); } };
    };
    const strips = STRIP_Y.map((y) => {
      s.pic('ruler', 0, y, L.hud - 2);
      const bar = s.bar(-196, y, 212, 38, L.hud), icon = new Group(ctx, look('heart'), -314, y, L.hud + 3), text = s.sign(-190, y + 1, '0', 25, CREAM, L.hud + 3), guard = badge(-58, y);
      return { bar: bar, icon: icon, text: text, guard: guard, hit: 0, heart: DUEL.heart };
    });
    s.each((dt) => { for (const p of strips) { p.hit = Math.max(0, p.hit - dt / 0.6); p.icon.scale = 0.7 + (p.heart < DUEL.heart * 0.3 ? 0.05 : 0.02) * Math.sin(ctx.time.now * 2) - 0.16 * Math.sin(p.hit * Math.PI); p.icon.refresh(); } });
    const friend = s.sign(108, STRIP_Y[1], this.name(other(low())), 27, CREAM, L.hud);
    s.icon('btn-pause', 306, STRIP_Y[1], 1, L.hud, 'pause', () => this.menu());
    s.box(55, STRIP_Y[0], 152, 56, '#4a2a16', L.hud - 1, 28).alpha = 0.75;
    const sheets = Array.from({ length: 6 }, () => s.pic('fold', 0, STRIP_Y[0], L.hud + 1));
    let lastFolds = 0;
    const nudgeFolds = (from: number, to: number): void => { void s.run(0.35, (k) => sheets.forEach((a, i) => { if (i >= from && i < to) a.scaleX = a.scaleY = 1 + 0.3 * Math.sin(k * Math.PI); })); };
    const showFolds = (n: number): void => {
      if (n !== lastFolds) nudgeFolds(Math.min(n, lastFolds), Math.max(n, lastFolds));
      lastFolds = n;
      const total = clamp(n, FOLDS, sheets.length);
      sheets.forEach((a, i) => { a.visible = i < total; a.x = 55 + (i - (total - 1) / 2) * (total > 4 ? 26 : 44); a.alpha = i < n ? 1 : 0.3; });
    };
    const endParts = s.button(238, STRIP_Y[0], 214, 76, s.say('endTurn'), RED, L.hud + 1, 'end', () => { if (myTurn()) { choose(null); this.act({ n: this.duel.count, kind: 'end' }); } });

    s.skin('note', 0, -204, 716, 118, L.hud - 1);
    const info = s.text(0, -204, '', 24, INK, L.hud), tell = (text: string): void => info.setText(wrap(text, 28));
    for (const [x, alpha] of [[-318, 1], [-112, 0.5]]) for (const d of [4, 0]) s.pic('card-back', x + d, -622 - d, L.hud - 1, 0.32).alpha = alpha;
    const deckText = s.text(-230, -622, s.say('deck', 0), 24, CREAM, L.hud), usedText = s.text(-24, -622, s.say('used', 0), 24, CREAM, L.hud);
    const mineName = s.text(230, -622, this.name(low()), 26, GOLD, L.hud);

    // ── whose turn it is, and the calm clock of an online match ──
    const turnText = s.sign(0, MID_Y + (this.room ? 8 : 0), s.say('yourTurn'), 26, CREAM, L.hud), clock = s.box(0, MID_Y - 18, 260, 7, GOLD, L.hud, 3);
    clock.visible = !!this.room;
    let turnSaid = '';
    s.each(() => {
      const d = this.duel, mine = d.now === low();
      const line = d.phase === 'over' ? '' : this.missing ? s.say('lineDown') : (mine ? s.say('yourTurn') : s.say('turnOf', this.name(d.now))) + (this.room && this.left < 10 && !this.busy ? '   ' + Math.max(0, Math.ceil(this.left)) : '');
      if (line !== turnSaid) { turnSaid = line; turnText.setText(line); }
      clock.scaleX = this.busy ? clock.scaleX : clamp(this.left / this.limit, 0.001, 1);
      clock.alpha = mine ? 0.9 : 0.4;
    });

    // ── the friend's hand: only the backs ──
    let backs: Actor[] = [];
    const showBacks = (n: number): void => {
      while (backs.length > n) backs.pop()!.kill();
      while (backs.length < n) backs.push(s.pic('card-back', 0, BACKS_Y, L.desk + 3, 0.34));
      backs.forEach((a, i) => { a.x = (i - (n - 1) / 2) * 40; });
    };

    // ── animals ──
    const beasts: (BeastView | null)[][] = [[null, null, null], [null, null, null]];
    const makeBeast = (b: Beast, r: number, place: number): BeastView => {
      const x = PLACE_X[place], y = ROW_Y[r];
      const g = new Group(ctx, [['r', 5, -7, 176, 226, '#00000050', 16], ['i', r ? 'card-plum' : 'card-green', 0, 0, 180, 232]], x, y, L.beast);
      draw(s, g, b.card.id, 0, 22, 1.42, L.beast + 1);
      g.add(new Group(ctx, [['i', 'tag-green', -42, -84, 82, 44], ['i', guards(b.card) ? 'tag-blue' : 'tag-red', 42, -84, 82, 44], ['i', 'heart', -64, -84, 32, 32], ['i', guards(b.card) ? 'shield' : 'dart', 21, -84, guards(b.card) ? 29 : 36, guards(b.card) ? 31 : 20]], x, y, L.beast + 2));
      return { card: b.card, group: g, str: stick(s, g, -28, -83, '0', 30, CREAM, L.beast + 3), might: stick(s, g, 58, -83, '0', b.card.id === 'rabbit' ? 24 : 30, CREAM, L.beast + 3), creases: null, count: -1, tag: ctx.world.spawn({ x: x, y: y, tags: [r ? 'theirs' : 'beast', 'b' + place, b.card.id] }), leap: 0, hop: 0, hurt: 0, fear: 0 };
    };
    const dropBeast = (r: number, place: number): void => {
      const v = beasts[r][place];
      if (!v) return;
      v.group.kill(); v.creases?.kill(); v.tag.kill();
      beasts[r][place] = null;
    };
    const showDesk = (t: View): void => [low(), other(low())].forEach((seat, r) => t[seat].desk.forEach((b, i) => {
      labels[r][i].visible = !b;
      if (!b) { dropBeast(r, i); return; }
      if (beasts[r][i]?.card !== b.card) { dropBeast(r, i); beasts[r][i] = makeBeast(b, r, i); }
      const v = beasts[r][i]!;
      v.str.setText(String(b.str));
      v.might.setText(Math.max(0, t[seat].might[i] - (guards(b.card) || b.card.id === 'hedgehog' ? 0 : t[seat].stuck)) + (b.card.id === 'rabbit' ? '×2' : ''));
      if (v.count === b.creases) return;
      v.creases?.kill();
      v.count = b.creases;
      const shown = Math.min(6, b.creases);
      v.creases = shown ? new Group(ctx, Array.from({ length: shown }, (_, k) => ['i', 'gold', (k - (shown - 1) / 2) * 24, 0, 30, 30] as ['i', string, number, number, number, number]), PLACE_X[i], ROW_Y[r] - 54, L.beast + 3) : null;
    }));
    /** What the animal across would do to this place now. */
    const threat = (seat: Seat, i: number): number => {
      const o = this.table[other(seat)], b = o.desk[i];
      return !b || o.held || guards(b.card) || b.card.id === 'hedgehog' ? 0 : Math.max(0, o.might[i] - o.stuck) * (b.card.id === 'rabbit' ? 2 : 1);
    };
    s.each((dt) => beasts.forEach((list, r) => list.forEach((v, i) => {
      if (!v) return;
      const seat = r ? other(low()) : low(), b = this.table[seat].desk[i];
      // It ducks when the animal across would tear it with its next blow.
      v.fear += ((!this.busy && b && threat(seat, i) >= b.str ? 1 : 0) - v.fear) * Math.min(1, dt * 4);
      v.leap = Math.max(0, v.leap - dt / 0.42); v.hop = Math.max(0, v.hop - dt / 0.6); v.hurt = Math.max(0, v.hurt - dt / 0.45);
      const t = ctx.time.now * 1.3 + i * 1.7 + r * 0.9, leap = Math.sin(v.leap * Math.PI), hop = Math.sin(v.hop * Math.PI), hurt = Math.sin(v.hurt * Math.PI);
      moveArt(v.group, 22 + 2.5 * Math.sin(t) + (r ? -60 : 74) * leap + 18 * hop - 9 * v.fear, 1.42 * (1 + 0.02 * Math.sin(t) + 0.24 * leap + 0.05 * hop - 0.09 * v.fear), 1.5 * Math.sin(t * 0.5) - 5 * Math.sin(v.hop * Math.PI * 2));
      v.group.angle = (i - 1 || 0.6) * (r ? 5 : -5) * hurt;
      v.group.refresh();
    })));

    // ── the own hand ──
    let hand: HandView[] = [], sentCard: { card: Card; x: number; y: number } | null = null, chosen: HandView | null = null;
    let drag: { x: number; y: number; moved: boolean; before: HandView | null } | null = null;
    const layHand = (): void => {
      const gap = Math.min(142, (W - CARD_W - 16) / Math.max(1, hand.length - 1));
      hand.forEach((v, i) => {
        const x = (i - (hand.length - 1) / 2) * gap;
        v.toX = v === chosen ? clamp(x, -272, 272) : x;
        v.toY = HAND_Y + (v === chosen ? 26 : 0);
        v.group.layer = v === chosen ? L.lifted : L.card + i;
      });
    };
    const showHand = (list: Card[]): void => {
      const next = list.map((c) => hand.filter((v) => v.card === c)[0] ?? { card: c, group: makeCard(s, c, -250, -640, L.card, ['card', c.id]), up: 1, x: -250, y: -640, toX: 0, toY: HAND_Y, scale: 0.3 });
      for (const v of hand) if (next.indexOf(v) < 0) {
        const own = sentCard && sentCard.card === v.card, x = own ? sentCard!.x : -108, y = own ? sentCard!.y : -622, x0 = v.x, y0 = v.y, size = v.scale;
        v.group.layer = own ? L.fly : L.lifted;
        void s.run(0.28, (k) => { const e = easeOut(k); v.group.scale = mix(size, own ? 0.7 : 0.32, e); v.group.fade(Math.min(1, (1 - k) * 3)); v.group.at(mix(x0, x, e), mix(y0, y, e)); }).then(() => v.group.kill());
      }
      sentCard = null;
      hand = next;
      if (chosen && hand.indexOf(chosen) < 0) chosen = null;
      layHand();
    };
    s.each((dt) => {
      const p = ctx.input.pointer, mine = this.duel.now === low(), folds = this.table[low()].folds;
      for (const v of hand) {
        const held = v === chosen && !!drag && drag.moved, k = Math.min(1, dt * (held ? 30 : 13));
        v.x += ((held ? p.x : v.toX) - v.x) * k; v.y += ((held ? p.y + 60 : v.toY) - v.y) * k;
        v.scale += ((v === chosen ? (held ? 0.85 : 1.1) : 1) - v.scale) * k;
        const alpha = mine && costOf(v.card) > folds ? 0.6 : 1;
        if (v.group.alpha !== alpha) v.group.fade(alpha);
        v.up = Math.min(1, v.up + dt / 0.5);
        lookUp(v.group, v.up);
        v.group.scale = v.scale;
        v.group.at(v.x, v.y);
      }
      const need = chosen ? cardOf(chosen.card.id).need : 'none', pulse = 0.5 + 0.08 * Math.sin(ctx.time.now * 1.6), on = myTurn();
      glow.forEach((a, i) => { a.alpha = on && chosen && costOf(chosen.card) <= folds && (need === 'place' || (need === 'animal' && this.table[low()].desk[i])) ? pulse : 0; });
      endParts[0].alpha = endParts[1].alpha = on ? 1 : 0.55;
    });
    const choose = (v: HandView | null): void => {
      if (v && v !== chosen) v.up = 0;
      chosen = v;
      layHand();
      const mine = this.duel.now === low(), t = this.table[low()];
      if (!v) { tell(s.hint(mine ? 'chooseDuel' : 'friendThinks')); return; }
      const need = cardOf(v.card.id).need;
      const how = !mine ? 'notYet' : costOf(v.card) > t.folds ? 'poor' : need === 'place' ? 'toPlace' : need === 'none' ? 'toUse' : t.desk.some((b) => b) ? 'toAnimal' : 'noAnimal';
      tell(duelText(v.card, s.lang) + '\n' + s.hint(how));
    };

    // ── showing what happened ──
    this.show = (t: View): void => {
      this.table = t;
      [low(), other(low())].forEach((seat, r) => { const p = strips[r], v = t[seat]; p.bar(v.heart / DUEL.heart); p.heart = v.heart; p.text.setText(v.heart + ' / ' + DUEL.heart); p.guard.set(v.guard); });
      const me = t[low()];
      showFolds(this.duel.now === low() || me.folds ? me.folds : 0);
      deckText.setText(s.say('deck', me.deck));
      usedText.setText(s.say('used', me.used));
      showBacks(t[other(low())].hand.length);
      showDesk(t);
      showHand(me.hand);
    };
    this.ready = (): void => choose(this.duel.now === low() ? chosen : null);
    this.turnRound = (): void => {
      for (const r of [0, 1]) for (let i = 0; i < PLACES; i++) dropBeast(r, i);
      for (const v of hand) v.group.kill();
      hand = []; chosen = null; drag = null; lastFolds = 0;
      friend.setText(this.name(other(low())));
      mineName.setText(this.name(low()));
    };
    const pop = (x: number, y: number, text: string, color: string, size = 44): void => s.shout(x, y, text, size, color, 0.3);
    const blush = s.box(0, 0, W + 40, H + 40, '#d9301f', L.hud - 3);
    blush.alpha = 0;
    /** Where a blow comes from, and the animal that was struck last: a hedgehog strikes back from there. */
    let from: { seat: Seat; place: number } = { seat: 0, place: -1 }, struck = { ...from };
    const spot = (seat: Seat, place: number): [number, number] => (place >= 0 ? [PLACE_X[place], ROW_Y[row(seat)]] : [0, row(seat) ? BACKS_Y : -260]);
    const fly = async (a: [number, number], b: [number, number]): Promise<void> => {
      const dart = new Group(ctx, look('dart'), a[0], a[1], L.fly);
      s.fx.trail(dart.parts[0].a, { effect: FX.flight, rate: 70, layer: L.fly - 1 });
      dart.angle = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
      await s.run(0.2, (k) => dart.at(mix(a[0], b[0], k), mix(a[1], b[1], k)));
      dart.kill();
    };

    this.playEvent = async (e: Event): Promise<void> => {
      const place = e.place ?? -1, n = e.n ?? 0, r = row(e.seat), v = place >= 0 ? beasts[r][place] : null, px = place >= 0 ? PLACE_X[place] : 0, py = ROW_Y[r], strip = STRIP_Y[r], side = r ? -56 : 56;
      if (e.what === 'act') { from = { seat: e.seat, place: place }; if (v) { v.leap = 1; await this.wait(0.17); } return; }
      if (e.what === 'hitBeast') { await fly(spot(from.seat, from.place), spot(e.seat, place)); struck = { seat: e.seat, place: place }; }
      if (e.what === 'hitHeart') { const back = e.seat === from.seat; await fly(back ? spot(struck.seat, struck.place) : spot(from.seat, from.place), [-250, strip]); }
      if (e.what === 'play') {
        from = { seat: e.seat, place: -1 };
        sound('play');
        if (r) {
          // The friend's card is held up long enough to be read.
          tell(this.name(e.seat) + ' · ' + cardName(e.card!, s.lang) + '\n' + duelText(e.card!, s.lang));
          const g = makeCard(s, e.card!, 0, BACKS_Y, L.fly);
          this.show(e.view);
          await s.run(0.25, (k) => { g.scale = mix(0.34, 1.3, easeOut(k)); g.at(0, mix(BACKS_Y, 200, easeOut(k))); });
          await this.wait(0.65);
          const to = place >= 0 ? PLACE_X[place] : 0, y = place >= 0 ? py : 200;
          await s.run(0.2, (k) => { g.scale = mix(1.3, 0.8, k); g.fade(1 - 0.8 * k); g.at(to * k, mix(200, y, k)); });
          g.kill();
          return;
        }
      }
      this.show(e.view);
      switch (e.what) {
        case 'turn': if (r === 0) { s.shout(0, MID_Y, s.say('yourTurn'), 58, CREAM, 0.35); sound('turn'); } await this.wait(0.3); break;
        case 'draw': sound('draw', r ? 0.3 : 0.6); await this.wait(0.07); break;
        case 'fold': {
          const b = beasts[r][place];
          sound(n ? 'crease' : 'fold');
          s.fx.burst(n ? FX.crease : FX.unfold, px, py);
          if (n) pop(px, py + 60, s.say('crease') + ' +1', GOLD, 36);
          await s.run(0.24, (k) => { if (b) b.group.squash = Math.max(0.1, easeBack(k)); });
          break;
        }
        case 'hitBeast':
          sound('smash');
          s.fx.burst(FX.scraps(['#fffaf0', '#f1e6cf'], 9), px, py + 20);
          pop(px, py + 20, '-' + n, '#ffb3a8', 48);
          if (v) v.hurt = 1;
          await this.wait(0.2);
          break;
        case 'hitHeart':
          if (n) { sound('hurt'); strips[r].hit = 1; pop(-200, strip + side, '-' + n, PINK, 58); s.fx.burst(FX.hurt, -314, strip, { layer: L.hud + 4 }); if (!r) void s.run(0.5, (k) => { blush.alpha = 0.2 * Math.sin(k * Math.PI); }); }
          else { sound('block'); strips[r].guard.bump(); s.fx.burst(FX.stopped, -58, strip, { layer: L.hud + 4 }); pop(-90, strip + side, s.say('blocked'), SKY, 38); }
          await this.wait(0.2);
          break;
        case 'guard': sound('guard'); strips[r].guard.bump(); s.fx.burst(FX.guard, -58, strip, { layer: L.hud + 1 }); pop(-62, strip + side, '+' + n, SKY, 38); await this.wait(0.16); break;
        case 'mend': if (beasts[r][place]) beasts[r][place]!.hop = 1; sound('mend'); s.fx.burst(FX.mend, px, py - 30); pop(px, py + 20, '+' + n, MINT, 40); await this.wait(0.14); break;
        case 'crease': if (beasts[r][place]) beasts[r][place]!.hop = 1; sound('crease'); s.fx.burst(FX.crease, px, py); pop(px, py + 60, s.say('crease') + ' +' + n, GOLD, 34); await this.wait(0.16); break;
        case 'gone': sound('tear'); s.fx.burst(FX.torn, px, py); await this.wait(0.18); break;
        case 'folds': sound('mend'); if (!r) pop(55, strip + side, '+' + n, GOLD, 40); await this.wait(0.14); break;
        case 'heal': sound('mend'); s.fx.burst(FX.mend, -196, strip, { layer: L.hud + 2 }); pop(-202, strip + side, '+' + n, MINT); await this.wait(0.2); break;
        case 'stick': sound('stick'); for (const x of PLACE_X) s.fx.burst(FX.glue, x, py - 20); pop(0, py, s.say('glued', n), CREAM, 34); await this.wait(0.3); break;
        case 'weigh': sound('smash'); pop(0, py, s.say('weighed'), CREAM, 38); await this.wait(0.3); break;
        case 'skip': pop(0, py, s.say('resting'), CREAM, 40); await this.wait(0.6); break;
        case 'wear': sound('tear'); strips[r].hit = 1; pop(-130, strip + side, s.say('worn', n), PINK, 34); await this.wait(0.45); break;
        default: break;
      }
    };

    // ── input ──
    const use = (v: HandView, place: number): void => {
      if (!myTurn()) return;
      const t = this.table[low()], index = this.duel.side[low()].hand.indexOf(v.card), need = cardOf(v.card.id).need;
      if ((need !== 'none' && place < 0) || !this.duel.canPlay(index, place)) {
        sound('nope', 0.7);
        if (costOf(v.card) > t.folds) { tell(s.say('poor')); nudgeFolds(0, sheets.length); }
        else if (need === 'animal' && !t.desk.some((b) => b)) tell(s.say('noAnimal'));
        else if (v.card.id === 'carbon' && place >= 0 && t.desk[place]) tell(s.say('noRoom'));
        return;
      }
      chosen = null;
      sentCard = { card: v.card, x: place >= 0 ? PLACE_X[place] : 0, y: place >= 0 ? ROW_Y[0] : ROW_Y[1] };
      this.act({ n: this.duel.count, kind: 'play', card: index, place: place });
    };
    const placeAt = (x: number, y: number, r = 0): number => (Math.abs(y - ROW_Y[r]) < 126 ? PLACE_X.findIndex((p) => Math.abs(p - x) < 112) : -1);
    const press = (x: number, y: number): void => {
      drag = null;
      if (Math.abs(y - HAND_Y - 14) < CARD_H / 2 + 26) {
        const under = hand.filter((v) => Math.abs(x - v.toX) < CARD_W / 2), hit = chosen && under.indexOf(chosen) >= 0 ? chosen : under[under.length - 1], before = chosen;
        if (!hit) { choose(null); return; }
        drag = { x: x, y: y, moved: false, before: before };
        if (hit !== before) { sound('pick', 0.6); choose(hit); }
        return;
      }
      const place = placeAt(x, y);
      if (place >= 0 && chosen && cardOf(chosen.card.id).need !== 'none' && myTurn()) { use(chosen, place); return; }
      for (const r of [0, 1]) {
        const p = placeAt(x, y, r), b = p >= 0 ? this.table[r ? other(low()) : low()].desk[p] : null;
        if (!b) continue;
        choose(null);
        const v = beasts[r][p];
        if (v && !v.hop) { v.hop = 1; sound('fold', 0.4); }
        tell(cardName(b.card, s.lang) + (s.lang === 'en' ? ': ' : '：') + duelText(b.card, s.lang) + '\n' + s.say('strength') + ' ' + b.str + '   ' + s.say('crease') + ' ' + b.creases);
      }
    };
    s.idle = () => !this.board || (!this.busy && !this.covered && !this.panel && this.duel.phase === 'play');
    s.moving = () => (this.duel.phase !== 'play' ? [] : [
      ...hand.map((v) => ({
        key: v, x: v.x, y: v.y, w: CARD_W * v.scale, h: CARD_H * v.scale, layer: v === chosen ? L.lifted - 0.5 : L.card - 0.5, deep: 0,
        enter: () => { if (v !== chosen) choose(v); },
        go: () => {
          if (v !== chosen) choose(v);
          if (!myTurn()) return;
          const i = this.duel.side[low()].hand.indexOf(v.card), to = PLACE_X.findIndex((_, k) => this.duel.canPlay(i, k));
          if (cardOf(v.card.id).need !== 'none' && to >= 0) { s.lead(PLACE_X[to], ROW_Y[0]); return; }
          use(v, -1);
          if (!chosen) s.lead(v.toX, HAND_Y);
        },
      })),
      ...ROW_Y.flatMap((y, r) => PLACE_X.map((x, i) => {
        const aims = (): boolean => !r && !!chosen && cardOf(chosen.card.id).need !== 'none' && myTurn();
        return {
          key: 'place' + r + i, x: x, y: y, w: 212, h: 262, layer: L.desk - 0.5, deep: 0,
          enter: () => { if (!aims()) press(x, y); },
          go: () => { const v = chosen; press(x, y); if (v && !chosen && !r) s.lead(v.toX, HAND_Y); },
        };
      })),
    ]);
    let wasDown = false;
    this.board = (): void => {
      if (!this.covered && !this.panel && ctx.input.pressed('menu')) { this.menu(); return; }
      const p = ctx.input.pointer, released = !p.down && (wasDown || p.pressed);
      wasDown = p.down;
      if (this.busy || this.covered || this.panel || this.duel.phase !== 'play') { drag = null; return; }
      if (p.pressed) press(p.x, p.y);
      if (drag && p.down && Math.hypot(p.x - drag.x, p.y - drag.y) > 22) drag.moved = true;
      if (drag && released && chosen) {
        const d = drag, simple = cardOf(chosen.card.id).need === 'none';
        drag = null;
        if (d.moved) { if (p.y > HAND_Y + CARD_H / 2 + 40) use(chosen, simple ? -1 : placeAt(p.x, p.y)); } else if (d.before === chosen && simple) use(chosen, -1);
        return;
      }
      if (s.pad) {
        if (chosen && ctx.input.pressed('back')) s.lead(chosen.toX, HAND_Y);
      } else for (let i = 0; i < 8; i++) if (ctx.input.pressed('card' + (i + 1)) && hand[i]) { sound('pick', 0.6); choose(hand[i]); }
      if (!s.pad) for (let i = 0; i < PLACES; i++) if (chosen && ctx.input.pressed('place' + (i + 1))) { use(chosen, cardOf(chosen.card.id).need === 'none' ? -1 : i); return; }
      if (chosen && !s.led && !s.pad && ctx.input.pressed('use')) { use(chosen, -1); return; }
      if (ctx.input.pressed('end') && myTurn()) { choose(null); this.act({ n: this.duel.count, kind: 'end' }); }
    };
    this.show(this.table);
  }

  // ───────── Panels ─────────
  /** Online the match goes on behind the menu. */
  private menu(): void {
    if (this.panel || this.covered || this.duel.phase === 'over') return;
    const { s } = this;
    if (!this.room) this.covered = true;
    s.ctx.platform.mayLeave(true);
    const p = this.panel = new Panel(s, 520, s.say(this.room ? 'menu' : 'paused')), shut = (): void => { p.close(); this.panel = null; if (!this.room) this.covered = false; s.ctx.platform.mayLeave(false); };
    p.button(0, 100, 420, 92, s.say('goOn'), RED, 'resume', shut);
    p.button(0, -20, 420, 80, s.say('help'), PLUM, 'help', () => { p.close(); showDuelHelp(s, () => { this.panel = null; if (!this.room) this.covered = false; s.ctx.platform.mayLeave(false); }); });
    p.button(0, -130, 420, 80, s.say(this.room ? 'leave' : 'toTitle'), PLUM, 'title', () => this.leave());
  }
  private leave(): void {
    if (this.room) { this.ctx.save.set('room', ''); this.room.leave(); }
    this.ctx.goto('title', 'home');
  }

  private async finish(): Promise<void> {
    if (this.ending) return;
    this.ending = true; this.busy = true;
    const { ctx, duel: d } = this, w = d.winner!;
    this.match.wins[w]++;
    ctx.save.set('room', ''); if (!this.room) ctx.save.set('duo', null);
    ctx.platform.event('level_end', { mode: this.room ? 'online' : 'duo', won: !this.room || w === this.seat, turns: d.side[0].turns + d.side[1].turns });
    if (this.room && !this.gone && this.room.me.host && this.room.phase === 'playing') this.room.finish({ winner: w });
    await this.wait(0.9);
    const good = !this.room || w === this.seat;
    hear(ctx, good ? 'win' : 'lose', { volume: 0.9 });
    if (good) for (let i = 0; i < 4; i++) ctx.time.after(0.15 + i * 0.5, () => this.s.fx.burst(FX.confetti, [-220, 220, 0, 120][i], 560, { layer: L.panel + 2 }));
    this.result();
  }

  /** Drawn again when the friend leaves. */
  private result(): void {
    const { s, ctx, match, room } = this, w = this.duel.winner!;
    this.clearPick();
    this.panel?.close();
    const p = this.panel = new Panel(s, 640, room ? s.say(w === this.seat ? 'duelWon' : 'duelLost') : s.say('winsDuel', this.name(w)));
    p.parts.push(s.pic(!room || w === this.seat ? 'crane' : 'soggy', 0, 170, L.panel + 1, 1.7));
    for (const seat of [0, 1] as Seat[]) {
      const x = seat ? 190 : -190;
      p.parts.push(s.text(x, 70, this.name(seat), 28, INK, L.panel + 1), s.sign(x, 5, String(match.wins[seat]), 60, INK, L.panel + 1));
    }
    p.text(-70, this.gone ? s.say('friendLeft') : room && !room.me.host ? s.say('hostAgain') : s.say('otherBegins'), 25);
    const next: Match = { seed: ctx.random.int(1, 2e9), first: other(match.first), wins: [...match.wins] };
    if (!this.gone && (!room || room.me.host)) p.button(0, -155, 420, 92, s.say('again'), RED, 'again', () => { if (room) room.start({ first: next.first, wins: next.wins }); else ctx.goto('versus', { match: next, moves: [] } satisfies Kept); });
    p.button(0, -255, 300, 76, s.say('toTitle'), BLUE, 'title', () => this.leave());
  }

  end(): void { this.alive = false; }
}

/** The match that the host of a room has started. */
export function matchOf(room: Room): Match {
  const r = room.round!, d = (r.data ?? {}) as { first?: Seat; wins?: [number, number] };
  return { seed: r.seed, first: d.first ?? 0, wins: [d.wins?.[0] ?? 0, d.wins?.[1] ?? 0] };
}

export function versusScene(): SceneDef {
  let v: Versus | null = null;
  return {
    controls: 'none',
    enter(ctx: Ctx, data?: unknown): void {
      const kept = data as Kept | undefined, room = kept ? null : net(ctx).room;
      if (!kept && !room?.round) { ctx.goto('title', 'home'); return; }
      v = new Versus(ctx, kept ? kept.match : matchOf(room!), room, kept?.moves);
    },
    update(_ctx: Ctx, dt: number): void { v?.update(dt); },
    leave(): void { v?.end(); v = null; },
  };
}
