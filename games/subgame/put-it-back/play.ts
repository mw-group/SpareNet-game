// One house, or a row of five, seen like a doll's house with its front taken off. The rules are in rules.ts; here is only what one sees and hears.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { AMBER, clamp, CREAM, easeOut, Heap, NAVY, PAPER, SLATE, SOFT, Stage, wrap, Z } from './kit';
import { chestOf, chirps, fishy, hatchAt, house, ladderAt, NIGHTS, nightLimit, rings, starsOf, TALL, twoOf, Visit, WIDE, type Event, type Hand, type Item } from './rules';
import { hear, tune } from './sounds';
import { bestNight, finish, load, once, save, seenHint } from './state';
import { HOUSE } from './words';

export interface What { id: number; bag?: string[]; night?: number; at?: number; time?: number; rest?: Item[]; take?: boolean }
const COLS = 62, MID = -8, X = (x: number): number => MID + (x - WIDE / 2) * COLS;
/** Wall colours, one pair for each floor; every house begins at another one. */
const WALLS = ['#e8a24c', '#4aa39b', '#c9605a', '#7f74c9', '#d97f9c', '#6b9a57', '#4e7fb8', '#b98a5a'];
/** How a floor lies on the screen: feet, height, and the scale of figures. */
export function plan(floors: number): { fp: number; base: number; k: number; Y: (y: number) => number } { const fp = [262, 236, 186, 146, 118][floors - 1], base = [-150, -236, -262, -276, -286][floors - 1]; return { fp: fp, base: base, k: (fp * [0.42, 0.47, 0.53, 0.63, 0.72][floors - 1]) / 112, Y: (y: number): number => base + (y / TALL) * fp }; }

/** Sky, neighbours, the house with its rooms and furniture. Returns the picture of every mark. */
export function build(s: Stage, id: number, marks: Item[], quiet = false): { marks: Map<string, Actor>; sky: Actor; stars: Actor; moon: Actor; sun: Actor; glow: Actor } {
  const c = s.ctx, h = house(id), { fp, base, k, Y } = plan(h.floors), top = Y(h.floors * TALL), wide = WIDE * COLS, r = (n: number): number => { const q = Math.sin(id * 12.9898 + n * 78.233) * 43758.5453; return q - Math.floor(q); };
  const sky = s.box(0, 0, 2600, 1600, '#1c2154', Z.back), stars = s.box(0, 0, 1, 1, '#1c2154', Z.back), glow = c.world.spawn({ x: 620, y: -300, image: ready(c, 'glow'), size: { width: 1500, height: 1200 }, layer: Z.back + 1 }); glow.alpha = 0; (glow as { tint?: string }).tint = '#ff9a6a';
  for (let i = 0; i < 46; i++) { const a = pic(c, 'dot', -640 + r(i) * 1280, 40 + r(i + 90) * 320, Z.back + 1, 0.12 + r(i + 40) * 0.16); a.alpha = 0.7; }
  const moon = pic(c, 'moon', -560, 250, Z.back + 2, 0.8), sun = pic(c, 'sun', 566, -330, Z.back + 2, 1);
  for (let i = 0; i < 9; i++) { const w = 130 + r(i + 7) * 90, tall = 120 + r(i + 17) * 260, x = -640 + i * 160; s.box(x, -360 + tall / 2, w, tall, i % 2 ? '#262c6b' : '#222760', Z.back + 3); for (let j = 0; j < 3; j++) if (r(i * 7 + j) > 0.55) s.box(x - w / 4 + (j % 2) * (w / 2), -360 + tall - 40 - j * 46, 16, 22, '#f0b354', Z.back + 4).alpha = 0.55; }
  s.box(0, -430 + (base + 360 - 10) / 2, 2600, base + 500, '#14163a', Z.far); s.box(0, base - 12, 2600, 24, '#3b8f63', Z.far + 1);
  // The house: a thick outline, a roof, a room for every floor.
  s.box(MID, (top + base) / 2, wide + 34, top - base + 26, '#14163a', Z.far + 1, 6);
  const roof = 46 + (5 - h.floors) * 8; for (let i = 0; i < 6; i++) s.box(MID, top + 14 + i * (roof / 6), wide + 70 - i * 74, roof / 6 + 1, i % 2 ? '#b8483e' : '#d9584a', Z.far + 1); s.box(-300, top + roof * 0.7, 46, 56, '#14163a', Z.far); s.box(-300, top + roof * 0.7 + 2, 36, 48, '#8a5a4e', Z.far + 0.5);
  for (let f = 1; f <= h.floors; f++) {
    const y = Y((f - 1) * TALL), wall = WALLS[(id * 3 + f * 5) % 8], mid = y + fp / 2; s.box(MID, mid + 5, wide, fp - 10, wall, Z.far + 2);
    // Wallpaper: stripes, dots, or boards.
    const kind = (id + f) % 3; if (kind === 0) for (let i = 0; i < 14; i++) s.box(MID - wide / 2 + 31 + i * 62, mid + 5, 24, fp - 10, '#ffffff', Z.far + 2.1).alpha = 0.09; else if (kind === 1) for (let i = 0; i < 28; i++) pic(c, 'dot', MID - wide / 2 + 20 + i * 31, mid + ((i % 3) - 1) * fp * 0.28, Z.far + 2.1, 0.55).alpha = 0.14; else s.box(MID, y + fp * 0.17, wide, fp * 0.28, '#14163a', Z.far + 2.1).alpha = 0.16;
    s.box(MID, y + 6, wide, 4, '#14163a', Z.far + 2.2).alpha = 0.25; s.box(MID, y - 5, wide + 8, 12, '#14163a', Z.far + 3); s.box(MID, y - 3, wide, 5, h.extra.some((e) => e.kind === 'wax' && e.f === f) ? '#ffe39a' : '#a8623c', Z.far + 3.1);
    const lamps = f % 2 ? [3.1, 11.2] : [6.6, 12]; for (const x of lamps) { pic(c, 'light', X(x), y + fp * 0.48, Z.far + 4, (fp / 200) * 0.98); pic(c, 'lampion', X(x), y + fp - 45 * k, Z.far + 5, k); }
    // Things that only stand about, where no mark is.
    const taken = [...marks.filter((i) => i.f === f).map((i) => i.x), ...h.people.filter((p) => p.f === f && p.kind !== 'walk' && p.kind !== 'cat' && p.kind !== 'guard').map((p) => p.x), ladderAt(f), ladderAt(f - 1), hatchAt(f), ...h.extra.filter((e) => e.f === f).map((e) => e.a), ...lamps.map((x) => x + 90)], free = (x: number, d: number): boolean => taken.every((t) => Math.abs(t - x) > d);
    [2, 5, 7.5, 8.6, 11.6].forEach((x, i) => { if (free(x, 1.5)) { const what = ['window', 'sofa', 'leafpot', 'desk', 'barrel', 'frame'][Math.floor(r(f * 9 + i) * 6)], up = what === 'window' || what === 'frame'; pic(c, what, X(x), up ? y + fp * 0.58 : y + (what === 'leafpot' ? 48 : 38) * k * 0.96, Z.far + 5, k * (up ? 0.95 : 1)).alpha = 0.92; taken.push(x); } });
    if (f < h.floors) {
      const lx = X(ladderAt(f)), hx = X(hatchAt(f)), ht = (chestOf(h) / TALL) * fp; c.world.spawn({ x: lx, y: y + fp / 2, image: ready(c, 'ladder'), size: { width: 60 * Math.max(0.8, k), height: fp + 4 }, layer: Z.thing });
      c.world.spawn({ x: hx, y: y + ht / 2, image: ready(c, 'chest'), size: { width: 126, height: ht * 1.05 }, layer: Z.thing }); pic(c, 'hatch', hx, y + fp - 3, Z.thing + 1, 0.9);
    }
  }
  pic(c, 'door', X(WIDE) + 4, base + 82 * k, Z.thing, k * 0.98); if (h.floors > 1) { const y = Y((h.floors - 1) * TALL); pic(c, 'window', X(WIDE) + 6, y + 66 * k, Z.thing, k * 0.95); if (!quiet) { const x0 = X(WIDE) + 8, y0 = y + 72 * k, x1 = 612, y1 = base, a = s.box((x0 + x1) / 2, (y0 + y1) / 2, Math.hypot(x1 - x0, y1 - y0), 3, '#fff1cf', Z.thing - 1); a.angle = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI; for (const [q, color] of [[0.3, '#ff6b4a'], [0.46, '#fff1cf'], [0.62, '#4aa39b']] as const) s.box(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 15, 20, 26, color, Z.thing - 1, 3); } }
  const gather = new Map<string, Actor>();
  for (const i of marks) { const y = Y((i.f - 1) * TALL) + fp * 0.5; pic(c, 'shelf', X(i.x), y - 38 * k * 1.02, Z.thing + 1, k); const a = pic(c, 'm-' + i.what, X(i.x), y, Z.thing + 2, k * 1.12); a.alpha = 0.62; gather.set(i.key, a); }
  return { marks: gather, sky: sky, stars: stars, moon: moon, sun: sun, glow: glow };
}

/** For thumbs: a stick at the lower left and three plates at the right, both beside the house, never on it. */
function thumbs(s: Stage, live: () => boolean): { x: number; y: number; hit(name: string): boolean } {
  const c = s.ctx, SX = -556, SY = -232, R = 78, all: Actor[] = [], out = { x: 0, y: 0, hit: (n: string): boolean => { const v = hits.has(n); hits.delete(n); return v; } }, hits = new Set<string>(); let id = -1;
  const dish = s.dot(SX, SY, 88, NAVY, Z.hud), inner = s.dot(SX, SY, 82, '#2b3170', Z.hud + 0.1), rim = s.dot(SX, SY, 42, NAVY, Z.hud + 1), knob = s.dot(SX, SY, 37, '#7f86c4', Z.hud + 2); all.push(dish, inner, rim, knob); dish.alpha = 0.9;
  const plates = ([['jump', 'jump', -262, '#ffb84d'], ['put', 'put', -126, '#ff6b4a'], ['swap', 'change', 6, '#7f86c4']] as const).map(([n, word, y, color]) => { const a = s.dot(556, y, 64, NAVY, Z.hud), b = s.dot(556, y + 2, 58, color, Z.hud + 1), size = Math.min(34, 100 / Math.max(1, wrap(s.say(word), 30, 400).length * (s.lang === 'en' ? 0.62 : 1))), t = s.text(556, y + 2, s.say(word), size, n === 'swap' ? CREAM : NAVY, Z.hud + 2, { font: 'title' }); all.push(a, b, t); return { n: n, y: y, b: b, t: t, push: 0 }; });
  s.each((dt) => {
    const on = c.input.device === 'touch'; for (const a of all) a.visible = on && live(); if (!on || !live()) { out.x = out.y = 0; id = -1; return; } let held = false;
    for (const p of c.input.pointers) { if (p.pressed) { if (p.x < -430 && p.y < -90) id = p.id; for (const q of plates) if (p.x > 470 && Math.abs(p.y - q.y) < 66) { hits.add(q.n); q.push = 0.14; } } if (p.id === id && p.down) { held = true; const dx = (p.x - SX) / R, dy = (p.y - SY) / R, l = Math.max(1, Math.hypot(dx, dy)); out.x = dx / l; out.y = dy / l; } }
    if (!held) { id = -1; out.x = out.y = 0; } knob.x = rim.x = SX + out.x * 46; knob.y = rim.y = SY + out.y * 46; for (const q of plates) { q.push = Math.max(0, q.push - dt); q.b.y = q.y + (q.push ? -3 : 2); q.t.y = q.b.y; q.b.scaleX = q.b.scaleY = q.push ? 0.94 : 1; }
  });
  return out;
}

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), w = (data ?? { id: 1 }) as What, row = w.night !== undefined, ids = row ? NIGHTS[w.night!] : [w.id], id = row ? ids[w.at ?? 0] : w.id, h = house(id), { fp, k, Y } = plan(h.floors);
  const mine = row ? twoOf(id) : h.items, sort = (list: Item[]): Item[] => (w.bag && w.bag.length === list.length ? w.bag.map((q) => list.find((i) => i.key === q)!).filter(Boolean) : list), bag = w.take ? [] : row ? (w.rest ?? sort(ids.flatMap(twoOf).reverse())) : sort([...h.items]);
  const v = new Visit(h, [...bag], g.skills, row ? nightLimit(w.night!) - (w.time ?? 0) : w.take ? h.limit * 1.4 : h.limit, !!w.take); if (row) (v as { h: unknown }).h = { ...h, items: mine }; const first = id === 1 && !row && !g.best[1] && !w.take;
  ctx.platform.event('level_start', { level: row ? 'night' + (w.night! + 1) : id, take: !!w.take }); ctx.platform.mayLeave(false); s.busy = true;
  const world = build(s, id, mine), order = v.bag.map((i) => i.key), layers = tune(ctx), total = v.bag.length || h.items.length;

  const shine = pic(ctx, 'glow', 0, 0, Z.thing + 1, k * 1.05); (shine as { tint?: string }).tint = '#fff0b0'; shine.alpha = 0;
  // ───────── people ─────────
  const NAP = ['deaf', 'normal', 'light', 'child', 'snore'], bodies = new Map<number, Actor>(), bubbles = new Map<number, Actor>(), looks = (i: number): number => (v.people[i].kind === 'guard' ? 3 : id === 2 || id === 26 ? 0 : id === 23 ? 2 : 1);
  function person(i: number): Actor { const p = v.people[i], y = Y((p.f - 1) * TALL), nap = NAP.includes(p.kind); if (nap) { const a = pic(ctx, `bed-${p.kind}-a`, X(p.x), y + 44 * k * 0.98, Z.water, k); return a; } if (p.kind === 'dog') return pic(ctx, 'dog', X(p.x), y + 34 * k, Z.water + 1, k); if (p.kind === 'cat') return pic(ctx, 'cat-sit', X(p.x), y + 31 * k, Z.water + 1, k); return pic(ctx, `walk${looks(i)}-0`, X(p.x), y + 58 * k, Z.water + 2, k * 1.02); }
  h.people.forEach((_, i) => bodies.set(i, person(i))); for (const n of ['bang', 'z', 'ring', 'dot', 'h-fall', 'h-jump', 'h-give', 'h-freeze', 'h-climb0', 'h-climb1', 'h-tip0', 'h-tip1', 'rabbit', 'dog-bark', 'dog-sleep', 'cat']) ready(ctx, n); for (let i = 0; i < 6; i++) ready(ctx, 'h-walk' + i);
  for (const i of v.bag) ready(ctx, 'i-' + i.what); for (const p of h.people) if (NAP.includes(p.kind)) for (const q of ['b', 'up']) ready(ctx, `bed-${p.kind}-${q}`);

  // ───────── what else is in the house ─────────
  const floorY = (f: number): number => Y((f - 1) * TALL); let lift: Actor | null = null, bob: Actor | null = null; const sheets: Actor[] = [], sensors: Actor[] = [], piles: { a: Actor; e: unknown }[] = [];
  for (const e of h.extra) {
    if (e.kind === 'sheets') for (let x = e.a + 0.9; x < e.b; x += 1.7) sheets.push(pic(ctx, 'sheet', X(x), floorY(e.f) + 72 * k, Z.tree + 6, k)); if (e.kind === 'lamps') sensors.push(pic(ctx, 'sensor', X(e.a), floorY(e.f) + fp - 40 * k, Z.thing + 2, k * 1.1)); if (e.kind === 'lasts') piles.push({ a: pic(ctx, 'lasts', X(e.a), floorY(e.f) + 40 * k, Z.water, k * 0.9), e: e });
    if (e.kind === 'chute') { for (let f = 1; f <= h.floors; f++) pic(ctx, 'chute', X(7), floorY(f) + 30 * k, Z.thing + 1, k); } if (e.kind === 'fake') { const a = pic(ctx, 'scenery', X(e.a), floorY(2) + fp / 2, Z.thing, 1); a.scaleY = fp / 240; }
    if (e.kind === 'strike') { const sc = (fp - 14) / 230; pic(ctx, 'tallclock', X(9.2), floorY(1) + fp / 2 - 6, Z.thing, sc); bob = pic(ctx, 'bob', X(9.2), floorY(1) + fp / 2 + 8, Z.thing + 1, sc); } if (e.kind === 'birds') for (let i = 0; i < 3; i++) pic(ctx, 'bird', X(7.1 + i * 0.8), floorY(2) + fp * 0.62, Z.thing + 2, k); if (e.kind === 'drops') pic(ctx, 'drops', X(12), floorY(3) + 6, Z.thing + 2, k); if (e.kind === 'lift') lift = pic(ctx, 'lift', X(7), 0, Z.water - 1, k * 0.95);
  }

  // ───────── the boy ─────────
  const sack = pic(ctx, 'bag', 0, 0, Z.tree, k), over = pic(ctx, v.bag.length ? 'i-' + v.bag[v.bag.length - 1].what : 'i-kettle', 0, 0, Z.tree - 1, k * 0.8), boy = pic(ctx, 'h-stand', 0, 0, Z.tree + 1, k); let size = 0.4, walk = 0, wasLong = 0;
  const lie = new Map<string, Actor>(); function lying(): void { const now = new Set(v.lying.map((i) => i.key)); for (const [q, a] of lie) if (!now.has(q)) { a.kill(); lie.delete(q); } for (const i of v.lying) if (!lie.has(i.key)) { const stand = w.take; lie.set(i.key, pic(ctx, 'i-' + i.what, X(i.x), stand ? floorY(i.f) + fp * 0.5 : floorY(i.f) + 30 * k, Z.water + 3, k * (stand ? 1.12 : 0.85))); } } lying();

  // ───────── the bag, at the left: the top one large ─────────
  const side = new Heap(), SX = -558; function list(): void {
    side.clear(); const n = v.bag.length, many = Math.min(4, n - 1), tall = 124 + many * 66; if (!n) return; side.add(s.panel(SX, 344 - tall / 2, 124, tall, Z.hud, SLATE));
    [...v.bag].reverse()
      .slice(0, 5).forEach((i, m) => { const y = m ? 250 - m * 64 : 288, a = side.add(pic(ctx, 'i-' + i.what, m ? SX - 14 : SX, y + (m ? 0 : 10), Z.hud + 2, m ? 0.84 : 1.15)); if (m === 0) side.add(s.text(SX + 36, y - 38, String(i.kg), 23, AMBER, Z.hud + 2, { font: 'title' })); else side.add(s.text(SX + 33, y, String(i.kg), 22, CREAM, Z.hud + 2)); s.spot({ x: SX, y: y, w: 124, h: m ? 64 : 100, layer: Z.hud + 1, tag: m ? 'thing' : 'top', alive: () => a.alive, go: () => { if (m) { v.swap(i.key); follow(); } } }); });
    if (n > 5) side.add(s.text(SX, 344 - tall - 20, `+${n - 5}`, 24, CREAM, Z.hud + 2));
  } list();

  // ───────── time: the sky, and a bar of night ─────────
  s.panel(-8, 334, 380, 26, Z.hud, SLATE); const bar = s.box(-8, 334, 364, 14, '#fff1cf', Z.hud + 1, 7), secs = s.text(222, 333, '', 30, CREAM, Z.hud + 1, { font: 'title', room: 70 });
  s.button({ x: 560, y: 312, w: 92, h: 70, label: 'II', size: 26, layer: Z.hud, tag: 'pause', go: rest }); s.onBack = rest;
  const low = [-248, -300, -322, -326, -326][h.floors - 1], tip = new Heap(); let tipLeft = 0, tipText = ''; function hint(t: string, stay = 4): void { tipLeft = stay; if (t === tipText) return; tipText = t; tip.clear(); const q = wrap(t, 30, 860), n = Math.max(...q.split('\n').map((l) => [...l].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.58), 0))) * 30; tip.add(s.panel(MID, low, n + 64, 58, Z.hud + 4, PAPER)); tip.add(s.text(MID, low, q, 30, NAVY, Z.hud + 6, { dark: true })); title.visible = false; }
  const title = s.text(MID, low, row ? `${s.say('night', w.night! + 1)} · ${(w.at ?? 0) + 1}/5` : id < 3 && ctx.input.device !== 'touch' ? s.say(ctx.input.device === 'pad' ? 'pads' : 'keys') : s.line(HOUSE[id - 1].name), 27, CREAM, Z.hud + 1, { font: 'title' });

  let paused = false, ended = false, now = 0, ghost = 0, homeAt = 0;
  async function rest(): Promise<void> {
    if (paused || ended) return; paused = true; ctx.platform.mayLeave(true); layers.soft(true); const a = await s.ask(s.say('rest'), row ? s.say('nights') : s.line(HOUSE[id - 1].name), [s.say('go'), s.say('restart'), s.say('leave')], 0);
    if (a === 1) { again(); return; } if (a === 2) { ctx.goto(row ? 'nights' : 'streets', { id: id }); return; } ctx.platform.mayLeave(false); layers.soft(false); paused = false;
  }
  function again(): void { ctx.goto('play', row ? { id: 0, night: w.night, at: 0, bag: w.at ? undefined : v.started ? order : v.bag.map((i) => i.key) } : { id: id, take: w.take, bag: v.started ? order : v.bag.map((i) => i.key) }); }
  /** Before the first step the order can be changed at leisure; it is what one comes back to. */
  function follow(): void { if (!v.started) order.splice(0, order.length, ...v.bag.map((i) => i.key)); list(); }

  // ───────── rings of sound ─────────
  const keen = Math.min(9, ...h.people.filter((p) => NAP.includes(p.kind)).map((p) => p.hears)); function wave(e: Event): void { if (!e.loud) return; const reach = v.cover || keen > 8 ? 1.2 : 4 * Math.log2(e.loud / keen), rx = Math.max(0.5, reach) * COLS, loud = reach > 0.4 && !v.cover, a = pic(ctx, 'ring', X(e.x), floorY(e.f) + 20, Z.water + 6, 0.01); a.alpha = 0; void s.run(0.45 + rx / 900, (q) => { if (!a.alive) return; const z = (rx * 2 * easeOut(q)) / 244 / 0.01; a.scaleX = z; a.scaleY = Math.min(z, ((fp * 1.5) / 244 / 0.01) * easeOut(q)); a.alpha = (loud ? 0.85 : 0.3) * (1 - q); }).then(() => a.kill()); }
  function puff(x: number, y: number, n: number, color: string[]): void { s.fx.burst({ look: 'soft', count: n, life: [0.35, 0.7], speed: [40, 130], drag: 2, size: [13, 3], color: color, pickColor: true, alpha: [0.9, 0] }, x, y); }
  function bubble(i: number, name: string, span: number): void { bubbles.get(i)?.kill(); const p = v.people[i], a = pic(ctx, name, X(p.x) - (NAP.includes(p.kind) ? 40 * k : 0), floorY(p.f) + 100 * k, Z.effect, Math.max(0.8, k)); bubbles.set(i, a); void s.run(span, (q) => { if (a.alive) { a.scaleX = a.scaleY = Math.min(1, q * 8); a.alpha = Math.min(1, (1 - q) * 5); } }).then(() => a.kill()); }

  function show(e: Event): void {
    wave(e); const x = X(e.x), y = floorY(e.f), at = e.who ?? -1;
    if (e.kind === 'step') hear(ctx, 'step', { volume: Math.min(0.7, 0.1 * e.loud), rate: 1.25 - v.real * 0.022 }); else if (e.kind === 'land') { hear(ctx, 'land', { volume: Math.min(0.9, 0.12 + e.loud * 0.12), rate: 1.3 - v.real * 0.03 }); puff(boy.x, Y(v.y) + 6, Math.min(12, 2 + Math.round(e.loud)), ['#fff1cf', '#e8d3b0']); } else if (e.kind === 'jump') hear(ctx, 'hop', { volume: 0.3, rate: 1.2 - v.real * 0.02 });
    else if (e.kind === 'home') {
      const i = e.item!, m = world.marks.get(i.key)!, a = pic(ctx, 'i-' + i.what, boy.x, boy.y, Z.water + 4, k * 1.12), fx = boy.x, fy = boy.y + 20; void s.run(0.24, (q) => { a.x = fx + (m.x - fx) * q; a.y = fy + (m.y - fy) * q + 24 * Math.sin(q * Math.PI); }).then(() => { m.alpha = 0; puff(m.x, m.y, 9, ['#ffb84d', '#fff1cf']); void s.run(0.3, (q) => { a.scaleX = a.scaleY = 1 + 0.25 * Math.sin(q * Math.PI); }); });
      hear(ctx, 'home', { volume: 0.7, rate: [1, 1.1225, 1.2599, 1.3348, 1.4983, 1.6818, 1.8877, 2, 2.2449, 2.5198][Math.min(9, v.home.length - 1)] }); s.float(m.x, m.y + 40 * k, `−${i.kg}`, 28, AMBER, 0.2); ghost = 0.3; list(); layers.set(v.home.length / Math.max(1, mine.length)); homeAt = now;
      if (v.done) { hint(s.say(v.floor === h.floors && h.floors > 1 ? 'roof' : 'out'), 6); hear(ctx, 'free', { volume: 0.6 }); } else if (first && v.home.length === 1) tipLeft = 0; else if (v.kg <= h.light && wasLong > h.light && h.floors > 1 && once(ctx, g, 'light')) hint(s.say('light'));
    } else if (e.kind === 'put' || e.kind === 'take' || e.kind === 'hoist') { hear(ctx, e.kind === 'take' ? 'pick' : 'down', { volume: 0.5 }); lying(); list(); ghost = 0.25; if (w.take) { const m = world.marks.get(e.item!.key); if (m) m.alpha = 0.8; layers.set(1 - v.bag.length / mine.length); if (v.done) hint(s.say('out'), 5); } }
    else if (e.kind === 'swap') { hear(ctx, 'rustle', { volume: 0.4 }); follow(); } else if (e.kind === 'turn') { hear(ctx, 'mumble', { volume: 0.6, rate: v.people[at].kind === 'child' ? 1.6 : v.people[at].kind === 'light' ? 1.25 : 1 }); s.float(X(v.people[at].x) - 30, floorY(v.people[at].f) + 90 * k, `${Math.max(1, v.people[at].turns || 3)}/3`, 28, '#ffffff', 0.5); }
    else if (e.kind === 'sit') { bubble(at, 'bang', 2.2); hear(ctx, 'sit', { volume: 0.7 }); if (v.people[at].kind !== 'child' && v.people[at].f === v.floor) hint(s.say('still'), 3); } else if (e.kind === 'lie') hear(ctx, 'mumble', { volume: 0.4, rate: 0.8 });
    else if (e.kind === 'bark') { hear(ctx, 'bark', { volume: 0.7 }); bubble(at, 'bang', 0.7); } else if (e.kind === 'meow') { hear(ctx, 'meow', { volume: 0.6 }); bubble(at, 'bang', 0.7); } else if (e.kind === 'clatter') { hear(ctx, 'clatter', { volume: 0.7 }); for (const p of piles) if (v.clatter.includes(p.e as never) && p.a.alive) { const q = pic(ctx, 'lasts-x', p.a.x, y + 14 * k, Z.water, k); q.alpha = 1; p.a.kill(); } }
    else if (e.kind === 'ring' || e.kind === 'chirp' || e.kind === 'chime') { hear(ctx, e.kind, { volume: 0.6 }); s.float(boy.x, boy.y + 60 * k, '♪', 36, AMBER, 0.2); } else if (e.kind === 'lamp') { hear(ctx, 'lamp', { volume: 0.5 }); void x; } else if (e.kind === 'cover') hear(ctx, h.id === 27 ? 'strike' : h.id === 22 ? 'snore' : 'lift', { volume: 0.55 }); else if (e.kind === 'wind') hear(ctx, 'wind', { volume: 0.5 }); else if (e.kind === 'nurse') { bodies.set(v.people.length - 1, person(v.people.length - 1)); hear(ctx, 'door', { volume: 0.7 }); }
    else if (e.kind === 'shadow') { const a = pic(ctx, 'rabbit', X(e.x) + 70, y + fp * 0.55, Z.water + 5, k * 1.1); hear(ctx, 'pick', { volume: 0.5, rate: 1.5 }); void s.run(4.6, (q) => { a.alpha = Math.min(1, q * 8, (1 - q) * 8); a.angle = Math.sin(q * 30) * 7; }).then(() => a.kill()); } else if (e.kind === 'slide') hear(ctx, 'slide', { volume: 0.7 });
  }

  const pad = thumbs(s, () => !paused && !ended); let lastX = 0; const hand = (): Hand => { const I = ctx.input, m = I.stick('walk'), busy = s.deep > 0 || paused; if (busy) return { x: 0, y: 0, jump: false, put: false, swap: false, tip: false }; const x = m.x || pad.x, y = m.y || pad.y; return { x: Math.abs(x) > 0.12 ? x : 0, y: Math.abs(y) > Math.abs(x) * 0.8 ? y : 0, jump: I.pressed('jump') || pad.hit('jump'), put: I.pressed('put') || pad.hit('put'), swap: I.pressed('swap') || pad.hit('swap'), tip: I.down('tip') }; };
  s.each((dt) => {
    now += dt; if (tipLeft > 0 && (tipLeft -= dt) <= 0) { tip.clear(); tipText = ''; title.visible = true; } if (paused) return; dt = Math.min(dt, 0.05); if (!ended) wasLong = v.kg;
    if (!ended) { const q = hand(); for (let left = dt; left > 0.0001; left -= 1 / 60) { v.step(Math.min(left, 1 / 60), q); for (const e of [...v.events]) show(e); q.jump = q.put = q.swap = false; if (v.end) break; } if (v.end) { ended = true; void close(); } }
    // The night: from deep blue to the red of the morning in the last ten seconds.
    const left = Math.max(0, v.left), dawn = clamp(1 - left / 11, 0, 1); world.glow.alpha = dawn * 0.85; world.sun.y = -330 + dawn * 170; world.moon.y = 250 - (v.t / v.limit) * 90; world.moon.alpha = 1 - dawn * 0.8; bar.scaleX = Math.max(0.01, left / v.limit); bar.x = -8 - 182 * (1 - bar.scaleX); secs.setText(String(Math.ceil(left)));
    // The boy and what is on his back.
    const kg = v.real, moving = Math.abs(v.vx) > 0.35, long = 0.34 + Math.min(1, kg / 21) * 0.86; size += (long * (1 + (ghost > 0 ? Math.sin(ghost * 14) * 0.12 : 0)) - size) * Math.min(1, dt * 9); ghost = Math.max(0, ghost - dt); const gx = X(v.x), gy = Y(v.y), stoop = Math.min(1, kg / 20); walk += Math.abs(v.vx) * dt * 1.7;
    const looked = v.people.some((p) => p.f === v.floor && (p.up > 0 || p.look > 0)), face = v.busy > 0.1 ? 'h-give' : v.on === 'ladder' ? (Math.floor(v.y * 2.4) % 2 ? 'h-climb0' : 'h-climb1') : v.on === 'air' || v.on === 'chute' ? (v.vy > 0 ? 'h-jump' : 'h-fall') : moving ? (v.tipping ? 'h-tip' + (Math.floor(walk * 1.4) % 2) : 'h-walk' + (Math.floor(walk * 1.6) % 6)) : looked && v.frozen > 0.1 ? 'h-freeze' : 'h-stand';
    boy.setImage(ready(ctx, face)); const flip = v.dir; boy.scaleX = flip; boy.x = gx; boy.y = gy + 60 * k + (moving && v.on === 'floor' ? Math.abs(Math.sin(walk * 1.7)) * 3 : 0); boy.angle = v.on === 'floor' ? -flip * stoop * 9 : 0; sack.visible = v.bag.length > 0; sack.x = gx - flip * (17 + size * 26) * k; sack.y = gy + (54 + size * 16) * k - stoop * 3; sack.scaleX = flip * size * 1.25; sack.scaleY = size * 1.25; sack.angle = Math.sin(walk * 1.7) * 3 * (moving ? 1 : 0.2); const t = v.bag[v.bag.length - 1]; over.visible = !!t; if (t) { over.setImage(ready(ctx, 'i-' + t.what)); over.x = sack.x + flip * 13 * k * size; over.y = sack.y + (34 * size + 24) * k; over.angle = -flip * 10; }
    if (v.hidden) for (const a of sheets) a.alpha = 0.72; else for (const a of sheets) a.alpha = 1;
    // Only the mark of the thing on top shines.
    shine.alpha = 0; for (const i of mine) { const a = world.marks.get(i.key)!; if (v.home.includes(i) || (w.take && v.lying.some((q) => q.key === i.key))) { if (w.take) a.alpha = 0; continue; } const on = !w.take && t && t.key === i.key; a.alpha = on ? 0.9 + 0.1 * Math.sin(now * 3) : 0.55; if (on) { shine.x = a.x; shine.y = a.y; shine.alpha = 0.62 + 0.14 * Math.sin(now * 3); } a.scaleX = a.scaleY = on ? 1.08 + 0.05 * Math.sin(now * 3) : 0.92; }
    v.people.forEach((p, i) => {
      const a = bodies.get(i); if (!a) return; if (NAP.includes(p.kind)) { a.setImage(ready(ctx, `bed-${p.kind}-${p.up > 0 ? 'up' : p.turns % 2 || (p.busy > 0 && p.busy < 0.8 && p.turns) ? 'b' : 'a'}`)); a.scaleY = 1 + Math.sin(now * (v.snoring(p) ? 5 : 1.8) + i) * 0.012; if (p.up <= 0 && Math.floor((now + i * 0.7) / (v.snoring(p) ? 0.8 : 2)) !== Math.floor((now - dt + i * 0.7) / (v.snoring(p) ? 0.8 : 2)) && (p.kind !== 'snore' || v.snoring(p))) { const z = pic(ctx, 'z', a.x - 36 * k, a.y + 30 * k, Z.effect, 0.8 * k * (v.snoring(p) ? 1.4 : 1)); void s.run(1.6, (q) => { z.x += dt * 16; z.y += dt * 30; z.alpha = 1 - q; }).then(() => z.kill()); } }
      else if (p.kind === 'dog') { a.setImage(ready(ctx, p.asleep ? 'dog-sleep' : p.barks > 0.5 ? 'dog-bark' : 'dog')); a.scaleX = p.dir; } else if (p.kind === 'cat') { a.setImage(ready(ctx, p.asleep ? 'cat-sit' : 'cat')); a.x = X(p.x); a.scaleX = p.dir; }
      else { a.x = X(p.x); a.scaleX = p.dir; a.setImage(ready(ctx, `walk${looks(i)}-${p.wait > 0 ? 0 : Math.floor(now * 6) % 4}`)); let q = bubbles.get(100 + i); if (!q) { q = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 5 * COLS, height: 62 * k, color: '#ffe39a', radius: 8 }, layer: Z.water - 2 }); bubbles.set(100 + i, q); } q.x = a.x + p.dir * 2.5 * COLS; q.y = floorY(p.f) + 40 * k; q.alpha = p.kind === 'guard' && v.bag.some((b) => b.what === 'painting') ? 0 : p.look ? 0.42 : 0.2; if (q.x + 2.5 * COLS > X(WIDE) || q.x - 2.5 * COLS < X(0)) { const l = Math.max(X(0), q.x - 2.5 * COLS), r = Math.min(X(WIDE), q.x + 2.5 * COLS); q.x = (l + r) / 2; q.scaleX = Math.max(0.01, (r - l) / (5 * COLS)); } else q.scaleX = 1; }
    });
    if (lift) { lift.x = X(7); lift.y = Y(v.liftY) + 68 * k; } if (bob) bob.angle = Math.sin(now * 3) * 7; sensors.forEach((a, i) => a.setImage(ready(ctx, v.lamps[i] > 0 ? 'sensor-on' : 'sensor')));
    // Words only when they help.
    if (ended) return; if (!v.started) { if (once(ctx, g, 'plan' + Math.min(id, 3)) || id < 4) hint(s.say(id === 1 || w.take ? (w.take ? 'asnote' : 'mark') : id === 2 ? 'plan' : 'pick'), 1); } else if (first && now - homeAt > 1.5 && v.home.length < 1) hint(s.say('mark'), 1); if (v.floor < h.floors && v.kg > h.light && h.floors > 1 && v.on === 'floor' && Math.abs(v.x - hatchAt(v.floor)) < 0.6 && lastX > 1 && seenHint(g, 'heavy')) hint(s.say('heavy'), 3); lastX = Math.abs(v.x - hatchAt(v.floor)) < 0.6 ? lastX + dt * 3 : 0;
  });

  // ───────── how it ends ─────────
  async function close(): Promise<void> {
    const end = v.end!; ctx.platform.mayLeave(true); layers.stop(); tip.clear(); ctx.platform.event(end === 'home' ? 'level_end' : 'game_over', { level: row ? 'night' : id, end: end, left: Math.round(v.left) });
    if (end === 'home') {
      // Down the washing line, or out of the door.
      const x0 = boy.x, y0 = boy.y, high = v.floor > 1; hear(ctx, high ? 'slide' : 'door', { volume: 0.6 }); sack.visible = over.visible = v.bag.length > 0; void s.run(high ? 0.9 : 0.45, (q) => { boy.x = x0 + 190 * q; boy.y = high ? y0 + (Y(0) + 40 - y0) * q * q : y0; }); await s.wait(high ? 0.9 : 0.5);
      if (row) { const at = (w.at ?? 0) + 1; if (at < 5) { ctx.goto('play', { id: 0, night: w.night, at: at, time: (w.time ?? 0) + v.t, rest: v.bag }); return; } const t = (w.time ?? 0) + v.t; ctx.platform.rank.submit(Math.round((nightLimit(w.night!) - t) * 10), 'night' + (w.night! + 1)); bestNight(ctx, g, w.night!, t); ctx.goto('morning', { night: w.night, time: t }); return; }
      const won = w.take ? null : finish(ctx, g, id, starsOf(v), v.left); ctx.goto('morning', { id: id, take: w.take, stars: starsOf(v), left: v.left, won: won }); return;
    }
    hear(ctx, end === 'dawn' ? 'rooster' : end === 'broken' ? 'smash' : 'caught', { volume: 0.7 }); if (end === 'seen') { boy.setImage(ready(ctx, 'h-freeze')); bubble(v.caught, 'bang', 1.2); } if (end === 'broken') { puff(boy.x, boy.y - 30 * k, 18, ['#bfe6f0', '#ffffff', '#4f7fe0']); } if (end === 'dawn') { const a = pic(ctx, 'rooster', 470, -520, Z.effect + 2, 1.9); void s.run(0.4, (q) => { a.y = -520 + 320 * easeOut(q); }); }
    if (v.home.length && !row && !w.take) { g.coins += 3; save(ctx); } g.tries++; const p = s.panel(0, 0, 640, 132, Z.effect + 1, PAPER), t = s.sign(0, v.home.length && !row && !w.take ? 18 : 0, s.say(end), s.lang === 'en' ? 44 : 50, NAVY, Z.effect + 3); if (v.home.length && !row && !w.take) { pic(ctx, 'sleep', -34, -38, Z.effect + 3, 0.62); s.text(24, -38, '+3', 28, SOFT, Z.effect + 3, { font: 'title' }); }
    p.scaleX = p.scaleY = t.scaleX = t.scaleY = 0.6; void s.run(0.2, (q) => { p.scaleX = p.scaleY = t.scaleX = t.scaleY = 0.6 + 0.4 * easeOut(q); }); const go = (): void => again(); await s.wait(0.45); s.onGround = go; s.onBack = go; let waited = 0; s.each((dt) => { waited += dt; if (waited > 1.15 || ctx.input.pressed('jump') || ctx.input.pressed('put')) { waited = -99; go(); } });
  }
  // Only so that an automatic playtest can follow.
  ctx.world.spawn({ x: 0, y: 0, tags: ['visit'] }).state.v = v; ctx.world.spawn({ x: 0, y: 0, tags: ['hero'], update: (a) => { a.x = boy.x; a.y = boy.y; } }); void total; void chirps; void fishy; void rings;
}
