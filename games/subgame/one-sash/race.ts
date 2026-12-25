// One race on the road: legs one after the other, the hand-over between them.
// The race runs twelve times as fast as life; steps and breath keep their natural rhythm, the land rolls by a little quicker.
import type { Actor, Loop } from '../../../engine/api/core';
import { FRAMES, profile } from './art';
import { fold, look, out, wide, type Btn, type Stage } from './kit';
import { FAST, LAST, Run, seedOf, standing, wasted, slopeAt, type Other } from './rules';
import { calm, hear, music } from './sounds';
import { clock, finish, legsFor, load, nth, runner, setting, store, type Row } from './state';
import { NAMES, PLACENAMES, TEAMNAMES } from './words';

const PX = -230, ROAD = -156, LANE = [-84, -132, -184], SIZE = [0.94, 1.05, 1.17];
/** What stands beside the road, race by race. */
const BESIDE = [['reed', 'reed', 'fans', 'tree'], ['rack', 'house', 'tree', 'fans'], ['crates', 'lamp', 'fans', 'flag'], ['tree', 'fans', 'house', 'pine'], ['tea', 'tea', 'fans', 'tree'], ['umbrella', 'house', 'umbrella', 'lamp'], ['flag', 'fans', 'pine', 'reed'], ['snowpine', 'drift', 'snowpine', 'fans'], ['pine', 'fans', 'tree', 'house'], ['fans', 'lamp', 'flag', 'fans']];
/** Metres in front of us on the screen: near ones are drawn far apart, so that a step behind can be seen. */
const across = (d: number): number => { const a = Math.abs(d), q = a < 3.6 ? a * 62 : 223 + (a - 3.6) * 14; return d < 0 ? -q : q; };
const lerp = (l: number[], v: number): number => { const k = Math.max(0, Math.min(1, Math.floor(v))), f = v - k; return l[k] + (l[k + 1] - l[k]) * f; };

export function race(s: Stage): void {
  const { ctx } = s, saved = load(ctx), g = saved.go!; if (!g) { ctx.goto('map'); return; } const legs = legsFor(saved, g), ten = !!g.ten; calm(ctx); if (!g.rows.length) ctx.platform.event('level_start', { race: g.i + 1, year: saved.year, ten });
  let j = g.rows.length, q: Run, set = setting(saved, g, j), where = 0, phase: 'ready' | 'run' | 'hand' = 'ready', ready = 0, tilt = 0, beat = 0, roll = 0, puff = 0, spawn = 0, sprinting = false, latch: 'ease' | 'push' | null = null, foot = 0, fast = 0, lastMusic = false;
  const front = (): number => (ten ? g.ten![j][0] : g.i);
  // The land.
  ctx.world.spawn; const sky = s.pic('sky-' + front(), 0, 140, -30), land = [0, 1].map((k) => s.pic('land-' + front(), k * 1280, 4, -28)); s.keep(ctx.world.spawn({ x: 0, y: -228, layer: -27, shape: { kind: 'rect', width: 1300, height: 300, color: '#7fa583' } }));
  const road = s.pic('road', 0, ROAD, -20), dashes = Array.from({ length: 20 }, (_, k) => s.pic('dash', 0, 0, -19, { alpha: 0.75, w: k % 2 ? 62 : 52 })), tufts = Array.from({ length: 9 }, () => s.pic('tuft', 0, 0, 26));
  const on = (x: number): number => Math.tan((tilt * Math.PI) / 180) * (x - PX);
  interface Prop { x: number; y: number; parts: { a: Actor; dx: number; dy: number }[] } const props: Prop[] = [];
  const stand = (name: string, y: number, layer: number, k = 1, text?: string): void => { const parts = [{ a: s.pic('p-' + name, 900, y, layer, { scale: k }), dx: 0, dy: 0 }]; if (text) parts.push({ a: s.text(text, 900, y, 25, { layer: layer + 1 }), dx: 0, dy: 18 }); props.push({ x: 860, y, parts }); };
  // The weather.
  const wet = (): string | null => (front() === 5 ? 'drop' : front() === 7 || front() === 9 ? 'flake' : null), air = Array.from({ length: 22 }, () => ({ a: s.pic(wet() ?? 'drop', 0, 0, 30, { alpha: 0 }), x: Math.random() * 1280 - 640, y: Math.random() * 700 - 340 })), gusts = Array.from({ length: 7 }, (_, k) => ({ a: s.pic('gust', 0, 0, 29, { alpha: 0 }), x: Math.random() * 1500 - 750, y: 170 - k * 58 }));
  // People.
  const me = s.pic('hatsu-0', PX, 0, 14), myShade = s.pic('shade', PX, 0, 8), ours = s.pic('ours', PX, 0, 28.5), lee = s.pic('lee', 0, 0, 13, { alpha: 0 }), puffs = Array.from({ length: 5 }, () => ({ a: s.pic('steam', 0, 0, 20, { alpha: 0 }), t: 1, x: 0, y: 0, k: 1 })); let next = 0;
  const seen = new Map<Other, { a: Actor; sh: Actor; tag: Actor[]; ph: number; look: string }>(), line = s.pic('p-line', 2000, 0, 6), mate = s.pic('hatsu-0', 2000, 0, 13), mateShade = s.pic('shade', 2000, 0, 8);
  const legName = (): string => g.order[j], frame = (id: string, ph: number): string => look(ctx, `${id}-${Math.floor((((ph / (Math.PI * 2)) % 1) + 1) * FRAMES) % FRAMES}`);
  // The board above, the sash below.
  let chart: Actor | null = null; const dot = s.pic('ring', 0, 0, 45, { w: 34 }), dotIn = s.keep(ctx.world.spawn({ x: 0, y: 0, layer: 46, shape: { kind: 'circle', radius: 9, color: '#cf3a24' } })); s.face('sheet', 0, 306, 700, 100, 42); const km = s.text('', 0, 283, 25, { layer: 46 });
  s.button({ x: -590, y: 308, w: 84, h: 78, icon: 'i-pause', kind: 'round', id: 'pause', layer: 44, go: () => pause() }); s.face('sheet', -452, 306, 178, 100, 42); let face: Actor | null = null; const nameT = s.text('', -412, 326, 27, { layer: 44 }), rankT = s.sign('', -412, 290, s.lang === 2 ? 28 : 34, { layer: 44, color: '#cf3a24' });
  s.face('sheet', 492, 306, 268, 100, 42); const gapA = s.text('', 492, 326, 26, { layer: 44 }), gapB = s.text('', 492, 288, 26, { layer: 44 });
  s.face('sheet', 0, -318, 640, 74, 40); s.pic('sash-pale', 0, -318, 41); const cloth = s.pic('sash', 0, -318, 42), fringe = s.pic('fringe', 0, -318, 42.5); for (const k of [1, 2, 3]) s.pic('tick', -300 + k * 150, -318, 43, { alpha: 0.6 });
  const pads = [-1, 1].map((d) => ({ d, off: s.face('pad', d * 500, -296, 230, 104, 40), on: s.face('on', d * 500, -296, 230, 104, 40.5), i: s.pic(d < 0 ? 'i-ease' : 'i-push', d * 500 - 58, -294, 41, { w: 58 }), k: s.pic(d < 0 ? 'k-ease' : 'k-push', d * 500 - 58, -294, 41, { w: 58 }), t: s.sign(s.say(d < 0 ? 'ease' : 'push'), d * 500 + 34, -295, 38, { layer: 42, color: '#f3e4c1', fit: 120 }), u: s.sign(s.say(d < 0 ? 'ease' : 'push'), d * 500 + 34, -295, 38, { layer: 42, fit: 120 }) }));
  const dash = s.button({ x: 0, y: -238, w: 420, h: 84, label: s.say('sprint'), id: 'dash', size: 44, layer: 44, go: () => sprint() }); dash.show(false); s.scope.hots.forEach((h) => { h.bare = true; });
  let hint: Actor[] = [], hintT = 0; const say = (t: string, long = 3.4): void => { for (const a of hint) if (a.alive) a.kill(); const w = Math.min(940, wide(t) * 32 + 80); hint = [s.face('say', 0, 214, Math.ceil(w / 40) * 40, 62, 47), s.text(t, 0, 215, 32, { layer: 48, fit: w - 40 })]; hintT = long; }, once = (key: string, words = key): boolean => { if (saved.told.includes(key)) return false; saved.told.push(key); say(s.say(words), 4.6); return true; };
  const mode = (k: string): string => k + (ctx.input.device === 'keys' ? 'K' : ctx.input.device === 'pad' ? 'P' : '');
  // Sound.
  const wind: Loop = ctx.audio.loop('wind', { volume: 0.02 }), rain: Loop | null = front() === 5 ? ctx.audio.loop('rain', { volume: 0.16 }) : null;
  // The first press is shown by a finger.
  const finger = s.pic('finger', 560, -220, 50, { alpha: 0 });

  function begin(): void {
    set = setting(saved, g, j); q = new Run(legs[j], runner(saved, g.order[j]), set.T0, set.nominal, set.start.map((t, k) => ({ start: t, at: set.at[k] })), ten ? seedOf(g.ten![j][0], g.ten![j][1], saved.year) + 17 : seedOf(g.i, j, saved.year));
    if (g.i === 0 && j === 0 && !g.again && !saved.told.includes('tBehind')) { const o = q.others.find((z) => z.team < 0); if (o) { o.x = 20; o.base = 4.35; o.lane = o.to = 1; } let free = 0; for (const z of [...q.others]) if (z.team < 0 && z !== o && ++free > 5) q.others.splice(q.others.indexOf(z), 1); else if (z !== o && z.lane === 1) z.lane = z.to = z.team % 2 ? 0 : 2; }
    where = 0; phase = 'ready'; ready = 0; sprinting = false; latch = null; tilt = 0; for (const [, v] of seen) { v.a.kill(); v.sh.kill(); v.tag.forEach((a) => a.kill()); } seen.clear(); for (const p of props.splice(0)) p.parts.forEach((z) => z.a.kill());
    sky.setImage(look(ctx, 'sky-' + front())); land.forEach((a) => a.setImage(look(ctx, 'land-' + front()))); for (let k = 0; k < 6; k++) { stand(BESIDE[front()][k % 4], -14, 1); props[props.length - 1].x = -560 + k * 235; } if (j === 0) { stand('granny', -34, 2); props[props.length - 1].x = 90; }
    chart?.kill(); chart = s.keep(ctx.world.spawn({ x: 0, y: 322, layer: 43, image: look(ctx, `prof-${ten ? g.ten![j].join('-') : `${g.i}-${j}`}-${saved.year}`, () => profile(legs[j], 660, 70)), size: { width: 660, height: 56 } })); face?.kill(); face = s.pic('face-' + g.order[j], -498, 306, 44, { w: 74 }); nameT.setText(NAMES[g.order[j]][s.lang]); for (let k = 0; k < FRAMES; k++) look(ctx, `${g.order[j]}-${k}`); if (g.order[j + 1]) look(ctx, g.order[j + 1] + '-0');
    say(`${s.say('leg', j + 1)}   ${s.say('km', legs[j].m / 1000)}`, 1.8); lastMusic = false;
  }
  const release = (): void => { latch = null; };
  function pause(): void {
    if (s.layers > 1 || phase === 'hand') return; const o = s.open({ w: 620, h: 560, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true); wind.volume = 0; s.sign(s.say('pause'), 0, 214, 48, { layer: 44, fit: 520 }); s.text(`${ten ? s.say('ten') : PLACENAMES[g.i][s.lang]} · ${s.say('leg', j + 1)}\n${s.say('kept')}`, 0, 140, 27, { layer: 44, fit: 540 });
    s.button({ x: 0, y: 36, w: 440, h: 104, label: s.say('goOn'), id: 'on', size: 44, go: shut }); const t = s.button({ x: 0, y: -84, w: 500, h: 88, label: s.say(saved.tap ? 'tapM' : 'holdM'), kind: 'card', id: 'tap', size: 30, go: () => { saved.tap = !saved.tap; release(); store(ctx, saved); t.set(s.say(saved.tap ? 'tapM' : 'holdM')); } }); s.button({ x: 0, y: -192, w: 440, h: 88, label: s.say('quit'), kind: 'quiet', id: 'quit', size: 36, go: () => { shut(); store(ctx, saved); ctx.goto('map'); } }); s.focus('on');
  }
  function sprint(): void { if (phase !== 'run' || q.left > LAST || q.empty || sprinting) return; sprinting = true; dash.show(false); hear(ctx, 'dash'); say(s.say('last'), 2.4); }

  const fingers = new Map<number, { x: number; y: number; moved: boolean; hud: boolean }>(); let okHeld = false;
  function hands(): 'hold' | 'ease' | 'push' {
    const { input } = ctx; let ease = false, push = false;
    for (const f of input.pointers) {
      if (f.pressed) { fingers.set(f.id, { x: f.x, y: f.y, moved: false, hud: (f.y > 250) || (Math.abs(f.x) < 215 && f.y < -194 && f.y > -282 && q.left < LAST && !sprinting) }); const w = fingers.get(f.id)!; if (saved.tap && !w.hud) { const side = f.x > 0 ? 'push' : 'ease'; latch = latch === side ? null : side; } }
      if (f.down && !fingers.has(f.id)) fingers.set(f.id, { x: f.x, y: f.y, moved: true, hud: f.y > 250 }); const w = fingers.get(f.id); if (!w) continue; if (!f.down) { fingers.delete(f.id); continue; } if (w.hud) continue; const dy = f.y - w.y; if (Math.abs(dy) > 56) { if (q.move(dy > 0 ? -1 : 1)) hear(ctx, 'lane', { volume: 0.4 }); if (saved.tap && !w.moved) latch = null; w.y = f.y; w.moved = true; } if (!saved.tap) { if (w.x > 0) push = true; else ease = true; }
    }
    const st = input.stick('nav'); if (input.device !== 'touch') { if (st.x > 0.5) push = true; if (st.x < -0.5) ease = true; } if (input.down('ok')) push = true; if (input.device === 'pad' && input.down('back')) ease = true; const ok = input.pressed('ok'); if (ok && !okHeld && q.left < LAST && !sprinting) sprint(); okHeld = input.down('ok'); if (input.pressed('alt') || input.pressed('dash')) sprint();
    if (saved.tap && latch) return latch; return ease ? 'ease' : push ? 'push' : 'hold';
  }
  let stickY = 0; s.scope.keys = (_, dy) => { if (dy && phase === 'run' && dy !== stickY) { if (q.move(dy > 0 ? -1 : 1)) hear(ctx, 'lane', { volume: 0.4 }); } return true; };

  function news(): void {
    for (const n of q.news.splice(0)) {
      if (n.what === 'behind') { if (g.i === 0 && j === 0 && !g.again && !saved.told.includes('pushed') || !once('tBehind')) hear(ctx, 'hush', { volume: 0.25 }); } if (n.what === 'up') once('tUp'); if (n.what === 'down') once('tDown'); if (n.what === 'empty') { say(s.say('empty')); hear(ctx, 'dry'); sprinting = false; } if (n.what === 'back') say(s.say('back'), 1.6);
      if (n.what === 'cramp' || n.what === 'over' || n.what === 'water' || n.what === 'bridge') { say(s.say(n.what), 3); if (n.what === 'water') stand('table', -44, 3); }
      if (n.what === 'last') { dash.show(true); void s.run(0.3, (k) => { if (!dash.dead) dash.press?.(k < 0.5); }); say(s.say('last'), 2.6); }
    }
  }
  function show(dt: number): void {
    const rate = phase === 'run' ? Math.max(0, q.v / 4.7) : phase === 'ready' ? 0.35 : 0, px = 300 * rate ** 1.7 * dt; where += px; const want = phase === 'run' ? slopeAt(q.leg, q.x) * 4 : 0; tilt += (want - tilt) * Math.min(1, dt * 2.2); road.angle = tilt; road.y = ROAD + on(0); land.forEach((a, k) => { a.x = (((-where * 0.22 + k * 1280) % 2560) + 2560) % 2560 - 640 - 640 + 0; if (a.x < -1280) a.x += 2560; });
    dashes.forEach((a, k) => { const far = k % 2, x = 760 - ((((where - k * 80) % 1600) + 1600) % 1600); a.x = x; a.y = (far ? -106 : -157) + on(x); a.angle = tilt; }); tufts.forEach((a, k) => { const x = 740 - ((((where * 1.12 - k * 173) % 1560) + 1560) % 1560); a.x = x; a.y = -232 + on(x) - (k % 3) * 9; });
    spawn += px; const e = q.leg.event, at = q.leg.at * q.leg.m, bridge = e === 'bridge' && q.x > at - 190 && q.x < at + 90; if (spawn > (bridge ? 246 : 330)) { spawn = 0; if (bridge) stand('rail', -196, 25); if (!bridge || spawn % 2) { const l = BESIDE[front()]; stand(l[Math.floor(where / 330) % 4], -14, 1); } } const k0 = Math.floor(q.x / 1000 + 0.2), kmLeft = Math.round(q.leg.m / 1000 - k0 - 0); if (phase === 'run' && k0 !== foot) { foot = k0; if (k0 > 0 && kmLeft > 0) stand('km', -30, 2, 1.15, String(kmLeft)); }
    for (const p of [...props]) { p.x -= px; for (const z of p.parts) { z.a.x = p.x + z.dx; z.a.y = p.y + z.dy + on(p.x); if (z.dy) z.a.visible = Math.abs(p.x) < 600; } if (p.x < -860) { p.parts.forEach((z) => z.a.kill()); props.splice(props.indexOf(p), 1); } }
    // Us.
    beat += dt * 8.6 * Math.max(0.75, Math.min(1.35, 0.4 + rate * 0.6)) * (phase === 'hand' ? 0 : 1); const id = legName(), y = lerp(LANE, q.lane), k = lerp(SIZE, q.lane); me.setImage(frame(id, beat)); me.x = PX; me.y = y + 80 * k + on(PX); me.scaleX = me.scaleY = k; me.layer = 9 + q.lane * 4; myShade.y = y + 2 + on(PX); ours.y = y + 178 * k + on(PX) + Math.sin(s.now * 5) * 3;
    const half = Math.floor(beat / Math.PI); if (half !== roll) { roll = half; if (phase !== 'hand') hear(ctx, 'step', { volume: q.stuck ? 0.16 : 0.3, rate: q.mode === 'push' ? 1.08 : q.mode === 'ease' ? 0.92 : 1 }); }
    puff -= dt; if (puff < 0 && phase !== 'hand') { puff = q.empty ? 0.36 : sprinting ? 0.42 : q.mode === 'push' ? 0.55 : 0.95; const z = puffs[next++ % puffs.length]; z.t = 0; z.x = PX + 34 * k; z.y = me.y + 44 * k; z.k = q.empty ? 1.5 : q.mode === 'push' ? 1.15 : 0.8; } for (const z of puffs) { z.t += dt * 1.3; z.x -= px * 0.55; z.a.x = z.x + 10; z.a.y = z.y + z.t * 22; z.a.alpha = z.t < 1 ? (1 - z.t) * (q.stuck ? 0.45 : 0.9) : 0; z.a.scaleX = z.a.scaleY = z.k * (0.6 + z.t * 0.8); }
    // Them.
    let close: Other | null = null, rival: Other | null = null; for (const o of q.others) if (o.team >= 0 && !o.gone && (!rival || Math.abs(o.x - q.x) < Math.abs(rival.x - q.x))) rival = o; for (const o of q.others) {
      const d = o.x - q.x, x = PX + across(d), vis = !o.gone && x > -760 && x < 760; let v = seen.get(o); if (!vis) { if (v) { v.a.visible = v.sh.visible = false; v.tag.forEach((a) => (a.visible = false)); } continue; }
      if (!v) { const l = o.team >= 0 ? 'rival-' + (o.team % 3) : 'road', tag: Actor[] = []; if (o.team >= 0) { const t = TEAMNAMES[o.team][s.lang]; tag.push(s.face('tag', x, 0, Math.ceil((wide(t) * 25 + 26) / 10) * 10, 38, 27), s.text(t, x, 0, 25, { layer: 28, color: '#f3e4c1' })); } v = { a: s.pic(l + '-0', x, 0, 12), sh: s.pic('shade', x, 0, 8), tag, ph: (o.ph || 1) * 3, look: l }; seen.set(o, v); }
      v.a.visible = v.sh.visible = true; v.ph += phase === 'hand' ? 0 : dt * 8.6 * Math.max(0.6, 0.4 + (o.v / 4.7) * 0.6); const yy = lerp(LANE, o.lane), kk = lerp(SIZE, o.lane); v.a.setImage(frame(v.look, v.ph)); v.a.x = x; v.a.y = yy + 80 * kk + on(x); v.a.scaleX = v.a.scaleY = kk; v.a.layer = 8.6 + o.lane * 4; v.sh.x = x; v.sh.y = yy + 2 + on(x); v.a.alpha = o.slow > 0 ? 0.92 : 1; v.tag.forEach((a, n) => { a.visible = o === rival && Math.abs(x) < 560; a.x = x; a.y = yy + (Math.abs(x - PX) < 90 ? 216 : 186) * kk + on(x) + n; });
      if (d > 0.2 && Math.abs(o.lane - q.lane) < 0.45 && (!close || d < close.x - q.x)) close = o;
    }
    if (close) { const x = PX + across(close.x - q.x); lee.x = x - 74; lee.y = me.y + on(x) - on(PX); } lee.alpha += ((q.stuck ? 0.95 : close && close.x - q.x < 16 ? 0.38 : 0) - lee.alpha) * Math.min(1, dt * 7); lee.layer = me.layer - 0.2;
    const left = q.left, near = left < 240 && phase !== 'ready', x = near ? PX + 74 + left * 4.1 : 2000, last = j === legs.length - 1; line.x = x + 40; line.y = 30 + on(x); mate.visible = mateShade.visible = near && !last; if (near && !last) { mate.setImage(look(ctx, g.order[j + 1] + '-0')); mate.x = mateShade.x = x + 24; mate.y = y + 80 * k + on(x); mateShade.y = y + 2 + on(x); mate.scaleX = mate.scaleY = k; mate.layer = me.layer - 0.4; }
    // Weather.
    const w = wet(); for (const z of air) { z.a.alpha = w ? 0.8 : 0; if (!w) continue; z.x -= px * 0.5 + dt * (w === 'drop' ? 190 : 60); z.y -= dt * (w === 'drop' ? 760 : 90); if (z.x < -660) z.x += 1320; if (z.y < -250) z.y += 520; z.a.x = z.x; z.a.y = z.y; } const blow = q.leg.wind * (q.stuck ? 0.4 : 1); gusts.forEach((z, n) => { z.x -= dt * (420 + n * 40) * (0.5 + q.leg.wind); if (z.x < -780) z.x += 1560; z.a.x = z.x; z.a.y = z.y; z.a.alpha += ((n < q.leg.wind * 7.5 ? 0.25 + blow * 0.6 : 0) - z.a.alpha) * Math.min(1, dt * 4); });
    wind.volume += ((0.04 + q.leg.wind * 0.42) * (q.stuck ? 0.25 : 1) - wind.volume) * Math.min(1, dt * 5); if (rain) rain.volume = q.stuck ? 0.1 : 0.17;
    // Board and sash.
    const share = q.gas / q.full; dot.x = dotIn.x = -315 + (q.x / q.leg.m) * 630; dot.y = dotIn.y = 314 + heightAt(q.x) * 34; const width = Math.max(0.004, share); cloth.scaleX = width; cloth.x = -300 + 300 * width; cloth.alpha = 0.5 + share * 0.5; fringe.x = -300 + 600 * width + 12; fringe.alpha = cloth.alpha; fringe.visible = share < 0.985; for (const p of pads) { const hit = phase === 'run' && (p.d < 0 ? q.mode === 'ease' : q.mode === 'push' || q.mode === 'sprint'); p.on.visible = p.k.visible = hit; p.off.visible = p.i.visible = !hit; p.t.visible = !hit; p.u.visible = hit; }
    fast -= dt; if (fast < 0) { fast = 0.35; km.setText(s.say('left', (Math.max(0, left) / 1000).toFixed(1))); const f = { start: set.start.map((t) => Array.from({ length: j + 1 }, () => t)), at: set.at.map((t) => Array.from({ length: j + 1 }, () => t)), total: [] }, st = standing(q, j, f); rankT.setText(` ${ten ? nth(st.place, s.lang) : nth(st.place, s.lang)} `); gapA.setText(st.ahead === null ? s.say('lead') : s.say('ahead', Math.round(st.ahead))); gapB.setText(st.behind === null ? s.say('none') : s.say('behind', Math.round(st.behind))); rank = st.place; }
  }
  let rank = 1; const heightAt = (m: number): number => { const l = q.leg; let h = 0, a = 0, lo = 0, hi = 0; const pts: [number, number][] = [[0, 0]]; for (const p of l.shape) { h += (p.s * (p.to - a)) / 1000; a = p.to; pts.push([a, h]); lo = Math.min(lo, h); hi = Math.max(hi, h); } let v = 0; for (let k = 1; k < pts.length; k++) if (m <= pts[k][0] + 0.01) { const [x0, y0] = pts[k - 1], [x1, y1] = pts[k]; v = y0 + ((y1 - y0) * (m - x0)) / (x1 - x0); break; } return hi - lo < 0.01 ? 0 : (v - lo) / Math.max(0.7, hi - lo); };

  async function over(): Promise<void> {
    phase = 'hand'; dash.show(false); const last = j === legs.length - 1, knot = wasted(q), dry = q.trace.findIndex((v) => v < 0.02), row: Row = { id: g.order[j], t: q.t, trace: q.trace.map((v) => Math.round(v * 100) / 100), blown: q.blown, knot, dry: dry < 0 || q.blown === 0 ? 0 : Math.round(q.leg.m * (1 - dry / 50)), rest: ten ? set.nominal - q.t : q.gas / q.full, rank }; g.rows.push(row); saved.go = g; for (const a of hint) if (a.alive) a.kill(); hint = [];
    let out_: ReturnType<typeof finish> | null = null; if (last && !ten) out_ = finish(saved, g); if (last && ten) { const won = Math.round(g.rows.reduce((a, r) => a + r.rest, 0)); saved.long.push(won); saved.long.sort((a, b) => b - a); saved.long.length = Math.min(5, saved.long.length); saved.go = null; } store(ctx, saved); hear(ctx, 'hush'); wind.volume = 0; await s.wait(0.5); hear(ctx, last ? 'cheer' : 'hand'); while (s.layers > 1) await s.wait(0.05);
    const o = s.open({ w: 940, h: 340, y: 20 }), a = s.pic('face-' + g.order[j], -300, 40, 44, { w: 190 }), sash = s.pic('sash', -300, 6, 46, { w: 230, angle: 14 }); let go = false; s.scope.free = (kind) => { if (kind === 'down') go = true; }; s.scope.keys = (_x, _y, ok) => { if (ok) go = true; return true; }; void a; if (!last) s.pic('face-' + g.order[j + 1], 300, 40, 44, { w: 190 }); else s.pic('p-line', 300, 30, 44, { w: 104 });
    s.text(NAMES[g.order[j]][s.lang], -300, -84, 32, { layer: 44 }); if (!last) s.text(NAMES[g.order[j + 1]][s.lang], 300, -84, 32, { layer: 44 }); s.text(`${s.say('legTime', clock(q.t))}${last ? '' : '   ' + s.say('place', nth(rank, s.lang).replace(/位$|^第 | 名$/g, ''))}`, 0, -116, 32, { layer: 44, fit: 480 }); if (knot) { s.pic('knot', -96, -56, 45, { w: 60 }); s.text(s.say('knot'), 36, -56, 32, { layer: 45, color: '#cf3a24' }); hear(ctx, 'knot'); }
    void s.run(0.8, (k) => { sash.x = -300 + 600 * k; sash.y = 6 + Math.sin(k * Math.PI) * 60; }); await s.wait(0.55); const t = s.sign(s.say(last ? 'home' : 'hand'), 0, 70, 58, { layer: 47, color: '#cf3a24', fit: 400 }); void s.run(0.25, (k) => { t.alpha = k; t.y = 58 + 12 * k; }, out); for (let n = 0; n < 44 && !go; n++) await s.wait(0.05); if (!go) await s.wait(0.2); o.close();
    if (last) { ctx.platform.event(ten ? 'game_over' : 'level_end', { race: g.i + 1, year: saved.year, place: out_?.place ?? 0, won: (out_?.place ?? 9) <= 3 }); if (ten) { const sum = Math.round(g.rows.reduce((z, r) => z + r.rest, 0)); ctx.platform.rank.submit(Math.max(0, sum + 1000)); ctx.goto('result', { ten: sum, rows: g.rows }); } else ctx.goto('result', { out: out_ }); return; }
    j++; begin();
  }

  s.each((dt) => {
    if (hintT > 0 && s.layers === 1) { hintT -= dt; if (hintT <= 0) { for (const a of hint) if (a.alive) a.kill(); hint = []; } } if (s.layers > 1) { okHeld = true; return; } if (phase === 'hand') { return; }
    const { input } = ctx; if ((input.pressed('back') && input.device !== 'pad') || input.pressed('more')) { pause(); return; } dt = Math.min(dt, 0.12);
    if (phase === 'ready') { ready += dt; hands(); show(dt); if (ready > 1.1) { phase = 'run'; hear(ctx, 'start'); } return; }
    const m = hands(); q.mode = sprinting && m !== 'ease' ? 'sprint' : m; let t = dt * FAST; while (t > 0 && !q.done) { q.step(Math.min(0.25, t)); t -= 0.25; } news(); show(dt);
    if (g.i === 0 && !g.again && j === 0) { if (!saved.told.includes('tPush') && q.x > 60) once('tPush', mode('tPush')); if (saved.told.includes('tPush') && !saved.told.includes('pushed')) { finger.alpha = input.device === 'touch' ? 1 : 0; finger.y = -232 + Math.sin(s.now * 5) * 8; if (q.mode === 'push') { saved.told.push('pushed'); finger.alpha = 0; } } if (q.x > 1000 && hintT <= 0) once('tLane', mode('tLane').replace('P', 'K')); if (q.gas < q.full * 0.55 && hintT <= 0) once('tEase', mode('tEase')); } else finger.alpha = 0;
    if (hintT <= 0 && q.leg.shape.some((z) => z.s > 0) && q.x > 200 && q.now === 0) once('tHill'); if (hintT <= 0 && q.leg.wind > 0.7 && q.x > 150) once('tWind'); if (j === legs.length - 1 && q.left < 1000 && !lastMusic) { lastMusic = true; music(ctx, 'last', 0.42); }
    if (q.done) void over();
  });
  begin(); void (null as unknown as Btn); void fold; ctx.input.controls('none');
}
