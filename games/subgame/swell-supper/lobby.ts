// The way to each other: open a ship and tell its number, or type in the number of a friend's ship. Then everybody
// chooses a cook and says "ready", and the captain, who opened it, chooses the galley and starts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { Panel, dress } from './panel';
import type { Setup } from './play';
import type { Level } from './rules';
import { CREW, H, PAL, PRINT, W } from './skin';
import { hear, MUSIC } from './sounds';
import { TEXT, langOf } from './text';

/** What a room number is made of. */
const KEYS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LENGTH = 5;
/** What the captain decides for everybody at the start; `animals` in the order of the seats. The captain brings the kitchen along: the others may not have got so far. */
interface Start { place: number; kitchen: Level; animals: number[] }

/** The game that the room is in the middle of. */
export function running(_ctx: Ctx, room: Room): Setup {
  const { players, data } = room.round!, start = data as Start, all = [...players].sort((a, b) => a.seat - b.seat);
  return { mode: 'online', level: start.place, kitchen: start.kitchen, looks: start.animals, kinds: all.map((p) => (p.id === room.me.id ? 'me' : 'far')) };
}

export class Lobby {
  private p: Panel | null = null;
  private back: Actor | null = null;
  private busy = false;
  private live = true;
  private place: number;
  /** Which cook everybody would like to be, by player. */
  private wish = new Map<string, number>();
  private readonly w;
  constructor(private ctx: Ctx, place: number, animal: number) {
    this.w = TEXT[langOf(ctx)];
    this.place = place;
    this.mine = animal;
    dress(ctx, 20);
    if (MUSIC.lobby) ctx.audio.music('lobby', { volume: 0.45 });
    this.back?.kill();
    this.back = ctx.world.spawn({ x: 0, y: 0, image: 'harbour', size: { width: 1280, height: 720 }, layer: -5 });
    const n = net(ctx);
    if (n.room) this.seated(n.room); else if (n.invited) void this.enter(n.invited); else this.door();
  }
  private mine: number;
  get where(): number { return this.place; }
  get animal(): number { return this.mine; }

  update(dt: number): void {
    const { p, ctx: { input } } = this;
    if (!p) return;
    p.update(dt);
    if (input.pointer.pressed) p.press(input.pointer.x, input.pointer.y); else p.keys();
  }
  leave(): void { this.live = false; }

  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  private fresh(wait = 0.05): Panel { this.p?.close(); return (this.p = new Panel(this.ctx, 50, wait)); }
  private home(): void { this.tap(); net(this.ctx).room?.leave(); this.ctx.goto('title'); }

  /** Open a ship or go to one. */
  private door(bad = ''): void {
    const { w } = this, m = this.fresh();
    m.board(0, 0, 560, 440);
    m.title(0, 166, w.online, 38);
    m.text(0, 108, bad || w.share, 20, bad ? '#ffb08a' : PAL.dim, 'center', 460);
    m.button(0, 34, 380, 78, 'main', () => { this.tap(); void this.enter(null); }, w.create, 28);
    m.button(0, -54, 380, 78, 'side', () => { this.tap(); this.type(); }, w.join, 28);
    m.button(0, -146, 240, 64, 'side', () => this.home(), w.back, 24);
  }
  private type(): void {
    const { w } = this, m = this.fresh();
    let code = '';
    m.board(0, 0, 860, 500);
    m.title(-250, 200, w.code, 32);
    m.board(110, 200, 380, 70, 'plaque', 1);
    const show = m.text(110, 200, ' ', 38, PAL.print, 'center', undefined, { ...PRINT, font: 'number' });
    const draw = (): void => show.setText(code.padEnd(LENGTH, '·').split('').join(' '));
    draw();
    [...KEYS].forEach((c, i) => m.button(-342 + (i % 8) * 80, 122 - Math.floor(i / 8) * 74, 74, 66, 'side', () => { this.tap(); if (code.length < LENGTH) code += c; draw(); if (code.length === LENGTH) void this.enter(code); }, c, 28));
    m.button(298, 122, 74, 66, 'main', () => { this.tap(); code = code.slice(0, -1); draw(); }, '←', 28);
    m.button(0, -196, 240, 62, 'side', () => { this.tap(); this.door(); }, w.back, 24);
  }
  private async enter(code: string | null): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    const { w, ctx } = this, m = this.fresh(), n = net(ctx);
    m.board(0, 0, 420, 180);
    m.text(0, 0, w.connecting, 26);
    try {
      const room = code === null ? await n.create({ max: 4 }) : await n.join(code);
      if (this.live) this.seated(room);
    } catch (e) {
      if (this.live) this.door(w.troubles[(e as NetError).reason] ?? w.troubles.offline);
    }
    this.busy = false;
  }

  /** Who is which cook: the wishes in the order of the seats; what is taken already goes to nobody else. */
  private animals(room: Room): Map<string, number> {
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
      if (Lobby.over !== room.round.seed) { start(); return; }
      if (room.me.host) room.finish();
      room.onHost((h) => { if (h.me && room.round) room.finish(); });
      room.onFinish(() => this.table(room));
      const m = this.fresh();
      m.board(0, 0, 620, 180); m.text(0, 0, w.wait, 22, PAL.paper, 'center', 540);
      return;
    }
    this.table(room);
  }
  /** The round this player has played to its end. */
  static over = -1;

  private table(room: Room): void {
    const { ctx, w } = this;
    let there = room.peers.length, drawn = false;
    const tell = (): void => { room.send('wish', this.mine); if (room.me.host) room.send('place', this.place); };
    const draw = (): void => {
      if (!this.live || room.phase !== 'lobby') return;
      const spot = this.p?.spot ?? -1, m = this.fresh(0), host = room.me.host, who = this.animals(room), open = ctx.content.reached('levels') + 1;
      m.button(-W / 2 + 54, H / 2 - 46, 80, 62, 'side', () => this.home(), '←', 30);
      m.board(0, H / 2 - 46, 420, 66, 'plaque');
      m.text(-190, H / 2 - 46, w.code, 20, PAL.faint, 'left', undefined, PRINT);
      m.text(66, H / 2 - 46, room.code.split('').join(' '), 36, PAL.red, 'center', undefined, { ...PRINT, font: 'number' });
      m.board(0, 144, 520, 62, 'strip'); m.title(0, 144, `${this.place + 1}  ${w.kitchens[this.place]}`, 28);
      if (host) for (const d of [-1, 1]) m.button(312 * d, 144, 72, 66, 'side', () => { this.tap(); room.send('place', (this.place + d + open) % open); }, d < 0 ? '‹' : '›', 38);
      m.board(0, -10, 720, 236);
      m.text(0, 76, w.share, 19, PAL.dim);
      for (let i = 0; i < room.max; i++) {
        const x = (i - (room.max - 1) / 2) * 168, p = room.peers.find((q) => q.seat === i);
        if (!p) { m.board(x, 10, 92, 92, 'tile', 1).alpha = 0.4; m.text(x, 10, '?', 36, PAL.paper); continue; }
        const a = who.get(p.id)!;
        if (p.me) m.button(x, 10, 92, 92, 'tile', () => {
          this.tap();
          const taken = [...this.animals(room)].filter(([id]) => id !== p.id).map(([, b]) => b);
          let next = a;
          do next = (next + 1) % 4; while (taken.includes(next));
          this.mine = next; room.send('wish', next);
        }); else m.board(x, 10, 92, 92, 'tile', 2);
        m.picture(x, 12, 'face' + a, 78, 5).alpha = p.here ? 1 : 0.4;
        m.text(x, -52, p.me ? w.you : w.cook.replace('n', String(i + 1)), 19, p.me ? PAL.gold : PAL.paper);
        m.text(x, -78, p.host ? w.host : p.ready ? w.ready : '…', 17, p.ready || p.host ? '#8ff0a0' : PAL.dim);
      }
      const others = room.peers.filter((p) => !p.host), go = others.length > 0 && others.every((p) => p.ready && p.here);
      m.board(0, -150, 520, 46, 'plaque');
      m.text(0, -150, others.length === 0 ? w.waiting : host ? (go ? w.allReady : w.someWait) : room.me.ready ? w.hostStarts : w.ready + '?', 20, PAL.print, 'center', 480, PRINT);
      m.first = m.buttons.length;
      if (host) {
        const b = m.button(0, -H / 2 + 56, 360, 78, go ? 'main' : 'side', () => {
          if (!go) return;
          this.tap();
          const place = this.place;
          void ctx.content.get<Level>('levels', place).then((kitchen) => { if (this.live && room.me.host && room.phase === 'lobby') room.start({ place, kitchen, animals: [...room.peers].sort((p, q) => p.seat - q.seat).map((p) => this.animals(room).get(p.id)!) } satisfies Start); });
        }, w.start, 32);
        if (!go) for (const a of b.parts) a.alpha = 0.55;
      } else m.button(0, -H / 2 + 56, 360, 78, room.me.ready ? 'side' : 'main', () => { this.tap(); room.ready(!room.me.ready); }, room.me.ready ? w.notReady : w.ready, 30);
      if (drawn) m.resume(spot);
      drawn = true;
    };
    room.on('wish', (d, from) => { this.wish.set(from.id, d as number); draw(); });
    room.on('place', (d) => { this.place = d as number; draw(); });
    room.onPeers(() => {
      // Who comes later has not heard what was chosen before.
      if (room.peers.length > there) { hear(ctx, 'order', { volume: 0.6 }); tell(); }
      there = room.peers.length;
      draw();
    });
    // Whoever steers now has perhaps not got as far as the one before.
    const steer = (): void => { if (room.me.host) this.place = Math.min(this.place, ctx.content.reached('levels')); };
    room.onHost(() => { steer(); tell(); draw(); });
    room.onLine((s) => { if (s === 'lost') this.door(w.troubles.offline); });
    steer(); draw(); tell();
  }
}
