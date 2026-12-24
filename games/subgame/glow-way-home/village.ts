// Front page, the village with its fifteen lamps, the stall, the deep well, the help, the end.
import type { Actor } from '../../../engine/api/core';
import { fold, type Btn, type Stage } from './kit';
import { TINTS, today } from './play';
import { CAVES, gearOf, WARES } from './rules';
import { hear, music } from './sounds';
import { Girl, isDone, isOpen, lamps, load, store } from './view';
import { CAVE, END, HELP } from './words';

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'cave', 0.42);
  // She runs home for ever along a line that somebody has poured: herself.
  const RY = 40, way = (p: number): number => Math.sin(p * 0.9) * 150 + Math.sin(p * 0.37 + 1) * 70, floors = [0, 1, 2].map(() => s.pic('floor', 0, 0, -20, { alpha: 0.2 }));
  const grains = Array.from({ length: 66 }, () => s.pic('grain-' + saved.tint, 0, 0, 4)); const ring = s.pic('ring', 0, RY, -4, { w: 420 }), girl = new Girl(s, 20);
  let pos = 0;
  s.each((dt) => {
    if (s.layers > 1) return; pos += Math.min(dt, 0.1) * 0.62;
    floors.forEach((a, i) => { a.y = ((((pos * 330 + i * 660) % 1980) + 1980 + 990) % 1980) - 990; });
    grains.forEach((a, i) => { const q = Math.floor(pos * 16) - 32 + i, p = q / 16; a.x = way(p) + Math.sin(q * 7.3) * 8; a.y = RY - (p - pos) * 330; a.alpha = 0.75 + 0.25 * Math.sin(s.now * 2 + q); });
    const x = way(pos); ring.x = x; girl.pose(x, RY + 26, 1.75, pos * 2.4, { front: true, mood: '', lamp: false, fill: 0, lean: Math.cos(pos * 0.9) * 0.6, basket: true });
  });
  const tall = s.lang > 0, big = tall ? 128 : 112;
  s.keep(ctx.world.spawn({ x: 0, y: 470, layer: 36, shape: { kind: 'rect', width: 760, height: tall ? 390 : 380, color: '#0a1428' } })).alpha = 0.82;
  if (tall) s.say('title').split('\n').forEach((t, i) => s.sign(t, 0, 540 - i * 138, s.lang === 1 && i ? 118 : big, { layer: 40, color: i ? TINTS[saved.tint] : '#fff0cf' }));
  else { s.sign('Glow Way', 0, 540, big, { layer: 40, color: TINTS[saved.tint] }); s.sign('Home', 0, 416, big, { layer: 40 }); }
  s.text(s.say('sub'), 0, 308, 33, { layer: 40, color: '#ffd277', fit: 660 });
  s.button({ x: 0, y: -398, w: 420, h: 128, label: s.say('go'), id: 'go', size: 56, go: () => { if (!saved.best.length) ctx.goto('play', { cave: 0 }); else ctx.goto('village', {}); } });
  s.button({ x: 0, y: -528, w: 340, h: 92, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, go: () => helpSheet(s) });
  s.focus('go');
}

export function helpSheet(s: Stage): void {
  const o = s.open({ w: 690, h: 1200, back: () => o.close() });
  s.sign(s.say('help'), 0, 535, 50, { layer: 43 });
  const pics: [string, number][] = [['lantern-off', 66], ['bag-3', 72], ['m-save', 74], ['arrow', 84], ['cloth', 88], ['crack-short', 92], ['front-oops', 60]];
  HELP.forEach((l, i) => { const y = 432 - i * 137; s.face('card', 0, y, 640, 128, 2); s.pic(pics[i][0], -260, y, 43, { w: pics[i][1] }); s.text(fold(l[s.lang], 26, 480), -200, y, 26, { align: 'left', layer: 43 }); });
  s.button({ x: 0, y: -538, w: 320, h: 90, label: s.say('close'), id: 'close', size: 36, go: () => o.close() }); s.focus('close');
}

export function stallSheet(s: Stage, after: () => void): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 680, h: 1090, back: () => { o.close(); after(); } });
  s.sign(s.say('stall'), -290, 470, 56, { align: 'left', layer: 43 }); s.text(s.say('stallSub'), -290, 408, 28, { align: 'left', layer: 43, color: '#b9d3dd' });
  s.pic('i-ore', 170, 460, 43, { w: 66 }); s.text(String(saved.coins), 212, 460, 46, { align: 'left', layer: 43, color: '#ffb648' });
  s.pic('aunt', 220, 296, 43, { w: 190 });
  const next = WARES.find((w) => !saved.own.includes(w.id));
  if (next) {
    s.pic('i-' + next.id, -170, 270, 43, { w: 190 }); s.sign(s.say(next.id), 0, 130, 50, { layer: 43, fit: 600 }); s.text(fold(s.say(next.id + 'Do'), 31, 590), 0, 58, 31, { layer: 43 });
    s.button({ x: 0, y: -60, w: 400, h: 116, label: `${s.say('buy')}   ${next.price}`, id: 'buy', size: 46, quiet: true, off: saved.coins < next.price, go: () => { saved.coins -= next.price; saved.own.push(next.id); store(ctx, saved); hear(ctx, 'coin'); o.close(); stallSheet(s, after); } });
    const then = WARES[WARES.indexOf(next) + 1]; if (then) s.text(s.say('after', s.say(then.id)) + `  ${then.price}`, 0, -152, 28, { layer: 43, color: '#b9d3dd', fit: 600 });
  } else s.text(fold(s.say('soldOut'), 36, 380), -120, 270, 36, { layer: 43 });
  if (saved.own.length) { s.text(s.say('have'), -290, -214, 28, { align: 'left', layer: 43, color: '#b9d3dd' }); saved.own.forEach((id, i) => { const x = -249 + (i % 4) * 166, y = -290 - Math.floor(i / 4) * 104; s.face('card', x, y, 150, 94, 2); s.pic('i-' + id, x, y, 43, { w: 80 }); }); }
  s.button({ x: 0, y: -486, w: 320, h: 84, label: s.say('close'), kind: 'quiet', id: 'close', size: 34, go: () => { o.close(); after(); } });
  s.focus(next && saved.coins >= next.price ? 'buy' : 'close');
}

function wellSheet(s: Stage, after: () => void): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 670, h: 930, back: () => { o.close(); after(); } }), gear = gearOf(saved.own);
  const t = saved.trip;
  s.sign(s.say('well'), 0, 392, 58, { layer: 43 }); s.pic('i-well', -170, 246, 43, { w: 190 }); s.pic('bar', 150, 250, 43, { w: 190 });
  s.text(fold(s.say('wellSub', gear.refill), 30, 590), 0, 84, 30, { layer: 43 });
  if (saved.wellBest) s.text(s.say('wellBest', saved.wellBest), 0, -8, 34, { layer: 43, color: '#ffb648' });
  if (saved.shards) { s.text(s.say('tint'), -290, -88, 29, { align: 'left', layer: 43, color: '#b9d3dd' }); const n = Math.min(3, 1 + saved.shards); for (let i = 0; i < n; i++) s.button({ x: 60 + i * 112, y: -88, w: 98, h: 92, icon: 'i-tint-' + i, kind: saved.tint === i ? 'main' : 'quiet', id: 'tint' + i, size: 58, go: () => { saved.tint = i; store(ctx, saved); o.close(); wellSheet(s, after); } }); }
  if (t) {
    s.button({ x: 0, y: -212, w: 460, h: 112, label: `${s.say('down')}  ${t.floor}`, id: 'go', size: 42, go: () => ctx.goto('play', { cave: 14, well: true }) });
    s.button({ x: 0, y: -324, w: 460, h: 88, label: `${s.say('up')}  +${t.ore}`, kind: 'quiet', id: 'up', size: 33, go: () => { saved.coins += t.ore; saved.trip = null; store(ctx, saved); hear(ctx, 'coin'); o.close(); after(); } });
  } else s.button({ x: 0, y: -240, w: 420, h: 120, label: s.say('go'), id: 'go', size: 52, go: () => { saved.trip = { day: today(), floor: 1, ore: 0, powder: 12 + gear.powder, hits: 0 }; store(ctx, saved); ctx.goto('play', { cave: 14, well: true }); } });
  s.button({ x: 0, y: -412, w: 300, h: 78, label: s.say('close'), kind: 'quiet', id: 'close', size: 32, go: () => { o.close(); after(); } }); s.focus('go');
}

const COLS = [-225, 0, 225], HX = (i: number): number => { const r = Math.floor(i / 3), c = i % 3; return COLS[r % 2 ? 2 - c : c]; }, HY = (i: number): number => -196 + Math.floor(i / 3) * 157;
/** The fifteen homes, from the door of the cave at the bottom upward, turning at every end like a stair. */
function homes(s: Stage, on: (i: number) => boolean): Actor[][] {
  s.pic('floor', 0, 330, -20, { alpha: 0.75 }); s.pic('floor', 0, -330, -20, { alpha: 0.75 });
  return CAVES.map((_, i) => { const x = HX(i), y = HY(i), lit = on(i), a = [s.pic(lit ? 'burrow-on' : 'burrow-off', x, y, 2, { w: 188 })]; if (lit) { a.push(s.pic('folk-' + i, x - 4, y + 4, 3, { w: 76 }), s.pic('lamp-on', x + 74, y - 18, 4, { w: 62 })); } return a; });
}

export function village(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? {}) as { at?: number }, saved = load(ctx); music(ctx, 'cave', 0.38);
  let at = d.at ?? saved.at; while (at > 0 && !isOpen(saved, at)) at--; if (d.at === undefined || isDone(saved, at)) { const k = CAVES.findIndex((_, i) => !isDone(saved, i)); if (k >= 0 && isOpen(saved, k)) at = k; }
  homes(s, (i) => isDone(saved, i));
  CAVES.forEach((_, i) => {
    const x = HX(i), y = HY(i), open = isOpen(saved, i);
    if (!isDone(saved, i)) { const t = s.sign(String(i + 1), x - 2, y + 4, 46, { font: 'body', layer: 4, color: open ? '#fff0cf' : '#7fa7bd' }); t.alpha = open ? 1 : 0.75; if (open) s.pic('warm', x, y, 1, { w: 330 }); }
    else { if (saved.clean[i]) s.pic('m-clean', x - 76, y - 46, 5, { w: 44 }); if (saved.saved[i]) s.pic('m-save', x - 76, y + 2, 5, { w: 44 }); }
  });
  s.face('tag', 78, 582, 540, 84, 8); s.text(s.say('lampsOn', lamps(saved)), -170, 582, 32, { align: 'left', layer: 9, fit: 300 }); s.pic('i-ore', 214, 584, 9, { w: 56 }); s.text(String(saved.coins), 250, 582, 38, { align: 'left', layer: 9, color: '#ffb648' });
  s.button({ x: -290, y: 582, w: 100, h: 88, icon: 'i-back', kind: 'round', id: 'title', go: () => ctx.goto('title') });
  s.face('sheet', 0, -466, 700, 330, 8);
  const again = (): void => ctx.goto('village', { at });
  const can = WARES.find((w) => !saved.own.includes(w.id)), rich = !!can && saved.coins >= can.price;
  const st = s.button({ x: -238, y: -560, w: 186, h: 104, label: undefined, icon: 'i-stall', kind: rich ? 'main' : 'quiet', id: 'stall', size: 70, go: () => stallSheet(s, again) }); void st;
  if (saved.ended) s.button({ x: 238, y: -560, w: 186, h: 104, icon: 'i-well', kind: saved.trip ? 'main' : 'quiet', id: 'well', size: 70, go: () => wellSheet(s, again) });
  let card: Actor[] = []; const ring = [0, 1].map((k) => s.keep(ctx.world.spawn({ x: 0, y: 0, layer: k ? 1.5 : 1.4, shape: { kind: 'rect', width: k ? 196 : 204, height: k ? 148 : 156, color: k ? '#0a1428' : '#ffb648', radius: 30 } })));
  const bits: Btn[] = [];
  const show = (): void => {
    for (const a of card) a.kill(); for (const b of bits.splice(0)) b.remove(); const c = CAVES[at], gear = gearOf(saved.own); for (const r of ring) { r.x = HX(at); r.y = HY(at); }
    card = [s.sign(`${at + 1}  ${CAVE[at][s.lang]}`, 0, -354, 46, { font: s.lang === 2 ? 'sign' : 'body', layer: 10, fit: 620 })];
    ([[s.say('places'), String(c.places.length)], [s.say('powder'), String(c.powder + gear.powder)], [s.say('asked'), (saved.best[at] ? `${saved.best[at]} / ` : '') + c.need]] as [string, string][]).forEach(([a, b], k) => { card.push(s.text(a, -210 + k * 210, -410, 27, { layer: 10, color: '#b9d3dd', fit: 200 }), s.text(b, -210 + k * 210, -454, 40, { layer: 10, color: k === 1 ? TINTS[saved.tint] : k === 2 ? '#ffb648' : '#fff0cf' })); });
    bits.push(s.button({ x: saved.ended ? 0 : 98, y: -556, w: saved.ended ? 270 : 440, h: 118, label: s.say('go'), id: 'go', size: 50, go: () => { saved.at = at; store(ctx, saved); ctx.goto('play', { cave: at }); } }));
  };
  show();
  const pick = (i: number): void => { if (i < 0 || i > 14) return; if (!isOpen(saved, i)) { hear(ctx, 'nope'); return; } if (i !== at) { at = i; hear(ctx, 'move'); show(); } s.focus('go'); };
  s.scope.free = (kind, x, y) => { if (kind !== 'down') return; const i = CAVES.findIndex((_, k) => Math.abs(x - HX(k)) < 106 && Math.abs(y - HY(k)) < 78); if (i >= 0) pick(i); };
  s.scope.keys = (dx, dy) => { if (s.scope.at?.id !== 'go') return false; if (dy > 0) { pick(Math.min(at + 3, 14)); return true; } if (dy < 0 && at >= 3) { pick(at - 3); return true; } if (dx) { const r = Math.floor(at / 3) % 2 ? -dx : dx; if (isOpen(saved, at + r) && at + r >= 0 && at + r < 15) { pick(at + r); return true; } } return false; };
  s.scope.back = () => ctx.goto('title'); s.focus('go');
}

/** The heart is home: the lamps go on one after the other until nobody looks down any more. */
export function finale(s: Stage): void {
  const { ctx } = s; music(ctx, 'cave', 0.5);
  homes(s, () => false); const heart = s.pic('heart', 0, -560, 30, { w: 210 }), girl = new Girl(s, 28), halo = s.pic('warm', 0, -500, 1, { w: 500 });
  s.each(() => { girl.pose(0, -560 + 0, 1.5, 0, { front: true, mood: '-glad', lamp: false, fill: 0, still: true, basket: false }); const z = 1 + 0.04 * Math.sin(s.now * 2.4); heart.scaleX = heart.scaleY = z; });
  const go = async (): Promise<void> => {
    await s.wait(0.8); await s.run(1.6, (k) => { heart.y = -560 + 700 * k; heart.x = 0; halo.y = heart.y; halo.scaleX = halo.scaleY = 1 + k * 2; });
    for (let i = 0; i < 15; i++) { const x = HX(i), y = HY(i); s.pic('burrow-on', x, y, 4, { w: 188 }); s.pic('folk-' + i, x - 4, y + 4, 5, { w: 76 }); s.pic('lamp-on', x + 74, y - 18, 6, { w: 62 }); hear(ctx, 'lamp', { volume: 0.5, rate: 0.85 + i * 0.03 }); s.fx.burst({ look: 'soft', count: 10, life: [0.7, 1.3], speed: [30, 120], angle: 90, spread: 220, size: [24, 6], color: ['#ffb648', '#fff0cf'], pickColor: true, alpha: [0.9, 0] }, x, y); await s.wait(0.24); }
    await s.run(1, (k) => { heart.y = 140 + 440 * k; halo.y = heart.y; heart.alpha = 1; heart.scaleX = 1; });
    s.face('tag', 0, -330, 660, 100, 40); s.sign(END[s.lang], 0, -330, s.lang ? 50 : 46, { layer: 41, color: '#fff0cf', fit: 620 }); hear(ctx, 'home');
    await s.wait(1.6); s.text(fold(s.say('wellOpen'), 30, 600), 0, -414, 30, { layer: 41, color: '#ffd277' });
    s.button({ x: 230, y: -556, w: 230, h: 110, label: s.say('village'), id: 'v', size: 40, go: () => ctx.goto('village', { at: 14 }) }); s.focus('v');
  };
  void go(); s.scope.back = () => ctx.goto('village', { at: 14 });
}
