// One day in a village: run a lap, time stands still, put something on the road, run again.
import type { Actor } from '../../../engine/api/core';
import { C } from './art';
import { fold, inOut, look, out, wide, type Btn, type Stage } from './kit';
import { Nico, Ring } from './ring';
import { AIR, CELLS, cellTime, Day, dice, gearOf, gold, marks, needs, offer, SILVER, THINGS, VILLAGES, type Thing } from './rules';
import { helpSheet } from './sheets';
import { hear, music, note } from './sounds';
import { halt, halted, load, store, today, type Halt } from './state';
import { THINGNAMES, VILLAGENAMES } from './words';

/** The picture that stands for a thing on a card. */
export const ICON: Record<Thing, string> = { wall: 'p-wall', line: 'p-cloth-1', crate: 'crate', tea: 'tea', puddle: 'p-puddle', flower: 'flower', school: 'school', dog: 'dog-0', mill: 'mill-slide', bakery: 'bakery', spring: 'spring', geese: 'p-goose', clock: 'clock', barn: 'barn' };
const RUNIN = -1.5;

export function day(s: Stage, data: unknown): void {
  const { ctx } = s, q = (data ?? {}) as { v?: number; go?: boolean }, saved = load(ctx), old = q.go ? halted(ctx) : null, v = old?.v ?? q.v ?? 0, endless = v < 0;
  const vil = endless ? { laps: 1e9, goal: 0, has: [] as [Thing, number][] } : VILLAGES[v], gear = gearOf(saved.wares), d = new Day(vil.laps, gear, vil.has), many = endless ? 3 : gear.many, number = endless ? 12 : v + 1;
  const seed = old?.seed ?? (endless ? today() : Math.floor(Math.random() * 1e9)); let rolls = 0, held: Thing[] | null = old?.offers ?? null, before: Thing[] = []; const die = dice(seed), roll = (): number => { rolls++; return die(); };
  if (old) { while (rolls < old.rolls) roll(); Object.assign(d, { lap: old.lap, cells: [...old.cells], stride: old.stride, buttons: old.buttons, milk: old.milk, extra: old.extra, best: old.best, topLap: old.topLap, got: [...old.got], shoes: [...old.shoes] }); }
  else { saved.days++; ctx.platform.event('level_start', { village: number, endless }); }
  saved.at = Math.max(0, v); store(ctx, saved); music(ctx, 'day', 0.42);
  const had = new Set(vil.has.map(([, n]) => n - 1));

  // ── The picture
  const skyOf = (): string => 'sky-' + (endless ? [1, 2, 3, 0, 4][Math.floor(d.lap / 5) % 5] : [1, 2, 1, 3][v % 4]); let skyName = skyOf(), sky = s.pic(skyName, 0, 0, -30);
  const dawn = s.keep(ctx.world.spawn({ x: 0, y: 0, layer: -25, shape: { kind: 'rect', width: 2600, height: 1600, color: '#3b3f86' } })), sun = s.pic('sun', 400, 0, -24), cloud = s.pic('cloud', -300, 292, -23), ring = new Ring(s, d.cells, d.pos, d.lap), nico = new Nico(s), mutt = s.pic('dog-0', 0, 0, 20); mutt.visible = false;
  const light = (): void => { const t = endless ? 0.5 + 0.5 * Math.sin((d.lap % 5) / 1.6) : Math.min(1, (d.lap + 0.2) / vil.laps); dawn.alpha = endless ? 0 : 0.34 * (1 - t); sun.y = 20 + 190 * t; };
  light();
  s.each((dt) => { cloud.x += dt * 7; if (cloud.x > 960) cloud.x = -960; });

  // ── What is counted
  const hearts: Actor[] = [], plate = (x: number, w: number): void => { s.face('tag', x, 322, w, 58, 42); };
  plate(-508 + (gear.buttons - 3) * 24, gear.buttons * 48 + 24); for (let i = 0; i < gear.buttons; i++) hearts.push(s.pic('button', -556 + i * 48, 322, 43, { w: 46 }));
  plate(-168, 200); const lapText = s.text('', -168, 323, 29, { layer: 44, color: C.cream }), goalW = endless ? 210 : 330; plate(120, goalW); s.pic('bottle', 120 - goalW / 2 + 28, 323, 44, { w: 26 });
  const milkText = s.text('', 132, 323, 30, { layer: 45, color: C.cream }), bar = endless ? null : s.keep(ctx.world.spawn({ x: 0, y: 297, layer: 44, shape: { kind: 'rect', width: goalW - 36, height: 6, color: C.sun, radius: 3 } }));
  plate(374, 130); s.pic('bead', 336, 323, 44, { w: 34 }); const beadText = s.text('', 388, 323, 30, { layer: 44, color: C.sun });
  const count = (): void => {
    hearts.forEach((a, i) => { const on = i < d.buttons; a.alpha = on ? 1 : 0.22; }); lapText.setText(endless ? s.say('lapE', d.lap + 1) : s.say('lap', Math.min(d.lap + 1, vil.laps), vil.laps)); milkText.setText(endless ? `${fix(d.milk)}` : `${fix(d.milk)} / ${vil.goal}`); beadText.setText(String(d.stride));
    if (bar) { const k = Math.min(1, d.milk / vil.goal); bar.scaleX = Math.max(0.01, k); bar.x = 120 - ((goalW - 36) * (1 - k)) / 2; bar.y = 299; }
  };

  // ── One line of help at a time
  let line: Actor[] = [], lineT = 0, lineNow = '';
  const tell = (t: string, long = 0): void => { if (t === lineNow) { lineT = long; return; } lineNow = t; for (const a of line) if (a.alive) a.kill(); line = []; lineT = long; if (!t) return; const w = Math.min(1000, Math.ceil((wide(t) * 30 + 80) / 40) * 40); line = [s.face('say', 0, 258, w, 58, 50), s.text(t, 0, 259, 30, { layer: 51, fit: w - 40 })]; };
  const float = (t: string, x: number, y: number, c: string, size = 34): void => { const a = s.sign(t, x, y, size, { color: c, outline: { color: C.ink, width: 6 }, layer: 48 }); void s.run(0.9, (k) => { a.y = y + 60 * k; a.alpha = k > 0.6 ? (1 - k) / 0.4 : 1; }, out).then(() => a.alive && a.kill()); };
  const know = (k: string): void => { if (!saved.met.includes(k)) { saved.met.push(k); store(ctx, saved); } };

  // ── The two halves of the screen
  const pads = (['slide', 'jump'] as const).map((k, i) => { const x = (i ? 1 : -1) * (540 + s.side), f = s.face(k, x, -296, 170, 96, 42), p = s.pic('i-' + k, x, -293, 43, { w: 76 }); return { all: [f, p], lit: 0, x }; });
  s.each((dt) => { for (const p of pads) { p.lit = Math.max(0, p.lit - dt); const k = p.lit > 0 ? 0.92 : 1; for (const a of p.all) a.scaleX = a.scaleY = k; } });
  const showPads = (on: boolean): void => { for (const p of pads) for (const a of p.all) a.visible = on; };

  let phase: 'look' | 'run' | 'pick' | 'end' = 'look', passed = d.milk >= vil.goal && !endless, fly: [number, number] | null = null;
  const press = (k: 'jump' | 'slide'): void => { if (phase === 'look') { looked = 9; return; } if (phase !== 'run') return; pads[k === 'jump' ? 1 : 0].lit = 0.12; d.act(k); };
  const rest = (): void => { if (phase === 'end' || s.layers > 1) return; pause(); };
  s.button({ x: 588, y: 318, w: 78, h: 72, icon: 'i-pause', kind: 'round', id: 'pause', go: rest });
  s.scope.back = () => { if (ctx.input.device === 'pad' && phase === 'run') press('slide'); else if (phase === 'pick' && drop) drop(); else rest(); };

  // ── Running
  const heard = (): void => {
    for (const n of d.news) {
      const at = n.cell >= 0 ? ring.at(n.cell, 0.9) : { x: nico.x, y: nico.y, s: 1 };
      if (n.what === 'jump') hear(ctx, 'jump'); if (n.what === 'hop') hear(ctx, 'jump', { rate: 1.3 }); if (n.what === 'slide') hear(ctx, 'slide');
      if (n.what === 'clean') { const how = needs(d.cells[n.cell]!, d.lap); know(how); s.fx.burst({ look: 'dot', speed: [60, 200], size: [16, 0], gravity: 260, count: 6, color: C.sun }, nico.x, nico.y - 40); float('+' + n.n, nico.x + 10, nico.y + 90, C.sun); hear(ctx, 'bead', { rate: 0.9 + Math.min(12, d.stride) * 0.04, volume: 0.6 }); if (!saved.met.includes('beads') && saved.met.includes('milk')) { know('beads'); tell(s.say('tStride'), 4.5); } }
      if (n.what === 'milk') { note(ctx, d.stride); const b = s.pic('bottle', nico.x, nico.y, 47, { w: 26 }), x0 = nico.x, y0 = nico.y; void s.run(0.3, (k) => { b.x = x0 + (at.x - x0) * k; b.y = y0 + (at.y + 40 - y0) * k + Math.sin(k * Math.PI) * 40; }).then(() => { b.kill(); s.fx.burst({ look: 'star', speed: [60, 200], size: [16, 0], gravity: 260, count: 5, color: '#ffffff' }, at.x, at.y + 50); }); float('+' + fix(n.n), at.x, at.y + 110, '#ffffff', Math.min(56, 32 + n.n)); if (!saved.met.includes('milk')) { know('milk'); tell(s.say('tMilk'), 4); } if (!endless && !passed && d.milk >= vil.goal) { passed = true; hear(ctx, 'enough'); tell(s.say('enough'), 3); s.fx.burst('confetti', 0, 200); } }
      if (n.what === 'trip') { hear(ctx, 'trip'); s.fx.burst('dust', nico.x, nico.y - 40); tell(s.say(had.has(n.cell) ? 'tripV' : 'trip'), 1.8); } if (n.what === 'tea') { hear(ctx, 'sew'); float(s.say('stride') + ' ×2/3', at.x, at.y + 120, C.cream, 30); }
      if (n.what === 'spring') { hear(ctx, 'spring'); fly = [d.pos, n.cell + 2.95]; } if (n.what === 'dog') hear(ctx, 'dog'); if (n.what === 'chime') { hear(ctx, 'chime'); float('+0.5', 0, 60, C.sun, 44); }
      if (n.what === 'shut') hear(ctx, 'shut');
    }
    d.news.length = 0; count();
  };
  const hint = (): void => {
    for (let c = Math.max(0, Math.floor(d.pos)); c < Math.min(CELLS, d.pos + 2.6); c++) { const k = d.cells[c]; if (!k || THINGS[k].how === 'pass' || c + 0.5 < d.pos) continue; const how = needs(k, d.lap); if (saved.met.includes(how)) return; const p = { touch: 't', keys: 'k', pad: 'p' }[ctx.input.device]; tell(s.say(p + (how === 'slide' ? 'Slide' : how === 'far' ? 'Far' : 'Jump')), 0.6); if (Math.floor(s.now * 5) % 2) pads[how === 'slide' ? 0 : 1].lit = 0.1; return; }
  };
  let looked = 0, carry = 0;
  s.scope.keys = (dx, dy, ok) => { if (phase === 'pick') return pickKeys(dx, dy, ok); if (phase === 'end') return false; if (ok) press('jump'); return true; };
  s.each((dt) => {
    if (s.layers > 1) return; const pin = ctx.input;
    if (phase === 'run' || phase === 'look') { for (const f of pin.pointers) if (f.pressed && !(f.x > 520 && f.y > 260)) press(f.x > 0 ? 'jump' : 'slide'); if (pin.pressed('jump')) press('jump'); if (pin.pressed('slide') || (pin.device === 'pad' && pin.pressed('alt'))) press('slide'); if (pin.device === 'pad' && pin.pressed('more')) rest(); }
    if (lineT > 0) { lineT -= dt; if (lineT <= 0) tell(''); }
    if (phase === 'look') { looked += dt; const k = Math.min(1, looked / 2.6), t = k * k * (3 - 2 * k); ring.pos = RUNIN - CELLS * (1 - t); d.pos = RUNIN; ring.lap = d.lap; ring.turn(); nico.show(k < 1 ? 'stand' : 'run', 0, 0, d.stride, dt); if (k >= 1) { phase = 'run'; tell(''); } return; }
    if (phase === 'run') {
      const was = d.pos, lap = d.lap; carry = Math.min(0.1, carry + dt); while (carry >= 1 / 120 && d.lap === lap && !d.done) { carry -= 1 / 120; d.step(1 / 120); } hint();
      if (fly && d.pos > fly[1]) { fly = null; hear(ctx, 'land'); }
      const t = d.time - d.jumped, up = fly ? Math.max(0, 4 * 120 * ((d.pos - fly[0]) / (fly[1] - fly[0])) * (1 - (d.pos - fly[0]) / (fly[1] - fly[0]))) : d.airborne ? 4 * (d.airs > AIR ? 98 : 78) * (t / d.airs) * (1 - t / d.airs) : 0;
      ring.pos = d.lap === lap ? d.pos : CELLS; ring.lap = lap; ring.cells = d.cells; ring.turn(); nico.show(d.stopped > 0 ? 'trip' : up > 0 ? 'jump' : d.low ? 'slide' : 'run', up, Math.max(0, d.pos - was), d.stride, dt);
      mutt.visible = d.chased > 0; if (mutt.visible) { const p = ring.at(d.pos - 0.5 - 0.95 - Math.max(0, 0.6 - d.chased) * 2, 1.09); mutt.x = p.x; mutt.y = p.y + 33 * p.s; mutt.scaleX = mutt.scaleY = p.s * 0.95; mutt.layer = Ring.layer(p.y); mutt.setImage(look(ctx, 'dog-' + (Math.floor(s.now * 9) % 2))); }
      if (d.news.length) heard();
      if (d.done) { phase = 'end'; void finish(); } else if (d.lap !== lap) { phase = 'pick'; void choose(); }
    }
    if (phase === 'end') nico.show(d.buttons > 0 ? 'cheer' : 'trip', d.buttons > 0 ? Math.abs(Math.sin(s.now * 5)) * 16 : 0, 0, d.stride, dt);
    if (phase === 'pick') nico.show('stand', 0, 0, d.stride, dt);
  });

  // ── Choosing
  let drop: (() => void) | null = null, pickKeys: (dx: number, dy: number, ok: boolean) => boolean = () => true;
  const keep = (): void => { const h: Halt = { v, seed, lap: d.lap, cells: [...d.cells], stride: d.stride, buttons: d.buttons, milk: d.milk, extra: d.extra, best: d.best, topLap: d.topLap, got: [...d.got], shoes: [...d.shoes], offers: held, rolls }; halt(ctx, h); };
  async function choose(): Promise<void> {
    hear(ctx, 'rest'); mutt.visible = false; ring.lap = d.lap; light(); if (skyOf() !== skyName) { skyName = skyOf(); const n = s.pic(skyName, 0, 0, -29); n.alpha = 0; const o = sky; void s.run(1.2, (k) => { n.alpha = k; }).then(() => { o.kill(); n.layer = -30; }); sky = n; }
    if (!held) held = offer(number, many, roll, before); before = held; keep(); const list = held; showPads(false); tell(s.say('pick')); void ctx.audio.music('day', { volume: 0.2, fade: 0.6 });
    const from = 0; d.pos = 0; await s.run(0.45, (k) => { ring.middle = 1 - k; ring.pos = from + RUNIN * k; ring.turn(); }, inOut); d.pos = RUNIN; while (s.layers > 1) await s.wait(0.05);
    const things: Actor[] = [], pegs: { a: Actor; c: number }[] = [], full = !d.cells.includes(null), base = [...d.cells]; let live = true, sel = -1, cell = -1, mode: 'card' | 'cell' = 'card', go: Btn | null = null, other: Btn | null = null;
    const step = list.length > 4 ? 160 : 196, cx = (i: number): number => (i - (list.length - 1) / 2) * step, cy = -8;
    const per = [s.pic('per', -200, 142, 44, { w: 84 }), s.text(s.say('a' + (list.includes('geese') ? 2 : [0, 3, 1, 5, 4][d.lap % 5])), 30, 146, 27, { layer: 44, color: C.ink, fit: 380 })]; things.push(s.face('soft', 0, 142, 520, 76, 43), ...per);
    const cards = list.map((k, i) => { const c = THINGS[k].how, col = k === 'mill' ? C.slide : c === 'jump' || c === 'far' ? C.jump : c === 'slide' ? C.slide : ['tea', 'flower', 'spring', 'clock'].includes(k) ? C.leaf : C.roof, x = cx(i); const all = [s.face('card', x, cy, step - 14, 210, 44), s.keep(ctx.world.spawn({ x, y: cy + 94, layer: 45, shape: { kind: 'rect', width: step - 34, height: 8, color: col, radius: 4 } })), s.pic(ICON[k], x, cy + 44, 46, artFit(k, step - 40, 82)), s.text(THINGNAMES[k][0][s.lang], x, cy - 16, 27, { layer: 46, fit: step - 24 }), s.text(fold(THINGNAMES[k][1][s.lang], 25, step - 20), x, cy - 66, 25, { layer: 46, color: '#7d5530' })]; things.push(...all); return { all, x, at: all.map((a) => [a.x, a.y, a.scaleX, a.scaleY] as const) }; });
    const glow = s.face('on', 0, cy, step - 4, 220, 43.5); glow.visible = false; things.push(glow);
    const shape = (): void => cards.forEach((c, i) => c.all.forEach((a, j) => { const k = sel >= 0 && i !== sel ? 0.86 : 1; a.x = c.x + (c.at[j][0] - c.x) * k; a.y = cy + (c.at[j][1] - cy) * k; a.scaleX = c.at[j][2] * k; a.scaleY = c.at[j][3] * k; a.alpha = sel >= 0 && i !== sel ? 0.6 : 1; }));
    for (let c = 0; c < CELLS; c++) { if (!d.free(c)) continue; const p = ring.at(c), a = s.pic('peg', p.x, p.y, 6.5, { scale: p.s }); a.alpha = 0; pegs.push({ a, c }); } for (let c = 0; c < CELLS; c++) if (d.shoes[c]) { const p = ring.at(c, 1.2); things.push(s.pic('shoe', p.x, p.y + 10, 34, { w: 50 })); }
    s.each(() => { if (!live) return; for (const { a, c } of pegs) if (a.alive) { a.alpha = sel < 0 ? 0.25 : c === cell ? 0 : 0.7 + 0.3 * Math.sin(s.now * 4 - c * 0.5); } if (cell >= 0) for (const a of ring.of(cell)) a.alpha = 0.72 + 0.28 * Math.sin(s.now * 6); });
    const near = (c: number): number => { let best = 9; for (let i = 1; i <= 3; i++) for (const w of [-1, 1]) { const o = base[(c + w * i + CELLS) % CELLS]; if (o && THINGS[o].how !== 'pass') best = Math.min(best, i); } return best; };
    const about = (): void => { const k = list[sel]; if (cell < 0) { tell(THINGNAMES[k][2][s.lang]); return; } if (full) { tell(s.say('swap')); return; } if (d.shoes[cell]) { tell(s.say('tripped')); return; } if (THINGS[k].how === 'pass') { tell(THINGNAMES[k][2][s.lang]); return; } const n = near(cell); if (n > 3) { tell(s.say('calm')); return; } const t = Math.max(0.1, n * cellTime(d.lap) - AIR); tell(s.say(n === 1 ? 'tight' : 'gap', t.toFixed(1))); };
    const choice = (i: number): void => { sel = i; glow.visible = true; glow.x = cards[i].x; shape(); hear(ctx, 'lift'); if (cell >= 0) put(cell); about(); if (!saved.met.includes('spot') && cell < 0) tell(s.say(ctx.input.device === 'touch' ? 'spot' : 'spotK')); };
    const put = (c: number): void => { ring.solid(); if (cell >= 0) d.cells[cell] = base[cell]; cell = c; d.cells[c] = list[sel]; ring.cells = d.cells; ring.turn(); hear(ctx, 'put'); about(); if (!saved.met.includes('spot')) { know('spot'); tell(s.say('stays'), 0); } if (!go) { go = s.button({ x: 470, y: -290, w: 300, h: 100, label: s.say('run'), id: 'go', size: 40, layer: 52, go: done }); other = s.button({ x: -500, y: -296, w: 230, h: 84, label: s.say('back'), kind: 'quiet', id: 'other', size: 32, layer: 52, go: () => undo() }); } };
    const undo = (): void => { if (cell >= 0) d.cells[cell] = base[cell]; cell = -1; sel = -1; mode = 'card'; glow.visible = false; shape(); ring.cells = d.cells; ring.turn(); go?.remove(); other?.remove(); go = other = null; tell(s.say('pick')); hear(ctx, 'tap'); }; drop = () => (sel >= 0 ? undo() : rest());
    let over: (() => void) | null = null; const gone = new Promise<void>((r) => { over = r; });
    const done = (): void => { if (cell < 0) return; live = false; ring.solid(); over!(); };
    // Finger and mouse: a card is tapped, or dragged onto the road.
    let hand = -1, moved = 0, sx = 0, sy = 0; const cardAt = (x: number, y: number): number => cards.findIndex((c) => Math.abs(x - c.x) < step / 2 && Math.abs(y - cy) < 110), cellAt = (x: number, y: number): number => { let best = -1, far = 78; for (const { c } of pegs) { const p = ring.at(c), l = Math.hypot(x - p.x, (y - p.y - 14) * 1.15); if (l < far) { far = l; best = c; } } return best; };
    const free = (kind: 'down' | 'move' | 'up', x: number, y: number): void => {
      if (phase !== 'pick') return;
      if (kind === 'down') { hand = cardAt(x, y); moved = 0; sx = x; sy = y; if (hand < 0) { const c = cellAt(x, y); if (c >= 0) { if (sel < 0) { hear(ctx, 'nope'); tell(s.say('pick')); } else put(c); } } return; }
      if (hand < 0 || !ctx.input.pointer.down && kind === 'move') return; moved = Math.max(moved, Math.hypot(x - sx, y - sy));
      if (kind === 'move' && moved > 14) { if (sel !== hand) choice(hand); const p = cards[hand]; p.all.forEach((a, j) => { a.x = p.at[j][0] + (x - sx); a.y = p.at[j][1] + (y - sy); a.layer = 53 + j * 0.1; a.alpha = 0.85; }); const c = cellAt(x, y); if (c >= 0 && c !== cell) put(c); return; }
      if (kind === 'up') { const h = hand; hand = -1; cards[h].all.forEach((a, j) => { a.layer = j ? (j === 1 ? 45 : 46) : 44; }); if (moved <= 14) choice(h); else { shape(); about(); } }
    }; s.scope.free = free;
    pickKeys = (dx, _dy, ok) => {
      if (!go && dx === 0 && !ok) return true; if (mode === 'card') { if (dx || sel < 0) { sel = sel < 0 ? 0 : (sel + (dx || 0) + list.length) % list.length; choice(sel); return true; } if (ok) { mode = 'cell'; put(cell >= 0 ? cell : pegs[Math.floor(pegs.length / 3)].c); } return true; }
      if (dx) { const i = pegs.findIndex((p) => p.c === cell); put(pegs[(i + dx + pegs.length) % pegs.length].c); } else if (ok) done(); return true;
    };
    await gone;
    hear(ctx, 'set'); const at = cell, k = list[sel]; s.fx.burst('dust', ring.at(at).x, ring.at(at).y); d.cells = base; d.place(k, at); ring.cells = d.cells; held = null; drop = null; pickKeys = () => true; s.scope.free = undefined; for (const a of things) a.kill(); for (const p of pegs) p.a.kill(); cards.length = 0; const g = go as Btn | null, o = other as Btn | null; g?.remove(); o?.remove(); tell(''); s.scope.at = null;
    showPads(true); void ctx.audio.music('day', { volume: 0.42, fade: 0.6 }); keep(); phase = 'run'; carry = 0; d.wish = null; if (d.skip > 0) fly = [RUNIN, d.skip - 0.05]; if (!endless && d.lap === vil.laps - 1) tell(s.say('lastLap'), 2); else if (d.lap === 2 && !saved.met.includes('n1')) { know('n1'); tell(s.say('n3'), 2.5); } else if (k === 'mill' && !saved.met.includes('n2')) { know('n2'); tell(s.say('n2'), 3); }
    void s.run(0.4, (q2) => { ring.middle = q2; }, out);
  }

  // ── The end of the day
  async function finish(): Promise<void> {
    halt(ctx, null); showPads(false); tell(''); const won = !endless && d.milk >= vil.goal, first = won && !(saved.cap[v] > 0); hear(ctx, won || (endless && d.lap > saved.endLap) ? 'won' : 'lost'); void ctx.audio.music('day', { volume: 0.2, fade: 0.6 });
    const cap = endless || !won ? 0 : d.milk >= vil.goal * gold(v) ? 3 : d.milk >= vil.goal * SILVER ? 2 : 1, pay = endless ? Math.floor(Math.min(d.milk, 700) / 7) : marks(d.milk, vil.goal, first), record = endless ? d.lap > saved.endLap || (d.lap === saved.endLap && d.milk > saved.endMilk) : won && d.milk > (saved.best[v] ?? 0);
    saved.stamps += pay; if (endless && record) { saved.endLap = d.lap; saved.endMilk = d.milk; } if (!endless && record) { saved.best[v] = d.milk; saved.roads[v] = [...d.cells]; } if (!endless) saved.cap[v] = Math.max(saved.cap[v] ?? 0, cap); store(ctx, saved); ctx.platform.event(endless ? 'game_over' : 'level_end', { village: number, won, laps: d.lap, milk: d.milk });
    await s.wait(d.buttons > 0 ? 0.5 : 0.9); const p0 = ring.pos; await s.run(0.6, (k) => { ring.middle = 1 - k; ring.pos = p0 + (Math.ceil(p0 / CELLS) * CELLS - p0 + RUNIN) * k; ring.turn(); }, inOut); ring.pos = RUNIN; ring.turn();
    let n = 0; for (let c = 0; c < CELLS; c++) if (d.got[c]) { const p = ring.at(c, 1.02); s.face('tag', p.x, p.y, 84, 44, 40); s.text(fix(d.got[c]), p.x, p.y + 1, 27, { layer: 41, color: C.sun }); note(ctx, n++); await s.wait(0.13); }
    s.face('soft', 0, 6, 640, 318, 43); s.sign(endless ? s.say('endOver', d.lap) : s.say(won ? 'enough' : 'short'), 0, 126, 46, { layer: 45, fit: 580, color: won || endless ? C.moss : C.roof });
    s.text(endless ? s.say('got2', fix(d.milk)) : s.say('got', fix(d.milk), vil.goal), 0, 74, 34, { layer: 45, fit: 560 }); if (!endless) (['cap-done', 'cap-silver', 'cap-gold'] as const).forEach((c, i) => { const a = s.pic(cap > i ? c : 'cap', -200 + i * 72, 6, 45, { w: 66 }); if (cap > i) void s.run(0.35, (k) => { a.scaleX = a.scaleY = (66 / 60) * (1.8 - 0.8 * k); a.alpha = k; }, out); });
    s.text(s.say('marks', pay), endless ? 0 : 160, 22, 30, { layer: 45, color: '#9a5a10', fit: 290 }); const want = endless ? s.say('endBest', saved.endLap, fix(saved.endMilk)) : !won ? s.say('bestLap', fix(d.topLap)) : cap < 2 ? s.say('toSilver', Math.ceil(vil.goal * SILVER)) : cap < 3 ? s.say('toGold', Math.ceil(vil.goal * gold(v))) : s.say('bestLap', fix(d.topLap)); s.text(want, endless ? 0 : 160, -14, 27, { layer: 45, color: '#7d5530', fit: 290 });
    const last = !endless && v === 11 && won && !saved.ended, on = won && v < 11; if (last) { s.button({ x: 0, y: -90, w: 420, h: 96, label: s.say('goOn'), id: 'next', size: 42, layer: 46, go: () => ctx.goto('ending') }); s.focus('next'); return; }
    s.button({ x: on ? -196 : 150, y: -92, w: on ? 210 : 270, h: 92, label: s.say('again'), kind: on ? 'quiet' : 'main', id: 'again', size: on ? 30 : 38, layer: 46, go: () => ctx.goto('day', { v }) }); if (on) s.button({ x: 90, y: -92, w: 330, h: 100, label: s.say('next'), id: 'next', size: 38, layer: 46, go: () => ctx.goto('map', { at: v + 1, open: true }) }); s.button({ x: on ? 0 : -150, y: on ? -196 : -92, w: 270, h: on ? 72 : 92, label: s.say('toMap'), kind: 'quiet', id: 'map', size: 30, layer: 46, go: () => ctx.goto('map', { at: Math.max(0, v) }) }); s.focus(on ? 'next' : 'again');
  }

  function pause(): void {
    const o = s.open({ w: 560, h: 520, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true); s.sign(s.say('pause'), 0, 196, 48, { layer: 44, fit: 480 }); s.text(endless ? s.say('endless') : `${VILLAGENAMES[v][s.lang]}  ${s.say('laps', vil.laps)} · ${s.say('need', vil.goal)}`, 0, 140, 28, { layer: 44, color: '#7d5530', fit: 480 });
    s.button({ x: 0, y: 62, w: 380, h: 96, label: s.say('goOn'), id: 'on', size: 42, go: shut }); s.button({ x: 0, y: -30, w: 380, h: 76, label: s.say('help'), kind: 'quiet', id: 'help', size: 32, go: () => helpSheet(s) }); s.button({ x: 0, y: -114, w: 380, h: 76, label: s.say('restart'), kind: 'quiet', id: 're', size: 32, go: () => { halt(ctx, null); ctx.goto('day', { v }); } }); s.button({ x: 0, y: -198, w: 380, h: 76, label: s.say('quit'), kind: 'quiet', id: 'quit', size: 32, go: () => ctx.goto('map', { at: Math.max(0, v) }) }); s.focus('on');
  }
  count(); if (old && old.lap > 0 && old.offers) { phase = 'pick'; ring.pos = RUNIN; void choose(); } else tell(endless ? s.say('endless') : `${VILLAGENAMES[v][s.lang]}   ${s.say('laps', vil.laps)} · ${s.say('need', vil.goal)}`);
}
/** Halves are written with one digit, whole numbers without. */
export const fix = (n: number): string => (n % 1 ? n.toFixed(1) : String(n));
const SHAPE: Partial<Record<Thing, [number, number]>> = { wall: [64, 60], line: [58, 74], crate: [100, 110], tea: [130, 140], puddle: [130, 60], flower: [120, 90], school: [150, 160], dog: [100, 70], mill: [150, 200], bakery: [150, 160], spring: [120, 60], geese: [84, 100], clock: [100, 200], barn: [180, 140] };
export function artFit(k: Thing, w: number, h: number): { w: number } { const [a, b] = SHAPE[k]!, z = Math.min(w / a, h / b); return { w: a * z }; }
