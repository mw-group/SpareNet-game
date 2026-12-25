// One run of Line 3: the bus stands or rolls on the right, whoever comes running comes from the left.
// A minute of the timetable lasts four seconds at a stop and three on the road.
import type { Actor } from '../../../engine/api/core';
import { C } from './art';
import { fold, inOut, look, out, wide, type Btn, type Hot, type Stage } from './kit';
import { chatter, dice, RIDE, STOPS, Trip, type Id, type Rider, type Stop } from './rules';
import { notebook } from './sheets';
import { hear, hum, music } from './sounds';
import { book, both, load, met, needOf, ownDay, runOf, store, today, type Own, type Run } from './state';
import { BOARD, COMMON, NAMES, SAY, STOPNAMES } from './words';

const AT = 4, ROLL = 3, BX = 205, BY = -38, BK = 1.12, SEG = 2600, DOOR = -142, FEET = -204, FAST = 150, QUEUE = -218;
const seatX = (n: number): number => BX + (-206 + Math.floor((n % 16) / 2) * 66 + (n % 2) * 33) * BK, seatY = (n: number): number => (n % 2 ? -30 : 16);
const listed = (s: Stage, k: string): string[] => s.say(k).split(' ');
/** The day's name: Monday and so on, with the season next year. */
export const dayName = (s: Stage, week: number, day: number): string => `${week > 8 ? s.say('next4', listed(s, 'seasons')[(week - 9) % 4]) : s.say('week', week)} · ${listed(s, 'days')[day]}`;
export function floated(s: Stage, x: number, y: number, v: number): void {
  const good = v > 0, h = s.pic(good ? 'heart' : 'heart-off', x - 30, y, 46, { w: 44 }), t = s.sign((good ? '+' : '−') + String(Math.abs(v)), x + 24, y, 38, { layer: 46, color: good ? C.pink : C.ink }); void s.run(1.3, (k) => { h.y = t.y = y + k * 62; h.alpha = t.alpha = Math.min(1, (1 - k) * 2.4); }, out).then(() => { h.kill(); t.kill(); });
}

export function drive(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), own = (data as { own?: Own } | null)?.own, d = own ? ownDay(saved, own) : today(saved), trip = new Trip(d), n = trip.stops.length, eve = d.eve, roll = dice(saved.runs * 97 + d.day * 5 + d.week * 311 + 9), first = !own && saved.week === 1, seen = (k: string): boolean => saved.seen.includes(k), mark = (k: string): void => { if (!seen(k)) saved.seen.push(k); };
  music(ctx, eve ? 'evening' : 'road', 0.26); const engine = hum(ctx, 'engine', 0.16), wet = d.sky === 'rain' ? hum(ctx, 'rain', 0.2) : d.sky === 'snow' ? hum(ctx, 'wind', 0.12) : null; ctx.platform.event('level_start', { level: d.week * 10 + d.day }); ctx.platform.mayLeave(false);

  // ── The country
  s.keep(ctx.world.spawn({ x: 0, y: 0, layer: -40, shape: { kind: 'rect', width: 1760, height: 1000, color: C.white } }));
  const far = [0, 1, 2].map(() => s.pic('far', 0, 26, -30)), fields = [0, 1, 2].map(() => s.pic('fields', 0, -62, -28)); s.pic('road', 0, -248, -15); const dashes = Array.from({ length: 12 }, () => s.pic('mark', 0, -172, -14));
  const beside: { a: Actor; at: number }[] = []; for (let j = 0; j < n - 1; j++) for (let i = 0; i < 6; i++) { const q = roll(), kind = i % 3 === 1 ? 'pole' : q < 0.22 ? 'hut' : 'tree', a = s.pic(kind, 0, kind === 'pole' ? -36 : kind === 'hut' ? -74 : -52, -18, { scale: kind === 'tree' ? 0.8 + q * 0.4 : 1 }); beside.push({ a, at: j + 0.27 + i * 0.1 }); }
  const stops = trip.stops.map((name, j) => ({ j, land: s.pic('l-' + name, 0, -26, -20, { w: 320 }), sign: s.pic('sign', 0, -96, 8, { scale: 0.94 }), name: s.text(STOPNAMES[name][s.lang], 0, -101, 25, { layer: 9, fit: 120 }), bench: s.pic('bench', 0, -150, -12) }));
  for (const q of stops) q.name.visible = false;
  if (eve) for (const [layer, a] of [[-10, 0.42], [24, 0.1]]) { const v = s.keep(ctx.world.spawn({ x: 0, y: -115, layer, shape: { kind: 'rect', width: 1760, height: 730, color: C.navy } })); v.alpha = a; } else if (d.sky !== 'clear') { const v = s.keep(ctx.world.spawn({ x: 0, y: -115, layer: -10, shape: { kind: 'rect', width: 1760, height: 730, color: d.sky === 'rain' ? '#5b7a94' : '#ffffff' } })); v.alpha = d.sky === 'rain' ? 0.22 : 0.5; }
  const weather = d.sky === 'clear' ? [] : Array.from({ length: d.sky === 'rain' ? 34 : 40 }, () => ({ a: s.pic(d.sky === 'rain' ? 'drop' : 'flake', roll() * 1760 - 880, roll() * 520 - 280, 23, { alpha: 0.7, scale: 0.6 + roll() * 0.6 }), v: 0.7 + roll() * 0.6 }));

  // ── The bus
  const parts = ['bus-back', 'bus-front'].map((q, k) => s.pic(q, BX, BY, k * 5, { scale: BK })), doors = { open: s.pic('door-open', DOOR, BY - 6, 6, { scale: BK }), shut: s.pic('door-shut', DOOR, BY - 6, 6, { scale: BK }) }; if (!own && (saved.grades['w' + (saved.week - 1)] ?? 0) >= 2) parts.push(s.pic('stripe', BX + 250, BY - 64, 5.5, { w: 150 }));
  const busts = new Map<Id, { a: Actor; w: Actor; z: Actor | null; n: number; lvl: number }>(), chairs: (Id | null)[] = [];

  // ── The line, the needle, the buttons
  const strip = s.keep(ctx.world.spawn({ x: 0, y: 359, layer: 30, shape: { kind: 'rect', width: 1760, height: 250, color: C.white } })); void strip;
  const X = (j: number): number => (j - (n - 1) / 2) * Math.min(100, 1000 / n), up = (j: number): boolean => j % 2 === 0, Y = (j: number): number => (up(j) ? 308 : 286), rail = (x0: number, y0: number, x1: number, y1: number): void => { const a = s.keep(ctx.world.spawn({ x: (x0 + x1) / 2, y: (y0 + y1) / 2, layer: 31, shape: { kind: 'rect', width: Math.hypot(x1 - x0, y1 - y0) + 8, height: 11, color: C.blue, radius: 5 } })); a.angle = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI; };
  for (let j = 1; j < n; j++) { const m = (X(j - 1) + X(j)) / 2, a = Y(j - 1), b = Y(j); rail(X(j - 1), a, m - 11, a); rail(m - 11, a, m + 11, b); rail(m + 11, b, X(j), b); }
  const dots = trip.stops.map((q, j) => { s.text(STOPNAMES[q][s.lang], X(j), up(j) ? 338 : 256, 25, { layer: 33, fit: 1.9 * Math.min(100, 1000 / n) }); return s.pic('stop', X(j), Y(j), 32, { w: 30 }); }), cab = s.pic('cab', X(0), Y(0) + 1, 34, { w: 54 });
  s.button({ x: -590, y: 306, w: 82, h: 78, icon: 'i-pause', kind: 'round', id: 'pause', go: () => pause() }); s.pic('jar', 530, 304, 33, { w: 60 }); const sum = s.sign('0', 598, 300, 38, { layer: 34, color: C.pink, fit: 80 }); let shown = 0;
  s.button({ x: -570, y: -296, w: 112, h: 104, icon: 'book', kind: 'card', id: 'book', size: 76, go: () => notes() });
  const G0 = -454, G1 = 156, gx = (v: number): number => G0 + ((Math.max(-1, Math.min(3, v)) + 1) / 4) * (G1 - G0), zone = (a: number, b: number, c: string): void => { s.keep(ctx.world.spawn({ x: (gx(a) + gx(b)) / 2, y: -318, layer: 30, shape: { kind: 'rect', width: gx(b) - gx(a) - 4, height: 20, color: c, radius: 4 } })); }; s.keep(ctx.world.spawn({ x: (G0 + G1) / 2, y: -300, layer: 29, shape: { kind: 'rect', width: G1 - G0 + 40, height: 92, color: C.white, radius: 14 } })); zone(-1, 0, '#7fd1ae'); zone(0, 1, C.yellow); zone(1, 3, C.pink); const needle = s.pic('needle', gx(0), -284, 31, { w: 28 });
  const BIG = { x: 416, y: -296, w: 420, h: 112 }, mk = (label: string, icon: string, kind: string, id: string, go: () => void): Btn => s.button({ ...BIG, label: s.say(label), icon, kind, id, size: 38, go, quiet: true });
  const shutB = mk('close', 'k-door', 'main', 'close', () => act()), openB = mk('open', 'i-door', 'gold', 'open', () => act()), fastB = mk('hurry', 'i-fast', 'quiet', 'hurry', () => undefined), waitB = s.button({ ...BIG, label: s.say('busy'), kind: 'off', id: 'busy', size: 34, go: () => undefined }), four = [shutB, openB, fastB, waitB]; let faceNow = -1;
  const show = (k: number): void => { if (k === faceNow) return; faceNow = k; four.forEach((b, i) => b.show(i === k)); };

  // ── Words over the bus: what somebody says, or what the player should know
  let plateNow: Actor[] = [], until = 0, weight = 0;
  const hush = (): void => { for (const a of plateNow) if (a.alive) a.kill(); plateNow = []; weight = 0; };
  const speak = (t: string, o: { who?: Id; long?: number; rank?: number } = {}): void => {
    if (plateNow.length && weight > (o.rank ?? 1)) return; hush(); weight = o.rank ?? 1; const size = 31, room = 800, txt = fold(t, size, room), rows = txt.split('\n').length, w = Math.ceil((wide(txt) * size + (o.who ? 160 : 90)) / 40) * 40, h = rows > 1 ? 104 : 76, cx = 634 - Math.max(w, 420) / 2 - Math.max(0, (900 - w) / 2);
    plateNow = [s.face('say', cx, 176, w, h, 43), s.text(txt, cx + (o.who ? 42 : 0), 177, size, { layer: 44 })]; if (o.who) plateNow.push(s.pic('face-' + o.who, cx - w / 2 + 50, 176, 45, { w: 84 })); until = s.now + (o.long ?? 2.2 + t.length * (s.lang ? 0.09 : 0.03));
  };
  /** A hint is shown while its reason lasts, once in the game. */
  let hint = '', held = 0; const teach = (k: string, on: boolean, need = 1.2): void => { if (own || seen(k)) return; if (on && !hint && weight < 2) { hint = k; held = 0; hush(); speak(s.say(k), { rank: 3, long: 60 }); } if (hint === k) { held += 1 / 60; if ((!on && held > need) || held > 9) { mark(k); hint = ''; hush(); } } };

  // ── The people at the stops
  interface Body { a: Actor; sh: Actor; x: number; f: number; name: string; j: number }
  const bodies = new Map<string, Body>(), body = (key: string, name: string, x: number, j: number): Body => { let b = bodies.get(key); if (!b) { b = { a: s.pic('p-' + name, -900, FEET + 76, 12, { scale: 0.98 }), sh: s.keep(ctx.world.spawn({ x: -900, y: FEET - 2, layer: 11, shape: { kind: 'rect', width: 64, height: 9, color: C.ink, radius: 4 } })), x, f: roll() * 4, name, j }; b.sh.alpha = 0.22; bodies.set(key, b); } return b; };
  const pose = (b: Body, q: number | null, dx: number): void => { b.a.setImage(look(ctx, q === null ? 'p-' + b.name : `p-${b.name}-${Math.floor(q) % 4}`)); b.a.x = b.sh.x = b.x + dx; const on = Math.abs(b.a.x) < 780; b.a.visible = b.sh.visible = on; }, drop = (key: string): void => { const b = bodies.get(key); if (b) { b.a.kill(); b.sh.kill(); bodies.delete(key); } };
  const school = trip.stops.indexOf('school'), bridge = trip.stops.indexOf('bridge'), pears = trip.stops.indexOf('pears'), market = trip.stops.indexOf('market'), jogAt = school >= 0 && !eve ? trip.sched[school] + 0.5 + roll() * 0.9 : 1e9, crow = market >= 0 ? s.pic('scarecrow', 0, -128, 7) : null, dog = bridge >= 0 && roll() < 0.6 ? { a: body('walker', 'walker', -650, bridge), d: s.pic('dog-0', -900, FEET + 32, 12) } : null, ducks = pears >= 0 && !eve && d.week !== 2 && roll() < 0.75 ? { a: body('duckman', 'duckman', -640, pears), d: [0, 1, 2].map(() => s.pic('duck-0', -900, FEET + 20, 13)) } : null;
  const mirror = [s.face('tag', -522, 172, 208, 124, 40), s.face('card', -522, 172, 188, 104, 41)], glass: { a: Actor; id: string }[] = [0, 1, 2].map(() => ({ a: s.pic('face-kiku', -900, 172, 44, { w: 78 }), id: 'kiku' })), ghosts = [0, 1, 2, 3].map(() => ({ a: s.pic('face-kiku', -900, 60, 7, { w: 66 }), id: 'kiku' })), seeG = (g: { a: Actor; id: string }, id: string | null, x: number, y: number, alpha = 1): void => { g.a.visible = !!id; if (!id) return; if (g.id !== id) { g.id = id; g.a.setImage(look(ctx, 'face-' + id)); } g.a.x = x; g.a.y = y; g.a.alpha = alpha; };

  // ── What may happen on the road: at most one thing on each stretch
  interface Event { id: Id; kind: 'wake' | 'phone' | 'story' | 'ask'; go: () => void; made: Actor[]; hot: Hot | null; btns: Btn[]; yes?: (y: boolean) => void }
  let ev: Event | null = null, evLeg = -1; const over = (): void => { if (!ev) return; for (const a of ev.made) if (a.alive) a.kill(); if (ev.hot) ev.hot.dead = true; for (const b of ev.btns) b.remove(); ev = null; };
  const talker = trip.d.who ? null : chatter(trip), like = (id: Id): void => { if (!own) saved.friend[id] = (saved.friend[id] ?? 0) + 1; };
  const badge = (r: Rider, icon: string, go: () => void): Event | null => { const b = busts.get(r.id); if (!b) return null; const y = 100, card = s.face('on', b.a.x, y, 84, 76, 38), p = s.pic(icon, b.a.x, y + 2, 39, { w: 54 }), e: Event = { id: r.id, kind: 'wake', go, made: [card, p], hot: s.hot({ x: b.a.x, y: 62, w: 110, h: 160, go: () => go(), bare: true }), btns: [] }; void s.run(0.3, (k) => { card.scaleX = card.scaleY = p.scaleX = p.scaleY = 0.4 + 0.6 * k; }, out); return e; };
  function happen(): void {
    evLeg = trip.k; const on = trip.aboard, nap = on.find((q) => q.sleepy && q.to === trip.k + 1), full = eve && !own ? on.find((q) => (saved.friend[q.id] ?? 0) >= 40 && !saved.told.includes(q.id)) : undefined, call = talker ? on.find((q) => q.id === talker && q.to > trip.k) : undefined;
    if (nap) { ev = badge(nap, 'zzz', () => { trip.wake(nap.id); like(nap.id); floated(s, busts.get(nap.id)?.a.x ?? 0, 60, 1); busts.get(nap.id)?.z?.kill(); hear(ctx, 'bell'); speak(s.say('quietOk'), { who: nap.id }); over(); }); return; }
    if (call && !saved.know[call.id]?.heard && SAY[call.id].tip) { ev = badge(call, 'phone', () => { (saved.know[call.id] ??= { am: 0, pm: 0, odd: 0, heard: false }).heard = true; mark('tNoteTap'); hear(ctx, 'page'); over(); speak(`${s.say('tNote')} ${SAY[call.id].note![s.lang]}`, { who: call.id, rank: 2, long: 3 }); }); hear(ctx, 'phone'); speak(SAY[call.id].tip![s.lang], { who: call.id, rank: 2, long: 5 }); return; }
    if (full) { ev = badge(full, 'heart', () => { over(); tale(full.id); }); hear(ctx, 'heart'); return; }
    if ((saved.runs > 1 || own) && on.length && roll() < 0.3) {
      const r = on[Math.floor(roll() * on.length)], yes = roll() < 0.55, opts = yes ? trip.stops.slice(trip.k + 2) : [...trip.stops.slice(0, trip.k + 1), ...STOPS.filter((q) => !trip.stops.includes(q))]; if (!opts.length) return; const to = opts[Math.floor(roll() * opts.length)] as Stop; hush(); speak(s.say('askGo', STOPNAMES[to][s.lang]), { rank: 2, long: 30 }); const answer = (y: boolean): void => { over(); hush(); if (y === yes) { trip.score += 1; like(r.id); floated(s, 420, 130, 1); speak(s.say('thanksAsk'), { rank: 2, long: 1.6 }); hear(ctx, 'bell'); } else speak(s.say('wrongAsk'), { rank: 2, long: 1.6 }); };
      ev = { id: r.id, kind: 'ask', made: [], hot: null, go: () => answer(true), yes: answer, btns: [s.button({ x: 438, y: 176, w: 136, h: 78, label: s.say('yes'), kind: 'main', id: 'yes', size: 34, layer: 45, go: () => answer(true) }), s.button({ x: 582, y: 176, w: 136, h: 78, label: s.say('no'), kind: 'quiet', id: 'no', size: 34, layer: 45, go: () => answer(false) })] };
    }
  }
  function tale(id: Id): void { const o = s.open({ w: 940, h: 460, back: () => close() }), close = (): void => { saved.told.push(id); store(ctx, saved); o.close(); }; hear(ctx, 'page'); s.sign(s.say('story', NAMES[id][s.lang]), 0, 172, 38, { layer: 44, fit: 820, color: C.blue }); s.pic('face-' + id, -340, 20, 44, { w: 170 }); s.text(fold(SAY[id].story[s.lang], 34, 580), 100, 20, 34, { layer: 44 }); s.button({ x: 0, y: -164, w: 260, h: 92, icon: 'k-next', id: 'next', go: close }); s.focus('next'); }

  // ── Deeds
  function act(): void { if (trip.phase === 'stop') { if (trip.close()) { hear(ctx, 'shut'); hush(); } else hear(ctx, 'nope'); } else if (trip.phase === 'shut' && trip.open()) hear(ctx, 'open'); }
  const notes = (): void => { hear(ctx, 'page'); mark('book'); notebook(s, saved, trip.d.know, saved.week > 8); };
  function pause(): void { ctx.platform.mayLeave(true); const shutIt = (): void => { ctx.platform.mayLeave(false); o.close(); }, o = s.open({ w: 640, h: 440, back: () => shutIt() }); s.sign(s.say('pause'), 0, 154, 50, { layer: 44, fit: 560 }); s.text(fold(s.say('runKept'), 28, 540), 0, 76, 28, { layer: 44 }); s.button({ x: 0, y: -30, w: 440, h: 100, label: s.say('carry'), id: 'go', size: 42, go: shutIt }); s.button({ x: 0, y: -146, w: 440, h: 88, label: s.say('quit'), kind: 'quiet', id: 'quit', size: 34, go: () => { engine(); wet?.(); store(ctx, saved); ctx.goto(own ? 'own' : 'title'); } }); s.focus('go'); }
  s.scope.back = pause; let chosen = -1; const tell = (r: Rider): void => { const hurry = r.ok < 5; speak(`${NAMES[r.id][s.lang]} · ${STOPNAMES[trip.stops[r.to]][s.lang]} · ${s.say(hurry ? 'hurryT' : 'easyT')}`, { who: r.id, long: 2.2, rank: 2 }); };
  s.scope.keys = (dx, dy, ok) => { if (ok) { if (trip.phase !== 'road') act(); return true; } if (dy && ev?.yes) { ev.yes(dy > 0); return true; } if ((dy || dx < 0) && trip.aboard.length) { const l = trip.aboard; chosen = (chosen + (dy > 0 || dx < 0 ? 1 : l.length - 1) + l.length) % l.length; tell(l[chosen]); } return true; };
  let overId: Id | null = null; s.scope.free = (kind, x, y) => { if (kind === 'up') return; let near: Id | null = null, best = 46; for (const [id, b] of busts) { const q = Math.hypot(b.a.x - x, (b.a.y - y) * 0.8); if (q < best) { best = q; near = id; } } if (near && (kind === 'down' || near !== overId)) { const r = trip.riders.find((q) => q.id === near)!; tell(r); } overId = near; };

  let spoken = -9; function line(r: Rider): void {
    if (s.now - spoken < 1.6) return; const q = SAY[r.id], c = saved.said[r.id] ?? 0; let t = q.in[c % 3]; if (saved.missed.includes(r.id)) { t = q.left; saved.missed = saved.missed.filter((z) => z !== r.id); } else if (r.ran && r.at > trip.sched[r.from] && c % 3 !== 1) t = c % 5 === 4 ? COMMON[c % COMMON.length] : q.ran; else if (c >= 3 && roll() < 0.35) return; saved.said[r.id] = c + 1; spoken = s.now; speak(c ? t[s.lang] : `${NAMES[r.id][s.lang]}${s.lang ? '：' : ': '}${t[s.lang]}`, { who: r.id });
  }
  const leavers: { b: Body; key: string }[] = []; let done = false, ends = 0;
  function told(): void {
    for (const q of trip.news.splice(0)) {
      const r = q.id ? trip.riders.find((z) => z.id === q.id)! : null;
      if (q.what === 'board' && r) { drop(r.id); let k = chairs.indexOf(null); if (k < 0) k = chairs.length; chairs[k] = r.id; const row = k % 2, over16 = k >= 16, a = s.pic('b-' + r.id, seatX(k) + (over16 ? 18 : 0), seatY(k), 2 + row, { w: 92 }), w = s.pic('watch-5', a.x + 28, a.y + 42, 4 + row * 0.4, { w: 38 }); w.visible = false; const nap = r.sleepy ? s.pic('zzz', a.x + 26, a.y + 38, 4.5, { w: 34 }) : null; busts.set(r.id, { a, w, z: nap, n: k, lvl: -1 }); const y0 = a.y; void s.run(0.3, (v) => { if (a.alive) a.y = y0 - 22 + 22 * v; }, out); hear(ctx, 'step'); floated(s, DOOR, 60, 2); line(r); }
      if ((q.what === 'home' || q.what === 'late') && r) { const b = busts.get(r.id); if (b) { chairs[b.n] = null; b.a.kill(); b.w.kill(); b.z?.kill(); busts.delete(r.id); } const key = 'out-' + r.id, z = body(key, r.id, DOOR, trip.k); leavers.push({ b: z, key }); floated(s, DOOR + 30, 40, q.what === 'home' ? 3 : -4); hear(ctx, q.what === 'home' ? 'coin' : 'sorry'); }
      if (q.what === 'left' && r) { floated(s, Math.max(-560, (bodies.get(r.id)?.x ?? -400)), -20, -2.5); hear(ctx, 'sorry'); }
      if (q.what === 'arrive') { over(); if (hint === 'tHurry') { mark(hint); hint = ''; } hush(); hear(ctx, 'open'); dots[trip.k].setImage(look(ctx, 'stop-on')); }
      if (q.what === 'gone') { hear(ctx, 'go'); hush(); }
      if (q.what === 'end') ends = 1.1;
    }
  }
  dots[0].setImage(look(ctx, 'stop-on')); const queue = [...trip.riders].sort((a, b) => a.from - b.from).flatMap((r) => [`p-${r.id}`, `p-${r.id}-0`, `p-${r.id}-1`, `p-${r.id}-2`, `p-${r.id}-3`, `b-${r.id}`, `face-${r.id}`]); for (const r of trip.riders) if (r.from < 1) { look(ctx, 'p-' + r.id); look(ctx, 'b-' + r.id); }
  if (!seen('first')) { mark('first'); } else if (!own) speak(`${dayName(s, d.week, d.day)} · ${s.say(eve ? 'evening' : 'morning')}${eve ? '' : `\n${s.say('board')}: ${BOARD[(d.day + d.week * 3) % BOARD.length][s.lang]}`}`.replace('\n', ' — '), { rank: 0, long: 3.4 }); else speak(s.say(eve ? 'evening' : 'morning'), { rank: 0 });
  const finger = s.pic('finger', BIG.x + 120, BIG.y - 6, 50, { w: 64 }); finger.visible = false; const seenOnce = new Set<string>(), once = (k: string, w: string): void => { if (seenOnce.has(k)) return; seenOnce.add(k); if ((saved.said as Record<string, number>)['~' + k] === undefined) { (saved.said as Record<string, number>)['~' + k] = 1; speak(s.say(w), { rank: 2, long: 2.6, ...(k === 'crow' && trip.aboard.some((q) => q.id === 'kiku') ? { who: 'kiku' as Id } : {}) }); } };
  show(0); let hurried = 0, warm = 0, stood = 0;

  s.each((dt) => {
    if (queue.length && s.layers === 1 && (warm += dt) > 0.04) { warm = 0; look(ctx, queue.shift()!); }
    if (s.layers > 1 || done) return; if (ctx.input.pressed('more')) { notes(); return; } if (ctx.input.pressed('alt') && ev) ev.go();
    const road = trip.phase === 'road', p = ctx.input.pointer, onBig = p.down && Math.abs(p.x - BIG.x) < BIG.w / 2 && Math.abs(p.y - BIG.y) < BIG.h / 2, want = road && (onBig || ctx.input.down('ok') || ctx.input.stick('nav').x > 0.5); hurried = want ? Math.min(1, hurried + dt * 0.9) : Math.max(0, hurried - dt * 2.5); trip.hurry = road ? hurried : 0; fastB.press?.(want);
    let left = dt / (road ? ROLL : AT); while (left > 0 && trip.phase !== 'end') { const q = Math.min(0.02, left); trip.step(q); left -= q; } told(); if (ends > 0 && (ends -= dt) <= 0) { done = true; finishRun(); return; }
    const moving = trip.phase === 'road', pos = trip.k + (moving ? inOut(trip.way) : 0), speed = moving ? Math.sin(Math.PI * Math.min(1, trip.way)) : 0, shift = (j: number): number => (j - pos) * SEG;
    if (moving && trip.way > 0.1 && trip.way < 0.6 && evLeg !== trip.k) happen(); if (moving && ev && trip.way > 0.95) over();

    // The country rolls by
    far.forEach((a, k) => { a.x = ((((k * 1280 - pos * 160) % 3840) + 3840) % 3840) - 1600; }); fields.forEach((a, k) => { a.x = ((((k * 1280 - pos * 640) % 3840) + 3840) % 3840) - 1600; }); dashes.forEach((a, k) => { a.x = ((((k * 160 - pos * SEG) % 1920) + 1920) % 1920) - 960; }); for (const b of beside) { b.a.x = (b.at - pos) * SEG * 0.8 - 160; b.a.visible = Math.abs(b.a.x) < 980; }
    for (const q of stops) { const x = shift(q.j), on = Math.abs(x) < 1500; q.land.visible = q.sign.visible = q.bench.visible = on; if (!on) { q.name.visible = false; continue; } q.land.x = -430 + x * 0.8; q.sign.x = -318 + x; q.bench.x = -452 + x; q.name.x = q.sign.x; q.name.visible = false; } if (crow) crow.x = -556 + shift(market);
    for (const w of weather) { w.a.y -= dt * (d.sky === 'rain' ? 560 : 70) * w.v; w.a.x -= dt * ((d.sky === 'rain' ? 110 : 16) + speed * 420) * w.v; if (w.a.y < -300) w.a.y += 530; if (w.a.x < -880) w.a.x += 1760; }
    const sway = trip.hurry > 0.55 ? Math.sin(s.now * 9) * 2.2 : speed * Math.sin(s.now * 6) * 0.9; parts.forEach((a) => { a.y = (a === parts[2] ? BY - 64 : BY) + sway; }); doors.open.visible = trip.phase === 'stop' || trip.phase === 'end'; doors.shut.visible = !doors.open.visible; doors.shut.y = doors.open.y = BY - 6 + sway;

    // Whoever is at a stop
    const line0 = trip.waiting.sort((a, b) => a.at - b.at); let near: Rider | null = null;
    for (const r of trip.riders) {
      if (r.state === 'aboard' || r.state === 'home') continue; const here = r.from === trip.k && !moving; if (!here && Math.abs(r.from - pos) > 0.62) { if (r.from < pos) drop(r.id); continue; }
      const gap = r.at - trip.t, dx = shift(r.from); if (r.state === 'missed') { const b = bodies.get(r.id); if (b) pose(b, null, dx); continue; }
      if (gap > 0) { const x = QUEUE - gap * AT * FAST; if (here && x < -640 && gap <= trip.sight && (!near || r.at < near.at)) near = r; if (x < -920) continue; const b = body(r.id, r.id, x, r.from); b.x = x; b.f += dt * (gap * AT < 1 ? 7 : 8.5); pose(b, here ? b.f : null, dx); continue; }
      const i = here ? line0.indexOf(r) : trip.riders.filter((q) => q.from === r.from && q.state === 'away' && q.at < r.at).length, b = body(r.id, r.id, QUEUE - i * 66, r.from), to = trip.now === r ? DOOR : QUEUE - Math.max(0, i) * 66 - (trip.now ? 40 : 0), was = b.x; b.x += Math.max(-dt * 260, Math.min(dt * 260, to - b.x)); b.f += dt * 7; pose(b, Math.abs(b.x - was) > 0.4 ? b.f : null, dx); b.a.layer = trip.now === r ? 13 : 12;
    }
    for (const q of [...leavers]) { q.b.x -= dt * 150; q.b.f += dt * 6; pose(q.b, q.b.f, shift(q.b.j)); q.b.a.scaleX = -0.98; if (q.b.a.x < -920) { drop(q.key); leavers.splice(leavers.indexOf(q), 1); } }
    // Those who never get in
    if (school >= 0 && Math.abs(school - pos) < 0.6 && jogAt < 1e8) { const x = QUEUE - (jogAt - trip.t) * AT * FAST; if (x > -920 && x < 960) { const b = body('jogger', 'jogger', x, school); b.x = x; b.f += dt * 8.5; b.a.layer = 14; pose(b, b.f, shift(school)); if (x > -60) once('jog', 'jog'); } } else drop('jogger');
    if (dog && Math.abs(bridge - pos) < 0.6) { const b = dog.a, go = trip.k === bridge && !moving && b.x < -400; if (go) b.x += dt * 70; b.f += dt * 4; pose(b, go ? b.f : null, shift(bridge)); dog.d.x = b.a.x + 72; dog.d.visible = b.a.visible; dog.d.setImage(look(ctx, 'dog-' + (Math.floor(s.now * 4) % 2))); if (!go && trip.k === bridge && !moving) once('dog', 'dog'); } else if (dog) dog.d.x = -900;
    if (ducks && Math.abs(pears - pos) < 0.6) { const b = ducks.a, go = trip.k === pears && !moving; if (go) b.x += dt * 46; b.f += dt * 3; pose(b, go ? b.f : null, shift(pears)); ducks.d.forEach((a, k) => { a.x = b.a.x + 60 + k * 44; a.y = FEET + 20; a.visible = b.a.visible; a.setImage(look(ctx, 'duck-' + ((Math.floor(s.now * 5) + k) % 2))); }); if (b.x > -480) once('ducks', 'ducks'); } else if (ducks) for (const a of ducks.d) a.x = -900;
    if (crow && trip.k === market && trip.quiet && !trip.running.length) { stood += dt; if (stood > 1.6) once('crow', 'crow'); }

    // The mirror: at a stop who comes from beyond the edge, on the road who stands at the next one
    const g: Id[] = near ? [near.id] : moving && trip.way > 0.35 ? trip.riders.filter((q) => q.from === trip.k + 1 && q.at <= trip.t).slice(0, 3).map((q) => q.id) : []; mirror.forEach((a) => { a.visible = g.length > 0; }); glass.forEach((q, k) => seeG(q, g[k] ?? null, near ? -590 + Math.max(0, Math.min(1, 1 - ((near.at - trip.t) * AT * FAST - 430) / 600)) * 130 : -522 + (k - (g.length - 1) / 2) * 60, 172 + (near ? Math.sin(s.now * 14) * 3 : 0)));
    const exp = moving || trip.phase !== 'stop' ? [] : trip.expected().filter((q) => q.at - trip.t < 3.2); ghosts.forEach((q, k) => { const e = exp[k]; seeG(q, e ? e.r.id : null, -376 - k * 74, 92, e ? 0.28 + 0.4 * Math.max(0, 1 - (e.at - trip.t) / 3) : 0); });

    // Heads in the bus, with their clocks
    const slow = d.sky === 'snow' ? 1.05 : 1, lateNow = moving ? trip.t + (1 - trip.way) * RIDE * slow - trip.sched[trip.k + 1] : trip.late; let low = 9;
    for (const r of trip.aboard) { const b = busts.get(r.id); if (!b) continue; const rest = r.ok - Math.max(0, lateNow), v = r.ok > 5 ? -1 : rest <= 0 ? 0 : Math.min(5, Math.ceil(rest / 0.34)); if (v !== b.lvl) { b.lvl = v; b.w.visible = v >= 0; if (v >= 0) b.w.setImage(look(ctx, 'watch-' + v)); } if (v >= 0) low = Math.min(low, v); const y = seatY(b.n) + sway * 1.3; b.a.y += (y - b.a.y) * Math.min(1, dt * 12); b.w.y = b.a.y + 42 + (v === 1 || v === 0 ? Math.abs(Math.sin(s.now * 5)) * 5 : 0); if (b.z) b.z.y = b.a.y + 40 + Math.sin(s.now * 2) * 4; }
    needle.x += (gx(lateNow) - needle.x) * Math.min(1, dt * 8); cab.x = X(trip.k) + (moving ? (X(trip.k + 1) - X(trip.k)) * inOut(trip.way) : 0); cab.y = 1 + Y(trip.k) + (moving ? (Y(Math.min(n - 1, trip.k + 1)) - Y(trip.k)) * Math.max(0, Math.min(1, (inOut(trip.way) - 0.4) / 0.2)) : 0); if (Math.round(trip.score) !== shown) { shown = Math.round(trip.score); sum.setText(` ${shown < 0 ? '−' + -shown : shown} `); }
    show(moving ? 2 : trip.phase === 'shut' ? 1 : trip.quiet ? 0 : 3); if (plateNow.length && s.now > until && weight < 3) hush();

    // Hints, each when it is needed and only once
    const run = trip.running.length > 0; teach('tWait', first && trip.quiet && run); const alone = first && trip.quiet && !run && !eve; teach('tClose', alone && seen('tWait')); finger.visible = hint === 'tClose'; finger.y = BIG.y - 14 + Math.sin(s.now * 5) * 7;
    if (saved.runs > 0) { teach('tEarly', trip.quiet && trip.t < trip.sched[trip.k] - 0.3 && trip.k > 0); teach('tWatch', low <= 2, 3); teach('tHurry', moving && lateNow > 0.45, 1.5); teach('tFull', trip.aboard.length >= 7 && trip.quiet && run, 2.5); teach('tExpect', exp.length > 0 && !run && trip.quiet, 2.5); if (ev && !ev.yes && saved.runs > 2) teach('tNoteTap', !!talker && ev.id === talker, 1); }
  });

  // ── The run is over
  function finishRun(): void {
    over(); hush(); engine(); wet?.(); ctx.platform.mayLeave(true); ctx.platform.event('level_end', { level: d.week * 10 + d.day, hearts: Math.round(trip.score) }); if (own) { ownOver(own, runOf(trip)); return; }
    const b = book(saved, trip), r = b.run, whole = b.kept ? both(b.kept, r) : null, all = b.eve && whole && !whole.left; store(ctx, saved); hear(ctx, all ? 'won' : 'done'); s.open({ w: 1000, h: 660 });
    s.sign(`${dayName(s, b.week, b.day)} · ${s.say(b.eve ? 'evening' : 'morning')}`, 0, 250, 42, { layer: 44, fit: 880, color: C.blue }); if (all) { s.face('on', 0, 184, 620, 62, 43); s.text(s.say('none'), 0, 185, 32, { layer: 44, fit: 580 }); }
    const y0 = all ? 116 : 160, rows: [string, string][] = [['tick', s.say('sum', r.picked, r.home)], [r.late ? 'watch-0' : 'watch-5', s.say('lateSum', r.late)], [r.left ? 'heart-off' : 'run', s.say('leftSum', r.left)], ['ask', s.say('waitSum', Math.round(r.wait))]]; if (r.shake > 0.5) rows.push(['bus', s.say('shakeSum', Math.round(r.shake))]); rows.forEach(([i, t], k) => { s.pic(i === 'bus' ? 'cab' : i, -430, y0 - k * 50, 44, { w: 44 }); s.text(t, -390, y0 - k * 50, 30, { layer: 44, align: 'left' }); });
    s.pic('jar', 180, 60, 44, { w: 130 }); const big = s.sign('0', 330, 82, 84, { layer: 44, color: C.pink }), v = Math.round(r.score); void s.run(1.1, (k) => big.setText(` ${v < 0 ? '−' : ''}${Math.abs(Math.round(v * k))} `), out); s.pic('coin', 270, 4, 44, { w: 42 }); s.text(`+${r.fare}`, 306, 4, 30, { layer: 44, align: 'left' });
    const need = needOf(b.week), part = Math.max(0.01, Math.min(1, saved.hearts / need)), W = 880, bar = (w: number, c: string, l: number): Actor => s.keep(ctx.world.spawn({ x: 0, y: -98, layer: l + s.scope.base, shape: { kind: 'rect', width: w, height: 26, color: c, radius: 6 } })); bar(W, C.light, 43); const fill = bar(W, C.pink, 44); void s.run(1, (k) => { fill.scaleX = part * k + 0.001; fill.x = -W / 2 + (W * part * k) / 2; }, out); s.text(s.say('needs', Math.round(saved.hearts), need), 0, -140, 30, { layer: 44 });
    if (b.learnt.length) { const l = b.learnt.slice(0, 5); s.text(s.say('learnt'), -440, -190, 28, { layer: 44, align: 'left' }); l.forEach((id, k) => s.pic('face-' + id, 20 + k * 84, -190, 44, { w: 72 })); }
    s.button({ x: 0, y: -270, w: 420, h: 88, label: s.say(b.eve ? (saved.rest ? 'weekend' : 'on') : 'on'), id: 'next', size: 40, go: () => ctx.goto(saved.rest ? 'weekend' : 'drive') }); s.focus('next');
  }
  function ownOver(o: Own, r: Run): void {
    const all = both(o.sum, r); if (!o.eve) { ctx.goto('drive', { own: { ...o, eve: true, sum: all } }); return; }
    const set = o.n >= 0, good = set ? met(o.n, all) : !all.left && !all.late; if (set && good && !saved.solved.includes(o.n)) { saved.solved.push(o.n); store(ctx, saved); } hear(ctx, good ? 'won' : 'done'); s.open({ w: 860, h: 520 }); s.sign(s.say(good ? 'solved' : 'notYet'), 0, 190, 60, { layer: 44, color: good ? C.green : C.ink, fit: 760 }); [s.say('leftSum', all.left), s.say('lateSum', all.late), s.say('pScore', Math.round(all.score))].forEach((t, k) => { s.pic(['run', 'watch-0', 'heart'][k], -190, 96 - k * 62, 44, { w: 48 }); s.text(t, -140, 96 - k * 62, 34, { layer: 44, align: 'left' }); });
    s.button({ x: -200, y: -176, w: 370, h: 96, label: s.say('retry'), kind: good ? 'quiet' : 'main', id: 'again', size: 34, go: () => ctx.goto('drive', { own: { ...o, eve: false, sum: null } }) }); s.button({ x: 200, y: -176, w: 370, h: 96, label: s.say('toOwn'), kind: good ? 'main' : 'quiet', id: 'list', size: 34, go: () => ctx.goto('own') }); s.focus(good ? 'list' : 'again');
  }
}
