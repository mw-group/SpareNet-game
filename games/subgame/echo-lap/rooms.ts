// Echo Lap, the title with a race that drives itself, the atlas, the garage, the trinkets, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { box, ell, type Pt } from './brush';
import { INK, KEY, RED, WHITE } from './art';
import { driver } from './driver';
import { easeBack, L, Panel, Stage } from './kit';
import { miniMap, showHelp } from './pieces';
import { canBuy, clock, count, GIFT, load, next, open, owned, price, store } from './progress';
import { Race, STEP } from './rules';
import { hear, music } from './sounds';
import { TRACKS } from './tracks';
import { CHARM, ENDING, GEAR, PART } from './words';
import { RoadView } from './view';

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), n = next(p), old = !!p.best.river, no = n < 0 ? 14 : Math.min(n, 3), t = TRACKS[no], quiet = { parts: [1, 0, 0, 0], gear: [] };
  s.menu = true; s.first = 'start'; music(ctx);
  // The race begins in its second lap, when there is already somebody ahead.
  let r = new Race(t, quiet), d = driver(r, t.best, 0.05), acc = 0; const v = new RoadView(s, t, no, -110), warm = (): void => { while (r.lap < 1 || r.s < 30) r.tick(d()); }; warm();
  s.each((dt) => { acc += Math.min(dt, 0.05); while (acc >= STEP) { acc -= STEP; r.tick(d()); } if (r.over) { r = new Race(t, quiet); d = driver(r, t.best, 0.05); warm(); } v.update(r, dt, acc); v.prepare(); });
  // A road sign with the name
  const lines = s.say('title').split('\n'), z = Math.min(140, 560 / Math.max(...lines.map((l) => s.wide(l)))), h = Math.round(lines.length * z * 1.14 + 60), y = 660 - h / 2;
  for (const x of [-190, 190]) ctx.world.spawn({ x: x, y: y - h / 2 - 34, layer: L.hud - 1, shape: { kind: 'rect', width: 22, height: 110, color: '#c9d0dc', radius: 6 } });
  ctx.world.spawn({ x: 0, y: y, layer: L.hud, image: s.art.button(660, h, 'dark') });
  lines.forEach((l, i) => { const a = s.sign(0, y + 2 + ((lines.length - 1) / 2 - i) * z * 1.12, l, z, i ? '#ffc21a' : WHITE, L.hud + 1); void s.run(0.35, (k) => { a.scaleX = a.scaleY = easeBack(k); }, i * 0.15); });
  s.sheet(0, -540, 700, 290, L.hud); const sub = s.say('subtitle'), help = (): void => showHelp(s, () => { s.first = 'start'; }); s.text(0, -428, sub, Math.min(33, 620 / s.wide(sub)), INK, L.hud + 1);
  s.button(0, -510, 580, 108, s.say(!old ? 'start' : n < 0 ? 'map' : 'goOn'), 'red', L.hud + 1, 'start', () => { if (n < 0) ctx.goto('atlas', {}); else ctx.goto('play', { track: n }); });
  if (old && n >= 0) { s.button(-148, -626, 284, 88, s.say('map'), 'dark', L.hud + 1, 'map', () => ctx.goto('atlas', { at: n })); s.button(148, -626, 284, 88, s.say('help'), 'green', L.hud + 1, 'help', help); }
  else s.button(0, -626, 420, 88, s.say('help'), 'green', L.hud + 1, 'help', help);
}

/** Where the fifteen stops lie on the great map: a road that winds upward. */
const stop = (i: number): Pt => { const row = Math.floor(i / 3), c = i % 3, k = row % 2 ? 2 - c : c; return [(k - 1) * 222 + (row % 2 ? 6 : -6), -372 + row * 194 + (c === 1 ? 18 : -10)]; };
const head = (s: Stage, key: string, tickets: number, back: () => void): void => { s.sheet(0, 634, 700, 108, L.hud); s.button(-290, 636, 88, 80, '', 'dark', L.hud + 1, 'back', back, 'i-back'); const w = s.say(key); s.sign(-60, 636, w, Math.min(52, 330 / s.wide(w)), RED, L.hud + 1); s.pic('ticket', 180, 636, L.hud + 1, 1.05); s.sign(270, 636, String(tickets), 42, INK, L.hud + 1); };
export function atlasScene(ctx: Ctx, data?: { at?: number }): void {
  const s = new Stage(ctx), p = load(ctx), n = next(p); s.menu = true; s.first = 't' + (n < 0 ? data?.at ?? 14 : n); music(ctx);
  ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.make('atlas', 760, 1480, 1, (b) => {
    b.fill(box(0, 0, 760, 1480), '#bfe0dc'); for (const [x, y, k] of [[-250, 420, 1.2], [260, 60, 1], [-190, -330, 1.1], [250, -560, 0.9], [220, 620, 0.8]]) for (let i = 7; i > 0; i--) { const q = ell(x, y, i * 44 * k, i * 34 * k, 20); b.fill(q, i % 2 ? '#a9d3c4' : '#b6dac9'); b.line([...q[0], q[0][0]], 2.5, '#7fb7a6'); }
    const road: Pt[] = []; for (let i = 0; i < 15; i++) { const [x, y] = stop(i); if (i % 3 === 0 && i) { const u = Math.sign(x) * 318; road.push([u, y - 150], [u, y - 40]); } road.push([x, y]); } b.line(road, 50, '#1d5f58'); b.line(road, 40, '#fff3d8');
    for (let i = 1; i < road.length; i++) { const [x0, y0] = road[i - 1], [x1, y1] = road[i], m = Math.hypot(x1 - x0, y1 - y0), on = (u: number): Pt => [x0 + (x1 - x0) * Math.min(1, u / m), y0 + (y1 - y0) * Math.min(1, u / m)]; for (let u = 10; u < m; u += 34) b.line([on(u), on(u + 16)], 4, '#d9b98a'); }
    for (const x of [-190, 0, 190]) b.fill(box(x, 0, 4, 1480), INK, { alpha: 0.06 }); b.fill(box(95, 0, 190, 1480), INK, { alpha: 0.02 });
  }) });
  head(s, 'map', p.tickets, () => ctx.goto('title'));
  TRACKS.forEach((t, i) => {
    const [x, y] = stop(i), best = p.best[t.name], face = ctx.world.spawn({ x: x, y: y, layer: L.plate, image: miniMap(s, t, i) }), parts: Actor[] = [face];
    if (!open(p, i)) { face.alpha = 0.5; s.pic('i-lock', x, y, L.plate + 2, 1.1); return; }
    parts.push(s.sign(x - 62, y + 38, String(i + 1), 44, WHITE, L.plate + 2, INK)); if (best) parts.push(s.sheet(x + 14, y - 56, 118, 44, L.plate + 1), s.sign(x + 14, y - 56, clock(best), 32, best <= t.fine ? KEY[3] : INK, L.plate + 2), s.pic(best <= t.fine ? 'star' : 'nostar', x + 66, y + 34, L.plate + 2, 0.72));
    s.tappable(parts, 't' + i, 176, 116, () => ctx.goto('play', { track: i }));
    if (i === n) { const c = s.pic('car-0', x, y, L.plate + 3, 0.72); c.angle = Math.floor(i / 3) % 2 ? 90 : -90; s.each(() => { c.y = y + 5 * Math.sin(ctx.time.now * 3); }); }
  });
  const list: [string, string, () => void][] = []; if (count(p) || canBuy(p)) list.push(['garage', 'lamp', () => ctx.goto('garage', {})]); if (p.charms.length) list.push(['charms', 'plain', () => showCharms(s, p.charms)]); if (p.ended) list.push(['endless', 'red', () => ctx.goto('play', { track: TRACKS.length })]);
  const w = Math.min(330, 660 / Math.max(1, list.length) - 12), at = (i: number): number => (i - (list.length - 1) / 2) * (w + 12); if (list.length) s.sheet(0, -588, 700, 132, L.hud); list.forEach(([k, c, fn], i) => s.button(at(i), -588, w, 92, s.say(k), c, L.hud + 1, k, fn));
  if (canBuy(p)) { const a = s.pic('spark', at(0) + w / 2 - 12, -548, L.hud + 3, 1.5); s.each(() => { a.angle = Math.sin(ctx.time.now * 2) * 14; }); }
}

function showCharms(s: Stage, have: number[]): void {
  let at = have[have.length - 1];
  const show = (): void => {
    const q = new Panel(s, 680, 1180, s.say('charms')), on = L.panel + 1, [name, how] = CHARM[at];
    CHARM.forEach((_, i) => { const x = (i % 4 - 1.5) * 154, y = 380 - Math.floor(i / 4) * 190, face = s.sheet(x, y, 142, 176, on, i === at ? '#ffe28a' : '#ffffff'), a = s.pic('hang-' + i, x, y, on + 1, 1); a.alpha = have.includes(i) ? 1 : 0.22; q.add(...s.tappable([face, a], 'c' + i, 142, 176, () => { at = i; s.first = 'c' + i; q.close(); show(); })); });
    q.add(s.sign(0, -218, s.pick(name), 46, KEY[2], on)); q.text(0, -296, s.fold(s.pick(how), 32, 580), 32); q.button(0, -480, 380, 100, s.say('ok'), 'red', 'ok', () => q.close());
  };
  s.first = 'ok'; show();
}

export function garageScene(ctx: Ctx, data?: { track?: number; fitted?: number; gift?: string }): void {
  const s = new Stage(ctx), p = load(ctx), cost = price(p), can = canBuy(p), fitted = data?.fitted, to = data?.track ?? (next(p) < 0 ? 14 : next(p)); s.menu = true; s.first = fitted === undefined || !can ? 'go' : 'b' + fitted; music(ctx);
  ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.make('floor', 760, 1480, 1, (b) => { b.fill(box(0, 0, 760, 1480), '#5d6b86'); for (let i = 0; i < 12; i++) for (let j = 0; j < 23; j++) if ((i + j) % 2) b.fill(box(-352 + i * 64, -704 + j * 64, 64, 64), '#66758f'); b.fill(box(0, 330, 420, 470, 26), '#3b4660'); b.fill(box(0, 330, 392, 442, 20), '#ffc21a'); b.fill(box(0, 330, 372, 422, 14), '#434f6b'); }) });
  head(s, 'garage', p.tickets, () => ctx.goto('atlas', {}));
  const car = s.pic('car-0', 0, 340, L.car, 2.5); if (p.charms.length) { const c = s.pic('hang-' + p.charms[p.charms.length - 1], 0, 132, L.car + 1, 0.8); s.each(() => { c.angle = Math.sin(ctx.time.now * 1.6) * 6; }); }
  if (fitted !== undefined) { hear(ctx, 'buy', { volume: 0.8 }); void s.run(0.35, (k) => { car.scaleX = 2.5 * (0.9 + 0.1 * easeBack(k)); car.scaleY = 2.5 * (0.94 + 0.06 * easeBack(k)); }); s.fx.burst({ image: s.art.need('spark'), count: 16, speed: [160, 420], life: [0.4, 0.8], size: [40, 8] }, 0, 340); }
  // What came along with the parts
  owned(p).forEach((g, i) => s.pic('gear-' + GEAR.findIndex((q) => q[0] === g), 282, 480 - i * 104, L.car, 0.78));
  const word = s.say('parts', '').trim(); s.sheet(-272, 440, 144, 120, L.hud); s.text(-272, 466, word, Math.min(30, 130 / s.wide(word)), INK, L.hud + 1); s.sign(-272, 420, count(p) + '/8', 46, KEY[0], L.hud + 1);
  PART.forEach(([name, one, two], i) => {
    const y = 30 - i * 138, lv = p.parts[i], full = lv > 1, nm = s.pick(name), f = s.fold(s.pick(lv ? two : one), 27, 380); s.sheet(0, y, 690, 126, L.hud, full ? '#dff0ea' : undefined); s.pic('part-' + i, -274, y, L.hud + 1, 0.94);
    const size = Math.min(42, 230 / s.wide(nm)); s.sign(-206 + s.wide(nm) * size / 2, y + 30, nm, size, INK, L.hud + 1); for (let k = 0; k < 2; k++) s.pic(k < lv ? 'star' : 'nostar', 86 + k * 44, y + 30, L.hud + 1, 0.56);
    s.text(-11, y - 28, f, f.includes('\n') ? 25 : 28, INK, L.hud + 1, 'left', 390);
    if (full) { const w = s.say('full'); s.text(262, y, w, Math.min(29, 140 / s.wide(w)), KEY[3], L.hud + 1); }
    else s.button(262, y, 146, 92, String(cost), can ? 'red' : 'off', L.hud + 1, 'b' + i, () => { if (!can) { hear(ctx, 'nope'); return; } p.tickets -= cost; p.parts[i]++; const g = GIFT[count(p)]; if (g) p.gear = [...p.gear, g]; store(ctx, p); ctx.platform.event('upgrade', { part: i, level: p.parts[i], total: count(p) }); ctx.goto('garage', { track: data?.track, fitted: i, gift: g }); });
  });
  if (!can && count(p) < 8) { const w = s.say('poor', cost - p.tickets); s.sheet(0, -496, 420, 58, L.hud); s.text(0, -496, w, Math.min(32, 380 / s.wide(w)), INK, L.hud + 1); }
  s.button(0, -600, 520, 108, s.say('start'), 'red', L.hud, 'go', () => ctx.goto('play', { track: to }));
  if (data?.gift) { const k = GEAR.findIndex((q) => q[0] === data.gift), q = new Panel(s, 600, 560), nm = s.say('gearNew', s.pick(GEAR[k][1])); q.add(s.pic('gear-' + k, 0, 150, L.panel + 2, 1.5), s.sign(0, 28, nm, Math.min(46, 520 / s.wide(nm)), KEY[2], L.panel + 1)); q.text(0, -50, s.fold(s.pick(GEAR[k][2]), 32, 500), 32); q.button(0, -186, 380, 100, s.say('ok'), 'red', 'ok', () => q.close()); }
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), way: Pt[] = [[-420, 0], [-220, 30], [0, 0], [220, -30], [420, 0]]; s.menu = true; p.ended = true; store(ctx, p); music(ctx);
  ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.make('evening', 760, 1480, 1, (b) => { b.fill(box(0, 0, 760, 1480), '#e9a06a'); for (let i = 9; i > 0; i--) { const q = ell(0, 260, i * 62, i * 50, 8); b.fill(q, i % 2 ? '#efb079' : '#f3bd86'); b.line([...q[0], q[0][0]], 2.5, '#d9844f'); } b.line(way, 190, '#7a3f3a'); b.line(way, 172, '#fff0d6'); }) });
  s.pic('side-0-1', -230, 220, L.plate, 1.6); s.pic('side-0-0', 230, 250, L.plate, 1.5); s.pic('side-0-0', 120, 340, L.plate, 1.2);
  // One after the other they drive home and stop beside each other.
  [4, 3, 2, 1, 0].forEach((c, i) => { const to = 250 - i * 122, a = s.pic('car-' + c, -520, -to * 0.1, L.car + i, 1); a.angle = -90; void s.run(1.6, (k) => { a.x = -520 + (to + 520) * (1 - (1 - k) * (1 - k)); }, 0.3 + i * 0.7).then(() => hear(ctx, 'lap', { volume: 0.4, rate: 1 + i * 0.12 })); });
  s.pic('cup', 0, 470, L.car, 1.5); s.sheet(0, -400, 680, 270, L.hud); ENDING.forEach((q, i) => { const w = s.pick(q), a = s.text(0, -318 - i * 78, w, Math.min(38, 620 / s.wide(w)), i === 2 ? RED : INK, L.hud + 1); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 1.5 + i * 1.5); });
  void s.wait(5.5).then(() => { hear(ctx, 'fine'); s.first = 'end'; s.button(0, -616, 460, 104, s.say('close'), 'red', L.hud, 'end', () => ctx.goto('atlas', {})); });
  ctx.platform.event('game_end', { parts: count(p), charms: p.charms.length });
}
