// One walk up a road: clearing after clearing. Fingers and keys go in, rules.ts moves by sixtieths of a second, this shows it.
import type { Actor } from '../../../engine/api/core';
import { GROUND, METRE } from './art';
import { back, fold, look, out, wide, type Stage } from './kit';
import { begin, Fight, hitsFor, hornsFor, owed, rest, ROADS, teaAfter, W, type Thing, type Walk } from './rules';
import { music, hear } from './sounds';
import { fallen, gateSheet, pauseSheet, teaSheet } from './sheets';
import { load, store } from './state';

export interface WalkData { road?: number; resume?: boolean }
const TICK = 1 / 60, CREAM = '#fdf3dc', DEG = 180 / Math.PI, TOP = 478;
const X = (x: number): number => (x - W / 2) * METRE, Y = (y: number): number => TOP - y * METRE, deep = (y: number): number => 2 + y;
const FIRST = 'abc';
/** Figures are drawn larger than the ground they stand on, to be seen on a phone. */
const BIG = 1.24, SELF = 1.2;

export function walk(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? {}) as WalkData, saved = load(ctx), road = d.resume && saved.run ? saved.run.road : d.road ?? 0;
  const w: Walk = d.resume && saved.run ? saved.run : begin(road, saved.kind, road === 5 ? null : saved.take, saved.fails[road] ?? 0, Math.floor(ctx.random.next() * 1e9)), r = ROADS[road], lesson = road === 0 && saved.done === 0, dev = (): string => ctx.input.device;
  if (!d.resume || !saved.run) { if (w.charms.length) saved.bank -= 6; saved.take = null; ctx.platform.event('level_start', { level: road + 1 }); }
  music(ctx, 'walk', 0.4); let f = new Fight(w), mine: Actor[] = [], halted = true, left = 0, shown = w.horns, tick = 0;

  // ── The frame: hearts and horns above, the road under them, three buttons below
  s.pic('field-' + road, 0, 113, -50); s.face('bar', 0, 584, 744, 146, 20); s.face('bar', 0, -468, 744, 362, 20);
  s.button({ x: -308, y: 604, w: 84, h: 76, icon: 'i-pause', kind: 'round', id: 'pause', layer: 22, size: 46, go: () => pause() });
  let hearts: Actor[] = []; const heartUp = (): void => { if (hearts.length !== w.most) { hearts.forEach((a) => a.kill()); const g = Math.min(40, 386 / w.most); hearts = [...Array(w.most).keys()].map((i) => s.pic('i-heart', -238 + i * g, 604, 22 + i * 0.01, { w: 44 })); } hearts.forEach((a, i) => a.setImage(look(ctx, i < w.hearts ? 'i-heart' : 'i-heart-off'))); };
  const goal = (): number => (r.toll && w.at < r.toll.after ? r.toll.n : owed(w)); s.face('tag', 254, 604, 200, 72, 21); const hornPic = s.pic(r.toll ? 'i-gate' : 'i-horn', 184, 604, 22, { w: 54 }), hornT = s.text('00/00', 272, 604, 36, { font: 'sign', color: '#ffd772', layer: 22 }), hornG = s.text('00/00', 272, 604, 36, { font: 'sign', color: '#a9f0b0', layer: 22 });
  const count = (pop = false): void => { const ok = shown >= goal(); for (const a of [hornT, hornG]) a.setText(`${shown}/${goal()}`); hornT.visible = !ok; hornG.visible = ok; if (pop) { hornT.scaleX = hornT.scaleY = 1.3; } };
  const gap = Math.min(52, 620 / (r.n - 1)), pips = [...Array(r.n).keys()].map((i) => s.pic(r.kings.includes(i + 1) ? 'i-crown' : 'i-dot', (i - (r.n - 1) / 2) * gap, 543, 22, { w: r.kings.includes(i + 1) ? 40 : Math.min(30, gap * 0.8) }));
  for (let i = 1; i < r.n; i++) { const x = (i - 0.5 - (r.n - 1) / 2) * gap; if (r.toll?.after === i) s.pic('i-gate', x, 545, 23, { w: 38 }); else if (teaAfter(r, i)) s.pic('i-tea', x, 548, 23, { w: 32 }); }
  const here = s.pic('i-here', 0, 543, 24, { w: 40 }); const road2 = (): void => { pips.forEach((a, i) => { if (!r.kings.includes(i + 1)) a.setImage(look(ctx, i < w.at ? 'i-done' : 'i-dot')); a.alpha = i <= w.at ? 1 : 0.6; }); here.x = (Math.min(w.at, r.n - 1) - (r.n - 1) / 2) * gap; };

  // The tray and the buttons
  s.face('tag', 0, -338, 696, 86, 21); let tray: Actor[] = []; const more = s.text('×00', 290, -338, 34, { font: 'sign', color: CREAM, layer: 23 });
  const trayUp = (): void => { const n = Math.min(9, w.rice); while (tray.length > n) tray.pop()!.kill(); while (tray.length < n) tray.push(s.pic('rice-' + w.kind, -304 + tray.length * 62, -336, 22, { w: 64 })); more.setText('×' + w.rice); };
  interface Key { id: string; x: number; w: number; h: number; face: Actor; pic: Actor; t: Actor; hint: Actor | null; on: boolean; k: number }
  const KY = -494, key = (id: string, x: number, kw: number, kh: number, kind: string, icon: string, letter: string): Key => ({ id, x, w: kw, h: kh, face: s.face(kind, x, KY, kw, kh, 22), pic: s.pic(icon, x, KY + 24, 23, { w: Math.min(kw, kh) * 0.62 }), t: s.text(s.say(id === 'feed' ? 'feed' : id) + '      ', x, KY - kh / 2 + 38, 34, { font: 'sign', color: id === 'feed' ? '#5b2d12' : CREAM, layer: 24 }), hint: letter ? s.text(letter, x + kw / 2 - 30, KY + kh / 2 - 34, 24, { color: id === 'feed' ? '#5b2d12' : CREAM, layer: 24 }) : null, on: true, k: 1 });
  const L = dev() === 'touch' ? ['', '', '', ''] : dev() === 'pad' ? ['Y', 'A', 'B', 'X'] : ['F', 'K', 'E', 'J'];
  const kFeed = key('feed', -224, 226, 206, 'gold', 'rice-' + w.kind, L[0]), kRoll = key('roll', -224, 226, 206, 'quiet', 'i-roll', L[1]), kEat = key('eat', 0, 196, 186, 'quiet', 'child-eat', L[2]), kHit = key('hit', 222, 236, 216, 'main', 'i-hit', L[3]), keys = [kFeed, kRoll, kEat, kHit]; kEat.pic.scaleX = kEat.pic.scaleY = 1.02; for (const k of keys) k.t.setText(s.say(k.id));
  const showKey = (k: Key, on: boolean): void => { if (k.on === on) return; k.on = on; for (const a of [k.face, k.pic, k.t, k.hint]) if (a) a.visible = on; if (on) k.k = 0.8; };
  let isNext = false; const nextIs = (on: boolean): void => { if (isNext === on) return; isNext = on; kHit.pic.setImage(look(ctx, on ? 'i-next' : 'i-hit')); kHit.t.setText(s.say(on ? 'next' : 'hit')); kHit.k = 0.8; };

  // ── The clearing's own actors
  const own = (a: Actor): Actor => { mine.push(a); return a; };
  let beastA: Actor, childA: Actor, malletA: Actor, shadeB: Actor, shadeC: Actor, plateA: Actor, hitP: Actor, hitT: Actor, hornP: Actor, hornN: Actor, spot: Actor, lane: Actor, stars: Actor[] = [], lamps: [Thing, Actor][] = [], fat = 0, pop = 0, flip = 1, step = 0, twist = 1, plateK = 1, chase = false, raised = false, wonT = 0, thrown = 0, paintQ: string[] = [], hurtT = 0, squash = 0, treadT = 0;
  const names = (q: number): string[] => ['a', 'o', 'go', 'sit'].map((p) => `${f.id}-${q}-${p}`);
  function build(): void {
    for (const a of mine) if (a.alive) a.kill(); mine = []; stars = []; lamps = []; f = new Fight(w); fat = 0; pop = 0; chase = raised = false; wonT = 0; thrown = 0; squash = 0; hurtT = 0;
    if (['brook', 'mud', 'slope', 'bridge', 'ring'].includes(f.ground)) own(s.pic('g-' + f.ground, 0, f.ground === 'brook' ? Y(6) : f.ground === 'mud' ? Y(5.7) : 107, -40));
    for (const t of f.things) { const a = own(s.pic(t.kind === 'lamp' ? 'lamp' : t.kind, X(t.x), Y(t.y) + (t.kind === 'tree' ? 66 : t.kind === 'hay' ? 18 : t.kind === 'lamp' ? 42 : 52), deep(t.y))); if (t.kind === 'lamp') lamps.push([t, a]); }
    if (f.ground === 'ring') for (let i = 0; i < 8; i++) { const a = ((i + 0.5) / 8) * Math.PI * 2; own(s.pic('stump', Math.cos(a) * 316, 107 + Math.sin(a) * 330, 1, { w: 74 })); }
    spot = own(s.pic('spot', 0, 0, -20)); lane = own(s.pic('lane', 0, 0, -20)); spot.visible = lane.visible = false; shadeB = own(s.pic('shade', 0, 0, -10)); shadeC = own(s.pic('shade', 0, 0, -10, { scale: 0.75 }));
    beastA = own(s.pic(`${f.id}-0-a`, 0, 0, 5)); childA = own(s.pic('child-a', 0, 0, 6)); malletA = own(s.pic('mallet', 0, 0, 6, { scale: SELF }));
    plateA = own(s.face('card', 0, 0, 262, 72, 17)); hitP = own(s.pic('i-hit', 0, 0, 18, { w: 48 })); hitT = own(s.text('×00', 0, 0, 34, { font: 'sign', layer: 18 })); hornP = own(s.pic('i-horn', 0, 0, 18, { w: 46 })); hornN = own(s.text('×00', 0, 0, 34, { font: 'sign', color: '#b25a0c', layer: 18 })); numbers();
    paintQ = [...names(0), ...names(1), ...names(2), ...names(3), 'child-b', 'child-up', 'child-sit', 'child-glad', 'child-eat', 'ball', 'bang']; for (const q of names(0)) look(ctx, q); nextIs(false);
    road2(); count(); heartUp(); trayUp(); keysUp(); s.pic('bang', 0, 9999, -60).kill();
    if (f.id !== 'lump' && !saved.met.includes(f.id)) { saved.met.push(f.id); tell(s.say(({ goat: 'nGoat', hog: 'nHog', bear: 'nBear', thief: 'nThief', king: 'nKing' } as Record<string, string>)[f.id]), 5); }
    else { const g = ({ cedars: 'gTree', lamps: 'gLamp', bamboo: 'gBamboo', bridge: 'gBridge', brook: 'gBrook', mud: 'gMud', slope: 'gSlope', hay: 'gHay' } as Record<string, string>)[f.ground]; if (g && !saved.met.includes(g)) { saved.met.push(g); tell(s.say(g), 5); } }
    if (lesson) { if (w.at === 0) { tell(s.say('c1', f.hits), 60); point(222, KY); } else if (w.at === 1) { tell(s.say('c2'), 60); point(-224, KY); } }
    saved.run = JSON.parse(JSON.stringify(w)) as Walk; store(ctx, saved);
  }
  const numbers = (): void => { hitT.setText(s.say('hits', f.on ? Math.max(0, Math.ceil(f.life / (f.full / hitsFor(w, f.id, f.fat)) - 1e-6)) : f.hits)); hornN.setText(s.say('hits', hornsFor(w, f.id, f.fat))); plateK = 1.25; };
  const keysUp = (): void => { const early = lesson && w.at < 2, over = !!f.over; showKey(kFeed, !f.on && !over && !(lesson && w.at === 0) && f.fat < 3 && w.rice >= f.bite); showKey(kRoll, (f.on && !over) || (!f.on && !over && !kFeed.on && !(lesson && w.at === 0))); showKey(kEat, !over && w.hearts < w.most && w.rice > 0 && !(early && !f.on && w.at === 1 && f.fat < 1)); showKey(kHit, over ? wonT > 0.9 && f.over === 'won' : !(lesson && w.at === 1 && f.fat < 1)); };

  // ── One line, on its own plate, over the lower edge of the meadow
  let note: Actor[] = [], noteT = 0; const tell = (t: string, seconds = 3.2): void => { for (const a of note) a.kill(); const q = fold(t, 33, 600), rows = q.split('\n').length, pw = Math.min(700, Math.ceil((wide(q) * 33 + 70) / 20) * 20); note = [s.face('tag', 0, -232, pw, 34 + rows * 42, 30), s.text(q, 0, -231, 33, { color: CREAM, layer: 31 })]; noteT = seconds; const l = note; void s.run(0.18, (k) => { for (const a of l) if (a.alive) { a.alpha = k; a.scaleX = a.scaleY = 0.9 + 0.1 * k; } }, back); };
  let hand: Actor | null = null, handAt: [number, number] = [0, 0]; const point = (x: number, y: number): void => { handAt = [x, y]; hand ??= s.pic('hand', x, y, 40, { w: 92 }); hand.visible = true; }, unpoint = (): void => { if (hand) hand.visible = false; };
  const big = (t: string, y = 250): void => { const a = s.sign(t, 0, y, 60, { color: CREAM, outline: { color: '#22304f', width: 10 }, layer: 32, fit: 640 }); void s.run(0.25, (k) => { a.scaleX = a.scaleY = 0.6 + 0.4 * k; }, back).then(() => s.wait(1.1)).then(() => s.run(0.3, (k) => { a.alpha = 1 - k; a.y = y + 20 * k; })).then(() => a.kill()); };

  // ── What the player does
  const start = (): void => { chase = true; raised = true; unpoint(); };
  const doHit = (): void => { if (halted) return; if (f.over) { if (kHit.on && isNext) go(); return; } if (!kHit.on) return; kHit.k = 0.86; start(); };
  const doFeed = (): void => { if (halted || f.over || f.on || !kFeed.on) return; kFeed.k = 0.86; const from: [number, number] = [X(f.x), Y(f.y) + 40]; if (!f.feed()) return; trayUp(); throwRice(from[0], from[1]); unpoint(); if (lesson && w.at === 1) tell(s.say(f.fat === 1 ? 'c2b' : f.fat === 2 ? 'c2c' : 'c2d'), 6); };
  const doEat = (): void => { if (halted || f.over || !kEat.on) return; kEat.k = 0.86; f.eat(); };
  const doRoll = (x: number, y: number): void => { if (halted || f.over) return; kRoll.k = 0.86; chase = false; f.roll(x, y); };
  const throwRice = (x0: number, y0: number): void => { const a = s.pic('rice-' + w.kind, x0, y0, 19, { w: 60 }); thrown = 0.32; void s.run(0.32, (k) => { const x1 = X(f.bx), y1 = beastA.y - 6; a.x = x0 + (x1 - x0) * k; a.y = y0 + (y1 - y0) * k + Math.sin(k * Math.PI) * 120; a.angle = k * 300; a.scaleX = a.scaleY = (60 / 72) * (1 - 0.25 * k); }, (t) => t).then(() => { a.kill(); hear(ctx, 'feed'); hear(ctx, 'grow', { volume: 0.5, rate: 1.1 - f.fat * 0.12 }); fat = f.fat; pop = 1; numbers(); keysUp(); }); };

  interface Finger { id: number; x: number; y: number; x0: number; y0: number; t: number; stick: boolean; rice: Actor | null; far: number }
  let hands: Finger[] = [], ix = 0, iy = 0;
  const read = (dt: number): void => {
    ix = iy = 0;
    for (const p of ctx.input.pointers) {
      let h = hands.find((q) => q.id === p.id);
      if (p.pressed && !h) {
        if (Math.abs(p.x + 308) < 46 && Math.abs(p.y - 604) < 42) continue;
        const k = [...keys].reverse().find((q) => q.on && Math.abs(p.x - q.x) < q.w / 2 + 6 && Math.abs(p.y - KY) < q.h / 2 + 8);
        if (k) { if (k === kHit) doHit(); else if (k === kFeed) doFeed(); else if (k === kEat) doEat(); else doRoll(hands.some((q) => q.stick) ? ix : 0, hands.some((q) => q.stick) ? iy : 0); continue; }
        h = { id: p.id, x: p.x, y: p.y, x0: p.x, y0: p.y, t: 0, stick: false, rice: null, far: 0 }; if (Math.abs(p.y + 338) < 46 && p.x < 270 && w.rice > 0 && !f.over) { h.rice = s.pic('rice-' + w.kind, p.x, p.y + 30, 45, { w: 84 }); hear(ctx, 'tap', { volume: 0.5 }); } hands.push(h);
      }
      if (!h) continue;
      if (h.rice) { if (p.down) { h.rice.x = p.x; h.rice.y = p.y + 30; } else { hands = hands.filter((q) => q !== h); h.rice.kill(); const x = p.x, y = p.y + 30; if (Math.hypot(x - X(f.bx), y - beastA.y) < f.r * METRE + 90) { if (!f.on && f.feed()) { trayUp(); throwRice(x, y); unpoint(); if (lesson && w.at === 1) tell(s.say(f.fat === 1 ? 'c2b' : 'c2c'), 6); } } else if (Math.hypot(x - X(f.x), y - Y(f.y)) < 110) f.eat(); } continue; }
      if (p.down) { h.t += dt; const dx = p.x - h.x, dy = p.y - h.y, l = Math.hypot(dx, dy); h.far = Math.max(h.far, l); if (h.far > 15) { h.stick = true; chase = false; } if (h.stick) { if (l > 74) { h.x += dx * (1 - 74 / l); h.y += dy * (1 - 74 / l); } ix = dx / 54; iy = -dy / 54; if (Math.hypot(ix, iy) < 0.2) ix = iy = 0; } }
      else { hands = hands.filter((q) => q !== h); const dx = p.x - h.x0, dy = p.y - h.y0; if (h.stick && h.t < 0.24 && Math.hypot(dx, dy) > 46 && f.on) doRoll(dx, -dy); else if (!h.stick && h.t < 0.4 && p.y > -290) { if (f.over || f.on) doHit(); else if (kHit.on) { if (raised) start(); else { raised = true; tell(s.say('sure'), 3); } } } }
    }
    hands = hands.filter((h) => { const ok = ctx.input.pointers.some((p) => p.id === h.id); if (!ok) h.rice?.kill(); return ok; });
    const st = ctx.input.stick('nav'); if (Math.hypot(st.x, st.y) > 0.2) { ix = st.x; iy = -st.y; if (!f.over) chase = false; }
    const pad = dev() === 'pad', q = (n: string): boolean => ctx.input.pressed(n as 'ok');
    if (pad ? q('alt') || (f.over && q('ok')) : q('hitk') || q('ok')) doHit(); if (pad ? q('ok') : q('rollk')) doRoll(ix, iy); if (pad ? q('more') : q('feedk')) doFeed(); if (pad ? q('back') : q('eatk')) doEat(); if (pad ? q('hitk') : q('back')) pause();
  };
  s.scope.keys = () => true;

  // ── What the rules report
  const bang = (x: number, y: number, k: number): void => { const a = own(s.pic('bang', x, y, 16)); a.angle = ctx.random.next() * 90; void s.run(0.24, (t) => { if (!a.alive) return; a.scaleX = a.scaleY = k * (0.4 + 0.8 * t); a.alpha = t > 0.6 ? (1 - t) * 2.5 : 1; }, out).then(() => a.kill()); };
  const dust = (x: number, y: number, n: number, sp = 120): void => { for (let i = 0; i < n; i++) { const a = own(s.pic('puff', x, y, 1.5)), q = (i / n) * Math.PI * 2 + 0.3, z = 0.5 + ctx.random.next() * 0.4; void s.run(0.55, (t) => { if (!a.alive) return; a.x = x + Math.cos(q) * sp * t; a.y = y + Math.sin(q) * sp * 0.6 * t + 14 * t; a.scaleX = a.scaleY = z * (0.5 + 0.7 * t); a.alpha = 0.85 * (1 - t); }, out).then(() => a.kill()); } };
  const news = (): void => {
    for (const n of f.news) {
      if (n.kind === 'start') { keysUp(); if (lesson && w.at === 0) unpoint(); noteT = Math.min(noteT, 0.1); }
      else if (n.kind === 'swing') hear(ctx, 'swing', { volume: 0.5 });
      else if (n.kind === 'hit') { hear(ctx, f.fat > 1 ? 'thud' : 'knock', { volume: 0.9, rate: 1.1 - f.fat * 0.1 }); squash = 1; numbers(); const [x, y] = [X(f.bx) - Math.cos(f.face) * f.r * 44, Y(f.by) + Math.sin(f.face) * f.r * 44 + 20]; bang(x, y, 0.75 + 0.12 * f.fat); }
      else if (n.kind === 'nope') hear(ctx, 'nope', { volume: 0.5 });
      else if (n.kind === 'tell') { hear(ctx, 'tell', { volume: 0.55, rate: 1.15 - f.fat * 0.13 }); if (lesson && w.at === 0 && !w.ate && !saved.met.includes(FIRST)) { saved.met.push(FIRST); tell(s.say('c1b'), 4); } }
      else if (n.kind === 'dash') hear(ctx, 'dash', { volume: 0.6 });
      else if (n.kind === 'land') { hear(ctx, 'land', { volume: 0.7 + 0.1 * f.fat, rate: 1.1 - f.fat * 0.12 }); squash = 1.2; dust(X(n.x!), Y(n.y!) - 20, 7, 90 + f.r * 60); }
      else if (n.kind === 'bump') { hear(ctx, 'bump', { volume: 0.7 }); dust(X(n.x!), Y(n.y!), 5); }
      else if (n.kind === 'hurt') { hear(ctx, 'hurt'); hurtT = 0.9; heartUp(); keysUp(); chase = false; bang(X(f.x), Y(f.y) + 30, 0.8); if (lesson && !saved.met.includes('eat') && w.hearts < w.most - 1) { saved.met.push('eat'); tell(s.say('c3'), 4); } }
      else if (n.kind === 'ate') { hear(ctx, 'feed'); heartUp(); trayUp(); keysUp(); s.fx.burst({ look: 'spark', count: 8, life: 0.7, speed: [40, 110], gravity: -60, size: [16, 6], color: ['#ff9a86', '#ffd772'], pickColor: true, alpha: [1, 0] }, X(f.x), Y(f.y) + 50); }
      else if (n.kind === 'roll') { hear(ctx, 'roll', { volume: 0.6 }); dust(X(f.x), Y(f.y) - 20, 3, 60); }
      else if (n.kind === 'lamp') { hear(ctx, 'lamp', { volume: 0.7 }); for (const [t, a] of lamps) if (t.lit) a.setImage(look(ctx, 'lamp-on')); }
      else if (n.kind === 'won') void won(n.n!);
      else if (n.kind === 'lost') void lost();
    }
    f.news.length = 0;
  };
  // Horns roll all over the place and are picked up by walking, or by themselves after a while.
  let loose: { a: Actor; t: number; go: boolean }[] = [];
  async function won(n: number): Promise<void> {
    w.horns += n; w.got = Math.max(w.got, n); const page = f.id + f.fat; if (!saved.dex.includes(page)) saved.dex.push(page); hear(ctx, 'won', { volume: 0.7 }); hear(ctx, 'laugh', { volume: 0.7, rate: 1.1 - f.fat * 0.13 }); trayUp(); keysUp(); plateA.visible = hitP.visible = hitT.visible = hornP.visible = hornN.visible = false;
    big(s.say(f.fat ? 'full' : 'thin'), Y(f.by) > 170 ? Y(f.by) - 190 : Y(f.by) + 250); if (lesson && w.at === 0) tell(s.say('c1c', goal()), 6); else if (f.fat === 3 && w.charms.includes('back')) tell(s.say('recycle'), 3);
    const x0 = X(f.bx), y0 = Y(f.by) + 60, list = loose; for (let i = 0; i < n; i++) { const a = s.pic('i-horn', x0, y0, 12, { w: 50 }), q = ctx.random.next() * Math.PI * 2, l = 90 + ctx.random.next() * 150, x1 = Math.max(-290, Math.min(290, x0 + Math.cos(q) * l)), y1 = Math.max(-180, Math.min(430, y0 - 60 + Math.sin(q) * l * 0.8)), z = (ctx.random.next() - 0.5) * 700, o = { a, t: 0, go: false }; void s.run(0.5 + ctx.random.next() * 0.25, (k) => { if (o.go) return; a.x = x0 + (x1 - x0) * k; a.y = y0 + (y1 - y0) * k + Math.abs(Math.sin(k * Math.PI * 1.5)) * 70 * (1 - k); a.angle = z * k; }, out).then(() => { o.t = 0.01; }); list.push(o); }
    await s.wait(0.95); wonT = 1; nextIs(true); keysUp(); if (lesson && w.at === 0) point(222, KY);
  }
  const pickUp = (dt: number): void => { let late = 0; for (const o of [...loose]) { if (!o.t || o.go) continue; o.t += dt; if (Math.hypot(o.a.x - X(f.x), o.a.y - Y(f.y)) < 84 || o.t > 1.5 + late * 0.045) grab(o); late++; } };
  const grab = (o: { a: Actor; go: boolean }): void => { o.go = true; const x = o.a.x, y = o.a.y; void s.run(0.34, (k) => { o.a.x = x + (hornPic.x - x) * k; o.a.y = y + (hornPic.y - y) * k; o.a.scaleX = o.a.scaleY = (50 / 72) * (1 - 0.3 * k); }, (t) => t * t).then(() => { o.a.kill(); loose = loose.filter((q) => q !== o); shown = Math.min(w.horns, shown + 1); count(true); hear(ctx, 'horn', { volume: 0.5, rate: 0.9 + Math.min(12, shown % 13) * 0.04 }); }); };
  async function lost(): Promise<void> {
    halted = true; chase = false; for (const h of hands) h.rice?.kill(); hands = []; ctx.platform.event('game_over', { level: road + 1, at: w.at + 1, horns: w.horns }); ctx.platform.event('level_end', { level: road + 1, won: false });
    childA.setImage(look(ctx, 'child-sit')); malletA.visible = false; hear(ctx, 'lose'); await s.wait(1.2); saved.run = null; saved.fails[road] = Math.min(4, (saved.fails[road] ?? 0) + 1); store(ctx, saved); fallen(s, w, saved, null);
  }

  // ── On to the next clearing
  function go(): void { void onward(); }
  async function onward(): Promise<void> {
    if (halted) return; halted = true; unpoint(); chase = false; for (const o of [...loose]) if (!o.go) { o.a.kill(); loose = loose.filter((q) => q !== o); } shown = w.horns; count(); noteT = Math.min(noteT, 0.1);
    const x0 = f.x, y0 = f.y; await s.run(0.55, (k) => { f.x = x0 + (W / 2 - x0) * k; f.y = y0 + (-0.4 - y0) * k; f.walking = true; f.face = -Math.PI / 2; });
    w.at++; road2();
    if (r.toll && w.at === r.toll.after) { const ok = await gateSheet(s, w, true, saved); if (!ok) { fail(); return; } shown = w.horns; hornPic.setImage(look(ctx, 'i-horn')); count(); }
    if (teaAfter(r, w.at)) { const got = rest(w); await teaSheet(s, w, got); w.teas++; shown = w.horns; count(); heartUp(); trayUp(); }
    if (w.at >= r.n) { const ok = await gateSheet(s, w, false, saved); if (!ok) fail(); return; }
    await curtain(build); arrive();
  }
  const fail = (): void => { ctx.platform.event('level_end', { level: road + 1, won: false }); ctx.platform.event('game_over', { level: road + 1, at: w.at, horns: w.horns }); saved.run = null; saved.fails[road] = Math.min(4, (saved.fails[road] ?? 0) + 1); store(ctx, saved); fallen(s, w, saved, Math.max(1, goal() - w.horns)); };
  /** A cloth of the same meadow is drawn over the old clearing and off the new one. */
  async function curtain(mid: () => void): Promise<void> { const a = s.pic('field-' + road, 0, 913, 18, { w: 720, h: 830 }); await s.run(0.3, (k) => { a.y = 913 - 800 * k; }); mid(); await s.wait(0.02); await s.run(0.32, (k) => { a.y = 113 - 830 * k; }); a.kill(); }
  function arrive(): void { f.y = 12.4; const y1 = 9.3; void s.run(0.45, (k) => { f.y = 12.4 + (y1 - 12.4) * k; f.walking = true; f.face = -Math.PI / 2; }, out).then(() => { halted = false; f.walking = false; }); }
  function pause(): void { if (s.layers > 1 || halted) return; for (const h of hands) h.rice?.kill(); hands = []; pauseSheet(s, saved); }

  // ── Every frame
  s.each((dt) => {
    dt = Math.min(dt, 0.1); if (s.layers > 1) return;
    if (noteT > 0 && (noteT -= dt) <= 0) { const l = note; note = []; void s.run(0.2, (k) => { for (const a of l) if (a.alive) a.alpha = 1 - k; }).then(() => l.forEach((a) => a.kill())); }
    if (!halted) {
      read(dt); if (halted || s.layers > 1) return;
      left += dt; while (left >= TICK) { left -= TICK; tick++; let jx = ix, jy = iy; if (chase && !f.over) { const dx = f.bx - f.x, dy = f.by - f.y, l = Math.hypot(dx, dy); if (l > 1.6 + f.r) { jx = dx / l; jy = dy / l; } else if (f.mood !== 'eat' && f.doing !== 'chew') { if (f.doing !== 'roll') { f.hit(); if (f.doing === 'swing') chase = false; } jx = jy = 0; } }
        if (f.over === 'won') { const l = Math.hypot(jx, jy); f.walking = l > 0.15; if (f.walking) { const k = (3.7 * Math.min(1, l)) / l / 60; f.x = Math.max(0.5, Math.min(W - 0.5, f.x + jx * k)); f.y = Math.max(0.2, Math.min(10.9, f.y + jy * k)); f.face = Math.atan2(jy, jx); const q = Math.hypot(f.x - f.bx, f.y - f.by), R = f.r + 0.35; if (q < R) { f.x = f.bx + ((f.x - f.bx) / q) * R; f.y = f.by + ((f.y - f.by) / q) * R; } if (f.y < 0.5 && Math.abs(f.x - W / 2) < 1.6 && wonT) go(); } f.t += TICK; f.busy = Math.max(0, f.busy - TICK); if (f.busy <= 0) f.doing = 'free'; }
        else f.step(TICK, jx, jy); news(); if (halted) break; }
      pickUp(dt); if (paintQ.length && tick % 4 === 0 && (f.mood === 'yawn' || wonT)) { const cur = `${f.id}-${Math.min(3, f.fat + (f.fat === fat ? 0 : 0))}`, i = Math.max(0, paintQ.findIndex((n) => n.startsWith(cur))); look(ctx, paintQ.splice(i, 1)[0]); }
    }
    draw(dt);
  });
  function draw(dt: number): void {
    thrown = Math.max(0, thrown - dt); pop = Math.max(0, pop - dt * 1.7); squash = Math.max(0, squash - dt * 4.5); hurtT = Math.max(0, hurtT - dt); plateK += (1 - plateK) * Math.min(1, dt * 8); const m = f.mood, t = f.t, now = s.now;
    // The beast
    const yawn = m === 'yawn' && (now % 3.4) > 2.5, pose = m === 'done' ? 'sit' : m === 'tell' || m === 'go' ? 'go' : m === 'eat' || yawn || m === 'sit' ? 'o' : 'a'; beastA.setImage(look(ctx, `${f.id}-${fat}-${pose}`));
    let sx = 1, sy = 1, lift = 0, tilt = 0; const dx = Math.cos(f.look), tl = f.tellTime();
    if (m === 'yawn' || m === 'eat') { const q = Math.sin(now * (m === 'eat' ? 16 : 2.4)) * (m === 'eat' ? 0.035 : 0.022); sx -= q; sy += q; } else if (m === 'walk') { step += dt * f.b.speed * 3.4; lift = Math.abs(Math.sin(step)) * (9 - fat); tilt = Math.sin(step) * (3 + fat); sx += Math.sin(step * 2) * 0.014 * (1 + fat); }
    else if (m === 'tell') { const q = Math.min(1, t / tl); sx += 0.18 * q; sy += 0.1 * q; tilt = -dx * 6 * q; } else if (m === 'go') { if (f.plan?.move === 'leap') { const q = Math.min(1, t / 0.36); lift = Math.sin(q * Math.PI) * 110; sy += 0.08; } else if (f.plan?.move === 'slam') { tilt = -dx * 14; sy -= 0.06; } else { tilt = -dx * 13; lift = Math.abs(Math.sin(now * 22)) * 8; } }
    else if (m === 'rest') { const q = Math.sin(now * 11) * 0.02; sx += q; sy -= q; } else if (m === 'done') { const q = Math.sin(now * 13) * 0.022; sx += q; sy -= q; lift = Math.abs(Math.sin(now * 13)) * 2; }
    if (pop > 0) { const q = Math.sin(pop * Math.PI * 3) * pop * 0.16; sx += q; sy -= q * 0.7; } if (squash > 0) { sx += 0.12 * squash; sy -= 0.12 * squash; }
    const foot = Y(f.by) - f.r * METRE * 0.42; sx *= BIG; sy *= BIG; beastA.x = X(f.bx); beastA.scaleX = sx; beastA.scaleY = sy; beastA.angle = tilt; beastA.y = foot + GROUND * sy + lift; beastA.layer = deep(f.by); shadeB.x = beastA.x; shadeB.y = foot - 1; const z = (f.r * METRE * 3) / 110 * (1 - lift / 380); shadeB.scaleX = z; shadeB.scaleY = z * 0.9;
    // Where it comes down
    const p = f.plan; spot.visible = lane.visible = false; if (p && (m === 'tell' || (m === 'go' && p.move !== 'lane'))) { const q = m === 'go' ? 1 : Math.min(1, t / tl), al = p.locked ? 1 : 0.55 + 0.2 * q; if (p.move === 'lane') { lane.visible = true; const l = (p.len + p.r) * METRE; lane.scaleX = l / 256; lane.scaleY = (p.r * 2 * METRE) / 128; lane.x = X(f.bx + p.dx * (p.len + p.r) * 0.5); lane.y = Y(f.by + p.dy * (p.len + p.r) * 0.5); lane.angle = -Math.atan2(p.dy, p.dx) * DEG; lane.alpha = al; } else { spot.visible = true; spot.x = X(p.x); spot.y = Y(p.y); spot.scaleX = spot.scaleY = ((p.r * 2 * METRE) / 256) * (0.72 + 0.28 * q); spot.alpha = al; } }
    // The child
    const roll = f.doing === 'roll', chew = f.doing === 'chew', cx = X(f.x), cy = Y(f.y); if (Math.abs(Math.cos(f.face)) > 0.25) twist = Math.cos(f.face) > 0 ? 1 : -1; if (f.walking) { treadT -= dt; flip = Math.floor(now * 7.5) % 2 ? 1 : 0; if (treadT <= 0) { treadT = 0.29; hear(ctx, 'step', { volume: 0.25 }); } }
    const img = roll ? 'ball' : chew ? 'child-eat' : f.over === 'lost' ? 'child-sit' : f.over === 'won' && !f.walking ? 'child-glad' : f.doing === 'swing' && !f.struck ? 'child-up' : f.walking && flip ? 'child-b' : 'child-a'; childA.setImage(look(ctx, img)); childA.x = cx; childA.y = cy + (roll ? 16 : 37) + (f.walking ? Math.abs(Math.sin(now * 23.5)) * 4 : f.over === 'won' && !f.walking ? Math.abs(Math.sin(now * 7)) * 10 : 0); childA.angle = roll ? -f.busy * 800 * (f.dx < 0 ? -1 : 1) : 0; childA.scaleX = SELF; childA.scaleY = SELF * (chew ? 1 + Math.sin(now * 22) * 0.03 : 1); childA.layer = deep(f.y) + 0.6; childA.alpha = hurtT > 0 ? 0.62 : 1; shadeC.x = cx; shadeC.y = cy - 17;
    malletA.visible = !roll && !chew && f.over !== 'lost'; const a0 = Math.atan2(-Math.sin(f.face), Math.cos(f.face)) * DEG - 90;
    if (f.doing === 'swing') { const e = 0.7 - f.busy, q = Math.min(1, e / 0.27), k = q * q * q, a = a0 + twist * (128 * (1 - k)) - (e > 0.27 ? twist * 8 : 0), rad = ((a + 90) * Math.PI) / 180; malletA.angle = a; malletA.x = cx + Math.cos(rad) * 60; malletA.y = cy + 40 + Math.sin(rad) * 60; malletA.layer = deep(f.y) + (Math.sin(rad) > 0.3 ? 0.7 : 0.8); }
    else { const up = raised && !f.over; malletA.angle = twist * (up ? 14 : 48); malletA.x = cx - twist * (up ? 29 : 38); malletA.y = cy + (up ? 94 : 55); malletA.layer = deep(f.y) + 0.55; }
    // Numbers over its head
    if (plateA.visible) { const y = Math.min(436, beastA.y + (f.on ? 48 : 70) + f.r * 72 + 46), wideP = !f.on; plateA.visible = true; plateA.x = Math.max(-220, Math.min(220, beastA.x)); plateA.y = y; plateA.scaleX = plateK * (wideP ? 1 : 0.56); plateA.scaleY = plateK; hornP.visible = hornN.visible = wideP; hitP.x = plateA.x - (wideP ? 92 : 34); hitT.x = plateA.x - (wideP ? 42 : -20); hornP.x = plateA.x + 30; hornN.x = plateA.x + 84; for (const a of [hitP, hitT, hornP, hornN]) a.y = y + 1; hitT.scaleX = hitT.scaleY = plateK; hornN.scaleX = hornN.scaleY = plateK; }
    // Stars when it has run into a tree
    if (m === 'sit') { if (!stars.length) stars = [0, 1, 2].map(() => own(s.pic('star', 0, 0, 16))); stars.forEach((a, i) => { const q = now * 4 + i * 2.1; a.x = beastA.x + Math.cos(q) * 46; a.y = beastA.y + f.r * 66 + Math.sin(q) * 13; }); } else if (stars.length) { stars.forEach((a) => a.kill()); stars = []; }
    // Buttons, counters, the pointing hand
    if (!halted) keysUp(); for (const k of keys) { k.k += (1 - k.k) * Math.min(1, dt * 9); k.face.scaleX = k.face.scaleY = k.k; } hornT.scaleX = hornT.scaleY = hornT.scaleX + (1 - hornT.scaleX) * Math.min(1, dt * 7); hornG.scaleX = hornG.scaleY = hornT.scaleX; if (hand?.visible) { hand.x = handAt[0] + 62; hand.y = handAt[1] + 4 + Math.sin(now * 5) * 11; }
  }
  build(); arrive();
}
