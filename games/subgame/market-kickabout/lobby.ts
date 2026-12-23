// Market Kickabout, the way to friends: open a yard and tell its code, or type in a friend's code.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { Attract } from './attract';
import { Panel, Screen } from './kit';
import type { Setup } from './link';
import { DUST, INK, LATER, RED } from './look';
import { choiceOf, make, stalls, strength, type Choice } from './menu';
import type { Team } from './rules';
import { hear } from './sounds';

/** What a code is made of. */
const KEYS = ['ABCDEFGHJK', 'MNPQRSTUVW', 'XYZ2345678', '9'];
const LENGTH = 5;
/** What the host has chosen: the stalls, the strength of the computer, the side of every seat. */
interface Plan extends Choice { sides: number[] }

export function lobbyScene(): SceneDef {
  let attract: Attract | null = null;
  /** The yard has to be drawn again; that waits while a finger is down, or its tap would be lost. */
  let due: (() => void) | null = null;
  return {
    enter(ctx: Ctx, data?: unknown): void {
      const s = new Screen(ctx), n = net(ctx);
      attract = new Attract(s);
      due = null;
      let p: Panel | null = null, free = true;
      ctx.audio.music('title', { volume: 0.4, fade: 1 });
      const plate = (w: number, h: number, title: string, back: () => void): Panel => { due = null; p?.close(); return (p = new Panel(s, w, h, title, back)); };
      const home = (): void => { ctx.save.set('yard', ''); n.room?.leave(); ctx.goto('title', 'home'); };

      const door = (bad = ''): void => {
        const q = plate(640, 520, s.say('online'), home);
        if (bad) q.text(0, 116, s.say(bad), 22, RED, 540);
        q.button(0, 50, 380, 84, s.say('create'), 'red', 'create', () => void enter(null));
        q.button(0, -48, 380, 84, s.say('join'), 'blue', 'join', type);
        q.button(0, -156, 240, 72, s.say('back'), 'wood', 'back', home);
      };
      const type = (): void => {
        const q = plate(940, 640, s.say('code'), () => door()), show: Actor = q.sign(0, 160, '', 50, INK);
        let code = '';
        const draw = (): void => show.setText(code.padEnd(LENGTH, '-').split('').join(' '));
        draw();
        KEYS.forEach((row, j) => row.split('').forEach((c, i) => q.button(-360 + i * 80, 84 - j * 72, 72, 64, c, 'wood', 'key-' + c, () => { if (code.length < LENGTH) { code += c; draw(); if (code.length === LENGTH) void enter(code); } })));
        q.button(-160, -224, 230, 70, s.say('back'), 'wood', 'back', () => door());
        q.button(160, -224, 230, 70, '<', 'blue', 'rub', () => { code = code.slice(0, -1); draw(); });
      };
      const enter = async (code: string | null): Promise<void> => {
        if (!free) return;
        free = false;
        plate(600, 260, '', home).text(0, 0, s.say('connecting'), 26, INK);
        try {
          await ctx.load(LATER);
          const room = n.room ?? (code === null ? await n.create({ name: s.say('player', 1), max: 4 }) : await n.join(code, { name: '' }));
          ctx.save.set('yard', room.code);
          if (room.round) { ctx.goto('play'); return; }
          yard(room);
        } catch (e) { ctx.save.set('yard', ''); door((e as NetError).reason ?? 'offline'); }
        free = true;
      };

      /** Everyone at the yard: the one who opened it chooses. */
      const yard = (room: Room): void => {
        let plan: Plan = { ...choiceOf(s), sides: [0, 1, 0, 1] }, there = room.peers.length;
        const tell = (): void => { if (room.me.host) room.send('plan', plan); };
        const side = (seat: number): number => plan.sides[seat] ?? seat % 2;
        const draw = (): void => {
          const host = room.me.host, q = plate(1120, 690, s.say('code') + '  ' + room.code, home);
          const set = (key: 'mine' | 'theirs') => (v: Plan['mine']): void => { if (!host) return; const o = key === 'mine' ? 'theirs' : 'mine'; if (plan[o] === v) plan[o] = plan[key]; plan[key] = v; tell(); draw(); };
          stalls(s, q, -250, 116, 'left', 'mine-', () => plan.mine, set('mine'));
          stalls(s, q, 250, 116, 'right', 'theirs-', () => plan.theirs, set('theirs'));
          for (const t of [0, 1]) {
            const x = t ? 250 : -250, here = room.peers.filter((v) => side(v.seat) === t);
            here.forEach((v, i) => {
              const name = s.say('player', v.seat + 1) + (v.me ? ' (' + s.say('you') + ')' : '');
              const swap = (): void => { if (host) { plan.sides[v.seat] = 1 - t; tell(); draw(); } };
              q.button(here.length > 2 ? x - 116 + (i % 2) * 232 : x, 0 - (here.length > 2 ? Math.floor(i / 2) : i) * 58, here.length > 2 ? 224 : 300, 52, name, v.me ? 'red' : 'blue', 'peer' + v.seat, swap);
              if (!v.here) q.parts[q.parts.length - 1].alpha = 0.5;
            });
            if (!here.length) q.text(x, 0, s.say('computer'), 22, DUST);
          }
          if (host) strength(s, q, 0, -166, () => plan.skill, (v) => { plan.skill = v; tell(); draw(); });
          else q.text(0, -160, s.say('hostPicks', s.say('player', room.host.seat + 1)), 22, INK, 760);
          q.text(0, -222, room.peers.length < 2 ? s.say('share') : host ? s.say('tapSwap') : '', 17, DUST, 860);
          q.button(-150, -276, 220, 66, s.say('back'), 'wood', 'back', home);
          if (host) q.button(150, -276, 240, 72, s.say('start'), 'red', 'start', () => {
            ctx.save.set('choice', { mine: plan.mine, theirs: plan.theirs, skill: plan.skill } satisfies Choice);
            const people = room.peers.map((v) => side(v.seat) as Team), strong = Math.max(1, plan.skill);
            const alone = [0, 1].map((t) => !people.includes(t as Team));
            room.start({ ...make('net', plan.mine, plan.theirs, plan.skill, ctx.random.int(1, 2e9)), people: people, skill: [alone[0] ? plan.skill : strong, alone[1] ? plan.skill : strong] } satisfies Setup);
          });
        };
        room.on('plan', (d, from) => { if (from.host && !from.me) { plan = d as Plan; due = draw; } });
        draw(); tell();
        room.onPeers(() => { if (room.peers.length > there) hear(ctx, 'join', { volume: 0.8 }); there = room.peers.length; tell(); due = draw; });
        room.onHost(() => { tell(); due = draw; });
        room.onStart(() => ctx.goto('play'));
        room.onLine((l) => { if (l === 'lost') door('offline'); });
      };

      if (n.room) { if (n.room.round) ctx.goto('play'); else yard(n.room); } else if (typeof data === 'string') void enter(data); else door();
    },
    update(ctx: Ctx, dt: number): void { attract?.update(dt); if (due && !ctx.input.pointer.down) due(); },
  };
}
