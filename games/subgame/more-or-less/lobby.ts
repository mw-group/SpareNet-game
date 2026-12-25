// The room where friends meet before a game over the network.

import type { Ctx, SceneDef, UIInput } from '../../../engine/api/core';
import { net, type NetError, type Room } from '../../../engine/api/net';
import { CATS } from './cast';
import { deal, fetched, type Entry } from './deck';
import { COLORS } from './look';
import type { Setup } from './match';
import { door as fridge, knobs, rulesOf, type Rules } from './menu';
import { hear } from './sounds';
import { langOf, LIGHT, Page } from './ui';
import { TEXT } from './words';

const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', MOST = 8;
interface Pick { cat: number; name: string }
let page: Page | null = null, busy = false, starting = false, typed = '', word = '', count = 0, field: UIInput | null = null;
/** The room is drawn again a moment after news from the others, never while a finger is on a button: that press would be lost. */
let again: (() => void) | null = null, calm = 0;
let picks: Record<number, Pick> = {}, rules: Rules;
const REASON = { 'no-room': 'noRoom', full: 'full', playing: 'playing', offline: 'offline' } as const;

async function enter(ctx: Ctx, code: string | null): Promise<void> {
  if (busy) return;
  busy = true; word = TEXT.connect[langOf(ctx)]; door(ctx);
  try {
    const n = net(ctx), room = code ? await n.join(code) : await n.create({ max: MOST });
    busy = false; word = ''; picks = {}; count = 0; inside(ctx, room);
  } catch (e) { busy = false; word = TEXT[REASON[(e as NetError).reason] ?? 'offline'][langOf(ctx)]; door(ctx); }
}

/** Before a room is found: open one, or type a code. */
function door(ctx: Ctx, keep?: { at: number; used: boolean }): void {
  const l = langOf(ctx); page?.clear(); field?.remove(); field = null;
  const p = (page = new Page(ctx));
  p.text(0, 424, TEXT.online[l], 32, LIGHT);
  p.button(0, 332, 380, 76, TEXT.create[l], () => void enter(ctx, null), 'primary');
  p.text(0, 268, TEXT.private[l], 15, { ...LIGHT, font: 'text', width: 480 });
  p.text(0, 222, word, 20, { ...LIGHT, color: '#ffe08a', width: 480 });
  p.plate(0, -36, 516, 440);
  p.text(0, 146, TEXT.join[l], 24);
  for (let i = 0; i < 5; i++) { p.plate((i - 2) * 66, 92, 58, 60, 'rowOn', 2); p.text((i - 2) * 66, 92, typed[i] ?? '', 34, { font: 'text' }); }
  [...LETTERS, '<'].forEach((c, i) => p.button(-210 + (i % 8) * 60, 22 - Math.floor(i / 8) * 62, 55, 56, c, () => {
    const s = p.focus.state;
    typed = c === '<' ? typed.slice(0, -1) : (typed + c).slice(0, 5);
    if (typed.length === 5 && c !== '<') { const code = typed; typed = ''; void enter(ctx, code); } else door(ctx, s);
  }, 'key'));
  p.button(0, -330, 220, 60, TEXT.back[l], () => ctx.goto('title'), 'small');
  p.focus.start(keep?.at ?? 0, keep?.used);
}

function inside(ctx: Ctx, room: Room): void {
  const l = langOf(ctx), me = room.me.seat;
  if (room.round) { ctx.goto('play'); return; }
  const taken = (): number[] => room.peers.filter((q) => !q.me && picks[q.seat]).map((q) => picks[q.seat].cat);
  const wish = ctx.save.get<number>('mol.cat', me % CATS.length);
  picks[me] ??= { cat: wish, name: ctx.save.get<string>('mol.name', '') };
  const mine = (): Pick => picks[me], tell = (): void => { room.send('pick', mine()); }, tellRules = (): void => { if (room.me.host) room.send('rules', rules); };
  const redraw = (): void => draw(page?.focus.state);
  const change = (r: Rules): void => { rules = r; ctx.save.set('mol.rules', r); tellRules(); redraw(); };
  page?.clear(); field?.remove();
  // The field for the name stays while the rest is drawn anew, or typing would be cut off.
  field = ctx.ui.input({ anchor: 'center', dx: 62, dy: 66, width: 300, height: 44, size: 20, max: 10, value: mine().name, placeholder: CATS[mine().cat].name[l], color: COLORS.ink, background: '#fffdf8', onEnter: () => field?.blur(), onChange: (t) => { picks[me] = { ...mine(), name: t.trim() }; ctx.save.set('mol.name', t.trim()); tell(); again = redraw; } });
  /** Only the host asks the platform for words; the others get those of this game with its rules. */
  const begin = async (): Promise<void> => {
    if (starting) return;
    starting = true;
    try { const words = await fetched(ctx, rules.mix); if (net(ctx).room === room && !room.round && room.me.host && room.peers.filter((q) => q.here).length > 1) room.start(first(room, words)); } finally { starting = false; }
  };
  const draw = (keep?: { at: number; used: boolean }): void => {
    page?.clear(); again = null;
    const p = (page = new Page(ctx)), s = p.focus, host = room.me.host;
    p.text(-100, 446, TEXT.room[l], 18, LIGHT); p.text(-100, 404, room.code, 50, { ...LIGHT, color: '#ffe08a', spacing: 8, font: 'text' }); p.text(-100, 366, TEXT.share[l], 15, { ...LIGHT, font: 'text' });
    p.button(190, 420, 132, 54, TEXT.leave[l], () => { room.leave(); ctx.goto('title'); }, 'small');
    for (let n = 0; n < MOST; n++) {
      const peer = room.peers.find((q) => q.seat === n), k = picks[n], x = (n % 4 - 1.5) * 128, y = 284 - Math.floor(n / 4) * 122;
      p.plate(x, y, 122, 116, peer?.me ? 'rowOn' : 'row', 0);
      if (!peer) { p.text(x, y, n < room.max ? '+' : '', 30, { color: '#8fb5ab' }); continue; }
      const a = p.cat(x, y + 14, k?.cat ?? n, 70); if (!peer.here) a.alpha = 0.35;
      p.text(x, y - 30, k?.name || (k ? CATS[k.cat].name[l] : '...'), 15, { font: k?.name ? 'device' : 'sign', width: 116 });
      p.text(x, y - 47, peer.here ? TEXT[peer.ready ? 'ready' : 'notReady'][l] : '...', 12, { font: 'text', color: peer.ready ? '#1f8a48' : '#b5711a' });
    }
    p.plate(0, 26, 516, 144);
    p.text(-238, 66, TEXT.name[l], 18, { align: 'left', width: 140 });
    CATS.forEach((_, i) => { const x = -217 + i * 62, gone = taken().includes(i); p.button(x, 2, 58, 58, '', () => { if (gone) return; picks[me] = { ...mine(), cat: i }; ctx.save.set('mol.cat', i); tell(); draw(s.state); }, i === mine().cat ? 'keyOn' : 'bare'); const a = p.cat(x, 4, i, 50, 8); if (gone) a.alpha = 0.25; });
    p.plate(0, -188, 516, 272);
    if (!host) p.text(0, -74, TEXT.hostPicks[l], 16, { font: 'text', color: COLORS.pale });
    knobs(p, host ? -108 : -128, host ? 80 : 70, rules, l, host ? change : null);
    const at = p.items.length, others = room.peers.filter((q) => !q.me), all = others.length > 0 && others.every((q) => q.ready && q.here);
    if (host) { if (others.length) p.button(0, -386, 380, 74, all ? TEXT.start[l] : TEXT.notAll[l], () => { if (all) void begin(); }, all ? 'primary' : undefined); else p.text(0, -386, TEXT.waiting[l], 24, { ...LIGHT, color: '#ffe08a' }); } else p.button(0, -386, 380, 74, TEXT[room.me.ready ? 'unready' : 'ready'][l], () => room.ready(!room.me.ready), room.me.ready ? undefined : 'primary');
    p.focus.start(keep?.used ? Math.min(keep.at, p.items.length - 1) : Math.min(at, p.items.length - 1), keep?.used);
  };
  const free = (): void => { if (!taken().includes(mine().cat)) return; picks[me] = { ...mine(), cat: CATS.findIndex((_, i) => !taken().includes(i)) }; tell(); };
  room.on('pick', (d, from) => { if (from.me) return; picks[from.seat] = d as Pick; if ((d as Pick).cat === mine().cat && from.seat < me) free(); again = redraw; });
  room.on('rules', (d, from) => { if (from.me) return; rules = d as Rules; again = redraw; });
  room.onPeers(() => { if (room.peers.length !== count) { if (room.peers.length > count) hear(ctx, 'join', { volume: 0.5 }); count = room.peers.length; tell(); tellRules(); } again = redraw; });
  room.onHost(() => { if (room.me.host) room.ready(true); again = redraw; });
  room.onLine((s) => { if (s === 'lost') { again = null; word = TEXT.offline[l]; door(ctx); } });
  room.onStart(() => ctx.goto('play'));
  room.ready(room.me.host); count = room.peers.length; tell(); tellRules(); draw();
}
/** What the host sends: everybody in the room, by seat, the rules and the words. */
function first(room: Room, words: Entry[][]): Setup {
  const used = new Set<number>(), seats = room.peers.filter((p) => p.here).map((p) => { let cat = picks[p.seat]?.cat ?? p.seat; if (used.has(cat)) cat = CATS.findIndex((_, i) => !used.has(i)); used.add(cat); return { seat: p.seat, cat, name: picks[p.seat]?.name || undefined }; });
  const seed = 1 + (Math.floor(room.now()) % 1000003);
  return { ...rules, ...deal(words, seed, seats.length * rules.laps, rules.mix), way: 'line', seats, seed };
}

export const lobby: SceneDef = {
  controls: 'none',
  enter(ctx) {
    fridge(ctx); ctx.audio.music('kitchen', { volume: 0.45 }); rules = rulesOf(ctx); busy = false;
    const n = net(ctx);
    if (n.room) inside(ctx, n.room); else if (n.invited) void enter(ctx, n.invited); else { word = ''; typed = ''; door(ctx); }
  },
  update(ctx) { if (!field?.focused) page?.focus.update(); calm = ctx.input.pointer.down ? 0 : calm + 1; if (again && calm > 2) again(); },
  leave() { page = null; again = null; field = null; },
};
