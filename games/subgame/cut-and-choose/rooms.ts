// You Cut, I Choose, the title, the book of guests, the tray of things for candy papers, pairs, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CHERRY, MILK, PEOPLE, PLUM } from './art';
import { Board } from './board';
import { GUESTS, lay, mine, taste } from './guests';
import { easeBack, FAINT, L, Stage } from './kit';
import { People } from './play';
import { showHelp } from './pieces';
import { canBuy, cost, finished, load, store } from './progress';
import { bestCuts, dice } from './rules';
import { hear, music } from './sounds';
import { BOOK, ENDING, GUEST, RECIPE, SHAPE, TOOLS } from './words';

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), old = p.done > 0 || !!p.visits['0']; s.menu = true; s.first = 'start'; music(ctx); ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(0) });
  // Behind the title a cake is cut again and again.
  const crowd = new People(s, [0, 16], 0.62), board = new Board(s); let n = 0; const show = async (): Promise<void> => { for (;;) { const T = lay(n % 3, 0), c = T.cakes[n % 4]; await board.show(c); await s.wait(1); await board.watch(bestCuts(c, mine(GUESTS[0]), [taste(GUESTS[n % 3], 0, 0)], dice(3), 300).cuts); await s.wait(0.5); const k = n % 2; crowd.mood(k, 'yum'); await Promise.all([board.send(0, -165, 90, 0.55), board.send(1, 165, 90, 0.55)]); await s.wait(1.4); crowd.mood(k, 'calm'); board.clear(); n++; } }; void show();
  const lines = s.say('title').split('\n'), z = Math.min(116, 640 / Math.max(...lines.map((l) => s.wide(l)))); lines.forEach((l, i) => { const a = s.sign(0, 632 - i * z * 0.98 - z * 0.05, l, z, i ? CHERRY : PLUM, L.hud + 1, MILK); void s.run(0.4, (k) => { a.scaleX = a.scaleY = easeBack(k); }, i * 0.15); });
  const rows: [string, string, () => void][] = []; const help = (): void => showHelp(s, () => { s.first = 'start'; });
  s.sheet(0, -524, 700, 350, L.hud); const sub = s.say('subtitle'); s.text(0, -386, sub, Math.min(32, 640 / s.wide(sub)), PLUM, L.hud + 1);
  s.button(0, -468, 600, 108, s.say(!old ? 'start' : finished(p) ? 'book' : 'goOn'), 'red', L.hud + 1, 'start', () => { if (!old) ctx.goto('play', { guest: 0 }); else ctx.goto('book', {}); });
  rows.push(['duo', 'blue', () => ctx.goto('duo')], ['help', 'green', help]); rows.forEach(([k, c, fn], i) => s.button(i ? 155 : -155, -596, 290, 96, s.say(k), c, L.hud + 1, k, fn));
}
const head = (s: Stage, title: string, candy: number, back: () => void): void => { s.sheet(0, 634, 700, 112, L.hud); s.button(-290, 636, 88, 84, '', 'dark', L.hud + 1, 'back', back, 'i-back'); s.sign(-50, 638, title, Math.min(50, 330 / s.wide(title)), CHERRY, L.hud + 1); s.pic('candy', 190, 636, L.hud + 1, 0.8); s.sign(272, 638, String(candy), 44, PLUM, L.hud + 1); };

/** One page for each guest; small faces below to leaf through. */
export function bookScene(ctx: Ctx, data?: { at?: number; fresh?: boolean }): void {
  const s = new Stage(ctx), p = load(ctx), at = Math.max(0, Math.min(14, data?.at ?? Math.min(14, p.done))), open = at <= p.done, g = GUESTS[at], [name, hello] = GUEST[at], many = PEOPLE[at]; s.menu = true; s.first = 'invite'; music(ctx);
  ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(at) }); head(s, s.say('book'), p.candy, () => ctx.goto('title')); const go = (to: number): void => ctx.goto('book', { at: to });
  s.sheet(0, 170, 660, 760, L.plate, MILK); const no = s.say('guest', at + 1); s.text(0, 510, no, 32, FAINT, L.plate + 1);
  if (open) {
    const k = many.length === 1 ? 1.12 : many.length === 2 ? 0.95 : 0.72; many.forEach((w, i) => { const a = s.pic(`who-${w}-${p.done > at ? 'yum' : 'calm'}`, (i - (many.length - 1) / 2) * 260 * k * 0.86, 270, L.plate + 1, k); if (data?.fresh) { a.alpha = 0; void s.run(0.4, (q) => { a.alpha = q; a.y = 230 + 40 * easeBack(q); }, 0.15 + i * 0.12); } });
    const nm = s.pick(name); s.sign(0, 30, nm, Math.min(54, 580 / s.wide(nm)), PLUM, L.plate + 1); s.text(0, -52, s.fold(s.pick(hello), 32, 560), 32, FAINT, L.plate + 1);
    const best = p.best[String(at)], unit = g.exact ? '%' : ''; if (best !== undefined) { const w = s.say('best', best + unit); s.text(p.both.includes(at) ? -70 : 0, -142, w, 34, PLUM, L.plate + 1); if (p.both.includes(at)) s.pic('both', 130, -142, L.plate + 1, 0.8); if (p.done > at) s.pic('heart', 262, 486, L.plate + 1, 1.1); }
  } else { s.pic('i-lock', 0, 250, L.plate + 1, 2); s.text(0, 60, s.say('locked'), 40, FAINT, L.plate + 1); }
  if (at > 0) s.button(-296, -262, 104, 104, '', 'dark', L.hud, 'prev', () => go(at - 1), 'i-back'); if (at < 14) s.button(296, -262, 104, 104, '', 'dark', L.hud, 'nextpage', () => go(at + 1), 'i-next');
  const from = Math.max(0, Math.min(10, at - 2)); for (let i = from; i < from + 5; i++) { const x = (i - from - 2) * 92, all: Actor[] = [s.sheet(x, -262, 84, 100, L.plate, i === at ? '#f7d67e' : i <= p.done ? MILK : '#d9d2e2')]; if (i <= p.done) all.push(s.pic(`who-${PEOPLE[i][0]}-calm`, x, -258, L.plate + 1, 0.26)); else all.push(s.pic('i-lock', x, -262, L.plate + 1, 0.8)); s.tappable(all, 'g' + i, 84, 100, () => go(i)); }
  const shapes = p.shapes, extra = open && p.done > at && shapes.length > 1; let shape = 0;
  if (extra) { const label = (): string => s.pick(SHAPE[shapes[shape]]); let b: Actor[] = []; const draw = (): void => { for (const a of b) a.kill(); b = s.button(0, -372, 420, 84, `${s.say('shape')}: ${label()}`, 'gold', L.hud, 'shape', () => { shape = (shape + 1) % shapes.length; s.first = 'shape'; draw(); }); }; draw(); }
  if (open) s.button(0, extra ? -480 : -430, 520, 110, s.say(p.visits[String(at)] ? 'again' : 'invite'), 'red', L.hud, 'invite', () => ctx.goto('play', { guest: at, shape: shapes[shape] }));
  const list: [string, string, () => void][] = []; if (p.tools.length || p.book || canBuy(p)) list.push(['shop', 'green', () => ctx.goto('shop', { at: at })]); if (p.ended) list.push(['pairs', 'blue', () => ctx.goto('pairs')]);
  const w = list.length > 1 ? 320 : 460; list.forEach(([k, c, fn], i) => s.button((i - (list.length - 1) / 2) * 340, -614, w, 100, s.say(k), c, L.hud, k, fn)); if (canBuy(p)) { const a = s.pic('candy', -(list.length - 1) * 170 + w / 2 - 6, -574, L.hud + 3, 0.7); s.each(() => { a.angle = Math.sin(ctx.time.now * 2) * 12; }); }
}

export function shopScene(ctx: Ctx, data?: { at?: number; got?: number }): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; s.first = data?.got === undefined ? 'back' : 't' + data.got; music(ctx); ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(2) }); head(s, s.say('shop'), p.candy, () => ctx.goto('book', { at: data?.at }));
  if (data?.got !== undefined) hear(ctx, 'buy', { volume: 0.7 }); const again = (i: number): void => { store(ctx, p); ctx.goto('shop', { at: data?.at, got: i }); };
  TOOLS.forEach(([name, how], i) => {
    const y = 486 - i * 156, c = cost(p, i), own = i < 5 && !c, full = i > 4 && !c, on = p.pack.includes(i), nm = s.pick(name) + (i === 5 ? ` ${Math.min(3, p.book + (full ? 0 : 1))}/3` : i === 6 && !full ? ` · ${s.pick(SHAPE[p.shapes.length])}` : ''), what = i === 5 ? BOOK[Math.min(2, p.book)] : how;
    s.sheet(0, y, 690, 144, L.plate, own && on ? '#fbe6b0' : MILK); s.pic('tool-' + i, -272, y, L.plate + 1, 1); const z = Math.min(40, 330 / s.wide(nm)); s.sign(-200, y + 36, nm, z, PLUM, L.plate + 1, '', 360); const f = s.fold(s.pick(what), 26, 340); s.text(-20, y - 24, f, 26, FAINT, L.plate + 1, 'left', 360);
    if (c) s.button(258, y, 152, 96, String(c), p.candy >= c ? 'red' : 'off', L.plate + 1, 't' + i, () => { if (p.candy < c) { hear(ctx, 'nope'); return; } p.candy -= c; if (i < 5) { p.tools.push(i); if (p.pack.length < 2) p.pack.push(i); } else if (i === 5) p.book++; else p.shapes.push(p.shapes.length); ctx.platform.event('upgrade', { tool: i }); again(i); });
    else if (own) s.button(258, y, 152, 96, s.say(on ? 'worn' : 'take'), on ? 'gold' : 'green', L.plate + 1, 't' + i, () => { p.pack = on ? p.pack.filter((q) => q !== i) : [...p.pack, i].slice(-2); again(i); }); else s.pic('heart', 258, y, L.plate + 1, 1);
  });
  const w = s.say('pack'); s.sheet(0, -614, 600, 70, L.plate); s.text(0, -614, w, Math.min(32, 540 / s.wide(w)), PLUM, L.plate + 1);
}

/** Any two guests together, once grandmother has been here. */
export function pairsScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), all = GUESTS.map((_, i) => i).filter((i) => PEOPLE[i].length === 1); s.menu = true; let took: number[] = []; s.first = 'w0'; music(ctx); ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(3) }); head(s, s.say('pairs'), p.candy, () => ctx.goto('book', {}));
  const w = s.say('pairTwo'); s.sheet(0, 516, 560, 70, L.plate); s.text(0, 516, w, Math.min(34, 500 / s.wide(w)), PLUM, L.plate + 1); let made: Actor[] = [];
  const draw = (): void => {
    for (const a of made) a.kill(); made = []; all.forEach((i, j) => { const x = (j % 5 - 2) * 138, y = 360 - Math.floor(j / 5) * 206, on = took.includes(i); made.push(...s.tappable([s.sheet(x, y, 128, 190, L.plate, on ? '#f7d67e' : MILK), s.pic(`who-${PEOPLE[i][0]}-${on ? 'yum' : 'calm'}`, x, y + 4, L.plate + 1, 0.45)], 'w' + j, 128, 190, () => { took = on ? took.filter((q) => q !== i) : [...took, i].slice(-2); s.first = took.length === 2 ? 'go' : 'w' + j; draw(); })); });
    if (took.length === 2) { const two = [...took].sort((a, b) => a - b) as [number, number], b = p.best[`p${two[0]}-${two[1]}`], nm = `${s.pick(GUEST[two[0]][0])} + ${s.pick(GUEST[two[1]][0])}`; made.push(s.sheet(0, -372, 660, 110, L.plate), s.text(0, -350, nm, Math.min(36, 600 / s.wide(nm)), PLUM, L.plate + 1), s.text(0, -396, b === undefined ? '' : s.say('best', b), 30, FAINT, L.plate + 1), ...s.button(0, -540, 520, 112, s.say('invite'), 'red', L.hud, 'go', () => ctx.goto('play', { pair: two }))); }
  }; draw();
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx); s.menu = true; p.ended = true; store(ctx, p); music(ctx); ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(2) });
  // Everybody comes once more for a picture.
  const line = PEOPLE.flat().filter((w) => w !== 17); line.forEach((w, i) => { const row = i < 6 ? 0 : i < 12 ? 1 : 2, n = row < 2 ? 6 : 5, c = row === 0 ? i : row === 1 ? i - 6 : i - 12, x = (c - (n - 1) / 2) * 118, y = 560 - row * 118, a = s.pic(`who-${w}-yum`, x, y, L.guest + row, 0.5); a.alpha = 0; void s.run(0.3, (k) => { a.alpha = k; a.y = y + 20 * (1 - easeBack(k)); }, 0.2 + i * 0.12).then(() => { if (i % 4 === 0) hear(ctx, 'yum', { volume: 0.3, rate: 0.8 + i * 0.04 }); }); }); s.pic('who-17-yum', 0, 150, L.plate, 1.05);
  s.sheet(0, -230, 690, 330, L.hud); ENDING.forEach((q, i) => { const w = s.pick(q), a = s.text(0, -146 - i * 84, w, Math.min(36, 640 / s.wide(w)), i === 2 ? CHERRY : PLUM, L.hud + 1); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 2.6 + i * 1.5); });
  void s.wait(7.4).then(() => { hear(ctx, 'both'); s.fx.burst({ image: s.art.need('heart'), count: 12, speed: [120, 320], life: [0.7, 1.1], size: [50, 16], gravity: -160 }, 0, -470); const r = s.pic('recipe', -230, -510, L.hud, 0.9); r.angle = -5; const w = s.say('all15', p.both.length), t = s.pick(RECIPE); s.sheet(110, -462, 440, 130, L.hud); s.text(110, -440, t, Math.min(30, 400 / s.wide(t)), PLUM, L.hud + 1); s.text(110, -506, w, Math.min(27, 400 / s.wide(w)), FAINT, L.hud + 1); s.first = 'end'; s.button(110, -604, 400, 104, s.say('close'), 'red', L.hud, 'end', () => ctx.goto('book', { at: 14 })); });
  ctx.platform.event('game_end', { both: p.both.length });
}
