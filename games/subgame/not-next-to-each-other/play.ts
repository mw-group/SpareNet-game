// One evening: somebody stands at the door, one seat is tapped, the next one comes in.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { CREAM, easeOut, Heap, INK, lengthOf, LIT, PAPER, RED, SOFT, Stage, wrap, Z, type Button } from './kit';
import { FAMILIES, fits, hall, kin, MIXES, mixed, place, seated, seatsFor, SHOWS, talk, welcome, wished, type Family, type Guest, type Hall, type Seat, type Show, type Sitter } from './rules';
import { hear, loop } from './sounds';
import { perform } from './stage';
import { current, extraOpen, finish, has, load, once, open, save, starsOf, type Sheet } from './state';
import { BEAN, PEOPLE, PLAYS, TOLD } from './words';

/** A button with a picture instead of words. */
export function tool(s: Stage, x: number, y: number, name: string, tag: string, go: () => void, main = false, w = 72): Button { const b = s.button({ x: x, y: y, w: w, h: 68, label: '', layer: Z.hud, tag: tag, go: go, main: main }), a = pic(s.ctx, name, x, y + 2, Z.hud + 3, 0.72); b.all.push(a); const kill = b.kill; return { ...b, kill: () => { kill(); if (a.alive) a.kill(); } }; }
export const headOf = (g: { m: string; n: number }): number => (g.m === 'h' ? 6 : g.m === 'k' ? 7 : (g.n * 5 + (g.n >> 2)) % 6);
/** Somebody seen from the front; a pair are two people in one scarf. */
export function face(s: Stage, h: Heap, g: Guest, x: number, y: number, layer: number, z: number): void {
  if (g.m !== '2') { h.add(pic(s.ctx, `f-${g.f}${headOf(g)}`, x, y, layer, z)); return; }
  for (const q of [-1, 1]) h.add(pic(s.ctx, `f-${g.f}${(headOf(g) + (q > 0 ? 1 : 0)) % 6}`, x + q * 48 * z, y, layer + (q > 0 ? 0.1 : 0), z * 0.86)); h.add(pic(s.ctx, 'knot-' + g.f, x, y - 44 * z, layer + 0.2, z * 0.9));
}

interface Place { seat: Actor; look: string; bubble: Actor; who: Actor | null; tag: Actor | null; mark: Family | null; chalk: Actor | null; knot: Actor | null }

export function playScene(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { id?: number; own?: boolean; extra?: boolean }, s = new Stage(ctx), g = load(ctx), id = d.own ? 0 : d.id ?? current(g), extra = !!d.extra && !d.own, turn = extra ? (g.extra[id] ?? 0) : 0;
  let show: Show = d.own ? wished(g.wish!) : SHOWS[id - 1]; if (d.own) show = { ...show, need: Math.max(4, Math.floor(g.ownBest * 0.94)), full: Math.max(5, g.ownBest) }; if (extra) show = { ...show, guests: mixed(show.guests, MIXES[id - 1][turn % MIXES[id - 1].length]) };
  const play = d.own ? g.wish!.seed % 24 : id - 1, rowH = Math.min(150, 590 / (show.rows + 0.3)), colW = Math.min(170, 930 / (show.cols + (show.aisle ? 0.55 : 0))), z = Math.min(colW / 128, rowH / 106), CX = -158;
  const Y = (r: number): number => -62 + ((show.rows - 1) / 2 - r) * rowH, X = (r: number, c: number): number => CX + (c - (show.cols - 1) / 2 + (show.aisle ? (c >= show.aisle ? 0.27 : -0.27) : 0)) * colW * (0.93 + (0.07 * r) / Math.max(1, show.rows - 1)), Lr = (r: number): number => Z.thing + r * 1.5;
  pic(ctx, 'floor', CX, 0, Z.back); pic(ctx, 'wall', 484, 0, Z.back + 1); pic(ctx, 'valance' + g.curtain, CX, 326, Z.back + 2, 1.08);
  if (show.aisle) { const x = CX + (show.aisle - show.cols / 2) * colW, a = s.box(x, -60, 0.4 * colW, 640, '#c22a2e', Z.back + 3); a.alpha = 0.75; for (const q of [-1, 1]) s.box(x + q * 0.18 * colW, -60, 4, 640, '#ffc51e', Z.back + 4); }
  const crowd = loop(ctx, 'crowd', 0.02), band = loop(ctx, 'tuning', 0.12); ctx.platform.mayLeave(true); ctx.platform.event('level_start', { level: d.own ? 'own' : extra ? 'extra' + id : id });
  const early = id === 1 && !g.best[1]; const quit = (to: string, x?: unknown): void => { crowd.stop(); band.stop(); ctx.goto(to, x); }, leave = (): void => quit(d.own ? 'own' : 'map', { id: id, extra: extra }), fresh = (): void => quit('play', d);

  // ───────── what is known at the door ─────────
  const a: Hall = hall(show), bench: Guest[] = [], sheet: Sheet = []; let qi = 0, pick = -1, busy = false, over = false, hint = 0, chalking = false, paper = false;
  const seats: Place[][] = a.map((row, r) => row.map((_q, c) => { const bubble = pic(ctx, 'bubble', X(r, c) + 6 * z, Y(r) + 40 * z, Lr(r) + 1, Math.max(0.62, z * 0.86)); bubble.visible = false; return { seat: pic(ctx, 'seat', X(r, c), Y(r), Lr(r) + 0.5, z), look: 'seat', bubble: bubble, who: null, tag: null, mark: null, chalk: null, knot: null }; }));
  const hand = (): Guest | null => (pick >= 0 ? bench[pick] ?? null : show.guests[qi] ?? null), door = new Heap(), counts = new Heap(), line = new Heap(), plate = new Heap(), tools = new Heap(), old = new Heap();
  const tell = (t: string, hold = 0): void => { plate.clear(); const q = wrap(t, 27, 280); plate.add(s.panel(484, -302, 308, 98, Z.hud, PAPER)); plate.add(s.text(484, -302, q, q.split('\n').length > 2 ? 23 : 27, INK, Z.hud + 2)); hint = hold; };
  /** No chair is left, so nobody who still waits can come in. Relatives about to be shown out do not count. */
  const filled = (): boolean => a.every((row, r) => row.every((q, c) => q !== null && kin(show, a, { r: r, c: c }).length < 3));
  function advice(): void {
    const w = hand(), key = filled() ? 'filled' : !w ? 'last' : w.m === '2' ? 'pair' : w.m === 'h' ? 'hat' : w.m === 'k' ? 'kid' : !seatsFor(show, a, w).length ? (seated(a) >= show.need ? 'enough' : 'none') : pick >= 0 ? 'call' : early && qi < 2 ? 'first' : early && qi > 3 && qi < 7 ? 'waitHow' : id === 5 && qi < 3 && !extra ? 'aisle' : id <= 3 && qi < 9 && !d.own ? 'three' : id <= 6 && !bench.length ? 'waitHow' : '';
    tell(key ? s.say(key) : s.line(BEAN[(id + (qi >> 2)) % 3]));
  }
  function board(): void {
    counts.clear(); const n = seated(a), name = d.own ? s.say('night') : `${id}  ${s.line(PLAYS[play].name)}`; counts.add(s.panel(484, 236, 308, 104, Z.hud, PAPER)); counts.add(s.text(484, 264, name, Math.min(27, 286 / lengthOf(name, 1)), INK, Z.hud + 2)); counts.add(s.text(382, 214, String(n), 46, n >= show.need ? RED : INK, Z.hud + 2));
    for (const [p, v, x] of [['star', show.need, 456], ['house', show.full, 554]] as const) { const i = counts.add(pic(ctx, p, x, 213, Z.hud + 2, 0.56)); if (n < v) i.alpha = 0.6; counts.add(s.text(x + 42, 213, String(v), 34, n >= v ? RED : INK, Z.hud + 2)); }
    crowd.loud(0.04 + 0.34 * (n / (show.rows * show.cols)));
  }
  const press = (h: Heap, x: number, y: number, w: number, tall: number, tag: string, go: () => void): void => { const m = h.add(s.dot(x, y, 1, CREAM, Z.back - 5)); s.spot({ x: x, y: y, w: w, h: tall, layer: Z.hud - 1, tag: tag, alive: () => m.alive, go: go }); };
  function draw(): void {
    door.clear(); line.clear(); tools.clear(); const w = show.guests[qi], ahead = show.guests.slice(qi + 1, qi + 1 + (has(g, 'lamp') ? 5 : 3)); door.add(s.panel(484, 26, 308, 224, Z.hud - 2, pick < 0 && w ? LIT : PAPER));
    if (w && !filled()) { face(s, door, w, w.m === '2' ? 440 : 424, w.m === 'h' ? 0 : 26, Z.hud, w.m === 'h' ? 0.86 : 0.98); if (!early || qi > 7) door.add(tool(s, 584, -36, 'g-out', 'sorry', sorry)); press(door, 430, 40, 180, 190, 'door', () => { pick = -1; refresh(); }); if (seated(a) >= show.need) door.add(tool(s, 584, 60, 'g-curtain', 'raise', () => void done(), true)); } else { door.add(tool(s, 484, 4, 'g-curtain', 'raise', () => void done(), true, 150)); door.add(s.text(484, 74, s.say('raise'), Math.min(34, 270 / lengthOf(s.say('raise'), 1)), INK, Z.hud + 2)); }
    ahead.forEach((q, i) => { const x = 364 + i * 60; line.add(s.panel(x, 160, 56, 58, Z.hud - 1, PAPER)); line.add(pic(ctx, 'tag-' + q.f, x, 160, Z.hud, 0.84)); if (q.m === '2') { line.add(s.dot(x, 160, 17, CREAM, Z.hud + 1)); line.add(s.text(x, 160, '×2', 26, INK, Z.hud + 2)); } else if (q.m) line.add(pic(ctx, `f-${q.f}${headOf(q)}`, x, q.m === 'h' ? 152 : 160, Z.hud + 1, q.m === 'h' ? 0.27 : 0.32)); });
    const rest = show.guests.length - qi - 1 - ahead.length; if (rest > 0 && ahead.length < 5) line.add(s.text(376 + ahead.length * 60, 160, '+' + rest, 28, CREAM, Z.hud));
    if (!early || qi > 3) for (let i = 0; i < show.bench; i++) { const x = 484 + (i - (show.bench - 1) / 2) * 102, q = bench[i]; door.add(s.panel(x, -168, 98, 130, Z.hud - 2, q && pick === i ? LIT : PAPER)); door.add(pic(ctx, 'bench', x, -208, Z.hud + 3, 0.72)); if (q) face(s, door, q, x, q.m === 'h' ? -178 : -160, Z.hud, q.m === 'h' ? 0.46 : q.m === '2' ? 0.44 : 0.54); press(door, x, -168, 98, 130, 'bench' + i, () => { if (busy || over) return; if (!bench[i]) { wait(); return; } pick = pick === i ? -1 : i; hear(ctx, 'tap', { volume: 0.5 }); refresh(); }); }
    tools.add(s.button({ x: 366, y: 322, w: 72, h: 68, label: '<', size: 36, layer: Z.hud, tag: 'back', go: leave })); tools.add(tool(s, 444, 322, 'g-redo', 'redo', fresh)); let x = 522;
    if (has(g, 'chalk')) { tools.add(tool(s, x, 322, 'g-chalk', 'chalk', () => { chalking = !chalking; refresh(); if (chalking) tell(s.say('chalkOn')); }, chalking)); x += 78; } if (has(g, 'sheet') && !extra && !d.own && g.sheets[id]?.length) tools.add(tool(s, x, 322, 'g-sheet', 'sheet', () => { paper = !paper; refresh(); if (paper) tell(s.say('sheetOn')); }, paper));
  }
  /** Which seats are free for whoever is waiting, where it would come to a chat, and which seat only one family can still take. */
  function light(): void {
    const w = busy || over ? null : hand(), can = new Set(w ? seatsFor(show, a, w).map((q) => q.r * 99 + q.c) : []), who = [...new Set(show.guests.map((q) => q.f))]; old.clear();
    seats.forEach((row, r) => row.forEach((p, c) => {
      const q = { r: r, c: c }, sit = a[r][c]; let look = 'seat', loud = false;
      if (sit) look = 'seat-' + sit.f; else if (a[r - 1]?.[c]?.m === 'h') look = 'seat-no'; else { const right = w?.m === '2' && !can.has(r * 99 + c) && can.has(r * 99 + c - 1); if (can.has(r * 99 + c) || right) { look = 'seat-on'; loud = !right && !!w && talk(show, a, w, q).length > 0; } if (has(g, 'chairs')) { const only = welcome(show, a, q, who); if (only.length === 1) look = 'seat-' + only[0]; } }
      if (p.look !== look) { p.look = look; p.seat.setImage(ready(ctx, look)); } p.bubble.visible = loud; if (p.chalk) p.chalk.visible = !sit;
    }));
    if (paper) for (const [n, r, c] of g.sheets[id] ?? []) { if (a[r]?.[c]) continue; const q = SHOWS[id - 1].guests[n - 1], t = old.add(pic(ctx, 'tag-' + q.f, X(r, c), Y(r), Lr(r) + 0.7, z * 0.8)); t.alpha = 0.8; old.add(s.dot(X(r, c), Y(r), 15 * z, n === hand()?.n ? CREAM : INK, Lr(r) + 0.75)); old.add(s.text(X(r, c), Y(r), String(n), Math.max(24, 26 * z), n === hand()?.n ? INK : CREAM, Lr(r) + 0.8, { dark: true })); }
  }
  function refresh(): void { if (over) return; if (pick >= bench.length) pick = -1; if (!show.guests[qi] && pick < 0 && bench.length) pick = 0; draw(); light(); board(); if (hint <= 0) advice(); }

  // ───────── seating ─────────
  const sat = (r: number, c: number, w: Sitter): void => { const p = seats[r][c], k = w.m === '2' && w.mate === -1 ? (headOf(w) + 1) % 6 : headOf(w); p.who = pic(ctx, `b-${w.f}${k}`, X(r, c), Y(r) + 88 * z, Lr(r), z * 0.9); p.tag = pic(ctx, 'tag-' + w.f, X(r, c), Y(r) - 2 * z, Lr(r) + 0.6, z * 0.78); if (w.mate === 1) p.knot = pic(ctx, 'knot-' + w.f, (X(r, c) + X(r, c + 1)) / 2, Y(r) + 48 * z, Lr(r) + 0.3, z * 1.05); };
  async function seat(q: Seat): Promise<void> {
    if (busy || over || s.deep) return; const w = hand(); if (!w) return;
    if (chalking) { if (a[q.r][q.c]) return; const p = seats[q.r][q.c], i = p.mark ? FAMILIES.indexOf(p.mark) + 1 : 0; p.chalk?.kill(); p.chalk = null; p.mark = FAMILIES[i] ?? null; if (p.mark) p.chalk = pic(ctx, 'tag-' + p.mark, X(q.r, q.c), Y(q.r) + 2, Lr(q.r) + 0.7, z * 0.55); hear(ctx, 'chalk', { volume: 0.4 }); return; }
    if (!fits(show, a, w, q)) { hear(ctx, 'nope', { volume: 0.5 }); tell(a[q.r - 1]?.[q.c]?.m === 'h' ? s.say('hat') : w.m === '2' ? s.say('pair') : w.m === 'h' ? s.say('hat') : w.m === 'k' ? s.say('kid') : s.say('none'), 2); return; }
    busy = true; ghost(null); finger?.(); if (pick >= 0) { bench.splice(pick, 1); pick = -1; } else qi++; place(a, w, q); const all = w.m === '2' ? [q, { r: q.r, c: q.c + 1 }] : [q]; for (const p of all) { sheet.push([w.n, p.r, p.c]); sat(p.r, p.c, a[p.r][p.c]!); } light(); draw(); hear(ctx, 'step', { volume: 0.4 });
    await s.run(0.26, (k) => { const e = easeOut(k); for (const p of all) { const v = seats[p.r][p.c].who; if (v?.alive) { v.y = Y(p.r) + 88 * z + (1 - e) * 60 * z; v.alpha = Math.min(1, k * 2.5); } } }); hear(ctx, 'sit', { volume: 0.5, rate: 0.92 + Math.random() * 0.16 }); void s.run(0.18, (k) => { for (const p of all) seats[p.r][p.c].seat.y = Y(p.r) - 5 * z * Math.sin(k * Math.PI); });
    const loud = kin(show, a, q); if (loud.length >= 3) await chat(loud); busy = false; next();
  }
  /** Three relatives together: they talk, and are shown out, laughing. */
  async function chat(list: Seat[]): Promise<void> {
    tell(s.say('three'), 2.6); hear(ctx, 'chat', { volume: 0.7 }); const h = new Heap(); list.slice(0, 6).forEach((q, i) => { const b = h.add(pic(ctx, 'talk' + (i % 3), X(q.r, q.c) + 20 * z, Math.min(300, Y(q.r) + 160 * z), Z.effect, Math.max(0.6, z * 0.85))); b.scaleX = b.scaleY = 0.01; void s.run(0.16, (k) => { if (b.alive) b.scaleX = b.scaleY = k; }, i * 0.14); });
    await s.run(1.5, (k) => { list.forEach((q, i) => { const w = seats[q.r][q.c].who; if (w) w.angle = Math.sin(k * 14 + i * 2) * 5; }); }); h.clear(); hear(ctx, 'leave', { volume: 0.5 }); tell(s.say('chat'), 2.4); ctx.platform.event('chat', { size: list.length });
    const gone = list.map((q) => { const v = seats[q.r][q.c]; v.tag?.kill(); v.knot?.kill(); v.tag = v.knot = null; const w = v.who!; v.who = null; w.layer = Z.effect; a[q.r][q.c] = null; for (let i = sheet.length - 1; i >= 0; i--) if (sheet[i][1] === q.r && sheet[i][2] === q.c) sheet.splice(i, 1); return { w: w, x: w.x, y: w.y }; }); light(); board();
    await s.run(0.9, (k) => { gone.forEach((q, i) => { if (!q.w.alive) return; const t = Math.min(1, Math.max(0, k * 1.3 - i * 0.05)); q.w.x = q.x + (330 - q.x) * t * t; q.w.y = q.y + Math.abs(Math.sin(t * 12)) * 12; q.w.angle = Math.sin(t * 14) * 5; q.w.alpha = Math.min(1, (1 - t) * 3); }); }); for (const q of gone) q.w.kill();
  }
  function wait(): void { if ((early && qi < 4) || busy || over || pick >= 0) return; const w = show.guests[qi]; if (!w) return; if (bench.length >= show.bench) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.say('benchfull'), 2); return; } bench.push(w); qi++; hear(ctx, 'bench', { volume: 0.5 }); tell(s.say('wait'), 1.6); ghost(null); next(); }
  function sorry(): void { if ((early && qi < 8) || busy || over || pick >= 0 || !show.guests[qi]) return; qi++; hear(ctx, 'step', { volume: 0.5, rate: 0.8 }); tell(s.say('sorry'), 1.6); ghost(null); next(); }
  function next(): void { refresh(); if (over || show.guests[qi]) return; if (!bench.some((w) => seatsFor(show, a, w).some((q) => !talk(show, a, w, q).length))) { over = true; light(); void s.wait(0.7).then(() => done()); } }

  // ───────── the end of the evening ─────────
  let ended = false;
  async function done(): Promise<void> {
    if (ended || (busy && !over)) return; ended = over = busy = true; ghost(null); light(); band.stop(); crowd.loud(0.01); const n = seated(a), ok = n >= show.need, full = n >= show.full, was = d.own || extra ? 2 : starsOf(g, id), before = extraOpen(g); let got = 0;
    if (d.own) { g.ownBest = Math.max(g.ownBest, n); save(ctx); } else if (extra) { if (ok) g.extra[id] = turn + 1; save(ctx); } else { got = finish(ctx, g, id, n); g.sheets[id] = sheet.slice(); save(ctx); } ctx.platform.event('level_end', { level: d.own ? 'own' : id, extra: extra, seated: n, passed: ok, full: full });
    await s.wait(0.6); if (ok) await perform(s, play, g.curtain); s.deep++; const h = new Heap(), T = ok ? 530 : 480, top = T / 2, head = s.say(ok ? (full ? 'full' : 'up') : 'few'); h.add(s.box(0, 0, 2600, 1500, '#1c0f2ec0', Z.shade)); h.add(s.panel(0, 0, 780, T, Z.menu)); h.add(s.text(0, top - 66, head, Math.min(62, 680 / lengthOf(head, 1)), ok ? RED : INK, Z.menu + 2, { font: 'title' }));
    if (ok) {
      hear(ctx, full ? 'cheer' : 'applause', { volume: 0.6 }); h.add(pic(ctx, 'frame', -236, top - 240, Z.menu + 2, 1.15)); h.add(pic(ctx, 'p' + (play + 1), -236, top - 240, Z.menu + 3, 0.78));
      for (let k = 0; k < 2; k++) { const on = k < (full ? 2 : 1), i = h.add(pic(ctx, on ? 'star' : 'star-off', 70 + k * 108, top - 170, Z.menu + 2, 1.35)); if (on && k >= was) void s.run(0.3, (q) => { if (i.alive) i.scaleX = i.scaleY = easeOut(q); }, 0.3 + k * 0.25).then(() => hear(ctx, 'star', { volume: 0.45, rate: 1 + k * 0.12 })); }
      h.add(s.text(124, top - 252, s.say('sat', n) + (full ? '' : `  /  ${show.full}`), 36, INK, Z.menu + 2)); if (got) { h.add(pic(ctx, 'ticket', 84, top - 306, Z.menu + 2, 1)); h.add(s.text(156, top - 306, '+' + got, 38, RED, Z.menu + 2)); hear(ctx, 'coin', { volume: 0.4 }); } if (!before && extraOpen(g)) h.add(s.text(130, top - 362, wrap(s.say('extraOn'), 26, 430), 26, SOFT, Z.menu + 2));
    } else { hear(ctx, 'sigh', { volume: 0.6 }); const o = h.add(pic(ctx, 'owner', -230, 26, Z.menu + 2, 1.25)); void s.run(1, (k) => { if (o.alive) o.angle = Math.sin(k * 6) * 4; }); h.add(s.text(110, top - 156, s.say('sat', n), 38, INK, Z.menu + 2)); h.add(s.text(110, top - 212, s.say('missing', show.need - n), 32, SOFT, Z.menu + 2)); h.add(s.text(110, top - 286, wrap(s.line(TOLD[0].text), 28, 420), 28, SOFT, Z.menu + 2)); }
    const to = SHOWS.find((q) => q.id > id && open(g, q.id) && !starsOf(g, q.id))?.id ?? SHOWS.find((q) => open(g, q.id) && !starsOf(g, q.id))?.id;
    const go = async (f: () => void): Promise<void> => { h.clear(); s.deep--; if (ok && id === 24 && !extra && once(ctx, g, 'end')) await ending(); else if (ok && id && id % 3 === 0 && !extra && once(ctx, g, 'told' + id)) { const t = TOLD[id / 3 - 1], q = pic(ctx, t.who === 'aunt' ? 'f-R4' : 'owner', 0, 232, Z.menu + 5, 1.1); await s.ask(s.line(PEOPLE[t.who]), s.line(t.text), [s.say('go')]); q.kill(); } f(); };
    const B = -top + 64, btn = (x: number, w: number, label: string, tag: string, f: () => void, main: boolean): void => { h.add(s.button({ x: x, y: B, w: w, h: 84, label: label, size: 32, main: main, layer: Z.menu + 4, tag: tag, go: f })); }; s.onBack = () => void go(leave);
    if (ok && to && !d.own && !extra) { btn(-256, 220, s.say('map'), 'map', () => void go(leave), false); btn(-8, 250, s.say('again'), 'again', () => void go(fresh), false); btn(250, 230, s.say('next'), 'next', () => void go(() => quit('play', { id: to })), true); s.lead('next'); } else { btn(-176, 310, s.say('again'), 'again', () => void go(fresh), !ok); btn(176, 310, s.say(d.own ? 'back' : 'map'), 'map', () => void go(leave), ok); s.lead(ok ? 'map' : 'again'); }
  }
  /** After the last evening they get up by themselves and sit down again, all mixed. */
  async function ending(): Promise<void> {
    const w: Actor[] = [], at: [number, number, number][] = []; seats.forEach((row, r) => row.forEach((p, c) => { p.tag?.kill(); p.knot?.kill(); p.bubble.visible = false; if (p.who) { w.push(p.who); at.push([X(r, c), Y(r) + 88 * z, Lr(r)]); } })); const to = at.slice().sort((p, q) => Math.sin(p[0] * 3 + p[1]) - Math.sin(q[0] * 3 + q[1])), from = w.map((q) => [q.x, q.y]); hear(ctx, 'step', { volume: 0.5 });
    await s.run(2.2, (k) => { w.forEach((q, i) => { const e = Math.min(1, Math.max(0, k * 1.5 - (i % 9) * 0.06)); q.x = from[i][0] + (to[i][0] - from[i][0]) * e; q.y = from[i][1] + (to[i][1] - from[i][1]) * e + (e < 1 ? Math.abs(Math.sin(e * 16)) * 8 : 0); if (e > 0.5) q.layer = to[i][2]; }); }); await s.wait(0.6); hear(ctx, 'cheer', { volume: 0.6 }); const b = pic(ctx, 'bean', 0, 270, Z.menu + 5, 1.1); await s.ask(s.say('end'), s.say('endText'), [s.say('yes')]); b.kill(); ctx.platform.event('game_end', {});
  }

  // ───────── choosing a seat ─────────
  const spots = a.map((row, r) => row.map((_q, c) => s.spot({ x: X(r, c), y: Y(r) + 8 * z, w: colW * 0.94, h: rowH, layer: Z.thing, tag: `r${r}c${c}`, grab: true, alive: () => !ended, go: () => void seat({ r: r, c: c }) })));
  const shade = new Heap(); let shown: Seat | null = null, shownFor: Guest | null = null, held: Seat | null = null, mx = 1e9, my = 0, hover = false;
  function ghost(q: Seat | null): void {
    shade.clear(); shown = q; const w = q && !busy && !over && !chalking ? hand() : null; shownFor = w; if (!q || !w || !fits(show, a, w, q)) return;
    for (const p of w.m === '2' ? [0, 1] : [0]) { const v = shade.add(pic(ctx, `b-${w.f}${p ? (headOf(w) + 1) % 6 : headOf(w)}`, X(q.r, q.c + p), Y(q.r) + 96 * z, Lr(q.r) + 0.2, z * 0.9)); v.alpha = 0.8; } for (const k of talk(show, a, w, q)) if (a[k.r][k.c]) shade.add(pic(ctx, 'bubble', X(k.r, k.c) + 10 * z, Y(k.r) + 160 * z, Z.effect, Math.max(0.6, z * 0.8)));
  }
  const seatAt = (x: number, y: number): Seat | null => { for (let r = 0; r < show.rows; r++) for (let c = 0; c < show.cols; c++) if (Math.abs(x - X(r, c)) < colW * 0.49 && Math.abs(y - Y(r) - 8 * z) <= rowH / 2) return { r: r, c: c }; return null; }, same = (p: Seat | null, q: Seat | null): boolean => (p ? p.r * 99 + p.c : -1) === (q ? q.r * 99 + q.c : -1);
  s.each((dt) => {
    if (hint > 0 && (hint -= dt) <= 0 && !over) advice(); const p = ctx.input.pointer, live = !busy && !over && s.deep === 0, touch = ctx.input.device === 'touch'; if (live && p.pressed) held = seatAt(p.x, p.y); if (held && p.down && !same(held, seatAt(p.x, p.y))) held = null;
    if (!touch && Math.hypot(p.x - mx, p.y - my) > 3) { if (mx < 1e8) { s.at = null; hover = true; } mx = p.x; my = p.y; } if (s.at) hover = false; let now: Seat | null = null;
    if (live) { now = held ?? (hover && !touch ? seatAt(p.x, p.y) : null); if (!now && s.at && !touch) for (let r = 0; r < show.rows; r++) { const c = spots[r].indexOf(s.at); if (c >= 0) now = { r: r, c: c }; } }
    if (!same(now, shown) || (now && shownFor !== hand())) ghost(now); if (held && !p.down) { const q = held; held = null; if (live) void seat(q); }
    if (live) { if (ctx.input.pressed('wait')) wait(); if (ctx.input.pressed('call') && bench.length) { pick = pick + 1 >= bench.length ? (show.guests[qi] ? -1 : 0) : pick + 1; refresh(); } if (ctx.input.pressed('sorry')) sorry(); if (ctx.input.pressed('redo')) fresh(); }
  });
  let finger: (() => void) | null = null; if (id === 1 && !g.best[1]) { const f = pic(ctx, 'hand', X(1, 1) + 20, Y(1) - 34, Z.hud + 9, 1.1); let t = 0; s.each((dt) => { t += dt; f.y = Y(1) - 34 + Math.sin(t * 3) * 9; }, () => f.alive); finger = () => { f.kill(); finger = null; }; }
  s.onBack = leave; refresh(); if (ctx.input.device !== 'touch') s.lead(`r${Math.floor(show.rows / 2)}c${Math.floor(show.cols / 2)}`);
}
