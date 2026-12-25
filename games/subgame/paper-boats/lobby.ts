// The way to each other: open a stream and tell its number, or type in the number of a friend's. Then everybody says
// "ready", and the one who opened it chooses the stream and starts. Seat and boat are the same number; boats without a
// player belong to the computer.
import type { Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import type { Start } from './link';
import { H, PAL, W } from './look';
import { Panel, dress } from './panel';
import type { Setup } from './play';
import { hear } from './sounds';
import type { Row } from './streams';
import { TEXT, langOf } from './text';

/** What a room number is made of. */
const KEYS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LENGTH = 5;

export class Lobby {
  /** The round this player has rowed to its end. */
  static over = -1;
  private p: Panel | null = null;
  private busy = false;
  private live = true;
  /** The room has changed; it is drawn anew when no finger is on a button. */
  private stale: (() => void) | null = null;
  private readonly w;
  constructor(private ctx: Ctx, public level: number) {
    this.w = TEXT[langOf(ctx)];
    dress(ctx, 20);
    const n = net(ctx);
    if (n.room) this.seated(n.room); else if (n.invited) void this.enter(n.invited); else this.door();
  }

  update(dt: number): void {
    const { ctx: { input } } = this;
    if (this.stale && !input.pointer.down && !input.pointer.pressed) { const draw = this.stale; this.stale = null; draw(); }
    const { p } = this;
    if (!p) return;
    p.update(dt);
    if (input.pointer.pressed) p.press(input.pointer.x, input.pointer.y); else p.keys();
  }
  leave(): void { this.live = false; }

  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  private fresh(wait = 0.05): Panel { this.p?.close(); return (this.p = new Panel(this.ctx, 50, wait)); }
  private home(): void { this.tap(); net(this.ctx).room?.leave(); this.ctx.goto('title', 'home'); }

  /** Open a room or go to one. */
  private door(bad = ''): void {
    const { w } = this, m = this.fresh();
    this.stale = null;
    m.board(0, 20, 500, 500);
    m.title(0, 200, w.online, 40);
    m.text(0, 134, bad || w.share, 21, bad ? '#ffb08a' : PAL.dim, 'center', 400);
    m.button(0, 40, 380, 84, 'main', () => { this.tap(); void this.enter(null); }, w.create, 30);
    m.button(0, -56, 380, 84, 'side', () => { this.tap(); this.type(); }, w.join, 30);
    m.button(0, -150, 240, 68, 'side', () => this.home(), w.back, 26);
  }
  private type(): void {
    const { w } = this, m = this.fresh();
    let code = '';
    m.board(0, 0, 526, 780);
    m.title(0, 326, w.code, 36);
    m.board(0, 248, 380, 76, 'plaque', 1);
    const show = m.text(0, 249, ' ', 42, PAL.gold, 'center', undefined, { font: 'number' });
    const draw = (): void => show.setText(code.padEnd(LENGTH, '·').split('').join(' '));
    draw();
    [...KEYS].forEach((c, i) => {
      const row = Math.floor(i / 6);
      m.button(-190 + (i % 6) * 76, 160 - row * 70, 70, 64, 'side', () => { this.tap(); if (code.length < LENGTH) code += c; draw(); if (code.length === LENGTH) void this.enter(code); }, c, 28);
    });
    m.button(114, -190, 222, 64, 'side', () => { this.tap(); code = code.slice(0, -1); draw(); }, '←', 28);
    m.button(0, -296, 240, 68, 'side', () => { this.tap(); this.door(); }, w.back, 26);
  }
  /** Words while nothing else can be done. */
  private wait(): void {
    const m = this.fresh();
    m.board(0, 20, 440, 250);
    m.text(0, 70, this.w.connecting, 28);
    m.button(0, -30, 240, 68, 'side', () => this.home(), this.w.back, 26);
  }
  private async enter(code: string | null): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    const { w, ctx } = this, n = net(ctx);
    this.wait();
    try {
      const room = code === null ? await n.create({ max: 4 }) : await n.join(code);
      if (this.live) this.seated(room); else room.leave();
    } catch (e) {
      if (this.live) this.door(w.troubles[(e as NetError).reason] ?? w.troubles.offline);
    }
    this.busy = false;
  }

  private seated(room: Room): void {
    const start = (): void => { const d = room.round!.data as Start; this.level = d.level; this.ctx.goto('play', { mode: 'online', level: d.level, row: d.row } satisfies Setup); };
    room.onStart(start);
    if (!room.round) { this.table(room); return; }
    // Who reloaded the page goes on; who comes back from the result waits until the host has closed the round.
    if (Lobby.over !== room.round.seed) { start(); return; }
    const close = (): void => { if (room.me.host && room.round) room.finish(); };
    room.onHost(close);
    room.onFinish(() => this.table(room));
    this.wait();
    close();
  }

  private table(room: Room): void {
    const { ctx, w } = this;
    let there = room.peers.length, drawn = false, starting = false;
    // The one who opened the room chooses among the streams open to them.
    const open = ctx.content.reached('streams') + 1, within = (): void => { if (room.me.host) this.level = Math.min(this.level, open - 1); };
    within();
    const tell = (): void => { if (room.me.host) room.send('level', this.level); };
    const draw = (): void => {
      if (!this.live || room.phase !== 'lobby' || net(ctx).room !== room) return;
      const spot = this.p?.spot ?? -1, m = this.fresh(0), host = room.me.host;
      m.button(-W / 2 + 56, H / 2 - 56, 84, 70, 'side', () => this.home(), '←', 32);
      m.board(38, H / 2 - 56, 372, 76, 'plaque');
      m.text(-128, H / 2 - 55, w.code, 21, PAL.dim, 'left');
      m.text(98, H / 2 - 55, room.code.split('').join(' '), 38, PAL.gold, 'center', undefined, { font: 'number' });
      m.board(0, 318, 310, 64, 'plaque'); m.title(0, 319, w.stream.replace('#', String(this.level + 1)), 30);
      if (host && open > 1) for (const d of [-1, 1]) m.button(208 * d, 318, 76, 68, 'side', () => { this.tap(); room.send('level', (this.level + d + open) % open); }, d < 0 ? '‹' : '›', 40);
      if (host && open < ctx.content.count('streams')) { m.board(0, 367, 470, 34, 'plaque'); m.swap(null, 0, 368, w.onlyOpen, 19, PAL.gold, 430); }
      m.board(0, 20, 524, 470);
      m.text(0, 206, w.share, 20, PAL.dim, 'center', 430);
      for (let i = 0; i < room.max; i++) {
        const y = 136 - i * 80, q = room.peers.find((o) => o.seat === i);
        m.board(0, y, 436, 74, 'tile', 1).alpha = q ? 1 : 0.78;
        m.picture(-166, y + 1, 'face' + i, 58, 5).alpha = q ? (q.here ? 1 : 0.4) : 0.7;
        const name = m.text(-124, y + 1, w.boats[i], 25, PAL.bar.slice(0, 7), 'left', undefined, { shadow: undefined });
        if (q?.me) m.text(name.x + name.width / 2 + 12, y + 1, w.you, 20, PAL.main, 'left', undefined, { shadow: undefined });
        m.text(190, y + 1, !q ? w.cpu : q.host ? w.host : q.ready ? w.ready : '…', 20, q && (q.host || q.ready) ? '#2f8a45' : '#456a74', 'right', undefined, { shadow: undefined });
      }
      const others = room.peers.filter((q) => !q.host), go = others.length > 0 && others.every((q) => q.ready && q.here);
      m.board(0, -258, 500, 60, 'plaque');
      m.swap(null, 0, -257, others.length === 0 ? w.waiting : host ? (go ? w.allReady : w.someWait) : room.me.ready ? w.hostStarts : w.sayReady, 22, PAL.gold, 450);
      m.first = m.buttons.length;
      if (host) {
        const b = m.button(0, -H / 2 + 96, 400, 92, go ? 'main' : 'side', () => {
          if (!go || starting) return;
          this.tap(); starting = true;
          const level = this.level;
          // Only the host asks the platform; the others get the stream with the start.
          void ctx.content.get<Row>('streams', level).then((row) => { if (this.live && room.me.host && room.phase === 'lobby') room.start({ level, row } satisfies Start); }).finally(() => { starting = false; });
        }, w.start, 38);
        if (!go) for (const a of b.parts) a.alpha = 0.55;
      } else m.button(0, -H / 2 + 96, 400, 92, room.me.ready ? 'side' : 'main', () => { this.tap(); room.ready(!room.me.ready); }, room.me.ready ? w.notReady : w.ready, 34);
      if (drawn) m.resume(spot);
      drawn = true;
    };
    const again = (): void => { this.stale = draw; };
    room.on('level', (d) => { this.level = d as number; again(); });
    room.onPeers(() => {
      // Who comes later has not heard what was chosen before.
      if (room.peers.length > there) { hear(ctx, 'up', { volume: 0.5 }); tell(); }
      there = room.peers.length;
      again();
    });
    room.onHost(() => { within(); tell(); again(); });
    room.onLine((s) => { if (s === 'lost') this.door(w.troubles.offline); });
    draw(); tell();
  }
}
