// Paper Duel, the way to a friend: one device in turns, a room of one's own, or the code of a friend's room.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { BLUE, GREEN, Group, INK, L, PLUM, RED, Stage } from './kit';
import { look } from './look';
import { deskTop, layCards, Panel, showDuelHelp, startMusic } from './pieces';
import type { Seat } from './duel';
import { hear } from './sounds';
import type { Kept } from './versus';

/** What a code is made of. */
const KEYS = ['ABCDEFG', 'HJKMNPQ', 'RSTUVWX', 'YZ23456', '789'];
const LENGTH = 5;

export function lobbyScene(): SceneDef {
  /** The room has to be drawn again; that waits while a finger is down, or its tap would be lost. */
  let due: (() => void) | null = null;
  return {
    controls: 'none',
    update(ctx: Ctx): void { if (due && !ctx.input.pointer.down) due(); },
    async enter(ctx: Ctx, data?: unknown): Promise<void> {
      const s = new Stage(ctx), n = net(ctx);
      startMusic(ctx);
      deskTop(s);
      due = null;
      await layCards(ctx);
      let p: Panel | null = null, extra: { kill: () => void }[] = [], free = true;
      const plate = (h: number, title: string): Panel => { due = null; for (const e of extra) e.kill(); extra = []; p?.close(); return (p = new Panel(s, h, title, 660)); };
      const home = (): void => { ctx.save.set('room', ''); n.room?.leave(); ctx.goto('title', 'home'); };
      /** The first time the rules for two are shown before the match. */
      const taught = (then: () => void): void => { if (ctx.save.get('duoSeen', false)) { then(); return; } due = null; p?.close(); p = null; showDuelHelp(s, () => { ctx.save.set('duoSeen', true); then(); }); };

      const door = (bad = ''): void => {
        const kept = ctx.save.get<Kept | null>('duo', null), h = kept ? 700 : 590, q = plate(h, s.say('duoTitle'));
        let y = h / 2 - 168;
        if (bad) q.text(y + 78, s.say(bad), 27, RED);
        const add = (key: string, color: string, tag: string, fn: () => void, high = 92): void => { q.button(0, y, 480, high, s.say(key), color, tag, fn); y -= high + 18; };
        if (kept) add('duoGoOn', RED, 'go-on', () => ctx.goto('versus', kept));
        add('duoOne', kept ? BLUE : RED, 'one', () => taught(() => ctx.goto('versus', { match: { seed: ctx.random.int(1, 2e9), first: ctx.random.int(0, 1) as Seat, wins: [0, 0] }, moves: [] } satisfies Kept)));
        add('create', GREEN, 'create', () => taught(() => void enter(null)));
        add('join', GREEN, 'join', () => taught(type));
        add('back', PLUM, 'back', home, 80);
      };
      const type = (): void => {
        const q = plate(900, s.say('code')), show: Actor = s.sign(0, 312, '- - - - -', 60, INK, L.panel + 1);
        q.parts.push(show);
        let code = '';
        const draw = (): void => show.setText(code.padEnd(LENGTH, '-').split('').join(' '));
        KEYS.forEach((row, j) => row.split('').forEach((c, i) => {
          const x = -252 + i * 84, y = 212 - j * 92, face = s.pic('coin', x, y, L.panel + 1, 1.5);
          q.parts.push(face, s.sign(x, y, c, 36, INK, L.panel + 2), ctx.world.spawn({ x: x, y: y, tags: ['button', 'key-' + c] }));
          s.spot(face, () => {
            if (code.length >= LENGTH) return;
            hear(ctx, 'tap', { volume: 0.7 });
            code += c; draw();
            void s.run(0.16, (k) => { if (face.alive) face.scaleX = face.scaleY = 1 - 0.1 * Math.sin(k * Math.PI); });
            if (code.length === LENGTH) void enter(code);
          });
        }));
        q.button(110, -156, 300, 78, '<', BLUE, 'rub', () => { code = code.slice(0, -1); draw(); });
        q.button(0, -330, 320, 84, s.say('back'), PLUM, 'back', () => door());
      };
      const enter = async (code: string | null): Promise<void> => {
        if (!free) return;
        free = false;
        plate(300, s.say('duoTitle')).text(-20, s.say('connecting'), 30);
        try {
          const room = n.room ?? (code === null ? await n.create({ name: '1', max: 2 }) : await n.join(code, { name: '2' }));
          ctx.save.set('room', room.code);
          if (room.round) { ctx.goto('versus'); return; }
          wait(room);
        } catch (e) { ctx.save.set('room', ''); door((e as NetError).reason ?? 'offline'); }
        free = true;
      };

      /** Both sit down; whoever opened the room starts. */
      const wait = (room: Room): void => {
        let there = room.peers.length;
        const draw = (): void => {
          const q = plate(820, s.say('code') + '  ' + room.code), both = room.peers.length > 1;
          for (const seat of [0, 1]) {
            const who = room.peers.filter((v) => v.seat === seat)[0], x = seat ? 160 : -160;
            const g = new Group(ctx, look(seat ? 'fox' : 'crane'), x, 190, L.panel + 1);
            g.scale = 1.7; g.refresh(); g.fade(who ? (who.here ? 1 : 0.5) : 0.18);
            extra.push(g);
            q.parts.push(s.text(x, 84, who ? s.say(who.me ? 'you' : 'friend') : '…', 32, INK, L.panel + 1));
          }
          q.text(6, s.say(both ? 'bothHere' : 'waiting'), 32);
          q.text(-88, both ? (room.me.host ? '' : s.say('hostStarts')) : s.say('share'), 26);
          if (both && room.me.host) q.button(0, -186, 440, 100, s.say('startDuo'), RED, 'start', () => room.start({ first: ctx.random.int(0, 1), wins: [0, 0] }));
          q.button(0, -308, 320, 84, s.say('back'), PLUM, 'back', home);
        };
        draw();
        room.onPeers(() => { if (room.peers.length > there) hear(ctx, 'turn', { volume: 0.8 }); there = room.peers.length; due = draw; });
        room.onHost(() => { due = draw; });
        room.onStart(() => ctx.goto('versus'));
        room.onLine((l) => { if (l === 'lost') door('offline'); });
      };

      if (n.room) { if (n.room.round) ctx.goto('versus'); else wait(n.room); } else if (typeof data === 'string') void enter(data); else door();
    },
  };
}
