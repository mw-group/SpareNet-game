// The title and everything that lies over the pans: the merchant, the end of a season and of a year, the shop, coming back, the last visitor.
import type { Ctx } from '../../../engine/api/core';
import { clear, CREAM, INK, ROSE } from './art';
import { easeOut, Sheet, Stage, type ButtonLook } from './kit';
import type { Pans } from './play';
import { DAYS, LAMP, LONG, PANS, PRICE, SHORT, STORE, TILE, TOFU } from './rules';
import { hear } from './sounds';
import { kept, seasonOf, started, wet, wipe, yearOf, type Kept } from './store';
import { BUYERS, MERCHANT, say, SEASONS, W } from './words';

const SUN = '#d98f2b', ROOM = '#4e8794', QUIET = '#64705f';
type Go = () => void;
/** A sheet of paper over the pans, which stay to be seen at the edges. */
function paper(g: Pans, w: number, h: number, fill: (s: Stage, close: Go) => void, done: Go): void { g.s.open((close) => { const v = g.s.box(0, 0, 2600, 1600, '#23363a', 49); v.alpha = 0.42; g.s.plate('card', 0, 0, w, h, 50); fill(g.s, close); }, done); }
const next = (s: Stage, y: number, label: string, go: Go, o: ButtonLook = {}): void => { s.button(0, y, 330, 92, label, 52, 'next', go, { look: 'primary', first: true, back: true, size: 34, ...o }); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), L = s.lang, t = (key: string, ...v: (string | number)[]): string => say(W[key], L, ...v), on = started(ctx), k = kept(ctx); ctx.platform.mayLeave(true); ctx.audio.music('title', { volume: 0.3, fade: 1.5 }); ctx.audio.loop('sea', { volume: 0.14 }); clear(ctx, 'title');
  s.pic('title', 0, 0, 0); s.print(0, 280, t('title'), L === 0 ? 96 : 108, CREAM, 6, 1100, '#22424b'); s.plate('chip', -210, -126, 740, 96, 5); s.text(-210, -126, t('intro'), 29, CREAM, 6, { width: 700, max: 2 });
  s.button(-210, -246, 430, 110, t(on ? 'on' : 'start'), 6, 'start', () => ctx.goto('pans'), { look: 'primary', size: 42, first: true });
  if (on) { s.plate('chip', 176, -300, 310, 52, 5); s.print(176, -300, t(k.ended ? 'after' : 'date', yearOf(k) + 1, SEASONS[seasonOf(k)][L], (k.day % DAYS) + 1), 27, CREAM, 6, 310); s.button(176, -222, 310, 76, t('anew'), 6, 'anew', () => { s.open((close) => { s.box(0, 0, 2600, 1600, '#23363a', 49).alpha = 0.5; s.plate('card', 0, 0, 900, 360, 50); s.text(0, 70, t('sure'), 34, INK, 51, { width: 800, max: 3 }); s.button(-210, -90, 340, 92, t('no'), 51, 'no', close, { look: 'primary', first: true, back: true, size: 32 }); s.button(210, -90, 340, 92, t('yes'), 51, 'yes', () => { wipe(ctx); ctx.goto('pans'); }, { size: 32 }); }); }, { size: 27 }); }
}

export function menuPage(g: Pans, done: Go): void { paper(g, 640, 460, (s, close) => { s.print(0, 160, g.text('menu'), 48, INK, 51, 580); s.button(0, 30, 440, 104, g.text('back'), 51, 'close', close, { look: 'primary', first: true, back: true, size: 36 }); s.button(0, -110, 440, 92, g.text('leave'), 51, 'leave', () => { g.save(); g.ctx.goto('title'); }, { size: 31 }); }, done); }

export function awayPage(g: Pans, days: number, kg: number, done: Go): void { hear(g.ctx, 'morning', { volume: 0.4 }); paper(g, 940, 470, (s, close) => { s.pic('p-granny', -350, 30, 51, 0.95); s.text(110, 110, g.text('away', days), 38, INK, 51, { width: 640, max: 3 }); s.text(110, -20, g.text('away2', kg.toFixed(1)), 30, QUIET, 51, { width: 640, max: 3 }); next(s, -166, g.text('next'), close); }, done); }

/** Every seventh day: three heaps, three prices, and who is going to eat it. */
export function cartPage(g: Pans, done: Go): void {
  const { k, L } = g, a = k.sale, some = a.kg[0] + a.kg[1] + a.kg[2] > 0.02; hear(g.ctx, some ? 'coins' : 'cart', { volume: 0.45 });
  paper(g, 1120, 620, (s, close) => {
    s.print(110, 262, g.text('cart'), 40, INK, 51, 700); s.pic('p-merchant', -425, 70, 51, 1.05); s.pic('cart', -425, -190, 51, 0.95);
    if (!some) s.text(110, 80, g.text('none'), 36, QUIET, 51, { width: 640 });
    else {
      [0, 1, 2].forEach((i) => { const x = -120 + i * 230, has = a.kg[i] > 0.01, h = s.pic('heap' + i, x, 160, 51, 0.5 + Math.min(1, a.kg[i] / 1.5) * 0.55); h.alpha = has ? 1 : 0.22; s.print(x, 92, g.text('g' + i), 28, has ? INK : QUIET, 51, 210); s.print(x, 54, has ? `${a.kg[i].toFixed(2)} × ${PRICE[i]}` : '–', 27, has ? INK : QUIET, 51, 210); });
      s.pic('i-coin', 36, -4, 51, 0.9); const n = s.print(130, -4, '0', 46, INK, 51, 130); void s.run(0.8, (q) => n.setText(String(Math.round(a.paid * easeOut(q)))), 0.3);
      s.text(110, -84, MERCHANT[a.line]?.[L] ?? '', 31, INK, 51, { width: 700, max: 2 }); s.text(110, -164, BUYERS[(k.sales * 7 + 3) % BUYERS.length][L], 27, QUIET, 51, { width: 700, max: 2 });
    }
    next(s, -252, g.text('next'), close);
  }, done);
}

/** How long every gate stood waiting, and for what; the longest is marked, and one advice. */
export function seasonPage(g: Pans, done: Go): void {
  const { k, L } = g, a = k.last, was = (seasonOf(k) + 3) % 4; hear(g.ctx, 'page', { volume: 0.5 });
  paper(g, 1160, 660, (s, close) => {
    s.print(0, 284, g.text('season', SEASONS[was][L]), 42, INK, 51, 1000); s.print(0, 232, g.text('income', a.kg.toFixed(1), Math.round((100 * a.first) / (a.kg || 1)), Math.round(a.money)), 29, INK, 51, 1000);
    s.box(-330, 180, 30, 20, SUN, 51, 4); s.text(-304, 180, g.text('sunbar'), 26, INK, 51, { align: 'left', width: 400, max: 1 }); s.box(110, 180, 30, 20, ROOM, 51, 4); s.text(136, 180, g.text('roombar'), 26, INK, 51, { align: 'left', width: 420, max: 1 });
    const thin = a.thin.indexOf(Math.max(...a.thin)), full = a.full.indexOf(Math.max(...a.full)), sun = a.thin[thin] >= a.full[full];
    for (let i = 0; i < 6; i++) { const y = 132 - i * 46, most = sun ? i === thin : i === full; if (most) s.plate('pick', 0, y, 1060, 44, 50.5); s.print(-455, y, g.text('gate', i + 1), 27, INK, 51, 130); let x = -370; for (const [n, c] of [[a.thin[i], SUN], [a.full[i], ROOM]] as [number, string][]) { if (!n) continue; const w = n * 34; const b = s.box(x + w / 2, y, w, 28, c, 51, 3); if (w > 40) s.print(x + w / 2, y, String(n), 24, '#ffffff', 52, w); void b; x += w + 3; } s.print(455, y, k.f.gates[i].toFixed(1) + '°', 27, INK, 51, 110); }
    const adv = a.kg > 0 && a.first / a.kg > 0.9 ? g.text('a_good') : k.f.gates[5] < 21.5 && a.grey > 0 ? g.text('a_six') : a.rains >= 5 && a.kg < 1.2 ? g.text('a_wet', a.rains) : a.bitter > a.kg * 0.3 ? g.text('a_bitter') : a.lost > 0.3 ? g.text('a_rain') : sun ? g.text('a_sun', thin + 1) : g.text('a_room', full + 1); s.text(0, -178, adv, 30, INK, 51, { width: 1020, max: 2 }); next(s, -270, SEASONS[seasonOf(k)][L], close);
  }, done);
}

export function yearPage(g: Pans, done: Go): void {
  const { k } = g, y = k.years.length, a = k.years[y - 1]; g.ctx.audio.music('year', { volume: 0.34, fade: 1 });
  paper(g, 1060, 640, (s, close) => {
    s.print(0, 270, g.text('year', y), 50, INK, 51, 800); const most = Math.max(...k.years.map((v) => v.kg), 1), show = k.years.slice(-6); show.forEach((v, i) => { const x = (i - (show.length - 1) / 2) * 140, z = 0.55 + 0.55 * (v.kg / most); s.pic(v.first >= 0.9 ? 'heap0' : v.first >= 0.45 ? 'heap1' : 'heap2', x, 164 + z * 10, 51, z); s.print(x, 104, Math.round(v.first * 100) + '%', 27, v.first >= 0.9 ? '#3f7a5c' : QUIET, 51, 120); });
    s.text(0, 38, g.text('yearsum', a.kg.toFixed(1), Math.round(a.first * 100), Math.round(a.money)), 34, INK, 51, { width: 940, max: 2 }); s.text(0, -40, g.text(a.first >= 0.9 ? 'nine' : 'goal'), 30, a.first >= 0.9 ? '#3f7a5c' : ROSE, 51, { width: 940, max: 2 }); s.text(0, -128, g.text(wet(y) && !k.ended ? 'wet' : 'cellar'), 28, QUIET, 51, { width: 900, max: 2 }); next(s, -248, g.text('spring'), close);
  }, done);
}

/** Things to buy; each shows what it does and nothing is shown before it makes sense. */
export function shopPage(g: Pans, done: Go): void {
  const { k, ctx } = g, late = yearOf(k) >= 1, knows = (n: string): boolean => k.shown.includes(n);
  interface Ware { id: string; icon: string; cost: number; show: boolean; own: boolean; note: () => string; buy: () => void }
  const list = (): Ware[] => [
    { id: 'tile', icon: 'i-tile', cost: TILE, show: true, own: k.f.black >= PANS, note: () => (k.f.black >= PANS ? g.text('b_tile3') : g.text('b_tile2', PANS - k.f.black)), buy: () => { k.f.black++; } },
    { id: 'short', icon: 'i-roof', cost: SHORT, show: knows('roof'), own: k.short >= 2 || k.long, note: () => g.text('b_short2', Math.min(3, 2 + k.short)), buy: () => { k.short++; } },
    { id: 'long', icon: 'roof2', cost: LONG, show: late && knows('roof'), own: k.long, note: () => g.text('b_long2'), buy: () => { k.long = true; } },
    { id: 'tofu', icon: 'i-tofu', cost: TOFU, show: late && knows('dump'), own: k.tofu, note: () => g.text('b_tofu2'), buy: () => { k.tofu = true; } },
    { id: 'store', icon: 'i-store', cost: STORE, show: late, own: k.store, note: () => g.text('b_store2'), buy: () => { k.store = true; } },
    { id: 'lamp', icon: 'i-lamp', cost: LAMP, show: late, own: k.lamp, note: () => g.text('b_lamp2'), buy: () => { k.lamp = true; } },
  ].filter((v) => v.show);
  paper(g, 1200, list().length > 3 ? 670 : 470, (s, close) => {
    const outer = s.sheet, rows = list().length > 3 ? 2 : 1, top = rows === 2 ? 286 : 180; let part = new Sheet(), warn = ''; outer.add(ctx.world.spawn({ x: 0, y: 0 })); const base = s.sheet; void base;
    const draw = (): void => {
      const at = s.where(); part.kill(); s.sheet = part = new Sheet(); outer.actors.push(...[]); s.print(-150, top, g.text('buyT'), 38, INK, 51, 720); s.pic('i-coin', 336, top, 51, 0.8); s.print(400, top, String(k.money), 36, INK, 51, 100); s.button(516, top, 110, 72, '', 51, 'close', () => { part.kill(); close(); }, { icon: 'i-close', back: true, first: true }); if (warn) { s.print(-150, top - 44, warn, 26, ROSE, 51, 700); }
      const l = list(); l.forEach((v, i) => { const n = Math.min(3, l.length), x = ((i % 3) - (rows === 2 ? 1 : (n - 1) / 2)) * 382, y = rows === 2 ? (i < 3 ? 104 : -170) : -30; s.plate(v.own ? 'pick' : 'card', x, y, 366, 256, 51); s.pic(v.icon, x - 128, y + 76, 52, v.icon === 'roof2' ? 0.26 : 1.1); s.text(x + 40, y + 78, g.text('b_' + v.id), 31, INK, 52, { width: 220, max: 2 }); s.text(x, y + 6, v.note(), 26, QUIET, 52, { width: 330, max: 2 });
        if (v.own) { s.pic('i-tick', x - 50, y - 78, 52, 0.8); s.print(x + 24, y - 78, g.text('have'), 28, INK, 52, 130); } else { const enough = k.money >= v.cost; s.button(x, y - 78, 230, 82, String(v.cost), 52, 'buy-' + v.id, () => { if (k.money < v.cost) { hear(ctx, 'nope', { volume: 0.4 }); warn = g.text('short', v.cost - k.money); draw(); return; } k.money -= v.cost; v.buy(); warn = ''; hear(ctx, 'build', { volume: 0.55 }); g.save(); draw(); }, { icon: 'i-coin', size: 34, look: enough ? 'primary' : 'dull' }); } }); s.sheet = outer; if (at) s.focus(at);
    }; draw();
  }, done);
}

/** The one who left the pans comes back for an hour. */
export function endPage(g: Pans, done: Go): void {
  const { k, ctx } = g, kept6 = k.f.gates.some((v, i) => v === [4, 6, 9, 13, 18, 19][i]), lines = [g.text('end1'), g.text(kept6 ? 'end2b' : 'end2'), g.text('end3'), g.text('end4', Math.round(k.kg), k.white)]; ctx.audio.music('year', { volume: 0.38, fade: 1 }); k.ended = true; ctx.platform.event('game_end', { white: k.white }); let n = 0;
  paper(g, 1100, 560, (s, close) => { const outer = s.sheet; let part = new Sheet(); const draw = (): void => { part.kill(); s.sheet = part = new Sheet(); const old = s.pic('p-old', -390, 40, 51, 1.15); if (n === 0) old.alpha = 0.55; if (n === 3) s.pic('heap0', -300, -110, 51.5, 1.3); s.text(130, 60, lines[n], 36, INK, 51, { width: 720, max: 5 }); next(s, -200, g.text(n < 3 ? 'next' : 'endgo'), () => { if (n < 3) { n++; draw(); } else { part.kill(); close(); } }); s.sheet = outer; }; draw(); }, done);
}
export type { Kept };
