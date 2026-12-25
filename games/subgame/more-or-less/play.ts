// The table of a game: board, clock, colours, guesses. The rules are in match.ts; here its events are made, sent and shown.

import type { Actor, Ctx, SceneDef, UIInput } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { net, type Room } from '../../../engine/api/net';
import { sketch, type Sketch, type Stroke } from '../../../engine/api/sketch';
import { CATS } from './cast';
import { said, told } from './deck';
import { strokes } from './doodles';
import { blanks, judge } from './judge';
import { COLORS, has } from './look';
import { door } from './menu';
import { Match, type Event, type Phase, type Setup } from './match';
import { hear } from './sounds';
import { langOf, LIGHT, Page, rect, type Lang } from './ui';
import { lapOf, TEXT } from './words';

export const BOARD = { x: 0, y: 112, width: 512, height: 400 };
const INKS = ['#2b2b3a', '#9aa0ae', '#8a5a34', '#e8483a', '#f58a2c', '#f7c531', '#7fc241', '#2f8f4e', '#6cc4e8', '#2f6fd0', '#8a5cc4', '#f08cae'], WIDTHS = [5, 11, 24], RUBBER = 34;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** What the exhibition at the end needs. */
export interface Evening { match: Match; online: boolean }
/** The name of a player for whoever reads it. Typed names use the device's own font: the game's fonts hold only its own words. */
export function who(m: Match, seat: number, l: Lang): { text: string; font: string; cat: number } {
  const s = m.set.seats.find((q) => q.seat === seat)!;
  return s.name ? { text: s.name, font: 'device', cat: s.cat } : { text: CATS[s.cat].name[l], font: 'sign', cat: s.cat };
}

class Table {
  match: Match; private room: Room | null; private board: Sketch; private l: Lang;
  private people: Page; private body: Page; private strip: Page; private chat: Page; private over: Page;
  private field: UIInput | null = null; private bar: Actor; private count: Actor | null = null; private shown = -1;
  private seen: { phase: Phase | ''; turn: number; strip: string; people: string; lines: number } = { phase: '', turn: -1, strip: '', people: '', lines: -1 };
  private time = 0; private asked = { key: '', at: 0 }; private pen = { color: INKS[0], width: 0, rubber: false }; private strokeAt = 0; private wasLive = false; private sharedAt = 0; private newest = 0;
  private flash: Actor | null = null; private flashT = 0; private menu = false; private peek = false; private cable: Actor | null = null;
  private auto: { strokes: Stroke[]; n: number; p: number; wait: number } | null = null; private doneAt = 0; private wiped: Stroke[][] = []; private drawings = new Map<number, Stroke[]>();
  private scratch: { volume: number; stop(): void } | null = null;

  constructor(private ctx: Ctx, set: Setup, at: number, room: Room | null) {
    this.room = room; this.l = langOf(ctx); this.match = new Match(set, at); this.time = at;
    this.people = new Page(ctx, 40); this.body = new Page(ctx, 60); this.strip = new Page(ctx, 40); this.chat = new Page(ctx, 40); this.over = new Page(ctx, 300);
    this.people.plate(BOARD.x, BOARD.y, BOARD.width + 14, BOARD.height + 14, 'paper', -20);
    this.board = sketch(ctx, { ...BOARD, paper: COLORS.paper, layer: 24 });
    if (has('mag_star')) this.fixed('mag_star', -236, BOARD.y + 196, 44, 44);
    if (has('mag_fish')) this.fixed('mag_fish', 232, BOARD.y + 198, 56, 44);
    rect(ctx, 0, 330, 512, 10, '#1f4a4544', 40, 5);
    this.bar = rect(ctx, 0, 330, 512, 10, COLORS.red, 41, 5);
    if (set.way === 'solo') set.pictures!.forEach((d) => this.drawings.set(d.entry.id, strokes(d, BOARD.width)));
    this.board.onStroke((s) => { const n = this.strokeAt || this.now(); this.strokeAt = 0; this.wasLive = false; if (this.room) { this.room.share(null); this.room.send('stroke', { s, n }); } else this.match.take({ k: 'stroke', s }); });
    door(ctx);
    if (room) this.listen(room);
  }
  private fixed(image: string, x: number, y: number, width: number, height: number): void { this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: 45 }); }
  private get me(): number { return this.room ? this.room.me.seat : 0; }
  private now(): number { return this.room ? this.room.now() / 1000 : this.time; }
  /** This machine draws now. */
  private get mine(): boolean { return this.match.set.way === 'table' || this.match.drawer === this.me; }

  private listen(room: Room): void {
    room.on('e', (d, from) => { const e = d as Event; if ((e.k === 'try' || e.k === 'hit' || e.k === 'heart') && e.seat !== from.seat) return; this.take(e); });
    room.on('stroke', (d, from) => {
      const { s, n } = d as { s: Stroke; n: number }; if (from.seat !== this.match.drawer) return;
      this.newest = Math.max(this.newest, n); this.board.preview(from.seat, null);
      if (this.match.take({ k: 'stroke', s }) && !from.me && this.seen.phase === 'draw') this.board.add(s);
    });
    room.onShare((d, from) => { const q = d as { s: Stroke; n: number } | null; if (from.me || from.seat !== this.match.drawer) return; if (!q) { this.board.preview(from.seat, null); return; } if (q.n > this.newest && this.match.phase === 'draw') this.board.preview(from.seat, q.s); });
    room.onLine((s) => { this.cable?.kill(); this.cable = null; if (s === 'down') this.cable = this.ctx.world.spawn({ x: 0, y: -462, layer: 290, text: { text: TEXT.lost[this.l], size: 17, ...LIGHT, font: 'sign' } }); if (s === 'lost') this.ctx.goto('lobby'); });
    room.onFinish(() => this.ctx.goto('lobby'));
  }
  private tell(e: Event): void { if (this.room) this.room.send('e', e); else this.take(e); }

  /** An event has arrived: into the match, and what is heard and seen at once. Everything else is drawn from the match in update. */
  private take(e: Event): void {
    const m = this.match, was = m.phase, live = this.seen.turn === m.turn;
    if (!m.take(e)) return;
    if (e.k === 'undo' || e.k === 'clear') { if (!this.mine && live && was === 'draw') { this.board.set([...m.sheet!.strokes]); this.board.preview(m.drawer, null); } return; }
    // What a player hears again after a reload happened long ago: no sounds for it.
    if (!live || ('at' in e && this.now() - e.at > 4)) return;
    if (e.k === 'try' && e.seat !== this.me) hear(this.ctx, 'pop', { volume: 0.4 });
    if (e.k === 'hit') {
      const me = e.seat === this.me && m.set.way !== 'table';
      hear(this.ctx, me || m.set.way === 'table' ? 'right' : 'other', { volume: 0.7 });
      if (me || m.set.way === 'table') fx(this.ctx).burst('confetti', 0, me ? -90 : -160);
    }
    // Alone, what the hand had not reached yet is put in, so that the picture is whole on the fridge.
    if (m.set.way === 'solo' && m.phase === 'show' && was === 'draw') m.sheet!.strokes = [...this.drawings.get(m.word)!];
    if (m.phase === 'show' && was === 'draw') hear(this.ctx, m.hits.length && m.hits.length === m.guessers.length ? 'all' : 'over', { volume: 0.6 });
  }

  update(dt: number): void {
    const m = this.match;
    if (!this.menu || this.room) this.time += dt;
    const now = this.now();
    this.lead(now);
    if (m.phase === 'end') { hear(this.ctx, 'win', { volume: 0.6 }); this.ctx.goto('wall', { match: m, online: !!this.room } satisfies Evening); return; }
    if (m.phase !== this.seen.phase || m.turn !== this.seen.turn) this.turnPage();
    this.drawPeople(); this.drawStrip(now); this.drawLines();
    // The clock.
    const span = m.phase === 'pass' || (m.phase === 'show' && m.set.way === 'table') ? 0 : m.span, left = clamp(span - (now - m.since), 0, span), part = span ? left / span : 0;
    this.bar.scaleX = Math.max(0.001, part); this.bar.x = -256 * (1 - part); this.bar.visible = span > 0;
    const s = Math.ceil(left);
    if (s !== this.shown && span) { if (m.phase === 'draw' && s <= 10 && s > 0 && s < this.shown) hear(this.ctx, 'tick', { volume: s < 4 ? 0.6 : 0.35 }); this.shown = s; this.count?.setText(m.phase === 'draw' ? String(s) : ''); }
    this.body.focus.update();
    this.send(now); this.robot(dt);
    if (this.flash) { this.flashT -= dt; this.flash.alpha = clamp(this.flashT / 0.4, 0, 1); if (this.flashT <= 0) { this.flash.kill(); this.flash = null; } }
    if (this.ctx.input.pressed('pause')) this.ask();
    if (this.field && !this.field.focused && !this.menu && this.ctx.input.pressed('ok')) this.field.focus();
    const down = this.ctx.input.pointer.down; if (this.peek && !down) { this.peek = false; this.seen.strip = ''; }
  }

  /** Whoever leads the room says when a time is over; alone and at one device that is this machine. */
  private lead(now: number): void {
    const m = this.match;
    if (this.room && !this.room.me.host) return;
    let e = this.room || !this.menu ? m.tend(now) : null;
    if (m.set.way === 'solo' && m.phase === 'pick') e = { k: 'pick', word: m.set.pictures![m.turn].entry.id, at: now };
    if (this.room) { const lost = m.set.seats.find((s) => !m.gone.has(s.seat) && !this.room!.peers.some((p) => p.seat === s.seat)); if (lost && now > m.since + 1) e = { k: 'gone', seat: lost.seat, at: now }; }
    if (!e) return;
    const key = `${e.k}${m.turn}${'seat' in e ? e.seat : ''}`;
    if (this.room && key === this.asked.key && now - this.asked.at < 2) return;
    this.asked = { key, at: now }; this.tell(e);
  }
  /** The stroke under way goes to the others about ten times a second. */
  private send(now: number): void {
    const live = this.board.live;
    if (live && !this.wasLive) { this.wasLive = true; this.strokeAt = now; }
    if (!live) this.wasLive = false;
    if (live && !this.scratch) this.scratch = this.ctx.audio.loop('crayon', { volume: 0.25 }); else if (!live && this.scratch) { this.scratch.stop(); this.scratch = null; }
    if (this.room && live && now - this.sharedAt > 0.1) { this.sharedAt = now; this.room.share({ s: live, n: this.strokeAt }); }
  }
  /** Alone: the computer draws, line by line, as a hand would. */
  private robot(dt: number): void {
    const a = this.auto; if (!a || this.menu || this.match.phase !== 'draw') return;
    if (a.n >= a.strokes.length) { this.doneAt ||= this.now(); return; }
    if ((a.wait -= dt) > 0) return;
    const s = a.strokes[a.n]; a.p += dt * 26;
    const k = Math.min(s.p.length, Math.floor(a.p) * 2);
    if (k >= s.p.length) { this.board.preview('robot', null); this.board.add(s); this.match.take({ k: 'stroke', s }); a.n++; a.p = 0; a.wait = 0.35; } else if (k >= 4) this.board.preview('robot', { ...s, p: s.p.slice(0, k) });
  }

  // ───────── What stands below and over the board: made new when the phase changes ─────────
  private turnPage(): void {
    const m = this.match, b = this.body, fresh = m.turn !== this.seen.turn || this.seen.phase === 'pass' || this.seen.phase === '';
    this.seen.phase = m.phase; this.seen.turn = m.turn; this.seen.strip = ''; this.seen.lines = -1; this.shown = -1;
    b.clear(); this.field?.remove(); this.field = null; this.board.pen = null; this.peek = false;
    this.board.preview(m.drawer, null); this.board.preview('robot', null); this.doneAt = 0; this.wiped = m.wiped.map((q) => [...q]);
    if (m.phase === 'pass' || m.phase === 'pick') this.board.clear(); else this.board.set([...m.sheet!.strokes]);
    if (fresh && m.phase !== 'show') hear(this.ctx, 'turn', { volume: 0.5 });
    if (m.phase === 'pass') this.passing(); else if (m.phase === 'pick') this.picking(); else if (m.phase === 'draw') this.drawing(); else if (m.phase === 'show') this.showing();
    b.focus.start(0);
  }
  private passing(): void {
    const b = this.body, m = this.match, w = who(m, m.drawer, this.l);
    b.plate(0, 40, 470, 460);
    b.text(0, 220, TEXT.hand[this.l], 24); b.cat(0, 90, w.cat, 190); b.text(0, -28, w.text, 34, { font: w.font });
    b.text(0, -78, TEXT.alone[this.l], 19, { font: 'text', color: COLORS.pale });
    b.button(0, -134, 260, 66, TEXT.mine[this.l], () => this.tell({ k: 'ready' }), 'primary');
  }
  private picking(): void {
    const b = this.body, m = this.match, l = this.l;
    if (m.set.way === 'solo') return;
    if (!this.mine) { const w = who(m, m.drawer, l); b.cat(0, 150, w.cat, 170); b.text(0, 42, w.text, 28, { font: w.font }); b.text(0, 4, TEXT.choosing[l], 21, { font: 'text', color: COLORS.pale }); return; }
    b.text(0, 262, TEXT.choose[l], 28);
    m.choice.forEach((id, i) => {
      const y = 178 - i * 96, own = told(id, l), other = l === m.set.tongue ? '' : said(id, m.set.tongue);
      b.button(0, y, 420, 82, '', () => this.tell({ k: 'pick', word: id, at: this.now() }), 'card');
      b.text(0, other ? y + 12 : y, own, own.length > 14 ? 25 : 31); if (other) b.text(0, y - 20, other, 16, { font: 'text', color: COLORS.pale });
    });
  }
  private drawing(): void {
    const m = this.match, l = this.l, b = this.body;
    if (m.set.way === 'solo') { const d = this.drawings.get(m.word)!, n = m.sheet!.strokes.length; this.auto = { strokes: d, n, p: 0, wait: 0.4 }; }
    if (this.mine) { this.pen.width = this.pen.width || 1; this.pen.rubber = false; this.tools(); return; }
    if (m.hits.includes(this.me)) { this.won(); return; }
    this.field = this.ctx.ui.input({ anchor: 'center', dx: -56, dy: -122, width: 396, height: 52, size: 24, max: 40, placeholder: TEXT.guess[l], color: COLORS.ink, background: '#fffdf8', onEnter: () => this.guess() });
    b.button(204, -122, 104, 54, TEXT.send[l], () => this.guess(), 'small');
    if (m.set.way === 'solo') b.button(0, -436, 200, 52, TEXT.skip[l], () => this.tell({ k: 'stop', turn: m.turn, at: this.now() }), 'small');
    if (this.ctx.input.device !== 'touch') this.field.focus();
  }
  private won(): void {
    this.field?.remove(); this.field = null; const b = this.body; b.clear();
    b.plate(0, -124, 512, 60, 'rowOn'); b.text(0, -124, `${TEXT.right[this.l]}  +${this.match.gains.get(this.me) ?? 0}`, 26);
  }
  private guess(): void {
    const m = this.match, t = this.field?.value.trim(); if (!t || !this.field || m.phase !== 'draw') return;
    this.field.value = ''; this.field.focus();
    const v = judge(t, m.word, m.set.tongue);
    if (v === 'right') { this.tell({ k: 'hit', seat: this.me, at: this.now() }); return; }
    if (v === 'close') { hear(this.ctx, 'close', { volume: 0.6 }); this.say(TEXT.close[this.l]); }
    // A nearly right guess is not shown to the others: it would give the word away.
    this.tell({ k: 'try', seat: this.me, text: v === 'close' && this.room ? '' : t });
  }
  private say(text: string): void { this.flash?.kill(); this.flashT = 1.8; this.flash = this.ctx.world.spawn({ x: 0, y: -66, layer: 130, text: { text, size: 30, font: 'sign', color: '#ffd05c', outline: { color: '#7a3a12', width: 6 } } }); }

  /** Colours, widths, rubber, one back, all away. */
  private tools(): void {
    const b = this.body, m = this.match, again = (): void => { const s = b.focus.state; b.clear(); this.tools(); b.focus.start(s.at, s.used); }, p = this.pen;
    this.board.pen = p.rubber ? { color: COLORS.paper, width: RUBBER } : { color: p.color, width: WIDTHS[p.width] };
    b.plate(0, -150, 524, 118, 'row', -4);
    INKS.forEach((c, i) => {
      const x = -228 + (i % 6) * 54, y = -123 - Math.floor(i / 6) * 54, on = !p.rubber && p.color === c;
      b.button(x, y, 50, 50, '', () => { p.color = c; p.rubber = false; again(); }, on ? 'keyOn' : 'bare');
      b.add(rect(this.ctx, x, y + (on ? 1 : 0), on ? 34 : 40, on ? 34 : 40, c, 72, 20));
    });
    WIDTHS.forEach((w, i) => { const x = 110 + i * 54, on = !p.rubber && p.width === i; b.button(x, -123, 50, 50, '', () => { p.width = i; p.rubber = false; again(); }, on ? 'keyOn' : 'key'); b.add(rect(this.ctx, x, -122, w + 3, w + 3, COLORS.ink, 72, (w + 3) / 2)); });
    b.sign(110, -177, 'i_eraser', 50, 'E', () => { p.rubber = !p.rubber; again(); }, p.rubber ? 'keyOn' : 'key');
    b.sign(164, -177, 'i_undo', 50, '<', () => {
      // After the bin one step back brings the whole drawing out again.
      if (this.board.strokes.length) this.board.undo(); else if (this.wiped.length) this.board.set(this.wiped.pop()!); else return;
      hear(this.ctx, 'undo', { volume: 0.5 }); if (this.room) this.room.send('e', { k: 'undo' }); else m.take({ k: 'undo' }); });
    b.sign(218, -177, 'i_bin', 50, 'X', () => { if (!this.board.strokes.length) return; this.wiped.push([...this.board.strokes]); this.board.clear(); hear(this.ctx, 'wipe', { volume: 0.5 }); if (this.room) this.room.send('e', { k: 'clear' }); else m.take({ k: 'clear' }); });
    if (m.set.way !== 'table') return;
    // At one device the others call out, and whoever was first is tapped.
    b.text(0, -232, TEXT.who[this.l], 18, { ...LIGHT, width: 520 });
    const list = m.guessers, w = list.length > 4 ? 122 : 124, h = list.length > 4 ? 100 : 128;
    list.forEach((s, i) => { const row = Math.floor(i / 4), n = Math.min(4, list.length - row * 4), x = ((i % 4) - (n - 1) / 2) * (w + 8), y = -308 - row * (h + 8) - (list.length > 4 ? 0 : 20), q = who(m, s, this.l); b.button(x, y, w, h, '', () => this.tell({ k: 'hit', seat: s, at: this.now() }), 'card'); b.cat(x, y + 12, q.cat, h - 34); b.text(x, y - h / 2 + 16, q.text, 16, { font: q.font }); });
  }

  /** The word is told, with who drew it and what it brought. */
  private showing(): void {
    const b = this.body, m = this.match, l = this.l, id = m.word, solo = m.set.way === 'solo', w = solo ? null : who(m, m.drawer, l), others = (['en', 'ja', 'zh'] as Lang[]).filter((q) => q !== l).map((q) => said(id, q)).join('  ·  ');
    b.plate(0, -278, 512, 344);
    b.text(0, -146, told(id, l), 36, { color: COLORS.red }); b.text(0, -180, others, 17, { font: 'device', color: COLORS.pale });
    const gains = [...m.gains].sort((p, q) => q[1] - p[1]);
    b.text(0, -206, gains.length ? (m.hits.length > 1 && m.hits.length === m.guessers.length ? TEXT.everybody[l] : solo ? TEXT.right[l] : w!.text.length ? `${TEXT.drawnBy[l]} ${w!.text}` : '') : TEXT[solo ? 'missed' : 'nobody'][l], 18, { font: w?.font ?? 'text' });
    const tall = m.set.way !== 'line', n = gains.length, cols = n > 4 ? 4 : n;
    gains.forEach(([s, v], i) => { const row = Math.floor(i / 4), inRow = Math.min(cols, n - row * 4), x = ((i % 4) - (inRow - 1) / 2) * 116, y = (n > 4 ? -258 : -282) - row * 92, q = who(m, s, l); b.cat(x, y, q.cat, n > 4 ? 62 : 88); b.text(x, y - (n > 4 ? 42 : 58), `+${v}`, n > 4 ? 20 : 25, { color: COLORS.teal }); if (s === m.drawer && has('i_pen')) b.picture(x + 32, y + 26, 'i_pen', 30, 30, 8); });
    const back = m.set.way === 'table' && n > 0;
    if (tall) b.button(back ? 124 : 0, -404, back ? 200 : 240, 60, TEXT.next[l], () => this.tell({ k: 'go', turn: m.turn, at: this.now() }), 'primary');
    if (back) b.button(-108, -404, 244, 54, TEXT.wrong[l], () => this.tell({ k: 'back', turn: m.turn, at: this.now() }), 'small');
  }

  // ───────── Rows that follow the match ─────────
  private drawPeople(): void {
    const m = this.match, p = this.people, l = this.l;
    const key = m.set.seats.map((s) => `${m.points.get(s.seat)}${m.hits.includes(s.seat) && m.phase === 'draw' ? '+' : ''}${m.gone.has(s.seat) ? '-' : ''}`).join() + m.turn + m.phase;
    if (key === this.seen.people) return;
    this.seen.people = key; p.clear();
    p.plate(BOARD.x, BOARD.y, BOARD.width + 14, BOARD.height + 14, 'paper', -20);
    p.button(238, 440, 50, 50, 'II', () => this.ask());
    const n = m.set.seats.length, step = Math.min(92, 470 / n), x0 = -26 - ((n - 1) * step) / 2;
    if (m.set.way === 'solo') { p.text(-250, 440, `${m.points.get(0)} ${TEXT.points[l]}`, 30, { ...LIGHT, align: 'left' }); return; }
    m.set.seats.forEach((s, i) => {
      const x = x0 + i * step, draws = s.seat === m.drawer, hit = m.phase === 'draw' && m.hits.includes(s.seat), out = m.gone.has(s.seat), size = Math.min(62, step - 2);
      if (draws || hit) p.plate(x, 432, step - 3, 92, draws ? 'rowOn' : 'row', 0);
      const a = p.cat(x, 448, s.cat, size); if (out) a.alpha = 0.3;
      p.text(x, 402, String(m.points.get(s.seat)), 20, { ...LIGHT, color: s.seat === this.me && this.room ? '#ffe08a' : COLORS.cream });
      if (draws && has('i_pen')) p.picture(x + size * 0.34, 470, 'i_pen', 26, 26, 8);
      if (hit) { p.add(rect(this.ctx, x + size * 0.34, 470, 24, 24, '#3fa85a', 50, 12)); p.text(x + size * 0.34, 470, '!', 18, { color: COLORS.cream }); }
    });
  }
  private drawStrip(now: number): void {
    const m = this.match, l = this.l, part = m.phase === 'draw' ? (now - m.since) / m.set.seconds : 0, idle = this.doneAt && m.phase === 'draw' ? now - this.doneAt : 0;
    // Alone the letters come as soon as the computer has nothing more to draw.
    const open = part > 0.78 || idle > 8 ? 2 : part > 0.55 || idle > 2 ? 1 : 0;
    const table = m.set.way === 'table', knows = m.phase === 'draw' && (table ? this.peek : this.mine || m.hits.includes(this.me));
    const word = m.phase !== 'draw' ? '' : knows ? (this.mine ? told(m.word, l) : said(m.word, m.set.tongue)) : table ? '?' : blanks(m.word, m.set.tongue, open, m.set.seed + m.turn), key = `${m.phase}${word}${m.turn}${knows}`;
    if (key === this.seen.strip) return;
    this.seen.strip = key; const p = this.strip; p.clear(); this.count = null;
    p.plate(0, 363, 524, 46, 'glass');
    p.text(-250, 363, m.set.way === 'solo' ? `${m.turn + 1}/${m.turns}` : lapOf(m.lap, m.set.laps, l), 17, { ...LIGHT, align: 'left', width: 120 });
    if (m.phase === 'draw') {
      this.count = p.text(236, 363, String(Math.max(0, this.shown)), 26, { ...LIGHT, color: '#ffe08a' });
      const letters = [...said(m.word, m.set.tongue)].filter((c) => c !== ' ').length, long = word.length > 22;
      if (table && !knows) { p.text(-20, 363, TEXT.peek[l], 15, { ...LIGHT, font: 'text', width: 330 }); }
      else { p.text(0, 363, word, long ? 18 : 27, { ...LIGHT, bold: false, font: m.set.tongue === l || (knows && this.mine) ? 'sign' : 'device' }); if (!knows) p.text(178, 363, `(${letters})`, 16, { ...LIGHT, font: 'device' }); }
      if (table) { p.sign(186, 363, 'i_eye', 42, 'o', () => {}); }
    }
  }
  private drawLines(): void {
    const m = this.match, l = this.l, p = this.chat;
    if (m.set.way !== 'table' && this.seen.phase === 'draw' && m.hits.includes(this.me) && this.field) this.won();
    if (m.lines.length === this.seen.lines) return;
    this.seen.lines = m.lines.length; p.clear();
    if (m.phase !== 'draw' || m.set.way === 'table') return;
    const top = this.mine ? -222 : -166, room = top + (m.set.way === 'solo' ? 402 : 470), rows = Math.floor(room / 31), list = m.lines.slice(-rows);
    p.plate(0, top - room / 2, 512, room, 'row');
    if (!list.length) p.text(0, top - 30, TEXT[this.mine ? 'watch' : 'often'][l], 19, { font: 'text', color: COLORS.pale });
    list.forEach((q, i) => {
      const y = top - 20 - i * 31, w = m.set.way === 'solo' ? null : who(m, q.seat, l), x = w ? -206 : -240;
      if (w) p.cat(-228, y, w.cat, 30);
      const text = q.what === 'hit' ? `${w ? w.text : TEXT.you[l]} ${TEXT.gotIt[l]}` : q.what === 'gone' ? `${w!.text} ${TEXT.out[l]}` : q.text || `${w!.text} ${TEXT.isClose[l]}`;
      p.text(x, y, text, 20, { align: 'left', width: 440, font: 'device', color: q.what === 'hit' ? '#1f8a48' : q.text ? COLORS.ink : '#b5711a' });
    });
  }
  /** The eye is held down. Called with the finger from the scene. */
  look(x: number, y: number): void { if (this.match.set.way === 'table' && this.match.phase === 'draw' && Math.abs(x - 186) < 26 && Math.abs(y - 363) < 26) { this.peek = true; this.seen.strip = ''; } }

  private ask(): void {
    const o = this.over, l = this.l; if (this.menu) { this.menu = false; this.ctx.platform.mayLeave(false); o.clear(); this.pens(); return; }
    this.menu = true; this.ctx.platform.mayLeave(true); if (this.field) this.field.visible = false; this.board.pen = null;
    o.add(rect(this.ctx, 0, 0, 1400, 1800, '#17312e99', 298)); o.plate(0, 40, 440, 300);
    o.text(0, 130, TEXT.leaveAsk[l], 26, { width: 400 });
    o.button(0, 56, 300, 64, TEXT.stay[l], () => this.ask(), 'primary');
    o.button(0, -32, 300, 58, TEXT.leave[l], () => { this.room?.leave(); this.ctx.goto('title'); });
  }
  private pens(): void { if (this.field) this.field.visible = true; if (this.match.phase === 'draw' && this.mine) { const p = this.pen; this.board.pen = p.rubber ? { color: COLORS.paper, width: RUBBER } : { color: p.color, width: WIDTHS[p.width] }; } }
}
let table: Table | null = null;
export const play: SceneDef = {
  controls: 'none',
  enter(ctx, data) {
    const room = net(ctx).room, round = room?.round;
    if (!data && !round) { ctx.goto('title'); return; }
    ctx.audio.music('scribble', { volume: 0.32 });
    table = data ? new Table(ctx, data as Setup, 0, null) : new Table(ctx, round!.data as Setup, round!.at / 1000, room);
  },
  update(ctx, dt) { if (ctx.input.pointer.pressed) table?.look(ctx.input.pointer.x, ctx.input.pointer.y); table?.update(dt); },
  leave() { table = null; },
};
