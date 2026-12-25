// One visit to the island: look who is on the boat, hold, let go, see who moves; send the neighbours with their barrow; go away again.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, PICS, sized } from './art';
import { Bellows } from './blow';
import { Heap, INK, lengthOf, MAIN, SOFT, Stage, WOOD, Z } from './kit';
import { canCarry, CELLS, GUESTS, kindOf, nearest, PAIRS, sideOf, together, type Side } from './rules';
import { hear } from './sounds';
import { floorOf, guess, landOf, load, once, order, pass, release, save, seat, smallest, type Moves, type Saved } from './state';
import { View } from './view';
import { MUSE, PAIR_WORDS, PEOPLE, TALK } from './words';

export const fitSize = (t: string, size: number, room: number): number => Math.min(size, room / Math.max(1, lengthOf(t, 1)));
/** A round corner button with a drawing on it. */
export function iconButton(s: Stage, x: number, y: number, name: string, tagName: string, go: () => void, o: { w?: number; main?: boolean; k?: number } = {}): { pin: Actor; kill(): void } { const b = s.button({ x: x, y: y, w: o.w ?? 88, h: 76, label: '', layer: Z.hud, tag: tagName, main: o.main, go: go }), p = pic(s.ctx, name, x, y + 3, Z.hud + 3, o.k ?? 1); return { pin: p, kill: () => { b.kill(); p.kill(); } }; }

/** A card over the island with one or two faces and a word; resolves when it has been read. */
export function card(s: Stage, who: number[], title: string, name: string, text: string, sound = 'come'): Promise<void> {
  return new Promise((done) => {
    const h = new Heap(), was = s.onBack, k = who.length > 1 ? 1.35 : 1.7; s.deep++; hear(s.ctx, sound, { volume: 0.6 }); const end = (): void => { h.clear(); s.deep--; s.onBack = was; done(); }; s.onBack = end;
    h.add(s.box(0, 0, 2600, 1400, '#1d3a3a', Z.shade)).alpha = 0.5; h.add(s.panel(0, 6, 700, 560, Z.menu)); h.add(s.panel(0, 236, 620, 64, Z.menu + 1, MAIN)); h.add(s.text(0, 237, title, fitSize(title, 34, 580), INK, Z.menu + 3, { font: 'title' })); h.add(s.panel(0, 82, 620, 214, Z.menu + 1, WOOD));
    who.forEach((g, i) => { const [, ph] = PICS['r' + g].size, z = Math.min(k, 196 / ph), a = h.add(pic(s.ctx, 'r' + g, who.length > 1 ? (i ? 150 : -150) : 0, 82, Z.menu + 3, z)); void s.run(0.4, (u) => { if (a.alive) a.scaleX = a.scaleY = 0.6 + 0.4 * Math.sin((u * Math.PI) / 2); }); });
    h.add(s.text(0, -58, name, fitSize(name, 30, 620), SOFT, Z.menu + 3)); h.add(s.text(0, -122, text, 32, INK, Z.menu + 3, { width: 620 })); h.add(s.button({ x: 0, y: -216, w: 300, h: 80, label: s.say('dome'), size: 32, main: true, layer: Z.menu + 3, tag: 'dome', go: end })); s.lead('dome');
  });
}

export function islandScene(ctx: Ctx, d: { back?: boolean } = {}): void {
  const s = new Stage(ctx), g: Saved = load(ctx), i = g.now, news = pass(g); ctx.platform.mayLeave(true); const early = seat(i); save(ctx);
  const v = new View(s, i.stacks, floorOf(i.no), { top: 256 }), sea = ctx.audio.loop('sea', { volume: 0.35 }), tune = ctx.audio.loop(v.dark ? 'night' : 'day', { volume: 0.3 }); v.people(i.homes); v.rest(i.air);
  let busy = true, dig = false, talkT = 0, digAt: { q: Side; i: number } = { q: 1, i: 2 }, drag: { q: Side; i: number } | null = null, pushed = false, museN = i.let; const top = new Heap(), marks = new Heap(), digHeap = new Heap(), jobs = new Heap();
  const leave = (to: string, data?: unknown): void => { save(ctx); sea.stop(0.4); tune.stop(0.4); v.end(); ctx.goto(to, data); };
  const waiting = (): number[] => [...(i.next >= 0 ? [i.next] : []), ...i.who.filter((q) => i.homes[q] < 0)];
  const digOpen = (): boolean => i.no === 2 || i.who.length >= 3;

  const want = (): string => (i.next < 0 ? (i.no === 2 && i.who.length < GUESTS ? s.say('who') : s.say('full14')) : s.line(PEOPLE[i.next].want)), lesson = (): string => {
    if (i.no === 1 && i.let === 0) return s.say('first1'); if (i.no === 1 && i.let < 3 && i.who.length === 0) { const q = smallest(i); if (q) return s.say('first2').replace('{q}', s.lang === 'en' ? s.say(q.side ? 'right' : 'left').toLowerCase() : s.say(q.side ? 'right' : 'left')).replace('{n}', String(q.p)); } return ''; };
  const rest = (): void => { if (busy) return; const l = lesson(); if (dig) bel.say(s.say(ctx.input.device === 'touch' ? 'digOn' : 'digKeys')); else if (l) bel.say(l); else if (i.air < 1) bel.say(s.say('none')); else if (i.who.length < 2 && i.next >= 0) bel.say(want() + '　' + s.say(ctx.input.device === 'keys' ? 'keysHold' : 'hold').split(/(?<=[。.])/).slice(-1)[0]); else bel.say(want()); };
  const talk = (t: string, seconds = 4): void => { bel.say(t); talkT = seconds; };

  // ───────── the top row ─────────
  const paintTop = (): void => {
    top.clear(); const l = waiting(), n = i.next; v.board(l); const x = -312; top.add(s.panel(x, 312, 434, 88, Z.hud)); if (n >= 0) { const [pw, ph] = PICS['r' + n].size; top.add(pic(ctx, 'r' + n, x - 170, 312, Z.hud + 2, Math.min(80 / pw, 78 / ph))); top.add(pic(ctx, 'want' + n, x + 156, 312, Z.hud + 2, 0.92)); const nm = s.line(PEOPLE[n].name); top.add(s.text(x - 14, 328, nm, fitSize(nm, 27, 196), INK, Z.hud + 2)); const c = s.say('count', i.who.length); top.add(s.text(x - 14, 294, c, fitSize(c, 24, 196), SOFT, Z.hud + 2)); }
    else { const t = want(); top.add(s.text(x, 312, t, fitSize(t, 30, 400), INK, Z.hud + 2)); }
    let on = true; top.add({ kill: () => { on = false; } }); s.spot({ x: x, y: 312, w: 434, h: 92, layer: Z.hud, tag: 'who', alive: () => on, go: () => { if (busy) return; if (n < 0) { if (i.no === 2 && i.who.length < GUESTS) void pick(); return; } show(); } });
    if (i.no === 2 && n >= 0) top.add(s.button({ x: -441, y: 232, w: 176, h: 58, label: s.say('who').slice(0, 14), size: 24, layer: Z.hud, tag: 'pick', go: () => { if (!busy) void pick(); } }));
    if (digOpen()) { const b = iconButton(s, 388, 312, 'barrow', 'dig', () => { if (!busy) setDig(!dig); }, { main: dig }); top.add(b); }
    top.add(iconButton(s, 486, 312, 'book', 'album', () => leave('album'))); top.add(iconButton(s, 584, 312, 'isle', 'more', () => leave('more')));
  };
  s.button({ x: -584, y: 312, w: 84, h: 76, label: '<', size: 40, layer: Z.hud, tag: 'back', go: () => leave('title') });
  s.onBack = () => { if (bel.cancel()) return; if (dig) { setDig(false); return; } leave('title'); };
  /** Points at the place where the least is missing. */
  const show = (): void => {
    marks.clear(); const n = i.next, p = nearest(landOf(i), n, i.homes); hear(ctx, 'page', { volume: 0.5 }); if (!p.lack.length) { talk(s.say('nearNo')); return; } const q = sideOf(p.home), h = landOf(i)[q];
    for (const [c, by] of p.lack) { const y = v.y(h[c]) + 44; marks.add(pic(ctx, by > 0 ? 'plus' : 'minus', v.x(q, c), y, Z.effect + 4, 1.15)); marks.add(s.panel(v.x(q, c), y + 38, 46, 36, Z.effect + 4)); marks.add(s.text(v.x(q, c), y + 38, String(Math.abs(by)), 26, INK, Z.effect + 6)); } talk(`${s.say('near')}　${s.line(PEOPLE[n].want)}`, 6); const mine = marks; void s.wait(6).then(() => mine.clear());
  };
  const pick = (): Promise<void> => new Promise((done) => {
    const h = new Heap(), was = s.onBack; s.deep++; const end = (): void => { h.clear(); s.deep--; s.onBack = was; done(); }; s.onBack = end; h.add(s.box(0, 0, 2600, 1400, '#1d3a3a', Z.shade)).alpha = 0.5; const all = GUESTS - i.who.length, rows = Math.ceil(all / 6), tall = 130 + rows * 178; h.add(s.panel(0, 0, 1180, tall, Z.menu)); h.add(s.text(0, tall / 2 - 46, s.say('who'), 36, INK, Z.menu + 2, { font: 'title' })); let k = 0, first = '';
    for (let n = 0; n < GUESTS; n++) { if (i.who.includes(n)) continue; const row = Math.floor(k / 6), x = ((k % 6) - (Math.min(6, all - row * 6) - 1) / 2) * 192, y = tall / 2 - 176 - row * 178, [pw, ph] = PICS['r' + n].size; k++; h.add(s.button({ x: x, y: y, w: 180, h: 164, label: '', main: n === i.next, layer: Z.menu + 2, tag: 'g' + n, go: () => { i.next = n; end(); void after(seat(i)); } })); h.add(pic(ctx, 'r' + n, x, y + 34, Z.menu + 4, Math.min(120 / pw, 76 / ph))); h.add(pic(ctx, 'want' + n, x, y - 40, Z.menu + 4, 0.76)); if (!first || n === i.next) first = 'g' + n; }
    s.lead(first);
  });

  // ───────── the barrow ─────────
  const paintJobs = (): void => { jobs.clear(); i.jobs.forEach((j, k) => { const h = landOf(i)[j.side], x = v.x(j.side, j.from), y = v.y(h[j.from]) + 40 + k * 4, a = jobs.add(pic(ctx, 'barrow', x, y, Z.effect + 1, 0.95)); a.scaleX = (j.to > j.from ? 1 : -1) * (j.side ? 1 : -1); if (k === 0) { jobs.add(s.panel(x, y + 44, 66, 36, Z.effect + 1)); jobs.add(s.text(x, y + 44, `${j.left}`, 26, INK, Z.effect + 3)); } }); };
  const setDig = (on: boolean): void => { dig = on; drag = null; bel.cancel(); v.ghost(1, null); paintTop(); mark(); rest(); };
  const mark = (): void => {
    digHeap.clear(); if (!dig) return; const { q, i: c } = digAt, h = landOf(i)[q], x = v.x(q, c), y = v.y(Math.max(h[c], 0)); const f = digHeap.add(sized(ctx, 'ghost2', x, y - v.uh / 2, v.cw + 6, v.uh + 6, Z.ghost + 1)); f.alpha = 0.95;
    for (const e of [-1, 1]) { const to = c + (q ? e : -e); if (to < 0 || to >= CELLS) continue; digHeap.add(s.button({ x: x + e * 66, y: Math.min(210, y + 70), w: 78, h: 72, label: '', main: true, layer: Z.hud - 4, tag: e > 0 ? 'digR' : 'digL', go: () => send(to) })); const a = digHeap.add(pic(ctx, 'arrow', x + e * 66, Math.min(210, y + 70) + 3, Z.hud - 1, 1)); a.scaleX = e; }
  };
  const send = (to: number): void => { const { q, i: c } = digAt, h = landOf(i)[q]; if (Math.abs(to - c) !== 1) { hear(ctx, 'nope', { volume: 0.5 }); talk(s.say('digTo')); return; } if (!canCarry(h, c, to)) { hear(ctx, 'nope', { volume: 0.5 }); talk(s.say('digSea')); return; } if (i.jobs.length >= 5) { hear(ctx, 'nope', { volume: 0.5 }); talk(s.say('digMany')); return; } order(i, q, c, to); save(ctx); hear(ctx, 'dig', { volume: 0.6 }); const left = i.jobs.reduce((n, j) => n + j.left, 0); paintJobs(); talk(s.say('digSet', left)); };
  const digTick = (): void => {
    const { input } = ctx, p = input.pointer, st = input.stick('walk'), fresh = Math.hypot(st.x, st.y) > 0.6 && !pushed; pushed = Math.hypot(st.x, st.y) > 0.6; if (!dig || s.deep) return;
    if (drag) { const c = v.cellAt(p.x); if (p.down) { const h = [...landOf(i)[drag.q]]; if (c && c.q === drag.q && Math.abs(c.i - drag.i) === 1 && canCarry(h, drag.i, c.i)) { h[drag.i]--; h[c.i]++; v.ghost(drag.q, h, 1); } else v.ghost(1, null); } else { v.ghost(1, null); const from = drag; drag = null; if (c && (c.q !== from.q || c.i !== from.i)) { if (c.q === from.q) send(c.i); else talk(s.say('digTo')); } } }
    if (s.at) return; if (fresh && Math.abs(st.x) > 0.6) { let line = (digAt.q ? digAt.i + 1 : -digAt.i - 1) + (st.x > 0 ? 1 : -1); if (line === 0) line = st.x > 0 ? 1 : -1; line = Math.max(-CELLS, Math.min(CELLS, line)); digAt = { q: line > 0 ? 1 : 0, i: Math.abs(line) - 1 }; hear(ctx, 'move', { volume: 0.4 }); mark(); }
    const e = input.pressed('takeL') ? -1 : input.pressed('takeR') ? 1 : 0; if (e) send(digAt.i + (digAt.q ? e : -e));
  };

  // ───────── what follows a change ─────────
  const pairs = async (): Promise<void> => { for (let p = 0; p < PAIRS.length; p++) if (!g.pairs[p] && together(i.homes, p)) { g.pairs[p] = true; save(ctx); await card(s, PAIRS[p], s.say('pairs'), `${s.line(PEOPLE[PAIRS[p][0]].name)}　＋　${s.line(PEOPLE[PAIRS[p][1]].name)}`, s.line(PAIR_WORDS[p]), 'pair'); break; } };
  const after = async (m: Moves): Promise<void> => {
    busy = true; save(ctx); marks.clear(); const w = i.homes; for (const q of m.lost) { v.sign(q, 'sad', 1); }
    if (m.lost.length) { talk(s.line(PEOPLE[m.lost[0]].lost), 5); hear(ctx, 'lost', { volume: 0.4 }); await Promise.all(m.lost.map((q) => v.move(q, -1))); } if (m.moved.length || m.back.length) await Promise.all([...m.moved, ...m.back].map((q) => v.move(q, w[q]))); v.board(waiting().filter((q) => q !== m.came));
    if (m.came >= 0) { const q = m.came; await v.move(q, w[q]); v.people(w); ctx.platform.event('level_complete', { level: i.who.length }); await s.wait(0.4); await card(s, [q], s.say('somebody'), s.line(PEOPLE[q].name), s.line(PEOPLE[q].hello)); paintTop(); v.rest(i.air); talk(s.line(TALK[i.who.length - 1]), 5);
      if (i.who.length === 3 && i.no === 1) { await s.wait(1.6); talk(s.say('digNew'), 5); } if (i.full) { await s.wait(1); leave('end'); return; }
      await pairs(); if (i.next >= 0) { await s.wait(0.6); const again = seat(i); if (again.came >= 0) { await after(again); return; } v.sign(i.next, 'pin', 1.2); } }
    else await pairs(); if (i.no === 2 && i.next < 0 && !i.full) { busy = false; await pick(); } busy = false; paintTop(); paintJobs(); if (talkT <= 0) rest();
  };
  const go = async (q: Side, p: number): Promise<void> => {
    if (busy) return; if (p < 1) { talk(s.say('none'), 3); return; } busy = true; dig = false; digHeap.clear(); marks.clear(); s.at = null; const before = [...i.stacks[q]], out = release(i, q, p), m = seat(i); save(ctx); bel.say(s.say(out.kind === 3 ? 'comes' : out.kind === 2 ? 'middle' : 'small')); await v.pour(q, out, before, i.stacks[q]); v.rest(i.air); v.set(i.stacks); talk(s.line(MUSE[out.kind === 3 ? 6 : p < 4 ? 7 : 5]), 2.6); await after(m);
  };
  const preview = (q: Side, p: number): void => {
    faces.clear(); if (p < 1) { v.ghost(q, null); if (talkT <= 0) rest(); return; } const k = guess(i, q, p), n = kindOf(p); v.ghost(q, k.land[q], n); talkT = 0; bel.say(`${s.say(['small', 'middle', 'big'][n - 1])}　${p}　${s.say(['smallD', 'middleD', 'bigD'][n - 1])}`);
    for (const [l, name] of [[k.happy, 'yes'], [k.sad, 'sad']] as [number[], string][]) for (const w of l) { const at = i.homes[w] >= 0 ? v.place(w, i.homes[w]) : { x: v.boatAt.x, y: v.boatAt.y + 70 }; faces.add(pic(ctx, name, at.x, at.y + (PICS['r' + w].size[1] / 2) * v.scaleOf(w) + 6, Z.effect + 4, 1.2)); }
  }, faces = new Heap();
  const bel = new Bellows(s, v, [0, 1], {
    air: () => i.air, open: () => !busy && !dig, show: preview, go: (q, p) => void go(q, p), rest: () => { talk(s.say('slide'), 2.4); },
    tap: (x, y) => { const f = v.figureAt(x, y); if (f >= 0) { hear(ctx, 'r' + f, { volume: 0.5 }); const o = v.figures.filter((q) => q.g === f)[0]; o.hop = 1; talk(`${s.line(PEOPLE[f].name)}　${s.line(PEOPLE[f].home)}`, 5); return true; } if (v.aboard && Math.hypot(x - v.boatAt.x, y - v.boatAt.y - 26) < 80) { const w = waiting()[0]; if (w !== undefined) { hear(ctx, 'bell', { volume: 0.5 }); talk(`${s.line(PEOPLE[w].name)}　${s.line(i.homes[w] < 0 && i.who.includes(w) ? PEOPLE[w].lost : PEOPLE[w].wait)}`, 5); } return true; } if (Math.hypot(x - v.head.x, y - v.head.y) < 80) { v.breathe(); hear(ctx, 'sigh', { volume: 0.3, rate: 1.4 }); talk(s.line(MUSE[[0, 1, 2, 3, 4][museN++ % 5]]), 4); return true; } return false; },
  });
  const ground = s.onGround; s.onGround = (x, y) => { if (busy) return; if (!dig) { ground?.(x, y); return; } const c = v.cellAt(x); if (c && y > v.base - 20 && y < 262) { digAt = c; drag = c; mark(); hear(ctx, 'tap', { volume: 0.4 }); } };

  // ───────── time goes on while one watches ─────────
  let tock = 0; s.each((dt) => {
    digTick(); const st = ctx.input.stick('walk'); if (!s.deep && !bel.held) { if (!s.at && st.y > 0.6) { s.lead('who'); } else if (s.at && st.y < -0.6) s.at = null; }
    if (talkT > 0) { talkT -= dt; if (talkT <= 0 && !bel.held && !bel.looking) rest(); } tock += dt; if (tock < 1) return; tock = 0; if (busy || bel.held || drag || s.deep) return; const l = pass(g); if (!l.length) return; save(ctx); v.rest(i.air); v.breathe(); hear(ctx, 'breath', { volume: 0.25 }); let land = false;
    for (const n of l) { if (n.k === 'bite') { land = true; v.steam(v.x(n.side!, n.cell!), v.surface, 1.4); hear(ctx, 'bite', { volume: 0.4 }); talk(s.say('ate', 1)); } if (n.k === 'carried') { land = true; hear(ctx, 'dig', { volume: 0.6 }); talk(s.say('carried', 1)); } if (n.k === 'full') talk(s.say('full'), 5); } paintJobs(); if (land) { v.set(i.stacks); if (dig) mark(); void after(seat(i)); } else rest();
  });
  paintTop(); paintJobs(); bel.say(lesson() || want());
  void (async () => {
    await s.wait(0.5); const ate = news.filter((n) => n.k === 'bite').length, moved = news.filter((n) => n.k === 'carried').length; if (i.let > 0 && news.length > 4 && !d.back) { talk(moved ? s.say('carried', moved) : ate ? s.say('ate', ate) : s.say('back'), 4); await s.wait(1.6); }
    if (early.came >= 0) { v.homes[early.came] = -1; await after(early); } else { busy = false; if (i.no === 2 && i.next < 0 && !i.full) await pick(); await pairs(); rest(); }
    // The first minute: a hand rests on the right slope until six and lets go.
    if (i.no === 1 && i.let === 0 && once(ctx, g, 'hand')) { const hand = pic(ctx, 'hand', 540, -372, Z.hud + 8, 1); hand.angle = 12; let t = 0; s.each((dt) => { t += dt; hand.y = -366 + 14 * Math.max(0, Math.sin(t * 2.2)); hand.visible = !bel.held && i.let === 0 && s.deep === 0; }, () => hand.alive); while (i.let === 0) await s.wait(0.4); hand.kill(); }
  })();
}
