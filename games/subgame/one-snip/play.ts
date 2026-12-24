// One window: the pattern on the left, the paper in the middle, the scissors on the right.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Blades, outline } from './blades';
import { CREAM, forget, INK, LAMP, picture } from './art';
import { Brush, poly } from './brush';
import { clamp, easeBoth, easeOut, Stage } from './kit';
import { LEVELS } from './levels';
import { inCells, Paper, sheetPicture, type Look } from './paper';
import { HOLDS, inHand, N, shadows, snipAt, solve, type Level } from './rules';
import { hear } from './sounds';
import { ASKS, FIRST, HOUSES, MOVED, say, TALES, TEACH, W } from './words';

/** What is to be cut. `map` is the number in the street, -1 for all others. */
export interface Order { id: string; map: number; level: Level; name: string; back: string }
export const L = { back: -10, table: 0, paper: 10, tool: 30, text: 32, over: 60 };

// ───────── What is saved ─────────

export const best = (ctx: Ctx): Record<string, number> => ctx.save.get<Record<string, number>>('best', {});
export const doneIn = (ctx: Ctx, h: number): number => [0, 1, 2].filter((k) => best(ctx)['m' + (h * 3 + k)]).length;
/** Three doors stand open: every house that is finished opens one more. */
export const isOpen = (ctx: Ctx, h: number): boolean => { let full = 0; for (let i = 0; i < 12; i++) if (doneIn(ctx, i) === 3) full++; return h <= full + 2 || doneIn(ctx, h) > 0; };
export const nextWindow = (ctx: Ctx, after = -1): number => { const free = (i: number): boolean => !best(ctx)['m' + i] && isOpen(ctx, Math.floor(i / 3)); for (let i = after + 1; i < 36; i++) if (free(i)) return i; return LEVELS.findIndex((_l, i) => free(i)); };
export const houseName = (ctx: Ctx, h: number, lang: number): string => say(h === 5 && doneIn(ctx, 5) === 3 ? MOVED : HOUSES[h], lang);
export const lookOf = (ctx: Ctx): Look => { const d = ctx.save.get<{ color?: number; pattern?: number }>('box', {}); return { color: d.color ?? 0, pattern: d.pattern ?? 0 }; };
export const orderOf = (ctx: Ctx, i: number, lang: number): Order => ({ id: 'm' + i, map: i, level: LEVELS[i], name: `${i + 1}  ${houseName(ctx, Math.floor(i / 3), lang)}`, back: 'street' });
/** The very first window: the paper is folded already. */
export const INTRO: Level = { holes: [], folds: 1, tools: [3], least: 1, flat: 2 };
for (const c of [2, 3, 8, 9]) for (const r of [5, 6]) INTRO.holes.push(r * N + c);
INTRO.holes.sort((a, b) => a - b);

/** The corners of the paper that is left in the hand, in cells. */
function corners(folds: string): number[] {
  let p: [number, number][] = [[0, 0], [12, 0], [12, 12], [0, 12]];
  for (const f of folds) {
    const far = ([x, y]: [number, number]): number => (f === 'V' ? 6 - x : f === 'H' ? 6 - y : f === 'D' ? y - x : 12 - x - y), q: [number, number][] = [];
    p.forEach((a, i) => { const b = p[(i + 1) % p.length], u = far(a), v = far(b); if (u >= 0) q.push(a); if (u * v < 0) { const t = u / (u - v); q.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } });
    p = q;
  }
  return p.flat();
}

/** Slow snow over a scene. */
export function snowfall(s: Stage, n: number, layer: number): void {
  for (let i = 0; i < n; i++) {
    const a = s.pic('flake', (i * 397 % 1280) - 640, (i * 211 % 760) - 380, layer, 0.5 + (i * 7 % 10) / 12), v = 16 + (i * 13 % 20), x = a.x;
    let t = i;
    a.alpha = 0.85;
    s.sheet.add(s.ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { t += dt; a.y -= v * dt; a.x = x + Math.sin(t * 0.5) * 16; if (a.y < -370) a.y = 370; } }));
  }
}

interface Snap { folds: string; holes: number[]; used: number; begun: boolean }
const GOAL = { x: -470, y: 132, k: 23.5 }, SIDE = GOAL.k * 12 + 12;

export function playScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), order = data as Order, { level } = order, t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), look = lookOf(ctx), first = order.id === 'intro';
  const goal = new Set(level.holes), max = first ? 1 : level.least + 2, house = order.map >= 0 ? Math.floor(order.map / 3) : 11, tools = level.tools;
  let holes = new Set<number>(), used = 0, begun = false, past: Snap[] = [], other: { now: Snap; past: Snap[] } | null = null;
  let busy = false, over = false, wrong = 0, hints = 0, lit = false, marks: number[] = new Array<number>(144).fill(0);
  s.steer = true;
  for (const n of ['title', 'street', 'night', 'frame']) forget(ctx, n);
  ctx.audio.music('snow', { volume: 0.34, fade: 1 });
  ctx.platform.event('level_start', { level: order.id });

  s.pic('table', 0, 0, L.back);
  const paper = new Paper(s, 0, 6, look, inCells(holes), L.paper);
  const early = order.map >= 0 && order.map < 7;
  paper.allowed = (f) => !begun && !over && paper.folds.length < level.folds && (!early || f === 'V' || (f === 'H' && order.map >= 3));

  // ───────── Left: what is wanted, and who wants it ─────────

  s.print(GOAL.x, 331, order.name, 30, CREAM, L.text, 316);
  s.pic('pane', GOAL.x, GOAL.y, L.table, 0.94);
  const small = s.sheet.add(ctx.world.spawn({ x: GOAL.x, y: GOAL.y, image: sheetPicture(ctx, 'goal', GOAL.k * 12, inCells(goal), look, true), layer: L.table + 1 }));
  s.press([small], SIDE, SIDE, 'look', () => enlarge(), { quiet: true });
  let person = s.pic('who' + house, -564, -108, L.tool, 0.56);
  s.plate('dim', -402, -108, 184, 60, L.tool);
  s.print(-402, -108, order.map >= 0 ? houseName(ctx, house, s.lang) : first ? houseName(ctx, 11, s.lang) : order.name, 27, CREAM, L.text, 178);
  s.plate('say', GOAL.x, -258, 320, 178, L.tool);
  let words: Actor | null = null;
  const tell = (text: string): void => { words?.kill(); words = s.text(GOAL.x, -258, text, 26, INK, L.text, { width: 294, max: 5 }).actor; };

  let shape: Actor | null = null, tints: Actor[] = [], hintPic: Actor | null = null;
  /** The part of the pattern that lies in the hand gets a white edge. */
  const edgeGoal = (): void => {
    shape?.kill(); shape = null;
    if (!paper.folds) return;
    const b = new Brush(SIDE, SIDE, 1.6), p = corners(paper.folds).map((v) => 6 + v * GOAL.k);
    b.line(poly(p), 9, INK, 0.75).line(poly(p), 5, '#ffffff');
    paint(ctx).write('inhand', b.pixels(), { width: SIDE, height: SIDE });
    shape = s.sheet.add(ctx.world.spawn({ x: GOAL.x, y: GOAL.y, image: 'inhand', layer: L.table + 3 }));
  };
  const drawTints = (): void => { for (const a of tints) a.kill(); tints = []; marks.forEach((m, c) => { if (m) tints.push(s.pic('tint' + (m - 1), GOAL.x + (c % N - 5.5) * GOAL.k, GOAL.y - (Math.floor(c / N) - 5.5) * GOAL.k, L.table + 2, GOAL.k / 48)); }); };

  // ───────── Right: the scissors ─────────

  const RX = 485, pips: Actor[] = [];
  s.button(596, 316, 72, 68, '', L.tool, 'pause', () => pause(), { icon: 'menu', back: true });
  s.plate('dim', 444, 316, 206, 60, L.tool);
  const step = Math.min(38, 190 / max);
  for (let i = 0; i < max; i++) pips.push(s.pic('pip', 444 + (i - (max - 1) / 2) * step, 316, L.text, 1.05));
  const drawPips = (): void => pips.forEach((a, i) => a.setImage(i < max - used ? (picture(ctx, 'pip'), 'pip') : (picture(ctx, 'pipOff'), 'pipOff')));
  const blades = new Blades(s, paper, tools[0], L.paper + 1.5);
  let kinds: Actor[][] = [];
  const many = tools.length > 2, kh = many ? 104 : 132;
  const drawKinds = (): void => {
    for (const k of kinds) for (const a of k) a.kill();
    kinds = tools.map((k, i) => {
      const alone = tools.length === 1 || (tools.length === 3 && i === 2), x = alone ? RX : RX + (i % 2 ? 72 : -72), y = (many ? 214 : 200) - Math.floor(i / 2) * 114, from = s.sheet.actors.length;
      const face = s.plate(k === blades.tool ? 'toolOn' : 'tool', x, y, 136, kh, L.tool);
      s.pic('kind' + k, x, y, L.text, many ? 1 : 1.2);
      s.press([face], 136, kh, 'kind-' + k, () => { blades.take(k); drawKinds(); });
      return s.sheet.actors.slice(from);
    });
  };
  const ty = many ? 0 : 82, turnable = tools.some((k) => HOLDS[k].length > 1);
  if (turnable) {
    s.button(RX - 72, ty, 136, 76, t('turn'), L.tool, 'turn', () => blades.turn(false), { icon: 'turn', size: 25, stack: true });
    s.button(RX + 72, ty, 136, 76, t('flip'), L.tool, 'flip', () => blades.turn(true), { icon: 'flip', size: 25, stack: true });
  }
  const sy = many ? -104 : -24;
  s.button(RX, sy, 280, 108, t('snip'), L.tool, 'snip', () => void cut(), { look: 'primary', size: 46, quiet: true });
  const opener = s.button(RX, sy - 106, 280, 74, t('open'), L.tool, 'open', () => { if (paper.folds) void openUp(); else hear(ctx, 'nope', { volume: 0.4 }); }, { look: 'lamp', size: 28, quiet: true });
  const got = Object.keys(best(ctx)).filter((k) => k[0] === 'm').length, canLight = order.map === 12 || order.map >= 18 || (order.map < 0 && !first), canKeep = order.map >= 29 || (order.map < 0 && !first && got >= 29), pencils = order.map >= 9 || got >= 9;
  const row: [string, () => void][] = [['undo', () => back()], ...(canLight ? [['light', () => hold2light()] as [string, () => void]] : []), ...(canKeep ? [['draft', () => keep()] as [string, () => void]] : [])];
  row.forEach(([n, go], i) => s.button(RX + (i - (row.length - 1) / 2) * 96, sy - 202, row.length > 1 ? 88 : 136, 78, '', L.tool, n, go, { icon: n, quiet: true }));

  let picked = -1, pick: Actor | null = null;

  // ───────── Doing ─────────

  const snap = (): Snap => ({ folds: paper.folds, holes: [...holes], used: used, begun: begun });
  let flaws: Actor | null = null, dots: Actor[] = [], choice: Actor[] = [], demo: Actor | null = null;
  const clean = (): void => { flaws?.kill(); flaws = null; for (const a of dots) a.kill(); dots = []; for (const a of choice) if (a.alive) a.kill(); choice = []; pick?.kill(); pick = null; picked = -1; };
  const after = (): void => { for (const a of opener) a.visible = !!paper.folds; edgeGoal(); blades.shown = !over && used < max; blades.renew(); drawPips(); };
  const load = (v: Snap): void => { holes = new Set(v.holes); used = v.used; begun = v.begun; paper.folds = v.folds; paper.cut = inCells(holes); clean(); paper.refresh(); after(); };
  const cut = async (): Promise<void> => {
    if (busy || paper.busy || over || s.depth || !blades.ready) return;
    if (used >= max) { hear(ctx, 'nope', { volume: 0.5 }); tell(t('out')); return; }
    const cells = blades.cells();
    if (!cells) return;
    if (cells.every((c) => holes.has(c))) { hear(ctx, 'nope', { volume: 0.5 }); tell(t('none')); return; }
    busy = true; demo?.kill(); clean();
    const deep = paper.folds.length, k = paper.view.k, p = paper.place(blades.x, blades.y);
    past.push(snap());
    const tip = blades.pic, x = tip.x, y = tip.y, span = 0.13 + deep * 0.06;
    await s.run(span, (q) => { tip.x = x - 34 * easeOut(q); tip.y = y + 34 * easeOut(q); });
    hear(ctx, 'snip', { rate: 1.12 - deep * 0.13, volume: 0.9 });
    picture(ctx, 'scissorsShut'); tip.setImage('scissorsShut');
    for (const c of cells) for (const q of shadows(paper.folds, c)) holes.add(q);
    used++; begun = true;
    paper.cut = inCells(holes); paper.refresh(); drawPips();
    // What was cut out falls down, one for every layer.
    paint(ctx).write('bit', piece(blades.tool, blades.hold, look.color, deep > 0), { width: 4 * 44, height: 4 * 44 });
    for (let i = 0; i < 2 ** deep; i++) {
      const a = s.sheet.add(ctx.world.spawn({ x: p.x + 88 * k / 44, y: p.y - 88 * k / 44, image: 'bit', layer: L.paper + 1 + i * 0.01 })), dx = (i - (2 ** deep - 1) / 2) * 34, r = (i % 2 ? 1 : -1) * (14 + i * 9), x0 = a.x, y0 = a.y;
      a.scaleX = a.scaleY = k / 44;
      void s.run(0.95 + i * 0.05, (q) => { a.x = x0 + dx * easeOut(q); a.y = y0 + 26 * Math.sin(Math.min(1, q * 2.4) * Math.PI) - 420 * q * q; a.angle = r * q; a.alpha = q > 0.75 ? (1 - q) * 4 : 1; }, i * 0.02).then(() => { if (a.alive) a.kill(); });
    }
    hear(ctx, 'scrap', { volume: 0.4 });
    await s.run(0.16, () => undefined);
    tip.setImage('scissors');
    busy = false;
    after();
    if (!paper.folds) judge();
    else if (first) { tell(t('pull')); show(paper.grips.find((g) => g.opens)); }
    else if (used >= max) tell(t('out'));
  };
  const openUp = async (): Promise<void> => {
    if (busy || paper.busy || over || s.depth || !paper.folds) return;
    keepStep(); clean(); demo?.kill();
    await paper.open();
  };
  /** Opening can be taken back once something is cut. */
  const keepStep = (): void => { if (begun) past.push(snap()); };
  paper.changed = (opened) => { after(); if (opened && begun && !paper.folds) judge(); };
  const back = (): void => {
    if (busy || paper.busy || over) return;
    const v = past.pop();
    demo?.kill();
    if (v) { hear(ctx, 'page', { volume: 0.5 }); load(v); } else if (paper.folds && !first) void paper.open(); else hear(ctx, 'nope', { volume: 0.3 });
  };
  const fresh = (): void => { past = []; load({ folds: '', holes: [], used: 0, begun: false }); };
  const keep = (): void => {
    if (busy || paper.busy || over) return;
    const mine = { now: snap(), past: past }, to = other ?? { now: { folds: '', holes: [], used: 0, begun: false }, past: [] };
    if (!other) tell(t('keepOn'));
    other = mine; past = to.past; hear(ctx, 'page'); load(to.now);
  };
  const hold2light = (): void => {
    if (busy || paper.busy || over || lit) { hear(ctx, 'nope', { volume: 0.3 }); return; }
    lit = true; clean(); hear(ctx, 'lamp', { volume: 0.6 }); tell(t('lightOn'));
    for (let c = 0; c < 144; c++) {
      if (!inHand(paper.folds, c) || holes.has(c)) continue;
      const all = shadows(paper.folds, c), n = all.filter((x) => goal.has(x)).length;
      if (!n) continue;
      const p = paper.place(c % N + 0.5, Math.floor(c / N) + 0.5), a = s.pic(n === all.length ? 'dotFull' : 'dotHalf', p.x, p.y, L.paper + 1.2, paper.view.k / 44);
      dots.push(a);
    }
    void s.fade(dots, 0.5);
  };

  // ───────── Is it the pattern? ─────────

  const judge = (): void => {
    const extra = new Set([...holes].filter((c) => !goal.has(c))), less = new Set([...goal].filter((c) => !holes.has(c)));
    if (!extra.size && !less.size) { void win(); return; }
    if (!extra.size && used < max) { if (first) return; tell(say(ASKS[0], s.lang)); return; }
    wrong++;
    ctx.platform.event('level_end', { level: order.id, clear: false, tries: wrong });
    hear(ctx, 'nope', { volume: 0.5 }); hear(ctx, 'pencil', { volume: 0.5 });
    const b = new Brush(548, 548, 1.4);
    b.at(10, 10, () => { outline(b, less, 44, INK, 11); outline(b, less, 44, LAMP, 7); outline(b, extra, 44, INK, 11); outline(b, extra, 44, '#7cc4ff', 7); });
    paint(ctx).write('flaws', b.pixels(), { width: 548, height: 548 });
    const p = paper.place(6, 6);
    flaws = s.sheet.add(ctx.world.spawn({ x: p.x, y: p.y, image: 'flaws', layer: L.paper + 1.3 }));
    void s.fade([flaws], 0.3);
    if (wrong >= 4 && hints < 2) help(); else tell(t(wrong % 2 ? 'wrong' : 'wrongMore'));
    choice = [...s.button(-136, -311, 256, 72, t('stepBack'), L.tool, 'takeback', () => back(), { look: 'lamp', size: 28, quiet: true }), ...s.button(136, -311, 256, 72, t('give'), L.tool, 'give', () => {
      const n = ctx.save.get('crooked', 0) + 1; ctx.save.set('crooked', n);
      hear(ctx, 'hang'); fresh(); tell(t('given', n));
    }, { size: 28 })];
  };
  /** Somebody behind the window puts a finger on one piece and says how often it is there. */
  const help = (): void => {
    const way = solve(level.holes, level.folds, level.tools);
    if (!way) return;
    const v = way.snips[Math.max(0, way.snips.length - 1 - hints)], cells = new Set(snipAt(v.folds, v.tool, v.hold, v.x, v.y)!.flatMap((c) => shadows(v.folds, c))), b = new Brush(SIDE, SIDE, 1.6);
    hints++;
    b.at(6, 6, () => { outline(b, cells, GOAL.k, INK, 9, 0); outline(b, cells, GOAL.k, '#7cf0c0', 5.5, 0); });
    paint(ctx).write('hintmark', b.pixels(), { width: SIDE, height: SIDE });
    hintPic?.kill();
    hintPic = s.sheet.add(ctx.world.spawn({ x: GOAL.x, y: GOAL.y, image: 'hintmark', layer: L.table + 4 }));
    tell(t('hint' + 2 ** v.folds.length));
  };

  const win = async (): Promise<void> => {
    over = true; clean(); paper.clearGrips(); blades.hide();
    const stars = used <= level.least ? 3 : used === level.least + 1 ? 2 : 1, all = best(ctx), had = all[order.id] ?? 0, before = order.map >= 0 && nextWindow(ctx) >= 0;
    if (first) ctx.save.set('intro', 1); else { all[order.id] = Math.max(had, stars); ctx.save.set('best', all); }
    ctx.platform.event('level_end', { level: order.id, clear: true, snips: used, least: level.least });
    person.kill(); person = s.pic('glad' + (house === 5 && doneIn(ctx, 5) < 3 ? 5 : house), -564, -108, L.tool, 0.56);
    if (house === 5 && doneIn(ctx, 5) < 3) person.setImage('who5');
    tell(t('fits'));
    await s.run(0.75, () => undefined);
    const end = before && LEVELS.every((_l, i) => all['m' + i]);
    s.steer = false;
    ctx.platform.mayLeave(true);
    s.open(() => result(stars, end));
  };
  const result = (stars: number, end: boolean): void => {
    const z = L.over;
    s.pic('night', 0, 0, z);
    snowfall(s, 12, z + 0.5);
    s.pic('frame', -318, -10, z + 1);
    const sheet = s.sheet.add(ctx.world.spawn({ x: -318, y: 10, image: sheetPicture(ctx, 'hung', 440, inCells(goal), look, true), layer: z + 3 }));
    void s.run(0.55, (k) => { const e = easeBoth(k); sheet.x = -318 * e; sheet.y = 6 + 4 * e; sheet.scaleX = sheet.scaleY = 1.2 - 0.2 * e; sheet.angle = -7 * Math.sin(e * Math.PI); }).then(() => { if (!sheet.alive) return; hear(ctx, 'hang'); hear(ctx, 'lamp', { volume: 0.7 }); s.fx.burst('dust', -318, -210); });
    hear(ctx, 'win', { volume: 0.8 });
    const moved = house !== 5 || doneIn(ctx, 5) === 3;
    s.pic((moved ? 'glad' : 'who') + house, 124, 206, z + 2, 1.05);
    s.print(440, 262, order.map >= 0 ? houseName(ctx, house, s.lang) : first ? houseName(ctx, 11, s.lang) : order.name, 40, CREAM, z + 2, 370);
    if (!first) for (let i = 0; i < 3; i++) { const a = s.pic(i < stars ? 'scrap' : 'noscrap', 358 + i * 82, 184, z + 2, 1.15); if (i < stars) { a.scaleX = a.scaleY = 0; void s.run(0.3, (k) => { a.scaleX = a.scaleY = easeOut(k) * (1 + 0.25 * Math.sin(k * Math.PI)); }, 0.7 + i * 0.2).then(() => hear(ctx, 'scrap', { volume: 0.5, rate: 1 + i * 0.12 })); } }
    if (!first) { s.plate('dim', 440, 122, 392, 48, z + 1.5); s.text(440, 122, used <= level.least ? t('least', used) : t('more', used, level.least), 24, CREAM, z + 2, { width: 380, max: 1 }); }
    s.plate('say', 320, 2, 580, 136, z + 2);
    s.text(320, 2, end ? t('end') : order.map >= 0 ? say(TALES[order.map], s.lang) : t('fits'), 30, INK, z + 3, { width: 530, max: 3 });
    const n = first ? 0 : order.map >= 0 ? nextWindow(ctx, order.map) : -1, on = n >= 0;
    if (on) s.button(320, -132, 440, 96, t('next'), z + 2, 'next', () => ctx.goto('play', orderOf(ctx, n, s.lang)), { look: 'primary', size: 40, first: true });
    s.button(on ? 206 : 320, on ? -246 : -132, on ? 214 : 440, on ? 76 : 96, t(order.back === 'daily' ? 'back' : 'toStreet'), z + 2, 'tostreet', () => ctx.goto(order.back, { house: Math.max(0, house) }), on ? { size: 25, back: true } : { look: 'primary', size: 38, first: true, back: true });
    s.button(on ? 434 : 320, -246, 214, 76, t('again'), z + 2, 'again', () => ctx.goto('play', order), { size: 25 });
  };

  // ───────── The pattern, larger, and the pencils ─────────

  const enlarge = (): void => {
    if (busy || paper.busy || over) return;
    let colour = 1, tint: Actor[] = [], button: Actor[] = [], down = false, to = 0;
    s.steer = false; hear(ctx, 'page', { volume: 0.6 });
    s.open((close) => {
      const z = L.over, k = 52, cx = -190;
      const veil = s.plate('veil', 0, 0, 1290, 730, z);
      veil.onTap(() => undefined);
      s.pic('pane', cx, 0, z + 1, 2);
      s.sheet.add(ctx.world.spawn({ x: cx, y: 0, image: sheetPicture(ctx, 'goalBig', k * 12, inCells(goal), look, true), layer: z + 2 }));
      for (let i = 1; i < 12; i++) for (const h of [0, 1]) { const a = s.box(cx + (h ? 0 : (i - 6) * k), h ? (i - 6) * k : 0, h ? 12 * k : i === 6 ? 3 : 1.4, h ? (i === 6 ? 3 : 1.4) : 12 * k, INK, z + 2.5); a.alpha = i === 6 ? 0.55 : 0.28; }
      if (paper.folds) { const b = new Brush(640, 640, 1), p = corners(paper.folds).map((v) => 8 + v * k); b.line(poly(p), 11, INK, 0.75).line(poly(p), 6, '#ffffff'); paint(ctx).write('inhandBig', b.pixels(), { width: 640, height: 640 }); s.sheet.add(ctx.world.spawn({ x: cx, y: 0, image: 'inhandBig', layer: z + 4 })); }
      const mine = s.sheet, within = (fn: () => void): Actor[] => { const was = s.sheet; s.sheet = mine; const n = mine.actors.length; fn(); s.sheet = was; return mine.actors.slice(n); };
      const drawBig = (): void => { for (const a of tint) a.kill(); tint = within(() => marks.forEach((m, c) => { if (m) s.pic('tint' + (m - 1), cx + (c % N - 5.5) * k, -(Math.floor(c / N) - 5.5) * k, z + 3, k / 48); })); };
      const drawPencils = (): void => { for (const a of button) a.kill(); button = within(() => [1, 2, 3, 0].forEach((m, i) => { const x = 400 + (i % 2) * 124, y = 96 - Math.floor(i / 2) * 112, f = s.plate(colour === m ? 'toolOn' : 'tool', x, y, 112, 100, z + 2); s.pic(m ? 'pencil' + (m - 1) : 'rubber', x, y, z + 3, 1.15); s.press([f], 112, 100, 'pencil-' + m, () => { colour = m; drawPencils(); }); })); };
      s.plate('say', 462, 246, 300, 176, z + 1);
      s.text(462, 246, t(pencils ? 'look' : 'lookOnly'), 25, INK, z + 2, { width: 272, max: 5 });
      if (pencils) { drawBig(); drawPencils(); s.button(462, -122, 236, 70, t('wipe'), z + 2, 'wipe', () => { marks = marks.map(() => 0); drawBig(); hear(ctx, 'pencil', { volume: 0.4 }); }, { size: 25 }); }
      s.button(462, -258, 290, 96, t('resume'), z + 2, 'close', () => { close(); s.steer = true; drawTints(); }, { look: 'primary', size: 36, first: true, back: true });
      if (pencils) s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: () => {
        const p = ctx.input.pointer, u = Math.floor((p.x - cx) / k + 6), v = Math.floor(6 - p.y / k), c = v * N + u;
        if (!p.down && !p.pressed) { down = false; return; }
        if (u < 0 || v < 0 || u >= N || v >= N || s.calm > 0) return;
        if (!down) { down = true; to = marks[c] === colour ? 0 : colour; }
        if (marks[c] !== to) { marks[c] = to; drawBig(); hear(ctx, 'pencil', { volume: 0.25 }); }
      } }));
    });
  };
  const pause = (): void => {
    if (over || paper.busy) return;
    ctx.platform.mayLeave(true); s.steer = false;
    s.open((close) => {
      s.plate('veil', 0, 0, 1290, 730, L.over);
      s.pic('scissors', -440, -40, L.over + 1, 2.6);
      s.print(0, 210, t('pause'), 62, CREAM, L.over + 1, 900);
      s.button(0, 70, 460, 100, t('resume'), L.over + 1, 'resume', () => { close(); s.steer = true; }, { look: 'primary', size: 40, first: true, back: true });
      s.button(0, -56, 460, 84, t('reset'), L.over + 1, 'reset', () => ctx.goto('play', order), { size: 32 });
      s.button(0, -162, 460, 84, first ? t('back') : t(order.back === 'daily' ? 'back' : 'toStreet'), L.over + 1, 'leave', () => ctx.goto(first ? 'title' : order.back, { house: house }), { size: 32 });
    }, () => ctx.platform.mayLeave(false));
  };

  // ───────── Shown once: where to put the finger ─────────

  const show = (g?: { x: number; y: number; fold: string; opens: boolean }): void => {
    demo?.kill();
    const a = demo = s.pic('finger', 0, 0, L.over - 2), c = paper.place(6, 6), tip = paper.place(...blades.middle());
    const [x0, y0, x1, y1] = g ? [g.x, g.y, g.fold === 'V' ? 2 * c.x - g.x + (g.opens ? 40 : 0) : g.x, g.fold === 'H' ? 2 * c.y - g.y : g.y] : [tip.x, tip.y, tip.x, tip.y];
    void s.run(2, (k) => { if (!a.alive) return; const e = easeBoth(clamp((k - 0.2) / 0.55, 0, 1)); a.x = x0 + (x1 - x0) * e + 8; a.y = y0 + (y1 - y0) * e - 46 - (g ? 0 : 14 * Math.abs(Math.sin(k * Math.PI * 2))); a.alpha = k < 0.1 ? k * 10 : k > 0.88 ? (1 - k) / 0.12 : 1; }, 0.5).then(() => { if (a.alive) a.kill(); });
  };

  // ───────── Every frame ─────────

  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
    const { input } = ctx, p = input.pointer;
    if (s.depth || over) return;
    if (p.pressed) { demo?.kill(); if (pick) { pick.kill(); pick = null; picked = -1; } }
    const had = paper.busy, was = snap();
    if (paper.hand(!busy && s.calm <= 0)) { if (!had && paper.busy) { if (begun) past.push(was); clean(); } blades.hide(); blades.drop(); return; }
    if (busy || paper.busy) return;
    const at = blades.x + blades.y * N;
    if (blades.step(dt)) void cut();
    if (at !== blades.x + blades.y * N) { pick?.kill(); pick = null; picked = -1; }
    if (input.pressed('fold') && paper.grips.length) { picked = (picked + 1) % paper.grips.length; pick?.kill(); const g = paper.grips[picked]; pick = s.pic('pick', g.x, g.y, L.paper + 4); hear(ctx, 'tap', { volume: 0.3 }); }
    if (input.pressed('use') || input.pressed('try')) { const g = picked >= 0 ? paper.grips[picked] : null; if (!g) void cut(); else { pick?.kill(); pick = null; picked = -1; if (g.opens) void openUp(); else void paper.bend(g.fold); } }
    if (input.pressed('open')) void openUp();
    if (input.pressed('undo')) back();
    if (input.pressed('look')) enlarge();
    if (input.pressed('light') && canLight) hold2light();
    if (input.pressed('nextKind') && tools.length > 1) { blades.take(tools[(tools.indexOf(blades.tool) + 1) % tools.length]); drawKinds(); }
    for (let i = 0; i < tools.length; i++) if (input.pressed('kind' + (i + 1))) { blades.take(tools[i]); drawKinds(); }
  } }));

  for (const n of ['dotFull', 'dotHalf', 'scissorsShut', 'finger']) picture(ctx, n);
  drawKinds();
  if (first) paper.folds = 'V';
  paper.refresh();
  const v = paper.view;
  after();
  blades.near(v.x, v.y);
  tell(first ? say(FIRST, s.lang) : say(TEACH[order.map] ?? ASKS[(order.map + 5) % 5], s.lang));
  if (first) { blades.near(3, 6); void s.run(0.4, () => undefined).then(() => show()); }
  else if (order.map === 0 && !best(ctx).m0) void s.run(0.4, () => undefined).then(() => show(paper.grips.find((g) => g.fold === 'V')));
}

/** What falls out: the shape of the scissors, in the colour of the paper. */
function piece(tool: number, hold: number, color: number, back: boolean): ReturnType<Brush['pixels']> {
  const b = new Brush(4 * 44, 4 * 44, 1), c = [['#d3222e', '#e67880'], ['#2f62b8', '#86a4d6'], ['#1d8a5f', '#7bbb9f'], ['#8f46a8', '#bd90ca'], ['#e58f16', '#efbc75'], ['#e0628a', '#ec9fb7'], ['#e9eef0', '#b9c9d3']][color][back ? 1 : 0];
  for (const [x, y] of HOLDS[tool][hold]) b.fill(poly([x * 44 - 0.5, y * 44 - 0.5, x * 44 + 44.5, y * 44 - 0.5, x * 44 + 44.5, y * 44 + 44.5, x * 44 - 0.5, y * 44 + 44.5]), c);
  return b.pixels();
}
