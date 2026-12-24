// One jar on the counter: hold a sweet to see what would come down, let go to eat it.

import type { Actor, Ctx } from '../../../engine/api/core';
import { cellOf, pic, ready } from './art';
import { AMBER, CREAM, easeOut, Heap, INK, lengthOf, NIGHT, PAPER, RED, SOFT, Stage, wrap, Z, type Button, type Spot } from './kit';
import { bite, canEat, copy, costOf, count, finished, heaps, JARS, take, unpack, type Cell, type Jar, type Kind, type Task } from './rules';
import { hear, step, tune } from './sounds';
import { bottomOpen, chapterOf, current, finish, has, load, once, open, save, starsOf, type Step } from './state';
import { CALLS, GUESTS, MINE, OOPS } from './words';

/** The wall and the counter at a given hour. */
export function shop(s: Stage, chapter: number, counter = true): void { pic(s.ctx, 'wall' + Math.min(4, Math.floor(chapter / 2)), 0, 0, Z.back); if (counter) pic(s.ctx, 'counter', 0, -540, Z.far); }
/** A button with a picture instead of words. */
export function tool(s: Stage, x: number, y: number, name: string, tag: string, go: () => void, main = false, w = 86): Button { const b = s.button({ x: x, y: y, w: w, h: 80, label: '', layer: Z.hud, tag: tag, go: go, main: main }); const a = pic(s.ctx, name, x, y + 2, Z.hud + 3, 0.74); b.all.push(a); const kill = b.kill; return { ...b, kill: () => { kill(); if (a.alive) a.kill(); } }; }
/** After which jar the telephone rings. */
const RING: Record<number, number> = { 2: 3, 6: 0, 12: 1, 17: 4, 24: 5, 27: 2 };

interface Sweet { a: Actor; k: Kind; n: number; mark: Actor[]; dy: number }
interface Before { jar: Jar; left: number; packed: number; steps: Step[]; notes: number[][] }

export function playScene(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { id?: number; own?: number }, s = new Stage(ctx), g = load(ctx), mine = d.own !== undefined ? g.own[d.own] : undefined, made = mine ? unpack(mine.code) : null;
  const id = d.id ?? current(g), task: Task = made ? { ...JARS[0], id: 0, cols: made.jar.length, rows: made.jar[0].length, bites: made.bites, jar: made.jar, need: Math.max(3, Math.floor(mine!.most * 0.7)), gold: Math.max(4, Math.ceil(mine!.most * 0.92)), best: mine!.most, walk: [], packs: 0, low: 0 } : JARS[id - 1];
  const own = !!made, chapter = own ? 7 : chapterOf(id), guest = GUESTS[chapter], cell = cellOf(task.cols, task.rows), size = cell / 108, tall = task.rows * cell + 34, JY = -440 + tall / 2 + 20, base = JY - 14 - tall / 2 + 13 + cell / 2, music = tune(ctx, chapter), deepest = !own && bottomOpen(g);
  const X = (c: number): number => (c - (task.cols - 1) / 2) * cell, Y = (r: number): number => base + r * cell;
  shop(s, chapter); ctx.platform.mayLeave(true); pic(ctx, `jar-${task.cols}x${task.rows}`, 0, JY, Z.thing - 4); pic(ctx, `front-${task.cols}x${task.rows}`, 0, JY, Z.water + 6); ready(ctx, 'ring'); ready(ctx, 'bitten');

  // ───────── who is asking, and for how many ─────────
  const leave = (): void => { music.stop(); ctx.goto(own ? 'own' : 'shelf', { id: id }); }; s.onBack = leave;
  s.button({ x: -290, y: 588, w: 112, h: 74, label: '<', size: 40, layer: Z.hud, tag: 'back', go: leave }); tool(s, 296, 588, 'g-redo', 'redo', () => fill(true));
  const title = own ? s.say('mine', d.own! + 1) : `${id}  ${s.line(guest.name)}`; s.panel(0, 588, 400, 74, Z.hud, PAPER); s.text(0, 589, title, Math.min(36, 350 / lengthOf(title, 1)), INK, Z.hud + 2);
  if (!own) pic(ctx, 'c' + chapter, -288, 462, Z.hud - 2, 0.66); let face = pic(ctx, 'xm-calm', 288, 462, Z.hud - 2, 0.66); const mouth = { x: 288, y: 448 };
  function feel(m: string): void { face.kill(); face = pic(ctx, 'xm-' + m, 288, 462, Z.hud - 2, 0.66); }
  s.panel(0, 466, 416, 148, Z.hud, PAPER); const plate = new Heap(), goals = new Heap(); let calm = 0;
  function tell(t: string, hold = 0): void { plate.clear(); let z = 29; while (z > 24 && wrap(t, z, 372).split('\n').length > 2) z--; plate.add(s.text(0, 440, wrap(t, z, 372), z, INK, Z.hud + 2)); calm = hold; }
  const usual = (): void => tell(own ? s.say('best', mine!.best || '-') : deepest ? s.say('least', Math.min(task.low, g.low[id] ?? 99)) : s.line(guest.jars[(id - 1) % 3]));
  function goal(): void {
    goals.clear(); const row: [string, string, number, boolean][] = [['star', String(task.need), 0.6, packed >= task.need], ['gold', String(task.gold), 0.34, packed >= task.gold]]; if (deepest) row.push(['empty', String(count(jar)), 0.36, false]); const w = 372 / row.length;
    row.forEach(([p, n, z, on], i) => { const x = -186 + w * (i + 0.5); const a = goals.add(pic(ctx, p, x - 34, 505, Z.hud + 2, z)); if (!on && i < 2) a.alpha = 0.7; goals.add(s.text(x + 24, 505, n, 40, on ? RED : INK, Z.hud + 2)); });
  }

  // ───────── bag and bites ─────────
  let jar: Jar = [], view: Sweet[][] = [], left = 0, packed = 0, shown = 0, steps: Step[] = [], past: Before[] = [], busy = false, over = false, free = false, tea = false, writing = false, wave = 0, epoch = 0;
  const BX = 262, BY = -500; const sack = pic(ctx, 'bag' + g.paper, BX, BY, Z.thing + 2, 1.12); s.panel(BX, BY - 24, 128, 66, Z.hud, PAPER); const sum = s.text(BX, BY - 24, '0', 46, RED, Z.hud + 2, { room: 120 }), many = s.text(BX - 112, BY + 4, '', 44, CREAM, Z.hud + 2, { room: 90 });
  const papers = new Heap(); function wrappers(): void { papers.clear(); const n = task.bites, two = n > 8, per = two ? 8 : n; for (let i = 0; i < n; i++) papers.add(pic(ctx, i < left ? 'bite' : 'bitten', -318 + (i % per) * (two ? 50 : 58), two ? -474 - Math.floor(i / per) * 47 : -490, Z.thing + 3, two ? 0.84 : 1.02)); }
  const tools = new Heap(), chalk = new Heap(); let slate = false, tie: Button | null = null;
  function shelfOfTools(): void {
    tools.clear(); let x = -302; if (has(g, 'pencil')) { tools.add(tool(s, x, -586, 'g-pencil', 'pencil', () => { writing = !writing; if (writing) tell(s.say('pencilOn')); else usual(); shelfOfTools(); }, writing)); x += 98; } if (has(g, 'tea') && !tea && past.length) { tools.add(tool(s, x, -586, 'g-tea', 'tea', sip)); x += 98; } if (has(g, 'board') && !own && g.runs[id]?.length) tools.add(tool(s, x, -586, 'g-board', 'board', () => { slate = !slate; draw(); shelfOfTools(); }, slate));
    if (packed >= task.need && !over && !free) { const fresh = !tie; tie = tool(s, 40, -586, 'g-tie', 'tie', () => { if (!busy && !over) void done(); }, false, 128); tools.add(tie); if (fresh) hear(ctx, 'star', { volume: 0.4 }); } else tie = null;
  }
  /** The slate with the last way through this jar, and its next bite marked in the jar. */
  function draw(): void {
    chalk.clear(); const run = g.runs[id]; if (!slate || !run) return; chalk.add(s.panel(0, 466, 416, 148, Z.hud + 6, NIGHT)); chalk.add(s.text(0, 517, s.say('lastrun'), 26, CREAM, Z.hud + 8, { dark: true })); let j = task.jar; const w = Math.min(46, 384 / run.length);
    run.forEach((q, i) => { const k = j[q.c][q.r], x = (i - (run.length - 1) / 2) * w; chalk.add(pic(ctx, 's-' + k, x, 472, Z.hud + 8, (w / 108) * 0.94)); chalk.add(s.text(x, 430, String(q.got), Math.min(28, w * 0.7), i === steps.length ? AMBER : CREAM, Z.hud + 8, { dark: true })); j = bite(j, q).jar; });
    const n = steps.length, same = steps.every((q, i) => run[i] && run[i].c === q.c && run[i].r === q.r); if (same && run[n] && !busy) chalk.add(pic(ctx, 'aim', X(run[n].c), Y(run[n].r), Z.water + 4, size * 1.04));
  }

  // ───────── the sweets ─────────
  function sweet(k: Kind, c: number, r: number): Sweet { return { a: pic(ctx, 's-' + k, X(c), Y(r), Z.thing + r * 0.01, size * 0.97), k: k, n: 0, mark: [], dy: 0 }; }
  function note(q: Sweet, n: number): void { for (const m of q.mark) m.kill(); q.mark = []; q.n = n; if (n) q.mark = [s.dot(0, 0, cell * 0.24, CREAM, Z.water), s.text(0, 0, String(n), Math.max(28, cell * 0.36), INK, Z.water + 1, { room: 60 })]; }
  function wipe(): void { for (const c of view) for (const q of c) { note(q, 0); q.a.kill(); } view = []; }
  function fill(sound: boolean): void {
    if (busy && !over) return; epoch++; wipe(); jar = copy(task.jar); left = task.bites; packed = shown = 0; steps = []; past = []; over = false; free = false; tea = false; busy = false; writing = false; sum.setText('0'); many.setText(''); feel('calm'); view = jar.map((c, x) => c.map((k, r) => sweet(k, x, r)));
    if (sound) { hear(ctx, 'shake', { volume: 0.6 }); busy = true; const e = epoch; view.forEach((c, x) => c.forEach((q, r) => { const y = Y(r); q.a.y = y + 700; void s.run(0.3, (k) => { if (q.a.alive) q.a.y = y + 700 * (1 - k * k); }, r * 0.022 + x * 0.012); })); void s.wait(0.62).then(() => { if (e === epoch) busy = false; }); }
    wrappers(); goal(); usual(); shelfOfTools(); draw(); ctx.platform.event('level_start', { level: own ? 'own' : id }); if (!own) { g.tries[id] = (g.tries[id] ?? 0) + 1; save(ctx); }
  }
  /** Lets everything down to where it belongs; what lands is flattened once and springs back. */
  function fall(): Promise<void> {
    let last = 0, n = 0; const G = 5400;
    view.forEach((c, x) => c.forEach((q, r) => { const from = q.a.y, to = Y(r); q.dy = 0; if (from - to < 1) { q.a.y = to; return; } const t = Math.sqrt((2 * (from - to)) / G); last = Math.max(last, t); const hit = n++; void s.run(t, (k) => { if (q.a.alive) q.a.y = from - (from - to) * k * k; }).then(() => { if (hit < 4) hear(ctx, 'land', { volume: 0.4, rate: step(x % 5) * 0.9 }); void s.run(0.16, (k) => { if (!q.a.alive) return; const z = Math.sin(k * Math.PI) * 0.12; q.a.scaleX = 1 + z * 0.7; q.a.scaleY = 1 - z; q.a.y = to - z * cell * 0.4; }); }); }));
    return s.wait(last + (last ? 0.17 : 0.02));
  }
  function arc(a: Actor, x: number, y: number, up: number, span: number, wait: number, small: number): Promise<void> { const x0 = a.x, y0 = a.y; a.layer = Z.effect; return s.run(span, (k) => { if (!a.alive) return; const q = k * k * (3 - 2 * k); a.x = x0 + (x - x0) * q; a.y = y0 + (y - y0) * q + Math.sin(q * Math.PI) * up; a.scaleX = a.scaleY = 1 + (small - 1) * q; }, wait).then(() => a.kill()); }

  async function eat(at: Cell): Promise<void> {
    if (busy || over) return; const k = jar[at.c]?.[at.r]; if (!k) return;
    if (writing) { const q = view[at.c][at.r], used = view.flat().map((v) => v.n); if (q.n) note(q, 0); else { let n = 1; while (used.includes(n)) n++; note(q, n); } hear(ctx, 'chalk', { volume: 0.4 }); return; }
    if (!free && !canEat(jar, at, left)) { hear(ctx, 'nope', { volume: 0.5 }); tell(k === 'H' ? s.say('hard') : s.say('nobite'), 2.4); return; }
    const e = epoch; busy = true; hand?.(); past.push({ jar: copy(jar), left: left, packed: packed, steps: steps.slice(), notes: view.map((c) => c.map((q) => q.n)) }); if (!free) left -= costOf(k); chalk.clear(); rings.clear();
    if (k === 'N' && once(ctx, g, 'bitter')) tell(s.say('bitter'), 3); hear(ctx, 'crunch', { volume: 0.7, rate: 0.94 + Math.random() * 0.12 });
    const [gone] = view[at.c].splice(at.r, 1); note(gone, 0); void arc(gone.a, mouth.x, mouth.y, 60, 0.34, 0, 0.3).then(() => { if (e !== epoch) return; feel('full'); void s.wait(0.9).then(() => { if (e === epoch && !over) feel(packed >= task.need ? 'glad' : 'calm'); }); }); wrappers();
    const before = packed; let j = copy(jar); take(j, [at]); wave = 0; await fall(); if (e !== epoch) return;
    while (!free) {
      const groups = heaps(j); if (!groups.length) break; const cells = groups.flat(), w = wave++; if (once(ctx, g, 'three')) tell(s.say('three'), 3.5); if (w) many.setText('×' + wave);
      const list = cells.map((h) => view[h.c][h.r]); view = view.map((c, x) => c.filter((_q, r) => !cells.some((h) => h.c === x && h.r === r))); take(j, cells);
      groups.forEach((_q, i) => hear(ctx, 'chime', { volume: 0.55, rate: step(w + i) * 0.75 })); void s.run(0.14, (z) => { for (const q of list) if (q.a.alive) q.a.scaleX = q.a.scaleY = 1 + 0.14 * Math.sin(z * Math.PI * 0.5); }); await s.wait(0.15); if (e !== epoch) return;
      list.forEach((q, i) => { note(q, 0); void arc(q.a, BX, BY + 40, 150, 0.42, i * 0.035, 0.45).then(() => { if (e !== epoch) return; shown++; sum.setText(String(shown)); hear(ctx, 'bag', { volume: 0.35, rate: 0.9 + 0.03 * i }); void s.run(0.12, (z) => { sack.scaleY = 1 - 0.05 * Math.sin(z * Math.PI); }); }); });
      packed += cells.length; const passed = packed >= task.need && packed - cells.length < task.need; await s.wait(0.1); await fall(); if (e !== epoch) return; goal(); if (passed) { feel('glad'); if (once(ctx, g, 'tie')) tell(s.say('tieable'), 5); }
    }
    jar = j; steps.push({ c: at.c, r: at.r, got: packed - before }); await s.wait(wave ? 0.3 : 0.05); if (e !== epoch) return; many.setText(''); goal();
    if (free) { busy = false; if (!count(jar)) void last(); return; }
    // Towards the bottom every last bite counts, even when nothing more can go into the bag.
    if (deepest ? left <= 0 || !jar.some((c, x) => c.some((_q, r) => canEat(jar, { c: x, r: r }, left))) : finished(jar, left)) { await s.wait(0.25); if (e === epoch) void done(); return; }
    busy = false; shelfOfTools(); draw(); if (id === 1 && steps.length === 1 && !own && packed < task.need && calm <= 0) usual(); if (s.at === null && ctx.input.device !== 'touch') near(at);
  }
  const near = (at: Cell): void => { const r = Math.min(at.r, jar[at.c].length - 1); if (r >= 0) s.lead(`c${at.c}r${r}`); };
  function sip(): void {
    const b = past.pop(); if (!b || busy || tea || over || free) return; tea = true; hear(ctx, 'tea', { volume: 0.6 }); epoch++; wipe(); jar = b.jar; left = b.left; packed = shown = b.packed; steps = b.steps; view = jar.map((c, x) => c.map((k, r) => { const q = sweet(k, x, r); note(q, b.notes[x]?.[r] ?? 0); return q; })); sum.setText(String(shown)); feel('calm'); wrappers(); goal(); tell(s.say('teaDone'), 2); shelfOfTools(); draw();
  }

  // ───────── the end of a jar ─────────
  async function done(): Promise<void> {
    if (over) return; over = true; busy = true; const e = epoch, ok = packed >= task.need, gold = packed >= task.gold, stay = count(jar), was = own ? 0 : starsOf(g, id), way = steps.slice(); let got = { sugar: 0, record: false, low: false }; const leastWas = Math.min(task.low, g.low[id] ?? 99), openWas = bottomOpen(g);
    if (own) { mine!.best = Math.max(mine!.best, packed); mine!.most = Math.max(mine!.most, packed); save(ctx); } else { if (!ok) { const keep = g.low[id]; got = finish(ctx, g, id, 0, stay); if (!deepest) { if (keep === undefined) delete g.low[id]; else g.low[id] = keep; } } else got = finish(ctx, g, id, packed, stay); if (way.length) { g.runs[id] = way; save(ctx); } }
    ctx.platform.event('level_end', { level: own ? 'own' : id, packed: packed, passed: ok, gold: gold, left: stay }); tools.clear(); tie = null; await s.wait(0.35); if (e !== epoch) return;
    s.deep++; const h = new Heap(), was2 = s.onBack, close = (): void => { h.clear(); s.deep--; s.onBack = was2; }; const T = ok ? (deepest || (bottomOpen(g) && !openWas) ? 880 : 800) : 700; h.add(s.box(0, 0, 2400, 2400, '#5a143080', Z.shade)); h.add(s.panel(0, 0, 640, T, Z.menu)); const top = T / 2;
    const head = ok ? s.say(gold ? 'gold' : 'tied') : s.say('short'); h.add(s.text(0, top - 72, head, Math.min(62, 560 / lengthOf(head, 1)), RED, Z.menu + 2, { font: s.lang === 'ja' ? 'body' : 'title' }));
    if (ok) {
      feel('glad'); hear(ctx, gold ? 'gold' : 'tie', { volume: 0.6 }); if (!own) h.add(pic(ctx, 'c' + chapter, -190, top - 226, Z.menu + 2, 0.98)); const b = h.add(pic(ctx, gold ? 'gold' : 'tied' + g.paper, own ? 0 : 130, top - 226, Z.menu + 2, 1.24)); void s.run(0.3, (k) => { if (b.alive) b.scaleX = b.scaleY = 0.7 + 0.3 * easeOut(k); });
      const n = gold ? 2 : 1; for (let k = 0; k < 2; k++) { const a = h.add(pic(ctx, k < n ? 'star' : 'star-off', -52 + k * 104, top - 390, Z.menu + 2, 1.3)); if (k < n && k >= was) void s.run(0.3, (q) => { if (a.alive) a.scaleX = a.scaleY = easeOut(q); }, 0.3 + k * 0.25).then(() => hear(ctx, 'star', { volume: 0.45, rate: 1 + k * 0.12 })); }
      h.add(s.text(0, top - 470, s.say('packed', packed) + (gold ? '' : `  /  ${task.gold}`), 36, INK, Z.menu + 2)); let y = top - 520; if (got.sugar) { h.add(pic(ctx, 'sugar', -44, y - 4, Z.menu + 2, 0.9)); h.add(s.text(26, y - 4, '+' + got.sugar, 38, RED, Z.menu + 2)); y -= 48; }
      if (deepest || (bottomOpen(g) && !openWas)) { const t = !openWas ? s.say('bottomOpen') : stay < leastWas ? s.say('newlow') : s.say('low', stay) + '  /  ' + leastWas, q = wrap(t, 28, 560); h.add(s.text(0, y - 4, q, 28, SOFT, Z.menu + 2)); }
    } else { feel('oops'); hear(ctx, 'oops', { volume: 0.5 }); h.add(pic(ctx, 'xm-oops', 0, top - 216, Z.menu + 2, 0.96)); h.add(s.text(0, top - 346, s.say('missing', task.need - packed), 38, INK, Z.menu + 2)); h.add(s.text(0, top - 396, s.line(OOPS[(g.tries[id] ?? 0) % OOPS.length]), 29, SOFT, Z.menu + 2)); }
    const next = JARS.find((t) => t.id > id && open(g, t.id) && starsOf(g, t.id) < 1)?.id ?? JARS.find((t) => open(g, t.id) && starsOf(g, t.id) < 1)?.id, on = async (go: () => void): Promise<void> => { close(); const c = RING[id]; if (ok && !own && c !== undefined && once(ctx, g, 'call' + c)) { hear(ctx, 'phone', { volume: 0.6 }); const gp = pic(ctx, 'c9', 0, 330, Z.menu + 8, 1.1); await s.ask(s.line(GUESTS[9].name), s.line(CALLS[c]), [s.say('yes')]); gp.kill(); } go(); };
    const redo = (): void => { close(); fill(true); }, all = ok && id === 30 && !own, main = ok ? (all ? 'all' : next ? 'next' : 'shelf') : 'again', B = -top;
    const btn = (x: number, y: number, w: number, key: string, tag: string, go: () => void, big = false): void => { h.add(s.button({ x: x, y: y, w: w, h: big ? 96 : 80, label: s.say(key), size: big ? 38 : 30, main: big, layer: Z.menu + 3, tag: tag, go: go })); };
    if (main === 'all') btn(0, B + 170, 420, 'all', 'all', () => { close(); void freely(); }, true); else if (main === 'next') btn(0, B + 170, 420, 'next', 'next', () => void on(() => { music.stop(); ctx.goto('play', { id: next }); }), true); else if (main === 'shelf') btn(0, B + 170, 420, 'back', 'shelf', () => void on(leave), true); else btn(0, B + 160, 480, 'again', 'again', redo, true);
    if (ok) { btn(-150, B + 66, 280, 'again', 'again', redo); if (main !== 'shelf') btn(150, B + 66, 280, own ? 'back' : 'shelf', 'shelf', () => void on(leave)); } else btn(0, B + 62, 280, own ? 'back' : 'shelf', 'shelf', () => void on(leave)); s.onBack = () => void on(leave); s.lead(main);
  }
  /** The last jar is a present: no counting any more. */
  async function freely(): Promise<void> { over = false; free = true; busy = false; papers.clear(); goals.clear(); tools.clear(); tell(s.say('allhint')); feel('glad'); if (!count(jar)) await last(); }
  async function last(): Promise<void> { over = true; const e = epoch; await s.wait(0.8); if (e !== epoch) return; hear(ctx, 'gold', { volume: 0.5 }); const a = pic(ctx, 'c9', -110, 330, Z.menu + 8, 1.05), b = pic(ctx, 'xm-glad', 110, 330, Z.menu + 8, 1.05); await s.ask(s.say('end'), s.line(GUESTS[9].jars[2]), [s.say('shelf')]); a.kill(); b.kill(); leave(); }

  // ───────── pressing ─────────
  const spots: Spot[][] = Array.from({ length: task.cols }, (_, c) => Array.from({ length: task.rows }, (_q, r) => s.spot({ x: X(c), y: Y(r), w: cell - 4, h: cell - 4, layer: Z.thing, tag: `c${c}r${r}`, grab: true, alive: () => jar[c] === undefined || r < jar[c].length || (busy && !over), go: () => void eat({ c: c, r: r }) })));
  const cellAt = (x: number, y: number): Cell | null => { const c = Math.round(x / cell + (task.cols - 1) / 2), r = Math.round((y - base) / cell); return c >= 0 && c < task.cols && r >= 0 && jar[c] && r < jar[c].length ? { c: c, r: r } : null; }, same = (a: Cell | null, b: Cell | null): boolean => !!a && !!b && a.c === b.c && a.r === b.r;
  const rings = new Heap(); let held: Cell | null = null, seen: Cell | null = null, since = 0, lens = false, hover = false, mx = 1e9, my = 0, hand: (() => void) | null = null;
  s.each((dt) => {
    if (calm > 0 && (calm -= dt) <= 0) usual(); const p = ctx.input.pointer, live = !busy && !over && s.deep === 0;
    if (live && p.pressed) held = cellAt(p.x, p.y); let now: Cell | null = null;
    if (held && p.down) { if (!same(held, cellAt(p.x, p.y))) held = null; }
    if (live) { const touch = ctx.input.device === 'touch'; if (!touch && Math.hypot(p.x - mx, p.y - my) > 3) { if (mx < 1e8) s.at = null; mx = p.x; my = p.y; hover = true; } if (s.at) hover = false; now = touch ? held : held ?? (hover && !p.down ? cellAt(p.x, p.y) : null); const f = s.at; if (!now && f && ctx.input.device !== 'touch') for (let c = 0; c < task.cols; c++) { const r = spots[c].indexOf(f); if (r >= 0 && r < jar[c].length) now = { c: c, r: r }; } }
    if (!same(now, seen) || !live) { if (seen || lens) { rings.clear(); lens = false; } seen = now; since = 0; } since += dt;
    const pressing = s.at && !held ? 0.55 : held ? 0.28 : 1e9;
    if (now && !lens && since > pressing && has(g, 'loupe') && !writing && jar[now.c][now.r] !== 'H') { lens = true; const j = copy(jar); take(j, [now]); for (const hp of heaps(j)) for (const q of hp) rings.add(pic(ctx, 'ring', X(q.c), Y(q.r), Z.water + 3, size)); }
    if (live) view.forEach((c, x) => c.forEach((q, r) => { const up = now && now.c === x && !writing && q.k && jar[x][now.r] !== 'H' ? (r > now.r ? (lens ? -cell : 15) : 0) : 0, z = now && now.c === x && now.r === r ? (lens ? 0.6 : 1.07) : 1; q.dy += (up - q.dy) * Math.min(1, dt * 16); q.a.y = Y(r) + q.dy; q.a.scaleX += (z - q.a.scaleX) * Math.min(1, dt * 16); q.a.scaleY = q.a.scaleX; q.a.alpha = lens && now && now.c === x && now.r === r ? 0.35 : 1; }));
    for (const c of view) for (const q of c) if (q.mark.length) for (const m of q.mark) { m.x = q.a.x + cell * 0.24; m.y = q.a.y - cell * 0.2; }
    if (held && !p.down) { const h = held; held = null; if (live) void eat(h); }
    if (s.deep === 0) { if (ctx.input.pressed('redo')) fill(true); if (ctx.input.pressed('undo') && has(g, 'tea') && !tea) sip(); if (ctx.input.pressed('pencil') && has(g, 'pencil') && !over && !free) { writing = !writing; if (writing) tell(s.say('pencilOn')); else usual(); shelfOfTools(); } }
  });

  fill(false); if (!own && g.tries[id] === 1 && id > 1 && !deepest && id % 4 === 0) void s.wait(3).then(() => { if (!steps.length && !over) tell(s.line(MINE[(id / 4) % MINE.length]), 3); });
  if (ctx.input.device !== 'touch') s.lead(id === 1 && !own ? 'c3r1' : `c${Math.floor(task.cols / 2)}r1`);
  // The very first bite is shown by a finger; it goes as soon as anything has been eaten.
  if (id === 1 && !own && !g.best[1]) { const w = task.walk[0], a = pic(ctx, 'aim', X(w.c), Y(w.r), Z.water + 4, size * 1.05), f = pic(ctx, 'hand', X(w.c) + 16, Y(w.r) - 54, Z.hud + 9, 1.2); let t = 0; s.each((dt) => { t += dt; f.y = Y(w.r) - 54 + Math.sin(t * 3) * 9; }, () => f.alive); tell(s.say('first')); hand = () => { a.kill(); f.kill(); hand = null; usual(); }; }
}
