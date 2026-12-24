// The Gear and Clock Shop, the title, the wall of clocks, a page of the ledger, tools, the empty board, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK, IVORY, RED } from './art';
import { easeBack, FAINT, L, Panel, Stage } from './kit';
import { showHelp } from './pieces';
import { figure } from './play';
import { canBuy, load, now, price, store, thisWeek, type Progress } from './progress';
import { CLOCKS, TASKS } from './rules';
import { hear, music } from './sounds';
import { CLOCK, ENDING, TASK, TOOLS } from './words';

const TRIO: Record<string, string[]> = { animals: ['bird', 'bear', 'sheep'], smiths: ['smith0', 'smith1', 'smith2'] };
/** A clock with its hands and figures, showing the real time. */
function clock(s: Stage, i: number, x: number, y: number, k: number, layer: number, live: boolean): Actor[] {
  const id = CLOCKS[i].id, out = [s.pic('case-' + i, x, y, layer, k)], cy = y + 8 * k; if (!live) return out;
  if (TRIO[id]) { const f = TRIO[id].map((n, j) => s.pic(`fig-${n}-ok`, x + (j - 1) * 30 * k, cy, layer + 2, 0.24 * k)); out.push(...f); s.each(() => { if (!f[0].alive) return; const t = Date.now() / 1000, n = id === 'animals' ? [10, 15, 12] : [6, 8, 16]; f.forEach((a, j) => { const u = t % n[j]; a.y = cy - 4 * k + (u < 0.5 ? Math.sin(u * 6.28) * 16 * k : 0); }); }); return out; }
  const hands = now(id).map((_, j) => { const a = s.pic('small', x, cy, layer + 1, k * (j ? 1.15 : 0.9)); if (j) a.alpha = 0.8; return a; }), f = s.pic(`fig-${id}-ok`, x, cy, layer + 2, 0.24 * k); out.push(...hands, f);
  s.each(() => { if (!f.alive) return; now(id).forEach((t, j) => { hands[j].angle = -t * 360; if (!j) { f.x = x + Math.sin(t * 6.2832) * 36 * k; f.y = cy + Math.cos(t * 6.2832) * 36 * k; } }); }); return out;
}
/** Gears that turn together, for the title. */
function train(s: Stage, layer: number): void {
  const t = 3.4, teeth = [54, 18, 40, 24, 60], at: [number, number][] = [[395, 175]], way = [215, 250, 320, 20], list = [s.ctx.world.spawn({ x: 395, y: 175, layer: layer, image: s.art.gear(54, t) })];
  way.forEach((w, i) => { const d = (teeth[i] + teeth[i + 1]) * t, a = w * Math.PI / 180; at.push([at[i][0] + Math.cos(a) * d, at[i][1] + Math.sin(a) * d]); list.push(s.ctx.world.spawn({ x: at[i + 1][0], y: at[i + 1][1], layer: layer, image: s.art.gear(teeth[i + 1], t) })); });
  list.forEach((a, i) => { s.pic('under', a.x + 6, a.y - 10, layer - 1, teeth[i] * t / 84); s.pic('gleam', a.x, a.y, layer + 1, teeth[i] * t / 100); s.pic('shaft', a.x, a.y, layer + 2, 0.8); });
  let turn = 0; s.each((dt) => { turn += dt * 9; let a = turn; list[0].angle = a; way.forEach((w, i) => { const b = teeth[i + 1]; a = w + 180 - 180 / b + (w - a) * teeth[i] / b; list[i + 1].angle = a; }); });
}
export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), old = p.done > 0; s.menu = true; s.first = 'start'; music(ctx); s.pic('bench', 0, 0, L.back); train(s, L.gear);
  const lines = s.say('title').split('\n'), z = Math.min(150, 690 / Math.max(...lines.map((l) => s.wide(l)))); lines.forEach((l, i) => { const a = s.sign(-300, 235 - i * z * 1.02, l, z, i ? '#f3d489' : IVORY, L.hud, '#2a150a'); void s.run(0.5, (k) => { a.scaleX = a.scaleY = 0.9 + 0.1 * easeBack(k); a.alpha = k; }, i * 0.2); });
  const sub = s.say('subtitle'), w = Math.min(34, 620 / s.wide(sub)); s.sheet(-300, -68, 680, 72, L.hud); s.text(-300, -66, sub, w, INK, L.hud + 1);
  s.button(-300, -188, 520, 112, s.say(old ? 'shop' : 'start'), 'red', L.hud, 'start', () => old ? ctx.goto('wall', {}) : ctx.goto('play', { clock: 0 })); s.button(-300, -312, 360, 92, s.say('help'), 'green', L.hud, 'help', () => showHelp(s, () => { s.first = 'start'; }));
  const friends = ['frog', 'snail', 'bear'].map((n, i) => s.pic(`fig-${n}-ok`, 330 + i * 130, -300, L.hud, 0.62)); s.each(() => friends.forEach((a, i) => { a.angle = Math.sin(ctx.time.now * 1.6 + i * 1.3) * 5; }));
}
const purse = (s: Stage, p: Progress, x: number, y: number, layer = L.hud): Actor[] => [s.sheet(x, y, 190, 72, layer), s.pic('coin', x - 54, y, layer + 1, 0.9), s.sign(x + 26, y + 2, String(p.coins), 44, INK, layer + 1)];

/** The wall: sixteen places, and every repaired clock shows the real time. */
export function wallScene(ctx: Ctx, data?: { fresh?: number; page?: number }): void {
  const s = new Stage(ctx), p = load(ctx), end = p.done > 15, to = Math.min(15, p.done); s.menu = true; s.first = 'nextOne'; music(ctx); s.pic('wall', 0, 0, L.back);
  s.button(-632, 336, 88, 84, '', 'wood', L.hud, 'back', () => ctx.goto('title'), 'i-back'); const w = s.say(end ? 'realTime' : 'fixed', p.done); s.sheet(-90, 336, 700, 72, L.hud); s.text(-90, 338, w, Math.min(36, 640 / s.wide(w)), INK, L.hud + 1); purse(s, p, 580, 336);
  for (let i = 0; i < 16; i++) {
    const x = (i % 8 - 3.5) * 170, y = i < 8 ? 178 : -38; if (i >= p.done) { const a = s.pic('hook', x, y, L.plate, 0.9); a.alpha = i === p.done ? 1 : 0.55; continue; }
    const all = clock(s, i, x, y, 0.94, L.plate + 1, true); s.tappable([all[0]], 'c' + i, 150, 176, () => page(i)); if (data?.fresh === i) { all.forEach((a) => { const u = a.y, z = a.scaleX; void s.run(0.5, (k) => { a.scaleX = a.scaleY = z * easeBack(k); if (a !== all[all.length - 1]) a.y = u + 60 * (1 - k); }); }); void s.wait(0.5).then(() => { hear(ctx, 'chime'); s.fx.burst({ image: s.art.need('spark'), count: 14, speed: [90, 260], life: [0.4, 0.8], size: [36, 8] }, x, y); }); }
  }
  const page = (i: number): void => { const q = new Panel(s, 1060, 620, s.pick(CLOCK[i][0])), on = L.panel + 1; hear(ctx, 'page'); q.add(...clock(s, i, -360, 40, 1.75, on, true)); q.add(s.sheet(130, 118, 660, 130, on, '#fbf3da'), s.text(130, 120, s.fold(s.pick(CLOCK[i][3]), 34, 600), 34, '#22506a', on + 4)); q.add(s.text(130, -20, s.fold(s.pick(CLOCK[i][4]), 34, 620), 34, INK, on)); if (p.clean.includes(i)) { const c = s.say('counted'); q.add(s.text(130, -110, c, Math.min(30, 620 / s.wide(c)), '#4d6b3c', on)); } s.first = 'ok'; q.button(-10, -222, 480, 96, s.say('again'), 'wood', 'again', () => { ctx.platform.mayLeave(false); ctx.goto('play', { clock: i }); }); q.button(370, -222, 220, 96, s.say('ok'), 'red', 'ok', () => { q.close(); ctx.platform.mayLeave(false); s.first = 'c' + i; }); };
  const list: [string, string, () => void][] = []; if (!end) list.push(['nextOne', 'red', () => ctx.goto('play', { clock: to })]); else { list.push(['board', 'green', () => ctx.goto('tasks')]); list.push(['weekly', 'red', () => ctx.goto('play', { week: true })]); s.first = 'weekly'; }
  if (p.done > 0) list.push(['tools', 'wood', () => ctx.goto('tools')]); if (end) list.push(['close', 'blue', () => ctx.goto('end')]);
  if (!end) { const c = CLOCKS[to], nm = s.pick(CLOCK[to][0]); s.sheet(-330, -290, 660, 116, L.hud); const f = s.pic(`fig-${figure(c.id)}-ok`, -580, -286, L.hud + 1, 0.56); s.each(() => { f.angle = Math.sin(ctx.time.now * 2) * 6; }); const e = s.say('nextOne'); s.text(-270, -266, e, 28, FAINT, L.hud + 1); s.text(-270, -308, nm, Math.min(38, 480 / s.wide(nm)), RED, L.hud + 1); }
  const n = list.length, bw = end ? 310 : 300; list.forEach(([k, kind, fn], i) => { const x = end ? (i - (n - 1) / 2) * 334 : n > 1 ? 200 + i * 326 : 300; s.button(x, -290, bw, 100, s.say(k === 'nextOne' ? 'repair' : k), kind, L.hud, k, fn); if (k === 'tools' && canBuy(p)) { const a = s.pic('coin', x + bw / 2 - 8, -244, L.hud + 3, 0.8); s.each(() => { a.angle = Math.sin(ctx.time.now * 2) * 12; }); } if (k === 'weekly' && p.week === thisWeek()) s.pic('tick', x + bw / 2 - 10, -244, L.hud + 3, 1); });
}
export function toolsScene(ctx: Ctx, data?: { got?: number }): void {
  const s = new Stage(ctx), p = load(ctx), c = price(p); s.menu = true; s.first = data?.got === undefined ? 'back' : 't' + data.got; music(ctx); s.pic('bench', 0, 0, L.back); s.button(-632, 336, 88, 84, '', 'wood', L.hud, 'back', () => ctx.goto('wall', {}), 'i-back'); s.sheet(-90, 336, 500, 76, L.hud); s.sign(-90, 340, s.say('tools'), 46, RED, L.hud + 1); purse(s, p, 580, 336); if (data?.got !== undefined) hear(ctx, 'buy');
  TOOLS.forEach(([name, one, two], i) => {
    const x = (i % 2 ? 1 : -1) * 335, y = i < 2 ? 130 : -180, v = p.tools[i], full = v > 1, nm = s.pick(name), k = Math.min(44, 380 / s.wide(nm)); s.sheet(x, y, 640, 280, L.plate); s.pic('tool-' + i, x - 215, y + 20, L.plate + 1, 1.35); s.sign(x + 90, y + 92, nm, k, RED, L.plate + 1);
    for (let j = 0; j < 2; j++) { const a = ctx.world.spawn({ x: x - 232 + j * 34, y: y - 100, layer: L.plate + 1, shape: { kind: 'circle', radius: 11, color: j < v ? '#c9962f' : '#cdb98e' } }); void a; } s.text(x + 90, y + 22, s.fold(s.pick(full || v === 1 ? two : one), 28, 390), 28, INK, L.plate + 1);
    if (full) { const w = s.say('full'); s.text(x + 90, y - 84, w, 34, '#4d6b3c', L.plate + 1); } else s.button(x + 90, y - 84, 260, 88, String(c), p.coins >= c ? 'red' : 'off', L.plate + 1, 't' + i, () => { if (p.coins < c) { hear(ctx, 'nope'); return; } p.coins -= c; p.tools[i]++; store(ctx, p); ctx.platform.event('upgrade', { tool: i, level: p.tools[i] }); ctx.goto('tools', { got: i }); }, 'coin');
  });
}
/** Ten wishes for the empty board. */
export function tasksScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = 't0'; music(ctx); s.pic('wall', 0, 0, L.back); s.button(-632, 336, 88, 84, '', 'wood', L.hud, 'back', () => ctx.goto('wall', {}), 'i-back'); const w = s.say('tasks'); s.sheet(0, 336, 840, 76, L.hud); s.text(0, 338, w, Math.min(40, 780 / s.wide(w)), RED, L.hud + 1);
  TASKS.forEach((t, i) => { const x = (i % 2 ? 1 : -1) * 338, y = 222 - Math.floor(i / 2) * 120, nm = s.pick(TASK[i]), a = s.sheet(x, y, 652, 106, L.plate); s.text(x - 60, y + 20, nm, Math.min(32, 480 / s.wide(nm)), INK, L.plate + 1); s.pic('key', x - 142, y - 24, L.plate + 1, 0.26); s.sign(x - 60, y - 24, `${t.main}  :  ${t.hand}`, 34, RED, L.plate + 1); if (p.tasks.includes(i)) s.pic('tick', x + 262, y, L.plate + 1, 1.2); s.tappable([a], 't' + i, 652, 106, () => ctx.goto('play', { task: i })); });
}
export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), first = !p.ended; s.menu = true; p.ended = true; store(ctx, p); music(ctx); s.pic('wall', 0, 0, L.back); for (let i = 0; i < 16; i++) { const all = clock(s, i, (i % 8 - 3.5) * 170, i < 8 ? 210 : -6, 0.94, L.plate + 1, true); all.forEach((a) => { a.alpha = 0; void s.run(0.4, (k) => { a.alpha = k; }, 0.3 + i * 0.16); }); void s.wait(0.3 + i * 0.16).then(() => hear(ctx, 'ding', { volume: 0.3, rate: 0.7 + i * 0.04 })); }
  s.sheet(-150, -254, 980, 226, L.hud); ENDING.forEach((q, i) => { const w = s.pick(q), a = s.text(-150, -190 - i * 62, w, Math.min(38, 900 / s.wide(w)), i === 2 ? RED : INK, L.hud + 1); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 3 + i * 1.4); });
  void s.wait(7).then(() => { hear(ctx, 'all', { volume: 0.7 }); s.first = 'end'; s.button(520, -254, 260, 108, s.say('close'), 'red', L.hud, 'end', () => ctx.goto(first ? 'wall' : 'title', {})); }); ctx.platform.event('game_end', { clean: p.clean.length });
}
