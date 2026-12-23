// The room where friends meet before a race over the network.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { CAST, type RiderId } from './cast';
import type { Start } from './link';
import { COLORS } from './look';
import { cards, choiceOf, rider, Yard } from './menu';
import type { Level } from './rival';
import { hear } from './sounds';
import { track, type TrackId } from './tracks';
import { called, langOf, LIGHT, Page, rect } from './ui';
import { fetchLand } from './view';
import { TEXT } from './words';

const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
let page: Page | null = null, yard: Yard | null = null, busy = false, typed = '', word = '', count = 0;
/** The race ridden last in this room: who was given a rider there keeps it. */
let last: Start | null = null;
/** The room is drawn again a moment after news from the others, never while a finger is on a button: that press would be lost. */
let again: (() => void) | null = null, calm = 0;
/** What each seat has chosen, and the road and the strength the host has chosen. */
let picks: Record<number, { rider: RiderId; aid: boolean }> = {}, road: { track: TrackId; level: Level } = { track: 'cape', level: 0 };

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
  p.add(rect(ctx, 0, 0, 1500, 900, '#1d5563', 60)).alpha = 0.72;
  p.text(-440, 232, TEXT.online[l], 30, { ...LIGHT, align: 'left' });
  p.button(408, 232, 110, 42, TEXT.back[l], () => ctx.goto('title'), 'small');
  const first = p.items.length;
  p.button(-270, 60, 280, 64, TEXT.create[l], () => void enter(ctx, null), 'primary');
  p.text(-270, -4, TEXT.fill[l], 13, { ...LIGHT, font: 'text', width: 330 });
  p.text(-270, -120, word, 18, { ...LIGHT, color: '#ffd28a', width: 380 });
  p.plate(170, 4, 500, 340);
  p.text(170, 144, TEXT.join[l], 22);
  for (let i = 0; i < 5; i++) { p.plate(170 + (i - 2) * 58, 96, 50, 52, 'rowMe', 2); p.text(170 + (i - 2) * 58, 96, typed[i] ?? '', 30); }
  [...LETTERS, '<'].forEach((c, i) => p.button(-52 + (i % 8) * 56 + 26, 38 - Math.floor(i / 8) * 46, 50, 40, c, () => {
    const s = p.focus.state;
    typed = c === '<' ? typed.slice(0, -1) : (typed + c).slice(0, 5);
    if (typed.length === 5 && c !== '<') { const code = typed; typed = ''; void enter(ctx, code); } else door(ctx, s);
  }, 'pick'));
  p.focus.start(keep?.at ?? first, keep?.used);
}

function inside(ctx: Ctx, room: Room): void {
  const l = langOf(ctx), c = choiceOf(ctx), aid = ctx.save.get<boolean>('wind.aid', true);
  const rode = last?.riders.find((q) => q.seat === room.me.seat);
  const mine = (): { rider: RiderId; aid: boolean } => picks[room.me.seat] ?? { rider: rode?.rider ?? c.riders[0], aid: rode?.aid ?? aid };
  const taken = (): RiderId[] => room.peers.filter((q) => !q.me && picks[q.seat]).map((q) => picks[q.seat].rider);
  const tellAll = (): void => { room.send('pick', mine()); if (room.me.host) room.send('road', road); };
  if (room.me.host && !count) road = { track: c.track, level: c.level };
  const redraw = (): void => draw(page?.focus.state);
  const draw = (keep?: { at: number; used: boolean }): void => {
    page?.clear(); again = null;
    const p = (page = new Page(ctx)), s = p.focus, host = room.me.host;
    void fetchLand(ctx, road.track);
    p.add(rect(ctx, -262, 0, 440, 700, '#1d5563', 60)).alpha = 0.88;
    p.text(-460, 238, `${TEXT.room[l]}`, 18, { ...LIGHT, align: 'left' });
    p.text(-262, 232, room.code, 44, { ...LIGHT, color: COLORS.gold, spacing: 8 });
    p.text(-262, 194, TEXT.share[l], 12, { ...LIGHT, font: 'text', width: 410 });
    cards(ctx, p, -396, 126, 130, road.track, host ? (t) => { road = { ...road, track: t }; ctx.save.set('wind.choice', { ...choiceOf(ctx), track: t }); room.send('road', road); draw(s.state); } : null);
    if (host) { p.text(-460, -64, TEXT.rivals[l], 15, { ...LIGHT, align: 'left' }); p.keys(-206, -64, 88, [[0, TEXT.easy[l]], [1, TEXT.middle[l]], [2, TEXT.hard[l]]], road.level, (level) => { road = { ...road, level: level as Level }; room.send('road', road); draw(s.state); }); } else p.text(-262, -64, TEXT.hostPicks[l], 15, { ...LIGHT, font: 'text' });
    p.button(408, 238, 110, 40, TEXT.leave[l], () => { room.leave(); ctx.goto('title'); }, 'small');
    // Everybody stands in the yard under their name.
    for (let n = 0; n < 4; n++) {
      const peer = room.peers.find((q) => q.seat === n), pick = peer?.me ? mine() : picks[n];
      yard!.set(n, peer ? pick?.rider ?? 'nagi' : null);
      const at = { x: [56, 176, 296, 416][n], y: 168 };
      p.plate(at.x, at.y, 114, 46, 'glass');
      p.text(at.x, at.y + 9, peer ? (peer.me ? TEXT.you[l] : called(peer.name, l) || CAST[0].name[l]).slice(0, 10) : '–', 15, { ...LIGHT, width: 110, color: peer?.me ? COLORS.gold : COLORS.cream });
      if (peer) p.text(at.x, at.y - 11, peer.here ? TEXT[peer.ready ? 'ready' : 'notReady'][l] : '…', 12, { ...LIGHT, font: 'text', color: peer.ready ? '#a8ecb4' : '#ffd28a' });
    }
    rider(ctx, p, 236, -72, 330, mine().rider, (id) => { picks[room.me.seat] = { ...mine(), rider: id }; ctx.save.set('wind.choice', { ...choiceOf(ctx), riders: [id, choiceOf(ctx).riders[1]] }); room.send('pick', mine()); draw(s.state); }, taken());
    p.text(-460, -106, TEXT.aid[l], 15, { ...LIGHT, align: 'left' });
    p.keys(-250, -106, 88, [[true, TEXT.on[l]], [false, TEXT.off[l]]], mine().aid, (on) => { ctx.save.set('wind.aid', on); picks[room.me.seat] = { ...mine(), aid: on }; room.send('pick', mine()); draw(s.state); });
    const at = p.items.length, others = room.peers.filter((q) => !q.me), all = others.length > 0 && others.every((q) => q.ready && q.here);
    if (host) {
      if (others.length) p.button(236, -212, 260, 60, all ? TEXT.start[l] : TEXT.notAll[l], () => { if (all) room.start(first(room)); }, all ? 'primary' : undefined);
      else p.text(236, -212, TEXT.waiting[l], 18, { ...LIGHT, color: '#ffd28a' });
    } else p.button(236, -212, 260, 60, TEXT[room.me.ready ? 'unready' : 'ready'][l], () => { room.ready(!room.me.ready); }, room.me.ready ? undefined : 'primary');
    p.focus.start(keep?.at ?? Math.min(at, p.items.length - 1), keep?.used);
  };
  room.on('pick', (d, from) => { if (from.me) return;
    const got = d as { rider: RiderId; aid: boolean }; picks[from.seat] = got;
    // Nobody rides the same bike twice: the one who came later takes the next free rider.
    if (got.rider === mine().rider && from.seat < room.me.seat) { picks[room.me.seat] = { ...mine(), rider: CAST.map((q) => q.id).find((id) => !taken().includes(id))! }; room.send('pick', mine()); }
    again = redraw;
  });
  room.on('road', (d, from) => { if (from.me) return; road = d as typeof road; again = redraw; });
  room.onPeers(() => { if (room.peers.length !== count) { if (count && room.peers.length > count) hear(ctx, 'join', { volume: 0.5 }); count = room.peers.length; tellAll(); } again = redraw; });
  room.onHost(() => { again = redraw; });
  room.onLine((s) => { if (s === 'lost') { again = null; word = TEXT.offline[l]; door(ctx); } });
  room.onStart((r) => { last = r.data as Start; track(last.track); ctx.goto('race'); });
  if (room.round) { last = room.round.data as Start; ctx.goto('race'); return; }
  room.ready(room.me.host);
  count = room.peers.length; tellAll(); draw();
}
/** What the host sends: everybody in the room, and computer riders up to four. */
function first(room: Room): Start {
  const people = room.peers.filter((p) => p.here).map((p) => ({ seat: p.seat, rider: picks[p.seat]?.rider ?? CAST[p.seat].id, aid: picks[p.seat]?.aid ?? true }));
  const free = CAST.map((c) => c.id).filter((id) => !people.some((p) => p.rider === id));
  const others = Array.from({ length: Math.max(0, 4 - people.length) }, (_, i) => ({ seat: -1, rider: free[(i * 3 + room.peers.length) % free.length], aid: false }));
  return { ...road, riders: [...others, ...people] };
}

export const lobby: SceneDef = {
  controls: 'none',
  enter(ctx) {
    ctx.audio.music('garage', { volume: 0.5 });
    yard = new Yard(ctx, [0, 1, 2, 3].map((i) => ({ x: i * 1.9, z: i % 2 ? 0.5 : 0 })), { x: -0.55, y: -0.1, z: 0, far: 15 });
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
