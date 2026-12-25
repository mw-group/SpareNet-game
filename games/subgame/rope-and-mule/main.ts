// Rope and Mule: a child at one end, a stubborn mule at the other, and the rope between them does all the work.
//
// rope.ts the rules without a picture (check.mjs lets stand-ins walk the whole mountain); play.ts one valley on the screen; main.ts
// title, mountain, signboard, straw hut, old rope, night post, end; art.ts all pictures, printed in a few blocks of colour
// (brush.ts is the brush); desk.ts sheets and buttons; words.ts all texts; store.ts what is kept; sound/make.py the sounds.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { ALL, IMAGES, PAL, pic, prepare, sizeOf } from './art';
import { Desk, type Sheet } from './desk';
import { Play, helpSheet, theme, type Trip } from './play';
import { COST, VALLEYS, force, life, ropeOf, type Bag, type Kind } from './rope';
import { MUSIC, SOUNDS, hear, tune } from './sounds';
import { affordable, found, fresh, load, sideOpen, store, type Friend, type Kept } from './store';
import { ENDS, KNOTS, KNOT_ORDER, MEMORY, VALLEY, W, say, type T3 } from './words';

let desk: Desk | null = null, play: Play | null = null, tick: ((dt: number) => void) | null = null, visit = 0;
const page = (enter: (ctx: Ctx, data?: unknown) => void) => ({ controls: 'none' as const, enter(ctx: Ctx, data?: unknown) { visit++; desk = null; play = null; tick = null; enter(ctx, data); }, update(_: Ctx, dt: number) { tick?.(dt); desk?.update(dt); } });
const fit = (a: Actor, room: number, left?: number): Actor => { if (a.width > room) { a.scaleX = a.scaleY = room / a.width; if (left !== undefined) a.x = left + room / 2; } return a; };
const image = (ctx: Ctx, n: string, x: number, y: number, k = 1, layer = 0): Actor => { const { w, h } = sizeOf(n), f = ctx.screen.full; if (w > 1500 && k === 1 && !x && !y) k = Math.max(1, f.width / w, f.height / h); return ctx.world.spawn({ x, y, image: pic(ctx, n), size: { width: w * k, height: h * k }, layer }); };
const icon = (ctx: Ctx, s: Sheet, n: string, x: number, y: number, size: number, up = 3): Actor => { const { w, h } = sizeOf(n), k = size / Math.max(w, h); return s.pic(pic(ctx, n), x, y, w * k, h * k, up); };
const L = { color: PAL.snow };
/** A rope that hangs between two points of a page. */
function cord(ctx: Ctx, layer: number, k = 1): (x0: number, y0: number, x1: number, y1: number, sag: number) => void { const n = 16, a = Array.from({ length: n }, () => image(ctx, 'rail', 0, 0, k, layer)); return (x0, y0, x1, y1, sag) => { const at = (u: number): [number, number] => [x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - sag * 4 * u * (1 - u)]; a.forEach((q, i) => { const [p, r] = at(i / n), [s, t] = at((i + 1) / n), d = Math.hypot(s - p, t - r); q.x = (p + s) / 2; q.y = (r + t) / 2; q.scaleX = (d + 4) / (60 * k); q.angle = (Math.atan2(t - r, s - p) * 180) / Math.PI; }); }; }

function title(ctx: Ctx): void {
  const keep = load(ctx), known = keep.done > 0; image(ctx, 'opening', 0, 0, 1, 0); const kid = image(ctx, 'child-pull', -372, -86, 1.7, 10), mule = image(ctx, 'mule-balk', 392, -84, 1.75, 10); mule.scaleX = -1; const rope = cord(ctx, 12, 1.5);
  const name = ctx.world.spawn({ x: 0, y: 238, text: { text: say(ctx, W.title), size: 118, font: 'title', color: PAL.ink, bold: true, outline: { color: PAL.snow, width: 16 } }, layer: 30 }); fit(name, 1100); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.eager = true; s.plate('hint', 0, -316, 1180, 66, 0); fit(s.text(0, -315, say(ctx, W.blurb), 28), 1120);
  s.button(0, 60, 330, 112, 'main', say(ctx, known ? W.goOn : W.start), () => (known ? ctx.goto('map') : ctx.goto('play', { n: 0, mode: 'road' } satisfies Trip)), { size: 46, ...L }); s.button(0, -44, 250, 78, 'side', say(ctx, W.sets), () => settings(ctx), { size: 30 }); if (Desk.keyed) desk.stand(s.hots[0]); tune(ctx, keep.sound);
  // He pulls, it leans back, and now and then they forget about each other.
  let t = 0; tick = (dt) => { t += dt; const u = t % 9, rest = u > 5.6 && u < 8, sway = rest ? 0 : Math.sin(t * 2.4) * 5; kid.setImage(pic(ctx, rest ? 'child-stand' : 'child-pull')); mule.setImage(pic(ctx, rest ? 'mule-stand' : 'mule-balk')); kid.x = -372 + (rest ? 20 : 0) + sway; mule.x = 392 - (rest ? 16 : 0) + sway; rope(kid.x + 16, kid.y - 22, mule.x - 72, mule.y + 6, rest ? 74 : 6); };
  const mine = visit; void (async () => { await ctx.time.wait(0.3); for (const n of ALL) { if (visit !== mine) return; await prepare(ctx, [n]); await ctx.time.wait(0.001); } })();
}
function settings(ctx: Ctx): void {
  const keep = load(ctx), s = desk!.over(PAL.ink, 0.5), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`; s.back = () => s.close(); s.plate('paper', 0, 0, 720, 580); s.text(0, 206, say(ctx, W.sets), 46, { font: 'title' }); const b = s.button(0, 116, 460, 84, 'side', label(), () => { keep.sound = !keep.sound; store(ctx, keep); tune(ctx, keep.sound); b.parts[1].setText(label()); }, { size: 30 }); s.button(0, 18, 460, 84, 'side', say(ctx, W.help), () => helpSheet(desk!, ctx), { size: 30 });
  s.button(0, -80, 460, 84, 'side', say(ctx, W.reset), () => ask(ctx, say(ctx, W.reset) + '?', W.sure, () => { store(ctx, { ...fresh(), sound: keep.sound }); ctx.goto('title'); }), { size: 30 }); s.button(0, -188, 280, 86, 'main', say(ctx, W.ok), () => s.close(), { size: 34, ...L }); s.first = 3;
}
function ask(ctx: Ctx, head: string, t: T3, yes: () => void): void { const q = desk!.over(PAL.ink, 0.5); q.back = () => q.close(); q.plate('paper', 0, 0, 860, 420); fit(q.text(0, 116, head, 36, { font: 'title' }), 760); q.text(0, 34, say(ctx, t), 28, { width: 740 }); q.button(-150, -96, 260, 88, 'side', say(ctx, W.no), () => q.close(), { size: 31 }); q.button(150, -96, 260, 88, 'main', say(ctx, W.yes), yes, { size: 31, ...L }); }
/** The strip above a page: its name, the hay money, the way back. */
function head(ctx: Ctx, s: Sheet, t: string, keep: Kept, back: () => void): Actor { fit(s.text(-596, 312, t, 50, { at: 'left', font: 'title', outline: { color: PAL.snow, width: 10 } }), 520, -596); s.plate('hint', 352, 312, 210, 72, 0); icon(ctx, s, 'hay', 284, 313, 50); const a = s.text(322, 313, String(keep.money), 36, { at: 'left' }); s.button(560, 312, 120, 76, 'side', '', back, { icon: pic(ctx, 'back') }); s.back = back; return a; }

/** Four rows of bridges up one mountain, a side road at the end of each. */
const STEP = [212, 196, 180, 164], spot = (n: number): [number, number] => { const r = n < 16 ? Math.floor(n / 4) : n - 16, i = n < 16 ? n % 4 : 4, d = r % 2 ? -1 : 1; return [d * (i - 1.5) * STEP[r] + (n < 16 ? 0 : d * 6), -196 + r * 118 + (n < 16 ? i * 9 : -6)]; };
function map(ctx: Ctx, data?: unknown): void {
  const keep = load(ctx), over = keep.done >= 16; image(ctx, 'mountain', 0, 0, 1, 0); tune(ctx, keep.sound); desk = new Desk(ctx, theme()); const s = desk.sheet(40); head(ctx, s, say(ctx, W.road), keep, () => ctx.goto('title'));
  const way = (a: number, b: number, on: boolean, side = false): void => { const [x, y] = spot(a), [u, v] = spot(b), d = Math.hypot(u - x, v - y), n = Math.round(d / 26); for (let i = 1; i < n; i++) { const k = i / n, bend = a % 4 === 3 && !side ? Math.sin(k * Math.PI) * 58 * (Math.floor(a / 4) % 2 ? -1 : 1) : 0; s.put(ctx.world.spawn({ x: x + (u - x) * k + bend, y: y + (v - y) * k, shape: { kind: 'circle', radius: on ? 6 : 4.5, color: on ? PAL.rope : PAL.deep }, layer: 40 })); } }; for (let n = 0; n < 15; n++) way(n, n + 1, n < keep.done - 1 || n + 1 <= keep.done); for (let i = 0; i < 4; i++) if (sideOpen(keep, i)) way(i * 4 + 3, 16 + i, true, true);
  for (let n = 0; n < 20; n++) { const side = n >= 16, [x, y] = spot(n), on = side ? sideOpen(keep, n - 16) : n <= keep.done, past = side ? keep.side[n - 16] : n < keep.done, now = !side && n === keep.done, k = now ? 96 : 82, parts = [s.pic(pic(ctx, now ? 'node-now' : past ? 'node-done' : on ? 'node-open' : 'node-shut'), x, y, k, k, 2)]; const boss = side ? undefined : VALLEYS[n].boss; if (!on) parts.push(icon(ctx, s, 'lock', x, y, 38, 4)); else if (boss) parts.push(icon(ctx, s, boss, x, y + 6, 74, 4)); else if (side) parts.push(icon(ctx, s, 'end', x, y, 48, 4)); else parts.push(s.text(x, y + 1, String(n + 1), 36, { color: past ? PAL.ink : PAL.snow }));
    if (past) for (let i = 0; i < 3; i++) parts.push(s.put(ctx.world.spawn({ x: x + (i - 1) * 20, y: y - 45, shape: { kind: 'circle', radius: 7, color: keep.ends[n * 3 + i] ? PAL.rope : PAL.mist }, layer: 44 }))); if (past && !side) parts.push(icon(ctx, s, 'lamp-dot', x + 34, y + 32, 40, 5)); const h = s.hot(x, y - 4, 118, 108, parts, () => { if (on) sign(ctx, n); }); if (!on) h.off = true; }
  const row: [string, T3, () => void][] = [[affordable(keep) ? 'lit' : 'side', W.shop, () => ctx.goto('shop')], ['side', W.ends, () => ctx.goto('ends')]]; if (over) row.push(['side', W.night, () => night(ctx)]); row.forEach(([k, t, fn], i) => s.button((i - (row.length - 1) / 2) * 300, -314, 280, 80, k, say(ctx, t), fn, { size: 30 }));
  const go = typeof data === 'number' ? data : Math.min(15, keep.done); s.first = 1 + go; if (Desk.keyed) desk.stand(s.hots[1 + go]); if (typeof data === 'number' && (data < 16 ? data <= keep.done : sideOpen(keep, data - 16))) sign(ctx, data);
}
/** Before a valley: who lives there, how much rope, which knot, who comes along. */
function sign(ctx: Ctx, n: number): void {
  const keep = load(ctx), v = VALLEYS[n], s = desk!.over(PAL.ink, 0.5); s.back = () => s.close(); s.plate('paper', 0, 0, 1160, 680); fit(s.text(-510, 256, say(ctx, VALLEY[n]), 50, { at: 'left', font: 'title' }), 700, -510); if (n < 16) s.text(500, 256, String(n + 1), 50, { at: 'right', color: PAL.rope });
  s.plate('dim', 0, 148, 1060, 146, 1); fit(s.text(-506, 196, say(ctx, W.here), 26, { at: 'left' }), 400, -506); const kinds = [...Object.keys(v.foes), ...(v.boss ? [v.boss] : [])] as Kind[]; kinds.forEach((k, i) => icon(ctx, s, k, -440 + i * 124, 132, 98)); const got = [0, 1, 2].map((i) => keep.ends[n * 3 + i]); got.forEach((g, i) => { icon(ctx, s, 'end', 330 + i * 78, 142, 62).alpha = g ? 1 : 0.28; });
  // Knots.
  const redo: (() => void)[] = []; KNOT_ORDER.forEach((k, i) => { const x = -424 + i * 178, y = 4, on = i < keep.knots, lit = s.plate('lit', x, y, 166, 118, 2), parts = [s.plate(on ? 'slot' : 'dim', x, y, 166, 118, 1), lit, on ? icon(ctx, s, KNOTS[k].icon, x, y + 20, 62, 4) : icon(ctx, s, 'lock', x, y + 14, 44, 4), fit(s.text(x, y - 30, on ? say(ctx, KNOTS[k].name) : '', 25), 150)]; redo.push(() => { lit.visible = on && keep.knot === k; }); const h = s.hot(x, y, 166, 118, parts, () => { keep.knot = k; store(ctx, keep); draw(); }); h.off = !on; });
  const how = fit(s.text(-506, -78, '', 27, { at: 'left' }), 1000);
  // How much rope, who plays, who comes.
  const most = (): number => Math.floor(ropeOf(keep.bag) * (keep.knot === 'double' ? 0.7 : 1)), turn = (x: number, w: number, head: T3, value: () => string, next: () => void, ic?: () => string): void => { const y = -156, p = s.plate('slot', x, y, w, 104, 1), t = s.text(x + (ic ? 34 : 0), y - 18, '', 30), i = ic ? icon(ctx, s, ic(), x - w / 2 + 58, y - 4, 72, 4) : null; const z0 = ic ? sizeOf(ic()) : { w: 72, h: 72 }, size = [(z0.w * 72) / Math.max(z0.w, z0.h), (z0.h * 72) / Math.max(z0.w, z0.h)]; fit(s.text(x + (ic ? 34 : 0), y + 26, say(ctx, head), 25, { color: PAL.deep }), w - 40); redo.push(() => { t.setText(value()); if (ic && i) { const z = sizeOf(ic()), q = 72 / Math.max(z.w, z.h); i.setImage(pic(ctx, ic())); i.scaleX = (z.w * q) / size[0]; i.scaleY = (z.h * q) / size[1]; } }); s.hot(x, y, w, 104, [p, t, ...(i ? [i] : [])], () => { next(); store(ctx, keep); draw(); }); };
  turn(-352, 344, W.len, () => say(ctx, W.metre, keep.length && keep.length < most() ? keep.length : most()), () => { const now = keep.length && keep.length < most() ? keep.length : most(); keep.length = now - 1 < 5 ? 0 : now - 1; }, () => 'splice');
  const modes: Kept['who'][] = keep.done >= 16 ? ['one', 'two', 'mule'] : ['one', 'two'], names = { one: W.alone, two: W.two, mule: W.asMule }; turn(0, 330, W.who, () => say(ctx, names[keep.who]), () => { keep.who = modes[(modes.indexOf(keep.who) + 1) % modes.length]; if (keep.who === 'two') note(ctx, ctx.input.device === 'touch' ? W.twoNo : W.twoHow); }, () => (keep.who === 'mule' ? 'mule-stand' : 'child-stand'));
  const pals: Friend[] = ['', ...(['ram', 'kite', 'slab'] as const).filter((k) => (keep.bells[k] ?? 0) > 0)]; if (keep.done >= 14) turn(352, 344, W.friend, () => (keep.friend ? '×1' : say(ctx, W.none)), () => { keep.friend = pals[(pals.indexOf(keep.friend) + 1) % pals.length]; }, () => keep.friend || 'bell');
  const draw = (): void => { redo.forEach((f) => f()); how.setText(keep.knot ? say(ctx, KNOTS[keep.knot].how) : ''); }; draw();
  const go = s.button(180, -272, 330, 100, 'main', say(ctx, W.start), () => { store(ctx, keep); ctx.goto('play', { n, mode: 'road' } satisfies Trip); }, { size: 42, ...L }); s.button(-130, -272, 220, 84, 'side', say(ctx, W.back), () => s.close(), { size: 31 }); s.first = s.hots.indexOf(go); if (Desk.keyed) desk!.stand(go);
}
function note(ctx: Ctx, t: T3): void { const q = desk!.over(PAL.ink, 0.5); q.back = () => q.close(); q.plate('paper', 0, 0, 880, 360); q.text(0, 56, say(ctx, t), 30, { width: 760 }); q.button(0, -96, 260, 86, 'main', say(ctx, W.ok), () => q.close(), { size: 33, ...L }); }

function shop(ctx: Ctx): void {
  const keep = load(ctx); image(ctx, 'ground-' + Math.min(3, Math.floor(keep.done / 4)), 0, 0, 1, 0); desk = new Desk(ctx, theme()); const s = desk.sheet(40), purse = head(ctx, s, say(ctx, W.shop), keep, () => ctx.goto('map')); tune(ctx, keep.sound); const order: (keyof Bag)[] = ['twist', 'splice', 'pad', 'feed'], walked = Math.min(16, keep.done);
  const names: Record<keyof Bag, [T3, T3]> = { twist: [W.twist, W.twistD], splice: [W.splice, W.spliceD], pad: [W.pad, W.padD], feed: [W.feed, W.feedD] }, value = (g: keyof Bag, n: number): string => { const q = { ...keep.bag, [g]: n }; return g === 'twist' ? force(q, walked).toFixed(0) : g === 'splice' ? String(ropeOf(q)) : g === 'pad' ? String(Math.round(life(q))) : `${100 + n * 8}`; };
  order.forEach((g, i) => { const x = (i - 1.5) * 302, have = keep.bag[g], price = COST[g][have], full = price === undefined, can = !full && keep.money >= price, n = COST[g].length, parts = [s.plate(can ? 'lit' : 'slot', x, -18, 288, 500, 1), icon(ctx, s, g, x, 128, 176, 4), fit(s.text(x, 22, say(ctx, names[g][0]), 38, { font: 'title' }), 256), fit(s.text(x, -24, say(ctx, names[g][1]), 26), 262)];
    for (let q = 0; q < n; q++) parts.push(s.put(ctx.world.spawn({ x: x + (q - (n - 1) / 2) * 28, y: -62, shape: { kind: 'rect', width: 22, height: 14, color: q < have ? PAL.rope : '#b9c9d1', radius: 3 }, layer: 44 }))); parts.push(fit(s.text(x, -106, full ? value(g, have) : `${value(g, have)}  >  ${value(g, have + 1)}`, 34), 260)); const extra = g === 'feed' ? ([W.feed2, W.feed4, W.feed6][have < 2 ? 0 : have < 4 ? 1 : 2]) : null; if (extra) parts.push(s.text(x, -154, say(ctx, extra), 25, { width: 262, color: PAL.deep })); if (full) parts.push(s.text(x, -216, say(ctx, W.max), 28, { color: PAL.deep })); else parts.push(icon(ctx, s, 'hay', x - 54, -216, 50, 4), s.text(x - 18, -215, String(price), 40, { at: 'left' }));
    s.hot(x, -18, 288, 500, parts, () => { if (full) return; if (!can) { hear(ctx, 'no'); void purse.tween({ scaleX: 1.25, scaleY: 1.25 }, 0.1).then(() => { if (purse.alive) void purse.tween({ scaleX: 1, scaleY: 1 }, 0.2); }); return; } keep.money -= price; keep.bag[g]++; store(ctx, keep); hear(ctx, 'up'); ctx.goto('shop'); }); });
  s.button(0, -316, 380, 78, 'main', say(ctx, W.map), () => ctx.goto('map'), { size: 32, ...L }); s.first = 1; if (Desk.keyed) desk.stand(s.hots[1]);
}
/** Forty-eight pieces of Gran's rope in four strands; each full strand tells something. */
function ends(ctx: Ctx): void {
  const keep = load(ctx), all = found(keep); image(ctx, 'ground-1', 0, 0, 1, 0); desk = new Desk(ctx, theme()); const s = desk.sheet(40); fit(s.text(-596, 312, say(ctx, W.ends), 50, { at: 'left', font: 'title', outline: { color: PAL.snow, width: 10 } }), 520, -596); s.plate('hint', 320, 312, 300, 72, 0); fit(s.text(320, 313, say(ctx, W.endsD, all), 30), 270); s.button(560, 312, 120, 76, 'side', '', () => ctx.goto('map'), { icon: pic(ctx, 'back') }); s.back = () => ctx.goto('map'); tune(ctx, keep.sound); s.plate('paper', 0, -40, 1220, 610, 0);
  MEMORY.forEach((m, r) => { const y = 180 - r * 142, n = Math.max(0, Math.min(12, all - r * 12)), full = n === 12; for (let i = 0; i < 12; i++) { const a = s.put(ctx.world.spawn({ x: -556 + i * 34, y, shape: { kind: 'rect', width: 31, height: 15, color: i < n ? PAL.rope : '#c4d2d9', radius: 6 }, layer: 43 })); a.angle = 18; } if (full) { const t = s.text(0, y, say(ctx, m), 27, { width: 690, align: 'left' }); t.x = -120 + t.width / 2; if (t.height > 128) t.scaleX = t.scaleY = 128 / t.height; } else s.text(-120, y, say(ctx, W.more, 12 - n), 28, { at: 'left', color: PAL.deep }); });
}
/** The night post: sixteen valleys with one cart of lamps. */
function night(ctx: Ctx): void {
  const keep = load(ctx), s = desk!.over(PAL.ink, 0.55); s.back = () => s.close(); s.plate('paper', 0, 0, 940, 560); s.text(0, 196, say(ctx, W.night), 48, { font: 'title' }); s.text(0, 92, say(ctx, W.nightD), 29, { width: 800 }); icon(ctx, s, 'lamp-lit', -330, -46, 110); s.text(-250, -28, say(ctx, W.nightBest, keep.night), 30, { at: 'left' }); s.text(-250, -74, say(ctx, W.nightTop, keep.lamps), 30, { at: 'left' }); s.button(-180, -190, 260, 90, 'side', say(ctx, W.back), () => s.close(), { size: 32 }); s.button(180, -190, 300, 96, 'main', say(ctx, W.start), () => ctx.goto('play', { n: 0, mode: 'night', falls: 0, load: 0 } satisfies Trip), { size: 38, ...L }); s.first = 1; if (Desk.keyed) desk!.stand(s.hots[1]);
}
/** The old rope is off, and the new one falls too. */
function end(ctx: Ctx): void {
  const keep = load(ctx); keep.finals++; store(ctx, keep); image(ctx, 'opening', 0, 0, 1, 0); tune(ctx, keep.sound); hear(ctx, 'final'); const lord = image(ctx, 'lord', 0, -40, 1, 4); lord.alpha = 0.92; const kid = image(ctx, 'child-stand', -372, -86, 1.7, 10), mule = image(ctx, 'mule-stand', 392, -84, 1.75, 10); mule.scaleX = -1; const rope = cord(ctx, 12, 1.5); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.plate('paper', 0, 236, 1180, 210, 0); const x = s.text(0, 240, say(ctx, ENDS[0]), 34, { width: 1060 }); let i = 0, t = 0, drop = 0;
  s.button(0, -300, 260, 90, 'main', say(ctx, W.ok), () => { if (++i < ENDS.length) { x.setText(say(ctx, ENDS[i])); hear(ctx, i === 2 ? 'slack' : 'page'); } else ctx.goto('map'); }, { size: 36, ...L }); s.eager = true; if (Desk.keyed) desk.stand(s.hots[0]);
  tick = (dt) => { t += dt; if (i >= 2) drop = Math.min(1, drop + dt); lord.y = -40 + Math.sin(t * 1.1) * 4; lord.alpha += ((i >= 2 ? 0 : 0.92) - lord.alpha) * Math.min(1, dt * 1.5); const near = i >= 3 ? 1 : 0; kid.x += (-372 + near * 150 - kid.x) * Math.min(1, dt * 1.6); mule.x += (392 - near * 150 - mule.x) * Math.min(1, dt * 1.6); rope(-372 + 16 + drop * 4, kid.y - 22 - drop * 60, 392 - 72 + drop * 10, mule.y + 6 - drop * 90, 70 + drop * 260); };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text.ttf', en: 'fonts/text-en.ttf' } }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y. On sheets `pull` confirms and `dig` goes back. The second set belongs to
  // the second player: another gamepad, or the right half of the same keyboard.
  actions: {
    move: { kind: 'stick', label: '+', keys: 'both' }, pull: { kind: 'button', label: 'A', keys: ['KeyL', 'Space', 'Enter'] }, call: { kind: 'button', label: 'X', keys: ['KeyK'] }, dig: { kind: 'button', label: 'B', keys: ['KeyJ', 'Backspace'] }, friend: { kind: 'button', label: 'Y', keys: ['KeyH'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    moveA: { kind: 'stick', label: '+', keys: 'wasd' }, digA: { kind: 'button', label: 'F', keys: ['KeyF'] }, pullA: { kind: 'button', label: 'G', keys: ['KeyG'] },
    moveB: { kind: 'stick', label: '+', keys: 'arrows', player: 2 }, pullB: { kind: 'button', label: 'A', keys: ['Slash'], player: 2 }, kickB: { kind: 'button', label: 'X', keys: ['Period'], player: 2 }, digB: { kind: 'button', label: 'B', keys: ['Comma'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: page(title), map: page(map), shop: page(shop), ends: page(ends), end: page(end),
    play: { controls: 'none', enter(ctx, data) { visit++; desk = null; tick = null; play = new Play(ctx, (data as Trip | undefined) ?? { n: 0, mode: 'road' }); }, update(_, dt) { play?.update(dt); } },
  },
});
