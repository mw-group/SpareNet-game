// The Cat Has Not Decided, the title, the street with its 24 houses, and the last evening.
import type { Ctx } from '../../../engine/api/core';
import { CREAM, INK, LAMP } from './art';
import { easeBack, L, Stage } from './kit';
import { HOUSES, LIVES } from './houses';
import { showHelp } from './pieces';
import { begin } from './play';
import { count, load, next, open, store } from './progress';
import { Mind } from './rules';
import { hear, music } from './sounds';
import { View } from './view';
import { ENDING } from './words';

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), begun = count(p) > 0 || Object.keys(p.lost).length > 0;
  s.menu = true; s.first = 'start';
  music(ctx);
  s.pic('bg-title', 0, 0, L.back);
  const lines = s.say('title').split('\n'), z = Math.min(118, 660 / Math.max(...lines.map((l) => s.wide(l) * (s.lang === 'en' ? 1.12 : 1))));
  lines.forEach((l, i) => { const y = 560 - i * z * 1.12 - (lines.length < 2 ? 40 : 0); for (const [d, c] of [[-7, INK], [0, i || lines.length < 2 ? CREAM : LAMP]] as [number, string][]) { const a = s.sign(0, y + d, l, z, c, L.hud + (d ? 0 : 1)); a.visible = false; void s.run(0.45, (k) => { a.visible = true; a.y = y + d + 60 * (1 - easeBack(k)); a.alpha = Math.min(1, 3 * k); }, 0.05 + i * 0.12); } });
  const sub = s.say('subtitle'), sz = Math.min(33, 590 / s.wide(sub)); s.sheet(0, 312, s.wide(sub) * sz + 70, 66, L.hud, '#36263f'); s.text(0, 312, sub, sz, CREAM, L.hud + 1);
  // A house in which the tails come and go.
  const h = HOUSES[10], view = new View(s, h, LIVES[Math.max(0, to)], 0, -330, 560, 420); let t = 2, k = 0;
  s.each((dt) => { t -= dt; if (t > 0 || s.covered) return; t = 1.7; k++; const c = h.cards[Math.floor(k / 2) % h.cards.length]; void view.show(k % 2 ? c.yes : 4095, false); });
  s.button(0, -430, 460, 112, begun ? (to < 0 ? s.say('street') : s.say('goOn')) : s.say('start'), 'red', L.hud, 'start', () => { if (to < 0) ctx.goto('street'); else begin(ctx, to); });
  const more: [string, string][] = begun ? [...(to < 0 ? [] : [['street', 'lamp']] as [string, string][]), ['help', 'dark'], ...(p.ended ? [['turn', 'green'], ['own', 'plain']] as [string, string][] : [])] : [['help', 'dark']];
  more.forEach(([q, c], i) => s.button(i === more.length - 1 && !(i % 2) ? 0 : (i % 2 - 0.5) * 330, -548 - (i >> 1) * 102, more.length < 2 ? 460 : 310, 88, s.say(q), c, L.hud, q, () => { if (q === 'help') showHelp(s, () => { s.first = 'start'; }); else if (q === 'turn') ctx.goto('street', { turn: true }); else ctx.goto(q); }));
}

export function streetScene(ctx: Ctx, data?: { turn?: boolean }): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), turn = !!data?.turn;
  s.menu = true; s.first = 'h' + Math.max(0, to);
  music(ctx, turn ? 'evening' : 'lobby');
  s.pic('bg-street', 0, 0, L.back);
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  const name = s.say(turn ? 'catPick' : 'street'); s.sheet(-8, 638, 440, 82, L.hud, '#36263f'); s.sign(-8, 638, name, Math.min(40, 400 / s.wide(name)), CREAM, L.hud + 1);
  s.sheet(290, 638, 126, 82, L.hud, '#36263f'); s.pic('dried', 264, 638, L.hud + 1, 0.72); s.sign(318, 638, String(p.fish), 34, CREAM, L.hud + 1);
  HOUSES.forEach((h, i) => {
    const x = (i % 6 - 2.5) * 116, y = 239 - Math.floor(i / 6) * 235, can = open(p, i), state = p.done[i] ? p.done[i] + 1 : can ? 1 : 0, a = s.ctx.world.spawn({ x: x, y: y + 84, image: s.art.mini(i, h.cols, h.rows, state, LIVES[i]), layer: L.house });
    if (turn) { const best = new Mind(h).need(2 ** (h.cols * h.rows) - 1, 0, 0), mine = p.cat[i] ?? 0; s.text(x, y - 24, mine ? `${mine}/${best}` : String(i + 1), 26, mine >= best ? LAMP : CREAM, L.house + 1); }
    else s.sign(x, y - 24, String(i + 1), 27, i === to ? LAMP : p.done[i] ? '#ffb9a0' : can ? CREAM : '#b3566a', L.house + 1);
    if (i === to && !turn) { const m = s.pic('ask-1', x, y + 176, L.mark, 0.9); s.each(() => { m.y = y + 182 + 6 * Math.sin(ctx.time.now * 3); }); }
    if (can) s.tappable([a], 'h' + i, 112, 170, () => { if (turn) ctx.goto('turn', { n: i }); else begin(ctx, i); });
  });
  if (p.ended) { s.button(-168, -634, 316, 92, turn ? s.say('street') : s.say('turn'), 'green', L.hud, 'turn', () => ctx.goto('street', { turn: !turn })); s.button(168, -634, 316, 92, s.say('own'), 'plain', L.hud, 'own', () => ctx.goto('own')); }
  else { s.sheet(0, -634, 420, 84, L.hud, '#36263f'); s.text(0, -634, `${count(p)} / 24`, 40, LAMP, L.hud + 1); }
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true;
  music(ctx, 'evening');
  p.ended = true; store(ctx, p);
  s.pic('bg-night', 0, 0, L.back);
  const view = new View(s, HOUSES[20], 4, 0, -270, 684, 470); void view;
  [0, 1, 2, 3, 4].forEach((c) => { const a = s.pic('sit-' + c, (c - 2) * 134, -206, L.held, 1.05); a.alpha = 0; void s.run(0.4, (k) => { a.alpha = k; a.y = -206 + 20 * (1 - easeBack(k)); }, 1 + c * 0.45).then(() => { hear(ctx, 'tail'); }); s.each(() => { a.scaleY = 1.05 * (1 + 0.014 * Math.sin(ctx.time.now * 2 + c)); }); });
  s.sheet(0, 480, 660, 232, L.hud);
  ENDING.forEach((l, i) => { const t = s.pick(l), a = s.text(0, 546 - i * 66, t, Math.min(38, 600 / s.wide(t)), i === 2 ? '#dd4a3c' : INK, L.hud + 1); a.alpha = 0; void s.run(0.8, (k) => { a.alpha = k; }, 1 + i * 1.5); });
  void s.wait(2).then(() => hear(ctx, 'purr'));
  void s.wait(5).then(() => { s.first = 'end'; s.button(0, -500, 460, 112, s.say('close'), 'red', L.hud, 'end', () => { music(ctx); ctx.goto('title'); }); });
  ctx.platform.event('game_end', { found: count(p) });
}
