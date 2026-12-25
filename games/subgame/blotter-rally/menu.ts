// The menus: title, choice of road and riders, how to ride.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { stage3d } from '../../../engine/api/stage3d';
import { CAST, type RiderId } from './cast';
import { AIR, COLORS, has } from './look';
import { kept, type Setup } from './play';
import { Rival, STRENGTH } from './rival';
import { KARTS, Race, TICK } from './rules';
import type { Thing } from './rules';
import { fetchTrack, ORDER, track, type TrackId } from './tracks';
import { clock, langOf, LIGHT, Page, rect, write } from './ui';
import { fetchLand, Figure, landHere, View } from './view';
import { held, HOW, KART_NAMES, TEXT, THING_HOW, THING_NAMES, TRACKS } from './words';

let page: Page | null = null;
let back: { race: Race; view: View; rivals: Rival[]; rest: number } | null = null;
/** Counts the visits to the title, so that a road that comes late is not shown on another page. */
let visits = 0;

export const title: SceneDef = {
  controls: 'none',
  async enter(ctx) {
    const l = langOf(ctx), visit = ++visits, id = ctx.random.pick((['mat', 'books', 'atlas', 'paint'] as TrackId[]).filter(landHere)), cast: RiderId[] = ctx.random.shuffle(CAST.map((c) => c.id)).slice(0, 4);
    ctx.audio.music('drawer', { volume: 0.5 });
    // The first road and the numbers come from the platform; whatever is opened from here finds the numbers there.
    await fetchTrack(ctx, id);
    if (visit !== visits) return;
    const p = (page = new Page(ctx));
    // Behind the title four of them race by themselves.
    const race = new Race(track(id), cast.map((c) => CAST.find((q) => q.id === c)!.kart));
    race.time = 0.02;
    const rivals = cast.map((_, i) => new Rival(race, i, 2, i + 3));
    for (let i = 0; i < 60 * 9; i++) race.step(rivals.map((r) => r.hands()));
    const view = new View(ctx, race, id, cast, [3]); view.jump();
    back = { race, view, rivals, rest: 0 };
    p.add(rect(ctx, -262, 0, 440, 700, '#1a2036', 60)).alpha = 0.34;
    const x = -262, size = l === 'en' ? 54 : l === 'ja' ? 46 : 72;
    if (has('emblem')) p.picture(x, 214, 'emblem', 180, 90);
    p.text(x, 132, TEXT.title[l], size, { font: 'title', color: COLORS.cream, outline: { color: '#26304a', width: 10 }, shadow: { color: '#0a1d2466', dy: -5, blur: 4 } });
    p.text(x, 82, TEXT.sub[l], 15, { ...LIGHT, font: 'text', width: 420 });
    p.button(x, 24, 300, 62, TEXT.alone[l], () => ctx.goto('setup', 'one'), 'primary');
    // A phone has room for one pair of hands: two on one screen need a keyboard or a gamepad.
    const two = ctx.input.device !== 'touch' || ctx.input.pads > 0, y = two ? -114 : -48;
    if (two) p.button(x, -48, 300, 54, TEXT.two[l], () => ctx.goto('setup', 'two'));
    p.button(x, y, 300, 54, TEXT.online[l], () => ctx.goto('lobby'));
    p.button(x, y - 64, 220, 44, TEXT.help[l], () => ctx.goto('help'), 'small');
    if (net(ctx).invited && !net(ctx).room) ctx.time.after(0.05, () => ctx.goto('lobby'));
  },
  update(_ctx, dt) {
    page?.focus.update();
    if (!back) return;
    back.rest = Math.min(back.rest + dt, 5 * TICK);
    while (back.rest >= TICK) { back.rest -= TICK; back.race.step(back.rivals.map((r) => r.hands())); back.view.after(); back.race.riders.forEach((r) => { if (r.time) { r.time = 0; r.lap = 1; } }); }
    back.view.draw(back.rest / TICK, dt);
  },
  leave() { back = null; page = null; visits++; },
};

/** The corner of the desk where drivers are chosen. */
export class Yard {
  private stage; private figures: (Figure | null)[] = []; private ids: string[] = []; private t = 0;
  constructor(ctx: Ctx, private spots: { x: number; z: number }[], private aim: { x: number; y: number; z: number; far: number }) {
    const s = (this.stage = stage3d(ctx, { sky: { top: '#8fc3dc', horizon: '#fbeed2', bottom: '#e9cfa6' }, light: { dir: [0.5, -0.7, 0.5], sun: 0.4, ambient: 0.74 } }));
    s.model('yard', [{ kind: 'cylinder', radius: 60, height: 0.1, sides: 40, color: '#dcb27c', at: [0, -0.12, 0] }], 'shine');
    s.model('round', [{ kind: 'cylinder', radius: 1.62, height: 0.06, sides: 40, color: '#3f7fc4', at: [0, -0.035, 0] }, { kind: 'cylinder', radius: 1.5, height: 0.06, sides: 40, color: '#fffaf0', at: [0, -0.03, 0] }], 'shine');
    spots.forEach((p) => s.add('round', p));
    // A corner of the desk behind them.
    s.model('corner', ([['bookpile', -9, 27, 160], ['jar', 6, 26, 20], ['mug', 17, 24, 30], ['die', -1, 9, 25], ['die2', 1.6, 10.6, 70], ['pin', 4.6, 8, 0], ['bookrow', 24, 44, 190], ['eraser', 7.6, 11, 60], ['clip', -4, 7.5, 100], ['plant', -24, 40, 0]] as [string, number, number, number][]).map(([name, x, z, ry]) => ({ kind: 'glb', name, at: [x, -0.06, z], turn: [0, ry, 0], bright: true })));
    s.add('corner', { x: spots[0].x });
    s.view.fov = 34;
  }
  set(n: number, id: RiderId | null): void {
    if (this.ids[n] === (id ?? '')) return;
    this.ids[n] = id ?? ''; this.figures[n]?.remove(); this.figures[n] = id ? new Figure(this.stage, id) : null;
  }
  spot(n: number, up: number): { x: number; y: number } | null { return this.stage.toScreen(this.spots[n].x, up, this.spots[n].z); }
  cheer(n: number): void { this.figures[n]?.cheer(); }
  update(dt: number): void {
    this.t += dt;
    this.figures.forEach((f, n) => f?.idle(this.spots[n].x, this.spots[n].z, 205 + n * 8 + Math.sin(this.t * 0.35 + n) * 26));
    this.stage.view.look({ x: this.aim.x, y: this.aim.y + 0.9, z: this.aim.z - this.aim.far }, this.aim);
  }
}

let yard: Yard | null = null;
interface Choice { track: TrackId; tour: boolean; riders: [RiderId, RiderId] }
export const choiceOf = (ctx: Ctx): Choice => ctx.save.get<Choice>('blot.choice', { track: 'mat', tour: false, riders: ['stub', 'gomu'] });

/** The six roads as cards; also used in the online room. */
export function cards(ctx: Ctx, p: Page, x0: number, y0: number, w: number, now: TrackId | null, pick: ((t: TrackId) => void) | null): void {
  const l = langOf(ctx), k = kept(ctx), h = w * 0.72;
  ORDER.forEach((id, i) => {
    const x = x0 + (i % 3) * (w + 10), y = y0 - Math.floor(i / 3) * (h + 10), on = id === now;
    if (pick) p.button(x, y, w, h, '', () => pick(id), on ? 'cardOn' : 'card'); else p.plate(x, y, w, h, on ? 'rowMe' : 'row', 2);
    const iw = w - 10, ih = iw * 0.555;
    if (has(`post_${id}`)) p.picture(x, y + h / 2 - 5 - ih / 2, `post_${id}`, iw, ih);
    else { const m = AIR[id].mood; p.add(rect(ctx, x, y + h / 2 - 5 - ih / 2, iw, ih, m.sky.horizon, p.layer + 4, 6)); p.picture(x, y + h / 2 - 5 - ih / 2, `map-${id}`, ih, ih, 6); }
    p.text(x, y - h / 2 + 14, TRACKS[id][l], l === 'en' ? 13 : 15, { width: w });
    if (k.best[id]) { p.add(rect(ctx, x + iw / 2 - 33, y + h / 2 - 15, 62, 17, '#26304ac0', p.layer + 8, 5)); p.text(x + iw / 2 - 33, y + h / 2 - 15, clock(k.best[id]), 11, { font: 'text', color: COLORS.cream }); }
  });
}
/** The rider under an x position: arrows, name, bike and its three strengths. */
export function rider(ctx: Ctx, p: Page, x: number, y: number, w: number, id: RiderId, pick: (id: RiderId) => void, taken: RiderId[] = []): void {
  const l = langOf(ctx), at = CAST.findIndex((c) => c.id === id), c = CAST[at], b = KARTS[c.kart];
  const go = (by: number): void => { let n = at; do { n = (n + by + CAST.length) % CAST.length; } while (taken.includes(CAST[n].id)); pick(CAST[n].id); };
  p.plate(x, y - 34, w, 128, 'glass');
  p.text(x, y + 10, c.name[l], 25, LIGHT);
  p.button(x - w / 2 + 26, y + 10, 42, 40, '<', () => go(-1), 'dot'); p.button(x + w / 2 - 26, y + 10, 42, 40, '>', () => go(1), 'dot');
  p.text(x, y - 20, w < 250 ? c.ride[l] : `${c.ride[l]} · ${KART_NAMES[c.kart][l]}`, w < 250 ? 15 : 13, { ...LIGHT, font: 'text', color: '#ffe3ad', width: w - 16 });
  const bars: [string, number][] = [[TEXT.speed[l], (b.top - 26.2) / 1.8], [TEXT.push[l], (b.push - 11) / 8.5], [TEXT.hold[l], (b.weight - 0.5) / 1]];
  bars.forEach(([name, v], i) => { const by = y - 44 - i * 17, len = w * 0.46; p.text(x - w * 0.16, by, name, 12, { ...LIGHT, font: 'text', align: 'right', width: 120 }); p.add(rect(ctx, x - w * 0.12 + len / 2, by, len, 7, '#1a2036', p.layer + 8, 3)); const n = len * Math.max(0.12, Math.min(1, v)); p.add(rect(ctx, x - w * 0.12 + n / 2, by, n, 7, COLORS.gold, p.layer + 9, 3)); });
}

export const setup: SceneDef = {
  controls: 'none',
  enter(ctx, data) {
    const mode = data === 'two' ? 'two' : 'one', two = mode === 'two', l = langOf(ctx);
    ctx.audio.music('drawer', { volume: 0.5 });
    yard = new Yard(ctx, two ? [{ x: 0, z: 0 }, { x: 2.5, z: 0 }] : [{ x: 0, z: 0 }], two ? { x: -2.1, y: 0.3, z: 0, far: 11.5 } : { x: -1.95, y: 0.42, z: 0, far: 9 });
    const build = (again?: { at: number; used: boolean }): void => {
      page?.clear();
      const p = (page = new Page(ctx)), c = choiceOf(ctx), aid = ctx.save.get<boolean>('blot.aid', true);
      void fetchLand(ctx, c.tour ? ORDER[0] : c.track);
      const set = (more: Partial<Choice>): void => { const s = p.focus.state; ctx.save.set('blot.choice', { ...choiceOf(ctx), ...more }); build(s); };
      yard!.set(0, c.riders[0]); if (two) yard!.set(1, c.riders[1]);
      p.add(rect(ctx, -218, 0, 540, 700, '#3a4668', 60)).alpha = 0.88;
      p.text(-468, 236, TEXT[two ? 'two' : 'alone'][l], 28, { ...LIGHT, align: 'left' });
      p.keys(-85, 236, 104, [[false, TEXT.single[l]], [true, TEXT.tour[l]]], c.tour, (tour) => set({ tour }), 36);
      if (c.tour) {
        ORDER.forEach((id, i) => { const y = 162 - i * 48; p.plate(-222, y, 480, 42, 'row', 2); p.text(-440, y, String(i + 1), 20, { color: COLORS.orange }); p.text(-410, y, TRACKS[id][l], 18, { align: 'left' }); p.picture(-20, y, `map-${id}`, 36, 36, 12); });
        p.text(-222, -226, TEXT.tourNote[l], 14, { ...LIGHT, font: 'text' });
      } else cards(ctx, p, -394, 128, 164, c.track, (t) => set({ track: t }));
      p.text(-468, -140, TEXT.aid[l], l === 'en' ? 13 : 16, { ...LIGHT, align: 'left' }); p.keys(-259, -140, 100, [[true, TEXT.on[l]], [false, TEXT.off[l]]], aid, (on) => { ctx.save.set('blot.aid', on); set({}); });
      p.text(-222, -184, TEXT.aidNote[l], 12, { ...LIGHT, font: 'text' });
      if (two) { rider(ctx, p, 162, -84, 200, c.riders[0], (id) => set({ riders: [id, c.riders[1]] }), [c.riders[1]]); rider(ctx, p, 372, -84, 200, c.riders[1], (id) => set({ riders: [c.riders[0], id] }), [c.riders[0]]); p.text(162, 178, `${TEXT.p1[l]}  A D · Space · E`, 15, { ...LIGHT, font: 'text' }); p.text(372, 178, `${TEXT.p2[l]}  ← → · Shift · Ctrl`, 15, { ...LIGHT, font: 'text' }); }
      else rider(ctx, p, 264, -96, 380, c.riders[0], (id) => set({ riders: [id, c.riders[1] === id ? c.riders[0] : c.riders[1]] }));
      p.button(408, 236, 110, 42, TEXT.back[l], () => ctx.goto('title'), 'small');
      const start = p.items.length;
      p.button(264, -226, 250, 60, TEXT.start[l], () => ctx.goto('race', first(ctx, mode)), 'primary');
      p.focus.start(again?.at ?? start, again?.used);
    };
    build();
  },
  update(_ctx, dt) { page?.focus.update(); yard?.update(dt); },
  leave() { page = null; yard = null; },
};
function first(ctx: Ctx, mode: 'one' | 'two'): Setup {
  const c = choiceOf(ctx), aid = ctx.save.get<boolean>('blot.aid', true), people = mode === 'two' ? c.riders : [c.riders[0]], all = mode === 'two' ? 6 : 8;
  const others = ctx.random.shuffle(CAST.map((q) => q.id).filter((q) => !people.includes(q))).slice(0, all - people.length), riders = [...others, ...people];
  // People begin at the back: there is something to overtake.
  return { mode, track: c.tour ? ORDER[0] : c.track, riders, mine: people.map((_, i) => others.length + i), level: STRENGTH, aid, ...(c.tour ? { tour: { points: riders.map(() => 0) } } : {}) };
}

export const help: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const l = langOf(ctx);
    const build = (things: boolean, again?: { at: number; used: boolean }): void => {
      page?.clear();
      const p = (page = new Page(ctx)), say = (text: string): string => held(text, l, ctx.input.device);
      p.add(rect(ctx, 0, 0, 1500, 900, '#3a4668', 60));
      p.text(-448, 232, TEXT.help[l], l === 'en' ? 28 : 32, { ...LIGHT, align: 'left' });
      p.keys(-80, 232, 150, [[false, TEXT.driving[l]], [true, TEXT.things[l]]], things, (on) => build(on, p.focus.state), 42);
      p.button(408, 232, 110, 42, TEXT.back[l], () => ctx.goto('title'), 'small');
      if (!things) HOW.forEach(([head, text], i) => { const y = 152 - i * 86; p.plate(0, y, 900, 78); p.text(-424, y, head[l], 23, { align: 'left', width: 180, color: COLORS.orange }); p.text(-236, y, say(text[l]), 17, { font: 'text', align: 'left', width: 650 }); });
      else (Object.keys(THING_HOW) as Thing[]).forEach((id, i) => {
        const x = i % 2 ? 228 : -228, y = 142 - Math.floor(i / 2) * 100;
        p.plate(x, y, 444, 90); p.picture(x - 174, y, `t_${id}`, 66, 66, 6);
        p.text(x - 128, y + 22, THING_NAMES[id][l], 19, { align: 'left', width: 330, color: COLORS.orange });
        p.text(x - 128, y - 12, say(THING_HOW[id][l]), 15, { font: 'text', align: 'left', width: 336 });
      });
      p.focus.start(again?.at ?? 0, again?.used);
    };
    build(false);
  },
  update() { page?.focus.update(); },
  leave() { page = null; },
};
