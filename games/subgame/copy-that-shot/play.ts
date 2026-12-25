// A match: against a neighbour or against a friend at the same machine. Who calls, who copies, five lines.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { AT, Court, off, type Swipe } from './court';
import { choose, fit, Plate, swipe, why } from './hand';
import { CREAM, easeOut, Heap, INK, lengthOf, LIT, NIGHT, PAPER, Stage, Z } from './kit';
import { apply, bell, call, code, dice, fresh, handOf, LESSONS, LINES, prize, RIVALS, room, shotOf, thrower, type Hand, type Shot } from './rules';
import { hear, radio } from './sounds';
import { load, once, save } from './state';
import { NAMES, SAY, STYLE } from './words';

export const CHALK = ['stroke', 'stroke-y', 'stroke-b'];
export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), d = (data ?? {}) as { n?: number; duo?: boolean }, duo = !!d.duo, n = d.n ?? Math.min(15, g.at), r = RIVALS[n], rnd = dice(Date.now() % 1e6), c = new Court(s, [16, duo ? 17 : n], [g.ball, duo ? 1 : 0]), lesson = !duo && n === 0 && g.at === 0 && !g.told.includes('taught'); ctx.platform.mayLeave(true);
  const all = [true, true, true, true, true, true], hands: [Hand, Hand] = [{ learned: duo ? all : g.learned, fear: -1, fearBy: 1, best: -1 }, duo ? { learned: all, fear: -1, fearBy: 1, best: -1 } : handOf(r)], names = duo ? [s.say('p1'), s.say('p2')] : [s.say('p1'), s.line(NAMES[n])], m = fresh(lesson ? 1 : (g.first as 0 | 1)); if (!lesson) { g.first = 1 - g.first; save(ctx); }
  const mus = radio(ctx), plate = new Plate(s, -596); let gone = false, last = 0, showed = false; const leave = (to: string, q?: unknown): void => { gone = true; mus.stop(); ctx.goto(to, q); };
  // ───────── the top: two heads, two times five lines ─────────
  const face = (i: 0 | 1, f: string): void => { heads[i].setImage(ready(ctx, `h${c.who[i]}-${f}`)); }, rows: Actor[][] = [[], []], heads: Actor[] = []; const turnMark = [0, 1].map((i) => { const x = i ? 184 : -184, p = s.panel(x, 566, 340, 104, Z.hud, NIGHT); heads.push(pic(ctx, `h${c.who[i]}-plain`, i ? 306 : -306, 566, Z.hud + 2, 0.62)); const nz = fit(names[i], 25, 220); s.text(i ? 154 : -154, 594, names[i], nz, CREAM, Z.hud + 2); return p; }); for (const i of [0, 1]) for (let k = 0; k < LINES; k++) { const q = s.box((i ? 154 : -154) + (k - 2) * 44, 548, 5, 40, '#20242f', Z.hud + 1, 2); q.alpha = 0.3; } void turnMark;
  const lamp = s.box(0, 508, 330, 9, '#f3b52f', Z.hud + 3, 4), turn = (i: 0 | 1): void => { const x = i ? 184 : -184, x0 = lamp.x; void s.run(0.25, (k) => { lamp.x = x0 + (x - x0) * easeOut(k); }); }; lamp.x = m.turn ? 184 : -184;
  const stroke = async (i: 0 | 1): Promise<void> => { const k = m.lines[i] - 1, a = pic(ctx, i ? CHALK[g.chalk] : 'stroke-r', (i ? 154 : -154) + (k - 2) * 44, 550, Z.hud + 4, 0.56); rows[i].push(a); hear(ctx, 'stroke', { volume: 0.7, rate: k === 4 ? 0.7 : 1 }); await s.run(k === 4 ? 0.8 : 0.35, (q) => { a.scaleY = q; }); };
  s.onBack = () => { if (m.over || s.deep) return; void s.ask(s.say('leave'), s.say('leaveN'), [s.say('stay'), s.say('yes')], 0).then((q) => { if (q === 1) leave(duo ? 'title' : 'lane'); }); }; s.button({ x: -318, y: 470, w: 74, h: 62, label: '<', size: 36, layer: Z.hud, tag: 'back', go: () => s.onBack?.() });
  const bubble = (i: 0 | 1, t: string): void => { const a = c.person[i], z = fit(t, 28, 420), wide = lengthOf(t, z) + 48, x = Math.max(-340 + wide / 2, Math.min(340 - wide / 2, a.x)), y = a.y + 210 * a.scaleY + 34, p = s.panel(x, y, wide, 56, Z.hud + 2, LIT), q = s.text(x, y + 1, t, z, INK, Z.hud + 4); void s.wait(2.4).then(() => { p.kill(); q.kill(); }); };
  const talk = (i: 0 | 1, lost: boolean): void => { if (duo || i !== 1) return; const l = SAY[n], t = l.length > 2 ? (lost ? l[0] : l[1 + Math.floor(rnd() * 2)]) : l[lost ? 0 : 1]; bubble(1, s.line(t)); };
  // ───────── one throw ─────────
  const human = (i: 0 | 1): boolean => duo || i === 0, rnd2 = (): number => bell(rnd); let learnt = lesson ? 0 : 9;
  const auto = (i: 0 | 1, shot: Shot, force?: number): Swipe => { const free = room(shot, hands[i]), e = force === undefined ? Math.abs(rnd2()) * r.steady : free * force, a = rnd() * Math.PI * 2; if (force !== undefined && force > 1 && shot.style === 4) return { side: 0.1 * e, power: -e }; return { side: Math.cos(a) * e, power: Math.sin(a) * e }; };
  const tip = (shot: Shot): string => (shot.style === 1 ? 'bankN' : shot.style === 2 ? 'sway' : shot.style === 3 ? 'bend' : shot.style === 4 ? 'over' : shot.style === 5 ? 'sitN' : 'swipe');
  const doThrow = async (i: 0 | 1, shot: Shot, force?: number): Promise<[boolean, Swipe]> => {
    const j = (1 - i) as 0 | 1, copying = !!m.copying; turn(i); const scared = !duo && i === 1 && shot.style === r.fear; c.aside(j, shot.spot); c.ready(i, shot.spot, shot.style); let w: Swipe, sway = 0;
    if (human(i)) { const first = shot.style === 0 ? !g.told.includes('swiped') : !g.told.includes('t' + shot.style); plate.say(duo && !copying ? s.say('who', names[i]) : first ? (ctx.input.device === 'keys' && shot.style === 0 && !matchTouch() ? s.say('swipe') : s.say(tip(shot))) : copying ? s.say('copy') : `${s.say('sp' + shot.spot)} · ${s.say(STYLE[shot.style])}`); const q = await swipe(s, c, i, shot, { side: g.side, ball: c.balls[i], teach: first && shot.style === 0, stop: () => gone }); if (first) once(ctx, g, shot.style === 0 ? 'swiped' : 't' + shot.style); w = q.w; sway = q.sway; plate.say(''); }
    else { if (scared) { c.stand(1, AT[shot.spot][0], AT[shot.spot][1], 'sag'); c.ball.alpha = 0; await s.wait(0.9); c.ready(1, shot.spot, shot.style); } await s.wait(copying ? 0.45 : 0.7); w = auto(i, shot, force); }
    const hit = await c.fly(i, shot.spot, shot.style, w, room(shot, hands[i]), sway); return [hit, w];
  };
  const matchTouch = (): boolean => ctx.input.device === 'touch';
  const note = async (t: string, hold: number, f = PAPER): Promise<void> => { plate.say(t, f); await s.wait(hold); plate.say(''); };
  // ───────── the match ─────────
  const run = async (): Promise<void> => {
    await s.wait(0.3);
    while (!m.over && !gone) {
      const i = thrower(m), j = (1 - i) as 0 | 1; let shot: Shot, force: number | undefined;
      if (m.copying) shot = m.copying;
      else {
        turn(i); c.aside(j, last); c.rest(); c.stand(i, AT[last][0], AT[last][1], human(i) ? 'watch' : 'watch');
        if (human(i)) { const only = learnt === 1 ? { spots: [0, 1, 2], styles: [0, 1, 4] } : undefined, title = learnt === 1 ? s.say('pick') : duo ? s.say('who', names[i]) : s.say('yours'); if (!lesson && !showed && m.gone.some(Boolean) && once(ctx, g, 'used')) { showed = true; await note(s.say('used'), 2.2, LIT); } shot = await choose(s, c, last, { gone: m.gone, learned: hands[i].learned, title: title, ...(only ? { only: only } : {}), ...(!duo && g.fears[n] ? { fear: r.fear } : {}), stop: () => gone }); if (learnt === 1) learnt = 2; last = shot.spot; }
        else { if (learnt === 0) shot = { spot: 0, style: 0 }; else shot = call(m, hands[1], r.steady, hands[0], 0.68, r.wit, rnd); last = shot.spot; if (learnt === 0) force = 0.4; plate.say(`${s.say('theirs', names[1])} ${s.say('sp' + shot.spot)} · ${s.say(STYLE[shot.style])}`); await s.wait(0.6); }
      }
      if (learnt === 2 && i === 1 && shot.style === 4) force = 1.7; const copying = !!m.copying; if (copying && human(i)) plate.say(s.say('copy')); const [hit, w] = await doThrow(i, shot, force); if (gone) return; if (learnt === 0 && i === 0) learnt = 1; if (i === 0 && !duo) { g.tried[shot.style]++; if (hit) g.hit[shot.style]++; }
      const res = apply(m, shot, hit); if (!hit && human(i)) s.float(0, 200, why(s, shot.style, w), 44, CREAM, 0.7);
      if (res === 'made') { c.look(i, 'glad'); face(i, 'glad'); hear(ctx, 'made', { volume: 0.4 }); talk(i, false); const watch = c.person[j]; if (!duo && j === 1 && shot.style === r.fear) { c.look(1, 'sag'); face(1, 'down'); if (!g.fears[n]) { g.fears[n] = true; save(ctx); await note(once(ctx, g, 'fear') ? s.say('fear') : s.say('fearN', s.say(STYLE[r.fear])), 2.2, LIT); } } else c.look(j, 'oh'); void watch; await note(human(j) ? s.say('copy') : s.say('theyCopy'), 0.8, LIT); }
      else if (res === 'lost') { c.look(i, 'oh'); await note(s.say('missed'), once(ctx, g, 'missed') ? 1.8 : 0.9); }
      else if (res === 'copied') { c.look(i, 'glad'); hear(ctx, 'made', { volume: 0.3, rate: 0.9 }); await note(s.say('copied'), 0.7); }
      else { hear(ctx, 'ohno', { volume: 0.5 }); c.look(i, i === 1 && !duo ? 'sag' : 'oh'); face(i, 'down'); face(j, 'glad'); c.look(j, 'glad'); talk(i, true); if (!duo && i === 1) { if (!g.grid[code(shot)]) { g.grid[code(shot)] = true; save(ctx); hear(ctx, 'grid', { volume: 0.4 }); } } await stroke(i); if (Math.max(...m.lines) === 4) { mus.tense(true); if (once(ctx, g, 'four')) await note(s.say('four'), 1.4, LIT); } await s.wait(0.5); }
      face(0, 'plain'); face(1, 'plain'); if (lesson && m.lines[1] >= 2) once(ctx, g, 'taught');
    }
    if (!gone) finish();
  };
  // ───────── the end ─────────
  const finish = (): void => {
    mus.stop(); const won = m.lines[0] < m.lines[1], loser: 0 | 1 = won ? 1 : 0; hear(ctx, won || duo ? 'won' : 'lost', { volume: 0.6 }); const money = duo ? 0 : prize(n, won); let boxNow = false; if (!duo) { g.money += money; if (won) { g.wins[n]++; if (n === g.at) g.at = Math.min(16, g.at + 1); } once(ctx, g, 'taught'); if (!g.box && g.grid.every(Boolean)) { g.box = boxNow = true; g.chalks = [true, true, true]; } save(ctx); ctx.platform.event(won ? 'level_complete' : 'level_fail', { rival: n, lines: m.lines[0] }); if (won && n === 15) ctx.platform.event('game_complete', {}); }
    c.rest(); c.stand(won ? 0 : 1, -170, -60, 'glad'); c.stand(won ? 1 : 0, 170, -60, 'sag'); s.deep++; s.onBack = () => leave(duo ? 'title' : 'lane'); const h = new Heap(); h.add(s.panel(0, -170, 660, 700, Z.menu, PAPER)); const t = duo ? s.say(won ? 'win1' : 'win2') : s.say(won ? 'win' : 'lose'), z = fit(t, 58, 580); s.text(0, 122, t, z, INK, Z.menu + 2, { font: 'title' }); s.text(0, 62, s.say(duo ? 'gaveW' : won ? 'gaveW' : 'gaveL'), 27, INK, Z.menu + 2);
    m.marks[loser].forEach((q, k) => { const shot = shotOf(q), x = (k - 2) * 124; const a = pic(ctx, won ? CHALK[g.chalk] : 'stroke-r', x, -20, Z.menu + 2, 1.05); a.alpha = 0; if (won && g.chalk === 0) s.panel(x, -20, 62, 112, Z.menu + 1, NIGHT); void s.run(0.3, (v) => { a.alpha = 1; a.scaleY = v; }, 0.2 + k * 0.22); pic(ctx, 'i' + shot.style, x, -122, Z.menu + 2, 1); const w1 = s.say('sp' + shot.spot); s.text(x, -190, w1, fit(w1, 24, 116), INK, Z.menu + 2, { width: 118 }); });
    if (!duo) { pic(ctx, 'can', -70, -262, Z.menu + 2, 0.8); s.text(20, -262, `+${money}`, 38, INK, Z.menu + 2); if (boxNow) { const q = s.say('gridA'); s.text(0, -312, q, fit(q, 26, 600), INK, Z.menu + 2); } }
    const can = LESSONS.find((q) => !g.learned[q.style] && g.at >= q.after && g.money >= q.cost), up = won && !duo && n + 1 < 16; s.button({ x: up || can ? 158 : 0, y: -372, w: up || can ? 300 : 440, h: 92, label: s.say(can && !duo ? 'learn' : up ? 'next' : 'wipe'), size: 34, main: true, layer: Z.menu + 2, tag: 'next', go: () => (can && !duo ? leave('learn') : up ? leave('play', { n: n + 1 }) : leave('play', d)) }); if (up || (can && !duo)) s.button({ x: -158, y: -372, w: 300, h: 92, label: s.say('wipe'), size: 30, layer: Z.menu + 2, tag: 'again', go: () => leave('play', { n: n }) }); s.button({ x: 0, y: -472, w: 300, h: 76, label: s.say(duo ? 'leave' : 'lane').replace(/[？?]/, ''), size: 28, layer: Z.menu + 2, tag: 'lane', go: () => leave(duo ? 'title' : 'lane') }); s.lead('next');
  };
void off;
  void run();
}
