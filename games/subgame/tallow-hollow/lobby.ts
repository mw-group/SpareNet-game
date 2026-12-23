// The Last Night of Tallow Hollow, the way to a friend: a room of one's own or the code of a friend's room, and the
// room itself, in which the host chooses how dark the night is and where it begins.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { Panel, Screen } from './kit';
import { CREAM, GOLD, PALE, RED } from './look';
import { LATER } from './models';
import { AREAS } from './maps';
import type { Night } from './pair';
import type { Level } from './rules';

/** What a code is made of. */
const KEYS = ['ABCDEFGH', 'JKMNPQRS', 'TUVWXYZ2', '3456789'];
const LENGTH = 5;

export function lobbyScene(): SceneDef {
  /** The room has to be drawn again; that waits while a finger is down, or its tap would be lost. */
  let due: (() => void) | null = null;
  return {
    controls: 'none',
    update(ctx: Ctx): void { if (due && !ctx.input.pointer.down) { const fn = due; due = null; fn(); } },
    enter(ctx: Ctx, data?: unknown): void {
      const s = new Screen(ctx), n = net(ctx);
      ctx.audio.music('title', { volume: 0.4, fade: 1 });
      s.pic('bg-title', 0, 0, 0);
      s.menus = true;
      due = null;
      let p: Panel | null = null, free = true;
      const plate = (w: number, h: number, title: string): Panel => { due = null; p?.close(); return (p = new Panel(s, w, h, title)); };
      const home = (): void => { ctx.save.set('room', ''); n.room?.leave(); ctx.goto('title', 'home'); };

      const door = (bad = ''): void => {
        const q = plate(760, 540, s.say('two'));
        q.text(0, 112, s.say(bad || 'twoText'), 24, bad ? RED : PALE, 620);
        q.button(0, 18, 400, 88, s.say('create'), 'red', 'create', () => void enter(null));
        q.button(0, -84, 400, 88, s.say('join'), 'gold', 'join', type);
        q.button(0, -186, 280, 74, s.say('back'), 'blue', 'back', home);
      };
      const type = (): void => {
        const q = plate(860, 640, s.say('code'));
        let code = '';
        const show: Actor = q.sign(0, 178, '- - - - -', 48, CREAM), draw = (): void => show.setText(code.padEnd(LENGTH, '-').split('').join(' '));
        KEYS.forEach((row, j) => row.split('').forEach((c, i) => q.button(-315 + i * 90, 100 - j * 78, 80, 70, c, 'blue', 'key-' + c, () => {
          if (code.length >= LENGTH) return;
          code += c; draw();
          if (code.length === LENGTH) void enter(code);
        })));
        q.button(315, -134, 80, 70, '<', 'gold', 'rub', () => { code = code.slice(0, -1); draw(); });
        q.button(0, -238, 260, 70, s.say('back'), 'blue', 'back', () => door());
      };
      const enter = async (code: string | null): Promise<void> => {
        if (!free) return;
        free = false;
        plate(620, 220, '').text(0, 0, s.say('connecting'), 28, CREAM);
        try {
          await ctx.load(LATER);
          const room = n.room ?? (code === null ? await n.create({ name: '1', max: 2 }) : await n.join(code, { name: '2' }));
          ctx.save.set('room', room.code);
          if (room.round) { ctx.goto('pair'); return; }
          wait(room);
        } catch (e) { ctx.save.set('room', ''); door('net-' + ((e as NetError).reason ?? 'offline')); }
        free = true;
      };

      /** Both sit down; the host begins the night. */
      const wait = (room: Room): void => {
        let there = room.peers.length, from = Math.min(AREAS.length - 1, ctx.save.get('pairArea', 0)), begun = false;
        const go = (level: number) => (): void => { if (begun) return; begun = true; room.start({ area: AREAS[from].id, level: level as Level, tally: { time: 0, kills: 0, deaths: 0 } } satisfies Night); };
        const draw = (): void => {
          const both = room.peers.length > 1, host = room.me.host, q = plate(860, 580, s.say('code') + '  ' + room.code);
          [0, 1].forEach((i) => {
            const who = room.peers[i], x = i ? 190 : -190;
            q.sign(x, 118, who ? s.say(who.me ? 'you' : 'friend') : '…', 34, who ? (who.here ? CREAM : PALE) : PALE);
          });
          q.text(0, 118, '+', 34, GOLD);
          q.text(0, 60, s.say(both ? (host ? 'chooseNight' : 'hostStarts') : 'share'), 25, both ? CREAM : GOLD, 700);
          if (both && host) {
            (['easy', 'normal', 'hard'] as const).forEach((name, i) => q.button(-252 + i * 252, -30, 236, 88, s.say(name), i === 1 ? 'red' : i ? 'gold' : 'blue', name, go(i)));
            const reached = Math.min(AREAS.length - 1, ctx.save.get('pairArea', 0));
            if (reached > 0) q.button(0, -128, 520, 72, s.say('startAt', s.say(AREAS[from].id)), 'blue', 'area', () => { from = (from + 1) % (reached + 1); due = draw; });
          }
          q.button(0, -218, 260, 72, s.say('back'), 'blue', 'back', home);
        };
        draw();
        room.onPeers(() => { if (room.peers.length > there) ctx.audio.play('find', { volume: 0.4 }); there = room.peers.length; due = draw; });
        room.onHost(() => { due = draw; });
        room.onStart(() => ctx.goto('pair'));
        room.onLine((l) => { if (l === 'lost') door('net-offline'); });
      };

      if (n.room) { if (n.room.round) ctx.goto('pair'); else wait(n.room); } else if (typeof data === 'string') void enter(data); else door();
    },
  };
}
