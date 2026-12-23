// The way to each other: open a table and tell its number, or type in the number of a friend's table. Then both
// choose who they are, the guest says "ready", and the one who opened the table chooses the place and starts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { Panel, dress } from './panel';
import type { Setup } from './play';
import { H, PAL, W } from './skin';
import { hear } from './sounds';
import { TEXT, langOf } from './text';

/** What a table number is made of. */
const KEYS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LENGTH = 5;
/** What the host decides for both at the start; `who` in the order of the round's players. */
interface Start { place: number; who: number[]; best: number }

/** The game that the room is in the middle of. */
export function running(ctx: Ctx, room: Room): Setup {
  const { players, data } = room.round!, w = TEXT[langOf(ctx)], { place, who, best } = data as Start, me = players.findIndex((p) => p.id === room.me.id);
  return { mode: 'online', who: [...who, ...[0, 1, 2, 3].filter((n) => !who.includes(n))], me, place, level: 1, best, seats: 'face', names: me ? [w.names[who[0]], w.you] : [w.you, w.names[who[1]]] };
}

export class Lobby {
  private p: Panel | null = null;
  private back: Actor | null = null;
  private busy = false;
  private live = true;
  private place: number;
  /** Who both would like to be, by player. */
  private wish = new Map<string, number>();
  private readonly w;
  constructor(private ctx: Ctx, place: number, who: number, private best: number) {
    this.w = TEXT[langOf(ctx)];
    this.place = place;
    this.mine = who;
    dress(ctx, 20);
    this.scenery();
    const n = net(ctx);
    if (n.room) this.seated(n.room); else if (n.invited) void this.enter(n.invited); else this.door();
  }
  private mine: number;
  get where(): number { return this.place; }
  get who(): number { return this.mine; }

  update(dt: number): void {
    const { p, ctx: { input } } = this;
    if (!p) return;
    p.update(dt);
    if (input.pointer.pressed) p.press(input.pointer.x, input.pointer.y); else p.keys();
  }
  leave(): void { this.live = false; }

  private scenery(): void {
    this.back?.kill();
    this.back = this.ctx.world.spawn({ x: 0, y: 0, image: 'hall' + this.place, size: { width: 1800, height: 1000 }, layer: -5 });
  }
  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  private fresh(wait = 0.05): Panel { this.p?.close(); return (this.p = new Panel(this.ctx, 50, wait)); }
  private home(): void { this.tap(); net(this.ctx).room?.leave(); this.ctx.goto('title', 'home'); }

  /** Open a table or go to one. */
  private door(bad = ''): void {
    const { w } = this, m = this.fresh();
    m.board(0, 20, 500, 480);
    m.title(0, 172, w.online, 38);
    m.text(0, 114, bad || w.share, 21, bad ? '#ffb08a' : PAL.dim, 'center', 410);
    m.button(0, 40, 380, 84, 'main', () => { this.tap(); void this.enter(null); }, w.create, 30);
    m.button(0, -56, 380, 84, 'side', () => { this.tap(); this.type(); }, w.join, 30);
    m.button(0, -150, 240, 68, 'side', () => this.home(), w.back, 26);
  }
  private type(): void {
    const { w } = this, m = this.fresh();
    let code = '';
    m.board(0, 0, 520, 760);
    m.title(0, 322, w.code, 36);
    m.board(0, 248, 380, 76, 'sheet', 1);
    const show = m.text(0, 248, ' ', 42, PAL.print, 'center', undefined, { font: 'number', shadow: undefined });
    const draw = (): void => show.setText(code.padEnd(LENGTH, '·').split('').join(' '));
    draw();
    [...KEYS].forEach((c, i) => {
      const row = Math.floor(i / 6);
      m.button(-190 + (i % 6) * 76, 160 - row * 70, 70, 64, 'side', () => { this.tap(); if (code.length < LENGTH) code += c; draw(); if (code.length === LENGTH) void this.enter(code); }, c, 28);
    });
    m.button(114, -190, 222, 64, 'side', () => { this.tap(); code = code.slice(0, -1); draw(); }, '←', 28);
    m.button(0, -300, 240, 68, 'side', () => { this.tap(); this.door(); }, w.back, 26);
  }
  private async enter(code: string | null): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    const { w, ctx } = this, m = this.fresh(), n = net(ctx);
    m.board(0, 20, 420, 200);
    m.text(0, 20, w.connecting, 28);
    try {
      const room = code === null ? await n.create({ max: 2 }) : await n.join(code);
      if (this.live) this.seated(room);
    } catch (e) {
      if (this.live) this.door(w.troubles[(e as NetError).reason] ?? w.troubles.offline);
    }
    this.busy = false;
  }

  /** Who is who: the wishes in the order of the seats; what is taken already goes to nobody else. */
  private people(room: Room): Map<string, number> {
    const out = new Map<string, number>(), free = [0, 1, 2, 3];
    for (const p of room.peers) { const a = this.wish.get(p.id); if (a !== undefined && free.includes(a)) { out.set(p.id, a); free.splice(free.indexOf(a), 1); } }
    for (const p of room.peers) if (!out.has(p.id)) out.set(p.id, free.shift()!);
    return out;
  }
  private seated(room: Room): void {
    const { ctx, w } = this;
    // Who reloaded the page, or came back from the result before the host has closed the round.
    const start = (): void => ctx.goto('play', running(ctx, room));
    room.onStart(start);
    if (room.round) {
      if (!this.ended(room)) { start(); return; }
      if (room.me.host) room.finish();
      room.onHost((h) => { if (h.me && room.round) room.finish(); });
      room.onFinish(() => this.table(room));
      const m = this.fresh();
      m.board(0, 20, 420, 200); m.text(0, 20, w.connecting, 28);
      return;
    }
    this.table(room);
  }
  private ended(room: Room): boolean { return Lobby.over === room.round?.seed; }
  /** The round this player has played to its end. */
  static over = -1;

  private table(room: Room): void {
    const { ctx, w } = this;
    let there = room.peers.length, drawn = false;
    const tell = (): void => { room.send('wish', this.mine); if (room.me.host) { room.send('place', this.place); room.send('best', this.best); } };
    const draw = (): void => {
      if (!this.live || room.phase !== 'lobby') return;
      const spot = this.p?.spot ?? -1, m = this.fresh(0), host = room.me.host, who = this.people(room);
      m.button(-W / 2 + 56, H / 2 - 56, 84, 70, 'side', () => this.home(), '←', 32);
      m.board(34, H / 2 - 56, 360, 76, 'sheet');
      m.text(-128, H / 2 - 55, w.code, 21, PAL.faint, 'left', undefined, { shadow: undefined });
      m.text(92, H / 2 - 55, room.code.split('').join(' '), 38, PAL.red, 'center', undefined, { font: 'number', shadow: undefined });
      m.board(0, 326, 330, 62, 'plaque'); { const t = m.title(0, 327, w.halls[this.place], 28); t.scaleX = t.scaleY = Math.min(1, 280 / t.width); }
      if (host) for (const d of [-1, 1]) m.button(216 * d, 326, 72, 66, 'side', () => { this.tap(); room.send('place', (this.place + d + 4) % 4); }, d < 0 ? '‹' : '›', 40);
      m.board(0, 62, 530, 392);
      const line = m.text(0, 194, w.share, 18, PAL.dim); line.scaleX = line.scaleY = Math.min(1, 420 / line.width);
      for (let i = 0; i < 2; i++) {
        const x = i ? 126 : -126, p = room.peers.find((q) => q.seat === i);
        if (!p) { m.board(x, 84, 168, 160, 'tile', 1).alpha = 0.45; m.text(x, 84, '?', 60, PAL.dim); continue; }
        const a = who.get(p.id)!;
        if (p.me) m.button(x, 84, 168, 160, 'tile', () => {
          this.tap();
          const taken = [...this.people(room)].filter(([id]) => id !== p.id).map(([, b]) => b);
          let next = a;
          do next = (next + 1) % 4; while (taken.includes(next));
          this.mine = next; room.send('wish', next);
        }); else m.board(x, 84, 168, 160, 'tile', 2);
        m.picture(x, 86, 'face' + a, 138, 5).alpha = p.here ? 1 : 0.4;
        m.text(x, -16, p.me ? `${w.you} · ${w.names[a]}` : w.names[a], 24, p.me ? PAL.gold : PAL.paper);
        m.text(x, -50, p.host ? w.host : p.ready ? w.ready : '…', 19, p.ready || p.host ? PAL.good : PAL.dim);
      }
      m.title(0, 84, 'VS', 34, { font: 'number' });
      m.board(0, -190, 530, 124);
      m.text(-206, -190, w.games, 22, PAL.paper, 'left');
      [1, 3].forEach((n, i) => {
        const x = -22 + i * 152, label = i ? w.three : w.one, on = this.best === n;
        if (host) { const b = m.button(x, -190, 146, 62, on ? 'main' : 'side', () => { this.tap(); room.send('best', n); }, label, 21), t = b.parts[1]; if (t.width > 122) t.scaleX = t.scaleY = 122 / t.width; } else if (on) m.text(x, -190, label, 23, PAL.gold);
      });
      const others = room.peers.filter((p) => !p.host), go = others.length > 0 && others.every((p) => p.ready && p.here);
      m.board(0, -290, 500, 58, 'plaque');
      m.text(0, -289, others.length === 0 ? w.waiting : host ? (go ? w.allReady : w.someWait) : room.me.ready ? w.hostStarts : w.change, 22, PAL.dim, 'center', 460);
      m.first = m.buttons.length;
      if (host) {
        const b = m.button(0, -H / 2 + 100, 400, 92, go ? 'main' : 'side', () => {
          if (!go) return;
          this.tap();
          room.start({ place: this.place, best: this.best, who: [...room.peers].sort((p, q) => p.seat - q.seat).map((p) => this.people(room).get(p.id)!) } satisfies Start);
        }, w.go, 38);
        if (!go) for (const a of b.parts) a.alpha = 0.55;
      } else m.button(0, -H / 2 + 100, 400, 92, room.me.ready ? 'side' : 'main', () => { this.tap(); room.ready(!room.me.ready); }, room.me.ready ? w.notReady : w.ready, 34);
      if (drawn) m.resume(spot);
      drawn = true;
    };
    room.on('wish', (d, from) => { this.wish.set(from.id, d as number); draw(); });
    room.on('place', (d) => { if (this.place !== d) { this.place = d as number; this.scenery(); } draw(); });
    room.on('best', (d) => { this.best = d as number; draw(); });
    room.onPeers(() => {
      // Who comes later has not heard what was chosen before.
      if (room.peers.length > there) { hear(ctx, 'point', { volume: 0.6 }); tell(); }
      there = room.peers.length;
      draw();
    });
    room.onHost(draw);
    room.onLine((s) => { if (s === 'lost') this.door(w.troubles.offline); });
    draw(); tell();
  }
}
