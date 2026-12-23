// Check game for playing together (engine/api/net.ts) and for running sounds (ctx.audio.loop).
// Open it in two pages: the first opens a room, the second joins with ?room=CODE. Both say "ready",
// the host starts, the players of seats 0 and 1 send three moves each, everyone shares a number
// twenty times a second, the host finishes after two seconds. Every step is written to the console
// as "[check] …" so that a test can read along.

import { defineGame } from '../../engine/api/core';
import { net, type Room } from '../../engine/api/net';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
const names = (room: Room): string => room.peers.map((p) => `${p.seat}:${p.name}${p.host ? '*' : ''}${p.ready ? '+' : ''}${p.here ? '' : '?'}`).join(' ');

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { sounds: { hum: 'sfx/hum.wav' } },
  // L leaves the room by choice, to check what the others are told (the host handing over).
  actions: { leave: { kind: 'button', label: 'Leave', keys: ['KeyL'] } },
  start: 'lobby',
  scenes: {
    lobby: {
      controls: 'none',
      async enter(ctx) {
        const n = net(ctx);
        const line = ctx.ui.text({ anchor: 'center', text: 'connecting', size: 28, color: '#ffffff', align: 'center' });
        let room: Room;
        try { room = n.room ?? (n.invited ? await n.join(n.invited) : await n.create({ max: 4 })); }
        catch (e) { say('failed', { reason: (e as { reason?: string }).reason }); line.set('failed'); return; }
        say('room', { code: room.code, link: room.link, seat: room.me.seat, phase: room.phase, round: !!room.round });
        const draw = (): void => line.set(`${room.code}   ${names(room)}`);
        draw();
        room.onPeers(() => {
          draw();
          say('peers', { list: names(room) });
          if (room.me.host && room.phase === 'lobby' && room.peers.length >= 2 && room.peers.every((p) => p.ready && p.here)) room.start({ track: 'oval' });
        });
        room.onGone((p, why) => say('gone', { seat: p.seat, why }));
        room.onHost((p) => say('host', { seat: p.seat, me: p.me }));
        room.onLine((s) => say('line', { state: s }));
        room.onStart((r) => { say('start', { seed: r.seed, in: Math.round(r.at - room.now()), data: r.data, players: r.players.length }); ctx.goto('play'); });
        // Someone who reloaded in the middle of a round goes straight back into it.
        if (room.round) { ctx.goto('play'); return; }
        room.ready(true);
      },
      update(ctx) { if (ctx.input.pressed('leave')) net(ctx).room?.leave(); },
    },
    play: {
      controls: 'none',
      enter(ctx) {
        const room = net(ctx).room!;
        const line = ctx.ui.text({ anchor: 'center', text: 'playing', size: 28, color: '#ffffff', align: 'center' });
        const moves: string[] = [];
        const seen: Record<number, number> = {};
        let shares = 0;
        room.on('move', (d, from) => { moves.push(`${from.seat}/${(d as { i: number }).i}`); say('move', { order: moves.join(' ') }); line.set(moves.join(' ')); });
        room.onShare((s, from, at) => { shares++; seen[from.seat] = (s as { v: number }).v; if (shares % 20 === 0) say('share', { seen, age: Math.round(room.now() - at) }); });
        room.onGone((p, why) => say('gone', { seat: p.seat, why }));
        room.onHost((p) => say('host', { seat: p.seat, me: p.me }));
        room.onLine((s) => say('line', { state: s }));
        room.onFinish((d) => { say('finish', { data: d, shares, ping: room.ping }); hum.stop(); ctx.goto('lobby'); });
        // A sound that runs through the round and rises while it runs.
        const hum = ctx.audio.loop('hum', { volume: 0.4, rate: 0.8 });
        let v = 0;
        ctx.time.every(0.05, () => { room.share({ v: ++v }); hum.rate = 0.8 + Math.min(1, v / 40); if (v === 20) say('hum', { playing: hum.playing, rate: hum.rate }); });
        if (room.me.seat < 2) for (let i = 0; i < 3; i++) ctx.time.after(0.3 + i * 0.2 + room.me.seat * 0.05, () => room.send('move', { i }));
        if (room.me.host) ctx.time.after(2, () => room.finish({ order: room.peers.map((p) => p.seat) }));
      },
      update(ctx) { if (ctx.input.pressed('leave')) net(ctx).room?.leave(); },
    },
  },
});
