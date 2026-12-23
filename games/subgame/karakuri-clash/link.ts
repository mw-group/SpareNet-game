// The other machine of an online fight: hears and tells, and knows what is wrong when it is quiet.

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room } from '../../../engine/api/net';
import { Duel, type Packet, type Whole } from './duel';
import { Pace } from './pace';
import type { TEXT } from './words';

/** Seconds without any word from the other one after which the fight is called off. */
const SILENT = 25;
/** This page. A page that is loaded again is another one. */
const PAGE = 1 + Math.floor(Math.random() * 1e9);

/** Why a fight ended without being fought out: the other one left or fell silent, this machine was away, or its line is lost for good. */
export type End = 'left' | 'silent' | 'away' | 'lost';

export class Link {
  readonly room: Room;
  readonly side: 0 | 1;
  /** Both players, left one first. */
  readonly players: readonly Peer[];
  /** The fight; null after a reload until the other machine has sent it. */
  readonly duel: Duel | null;
  /** The fight as the other machine sent it. */
  given: Duel | null = null;
  readonly pace = new Pace();
  heard = false;
  end: End | null = null;

  private seed: number;
  private at: number;
  private quiet = 0; private still = 0;
  private told = false; private theirEnd = false;
  private down = false;
  private asking = 0;
  private was = -1;

  constructor(ctx: Ctx, d: { a: string; b: string; back?: boolean; duel?: Duel }) {
    const room = this.room = net(ctx).room!, round = room.round!;
    this.players = [...round.players].sort((p, q) => p.seat - q.seat);
    this.side = this.players[0].me ? 0 : 1;
    this.seed = round.seed % 65536; this.at = round.at;
    this.duel = d.duel ?? (d.back ? null : new Duel(d.a, d.b, this.side, PAGE));
    room.onShare((state, from, at) => {
      const [seed, p, way] = state as [number, Packet, number];
      if (from.me || seed !== this.seed) return;
      this.quiet = 0;
      if (!this.duel?.hear(p)) return;
      this.pace.heard(p.t, way, room.now() - at, this.duel.frame);
      this.heard = true;
    });
    room.on('last', (data, from) => {
      const p = data as { s: number; f: number; r: [number, number][]; away?: boolean };
      if (from.me || p.s !== this.seed) return;
      if (p.away) { this.end ??= 'away'; this.close(); return; }
      this.theirEnd = true;
      this.duel?.hearLast(p);
      if (this.duel?.winner !== null) this.close();
    });
    // A page that was loaded again asks for the fight; the answer carries its number, so that old answers mean nothing.
    room.on('back', (page, from) => { if (!from.me && this.duel) room.send('whole', { page, w: this.duel.whole(page as number) }); });
    room.on('whole', (data, from) => { const { page, w } = data as { page: number; w: Whole }; if (!from.me && page === PAGE && (!this.duel || this.duel.split)) this.given = Duel.from(w, this.side, PAGE); });
    room.onGone((p) => { if (!p.me && this.duel?.winner === null) this.end ??= 'left'; this.close(); });
    room.onHost(() => { if (this.end || this.theirEnd) this.close(); });
    room.onLine((s) => { this.down = s === 'down'; if (s === 'lost') this.end ??= 'lost'; });
  }

  get started(): boolean { return this.room.now() >= this.at; }

  /** The host closes the round, so that the room can be used again. */
  private close(): void { if (this.room.me.host && this.room.phase === 'playing') this.room.finish(); }

  /** Once a frame, before the steps of the fight. */
  frame(dt: number): void {
    const { room, duel } = this;
    if (this.end) return;
    // A page that slept in the background has not listened: that is not the other one's silence.
    if (this.started) this.quiet += Math.min(dt, 0.1);
    if (!duel) {
      this.asking -= dt;
      if (this.asking <= 0) { this.asking = 3; room.send('back', PAGE); }
    } else {
      // Should the two machines ever differ, the host's fight counts.
      if (duel.split && !room.me.host) { this.asking -= dt; if (this.asking <= 0) { this.asking = 3; room.send('back', PAGE); } }
      if (duel.calm && this.heard) duel.delay = this.pace.delay;
      room.share([this.seed, duel.tell(), Math.round(this.pace.mine)]);
      this.still = duel.frame === this.was ? this.still + dt : 0;
      this.was = duel.frame;
      if (duel.winner !== null && !this.told) { this.told = true; room.send('last', { s: this.seed, ...duel.last() }); if (this.theirEnd) this.close(); }
    }
    if (this.quiet > SILENT && duel?.winner == null) { this.end = 'silent'; room.send('last', { s: this.seed, f: 1, r: [], away: true }); this.close(); }
  }

  /** What to tell the player about the line, as a name in TEXT; empty when all is well. */
  state(): keyof typeof TEXT | '' {
    if (this.down) return 'selfDown';
    if (!this.duel) return 'connect';
    if (!this.started) return 'soon';
    const foe = this.room.peers.find((p) => !p.me);
    if (this.duel.winner !== null) return '';
    if (foe && !foe.here && this.still > 0.3) return 'comeBack';
    return this.still > 0.6 ? 'waitFoe' : '';
  }
}
