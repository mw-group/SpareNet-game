// The Cat Has Not Decided, a house of one's own: things in rooms, floors and columns as cards, and how many questions it takes.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CORAL, CREAM, INK, LAMP } from './art';
import { L, Panel, Stage } from './kit';
import { iconOf, nameOf } from './pieces';
import { all, column, finish, floor, fromCode, Mind, toCode, type Card, type House } from './rules';
import { hear, music } from './sounds';
import { View } from './view';

const SIZES: [number, number][] = [[2, 2], [3, 2], [4, 2], [3, 3], [5, 2], [4, 3], [3, 4]];
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx); let at = 3, chosen = 1, view: View | null = null, bar: Actor[] = [];
  const has = Array.from({ length: 7 }, () => 0), lines = new Set<number>([10, 21]);
  has[1] = 0b010110010; has[2] = 0b100101001; has[0] = 0b001100110;
  music(ctx, 'evening');
  s.pic('bg-night', 0, 0, L.back); s.menu = true; s.first = 'k1';
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  const note = s.say('ownNote'); s.sheet(56, 638, 580, 82, L.hud); s.text(56, 638, note, Math.min(31, 540 / s.wide(note)), INK, L.hud + 1);
  const house = (): House => { const [cols, rows] = SIZES[at], shape = { cols: cols, rows: rows }, full = 2 ** (cols * rows) - 1, cards: Card[] = []; for (let k = 0; k < 7; k++) { const y = has[k] & full; if (y && y !== full) cards.push({ kind: k, yes: y }); } for (const k of [...lines].sort((a, b) => a - b)) if (k < 20 ? k - 10 < cols : k - 20 < rows) cards.push({ kind: k, yes: k < 20 ? column(shape, k - 10) : floor(shape, k - 20) }); return { ...shape, cards: cards, ask: 0, slips: [], doors: [] }; };
  const show = (): void => {
    view?.kill(); for (const a of bar) if (a.alive) a.kill(); bar = [];
    const h = house(), [cols, rows] = SIZES[at], n = h.cards.length, need = n > 10 || n < 1 ? 99 : new Mind(h).need(all(h), 0, 0);
    // The view paints what the cards say; things that are in every room or none are no question.
    view = new View(s, h, 0, 0, -120, 600, 500);
    if (chosen < 7) view.marks(has[chosen] & all(h), 0);
    const t = n > 10 ? s.say('tooMany') : need > 90 ? s.say('cannot') : s.say('needs', need);
    bar.push(s.sheet(-86, -190, 500, 80, L.hud, '#36263f'), s.text(-86, -190, t, Math.min(32, 460 / s.wide(t)), need > 90 ? '#ff9a80' : LAMP, L.hud + 1), ...s.button(262, -190, 170, 84, `${cols} × ${rows}`, 'lamp', L.hud, 'size', () => { at = (at + 1) % SIZES.length; s.first = 'size'; hear(ctx, 'page'); show(); }));
    const tile = (k: number, x: number, y: number, w: number, on: boolean, fn: () => void): void => { const a = s.sheet(x, y, w, 104, L.hud, on ? '#ffc24d' : CREAM), i = s.ctx.world.spawn({ x: x, y: y + 2, image: iconOf(s, h, k), layer: L.hud + 1 }); i.scaleX = i.scaleY = Math.min(1, (w - 8) / 100); bar.push(...s.tappable([a, i], 'k' + k, w, 104, () => { s.first = 'k' + k; hear(ctx, 'card'); fn(); show(); })); };
    for (let k = 0; k < 7; k++) tile(k, (k - 3) * 99, -300, 92, k === chosen, () => { chosen = k; });
    const all2 = [...Array.from({ length: cols }, (_v, i) => 10 + i), ...Array.from({ length: rows }, (_v, i) => 20 + i)], step = Math.min(99, 690 / all2.length);
    all2.forEach((k, i) => tile(k, (i - (all2.length - 1) / 2) * step, -418, step - 7, lines.has(k), () => { if (lines.has(k)) lines.delete(k); else lines.add(k); }));
    const mine = nameOf(s, chosen); bar.push(s.text(0, -487, mine, 27, CREAM, L.hud + 1));
    bar.push(...s.button(0, -556, 460, 92, s.say('make'), need < 90 ? 'red' : 'off', L.hud, 'make', () => make()), ...s.button(0, -654, 460, 78, s.say('enter'), 'green', L.hud, 'enter', () => enter()));
  };
  s.each(() => { const p = ctx.input.pointer; if (!p.pressed || s.covered || !view) return; const r = view.at(p.x, p.y); if (r < 0) return; has[chosen] ^= 1 << r; hear(ctx, 'tap'); show(); });
  const make = (): void => {
    const h = finish(house()); if (!h) { hear(ctx, 'nope'); return; }
    const code = toCode(h), q = new Panel(s, 660, 560, s.say('code')); s.first = 'ok'; hear(ctx, 'find');
    q.text(0, 70, s.fold((code.match(/.{1,4}/g) ?? []).join(' '), 44, 560), 44, 'center', CORAL); q.text(0, -40, s.say('needs', h.ask), 32);
    q.button(-155, -170, 290, 100, s.say('play'), 'lamp', 'play', () => ctx.goto('play', { friend: h })).button(155, -170, 290, 100, s.say('ok'), 'red', 'ok', () => q.close());
    ctx.platform.event('house_made', { rooms: h.cols * h.rows, cards: h.cards.length, ask: h.ask });
  };
  const enter = (): void => {
    const q = new Panel(s, 660, 520, s.say('enter'), 120), bad = s.text(0, 72, '', 32, CORAL, L.panel + 2); s.first = 'play'; q.add(bad);
    const field = ctx.ui.input({ anchor: 'center', dy: 176, width: 560, height: 96, size: 34, max: 40, placeholder: '', color: INK, background: '#f1dfbd', onEnter: () => take() });
    const take = (): void => { const f = fromCode(field.value); if (!f) { hear(ctx, 'nope'); bad.setText(s.say('badCode')); return; } field.remove(); ctx.goto('play', { friend: f }); };
    q.button(-155, -44, 290, 96, s.say('back'), 'dark', 'ok', () => { field.remove(); q.close(); }).button(155, -44, 290, 96, s.say('play'), 'red', 'play', take);
  };
  show();
}
