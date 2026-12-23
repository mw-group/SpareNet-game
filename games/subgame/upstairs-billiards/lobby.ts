// Upstairs Billiards, the way to a friend: open a table and tell its number, or type in the number of a friend's table.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import * as E from './effects';
import { L, Panel, Screen } from './kit';
import { CREAM, GOLD, PALE, RED } from './look';
import { rules, type Choice } from './menu';
import { hear } from './sounds';

/** What a table number is made of. */
const KEYS = ['ABCDEFGHJK', 'MNPQRSTUVW', 'XYZ2345678', '9'];
const LENGTH = 5;

export function lobbyScene(): SceneDef {
  /** The table has to be drawn again; that waits while a finger is down, or its tap would be lost. */
  let due: (() => void) | null = null;
  return {
    update(ctx: Ctx): void { if (due && !ctx.input.pointer.down) due(); },
    enter(ctx: Ctx, data?: unknown): void {
      const s = new Screen(ctx), n = net(ctx);
      let p: Panel | null = null, free = true;
      due = null;
      ctx.audio.music('title', { volume: 0.42, fade: 1 });
      s.pic('bg-title', 0, 0, 0);
      s.fx.emitter(E.motes, { x: 0, y: 0, rate: 4 });
      const plate = (w: number, h: number, title: string): Panel => { due = null; p?.close(); return (p = new Panel(s, w, h, title)); };
      const home = (): void => { ctx.save.set('table', ''); n.room?.leave(); ctx.goto('title', 'home'); };

      const door = (bad = ''): void => {
        const q = plate(620, 500, s.say('online'));
        if (bad) q.text(0, 116, s.say(bad), 24, RED);
        q.button(0, 46, 380, 84, s.say('create'), 'red', 'create', () => void enter(null));
        q.button(0, -54, 380, 84, s.say('join'), 'gold', 'join', type);
        q.button(0, -158, 240, 70, s.say('back'), 'green', 'back', home);
      };
      const type = (): void => {
        const q = plate(900, 620, s.say('code')), show: Actor = q.sign(0, 148, '', 54, CREAM);
        let code = '';
        const draw = (): void => show.setText(code.padEnd(LENGTH, '·').split('').join(' '));
        draw();
        KEYS.forEach((row, j) => row.split('').forEach((c, i) => q.button(-360 + i * 80, 66 - j * 72, 72, 64, c, 'green', 'key-' + c, () => { if (code.length < LENGTH) { code += c; draw(); if (code.length === LENGTH) void enter(code); } })));
        q.button(-160, -150, 230, 64, '←', 'gold', 'rub', () => { code = code.slice(0, -1); draw(); });
        q.button(160, -150, 230, 64, s.say('back'), 'green', 'back', () => door());
        q.text(0, -228, s.say('share'), 18, PALE, 760);
      };
      const enter = async (code: string | null): Promise<void> => {
        if (!free) return;
        free = false;
        const q = plate(560, 260, '');
        q.text(0, 0, s.say('connecting'), 28, CREAM);
        try {
          const room = n.room ?? (code === null ? await n.create({ name: s.say('p1'), max: 2 }) : await n.join(code, { name: s.say('p2') }));
          if (room.round) { ctx.goto('play'); return; }
          table(room);
        } catch (e) { ctx.save.set('table', ''); door((e as NetError).reason ?? 'offline'); }
        free = true;
      };

      /** Both at the table: the one who opened it chooses the game. */
      const table = (room: Room): void => {
        const now = ctx.save.get<Choice>('choice', { game: 'eight', race: 2 });
        let there = room.peers.length;
        const draw = (): void => {
          const q = plate(820, 620, s.say('code') + '  ' + room.code), host = room.me.host;
          room.peers.forEach((v) => { const x = v.seat ? 210 : -210; q.pic(v.seat ? 'face-guest' : 'face-you', x, 142, 0.86); q.sign(x, 68, v.me ? s.say('you') : s.say('guest'), 26, v.here ? CREAM : PALE); });
          if (room.peers.length < 2) { q.text(room.me.seat ? -210 : 210, 132, s.say('waiting'), 22, GOLD, 300); q.text(0, -180, s.say('share'), 19, PALE, 640); }
          if (host) rules(s, q, 0, 12, now); else q.text(0, -60, s.say('hostPicks'), 24, PALE);
          q.button(-140, -244, 230, 70, s.say('back'), 'green', 'back', home);
          if (host && room.peers.length > 1) q.button(140, -244, 230, 70, s.say('start'), 'red', 'start', () => { ctx.save.set('choice', now); room.start(now); });
        };
        draw();
        room.onPeers(() => { if (room.peers.length > there) hear(ctx, 'join', { volume: 0.8 }); there = room.peers.length; due = draw; });
        room.onHost(() => { due = draw; });
        room.onStart(() => ctx.goto('play'));
        room.onLine((l) => { if (l === 'lost') door('offline'); });
      };

      void L;
      if (n.room) { if (n.room.round) ctx.goto('play'); else table(n.room); } else if (typeof data === 'string') void enter(data); else door();
    },
  };
}
