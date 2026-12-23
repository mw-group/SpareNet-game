// The room where friends meet before a match over the network.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import type { Level } from './bot';
import { CAST } from './cast';
import type { Start } from './link';
import { COLORS, type PlaceId } from './look';
import { choiceOf, keepChoice, places, Yard } from './menu';
import { hear } from './sounds';
import { called, langOf, LIGHT, Page, rect } from './ui';
import { TEXT } from './words';

const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
let page: Page | null = null, yard: Yard | null = null, busy = false, typed = '', word = '', count = 0;
/** The match played last in this room: everybody keeps figure and side. */
let last: Start | null = null;
/** The room is drawn again a moment after news from the others, never while a finger is on a button: that press would be lost. */
let again: (() => void) | null = null, calm = 0;
/** What each seat has chosen: figure and team; and what the host has chosen. */
let picks: Record<number, { who: number; team: number }> = {}, rules: { place: PlaceId; level: Level; goal: number } = { place: 'bank', level: 0, goal: 7 };

const REASON = { 'no-room': 'noRoom', full: 'full', playing: 'playing', offline: 'offline' } as const;
async function enter(ctx: Ctx, code: string | null): Promise<void> {
  if (busy) return;
  busy = true; word = TEXT.connect[langOf(ctx)]; door(ctx);
  try {
    const n = net(ctx), room = code ? await n.join(code) : await n.create({ max: 4 });
    busy = false; word = ''; picks = {}; last = null; count = 0;
    inside(ctx, room);
  } catch (e) { busy = false; word = TEXT[REASON[(e as NetError).reason] ?? 'offline'][langOf(ctx)]; door(ctx); }
}

/** Before a room is found: open one, or type a code. */
function door(ctx: Ctx, keep?: { at: number; used: boolean }): void {
  const l = langOf(ctx); page?.clear();
  const p = (page = new Page(ctx));
  p.add(rect(ctx, 0, 0, 1500, 900, '#14244a', 60)).alpha = 0.62;
  p.text(-440, 232, TEXT.online[l], 30, { ...LIGHT, align: 'left' });
  p.button(400, 232, 120, 46, TEXT.back[l], () => ctx.goto('title'), 'small');
  const first = p.items.length;
  p.button(-270, 60, 290, 66, TEXT.create[l], () => void enter(ctx, null), 'primary');
  p.text(-270, 0, TEXT.fill[l], 16, { ...LIGHT, font: 'text', width: 330 });
  p.text(-270, -110, word, 20, { ...LIGHT, color: '#ffd28a', width: 380 });
  p.plate(170, -4, 520, 370);
  p.text(170, 152, TEXT.join[l], 24);
  for (let i = 0; i < 5; i++) { p.plate(170 + (i - 2) * 62, 100, 54, 56, 'rowMe', 2); p.text(170 + (i - 2) * 62, 100, typed[i] ?? '', 34, { font: 'num' }); }
  [...LETTERS, '<'].forEach((c, i) => p.button(-32 + (i % 8) * 58, 38 - Math.floor(i / 8) * 50, 52, 44, c, () => {
    const s = p.focus.state;
    typed = c === '<' ? typed.slice(0, -1) : (typed + c).slice(0, 5);
    if (typed.length === 5 && c !== '<') { const code = typed; typed = ''; void enter(ctx, code); } else door(ctx, s);
  }, 'pickNum'));
  p.focus.start(keep?.at ?? first, keep?.used);
}

/** Who plays where: two in a team at most, the computer in the free places, nobody twice. */
function table(room: Room): { seats: number[]; who: number[] } {
  const seats = [-1, -1, -1, -1], who = [-1, -1, -1, -1];
  for (const q of room.peers) {
    const pick = picks[q.seat] ?? { who: q.seat, team: q.seat % 2 }, t = pick.team * 2, at = [t, t + 1, 2 - t, 3 - t].find((i) => seats[i] < 0)!;
    seats[at] = q.seat; who[at] = pick.who;
  }
  const free = CAST.map((_, i) => i).filter((i) => !who.includes(i));
  who.forEach((v, i) => { if (seats[i] < 0) who[i] = free.shift()!; else if (who.indexOf(v) < i) who[i] = free.shift()!; });
  return { seats, who };
}

function inside(ctx: Ctx, room: Room): void {
  const l = langOf(ctx), c = choiceOf(ctx);
  const kept = last ? last.seats.indexOf(room.me.seat) : -1;
  const mine = (): { who: number; team: number } => (picks[room.me.seat] ??= kept >= 0 ? { who: last!.who[kept], team: kept >> 1 } : { who: c.who[0], team: room.me.seat % 2 });
  const tellAll = (): void => { room.send('pick', mine()); if (room.me.host) room.send('rules', rules); };
  if (room.me.host && !count) rules = { place: c.place, level: c.level, goal: c.goal };
  const redraw = (): void => draw(page?.focus.state);
  const draw = (keep?: { at: number; used: boolean }): void => {
    page?.clear(); again = null;
    const p = (page = new Page(ctx)), s = p.focus, host = room.me.host, me = mine(), { seats, who } = table(room);
    const rule = (more: Partial<typeof rules>): void => { rules = { ...rules, ...more }; keepChoice(ctx, more); room.send('rules', rules); draw(s.state); };
    p.add(rect(ctx, -488, 0, 900, 700, '#14244a', 60)).alpha = 0.82;
    p.text(-462, 240, TEXT.room[l], 19, { ...LIGHT, align: 'left' });
    p.text(-240, 232, room.code, 46, { ...LIGHT, color: COLORS.gold, spacing: 8, font: 'num' });
    p.text(-262, 188, TEXT.share[l], 15, { ...LIGHT, font: 'text', width: 420 });
    places(ctx, p, -262, 108, 130, rules.place, host ? (place) => rule({ place }) : null);
    if (host) {
      p.text(-462, 24, TEXT.rivals[l], 18, { ...LIGHT, align: 'left' }); p.keys(-205, 24, 94, [[0, TEXT.easy[l]], [1, TEXT.middle[l]], [2, TEXT.hard[l]]], rules.level, (level) => rule({ level: level as Level }), 40);
      p.text(-462, -30, TEXT.goal[l], 18, { ...LIGHT, align: 'left' }); p.keys(-205, -30, 94, [[7, '7'], [11, '11'], [15, '15']], rules.goal, (goal) => rule({ goal }), 40, true);
    } else p.text(-262, 10, TEXT.hostPicks[l], 18, { ...LIGHT, font: 'text' });
    p.button(404, 238, 116, 44, TEXT.leave[l], () => { room.leave(); ctx.goto('title'); }, 'small');
    // Everybody stands on the sand, coral on the left, blue on the right.
    [0, 1, 2, 3].forEach((i) => {
      const peer = room.peers.find((q) => q.seat === seats[i]), x = [50, 160, 296, 406][i];
      yard!.set(i, who[i], i > 1 ? 1 : 0);
      p.plate(x, 164, 106, 54, i > 1 ? 'blue' : 'coral');
      p.text(x, 174, peer ? (peer.me ? TEXT.you[l] : called(peer.name, l) || CAST[who[i]].name[l]).slice(0, 10) : TEXT.computer[l], 17, { ...LIGHT, width: 104, color: peer?.me ? COLORS.gold : COLORS.cream });
      if (peer) p.text(x, 152, peer.here ? TEXT[peer.ready ? 'ready' : 'notReady'][l] : '…', 15, { ...LIGHT, font: 'text' });
    });
    const set = (more: Partial<{ who: number; team: number }>): void => { picks[room.me.seat] = { ...mine(), ...more }; keepChoice(ctx, { who: [picks[room.me.seat].who, ...[0, 1, 2, 3, 4, 5].filter((q) => q !== picks[room.me.seat].who).slice(0, 3)] }); room.send('pick', picks[room.me.seat]); draw(s.state); };
    const taken = room.peers.filter((q) => !q.me && picks[q.seat]).map((q) => picks[q.seat].who), go = (by: number): void => { let q = me.who; do q = (q + by + 6) % 6; while (taken.includes(q)); set({ who: q }); };
    p.plate(-262, -92, 300, 50, me.team ? 'blue' : 'coral'); p.text(-262, -92, CAST[me.who].name[l], 26, LIGHT);
    p.button(-390, -92, 42, 46, '<', () => go(-1), 'dot'); p.button(-134, -92, 42, 46, '>', () => go(1), 'dot');
    p.button(-262, -150, 240, 46, TEXT.swap[l], () => set({ team: 1 - me.team }), 'small');
    const at = p.items.length, others = room.peers.filter((q) => !q.me), all = others.length > 0 && others.every((q) => q.ready && q.here);
    if (host) {
      if (others.length) p.button(-262, -218, all ? 280 : 340, 62, all ? TEXT.start[l] : TEXT.notAll[l], () => { if (all) room.start({ ...rules, ...table(room) } satisfies Start); }, all ? 'primary' : undefined);
      else p.text(-262, -218, TEXT.waiting[l], 20, { ...LIGHT, color: '#ffd28a' });
    } else p.button(-262, -218, 280, 62, TEXT[room.me.ready ? 'unready' : 'ready'][l], () => { room.ready(!room.me.ready); }, room.me.ready ? undefined : 'primary');
    p.focus.start(keep?.at ?? Math.min(at, p.items.length - 1), keep?.used);
  };
  room.on('pick', (d, from) => {
    if (from.me) return;
    picks[from.seat] = d as { who: number; team: number };
    // Nobody plays the same figure twice: the one who came later takes the next free one.
    if (picks[from.seat].who === mine().who && from.seat < room.me.seat) { const taken = room.peers.filter((q) => !q.me).map((q) => picks[q.seat]?.who); picks[room.me.seat] = { ...mine(), who: CAST.findIndex((_, i) => !taken.includes(i)) }; room.send('pick', mine()); }
    again = redraw;
  });
  room.on('rules', (d, from) => { if (from.me) return; rules = d as typeof rules; again = redraw; });
  room.onPeers(() => { if (room.peers.length !== count) { if (count && room.peers.length > count) hear(ctx, 'join', { volume: 0.5 }); count = room.peers.length; tellAll(); } again = redraw; });
  room.onHost(() => { again = redraw; });
  room.onLine((s) => { if (s === 'lost') { again = null; word = TEXT.offline[l]; door(ctx); } });
  room.onStart((r) => { last = r.data as Start; ctx.goto('play'); });
  if (room.round) {
    last = room.round.data as Start;
    // Back from the sheet before the host has closed the round: wait for that. After a reload: into the match.
    if (ended !== room.round.seed) { ctx.goto('play'); return; }
    if (room.me.host) room.finish();
  }
  room.ready(room.me.host);
  count = room.peers.length; tellAll(); draw();
}
let ended = -1;
/** The round with this seed has been played to its end here. */
export function closed(seed: number): void { ended = seed; }

export const lobby: SceneDef = {
  controls: 'none',
  enter(ctx) {
    ctx.audio.music('beach', { volume: 0.5 });
    yard = new Yard(ctx, 'bank', [-1.95, -0.75, 0.75, 1.95].map((x) => ({ x, z: 0 })), { x: -2.55, y: 0.75, far: 13.4 });
    const n = net(ctx);
    if (n.room) inside(ctx, n.room); else if (n.invited) void enter(ctx, n.invited); else { word = ''; typed = ''; door(ctx); }
  },
  update(ctx, dt) {
    page?.focus.update();
    calm = ctx.input.pointer.down ? 0 : calm + 1;
    if (again && calm > 2) again();
    yard?.update(dt);
  },
  leave() { page = null; yard = null; again = null; },
};
