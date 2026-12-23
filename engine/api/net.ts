// Middle engine API: playing together over the network (version 0, under review)
//
// Two to eight players in one room (most games: two to four). A room is opened by one player and joined by the others with
// a short code or an invite link. The room outlives scenes: open it in a lobby scene, keep
// playing in the game scene. Handlers a scene registers are dropped when the scene ends.
//
// Two ways to talk, pick by the kind of game:
//  - `send` / `on`   for moves (billiards, bowling, cards): every message arrives, and everyone,
//                    the sender included, gets all messages in the same order.
//  - `share` / `onShare` for things that change all the time (a rider's position): only the
//                    newest one matters, older ones may be skipped. Call it 15 to 20 times a second.
//
// How the bytes travel (today a relay in the local development server) is hidden behind one
// carrier inside the engine and can change without touching a game.
//
// Call net(ctx) wherever needed; it always returns the same object.

import type { Ctx, Off } from './core';

export function net(ctx: Ctx): Net {
  return ctx.use<Net>('net');
}

export interface Net {
  /** The room code of the invite link this page was opened with, or null. If set, offer "join" straight away. */
  readonly invited: string | null;
  /** The room this player is in, or null. Still set after a scene change. */
  readonly room: Room | null;
  /** Open a new room and become its host. `max` is 2 to 8 (default 4). Above 4, keep what each player shares small: everyone receives everyone's. */
  create(opts?: { name?: string; max?: number }): Promise<Room>;
  /** Join a room by its code. Rejects with a NetError. After a page reload the player gets the old seat back. */
  join(code: string, opts?: { name?: string }): Promise<Room>;
  /**
   * For testing: a worse line. `delay` and `jitter` in milliseconds each way, `loss` 0 to 1
   * (only `share` loses anything; `send` just arrives later). null switches it off.
   * The page address can set the same: ?lag=120&jitter=40&loss=0.1
   */
  worsen(line: { delay?: number; jitter?: number; loss?: number } | null): void;
}

/** Why create or join failed. Read `reason`, show your own words. */
export interface NetError extends Error {
  reason: 'no-room' | 'full' | 'playing' | 'offline';
}

export interface Peer {
  /** Stays the same for as long as the player is in the room, also across a reconnect. */
  readonly id: string;
  /** 0 to max-1, in order of arrival; a seat freed by a leaver is given to the next newcomer. */
  readonly seat: number;
  readonly name: string;
  readonly ready: boolean;
  readonly host: boolean;
  /** This player. */
  readonly me: boolean;
  /** False while the player's line is down. They keep the seat for 30 seconds, then they are out. */
  readonly here: boolean;
}

/** What the host started: the same for everyone. */
export interface Round {
  /** Give this to your own random generator so that every machine rolls the same numbers. */
  readonly seed: number;
  /** Room time (see Room.now) at which play begins: three seconds after the host pressed start. Count down to it. */
  readonly at: number;
  /** Whatever the host passed to start(): the track, the rules. */
  readonly data: unknown;
  /** The players of this round by seat, as they were at the start. */
  readonly players: readonly Peer[];
}

export interface Room {
  readonly code: string;
  /** The address to send to a friend; opening it leads into this room. */
  readonly link: string;
  readonly max: number;
  /** Everyone in the room, by seat. */
  readonly peers: readonly Peer[];
  readonly me: Peer;
  readonly host: Peer;
  /** 'lobby' while waiting, 'playing' between start() and finish(). Nobody new can join while playing. */
  readonly phase: 'lobby' | 'playing';
  /** The running round, or null in the lobby. A player who reloads the page finds it set right after join(). */
  readonly round: Round | null;
  /** A clock all players share, in milliseconds. Use it for countdowns and to place shared states in time. */
  now(): number;
  /** Milliseconds a message takes to the relay and back. */
  readonly ping: number;

  /** Say "I am ready" (or not any more). */
  ready(on: boolean): void;
  /** Host only: begin a round. Everyone, the host included, gets onStart. */
  start(data?: unknown): void;
  /** Host only: end the round and go back to the lobby. `data` is the result (the final order). Everyone gets onFinish. */
  finish(data?: unknown): void;
  /** Leave the room for good. */
  leave(): void;

  /**
   * A move. Arrives for certain and in the same order for everyone; your own messages come back
   * to your own handler too, so apply a move only when it arrives, never when you send it.
   * `to` sends it to one player only (then it does not come back to you).
   */
  send(type: string, data?: unknown, to?: Peer): void;
  on(type: string, fn: (data: unknown, from: Peer) => void): Off;

  /**
   * This player's newest state. Keep it small (a few numbers). The engine sends at most 20 a second
   * and drops what is overtaken. `at` in the handler is the room time at which it was sent.
   */
  share(state: unknown): void;
  onShare(fn: (state: unknown, from: Peer, at: number) => void): Off;

  onStart(fn: (round: Round) => void): Off;
  onFinish(fn: (data: unknown) => void): Off;
  /** Someone came, went, got ready, lost or regained the line, or the host changed. Redraw the lobby from `peers`. */
  onPeers(fn: () => void): Off;
  /** A player is out for good: they left, or their line was down for 30 seconds. */
  onGone(fn: (peer: Peer, why: 'left' | 'timeout') => void): Off;
  /** The host is out and this is the new one (the lowest seat still there). It may be you: check `room.me.host`. */
  onHost(fn: (host: Peer) => void): Off;
  /** This player's own line: down (the engine keeps trying), back again, or lost for good (the room is over for them). */
  onLine(fn: (state: 'down' | 'back' | 'lost') => void): Off;
}

// Notes for turn games (billiards, bowling):
//  - Let ONE machine decide what is uncertain. The player whose turn it is sends the shot
//    (angle, power); everyone simulates it from the same numbers. If the simulation could differ
//    between machines, the shooter also sends the result (where the balls stopped) as a second
//    message and everyone takes that.
//  - A player who reloads the page during a round gets every `send` message of the round again,
//    in order, right after join(): register the handlers first, then the game rebuilds itself.
//    While that happens `room.round` is set and the messages arrive within the same frame.
//
// Notes for races:
//  - Each machine simulates its own rider and shares position, speed, lean, lap. Draw the others
//    a little in the past (about 100 ms behind room.now()) and glide between the two newest states.
//  - Start: count down to round.at on room.now(). Finish: each rider sends its own time with
//    `send`; the host calls finish() with the order.
//
// Notes for lobbies:
//  - Do not rebuild the lobby's buttons on every message from others. A button that is taken away and made
//    again while a finger is on it loses that press, so a tap seems to do nothing. Change the texts of the
//    buttons that are there, or wait with rebuilding while `ctx.input.pointer.down`.
//  - A player who closes the page keeps the seat for 30 seconds (`online` turns false at once): the room
//    cannot tell a closed page from a reload. Until then a newcomer may be told the room is full. A player
//    who chooses "leave" in the game (`room.leave()`) frees the seat at once, so offer that button.
