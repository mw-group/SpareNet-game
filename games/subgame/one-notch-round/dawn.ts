// One Notch Round: the first light, what is left on the plate, who did the work.
import type { Actor } from '../../../engine/api/core';
import { CREAM, FAINT, GREEN, INK, PAPER, RED, T_COLOR } from './art';
import { easeBack, L, Panel, type Stage } from './kit';
import { CAKES, type Night, type Tower } from './night';
import { area, ground, type Go, type Ring } from './play';
import { earn, GUESTS, load, store, type Seats } from './progress';
import { hear, music } from './sounds';
import { DAWN, LOSE, PEOPLE, SWEETS, T_NAME, type Line } from './words';

export function dawn(s: Stage, d: { go: Go; night: Night; seats: Seats; ring: Ring }): void {
  const { ctx } = s, { go, night: n, seats } = d, p = load(ctx), k = go.k, won = n.cakes > 0, story = !go.mode && k === p.done, solo = !go.mode || go.mode === 'again'; let sweet = -1, got = 0, hint = '', light: Actor[] = [];
  if (won) { light = ground(s, 'day-' + area(k), L.back + 1); for (const a of light) { a.alpha = 0; void s.run(1.1, (q) => { a.alpha = q; }); } music(ctx, 'day', 0.35); } hear(ctx, won ? 'win' : 'lost');
  p.nights += solo && won ? 1 : 0; p.turns += n.turns; p.caught += n.next - (CAKES - n.cakes);
  if (solo) {
    // The most worn out seat of three lost nights is named.
    if (!won) { p.lost[k] = (p.lost[k] ?? 0) + 1; if (p.lost[k] >= 3) { let low = -1; seats.forEach((t, i) => { if (t && (low < 0 || n.hits[i] < n.hits[low])) low = i; }); if (low >= 0) hint = s.say('hint', s.pick(T_NAME[seats[low] as Tower])); } }
    if (story || !won && k === p.done) got = earn(k, n.cakes); else if (won) got = Math.max(0, n.cakes - (p.best[k] ?? 0)) * 2;
    p.wood += got; if (won) p.best[k] = Math.max(p.best[k] ?? 0, n.cakes); if (story && won) { p.done++; if (p.done % 3 === 0 && p.done <= 18) sweet = p.done / 3 - 1; }
  } else if (go.mode === 'guest') p.guest[go.guest ?? 0] = Math.max(p.guest[go.guest ?? 0] ?? 0, n.cakes);
  store(ctx, p); ctx.platform.event(won ? 'level_complete' : 'level_fail', { level: k + 1, left: n.cakes, turns: n.turns, mode: go.mode ?? 'story' });
  if (go.mode === 'duo' && go.duo) { const duo = { ...go.duo, left: [...go.duo.left, n.cakes] }; void s.wait(1.5).then(() => ctx.goto('score', { duo: duo })); return; }
  void s.wait(won ? 1.2 : 0.5).then(() => {
    const at = L.panel + 1, last = story && won && p.done >= 20, H = 1180, q = new Panel(s, 660, H, ''), w = s.say(won ? n.cakes === CAKES ? 'all' : 'won' : 'lost'), fold = s.fold(w, 50, 560), lines = fold.split('\n').length; s.first = 'go';
    q.add(s.sign(0, 500, fold, lines > 1 ? 44 : Math.min(54, 570 / s.wide(w)), won ? GREEN : RED, at));
    for (let i = 0; i < CAKES; i++) { const c = s.pic('cake', (i - 4.5) * 56, 400, at, 1.15); q.add(c); if (i < n.cakes) { c.scaleX = c.scaleY = 0; void s.run(0.25, (e) => { if (c.alive) c.scaleX = c.scaleY = 1.15 * easeBack(e); }, 0.1 + i * 0.07); } else { c.alpha = 0.22; } }
    q.text(0, 342, s.say('cakes', n.cakes), 28); let y = 262;
    if (got) { const m = s.say('wood', got); q.add(s.sheet(0, y, 330, 76, at, '#e6c99a'), s.pic('wood', -105, y, at + 1, 1), s.sign(34, y + 1, m, Math.min(38, 200 / s.wide(m)), INK, at + 1)); void s.wait(0.9).then(() => hear(ctx, 'coin')); y -= 88; }
    // Bars: who hit how much.
    q.text(0, y, s.say('worked'), 26, 'center', FAINT); const own = seats.map((t, i) => [t, n.hits[i]] as [Tower | null, number]).filter((e) => e[0]), top = Math.max(1, ...own.map((e) => e[1])), g = Math.min(110, 590 / own.length); const low = y - 128; own.forEach(([t, v], i) => { const x = (i - (own.length - 1) / 2) * g, h = 12 + 92 * v / top, a = ctx.world.spawn({ x: x, y: low + h / 2, layer: at, shape: { kind: 'rect', width: g * 0.5, height: h, color: T_COLOR[t as Tower], radius: 8 } }), c = s.pic('t-' + t, x, y - 168, at + 1, Math.min(0.72, g / 116)); q.add(a, c); void s.run(0.5, (e) => { if (a.alive) { a.scaleY = Math.max(0.02, e); a.y = low + h * e / 2; } }, 0.3); }); y -= 282;
    if (sweet >= 0) { hear(ctx, 'open'); const nm = s.pick(SWEETS[sweet].name); q.add(s.sheet(0, y, 580, 132, at, '#ffe3b8'), s.pic('w-' + sweet, -210, y, at + 1, 1), s.text(50, y + 30, s.say('sweet'), 26, FAINT, at + 1), s.sign(50, y - 20, nm, Math.min(40, 360 / s.wide(nm)), RED, at + 1)); y -= 150; }
    const talk: [number, Line] = won ? DAWN[k] : LOSE[(p.lost[k] ?? 1) % LOSE.length], who = hint ? 4 : talk[0]; q.add(s.sheet(0, y, 580, 148, at, '#ffffff'), s.pic('p-' + PEOPLE[who], -212, y - 4, at + 1, 0.8), s.text(66, y, s.fold(hint || s.pick(talk[1]), 28, 380), 28, INK, at + 1));
    if (go.mode === 'guest') { const m = GUESTS[go.guest ?? 0], ok = n.cakes >= m.keep; q.button(0, -400, 480, 118, s.say(ok ? 'others' : 'hold'), 'red', 'go', () => ok ? ctx.goto('others') : ctx.goto('night', go)); q.button(0, -520, 380, 84, s.say(ok ? 'hold' : 'others'), 'wood', 'other', () => ok ? ctx.goto('night', go) : ctx.goto('others')); return; }
    if (won) { q.button(0, -400, 500, 118, s.say(last ? 'end' : go.mode ? 'town' : 'next'), 'red', 'go', () => ctx.goto(last ? 'end' : go.mode ? 'town' : 'day')); q.button(0, -520, 380, 84, s.say('hold'), 'wood', 'other', () => ctx.goto('night', { k: k, mode: 'again' })); }
    else { q.button(0, -400, 500, 118, s.say('again'), 'red', 'go', () => ctx.goto('night', go)); q.button(0, -520, 420, 84, s.say('seatsAgain'), 'wood', 'other', () => ctx.goto('day', go.mode ? go : undefined)); }
  });
  void PAPER; void CREAM;
}
