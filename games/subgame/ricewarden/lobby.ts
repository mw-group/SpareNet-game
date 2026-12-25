// The way to each other: open a room and tell its code, or type in the code of a friend's. The guest says "ready", the one
// who opened the room chooses the hill and starts.
import type { Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import type { Start } from './link';
import type { MapDef } from './rules';
import { H, W } from './look';
import { Panel } from './panel';
import type { Chosen } from './play';
import { hear } from './sounds';
import { PAL } from './skin';
import { TEXT, langOf } from './words';

/** What a room number is made of. */
const KEYS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LENGTH = 5;

export class Lobby {
  /** The round this player has already been sent into. */
  static over = -1;
  private p: Panel | null = null;
  private busy = false;
  private live = true;
  /** The room has changed; it is drawn anew when no finger is on a button. */
  private stale: (() => void) | null = null;
  private readonly w;
  constructor(private ctx: Ctx, private level: number) {
    this.w = TEXT[langOf(ctx)];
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
    m.board(0, 0, 640, 470);
    m.title(0, 176, w.online, 42);
    m.text(0, 112, bad || w.share, 21, bad ? PAL.bad : PAL.dim, 'center', 540);
    m.button(0, 26, 420, 84, 'main', () => { this.tap(); void this.enter(null); }, w.create, 30);
    m.button(0, -72, 420, 84, 'side', () => { this.tap(); this.type(); }, w.join, 30);
    m.button(0, -170, 260, 66, 'side', () => this.home(), w.back, 25);
  }
  private type(): void {
    const { w } = this, m = this.fresh();
    let code = '';
    m.board(0, 0, 1010, 610);
    m.title(-290, 246, w.code, 36);
    m.board(110, 246, 420, 72, 'plaque', 1);
    const show = m.text(110, 247, ' ', 42, PAL.gold, 'center', undefined, { font: 'number' });
    const draw = (): void => show.setText(code.padEnd(LENGTH, '-').split('').join(' '));
    draw();
    [...KEYS].forEach((c, i) => {
      const row = Math.floor(i / 8);
      m.button(-410 + (i % 8) * 117, 150 - row * 88, 106, 78, 'side', () => { this.tap(); if (code.length < LENGTH) code += c; draw(); if (code.length === LENGTH) void this.enter(code); }, c, 32);
    });
    m.button(130, -230, 230, 72, 'side', () => { this.tap(); code = code.slice(0, -1); draw(); }, '←', 30);
    m.button(-130, -230, 230, 72, 'side', () => { this.tap(); this.door(); }, w.back, 26);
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
      const room = code === null ? await n.create({ max: 2 }) : await n.join(code);
      if (this.live) this.seated(room); else room.leave();
    } catch (e) {
      if (this.live) this.door(w.troubles[(e as NetError).reason] ?? w.troubles.offline);
    }
    this.busy = false;
  }

  private seated(room: Room): void {
    const start = (): void => { const d = room.round!.data as Start; Lobby.over = room.round!.seed; this.ctx.goto('play', { mode: 'online', level: d.level, map: d.map } satisfies Chosen); };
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
    let there = room.peers.length, drawn = false;
    // The one who opened the room chooses among the hills that are open to them.
    const open = this.ctx.content.reached('hills') + 1;
    let starting = false;
    const begin = async (): Promise<void> => {
      if (starting) return;
      starting = true;
      // The hill travels with the start: to the other one it may not be open yet.
      try { const { level } = this, map = await ctx.content.get<MapDef>('hills', level); if (this.live && room.phase === 'lobby' && room.me.host) room.start({ level, map } satisfies Start); } finally { starting = false; }
    };
    const tell = (): void => { if (room.me.host) { this.level = Math.min(this.level, open - 1); room.send('choice', [this.level]); } };
    const draw = (): void => {
      if (!this.live || room.phase !== 'lobby' || net(ctx).room !== room) return;
      const spot = this.p?.spot ?? -1, m = this.fresh(0), host = room.me.host, choose = (level: number) => (): void => { this.tap(); room.send('choice', [level]); };
      m.button(-W / 2 + 62, H / 2 - 54, 92, 70, 'side', () => this.home(), '←', 32);
      m.board(0, H / 2 - 54, 520, 74, 'plaque');
      m.text(-230, H / 2 - 53, w.code, 22, PAL.dim, 'left');
      m.text(90, H / 2 - 53, room.code.split('').join(' '), 40, PAL.gold, 'center', undefined, { font: 'number' });
      m.board(0, 4, 860, 440);
      m.title(0, 156, w.hill.replace('#', String(this.level + 1)), 36);
      if (host && open > 1) for (const d of [-1, 1]) m.button(230 * d, 156, 92, 72, 'side', choose((this.level + d + open) % open), d < 0 ? '‹' : '›', 40);
      for (let i = 0; i < room.max; i++) {
        const y = 48 - i * 98, q = room.peers.find((o) => o.seat === i);
        m.board(0, y, 720, 74, 'tile', 1).alpha = q ? 1 : 0.7;
        m.dot(-316, y + 1, 15, i ? '#4fa8d8' : '#e8a838', 3);
        const name = m.text(-284, y + 1, w.player.replace('#', String(i + 1)), 26, PAL.ink, 'left', undefined, { shadow: undefined });
        if (q?.me) m.text(name.x + name.width / 2 + 14, y + 1, w.you, 20, PAL.main, 'left', undefined, { shadow: undefined });
        m.text(328, y + 1, !q ? '…' : q.host ? w.host : q.ready ? w.ready : '…', 21, q && (q.host || q.ready) ? '#2f8a45' : '#456a74', 'right', undefined, { shadow: undefined });
      }
      const others = room.peers.filter((q) => !q.host), go = others.length > 0 && others.every((q) => q.ready && q.here);
      m.swap(null, 0, -166, others.length === 0 ? w.share : host ? (go ? w.allReady : w.someWait) : room.me.ready ? w.hostStarts : w.sayReady, 22, PAL.gold, 800);
      m.first = m.buttons.length;
      if (host) {
        const b = m.button(0, -H / 2 + 76, 420, 90, go ? 'main' : 'side', () => { if (!go) return; this.tap(); void begin(); }, w.begin, 36);
        if (!go) for (const a of b.parts) a.alpha = 0.55;
      } else m.button(0, -H / 2 + 76, 420, 90, room.me.ready ? 'side' : 'main', () => { this.tap(); room.ready(!room.me.ready); }, room.me.ready ? w.notReady : w.ready, 32);
      if (drawn) m.resume(spot);
      drawn = true;
    };
    const again = (): void => { this.stale = draw; };
    room.on('choice', (d) => { [this.level] = d as [number]; again(); });
    room.onPeers(() => {
      // Who comes later has not heard what was chosen before.
      if (room.peers.length > there) { hear(ctx, 'star', { volume: 0.5 }); tell(); }
      there = room.peers.length;
      again();
    });
    room.onHost(() => { tell(); again(); });
    room.onLine((s) => { if (s === 'lost') this.door(w.troubles.offline); });
    draw(); tell();
  }
}
