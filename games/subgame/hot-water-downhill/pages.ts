// The title, the calendar of thirty chimes, and the end on the mountain.
import type { Ctx } from '../../../engine/api/core';
import { clear, CREAM, INK } from './art';
import { Sheet, Stage } from './kit';
import { DAYS } from './rules';
import { hear } from './sounds';
import { benches, earned, has, keep, kept, purse, started, TUNE, type Kept } from './store';
import { say, W } from './words';

const maker = (ctx: Ctx, music: string): { s: Stage; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); ctx.audio.music(music, { volume: 0.32, fade: 1.2 }); return { s: s, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };
/** Slow steam over one place. */
function breath(ctx: Ctx, s: Stage, x: number, y: number, z: number, layer: number): void { const l = [0, 1, 2, 3].map((i) => s.pic('steam' + i, x, y, layer, z)); ctx.world.spawn({ x: 0, y: 0, update: () => { l.forEach((a, i) => { if (!a.alive) return; const ph = (ctx.time.now * 0.13 + i / 4) % 1; a.alpha = Math.sin(ph * Math.PI) * 0.9; a.y = y + 150 * z * ph; a.x = x + Math.sin(ctx.time.now * 0.4 + i * 2) * 14 * z + (i - 1.5) * 20 * z; a.scaleX = 0.8 + 0.4 * ph; }); } }); }

export function titleScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'title'), on = started(ctx) && (k.day > 0 || !!k.now?.moves.length), day = Math.min(30, k.day + 1); clear(ctx, 'title'); s.pic('title', 0, 0, 0); breath(ctx, s, 0, -230, 1.7, 1); ctx.audio.loop('wind', { volume: 0.06 });
  s.print(0, 520, t('title'), s.lang === 0 ? 66 : 98, CREAM, 6, 640, INK); s.plate('chip', 0, 426, 660, 92, 5); s.text(0, 426, t('intro'), 27, CREAM, 6, { width: 630, max: 2 }); const last = k.day >= 30;
  s.button(0, -494, 460, 112, on ? (last ? t('days') : t('on', day)) : t('start'), 6, 'start', () => ctx.goto(last ? (k.ended ? 'days' : 'end') : 'town', last ? undefined : k.day), { look: 'primary', first: true, size: 44 }); if (on && !last) s.button(0, -592, 340, 78, t('days'), 6, 'days', () => ctx.goto('days'), { icon: 'i-days', size: 30 });
  const flakes = Array.from({ length: 40 }, (_v, i) => { const a = s.pic('flake', ((i * 223) % 980) - 490, ((i * 331) % 1700) - 850, 4, 0.5 + (i % 4) * 0.2); a.alpha = 0.85; return a; }); ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => flakes.forEach((a, i) => { a.y -= dt * (34 + (i % 5) * 9); a.x += Math.sin(ctx.time.now * 0.5 + i) * dt * 14; if (a.y < -850) a.y += 1700; }) });
}

/** Thirty chimes, one for every day on which nobody was left out; touch a day to do it again. */
export function daysScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'title'), n = k.full.filter(Boolean).length; clear(ctx, 'town4'); s.pic('town4', 0, 0, 0); s.box(0, 0, 2200, 2400, '#17243c', 1).alpha = 0.8; s.print(0, 586, t('cal'), 50, CREAM, 5, 420); s.button(-296, 586, 108, 80, '', 5, 'back', () => ctx.goto('title'), { icon: 'i-undo', back: true });
  s.text(0, 520, t('chimes', n), 30, '#ffd9a0', 5, { width: 660 }); s.text(0, 480, t('total', earned(k)), 27, CREAM, 5, { width: 660 }); const hang: ReturnType<Stage['pic']>[] = [];
  for (let i = 0; i < 30; i++) { const x = ((i % 5) - 2) * 138, y = 390 - Math.floor(i / 5) * 146, open = i <= Math.min(29, k.day); const c = s.pic(k.full[i] ? 'chime' : 'chimeNo', x, y + 18, 6, 0.82); if (!open) c.alpha = 0.4; hang.push(c); if (open) { const b = s.plate(i === k.day ? 'pick' : 'slip', x, y - 2, 126, 134, 5), w = s.print(x + 40, y - 46, String(i + 1), 27, INK, 6, 44); s.press([b, w, c], 126, 134, 'day' + (i + 1), () => ctx.goto('town', i), { first: i === Math.min(29, k.day) }); } else { s.print(x + 40, y - 46, String(i + 1), 26, '#8fa6bb', 6, 44); } }
  let playing = false; if (n > 1) s.button(k.day >= 30 ? -150 : 0, -520, 280, 92, t('listen'), 5, 'listen', () => { if (playing) return; playing = true; let q = 0; k.full.forEach((on, i) => { if (!on) return; const c = hang[i]; ctx.time.after(0.34 * q++, () => { hear(ctx, 'chime', { volume: 0.5, rate: 2 ** (TUNE[i] / 12) }); void s.run(1.2, (v) => { c.angle = 11 * Math.sin(v * 8) * (1 - v); }); }); }); ctx.time.after(0.34 * q + 0.6, () => { playing = false; }); }, { icon: 'i-chime', size: 32 });
  if (k.day >= 30) { s.button(150, -520, 280, 92, t('endgo'), 5, 'end', () => ctx.goto('end'), { size: 27 }); const b = benches(k); s.text(0, -602, t('purse', Math.max(0, purse(k)), b), 26, CREAM, 5, { width: 660, max: 1 }); } void has; void DAYS;
}

/** The second spring. */
export function endScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'end'); if (k.day < 30) { ctx.goto('town', k.day); return; } clear(ctx, 'town5'); s.pic('town5', 0, 0, 0); s.box(0, 0, 2200, 2400, '#17243c', 1).alpha = 0.35; const m = s.pic('monkeys', 0, -40, 3, 1.5); m.alpha = 0; breath(ctx, s, 0, 60, 1.6, 4); s.pic('bridge', 0, -330, 2.5, 1.5); if (!k.ended) { k.ended = true; keep(ctx, k); ctx.platform.event('game_end', { chimes: k.full.filter(Boolean).length }); }
  for (let i = 0; i < benches(k); i++) s.pic('bench', -255 + (i % 4) * 170, -416 - Math.floor(i / 4) * 66, 2.6 + Math.floor(i / 4) * 0.1, 0.9); let n = 0, part = new Sheet(); const outer = s.sheet, draw = (): void => { part.kill(); s.sheet = part = new Sheet(); s.plate('card', 0, 390, 660, 250, 20); s.text(0, 390, t('end' + (n + 1)), 34, INK, 21, { width: 590, max: 5 }); if (n === 2) void s.run(1.4, (q) => { m.alpha = q; }); s.button(0, -580, 340, 98, n < 2 ? '' : t('endgo'), 20, 'go', () => { if (n < 2) { n++; hear(ctx, 'paper', { volume: 0.4 }); draw(); } else ctx.goto('days'); }, { look: 'primary', first: true, size: 32, icon: n < 2 ? 'i-goL' : undefined }); s.sheet = outer; }; draw();
}
