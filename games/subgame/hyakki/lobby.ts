// The way to each other: open a room and tell its code, or type in the code of a friend's. Whoever opened it is the red
// master and starts when the other has said "ready".
import type { Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { langOf, PAL, sfx, TEXT, type Words } from './kit';
import { Panel } from './panel';

/** What a room code is made of. */
const KEYS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LENGTH = 5;

export class Lobby {
  /** The night this player has seen to its end. */
  static over = -1;
  private p: Panel | null = null;
  private busy = false;
  private live = true;
  /** The room has changed; it is drawn anew when no finger is on a button. */
  private stale: (() => void) | null = null;
  private t: Words;
  constructor(private ctx: Ctx) {
    this.t = TEXT[langOf(ctx)];
    const n = net(ctx);
    if (n.room) this.seated(n.room); else if (n.invited) void this.enter(n.invited); else this.door();
  }

  update(dt: number): void {
    const { pointer } = this.ctx.input;
    if (this.stale && !pointer.down && !pointer.pressed) { const draw = this.stale; this.stale = null; draw(); }
    this.p?.update(dt);
  }
  leave(): void { this.live = false; }

  private fresh(wait = 0.05): Panel { this.p?.close(); return (this.p = new Panel(this.ctx, wait)); }
  private home(): void { net(this.ctx).room?.leave(); this.ctx.goto('title', 'home'); }

  /** Open a room or go to one. */
  private door(bad = ''): void {
    const { t } = this, m = this.fresh();
    this.stale = null;
    m.board(0, 60, 500, 560);
    m.title(0, 262, t.online, 46, 400);
    m.text(0, 196, bad || t.share, 21, bad ? '#ffab94' : '#e6d9b8', 410);
    m.button(0, 100, 360, 80, true, () => void this.enter(null), t.create, 32);
    m.button(0, 4, 360, 80, false, () => this.type(), t.join, 32);
    m.button(0, -92, 260, 70, false, () => this.home(), t.back, 28);
  }
  private type(): void {
    const { t } = this, m = this.fresh();
    let code = '';
    m.board(0, 20, 526, 800);
    m.title(0, 352, t.code, 42);
    m.board(0, 280, 370, 74, 'plaque', 1);
    let show = m.text(0, 280, ' ', 42, PAL.gold);
    const draw = (): void => { show.setText(code.padEnd(LENGTH, '·').split('').join(' ')); };
    draw();
    const add = (c: string): void => { if (code.length < LENGTH) code += c; draw(); if (code.length === LENGTH) void this.enter(code); };
    [...KEYS].forEach((c, i) => m.button(-190 + (i % 6) * 76, 196 - Math.floor(i / 6) * 70, 72, 64, false, () => add(c), c, 30));
    m.button(114, -154, 224, 64, false, () => { code = code.slice(0, -1); draw(); }, '←', 30);
    m.button(0, -266, 260, 70, false, () => this.door(), t.back, 28);
  }
  /** Words while nothing else can be done. */
  private wait(): void {
    const m = this.fresh();
    m.board(0, 40, 440, 260);
    m.text(0, 84, this.t.connecting, 28);
    m.button(0, -20, 260, 70, false, () => this.home(), this.t.back, 28);
  }
  private async enter(code: string | null): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    const { t, ctx } = this, n = net(ctx);
    this.wait();
    try {
      const room = code === null ? await n.create({ max: 2 }) : await n.join(code);
      if (this.live) this.seated(room); else room.leave();
    } catch (e) {
      const { reason } = e as NetError;
      if (this.live) this.door(reason === 'no-room' ? t.noRoom : reason === 'full' ? t.full : reason === 'playing' ? t.playing : t.offline);
    }
    this.busy = false;
  }

  private seated(room: Room): void {
    const start = (): void => this.ctx.goto('play', 'online');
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
    const { ctx, t } = this;
    let there = room.peers.length, drawn = false;
    const draw = (): void => {
      if (!this.live || room.phase !== 'lobby' || net(ctx).room !== room) return;
      const spot = this.p?.spot ?? -1, m = this.fresh(0), host = room.me.host, other = room.peers.find((q) => !q.me);
      m.board(0, 60, 520, 640);
      m.text(0, 312, t.code, 22, '#e6d9b8');
      m.text(0, 260, room.code.split('').join(' '), 54, PAL.gold);
      m.text(0, 206, t.share, 19, '#e6d9b8', 440);
      for (const i of [0, 1]) {
        const x = i ? 116 : -116, q = room.peers.find((p) => p.seat === i);
        m.board(x, 58, 206, 240, 'plaque', 1);
        const pic = m.picture(x, 78, i ? 'hero2' : 'hero', 1.55);
        pic.alpha = q ? (q.here ? 1 : 0.4) : 0.22;
        if (i) pic.scaleX = -1;
        m.text(x, -12, i ? t.blue : t.red, 21, i ? '#7fe0f0' : '#ff9a86', 180);
        m.text(x, -40, !q ? t.empty : (q.me ? t.you + ' · ' : '') + (q.host ? t.host : q.ready ? t.ready : '…'), 19, q && (q.host || q.ready) ? '#a5f5c0' : '#e6d9b8', 180);
      }
      const go = !!other && other.ready && other.here;
      m.text(0, -90, !other ? t.waiting : host ? (go ? t.allReady : t.someWait) : room.me.ready ? t.hostStarts : t.sayReady, 22, PAL.gold, 450);
      if (host) {
        const b = m.button(0, -160, 360, 80, go, () => { if (go) room.start(); }, t.start, 34);
        if (!go) for (const a of b.parts) a.alpha = 0.5;
      } else m.button(0, -160, 360, 80, !room.me.ready, () => room.ready(!room.me.ready), room.me.ready ? t.notReady : t.ready, 32);
      m.button(0, -330, 260, 66, false, () => this.home(), t.leave, 26);
      if (drawn) m.resume(spot);
      drawn = true;
    };
    const again = (): void => { this.stale = draw; };
    room.onPeers(() => { if (room.peers.length > there) sfx(ctx, 'heal', 0.5); there = room.peers.length; again(); });
    room.onHost(again);
    room.onLine((s) => { if (s === 'lost') this.door(t.offline); });
    draw();
  }
}
