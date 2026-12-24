// The days of a month: who stands at the door, which room they get, which wall comes down, lamps out, and the ledger at the end.

import type { Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { Inn, lookOf, weather } from './inn';
import { AMBER, clamp, CREAM, easeOut, Heap, INK, lengthOf, LIT, NIGHT, PAPER, RED, SOFT, Stage, wrap, Z } from './kit';
import { canKnock, DAYS, enter, fits, FULL_YEAR, GIFT, has as hasView, knock, KNOCK, LADY, LADY_DAY, LADY_MONTH, morning, near, PAY, putBack, REGULARS, suite, suites, twoRooms, wallCost, wallOf, type Guest, type View } from './rules';
import { hear, loop } from './sounds';
import { begin, goalsOf, guests, has, houseOf, keep, kindOf, load, once, save, startMonth, turnPage, yearOf } from './state';
import { BACK, LADY as TALE, MONTH } from './words';

export function playScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), y = yearOf(g) ?? begin(ctx, g), h = houseOf(g), kind = kindOf(g, y.month), goal = goalsOf(g)[y.month], rows4 = h.rows === 4, inn = new Inn(s, h, -196, rows4 ? 254 : 232, 828 / h.cols, rows4 ? 126 : 150, g.slot === 'second' ? 3 : 0), first = !g.told.includes('swipe');
  pic(ctx, 'sky' + [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][kind], 0, 0, Z.back); weather(s, kind); const tide = loop(ctx, kind === 5 || kind === 8 ? 'rain' : 'waves', 0.2), song = loop(ctx, 'song', 0.22); ctx.platform.mayLeave(true); if (!y.day) ctx.platform.event('level_start', { level: y.month + 1, inn: g.slot });
  const quit = (to: string, d?: unknown): void => { tide.stop(); song.stop(); ctx.goto(to, d); }, today = (): Guest[] => guests(g, y.day); let list = today(), pick = y.left[0] ?? -1, busy = false, tired = 0;
  const cards = new Heap(), top = new Heap(), plate = new Heap(), foot = new Heap(), peek = new Heap(), earned = (): number => y.ledger - y.starts[y.month].ledger;
  pic(ctx, 'keeper', -566, -294, Z.hud, 0.94); const back = s.button({ x: -588, y: 318, w: 88, h: 68, label: '<', size: 36, layer: Z.hud, tag: 'back', go: () => quit('book') }); void back; s.onBack = () => quit('book');
  const tell = (t: string, hold = 0): void => { plate.clear(); const w = wrap(t, 29, 580), n = w.split('\n').length; plate.add(s.panel(-196, -308, 640, n > 1 ? 92 : 64, Z.hud, PAPER)); plate.add(s.text(-196, -308, w, 29, INK, Z.hud + 2)); tired = hold; };
  const guest = (): Guest | null => (pick >= 0 ? list[pick] : null);
  const okFor = (q: Guest, i: number): boolean => !fits(h, y.rooms, q, i) || (q.who === LADY && twoRooms(h, y.rooms, i) >= 0);
  function advice(): void {
    const q = guest(); if (!q) { tell(y.left.length ? s.say('pickGuest') : y.day < 2 && !y.month ? s.say('hint') : s.line(MONTH[kind].say)); return; } const open = suites(h, y.rooms).some((x) => okFor(q, x[0]));
    if (first && !y.day) tell(s.say(q.n === 1 ? 'tapRoom' : open ? 'fits' : 'swipe')); else if (q.who >= 0) tell(s.line(BACK[q.who].say)); else if (!open) tell(s.say(marked ? 'dash' : 'hint')); else if (!y.day) tell(s.line(MONTH[kind].say)); else tell(y.month ? s.line(MONTH[(kind + y.day * 5) % 12 === 5 ? 8 : kind].say) : s.say(y.day < 6 ? 'fits' : 'hint'));
  }
  function ledger(): void {
    top.clear(); top.add(s.panel(440, 294, 372, 122, Z.hud, PAPER)); const name = s.line(MONTH[kind].name); top.add(s.text(270, 330, name, Math.min(27, 210 / lengthOf(name, 1)), INK, Z.hud + 2, { align: 'left' })); top.add(s.text(560, 330, s.say('day', y.day + 1), 26, SOFT, Z.hud + 2));
    const from = y.starts[y.month].ledger, k = clamp((y.ledger - from) / Math.max(1, goal - from), 0, 1); top.add(s.box(440, 297, 340, 20, '#d9c9a4', Z.hud + 2, 4)); if (k > 0.02) top.add(s.box(270 + 170 * k, 297, 340 * k, 20, k >= 1 ? '#5fa08a' : '#ff8a66', Z.hud + 3, 4)); top.add(s.text(270, 262, `${y.ledger} / ${goal}`, 29, y.ledger >= goal ? '#2f7f68' : INK, Z.hud + 2, { align: 'left' })); top.add(pic(ctx, 'coin', 518, 262, Z.hud + 2, 0.5)); top.add(s.text(538, 262, String(g.purse), 28, INK, Z.hud + 2, { align: 'left' }));
  }
  function door(): void {
    cards.clear(); foot.clear();
    y.left.forEach((i, k) => {
      const q = list[i], cy = 178 - k * 88, on = i === pick; cards.add(s.panel(440, cy, 372, 80, Z.hud, on ? LIT : PAPER)); if (q.n > 1) cards.add(pic(ctx, lookOf(q, kind, 1), 322, cy + 4, Z.hud + 2, 0.52)); cards.add(pic(ctx, lookOf(q, kind, 0), 294, cy + 2, Z.hud + 3, 0.6)); const low = q.who >= 0 ? cy - 13 : cy;
      if (q.who >= 0) { const n = s.line(BACK[q.who].name); cards.add(s.text(352, cy + 23, n, Math.min(23, 256 / lengthOf(n, 1)), RED, Z.hud + 3, { align: 'left' })); } cards.add(pic(ctx, 'rooms', 372, low, Z.hud + 2, 0.5)); cards.add(s.text(404, low, String(q.n), 42, INK, Z.hud + 2)); if (q.view) cards.add(pic(ctx, 'v-' + q.view, 456, low, Z.hud + 2, 0.56)); cards.add(pic(ctx, 'night', 506, low, Z.hud + 2, 0.42)); cards.add(s.text(531, low, String(q.days), 29, INK, Z.hud + 2)); cards.add(s.text(584, low, '+' + PAY[q.n] * q.days, PAY[q.n] * q.days > 99 ? 25 : 28, '#8a5a1c', Z.hud + 2));
      const m = cards.add(s.dot(440, cy, 1, CREAM, Z.back - 5)); s.spot({ x: 440, y: cy, w: 366, h: 80, layer: Z.hud, tag: 'g' + k, alive: () => m.alive, go: () => { if (busy) return; pick = i; hear(ctx, 'tap', { volume: 0.4 }); refresh(); } });
    });
    if (has(g, 'lantern') && y.day < DAYS - 1) { const next = guests(g, y.day + 1), t = s.say('tomorrow'); foot.add(s.panel(440, -258, 372, 44, Z.hud, NIGHT)); foot.add(s.text(270, -258, t, 24, AMBER, Z.hud + 2, { align: 'left', dark: true })); next.forEach((q, i) => { const x = 402 + i * 44; foot.add(s.text(x - (q.view ? 6 : 0), -258, String(q.n), 27, CREAM, Z.hud + 2, { dark: true })); if (q.view) foot.add(pic(ctx, 'v-' + q.view, x + 12, -258, Z.hud + 2, 0.27)); }); }
    const sign = has(g, 'board') && !y.called && y.day < DAYS - 1; if (sign) { foot.add(s.button({ x: 582, y: -318, w: 88, h: 72, label: '', layer: Z.hud, tag: 'board', go: () => void call() })); foot.add(pic(ctx, 'board', 582, -316, Z.hud + 3, 0.68)); }
    if (!(first && !y.day && y.left.length)) foot.add(s.button({ x: sign ? 392 : 440, y: -318, w: sign ? 272 : 366, h: 72, label: s.say('out'), size: 34, main: !y.left.length || !anyFits(), layer: Z.hud, tag: 'out', go: () => void out() }));
  }
  const anyFits = (): boolean => y.left.some((i) => suites(h, y.rooms).some((q) => okFor(list[i], q[0])));
  let marked = 0;
  function marks(): void {
    const q = guest(); if (!q || busy) { inn.frame([], []); return; } const free = suites(h, y.rooms).filter((x) => okFor(q, x[0])), walls: [number, number][] = []; if (!free.length || (first && q.n > 1 && !y.day)) for (let a = 0; a < h.rows * h.cols; a++) for (const b of near(h, a)) if (b > a && !canKnock(h, y.rooms, a, b)) { const both = [...suite(y.rooms, a), ...suite(y.rooms, b)]; if (both.length < q.n || (both.length === q.n && (!q.view || both.some((i) => hasView(h, i, q.view as View))))) walls.push([a, b]); }
    marked = walls.length; const all = free.flat(), near2 = new Set(walls.flat()); inn.frame(free, walls, Array.from({ length: h.rows * h.cols }, (_, i) => i).filter((i) => !y.rooms.busy[i] && !all.includes(i) && !near2.has(i)));
  }
  function refresh(fresh: Guest | null = null): void { if (!y.left.includes(pick)) pick = y.left[0] ?? -1; inn.draw(y.rooms, kind, fresh); door(); ledger(); marks(); if (tired <= 0) advice(); help(); }

  // ───────── a room is tapped, a wall is swiped ─────────
  const refuse = (t: string): void => { hear(ctx, 'nope', { volume: 0.5 }); tell(t, 1.8); };
  function tap(i: number): void {
    if (busy) return; const q = guest(); if (y.rooms.busy[i]) { refuse(y.rooms.guest[i] ? s.say('taken', y.rooms.busy[i]) : s.say('shut')); return; } if (!q) { refuse(s.say(y.left.length ? 'pickGuest' : 'hint')); return; }
    const no = fits(h, y.rooms, q, i), other = no && q.who === LADY ? twoRooms(h, y.rooms, i) : -1; if (no && other < 0) { refuse(s.say(no === 'view' ? 'no-' + q.view : no)); return; }
    let got: number; if (other >= 0) { for (const j of [i, other]) { y.rooms.busy[j] = q.days; y.rooms.guest[j] = q; } got = PAY[q.n] * q.days; } else { got = enter(y.rooms, q, i); }
    y.ledger += got; g.purse += got; y.left = y.left.filter((k) => list[k] !== q); save(ctx); hear(ctx, 'come', { volume: 0.5 }); hear(ctx, 'coin', { volume: 0.4 }); s.float(inn.X(i), inn.Y(i) + 30, '+' + got, 40, CREAM, 0.5);
    const no2 = q.who >= 0 ? REGULARS[q.who].no : '', unhappy = !!no2 && suite(y.rooms, i).some((j) => hasView(h, j, no2)); tired = 0; if (unhappy) tell(s.say('sigh'), 2.4); refresh(q); if (q.who >= 0 && q.who !== LADY && !unhappy) { const had = g.kept[q.who]; if (keep(ctx, g, q.who)) void present(q.who); else if (had < GIFT) tell(`${s.line(BACK[q.who].name)}  ${s.say('kept', g.kept[q.who])}`, 2.2); }
  }
  async function present(who: number): Promise<void> { busy = true; await s.wait(0.5); hear(ctx, 'gift', { volume: 0.5 }); const a = pic(ctx, 'r' + who, -170, 214, Z.menu + 5, 1.2), b = pic(ctx, 'gift' + who, 150, 206, Z.menu + 5, 1.5); await s.ask(s.say('gift'), `${s.line(BACK[who].name)}\n${s.line(BACK[who].gift)}`, [s.say('go')]); a.kill(); b.kill(); busy = false; refresh(); }
  async function swipe(a: number, b: number): Promise<void> {
    if (busy || s.deep) return; const r = y.rooms;
    if (r.gaps.includes(wallOf(a, b))) {
      if (r.busy[a]) { refuse(s.say(r.guest[a] ? 'sleeping' : 'shut')); return; } const cost = wallCost(r, a, b, has(g, 'mason')); if (cost > g.purse) { refuse(s.say('poor')); return; }
      if (cost > 0) { busy = true; const go = await s.ask(s.say('put'), s.say(has(g, 'mason') ? 'putOne' : 'putText', cost), [s.say('yes'), s.say('no')]); busy = false; if (go !== 0) return; }
      putBack(r, a, b, has(g, 'mason')); y.ledger -= cost; g.purse -= cost; save(ctx); hear(ctx, 'trowel', { volume: 0.6 }); s.float((inn.X(a) + inn.X(b)) / 2, (inn.Y(a) + inn.Y(b)) / 2 + 20, cost > 0 ? '−' + cost : '+' + -cost, 36, CREAM, 0.4); refresh(); return;
    }
    const no = canKnock(h, r, a, b); if (no) { refuse(s.say(no === 'busy' ? 'sleeping' : no === 'none' ? 'noWall' : no)); return; } if (g.purse < KNOCK) { refuse(s.say('poor')); return; }
    busy = true; inn.frame([], []); once(ctx, g, 'swipe'); await inn.fall(a, b, (n) => hear(ctx, n, { volume: n === 'crack' ? 0.75 : 0.6 }), () => { knock(r, a, b); y.ledger -= KNOCK; g.purse -= KNOCK; save(ctx); inn.draw(r, kind); }); busy = false; refresh();
  }
  async function call(): Promise<void> {
    if (busy) return; busy = true; s.deep++; const q = new Heap(), was = s.onBack; let done = (_n: number): void => undefined; const n = await new Promise<number>((go) => { done = go; q.add(s.box(0, 0, 2400, 2400, '#1d2b3ab8', Z.shade)); q.add(s.panel(0, 0, 780, 330, Z.menu)); q.add(s.sign(0, 110, s.say('sign'), 44, INK, Z.menu + 1)); const t = wrap(s.say('signText'), 30, 700); q.add(s.text(0, 46, t, 30, INK, Z.menu + 1)); for (let i = 1; i <= 6; i++) q.add(s.button({ x: -365 + i * 104, y: -62, w: 92, h: 92, label: String(i), size: 46, main: i === 6, layer: Z.menu + 2, tag: 'n' + i, go: () => done(i) })); s.lead('n6'); s.onBack = () => done(0); }); q.clear(); s.deep--; s.onBack = was; busy = false; if (!n) return; y.call = { day: y.day + 1, n: n }; y.called = true; save(ctx); hear(ctx, 'bell', { volume: 0.5 }); refresh();
  }

  // ───────── night ─────────
  async function out(): Promise<void> {
    if (busy) return; if (anyFits()) { busy = true; const go = await s.ask(s.say('out'), s.say('waiting'), [s.say('no'), s.say('yes')], 0); busy = false; if (go !== 1) return; }
    busy = true; once(ctx, g, 'swipe'); inn.frame([], []); plate.clear(); hear(ctx, 'lamps', { volume: 0.5 }); song.loud(0.06); const n = new Heap(), dark = n.add(s.box(0, 0, 2400, 1400, '#14223a', Z.effect + 5)); dark.alpha = 0; await s.run(0.4, (k) => { dark.alpha = 0.72 * k; }); const free = inn.empties(y.rooms), gone = y.left.length; n.add(s.text(-196, 24, s.say('night', free), 42, CREAM, Z.effect + 7)); if (gone) n.add(s.text(-196, -36, s.say('left', gone), 34, AMBER, Z.effect + 7));
    if (kind === LADY_MONTH && g.slot !== 'own' && y.day === LADY_DAY) { const bed = y.rooms.guest.findIndex((q) => q?.who === LADY), ladyKnocked = bed < 0 ? -1 : suite(y.rooms, bed).length > 1 ? 1 : 0; if (ladyKnocked >= 0) { if (!ladyKnocked) hear(ctx, 'knocks', { volume: 0.7 }); await s.wait(ladyKnocked ? 0.7 : 2.2); const a = pic(ctx, 'r7', ladyKnocked ? 0 : -90, 262, Z.menu + 5, 1.2), b = ladyKnocked ? null : pic(ctx, 'r0', 90, 262, Z.menu + 5, 1.2); await s.ask(s.line(BACK[LADY].name), s.line(ladyKnocked ? TALE.knocked : TALE.stood), [s.say('go')]); a.kill(); b?.kill(); if (!g.told.includes('lady')) { once(ctx, g, 'lady'); if (keep(ctx, g, LADY, true)) { busy = true; await present(LADY); busy = true; } } } else await s.ask(s.line(BACK[LADY].name), s.line(TALE.gone), [s.say('go')]); }
    await s.wait(gone ? 0.9 : 0.6); y.gone += gone; y.day++; morning(y.rooms); if (y.day >= DAYS) { y.day = DAYS - 1; y.left = []; n.clear(); await over(); return; }
    list = today(); y.left = list.map((_q, i) => i); pick = 0; save(ctx); hear(ctx, 'morning', { volume: 0.4 }); hear(ctx, 'bell', { volume: 0.25 }); song.loud(0.22); busy = false; tired = 0; refresh(); busy = true; n.clear(); const veil = s.box(0, 0, 2400, 1400, '#14223a', Z.effect + 5); await s.run(0.35, (k) => { veil.alpha = 0.72 * (1 - k); }); veil.kill(); busy = false; marks(); s.lead(ctx.input.device === 'touch' ? '' : 'g0');
  }
  /** The last evening of the month: is the ledger full enough for the page to turn? */
  async function over(): Promise<void> {
    const ok = y.ledger >= goal, month = y.month, got = earned(), all = y.ledger, gone = y.gone, last = month === 11; ctx.platform.event('level_end', { level: month + 1, inn: g.slot, passed: ok, ledger: all }); s.deep++; const p = new Heap(), L = Z.menu; p.add(s.box(0, 0, 2400, 1400, '#1d2b3ab8', Z.shade)); p.add(s.panel(0, 0, 800, 540, L)); const head = s.say(ok ? 'enough' : 'failed'); p.add(s.text(0, 206, head, Math.min(58, 700 / lengthOf(head, 1)), ok ? RED : INK, L + 2, { font: 'title' })); p.add(s.text(0, 144, s.line(MONTH[kind].name), 28, SOFT, L + 2));
    hear(ctx, ok ? 'cheer' : 'short', { volume: 0.6 }); const bar = p.add(s.box(0, 84, 620, 34, '#d9c9a4', L + 2, 5)), fill = p.add(s.box(-310, 84, 620, 34, ok ? '#5fa08a' : '#ff8a66', L + 3, 5)), to = clamp(all / goal, 0, 1); void bar; void s.run(0.9, (k) => { if (!fill.alive) return; const w = Math.max(0.01, to * easeOut(k)); fill.scaleX = w; fill.x = -310 + 310 * w; }, 0.2); p.add(s.text(0, 34, `${all} / ${goal}` + (ok ? '' : `   ${s.say('short', goal - all)}`), 38, INK, L + 2)); p.add(s.text(0, -20, s.say('earned', got) + (gone ? `    ${s.say('left', gone)}` : ''), 28, SOFT, L + 2)); if (!ok) p.add(s.text(0, -82, wrap(s.say('fresh'), 28, 660), 28, SOFT, L + 2)); else for (let i = 0; i < 5; i++) { const a = p.add(pic(ctx, `k${kind}-${i % 3}`, -200 + i * 100, -96, L + 2, 0.78)); void s.run(0.4, (k) => { if (a.alive) a.y = -96 + Math.sin(k * Math.PI) * 26; }, 0.3 + i * 0.1); }
    const go = async (f: () => void): Promise<void> => { p.clear(); s.deep--; f(); }; const again = (): void => void go(() => { startMonth(ctx, g, month); quit('play'); }), leave = (): void => void go(() => { if (!ok) startMonth(ctx, g, month); quit('book', { turned: ok }); });
    if (ok) { turnPage(ctx, g); p.add(s.button({ x: 0, y: -208, w: 420, h: 88, label: s.say(last ? 'go' : 'next'), size: 38, main: true, layer: L + 3, tag: 'next', go: () => void go(() => { if (last) void yearOver(all); else quit('book', { turned: true }); }) })); s.lead('next'); }
    else { startMonth(ctx, g, month); p.add(s.button({ x: month ? -196 : 0, y: -208, w: 372, h: 88, label: s.say('again'), size: 32, main: true, layer: L + 3, tag: 'again', go: again })); if (month) p.add(s.button({ x: 196, y: -208, w: 372, h: 88, label: s.say('before'), size: 32, layer: L + 3, tag: 'before', go: () => void go(() => { startMonth(ctx, g, month - 1); quit('play'); }) })); s.lead('again'); } s.onBack = ok ? () => void go(() => { if (last) void yearOver(all); else quit('book', { turned: true }); }) : leave;
  }
  async function yearOver(all: number): Promise<void> { const full = g.slot !== 'own' && all >= FULL_YEAR; ctx.platform.event('game_end', { inn: g.slot, total: all }); if (full) { g.full = true; save(ctx); } hear(ctx, 'cheer', { volume: 0.6 }); const a = pic(ctx, full ? 'full' : 'keeper', 0, 248, Z.menu + 5, full ? 1.7 : 1.1); await s.ask(full ? s.say('full') : s.say('total', all), full ? `${s.say('total', all)}\n${s.say('fullText')}` : g.slot === 'own' ? s.line(MONTH[11].say) : s.say('notFull'), [s.say('go')]); a.kill(); quit('book', { turned: true }); }

  // ───────── the finger, the mouse, the keys ─────────
  const spots = Array.from({ length: h.rows * h.cols }, (_, i) => s.spot({ x: inn.X(i), y: inn.Y(i), w: inn.cw - 6, h: inn.ch - 6, layer: Z.thing, tag: 'q' + i, grab: true, alive: () => true, go: () => tap(i) })); let from = -1, sx = 0, sy = 0, to = -1, shown = '';
  const toward = (a: number, dx: number, dy: number): number => { const c = (a % h.cols) + dx, r = Math.floor(a / h.cols) + dy; return c < 0 || r < 0 || c >= h.cols || r >= h.rows ? -1 : r * h.cols + c; };
  /** While the finger still lies on the wall: what would come of it. */
  function show(a: number, b: number): void {
    const key = a < 0 || b < 0 ? '' : a + ':' + b; if (key === shown) return; shown = key; peek.clear(); if (!key) return; const r = y.rooms, gap = r.gaps.includes(wallOf(a, b)), no = gap ? (r.busy[a] ? 'busy' : '') : canKnock(h, r, a, b); if (no) return; const n = suite(r, a).length, m = suite(r, b).length, cost = gap ? wallCost(r, a, b, has(g, 'mason')) : KNOCK, x = (inn.X(a) + inn.X(b)) / 2, py = Math.min(300, (inn.Y(a) + inn.Y(b)) / 2 + 74);
    peek.add(s.panel(x, py, gap ? 150 : 236, 58, Z.effect, NIGHT)); peek.add(pic(ctx, gap ? 'mason' : 'hammer', x - (gap ? 44 : 88), py, Z.effect + 2, 0.56)); peek.add(s.text(x + (gap ? 24 : 24), py, gap ? (cost > 0 ? '−' + cost : '+' + -cost) : `${n}+${m}=${n + m}   −${cost}`, 32, CREAM, Z.effect + 2, { dark: true })); const wall = Math.abs(a - b) === 1, k = peek.add(s.box((inn.X(a) + inn.X(b)) / 2, (inn.Y(a) + inn.Y(b)) / 2, wall ? 22 : inn.cw - 10, wall ? inn.ch - 10 : 20, '#ff8a66', Z.thing + 12, 3)); k.alpha = 0.7;
  }
  s.each((dt) => {
    if (tired > 0 && (tired -= dt) <= 0) advice(); const p = ctx.input.pointer, live = !busy && s.deep === 0;
    if (live && p.pressed && p.x < 226) { from = inn.at(p.x, p.y); sx = p.x; sy = p.y; to = -1; } if (from >= 0 && p.down) { const dx = (p.x - sx) / inn.cw, dy = (sy - p.y) / inn.ch; to = Math.max(Math.abs(dx), Math.abs(dy)) < 0.36 ? -1 : Math.abs(dx) > Math.abs(dy) ? toward(from, Math.sign(dx), 0) : toward(from, 0, Math.sign(dy)); show(from, to); }
    if (from >= 0 && !p.down) { const a = from, b = to; from = to = -1; show(-1, -1); if (live) { if (b >= 0) void swipe(a, b); else if (inn.at(p.x, p.y) === a || ctx.input.device === 'touch') tap(a); } }
    const cur = s.at ? spots.indexOf(s.at) : -1, ham = live && cur >= 0 && ctx.input.down('knock'); s.busy = ham; if (ham) { const v = ctx.input.stick('walk'), push = Math.hypot(v.x, v.y) > 0.6; if (push && !stuck) { const b = Math.abs(v.x) > Math.abs(v.y) ? toward(cur, Math.sign(v.x), 0) : toward(cur, 0, -Math.sign(v.y)); if (b >= 0) void swipe(cur, b); } stuck = push; } else stuck = false;
    if (live) { if (ctx.input.pressed('guest') && y.left.length) { pick = y.left[(y.left.indexOf(pick) + 1) % y.left.length]; hear(ctx, 'tap', { volume: 0.4 }); tired = 0; refresh(); } if (ctx.input.pressed('out') && !(first && !y.day && y.left.length)) void out(); if (ctx.input.pressed('put') && cur >= 0) { const w = y.rooms.gaps.find((q) => Math.floor(q / 100) === cur || q % 100 === cur); if (w !== undefined) void swipe(Math.floor(w / 100), w % 100); } }
  }); let stuck = false;
  // On the very first morning a hand shows the two things there are to do.
  const finger = new Heap(); let step = '';
  function help(): void {
    const q = guest(), now = !first || y.day || y.month || !q ? '' : suites(h, y.rooms).some((x) => okFor(q, x[0])) ? 'tap' : 'swipe'; if (now === step) return; step = now; finger.clear(); if (!now) return; const free = Array.from({ length: 24 }, (_, i) => i).filter((i) => !y.rooms.busy[i]), a = now === 'tap' ? free.find((i) => q && okFor(q, i) && Math.floor(i / 6) > 0)! : free.find((i) => i > 6 && i % 6 < 3 && !y.rooms.busy[i + 1])!, f = finger.add(pic(ctx, 'hand', inn.X(a) + 14, inn.Y(a) - 40, Z.effect + 3, 1)); let t = 0; s.each((dt) => { t += dt; const k = (t % 2) / 2, m = now === 'tap' ? 0 : easeOut(clamp(k * 1.6 - 0.2, 0, 1)); f.x = inn.X(a) + 14 + (now === 'tap' ? 0 : m * inn.cw); f.y = inn.Y(a) - 40 + (now === 'tap' ? Math.sin(t * 3.4) * 10 : 0); }, () => f.alive);
  }
  if (y.done) { quit('book'); return; } refresh(); if (ctx.input.device !== 'touch') s.lead(first ? 'q7' : 'g0');
}
