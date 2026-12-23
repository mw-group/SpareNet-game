// The end: all drawings of the evening hang on the fridge; online everybody has two hearts to give.

import type { SceneDef } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { net, type Room } from '../../../engine/api/net';
import { sketch, type Sketch } from '../../../engine/api/sketch';
import { said } from './deck';
import { COLORS, has } from './look';
import { HEARTS, type Event } from './match';
import { door } from './menu';
import { BOARD, who, type Evening } from './play';
import { hear } from './sounds';
import { langOf, LIGHT, Page, type Lang } from './ui';
import { TEXT } from './words';

const W = 236, H = (W * BOARD.height) / BOARD.width, PLACES = [0, 1, 2, 3].map((i) => ({ x: i % 2 ? 128 : -128, y: 84 - Math.floor(i / 2) * 256 }));
let page: Page | null = null, boards: Sketch[] = [], evening: Evening, from = 0, room: Room | null = null, record = '', stale = false;

function show(l: Lang): void {
  const m = evening.match, p = page!, s = p.focus.state, solo = m.set.way === 'solo', list = m.sheets, me = room?.me.seat ?? -1; p.clear();
  p.text(0, 440, TEXT.wall[l], 38, LIGHT);
  if (solo) {
    p.text(0, 372, `${m.points.get(0)} ${TEXT.points[l]}`, 44, { ...LIGHT, color: '#ffe08a' }); p.text(0, 326, record, 20, LIGHT);
  } else {
    const order = m.order, step = Math.min(118, 520 / order.length);
    const best = m.points.get(order[0])!;
    order.forEach((seat, i) => { const w = who(m, seat, l), first = m.points.get(seat) === best, x = (i - (order.length - 1) / 2) * step, size = Math.min(first ? 84 : 66, step); if (first) p.plate(x, 352, step - 4, 126, 'rowOn', 0); p.cat(x, 366, w.cat, size); if (first && has('i_crown')) p.picture(x, 408, 'i_crown', 40, 40, 9); p.text(x, 317, w.text, step < 80 ? 12 : 16, { font: w.font, width: step, ...(first ? {} : LIGHT) }); p.text(x, 299, String(m.points.get(seat)), 20, first ? {} : LIGHT); });
    if (room) p.text(0, 262, TEXT.heart[l], 17, { ...LIGHT, font: 'text' });
  }
  const given = list.reduce((n, q) => n + q.hearts.filter((h) => h === me).length, 0), most = Math.max(1, ...list.map((q) => q.hearts.length));
  PLACES.forEach((at, i) => {
    const q = list[from + i]; boards[i].clear(); if (!q) return;
    const k = W / BOARD.width; boards[i].set(q.strokes.map((t) => ({ c: t.c, w: Math.max(2.6, t.w * k), p: t.p.map((v) => Math.round(v * k)) })));
    p.plate(at.x, at.y - 18, W + 12, H + 48, 'paper', -20);
    if (has(i % 2 ? 'mag_star' : 'mag_fish')) p.picture(at.x, at.y + H / 2 + 6, i % 2 ? 'mag_star' : 'mag_fish', i % 2 ? 34 : 44, 34, 20);
    p.text(at.x - W / 2 + 6, at.y - H / 2 - 14, said(q.word, l), 19, { align: 'left', width: 150 });
    // Alone: what each drawing brought.
    if (solo) p.text(at.x + W / 2 - 4, at.y - H / 2 - 14, q.hits ? `+${q.won}` : '–', 21, { align: 'right', width: 80, color: q.hits ? COLORS.teal : COLORS.pale });
    if (!solo) p.cat(at.x + 36, at.y - H / 2 - 14, who(m, q.seat, l).cat, 34);
    if (!room) return;
    const mine = q.hearts.includes(me), can = q.seat !== me && (mine || given < HEARTS), tap = (): void => { if (can) room!.send('e', { k: 'heart', seat: me, turn: from + i } satisfies Event); };
    p.button(at.x, at.y, W, H, '', tap, 'bare');
    if (has('i_heart')) { const a = p.picture(at.x + 72, at.y - H / 2 - 13, 'i_heart', 30, 30, 9); a.alpha = q.hearts.length ? 1 : 0.3; }
    p.text(at.x + 102, at.y - H / 2 - 14, String(q.hearts.length), 20, { color: q.hearts.length && q.hearts.length === most ? COLORS.red : COLORS.ink });
  });
  const pages = Math.ceil(list.length / 4), at = from / 4, first = p.items.length;
  if (pages > 1) { p.button(-232, -356, 60, 54, '<', () => { from = ((at + pages - 1) % pages) * 4; show(l); }); p.text(0, -352, `${at + 1} / ${pages}`, 20, LIGHT); p.button(232, -356, 60, 54, '>', () => { from = ((at + 1) % pages) * 4; show(l); }); }
  const c = p.ctx;
  if (room) {
    if (room.me.host) p.button(80, -426, 320, 64, TEXT.toRoom[l], () => room!.finish(), 'primary'); else p.text(70, -424, TEXT.hostNext[l], 18, { ...LIGHT, width: 330 });
    p.button(-172, -426, 140, 56, TEXT.leave[l], () => { room!.leave(); c.goto('title'); }, 'small');
  } else {
    p.button(80, -426, 320, 64, TEXT.again[l], () => (solo ? c.goto('alone') : c.goto('setup')), 'primary');
    p.button(-172, -426, 140, 56, TEXT.back[l], () => c.goto('title'), 'small');
  }
  p.focus.start(s.used ? Math.min(s.at, p.items.length - 1) : p.items.length - (room && !room.me.host ? 1 : 2) + (first < 0 ? 1 : 0), s.used);
}

export const wall: SceneDef = {
  controls: 'none',
  enter(ctx, data) {
    evening = data as Evening; from = 0; stale = false; record = ''; const l = langOf(ctx), m = evening.match;
    room = evening.online ? net(ctx).room : null;
    ctx.audio.music('kitchen', { volume: 0.45 });
    door(ctx); page = new Page(ctx, 40); boards = PLACES.map((p) => sketch(ctx, { x: p.x, y: p.y, width: W, height: H, layer: 30 }));
    if (m.set.way === 'solo') { const got = m.points.get(0)!, best = ctx.save.get<number>('mol.best', 0); record = got > best ? TEXT.newBest[l] : `${TEXT.best[l]} ${best}`; if (got > best) ctx.save.set('mol.best', got); }
    if (room) {
      room.on('e', (d, who) => { const e = d as Event; if (e.k === 'heart' && e.seat !== who.seat) return; if (m.take(e)) { stale = true; if (e.k === 'heart') hear(ctx, 'heart', { volume: 0.5 }); } });
      room.onFinish(() => ctx.goto('lobby')); room.onLine((s) => { if (s === 'lost') ctx.goto('lobby'); }); room.onHost(() => { stale = true; });
    }
    show(l); fx(ctx).burst('confetti', 0, 340);
  },
  update(ctx) { page?.focus.update(); if (stale && !ctx.input.pointer.down) { stale = false; show(langOf(ctx)); } },
  leave() { page = null; boards = []; },
};
