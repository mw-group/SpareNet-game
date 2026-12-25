// The menus: title, the list of jobs, free flight, how to fly.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import type { PlaneId, V3 } from './flight';
import { COLORS, ENAMEL, has } from './look';
import { Trip, type JobInfo, type MissionDef, type Sky } from './missions';
import { langOf, onChart, rect, write } from './panel';
import { Pilot } from './pilot';
import { View } from './view';
import { HOW, LANDING, PLACE, PLANE, SKY, TEXT, keyed, type Words } from './words';
import { field, FIELDS, type FieldId } from './world';
import { hear } from './sounds';

// ───────── What is remembered ─────────

export interface Free { plane: PlaneId; place: FieldId; sky: Sky; air: boolean }
export const saved = (ctx: Ctx) => ({
  stars: ctx.save.get<Record<string, number>>('salt.stars', {}),
  easy: ctx.save.get<boolean>('salt.easy', true),
  flip: ctx.save.get<boolean>('salt.flip', false),
  gold: ctx.save.get<number[]>('salt.gold', []),
  free: ctx.save.get<Free>('salt.free', { plane: 'clover', place: 'anchor', sky: 'noon', air: false }),
});
// The jobs, which of them are open and the best points are the platform's; the stars are kept here.
export const jobCount = (ctx: Ctx): number => ctx.content.count('jobs');
export const jobInfo = (ctx: Ctx, n: number): JobInfo => ctx.content.info<JobInfo>('jobs', n)!;
const starsOf = (ctx: Ctx, stars: Record<string, number>, n: number): number => (ctx.content.won('jobs', n) ? stars[jobInfo(ctx, n).id] ?? 1 : 0);

let starting = false;
async function start(ctx: Ctx, what: () => Promise<unknown>): Promise<void> {
  if (starting) return;
  starting = true;
  try { ctx.goto('play', await what()); } finally { starting = false; }
}
/** What the scene of the flight is given. */
export interface Order { job?: { n: number; def: MissionDef }; free?: Free; balloons?: V3[] }
/** Fetches job `n`, counted from 0, and flies it. */
export const flyJob = (ctx: Ctx, n: number): void => void start(ctx, async (): Promise<Order> => ({ job: { n, def: await ctx.content.get<MissionDef>('jobs', n) } }));
export const flyFree = (ctx: Ctx, free: Free): void => void start(ctx, async (): Promise<Order> => {
  const balloons: V3[] = [];
  for (let i = 0; i < ctx.content.count('balloons'); i++) balloons.push(await ctx.content.get<V3>('balloons', i));
  return { free, balloons };
});

// ───────── Menus with keys ─────────

export interface Item { x: number; y: number; w: number; h: number; act(): void }

/** Lets arrows and buttons walk through what can also be tapped. */
export class Focus {
  private at = 0;
  private was = { x: 0, y: 0 };
  private frame: Actor[] = [];
  private used = false;
  constructor(private ctx: Ctx, private items: Item[], private layer = 140) {}
  private show(): void {
    this.frame.forEach((a) => a.kill()); this.frame = [];
    const i = this.items[this.at];
    if (!i || !this.used) return;
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) this.frame.push(rect(this.ctx, i.x + sx * (i.w / 2 - 5), i.y + sy * (i.h / 2 + 3), 22, 5, COLORS.gold, this.layer, 2), rect(this.ctx, i.x + sx * (i.w / 2 + 3), i.y + sy * (i.h / 2 - 5), 5, 22, COLORS.gold, this.layer, 2));
  }
  start(n: number): void { this.at = n; }
  end(): void { this.frame.forEach((a) => a.kill()); this.frame = []; }
  update(): void {
    const i = this.ctx.input;
    let x = 0, y = 0;
    for (const n of ['fly', 'power']) { const s = i.stick(n); if (Math.abs(s.x) > 0.5) x = Math.sign(s.x); if (Math.abs(s.y) > 0.5) y = Math.sign(s.y); }
    const dx = x !== this.was.x ? x : 0, dy = y !== this.was.y ? y : 0;
    this.was = { x, y };
    if (dx || dy) {
      if (!this.used) { this.used = true; this.show(); return; }
      const from = this.items[this.at];
      let best = -1, cost = 1e9;
      this.items.forEach((q, n) => {
        const a = (q.x - from.x) * dx + (q.y - from.y) * dy, b = Math.abs((q.x - from.x) * dy) + Math.abs((q.y - from.y) * dx);
        if (n !== this.at && a > 8 && a + b * 2 < cost) { cost = a + b * 2; best = n; }
      });
      if (best >= 0) { this.at = best; hear(this.ctx, 'tap', { volume: 0.25, rate: 1.3 }); this.show(); }
    }
    if (i.pressed('ok') || i.pressed('drop') || i.pressed('gasUp')) {
      // Enter means the first button at once; the flying buttons may still be held from before and only show the frame.
      if (!this.used && !i.pressed('ok')) { this.used = true; this.show(); return; }
      this.items[this.at]?.act();
    }
  }
}

/** A button for the finger and for the keys. */
export function choice(ctx: Ctx, items: Item[], x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string, layer = 110): ReturnType<ReturnType<typeof skin>['button']> {
  items.push({ x, y, w, h, act: () => { hear(ctx, 'tap', { volume: 0.5 }); act(); } });
  return skin(ctx, ENAMEL).button({ x, y, width: w, height: h, label, style, layer, onTap: act });
}
export function star(ctx: Ctx, x: number, y: number, size: number, lit: boolean, layer = 121): Actor {
  if (has('star')) { const a = ctx.world.spawn({ x, y, image: 'star', size: { width: size, height: size }, layer }); a.alpha = lit ? 1 : 0.22; return a; }
  return write(ctx, x, y, '★', size, { font: 'text', color: lit ? '#f0a92c' : '#c9c2ae', layer });
}
/** A choice of two or more small keys, one of them pressed. */
function keys<T>(ctx: Ctx, items: Item[], x: number, y: number, w: number, list: [T, Words][], now: T, pick: (v: T) => void, h = 36, layer = 110): void {
  const lang = langOf(ctx), step = w + 8, x0 = x - ((list.length - 1) * step) / 2;
  list.forEach(([v, word], i) => choice(ctx, items, x0 + i * step, y, w, h, word[lang], () => pick(v), v === now ? 'picked' : 'pick', layer));
}
export { keys };

// ───────── The world behind the menus ─────────

/** Seven rings round the home island, again and again; nobody sees them. */
const ROUND: MissionDef = {
  id: 'round', plane: 'clover', weather: { sky: 'noon', wind: { from: 60, speed: 1, rough: 0.05 } }, start: { at: [-1500, 130, -800], heading: 90, speed: 44 }, par: 1,
  steps: [{ kind: 'rings', r: 120, tip: 'rings', at: Array.from({ length: 700 }, (_, i) => ([[-200, 120, -900], [1100, 110, -800], [1900, 130, 200], [1500, 190, 1300], [100, 250, 1700], [-1500, 200, 1100], [-1800, 140, -100]] as [number, number, number][])[i % 7]) }],
};
let back: { view: View; trip: Trip; pilot: Pilot; rest: number } | null = null;
let focus: Focus | null = null;
function world(ctx: Ctx, sky: Sky, plane: PlaneId = 'clover'): void {
  const trip = new Trip({ ...ROUND, plane, weather: { ...ROUND.weather, sky } }, plane, { ...ROUND.weather, sky }), view = new View(ctx, trip, false);
  view.look = 'tour';
  // The rings of the round are only for the pilot.
  view.showRings(false);
  back = { view, trip, pilot: new Pilot(), rest: 0 };
}
function tour(dt: number): void {
  focus?.update();
  if (!back) return;
  const b = back;
  b.rest = Math.min(b.rest + dt, 4 / 60);
  while (b.rest >= 1 / 60) { b.rest -= 1 / 60; b.trip.tick(b.pilot.hands(b.trip)); b.trip.news.length = 0; b.view.after(); }
  b.view.draw(b.rest * 60, dt);
}
const away = (): void => { back = null; focus = null; };

export const title: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const lang = langOf(ctx), items: Item[] = [], me = saved(ctx);
    ctx.audio.music('club', { volume: 0.5 });
    const hour = new Date().getHours();
    world(ctx, hour < 5 || hour > 20 ? 'dusk' : hour < 9 ? 'morning' : hour < 17 ? 'noon' : 'evening', (['clover', 'pepper', 'clover', 'walnut'] as const)[ctx.random.int(0, 3)]);
    const left = -268;
    if (has('badge')) ctx.world.spawn({ x: left, y: 196, image: 'badge', size: { width: 150, height: 102 }, layer: 110 });
    write(ctx, left, has('badge') ? 112 : 150, TEXT.title[lang], lang === 'en' ? 42 : lang === 'ja' ? 40 : 62, { font: 'title', color: COLORS.cream, outline: { color: '#173850', width: 9 }, shadow: { color: '#0a1a2866', dy: -5, blur: 4 }, width: 420 });
    write(ctx, left, has('badge') ? 62 : 98, TEXT.sub[lang], 18, { font: 'text', color: COLORS.cream, outline: { color: '#173850', width: 4 }, width: 400 });
    choice(ctx, items, left, 4, 300, 64, TEXT.jobs[lang], () => ctx.goto('jobs'), 'primary');
    choice(ctx, items, left, -72, 300, 56, TEXT.free[lang], () => ctx.goto('free'));
    choice(ctx, items, left, -138, 300, 50, TEXT.help[lang], () => ctx.goto('help'));
    let n = 0;
    for (let i = 0; i < jobCount(ctx); i++) n += starsOf(ctx, me.stars, i);
    if (n || me.gold.length) {
      skin(ctx, ENAMEL).panel({ x: left, y: -206, width: 300, height: 40, style: 'glass', layer: 109 });
      star(ctx, left - 112, -206, 25, true); write(ctx, left - 60, -206, `${n} / ${jobCount(ctx) * 3}`, 20, { color: COLORS.cream, font: 'num' });
      ctx.world.spawn({ x: left + 34, y: -206, shape: { kind: 'circle', radius: 9, color: '#ffc83a' }, layer: 121 }); write(ctx, left + 90, -206, `${me.gold.length} / ${ctx.content.count('balloons')}`, 20, { color: COLORS.cream, font: 'num' });
    }
    focus = new Focus(ctx, items);
  },
  update(_ctx, dt) { tour(dt); },
  leave: away,
};

/** Counts the visits: what comes in after the player has gone on must not be drawn any more. */
let page = 0;
export const jobs: SceneDef = {
  controls: 'none',
  async enter(ctx, data) {
    const lang = langOf(ctx), items: Item[] = [], me = saved(ctx), s = skin(ctx, ENAMEL);
    ctx.audio.music('club', { volume: 0.5 });
    const all = Array.from({ length: jobCount(ctx) }, (_, i) => jobInfo(ctx, i)), firstNew = all.findIndex((_, i) => ctx.content.open('jobs', i) && !ctx.content.won('jobs', i));
    const now = Math.max(0, typeof data === 'object' && data && 'n' in data ? (data as { n: number }).n : firstNew), m = all[now], free = ctx.content.open('jobs', now);
    world(ctx, 'morning');
    rect(ctx, 0, 0, 1400, 900, '#173850', 90).alpha = 0.5;
    write(ctx, -250, 236, TEXT.jobs[lang], 32, { color: COLORS.cream, outline: { color: '#173850', width: 5 } });
    choice(ctx, items, 408, 236, 120, 42, TEXT.back[lang], () => ctx.goto('title'), 'small');
    all.forEach((q, i) => {
      const x = -400 + (i % 3) * 150, y = 160 - Math.floor(i / 3) * 104, ok = ctx.content.open('jobs', i), got = starsOf(ctx, me.stars, i);
      choice(ctx, items, x, y, 142, 96, '', () => { if (i === now && ok) flyJob(ctx, i); else ctx.goto('jobs', { n: i }); }, i === now ? 'picked' : 'pick');
      write(ctx, x, y + 26, String(i + 1), 19, { font: 'num', color: ok ? COLORS.red : COLORS.pale, layer: 121 }).alpha = ok ? 1 : 0.5;
      write(ctx, x, y - 1, q.name[lang], lang === 'en' ? 16 : 17, { layer: 121, width: 136 }).alpha = ok ? 1 : 0.45;
      for (let k = 0; k < 3; k++) star(ctx, x - 24 + k * 24, y - 28, 19, k < got);
    });
    // The chosen one on its sheet, with the way drawn on the chart.
    s.panel({ x: 262, y: -26, width: 420, height: 452, layer: 100 });
    write(ctx, 262, 172, m.name[lang], 28, { layer: 121, width: 380 });
    const w = 330, h = (w * 9800) / 13600, cy = 28;
    if (has('paper')) ctx.world.spawn({ x: 262, y: cy, image: 'paper', size: { width: w + 14, height: h + 10 }, layer: 111 });
    else rect(ctx, 262, cy, w + 14, h + 10, '#fffaf0', 111, 6);
    ctx.world.spawn({ x: 262, y: cy, image: 'chart', size: { width: w, height: h }, layer: 112 });
    const best = ctx.content.best('jobs', now);
    write(ctx, 262, -156, `${PLANE[m.plane].name[lang]} · ${SKY[m.sky][lang]} · ${TEXT.par[lang]} ${m.par}${TEXT.seconds[lang]}${best ? ` · ${TEXT.best[lang]} ${best}` : ''}`, 16, { font: 'text', layer: 121, width: 384 });
    if (free) choice(ctx, items, 262, -206, 250, 58, TEXT.go[lang], () => flyJob(ctx, now), 'primary'); else write(ctx, 262, -118, TEXT.locked[lang], 18, { font: 'text', color: COLORS.pale, width: 372, layer: 121 });
    focus = new Focus(ctx, items); focus.start(free ? items.length - 1 : 0);
    if (!free) return;
    // The way and what the job is about come with the job; one that is not open yet shows the empty chart.
    const mine = ++page, def = await ctx.content.get<MissionDef>('jobs', now);
    if (mine !== page) return;
    write(ctx, 262, -118, def.note![lang], 18, { font: 'text', color: COLORS.pale, width: 372, layer: 121 });
    const from = 'at' in def.start ? def.start.at : ((f) => [f.x, 0, f.z])(field(def.start.field)), way: number[][] = [from];
    for (const q of def.steps) { if (q.kind === 'rings') way.push(...q.at); if (q.kind === 'land') { const f = field(q.field); way.push([f.x, 0, f.z]); } if (q.kind === 'drop') way.push([q.x, 0, q.z]); }
    const p = way.map((q) => { const [x, y] = onChart(q[0], q[2], w); return [262 + x, cy + y]; });
    p.forEach(([x, y], i) => {
      const [a, b] = p[i - 1] ?? [x, y], n = Math.floor(Math.hypot(x - a, y - b) / 11);
      for (let k = 1; k < n; k++) ctx.world.spawn({ x: a + ((x - a) * k) / n, y: b + ((y - b) * k) / n, shape: { kind: 'circle', radius: 2, color: '#b4432c' }, layer: 113 });
      ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: i === 0 ? 7 : 4.5, color: i === 0 ? '#24506e' : COLORS.red }, layer: 114 });
    });
  },
  update(_ctx, dt) { tour(dt); },
  leave() { page++; away(); },
};

export const free: SceneDef = {
  controls: 'none',
  enter(ctx, data) {
    const lang = langOf(ctx), items: Item[] = [], me = saved(ctx), s = skin(ctx, ENAMEL), now = me.free;
    ctx.audio.music('club', { volume: 0.5 });
    world(ctx, now.sky, now.plane);
    s.panel({ x: -210, y: -8, width: 500, height: 472, layer: 100 });
    write(ctx, -210, 192, TEXT.free[lang], 28, { layer: 121 });
    const set = (c: Partial<Free>) => { ctx.save.set('salt.free', { ...now, ...c }); ctx.goto('free', { from: true }); };
    keys(ctx, items, -210, 142, 142, (['clover', 'walnut', 'pepper'] as const).map((p) => [p, PLANE[p].name] as [PlaneId, Words]), now.plane, (plane) => set({ plane }), 44);
    write(ctx, -210, 104, PLANE[now.plane].note[lang], 17, { font: 'text', color: COLORS.pale, layer: 121, width: 450 });
    const places = FIELDS.map((f) => [f.id, PLACE[f.id]] as [FieldId, Words]);
    keys(ctx, items, -210, 62, 142, places.slice(0, 3), now.place, (place) => set({ place }), 38);
    keys(ctx, items, -210, 18, 142, places.slice(3), now.place, (place) => set({ place }), 38);
    const skies = (['morning', 'noon', 'evening', 'dusk', 'night', 'rain', 'storm'] as const).map((v) => [v, SKY[v]] as [Sky, Words]);
    keys(ctx, items, -210, -38, 102, skies.slice(0, 4), now.sky, (sky) => set({ sky }), 38);
    keys(ctx, items, -210, -82, 102, skies.slice(4), now.sky, (sky) => set({ sky }), 38);
    keys(ctx, items, -210, -138, 208, [[false, TEXT.onGround], [true, TEXT.inAir]], now.air, (air) => set({ air }), 38);
    choice(ctx, items, -290, -198, 280, 58, TEXT.go[lang], () => flyFree(ctx, now), 'primary');
    choice(ctx, items, -60, -198, 150, 50, TEXT.back[lang], () => ctx.goto('title'));
    focus = new Focus(ctx, items); focus.start(items.length - 2);
    void data;
  },
  update(_ctx, dt) { tour(dt); },
  leave: away,
};

export const help: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const lang = langOf(ctx), items: Item[] = [], s = skin(ctx, ENAMEL), me = saved(ctx);
    world(ctx, 'evening', 'pepper');
    rect(ctx, 0, 0, 1400, 900, '#173850', 90).alpha = 0.35;
    s.panel({ x: 0, y: 0, width: 860, height: 508, layer: 100 });
    write(ctx, 0, 216, TEXT.help[lang], 30, { layer: 121 });
    HOW.forEach(([k, v], i) => {
      const y = 168 - i * 38;
      s.panel({ x: -290, y, width: 212, height: 32, style: 'plate', layer: 110 });
      write(ctx, -290, y, k[lang], 16, { font: 'text', color: COLORS.cream, layer: 121 });
      write(ctx, -170, y, keyed(v, lang, me.flip, ctx.input.device), 18, { font: 'text', align: 'left', layer: 121 });
    });
    LANDING.forEach((v, i) => write(ctx, -396, -76 - i * 30, keyed(v, lang, me.flip, ctx.input.device), 18, { font: 'text', align: 'left', color: '#8c2f1c', layer: 121 }));
    const again = (): void => ctx.goto('help');
    keys(ctx, items, -238, -178, 156, [[true, TEXT.easy], [false, TEXT.real]], me.easy, (v) => { ctx.save.set('salt.easy', v); again(); }, 38);
    keys(ctx, items, 98, -178, 156, [[false, TEXT.upClimb], [true, TEXT.upDive]], me.flip, (v) => { ctx.save.set('salt.flip', v); again(); }, 38);
    write(ctx, -238, -214, (me.easy ? TEXT.easyNote : TEXT.realNote)[lang], 15, { font: 'text', color: COLORS.pale, layer: 121, width: 380 });
    choice(ctx, items, 332, -196, 150, 50, TEXT.back[lang], () => ctx.goto('title'), 'primary');
    focus = new Focus(ctx, items); focus.start(items.length - 1);
  },
  update(_ctx, dt) { tour(dt); },
  leave: away,
};
