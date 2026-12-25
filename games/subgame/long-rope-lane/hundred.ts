// A hundred turns together: no points, no cards to play. Uncle Liang turns, four jump, and it goes on until the player trips.

import type { Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { BARE, Doll, Rope } from './figures';
import { CREAM, DEEP, INK, lengthOf, PAPER, Stage, Z } from './kit';
import { Band, fit, LEFT, Pad, poseOf, POST, reach, still, wonOf } from './play';
import { CARDS, Hundred, ownCards, paceOf, WINDOW } from './rules';
import { hear } from './sounds';
import { load, save } from './state';
import { FLOOR, Street } from './street';
import { CARD_WORDS } from './words';

export function hundredScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), place = new Street(s, 0), edge = reach(ctx); ctx.platform.mayLeave(false); s.busy = true;
  const game = new Hundred(1 + Math.floor(ctx.random.next() * 1e6), ownCards(Math.max(1, wonOf(g.wins)))), turner = new Doll(s, 'liang', LEFT, FLOOR, Z.jump, 1.1), ds = [new Doll(s, 'bean', -190, FLOOR, Z.jump, 1.06), new Doll(s, 'me', 0, FLOOR, Z.me, 1.1, g.worn), new Doll(s, 'minnow', 190, FLOOR, Z.jump, 1.06, BARE)], mv = ds.map(still), rope = new Rope(s), band = new Band(s); pic(ctx, 'ring', 0, FLOOR - 2, Z.shade + 3, 0.86); pic(ctx, 'pole', POST + 14, FLOOR + 250, Z.prop + 4); pic(ctx, 'knot', POST + 6, FLOOR + 92, Z.prop + 6);
  const keys = ctx.input.device === 'keys', pads = [new Pad(s, 'jump', 0, edge.r - 112, -238, 102, 'bt-up', s.say('jump'), keys ? 'Space' : ''), new Pad(s, 'duck', 0, edge.r - 304, -268, 76, 'bt-down', s.say('duck'), keys ? '↓' : '')];
  const board = s.panel(edge.l + 170, -270, 300, 140, Z.hud, DEEP), num = s.text(board.x, -270, '0', 92, '#ffe08a', Z.hud + 2, { font: 'title' }); const t = s.say('hundredD'), tip = [s.panel(10, 200, 900, 84, Z.hud, PAPER), s.text(10, 200, t, 27, INK, Z.hud + 2, { width: 850 })];
  pic(ctx, 'bt-trick', edge.l + 44, 312, Z.hud, 0.55); pic(ctx, 'pause', edge.l + 44, 313, Z.hud + 1, 1); let beat = 0, over = false, lock = -9, resting = false, tick = 0, slapped = -1; const judged = new Set<number>();
  const rest = async (): Promise<void> => { if (resting || over) return; resting = true; const k = await ctx.ui.dialog({ title: s.say('paused'), text: '', buttons: [s.say('resume'), s.say('leave')], back: 0 }); resting = false; if (k) { over = true; ctx.goto('map'); } }; s.spot({ x: edge.l + 44, y: 312, w: 84, h: 84, layer: Z.hud, tag: 'back', go: () => void rest(), alive: () => !over }); s.onBack = () => void rest();
  const win = (): number => (WINDOW * paceOf(game.count)) / 60;
  const end = async (): Promise<void> => {
    over = true; hear(ctx, 'trip', { volume: 0.7 }); mv[1].fall = 0; for (const p of pads) p.show(false); const n = game.count, best = n > g.best; if (best) g.best = n; save(ctx); ctx.platform.event('hundred_end', { turns: n }); await s.wait(1); hear(ctx, n >= 100 || best ? 'win' : 'aww', { volume: 0.5 }); if (n >= 100) s.fx.burst('confetti', 0, 200);
    const w = s.say(n >= 100 ? 'hDone' : best ? 'hBest' : 'hNot', g.best); s.panel(0, -20, 720, 330, Z.menu, PAPER); s.text(0, 86, s.say('hEnd', n), fit(s.say('hEnd', n), 50, 640), INK, Z.menu + 1, { font: 'title' }); s.text(0, 12, w, 28, INK, Z.menu + 1, { width: 640 }); s.busy = false; s.button({ x: -170, y: -108, w: 310, h: 90, label: s.say('again'), size: fit(s.say('again'), 30, 260), main: true, layer: Z.menu + 1, tag: 'again', go: () => ctx.goto('hundred') }); s.button({ x: 170, y: -108, w: 310, h: 90, label: s.say('map'), size: fit(s.say('map'), 30, 260), layer: Z.menu + 1, tag: 'next', go: () => ctx.goto('map') }); s.lead('again');
  };
  const press = (kind: 'J' | 'D', at: number): void => { pads[kind === 'J' ? 0 : 1].hit(); if (over || at < lock) return; const p = game.pass.filter((q) => !judged.has(q.at) && Math.abs(q.at - at) <= win()).sort((a, b) => Math.abs(a.at - at) - Math.abs(b.at - at))[0]; if (!p) { mv[1][kind === 'J' ? 'jump' : 'duck'] = 0; mv[1].high = 34; lock = at + (0.45 * paceOf(game.count)) / 60; return; } judged.add(p.at); if (p.kind !== kind) { void end(); return; } lock = p.at + 0.12; mv[1].high = 46; mv[1][kind === 'J' ? 'jump' : 'duck'] = 0; hear(ctx, 'hop', { volume: 0.3 }); game.count++; num.setText(String(game.count)); if (game.count % 20 === 0) { hear(ctx, 'cheer', { volume: 0.4 }); num.scaleX = num.scaleY = 1.35; void num.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'out'); } };
  const probe = ctx.world.spawn({ x: 0, y: 0, tags: ['match'] }); probe.state.h = game; probe.state.beat = (): number => beat;
  s.each((dt) => {
    if (over) { mv.forEach((q) => (q.fall += dt)); ds[1].set(poseOf(mv[1], true, beat).pose, 0.45); rope.draw(turner.hand, { x: POST, y: FLOOR + 92 }, FLOOR, beat, [], true); return; }
    const pace = paceOf(game.count); beat += (dt * pace) / 60; game.upTo(beat + 16); place.beat(beat, dt); const { input } = ctx, at = (n?: string): number => beat - (input.age(n) * pace) / 60;
    for (const f of input.pointers) if (f.pressed) for (const p of pads) if (p.inside(f.x, f.y)) { press(p.what === 'jump' ? 'J' : 'D', at()); break; } for (const k of ['space', 'up', 'keyW']) if (input.pressed(k)) { press('J', at(k)); break; } for (const k of ['down', 'keyS']) if (input.pressed(k)) { press('D', at(k)); break; }
    if (over) return; for (const p of game.pass) { if (p.at + win() < beat && !judged.has(p.at)) { judged.add(p.at); void end(); return; } if (p.at <= beat && p.at > beat - (dt * pace) / 60) for (const i of [0, 2]) mv[i][p.kind === 'J' ? 'jump' : 'duck'] = 0; }
    if (tip.length && beat > 10) { for (const a of tip) a.kill(); tip.length = 0; }
    const near = game.pass.filter((p) => p.at > beat - 9 && p.at < beat + 12), next = near.find((p) => p.at > beat), last = near.filter((p) => p.at <= beat).pop(), gap = next && last ? ((next.at - last.at) * 60) / pace : 0.9; mv.forEach((q, i) => { for (const k of ['jump', 'duck', 'fall', 'stray', 'glad'] as const) q[k] += dt; q.long = Math.min(0.36, gap * 0.82); const { pose, ease } = poseOf(q, false, beat); ds[i].set(pose, 1 - Math.pow(1 - ease, dt * 60)); });
    const a = (rope.angle * Math.PI) / 180; turner.set({ armR: 78 - 34 * Math.cos(a), sink: 4 + 4 * Math.cos(a), face: 'glad' }, 0.8); const id = (q: number): string => game.mark.find((m) => q >= m.at && q < m.at + m.bars * 4)?.id ?? ''; rope.draw(turner.hand, { x: POST, y: FLOOR + 92 }, FLOOR, beat, near.map((p) => ({ at: p.at, duck: p.kind === 'D', slow: id(p.at) === 'slow', back: id(p.at) === 'behind', low: id(p.at) === 'low' })));
    const early = beat + (0.045 * pace) / 60, hit = near.filter((p) => p.at <= early && p.at > slapped).pop(); if (hit) { slapped = hit.at; hear(ctx, hit.kind === 'D' ? 'high' : 'slap', { volume: 0.6 }); } if (Math.floor(early) > tick) { tick = Math.floor(early); hear(ctx, tick % 2 ? 'clap' : 'stick', { volume: tick % 2 ? 0.16 : 0.3 }); }
    band.draw(beat, [...near.filter((p) => p.at > beat - 0.3).map((p) => ({ key: 'p' + p.at, at: p.at, pic: p.kind === 'J' ? 'm-J' : 'm-D' })), ...game.mark.filter((m) => m.at > beat - 0.3 && m.at < beat + 12).flatMap((m) => [{ key: 'c' + m.at, at: m.at, pic: 'c-' + m.id, k: 0.5, dy: 24 }, { key: 'w' + m.at, at: m.at, pic: '', word: s.line(CARD_WORDS[m.id].name), dy: 24 }])]);
  });
}
export { CARDS, CREAM, lengthOf };
