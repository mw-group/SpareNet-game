// Front page, the river on a chart, the bamboo shop, help, the lamp and the night everybody walks on stilts.
import type { Actor } from '../../../engine/api/core';
import { C, GEARICON, RIVER } from './art';
import { fold, inOut, look, out, wide, type Btn, type Stage } from './kit';
import { BEAST_IDS, GEAR, WATERS, type GearId } from './rules';
import { hear, music } from './sounds';
import { load, store, type Saved } from './state';
import { Evening, SEA, Walker } from './view';
import { GEARNAMES, HELP, HELPKEYS, WATERNAMES } from './words';

type Made = (Actor | Btn)[];
const wipe = (l: Made): void => { for (const a of l) if ('remove' in a) a.remove(); else a.kill(); l.length = 0; }, SOFT = '#6b5a4c', RUST = '#b8431f';
/** Paints pictures ahead of time, one now and then, so that the water is there at once. */
function ahead(s: Stage, names: string[]): void { let t = 0.5; const l = [...names]; s.each((dt) => { t -= dt; if (t > 0 || !l.length) return; t = 0.09; look(s.ctx, l.shift()!); }); }
const SOON = ['stone', 'water-1', 'water-2', 'frog-tell', 'frog-go', 'cane', 'stub', 'spare', 'houses', 'board', 'lantern', 'mark', 'bang', 'pow', 'drop', 'ripple', 'lane', 'i-kick', 'i-step', 'i-add', 'i-take', 'heronfly', 'hand', 'i-joint'];

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'river', 0.34); const eve = new Evening(s), Z = 84, w = new Walker(s, 8, 5); for (const x of [-368, 368]) s.pic('water-3', x, SEA - 108, 10); ahead(s, SOON);
  const rows = s.say('title').split('\n'), size = rows.length > 1 ? 138 : 158; rows.forEach((r, i) => s.sign(r, -250, (rows.length > 1 ? 236 : 176) - i * 126, size, { color: C.cream, outline: { color: C.ink, width: 14 }, layer: 40, fit: 660 })); const sy = rows.length > 1 ? 14 : 62, sub = s.say('sub'); s.face('tag', -250, sy, Math.min(560, Math.ceil((wide(sub) * 32 + 60) / 20) * 20), 58, 38); s.text(sub, -250, sy + 1, 32, { layer: 40, color: C.gold, fit: 520 });
  // She grows joint by joint; a frog takes one, a heron two, and she builds again
  const frog = s.pic('frog-a', 560, SEA + 38, 9), heron = s.pic('heron-a', 800, SEA + 108, 9), bits: { a: Actor; t: number; x: number }[] = []; let t = 0, h = 2, was = -1; const PLAN: [number, number][] = [[0, 2], [0.9, 3], [1.8, 4], [2.7, 5], [5.6, 3], [8.4, 2], [10.4, 2]];
  s.each((dt) => {
    if (s.layers > 1) return; t = (t + dt) % 10.4; const k = PLAN.filter((p) => t >= p[0]).length - 1; if (k !== was) { if (was >= 0 && PLAN[k][1] < h) { const n = h - PLAN[k][1]; for (let i = 0; i < n; i++) bits.push({ a: s.pic('joint-' + i, 0, 0, 12.5), t: 0, x: 330 + i * 30 }); } h = PLAN[k][1]; was = k; }
    eve.put(0.55 + 0.45 * Math.sin(s.now * 0.12), 0.62 + 0.1 * Math.sin(s.now * 0.12), s.now * 0.5); const joy = t < 3.4 && k > 0 && t - PLAN[k][0] < 0.5, hurt = (t > 5.6 && t < 6.2) || (t > 8.4 && t < 9), lean = Math.sin(t * 1.7) * 2.4; w.put({ x: 330, h, z: Z, pose: hurt ? 'hurt' : joy ? 'glad' : 'a', face: 1, phase: s.now * 2.6, stride: 0.35, lean: hurt ? -8 : lean, lift: joy ? Math.sin(((t - PLAN[k][0]) / 0.5) * Math.PI) * 0.2 : 0 });
    // The heron comes from the right, the frog later from the left
    const hx = t < 3.6 ? 840 : t < 4.7 ? 840 - 330 * inOut((t - 3.6) / 1.1) : t < 6.4 ? 510 : 510 + 400 * inOut(Math.min(1, (t - 6.4) / 1.4)); heron.x = hx; heron.setImage(look(ctx, t > 4.8 && t < 5.5 ? 'heron-tell' : t >= 5.5 && t < 5.9 ? 'heron-go' : 'heron-a')); heron.scaleX = t > 6.4 ? -1 : 1; heron.y = SEA + 108;
    const fx = t < 6.4 ? -60 : t < 7.3 ? -60 + 230 * inOut((t - 6.4) / 0.9) : t < 8 ? 170 : t < 8.4 ? 170 + 130 * ((t - 8) / 0.4) : t < 9.2 ? 300 : 300 - 460 * inOut(Math.min(1, (t - 9.2) / 1.2)); frog.x = fx; frog.visible = t > 6.4; frog.scaleX = t < 9.2 ? -1 : 1; frog.y = SEA + 38 + (t > 8 && t < 8.4 ? Math.sin(((t - 8) / 0.4) * Math.PI) * 70 : 0); frog.setImage(look(ctx, t > 7.3 && t < 8 ? 'frog-tell' : t >= 8 && t < 8.4 ? 'frog-go' : 'frog-a'));
    for (const b of bits) { b.t += dt; b.a.scaleX = b.a.scaleY = 0.84; b.a.x = b.x + b.t * 26; b.a.y = b.t < 0.4 ? SEA + 30 + Math.sin((b.t / 0.4) * Math.PI) * 60 : SEA + Math.sin(b.t * 3) * 3; b.a.angle = b.t < 0.4 ? b.t * 225 : 90 + Math.sin(b.t * 2) * 5; b.a.alpha = b.t > 4 ? Math.max(0, 5 - b.t) : 1; if (b.t > 5) b.a.kill(); } while (bits.length && bits[0].t > 5) bits.shift();
  });
  const fresh = !saved.done && !saved.met.length; s.button({ x: -250, y: -104, w: 380, h: 122, label: s.say(fresh ? 'go' : 'on'), id: 'go', size: 50, go: () => (fresh ? ctx.goto('wade', { n: 0 }) : ctx.goto('map')) }); s.button({ x: -250, y: -236, w: 300, h: 88, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, go: () => helpSheet(s) }); s.focus('go');
}

// ───────── The river ─────────
const SPOT = (i: number): [number, number] => { const [x, y] = RIVER[i + 1]; return [x, -y]; };
export function map(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), d = (data ?? {}) as { at?: number; shop?: boolean; open?: boolean }; music(ctx, 'river', 0.34); s.pic('chart', 0, 0, -30); s.pic('houses', -556, -196, 1, { w: 150 }); const tower = s.pic('tower', 566, 214, 1, { w: 122 }); void tower; ahead(s, SOON);
  s.scope.back = () => ctx.goto('title'); s.button({ x: -586, y: 306, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'back', go: () => ctx.goto('title') }); s.face('tag', -440, 306, 170, 62, 40); s.pic('i-joint', -492, 306, 41, { w: 50 }); s.text(String(saved.bank), -428, 306, 36, { font: 'sign', color: C.gold, layer: 41 });
  for (let i = 0; i < 12; i++) s.pic(i < saved.done ? 'lit' : 'unlit', 566 + ((i % 3) - 1) * 15, 118 + Math.floor(i / 3) * 34, 2, { w: 26 });
  WATERS.forEach((_, i) => {
    const [x, y] = SPOT(i), open = i <= saved.done, won = i < saved.done, now = i === Math.min(11, saved.done) && !won; if (now) { const h = s.pic('sun', x, y, 2, { w: 170 }); s.each(() => { h.scaleX = h.scaleY = (170 / 210) * (1 + 0.06 * Math.sin(s.now * 3)); }); } s.face(open ? (won ? 'gold' : 'act') : 'tag', x, y, 84, 84, 4); s.text(String(i + 1), x, y + 3, 42, { font: 'sign', color: open ? (won ? C.ink : C.cream) : '#7fa3b5', layer: 5 }); if (saved.flags[i]) s.pic('flag', x + 42, y + 46, 6, { w: 48 });
    s.hot({ x, y, w: 104, h: 104, id: 'w' + i, go: () => { if (!open) { hear(ctx, 'nope'); note(s, s.say('locked')); return; } hear(ctx, 'tap'); waterSheet(s, i, saved); } });
  });
  if (saved.done > 0) s.button({ x: 60, y: -304, w: 330, h: 88, label: s.say('town'), icon: 'i-basket', kind: 'quiet', id: 'shop', size: 34, go: () => shopSheet(s, saved) }); if (saved.ended) s.button({ x: 420, y: -304, w: 330, h: 88, label: s.say('night'), icon: 'i-night', kind: 'quiet', id: 'night', size: 34, go: () => nightSheet(s, saved) });
  s.focus('w' + Math.min(11, d.at ?? saved.done)); if (d.shop) shopSheet(s, saved); else if (d.open) waterSheet(s, Math.min(11, d.at ?? 0), saved);
}
let noted: Actor[] = [];
export function note(s: Stage, t: string, y = -210): void { for (const a of noted) if (a.alive) a.kill(); const q = fold(t, 31, 700), rows = q.split('\n').length, all = (noted = [s.face('tag', 0, y, Math.min(760, Math.ceil((wide(q) * 31 + 70) / 20) * 20), 30 + rows * 40, 56), s.text(q, 0, y + 1, 31, { layer: 57, color: C.gold })]); void s.wait(2.4).then(() => all.forEach((a) => a.alive && a.kill())); }

function waterSheet(s: Stage, i: number, saved: Saved): void {
  const { ctx } = s, w = WATERS[i], o = s.open({ w: 820, h: 560, back: () => o.close() }), kinds = BEAST_IDS.filter((b) => w.parts.some((p) => p.beasts.includes(b))); s.text(s.say('waterNo', i + 1), 0, 232, 28, { color: SOFT }); s.sign(WATERNAMES[i][s.lang], 0, 176, 62, { fit: 640 }); s.button({ x: 356, y: 226, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() });
  // The whole way at a glance: how deep, how low, who sits there
  const n = w.parts.length, gap = 740 / n; w.parts.forEach((p, k) => { const x = (k - (n - 1) / 2) * gap, y0 = -42; s.pic('water-' + Math.min(6, p.min), x, y0 - 2 - p.min * 5, 43, { w: gap + 1, h: 12 + p.min * 10 }); if (p.max < 7) s.keep(ctx.world.spawn({ x, y: y0 + 24 + p.max * 15, layer: 60 + 44, shape: { kind: 'rect', width: gap - 6, height: 9, color: C.orange, radius: 3 } })); p.beasts.slice(0, 2).forEach((b, q) => s.pic(b + '-a', x + (q - (p.beasts.length - 1) / 2) * Math.min(30, gap * 0.44), y0 + 18 + (b === 'heron' ? 14 : b === 'gnat' ? 22 : 0), 45, { w: Math.min(b === 'croc' ? 74 : 54, gap * 0.98) })); });
  s.face('tag', 0, 98, Math.min(620, Math.ceil((wide(s.say('starts', w.joints)) * 28 + 60) / 20) * 20), 50, 43); s.text(s.say('starts', w.joints), 0, 99, 28, { layer: 44, color: C.cream, fit: 580 }); void kinds;
  s.pic(saved.flags[i] ? 'flag' : 'flag-off', -340, -200, 43, { w: 74 }); s.text(fold(s.say('flagFor', w.flag), 27, 300), -292, -186, 27, { align: 'left', layer: 44 }); if (saved.best[i]) s.text(s.say('best', saved.best[i]), -292, -232, 25, { align: 'left', color: SOFT, layer: 44, fit: 260 }); s.button({ x: 200, y: -204, w: 340, h: 108, label: s.say('start'), id: 'start', size: 46, go: () => ctx.goto('wade', { n: i }) }); s.focus('start');
}
function nightSheet(s: Stage, saved: Saved): void { const { ctx } = s, o = s.open({ w: 680, h: 440, back: () => o.close() }); s.pic('moon', 0, 130, 43, { w: 130 }); s.sign(s.say('night'), 0, 40, 58); s.text(fold(s.say('nightSub'), 28, 580), 0, -28, 28, { fit: 600 }); if (saved.night) s.text(s.say('nightBest', saved.night), 0, -78, 27, { color: RUST }); s.button({ x: 290, y: 172, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); s.button({ x: 0, y: -152, w: 340, h: 100, label: s.say('start'), id: 'start', size: 44, go: () => ctx.goto('wade', { night: true }) }); s.focus('start'); }

function shopSheet(s: Stage, saved: Saved): void {
  const { ctx } = s, o = s.open({ w: 1060, h: 640, back: () => ctx.goto('map', { at: saved.at }) }); void o; s.sign(s.say('town'), -300, 262, 54, { fit: 420 }); s.button({ x: 474, y: 262, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => ctx.goto('map', { at: saved.at }) }); s.face('tag', 300, 262, 200, 66, 3); s.pic('i-joint', 236, 262, 43, { w: 54 }); const bank = s.text('0000', 316, 263, 40, { font: 'sign', color: C.gold, layer: 44 }); s.text(s.say('shopSub'), -300, 208, 26, { color: SOFT, fit: 460 });
  const made: Made = [], ids: GearId[] = ['soles', 'basket', 'rings', 'light']; const draw = (at?: string): void => {
    wipe(made); bank.setText(String(saved.bank)); const list = ids.filter((g) => g !== 'light' || saved.gear.light > 0);
    list.forEach((g, i) => { const x = (i % 2 ? 1 : -1) * 258, y = 88 - Math.floor(i / 2) * 208, have = saved.gear[g], price = GEAR[g][have], all = price === undefined, poor = !all && saved.bank < price; made.push(s.face('card', x, y, 492, 192, 2)); made.push(s.pic(GEARICON[g], x - 184, y + 26, 43, { w: 104 })); made.push(s.text(GEARNAMES[g][0][s.lang], x - 116, y + 58, 38, { align: 'left', font: 'sign', layer: 44, fit: 340 })); made.push(s.text(fold(GEARNAMES[g][1][s.lang], 26, 330), x - 116, y + 6, 26, { align: 'left', layer: 44, color: SOFT, lineHeight: 1.15 } as object));
      GEAR[g].forEach((_, k) => made.push(s.pic(k < have ? 'i-done' : 'i-spot', x - 208 + k * 32, y - 62, 44, { w: 30 }))); if (all) made.push(s.text(s.say('have'), x + 120, y - 58, 30, { font: 'sign', color: RUST, layer: 44, fit: 220 })); else made.push(s.button({ x: x + 134, y: y - 52, w: 190, h: 76, label: String(price), icon: 'i-joint', kind: poor ? 'quiet' : 'gold', id: g, size: 36, quiet: true, go: () => { if (saved.bank < price) { hear(ctx, 'nope'); note(s, s.say('poor'), -268); return; } saved.bank -= price; saved.gear[g]++; store(ctx, saved); hear(ctx, 'buy'); draw(g); } })); });
    if (list.every((g) => GEAR[g][saved.gear[g]] === undefined)) made.push(s.text(s.say('allGone'), 0, -278, 30, { fit: 900 })); if (at) s.focus(at);
  }; draw(); s.focus('x');
}

export function helpSheet(s: Stage): void {
  let page = 0; const o = s.open({ w: 820, h: 600, back: () => o.close() }), made: Made = [], n = HELP.length + 1; s.sign(s.say('help'), 0, 238, 50); s.button({ x: 352, y: 238, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); const next = s.button({ x: 0, y: -226, w: 260, h: 92, label: '1 / 7', id: 'next', size: 38, go: () => { if (page >= n - 1) { o.close(); return; } page++; draw(); } });
  const draw = (): void => {
    wipe(made); next.set(`${page + 1} / ${n}`); const kind = page < HELP.length ? HELP[page][1] : 'keys', t = page < HELP.length ? HELP[page][0][s.lang] : HELPKEYS[s.lang]; made.push(s.text(t.split('\n').map((q) => fold(q, 30, 720)).join('\n'), 0, -98, 30)); const p = (a: string, x: number, y: number, w: number, l = 43): void => { made.push(s.pic(a, x, y, l, { w })); }, legs = (x: number, h: number, y0: number, z: number): void => { for (const q of [-1, 1]) for (let i = 0; i < h; i++) p('joint-' + (i % 2), x + q * 13 * z, y0 + (i + 0.5) * 70 * z, 34 * z); p('girl-a', x, y0 + (h * 70 + 88) * z, 200 * z, 44); };
    if (kind === 'tall') { legs(-120, 4, -20, 0.48); p('frog-go', 60, 20, 120); p('joint-0', -10, 6, 20); } if (kind === 'high') { legs(-150, 5, -26, 0.42); p('heron-tell', 90, 70, 230); } if (kind === 'low') { legs(-150, 1, -20, 0.8); p('frog-tell', 40, 30, 130); p('frog-a', 190, 30, 130); } if (kind === 'mark') { p('mark', -90, 4, 200); p('girl-step', -200, 70, 170); p('frog-tell', 130, 40, 150); p('bang', 130, 130, 44); } if (kind === 'stone') { p('stone', -40, -10, 300); for (const [k, i, x] of [['act', 'i-add', -210], ['act2', 'i-take', 210]] as const) { made.push(s.face(k, x, 100, 110, 110, 42)); p(i, x, 103, 70); } p('girl-fix', -40, 92, 160); } if (kind === 'sun') { p('sun', -120, 90, 180); p('i-joint', 80, 90, 90); p('i-joint', 140, 90, 90); p('i-joint', 200, 90, 90); } if (kind === 'keys') { for (const [k, i, x] of [['act', 'i-kick', -90], ['act2', 'i-step', 90]] as const) { made.push(s.face(k, x, 100, 140, 140, 42)); p(i, x, 104, 92); } }
  }; draw(); s.focus('next');
}

// ───────── The lamp ─────────
export function lamp(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'river', 0.34); const eve = new Evening(s, true); for (const x of [-368, 368]) s.pic('water-4', x, SEA - 108, 10); const tower = s.pic('tower', 420, 84, 3, { w: 225 }); void tower; const beam = s.pic('beam', 70, 258, 2, { alpha: 0 }); const her = new Walker(s, 8, 3); let hx = -760, on = false, words: Actor[] = [], step = 0; for (let i = 0; i < 12; i++) s.pic('lit', 420 + ((i % 3) - 1) * 25, -30 + Math.floor(i / 3) * 55, 4, { w: 33 });
  const crowd = BEAST_IDS.map((b, i) => ({ w: new Walker(s, 9 + i * 0.5, [2, 5, 3, 4, 1][i], b), h: [2, 5, 3, 4, 1][i], x: 900, to: -40 + [1, -2.4, 0, 1.8, -1.1][i] * 132, t: -i * 0.35 }));
  s.each((dt) => { eve.put(on ? 3 : 2.2, 0.55, 40 + s.now * 0.2); beam.alpha += ((on ? 0.95 : 0) - beam.alpha) * Math.min(1, dt * 2); const ba = 9 + Math.sin(s.now * 0.5) * 4, br = (ba * Math.PI) / 180; beam.angle = ba; beam.x = 400 - 330 * Math.cos(br); beam.y = 258 - 330 * Math.sin(br); const goal = step > 1 ? 190 : 190, go = hx < goal - 4; if (go) hx += dt * 210; her.put({ x: hx, h: 3, z: 84, pose: on && step > 1 ? 'glad' : go && Math.sin(s.now * 7) > 0 ? 'b' : 'a', face: 1, phase: s.now * 7, stride: go ? 1 : on ? 0.25 : 0 }); for (const c of crowd) { if (step > 1) c.t += dt; const k = c.t > 0 ? inOut(Math.min(1, c.t / 3.2)) : 0; c.w.put({ x: c.x + (c.to - 150 - c.x) * k, h: c.h, z: 74, pose: 'a', face: -1, phase: s.now * 5 + c.h, stride: k < 1 ? 1 : 0.5, alpha: step > 1 ? 1 : 0 }); } });
  const tell = (t: string): void => { for (const a of words) a.kill(); const q = fold(t, 34, 790), rows = q.split('\n').length; words = [s.face('tag', -186, 296, 860, 24 + rows * 42, 50), s.text(q, -186, 297, 34, { color: C.cream, layer: 51 })]; }, press = (label: string): Promise<void> => new Promise((done) => { const b = s.button({ x: 0, y: -290, w: 320, h: 104, label, id: 'go', size: 44, quiet: true, go: () => { b.remove(); done(); } }); s.focus('go'); });
  s.scope.back = () => ctx.goto('map');
  void (async () => { await s.wait(4.6); tell(s.say('p1')); await press(s.say('light')); hear(ctx, 'lamp'); on = true; step = 1; tell(s.say('p2')); await s.wait(2.2); await press(s.say('next')); step = 2; tell(s.say('p3')); hear(ctx, 'won'); s.fx.burst({ look: 'paper', count: 60, life: [2, 3.4], speed: [120, 420], angle: 90, spread: 150, gravity: 200, drag: 1, size: [16, 11], color: ['#fbd07a', '#fff3da', '#f0643a', '#9ad2b4'], pickColor: true, spin: [60, 300], alpha: [1, 1, 0] }, -100, 60); saved.ended = true; store(ctx, saved); await s.wait(2.6); await press(s.say('homeGo')); ctx.goto('map', { at: 11 }); })(); void out;
}
