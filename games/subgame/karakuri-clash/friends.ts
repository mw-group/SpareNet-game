// Two players: which way to play, the code of a room, and the room in which both choose a puppet.

import type { Actor, Ctx } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { skin } from '../../../engine/api/skin';
import { ORDER, type FighterId } from './fighters';
import { choice, Focus, type Item, langOf, rect, scenery, write } from './kit';
import { COLORS, IMAGES, LACQUER, TINT } from './look';
import { hear } from './sounds';
import { ROLES, TEXT } from './words';

let focus: Focus | null = null;
const rest = { update(): void { focus?.update(); }, leave(): void { focus = null; } };

function backdrop(ctx: Ctx, head?: string): void {
  ctx.camera.x = 0;
  scenery(ctx, 'theatre');
  rect(ctx, 0, 0, 1500, 900, '#12081a', 0).alpha = 0.55;
  if (head) write(ctx, 0, 226, head, 38, { color: COLORS.gold, font: 'title' });
}

/** A page opened by an invite link goes straight to the room, once. */
let invited = false;
export function invitation(ctx: Ctx): string | null {
  const n = net(ctx);
  if (invited || !n.invited) return null;
  invited = true;
  return n.invited;
}

// ───────── Fights won in this room ─────────

type Tally = Record<string, number>;
let won: { code: string; n: Tally } = { code: '', n: {} };
export function tally(room: Room): Tally { if (won.code !== room.code) won = { code: room.code, n: {} }; return won.n; }
export function noteWin(room: Room, id: string | null): void { const n = tally(room); if (id) n[id] = (n[id] ?? 0) + 1; }

// ───────── One device or online ─────────

export const pairScene = {
  controls: 'none' as const,
  enter(ctx: Ctx) {
    const lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [];
    backdrop(ctx, TEXT.duo[lang]);
    for (const [key, image, x] of [['oneDevice', 'one_device', -212], ['online', 'two_devices', 212]] as const) {
      s.panel({ x, y: 4, width: 396, height: 376, style: 'card', layer: 5 });
      if (IMAGES[image]) ctx.world.spawn({ x, y: 98, image, size: { width: 210, height: 126 }, layer: 20 });
      write(ctx, x, 12, TEXT[key][lang], 30, { color: COLORS.gold });
    }
    write(ctx, -212, -36, TEXT.keys[lang], 18, { width: 330 });
    choice(ctx, items, -212, -114, 260, 62, TEXT.start[lang], () => ctx.goto('select', { mode: 'duo' }), 'primary');
    choice(ctx, items, 212, -50, 300, 62, TEXT.open[lang], () => ctx.goto('room', { open: true }), 'primary');
    choice(ctx, items, 212, -122, 300, 54, TEXT.enter[lang], () => ctx.goto('code'));
    choice(ctx, items, 0, -226, 200, 48, TEXT.back[lang], () => ctx.goto('title'), 'side');
    focus = new Focus(ctx, items);
  },
  ...rest,
};

const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
export const codeScene = {
  controls: 'none' as const,
  enter(ctx: Ctx, data?: unknown) {
    const lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [], word = (data as { word?: keyof typeof TEXT } | undefined)?.word;
    let typed = '';
    backdrop(ctx, TEXT.enter[lang]);
    s.panel({ x: 0, y: -4, width: 800, height: 392, style: 'card', layer: 5 });
    const slots = [0, 1, 2, 3, 4].map((i) => { s.panel({ x: (i - 2) * 74, y: 138, width: 64, height: 68, style: 'plate', layer: 6 }); return write(ctx, (i - 2) * 74, 138, '', 42, { font: 'num', color: COLORS.gold }); });
    const note = write(ctx, 0, 84, word ? TEXT[word][lang] : '', 19, { color: '#ffb08a', width: 700 });
    [...LETTERS, '‹'].forEach((c, i) => choice(ctx, items, ((i % 8) - 3.5) * 92, 40 - Math.floor(i / 8) * 60, 82, 52, c, () => {
      if (c === '‹') typed = typed.slice(0, -1); else if (typed.length < 5) typed += c;
      note.setText('');
      slots.forEach((t, k) => t.setText(typed[k] ?? ''));
      if (typed.length === 5 && c !== '‹') ctx.goto('room', { code: typed });
    }, c === '‹' ? 'primary' : undefined));
    choice(ctx, items, 0, -230, 200, 48, TEXT.back[lang], () => ctx.goto('pair'), 'side');
    focus = new Focus(ctx, items);
  },
  ...rest,
};

// ───────── The room ─────────

const REASON = { 'no-room': 'noRoom', full: 'full', playing: 'playing', offline: 'offline' } as const;
interface Start { a: FighterId; b: FighterId; stage: FighterId; won: Tally }
let mine: FighterId | null = null;
let tick: ((dt: number) => void) | null = null;

export const roomScene = {
  controls: 'none' as const,
  enter(ctx: Ctx, data?: unknown) {
    const lang = langOf(ctx), want = (data ?? {}) as { open?: boolean; code?: string; ready?: boolean }, n = net(ctx);
    backdrop(ctx);
    mine ??= ctx.save.get<FighterId>('karakuri.friend', 'sao');
    if (n.room) { inside(ctx, n.room, Boolean(want.ready)); return; }
    const wait = write(ctx, 0, 0, TEXT.connect[lang], 34);
    void (want.code ? n.join(want.code) : n.create({ max: 2 })).then((room) => { wait.kill(); inside(ctx, room, false, true); }, (e: NetError) => ctx.goto('code', { word: REASON[e.reason] ?? 'offline' }));
  },
  update(_ctx: Ctx, dt: number) { tick?.(dt); focus?.update(); },
  leave() { tick = null; focus = null; },
};

function inside(ctx: Ctx, room: Room, ready: boolean, joined = false): void {
  const lang = langOf(ctx), s = skin(ctx, LACQUER), picks: Record<string, FighterId> = {};
  let page: Actor[] = [], again = false, calm = 0, count = room.peers.length, asked = false;
  const play = (back: boolean): void => {
    const d = room.round!.data as Start;
    won = { code: room.code, n: { ...d.won } };
    ctx.platform.event('level_start', { mode: 'online', a: d.a, b: d.b });
    ctx.goto('play', { mode: 'net', a: d.a, b: d.b, level: 0, stage: d.stage, back });
  };
  room.onStart(() => play(false));
  // Only a page that was loaded again comes into a room where its own fight is going on.
  if (room.round && joined) { play(true); return; }
  // Who comes into the room later than the other one has not heard the other one's choice, so it asks for it.
  const tell = (ask = false): void => room.send('pick', [mine, ask]);
  room.on('pick', (data, from) => {
    const [id, ask] = data as [FighterId, boolean];
    if (!ORDER.includes(id)) return;
    picks[from.id] = id; again = true;
    if (ask && !from.me) tell();
  });

  write(ctx, -330, 236, TEXT.codeHead[lang], 22, { color: COLORS.gold });
  write(ctx, 0, 226, [...room.code].join(' '), 58, { font: 'num', color: COLORS.gold });
  write(ctx, 0, 178, TEXT.share[lang], 18, { width: 560 });
  for (const x of [-318, 318]) s.panel({ x, y: 0, width: 280, height: 318, style: 'card', layer: 5 });
  s.panel({ x: 0, y: 0, width: 330, height: 318, style: 'card', layer: 5 });
  write(ctx, 0, 122, TEXT.choose[lang], 22, { color: COLORS.gold });

  const setReady = (on: boolean): void => { asked = false; room.ready(on); };
  const draw = (): void => {
    page.forEach((a) => a.alive && a.kill()); page = []; again = false;
    const items: Item[] = [], put = <T extends Actor>(a: T): T => { page.push(a); return a; };
    const button = (x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string): void => { put(s.button({ x, y, width: w, height: h, label, style, layer: 110, onTap: act }).actor); items.push({ x, y, w, h, act }); };
    const foe = room.peers.find((p) => !p.me), left = !foe || room.me.seat < foe.seat;
    for (const p of [room.me, foe]) {
      const x = (p === room.me) === left ? -318 : 318;
      if (!p) { put(write(ctx, x, 0, TEXT.free[lang], 22, { width: 230 })); continue; }
      const id = p.me ? mine! : picks[p.id];
      put(write(ctx, x, 130, p.me ? TEXT.you[lang] : TEXT.foe[lang], 24));
      if (id) {
        const a = put(ctx.world.spawn({ x, y: 10, image: id, size: { width: 156, height: 195 }, layer: 20 }));
        // The two look at each other.
        if (x > 0) a.scaleX = -1;
        put(write(ctx, x, -104, ROLES[id].name[lang], 24, { color: TINT[id] }));
      }
      put(write(ctx, x, -134, p.here ? TEXT[p.ready ? 'ready2' : 'notReady'][lang] : '…', 19, { color: p.ready && p.here ? '#a8f0b0' : COLORS.paper }));
      const n = tally(room)[p.id] ?? 0;
      if (n) { put(s.panel({ x: x + (x < 0 ? 104 : -104), y: 126, width: 42, height: 42, style: 'seal', layer: 21 })); put(write(ctx, x + (x < 0 ? 104 : -104), 127, String(n), 24, { font: 'num' })); }
    }
    ORDER.forEach((id, i) => {
      const x = i % 2 ? 58 : -58, y = i < 2 ? 54 : -52, act = (): void => {
        hear(ctx, 'clap', { volume: 0.4 });
        mine = id; ctx.save.set('karakuri.friend', id); tell();
        if (room.me.ready) setReady(false);
        again = true;
      };
      const tile = put(s.panel({ x, y, width: 104, height: 98, style: id === mine ? 'mine' : 'plate', layer: 20 }));
      put(ctx.world.spawn({ x, y: y + 9, image: id + '_face', size: { width: 66, height: 66 }, layer: 21 }));
      put(write(ctx, x, y - 36, ROLES[id].name[lang], 16));
      tile.onTap(act);
      items.push({ x, y, w: 104, h: 98, act });
    });
    put(write(ctx, 0, -130, ROLES[mine!].what[lang], 15, { width: 290 }));
    button(0, -210, 260, 62, TEXT[room.me.ready ? 'unready' : 'ready2'][lang], () => { hear(ctx, 'tap', { volume: 0.5 }); setReady(!room.me.ready); again = true; }, room.me.ready ? undefined : 'primary');
    button(372, -226, 170, 48, TEXT.leave[lang], () => { room.leave(); ctx.goto('title'); }, 'side');
    if (focus) focus.set(items); else focus = new Focus(ctx, items);
  };
  let hold = 0;
  tick = (dt) => {
    // Drawn again a moment after news from the other one, never while a finger is on a button or its press is still being shown.
    calm = ctx.input.pointer.down ? 0 : calm + dt;
    if (again && calm > 0.3) draw();
    // Both are ready: the host's machine begins.
    const foe = room.peers.find((p) => !p.me), go = room.phase === 'lobby' && room.me.ready && foe?.ready && foe.here && picks[foe.id];
    hold = go ? hold + dt : 0;
    if (hold > 0.6 && room.me.host && !asked) {
      asked = true;
      const [p, q] = room.me.seat < foe!.seat ? [mine!, picks[foe!.id]] : [picks[foe!.id], mine!];
      room.start({ a: p, b: q, stage: ORDER[Math.floor(ctx.random.range(0, 3.999))], won: { ...tally(room) } } satisfies Start);
    }
  };
  room.onPeers(() => { if (room.peers.length !== count) { if (room.peers.length > count) hear(ctx, 'clap', { volume: 0.6 }); count = room.peers.length; asked = false; tell(); } again = true; });
  room.onHost(() => { asked = false; if (room.phase === 'playing' && room.me.host) room.finish(); again = true; });
  room.onLine((state) => { if (state === 'lost') ctx.goto('code', { word: 'offline' }); });
  // Back from a fight: the host may still have to close it.
  room.onFinish(() => { setReady(ready); again = true; });
  setReady(ready); tell(true); draw();
}
