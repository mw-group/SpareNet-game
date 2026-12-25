// The table: two seats, the board between them, three steps, and then everybody gets up.
import type { Actor } from '../../../engine/api/core';
import { C } from './art';
import { Floor } from './floor';
import { fold, inOut, look, out, type Btn, type Stage } from './kit';
import { acts, answer, copy, gift, kind, leader, moves, mover, over, play, price, reach, side, spell, SPELL, think, type Gear, type Done } from './rules';
import { hear, music } from './sounds';
import { boardOf, finish, foeOf, gameOf, load, store, type Match, type Prize } from './state';
import { GEARWORDS, KINDS, KINDTEXT, PEOPLE } from './words';

/** The game just finished, for the page after it. */
export const past: { match: Match | null; prize: Prize | null } = { match: null, prize: null };
export const signed = (n: number): string => (n > 0 ? '+' : n < 0 ? '−' : '') + Math.abs(n);
/** Paints pictures one by one while nothing happens, so that no page has to wait for them. */
export function ahead(s: Stage, names: string[]): void { let i = 0; s.each(() => { if (s.now > 0.4 && i < names.length) look(s.ctx, names[i++]); }); }
const SEAT = { y: [-398, 474] as [number, number], x: -276 }, PURSE: [number, number] = [262, 590];

export function table(s: Stage): void {
  const { ctx } = s, L = s.lang, saved = load(ctx), m = saved.match; if (!m) { ctx.goto('road'); return; }
  const g = gameOf(m), duo = m.mode === 'duo', foe = foeOf(m), q = boardOf(m), human = (p: 0 | 1): boolean => duo || p === 0; let busy = true, sel = -1, act: '' | Gear = '', mine = -1, seen = -1, dragged = false, downAt: [number, number] | null = null, cur = 8, keys = false, done = false;
  const nameOf = (p: 0 | 1): string => (duo ? s.say(p ? 'p2' : 'p1') : p ? PEOPLE[foe][0][L] : s.say('you')), face = (p: 0 | 1): number => (p ? foe : 0), army = (k: 0 | 1): string => s.say(k ? 'red' : 'blue');
  /** Whose rims are gold: with two people, those of the one whose step it is. */
  const rim = (): 0 | 1 => (duo ? side(g) : leader(g, 0) === 0 ? 0 : 1);
  music(ctx, spell(g.ply) === 6 ? 'last' : 'table', 0.4); ctx.platform.mayLeave(true); if (!g.log.length) ctx.platform.event('level_start', { mode: m.mode, board: m.n + 1, tries: m.help });
  s.pic('hall', 0, 0, -40); const f = new Floor(s, 0, 38, 108, saved.floor);

  // Top: a pause, the three steps, the spell, the purse
  s.face('band', 40, 590, 620, 92, 4); s.button({ x: -308, y: 590, w: 88, h: 88, icon: 'i-back', kind: 'round', id: 'back', go: () => pause() }); const feet = [0, 1, 2].map((i) => s.pic('foot', -206 + i * 62, 594, 6, { w: 58 })), pay = s.pic('coin', -122, 566, 7, { w: 30 }), part = s.text('', 20, 590, 28, { layer: 6 }); s.pic('purse', 132, 592, 6, { w: 66 }); const diff = s.text('', 246, 590, duo ? 30 : 46, { layer: 6, font: 'sign' });
  // Two seats, two people
  s.face('seat-r', 0, SEAT.y[1], 700, 120, 3); s.face('seat-b', 0, SEAT.y[0], 700, 120, 3); s.pic('p-r-1', 292, SEAT.y[1], 5, { w: 84 }); s.pic('p-b-1', 292, SEAT.y[0], 5, { w: 84 }); const label = [0, 1].map((k) => s.text('', 26, SEAT.y[k], 31, { layer: 5, color: C.lime, align: 'left', width: 444 }));
  const who = [0, 1].map((p) => s.pic(`f-${face(p as 0 | 1)}-n`, SEAT.x, 0, 34, { w: 124 })) as [Actor, Actor], mood = (p: 0 | 1, k: string, t = 1.6): void => { const n = look(ctx, `f-${face(p)}-${k}`), z = look(ctx, `f-${face(p)}-n`); who[p].setImage(n); void s.wait(t).then(() => { if (who[p].alive) who[p].setImage(z); }); };
  const seats = (): void => { for (const k of [0, 1] as const) { const p = leader(g, k); who[p].x = SEAT.x; who[p].y = SEAT.y[k]; label[k].setText(L === 0 ? `${nameOf(p)}  ·  ${army(k).replace('the ', '')}` : `${nameOf(p)}  ·  ${army(k)}`); } };
  // Below: what to do now, and the thing brought along
  s.face('say', 0, -502, 690, 72, 4); const hint = s.text('', 0, -502, 29, { layer: 6 }), tell = (t: string): void => hint.setText(L === 0 && t.length > 44 ? fold(t, 26, 640) : t); let bag: Btn | null = null, bagArt: Actor[] = [];
  const thing = (): 0 | 1 => (duo ? mover(g) : 0), bagDraw = (): void => { bag?.remove(); for (const a of bagArt) a.kill(); bagArt = []; bag = null; const p = thing(), k = g.gear[p]; if (!k || g.used[p]) return; const live = human(mover(g)) && !busy; bag = s.button({ x: -190, y: -588, w: 310, h: 92, label: GEARWORDS[k][0][L], icon: k === 'gilt' ? 'gilt-i' : k, kind: act === k ? 'main' : 'quiet', id: 'bag', size: 29, off: !live, go: () => useBag() }); };

  /** What the piece just touched is worth and how it goes. */
  const about: Actor[] = [], tellOf = (v: number): void => { for (const a of about) a.kill(); about.length = 0; if (!v) return; const k = kind(v), w = g.gear[thing()] && !g.used[thing()], x = w ? 160 : 0; about.push(s.face('tag', x, -588, w ? 370 : 660, 92, 4)); about.push(s.text(`${KINDS[k][L]}  ·  ${price(v)}`, x, w ? -562 : -570, 27, { layer: 6, color: '#ffd873' }), s.text(w ? fold(KINDTEXT[k][L], 25, 344) : KINDTEXT[k][L], x, w ? -602 : -606, 25, { layer: 6, color: C.lime, fit: w ? 350 : 630 })); };
  let bubble: Actor[] = []; const speak = (t: string): void => { if (!t) return; for (const a of bubble) a.kill(); const k = leader(g, 0) === 1 ? 0 : 1, b = [s.face('say', 68, SEAT.y[k], 548, 104, 30), s.text(fold(t, 27, 500), 68, SEAT.y[k], 27, { layer: 31 })]; bubble = b; hear(ctx, 'talk'); void s.wait(2.6).then(() => { for (const a of b) if (a.alive) a.kill(); }); };
  const bar = (): void => { const n = g.ply % SPELL, r = Math.floor(n / 2); feet.forEach((a, i) => a.setImage(look(ctx, over(g) || i < r ? 'foot-off' : 'foot'))); pay.visible = !over(g) && r < 2; part.setText(s.say('spell', spell(g.ply) + 1)); const d = g.coins[0] - g.coins[1]; diff.setText(duo ? (d ? `${d > 0 ? '1' : '2'}: +${Math.abs(d)}` : '0') : signed(d)); f.light(r === 1 && !over(g)); };

  const wipe = (): void => { f.clear(); sel = -1; seen = -1; mine = -1; act = ''; }; const targets = (i: number): number[] => (i >= 0 && g.b[i] && (g.b[i] > 0) === (side(g) === 0) ? reach(g, i) : []);
  const cursor = (): void => { if (keys) f.mark('cursor', cur, 122, 26); };
  const paint = (): void => { f.clear(); if (act === 'spade' && mine < 0) for (const c of g.mines) f.mark('take', c, 108); else if (act === 'spade') for (const a of acts(g)) { if (Math.floor((a - 3000) / 36) === mine) f.mark('dot', (a - 3000) % 36, 62, 22); } else if (act === 'gilt') { for (const a of acts(g)) f.mark('dot', a - 2000, 40, 22); } else if (sel >= 0) { f.mark('cursor', sel, 118, 7); for (const t of targets(sel)) f.mark(g.b[t] ? 'take' : 'dot', t, g.b[t] ? 110 : 62, 22); } cursor(); };
  /** With help on: what they would answer. */
  const helped = (): boolean => !duo && human(mover(g)) && !g.again && (m.help >= 2 || (m.help === 1 && g.ply % SPELL >= 4));
  const preview = (to: number): void => { f.noLine(); if (!helped()) return; const c = copy(g); play(c, sel * 36 + to); f.dashes(sel, to, true); if (over(c)) return; if (mover(c) === 0) { tell(s.say('ghostme')); return; } const a = think(c, q.deep, () => 0.5)[0]; if (a >= 0) f.dashes(Math.floor(a / 36), a % 36); tell(s.say('ghost')); };

  const useBag = (): void => { if (busy || !acts(g).length) { hear(ctx, 'nope'); return; } const k = g.gear[thing()]!; if (act === k) { wipe(); bagDraw(); ask(); paint(); return; } wipe(); if (k === 'extra') { void go(4000); return; } act = k; hear(ctx, 'pick'); tell(s.say(k === 'spade' ? 'useSpade' : 'useGilt')); bagDraw(); paint(); };
  const ask = (): void => { if (saved.played === 0 && !duo && g.ply < 2) { tell(s.say('first')); return; } if (!duo && g.ply % SPELL === 2 && spell(g.ply) >= 1 && !saved.seen.includes('mine')) { saved.seen.push('mine'); tell(s.say('mine')); return; } if (g.ply % SPELL >= 4 && g.ply < 36 && (saved.played < 2 || duo)) { tell(s.say('last')); return; } tell(g.again ? s.say('useExtra') : duo ? s.say('turn', nameOf(mover(g)), army(side(g))) : s.say('yours')); };

  /** A cell was chosen: by a tap, by Space, or by letting go of a piece. */
  const press = (i: number, drop = false): void => {
    if (busy || i < 0) return; const v = g.b[i];
    if (act === 'spade') { if (mine < 0) { mine = g.mines.indexOf(i); if (mine < 0) { hear(ctx, 'nope'); return; } hear(ctx, 'pick'); tell(s.say('useSpade2')); paint(); return; } const a = 3000 + mine * 36 + i; if (acts(g).includes(a)) void go(a); else { mine = g.mines.indexOf(i); hear(ctx, 'pick'); paint(); } return; }
    if (act === 'gilt') { if (acts(g).includes(2000 + i)) void go(2000 + i); else hear(ctx, 'nope'); return; }
    if (sel >= 0 && targets(sel).includes(i)) { if (helped() && seen !== i && !drop) { seen = i; hear(ctx, 'pick'); preview(i); return; } void go(sel * 36 + i); return; }
    if (v && (v > 0) === (side(g) === 0)) { const l = targets(i); if (!l.length) { sel = -1; paint(); hear(ctx, 'nope'); f.shake(i); tell(s.say('stuck')); return; } const same = sel === i; sel = same && !drop ? -1 : i; seen = -1; hear(ctx, 'pick'); paint(); if (sel >= 0) tell(s.say('pick')); else ask(); tellOf(v); return; }
    sel = -1; seen = -1; paint(); if (v) { hear(ctx, 'nope'); f.shake(i); for (const t of reach(g, i)) f.mark('threat', t, 58, 22); tell(s.say('notyours')); tellOf(v); } else ask();
  };
  s.scope.free = (what, x, y) => { if (busy) return; const i = f.over(x, y); if (what === 'down') { keys = false; downAt = [x, y]; dragged = false; const own = i >= 0 && !act && g.b[i] && (g.b[i] > 0) === (side(g) === 0); if (own && sel !== i) press(i); else if (own) { if (sel === i) dragged = false; } else press(i); if (own) downAt = [x, y]; else downAt = null; } else if (what === 'move' && downAt && sel >= 0) { if (!dragged && Math.hypot(x - downAt[0], y - downAt[1]) < 16) return; dragged = true; f.carry(sel, x, y); if (i !== seen && targets(sel).includes(i)) { seen = i; preview(i); } else if (i !== seen) { seen = i; f.noLine(); } } else if (what === 'up') { if (dragged && sel >= 0) { if (targets(sel).includes(i)) press(i, true); else { f.back(sel); seen = -1; } } downAt = null; dragged = false; } };
  s.scope.keys = (dx, dy, ok) => { if (s.scope.at && !s.scope.at.dead) { if (ok) return false; const from = s.scope.at.id; if (dx) return false; if ((from === 'bag' && dy > 0) || (from === 'back' && dy < 0)) { s.scope.at = null; keys = true; paint(); if (sel >= 0 && seen >= 0) preview(seen); return true; } return true; } if (ok) { if (!keys) { keys = true; paint(); return true; } press(cur); return true; } if (!keys) { keys = true; paint(); return true; } const c = (cur % 6) + dx, r = Math.floor(cur / 6) + dy; if (c < 0 || c > 5) return true; if (r < 0) { if (bag && !bag.off) { keys = false; paint(); s.focus('bag'); return false; } return true; } if (r > 5) { keys = false; paint(); s.focus('back'); return false; } cur = r * 6 + c; hear(ctx, 'step'); if (sel >= 0 && targets(sel).includes(cur) && helped()) { seen = cur; paint(); preview(cur); } else paint(); return true; };
  s.each(() => { if (s.layers > 1 || busy) return; if (ctx.input.pressed('alt')) useBag(); if (ctx.input.pressed('more')) { const l = [...g.b.keys()].filter((i) => targets(i).length), n = l.find((i) => i > (sel >= 0 ? sel : cur)) ?? l[0]; if (n !== undefined && !act) { keys = true; cur = n; s.scope.at = null; sel = -1; press(n); } } });

  // ───────── One step ─────────
  const go = async (a: number): Promise<void> => { if (busy) return; busy = true; const p = mover(g), was = g.b[a >= 0 && a < 2000 ? a % 36 : 0]; f.clear(); sel = -1; const which = act; act = ''; mine = -1; await step(play(g, a), p, a, was); void which; };
  const step = async (d: Done, p: 0 | 1, a: number, was: number): Promise<void> => {
    m.log = [...g.log]; store(ctx, saved); if (bag) bag.enable(false);
    if (d.act) { hear(ctx, d.act === 'gilt' ? 'gilt' : d.act === 'extra' ? 'stamp' : 'pick'); tell(s.say('did_' + d.act, nameOf(p))); if (d.act === 'spade') await f.dig(Math.floor((a - 3000) / 36), d.to); else if (d.act === 'gilt') { f.set(g, rim()); const [x, y] = f.at(d.to); s.fx.burst({ look: 'star', speed: [60, 190], size: [22, 0], count: 14, color: '#ffcb4d' }, x, y); } await s.wait(human(p) ? 0.5 : 1.3); await next(); return; }
    if (a < 0) { tell(s.say('pass')); await s.wait(0.9); }
    await f.show(d, PURSE); if (d.coins) { const [x, y] = PURSE; const t = s.text((p === 0 || duo ? '+' : '−') + d.coins, x - 110, y - 66, 40, { layer: 44, font: 'sign', color: p === 0 || duo ? '#ffd873' : '#ffb39a', outline: { color: C.ink, width: 8 } }); void s.run(0.9, (k) => { t.y = y - 66 + 20 * k; t.alpha = 1 - Math.max(0, k - 0.6) * 2.5; }).then(() => t.kill()); if (!duo && Math.abs(price(was)) >= 3) { mood(p, 'y'); mood((1 - p) as 0 | 1, 'x'); if (p === 1) speak(PEOPLE[foe][2][L]); else speak(PEOPLE[foe][3][L]); } }
    if (d.paid.length) { for (const [c, w] of d.paid) { const [x, y] = f.at(c), n = s.pic('coin', x, y, 42, { w: 56 }), k = leader(g, 0) === w ? 0 : 1; hear(ctx, 'pay'); void s.run(0.7, (t) => { n.x = x + (SEAT.x - x) * t; n.y = y + (SEAT.y[k] - y) * t + Math.sin(t * 3.14) * 60; }, inOut).then(() => { n.kill(); hear(ctx, 'coin'); }); await s.wait(0.22); } await s.wait(0.55); }
    bar(); if (d.swap) await change(); await next();
  };
  /** Everybody gets up, walks round the table, sits down. */
  const change = async (): Promise<void> => {
    const last = spell(g.ply) === 6; hear(ctx, 'chair'); const b = s.sign(s.say('change'), 0, 38, L === 0 ? 74 : 92, { layer: 48, color: C.lime, outline: { color: C.ink, width: 14 }, fit: 640 }); void s.run(0.3, (k) => { b.scaleX = b.scaleY = 0.7 + 0.3 * k; }, out); for (const l of label) l.setText(''); void f.rims(null); let skip = false; s.scope.free = ((old) => (w, x, y) => { if (w === 'down') skip = true; old?.(w, x, y); })(s.scope.free);
    const from = [who[0].y, who[1].y], to = [from[1], from[0]]; for (let i = 0; i < 4; i++) void s.wait(0.2 + i * 0.28).then(() => { if (!skip) hear(ctx, 'walk', { rate: 0.95 + (i % 2) * 0.1 }); }); let k = 0; await new Promise<void>((ok) => { let over1 = false; s.each((dt) => { if (over1) return; k = Math.min(1, k + dt / (skip ? 0.25 : 1.35)); const e = inOut(k); for (const p of [0, 1]) { const a = who[p]; a.y = from[p] + (to[p] - from[p]) * e; a.x = p ? SEAT.x + Math.sin(e * 3.1416) * -34 : SEAT.x + Math.sin(e * 3.1416) * 590; a.angle = Math.sin(e * 25) * 4 * (1 - Math.abs(2 * e - 1)); } if (k >= 1) { over1 = true; ok(); } }); });
    for (const a of who) a.angle = 0; hear(ctx, 'knock'); b.kill(); seats(); if (last) music(ctx, 'last', 0.42); const mineNow = leader(g, 0) === 0 ? 0 : 1; if (duo) { const p = mover(g); tell(s.say('nowd', nameOf(p), army(side(g)))); } else tell(s.say('now' + mineNow)); await f.rims(rim()); const t = s.sign(last ? s.say('end7') : duo ? s.say('nowd', nameOf(mover(g)), army(side(g))) : s.say('now' + mineNow), 0, 38, 50, { layer: 48, color: C.lime, outline: { color: C.ink, width: 12 }, fit: 640 }); await s.wait(skip ? 0.5 : last ? 1.9 : 1.2); t.kill();
  };
  const next = async (): Promise<void> => {
    if (done) return; bar(); if (over(g)) { done = true; await s.wait(0.7); const d = g.coins[0] - g.coins[1]; past.match = JSON.parse(JSON.stringify(m)) as Match; past.prize = finish(saved, m, d); store(ctx, saved); ctx.platform.event('level_end', { mode: m.mode, board: m.n + 1, coins: d }); if (d < 0) ctx.platform.event('game_over', { board: m.n + 1, coins: d }); ctx.goto('result'); return; }
    const p = mover(g); if (duo) await f.rims(rim());
    if (human(p)) { const l = moves(g); busy = false; bagDraw(); if (l[0] === -1) { void go(-1); return; } ask(); paint(); return; }
    busy = true; tellOf(0); bagDraw(); tell(s.say('wait', nameOf(p))); await s.wait(1 + Math.random() * 0.5); while (s.layers > 1) await s.wait(0.2); const a = foe === 1 && m.mode === 'solo' && g.ply < 12 && g.ply % SPELL >= 4 ? gift(g, Math.random) : answer(g, q.deep, q.more, Math.random), was = a >= 0 && a < 2000 ? g.b[a % 36] : 0; await step(play(g, a), p, a, was);
  };

  function pause(): void { const o = s.open({ w: 620, h: 560, back: () => o.close() }); s.sign(s.say('pause'), 0, 196, 48, { layer: 44 }); s.button({ x: 0, y: 78, w: 480, h: 104, label: s.say('stay'), id: 'stay', size: 40, go: () => o.close() }); s.button({ x: 0, y: -46, w: 480, h: 92, label: s.say('leave'), kind: 'quiet', id: 'leave', size: 31, go: () => ctx.goto(duo ? 'title' : 'road') }); s.button({ x: 0, y: -164, w: 480, h: 84, label: s.say('give'), kind: 'quiet', id: 'give', size: 29, go: () => { saved.match = duo ? saved.kept : null; saved.kept = null; store(ctx, saved); ctx.goto(duo ? 'title' : 'road'); } }); s.focus('stay'); }
  s.scope.back = () => { if (act || sel >= 0) { wipe(); bagDraw(); ask(); paint(); } else pause(); };

  f.set(g, rim()); seats(); bar(); s.scope.at = null; void (async () => { if (!g.log.length) { if (!duo) { const h = m.help; if (g.gear[1] && g.gear[0]) { tell(s.say('both', GEARWORDS[g.gear[0]][0][L], GEARWORDS[g.gear[1]][0][L])); speak(PEOPLE[foe][1][L]); await s.wait(1.8); } else if (h) { speak(PEOPLE[foe][1][L]); tell(s.say('aid' + h)); await s.wait(1.9); if (m.extra) { tell(s.say('aid3', m.extra)); await s.wait(1.5); } } else { speak(PEOPLE[foe][1][L]); await s.wait(0.5); } } } await next(); })();
  ahead(s, [...['b', 'r'].flatMap((c) => [1, 2, 3, 4, 5, 6].map((k) => `p-${c}-${k}`)), 'halo-b', 'halo-r', 'foot-off', 'dot', 'take', 'threat', 'cursor', 'coin', `f-${foe}-y`, `f-${foe}-x`, 'f-0-y', 'f-0-x', 'dash', 'head']);
}
