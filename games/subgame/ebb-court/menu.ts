// The menus: title, choice of place and players, how to play.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import type { Stage3D } from '../../../engine/api/stage3d';
import { Bot, type Level } from './bot';
import { CAST } from './cast';
import { COLORS, has, ORDER, PLACE, type PlaceId } from './look';
import { Match, TICK } from './match';
import type { Setup } from './play';
import { langOf, LIGHT, Page, rect, type Item } from './ui';
import { Figure, scenery, Tide, View } from './view';
import { HOW, PLACES, TEXT } from './words';

let page: Page | null = null;
let back: { match: Match; view: View; bots: Bot[]; rest: number } | null = null;

export const title: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const l = langOf(ctx), p = (page = new Page(ctx)), place = ctx.random.pick(ORDER), next = (): number => ctx.random.next();
    ctx.audio.music('beach', { volume: 0.5 });
    // Behind the title four of them play by themselves.
    const match = new Match(99, 0, next), who = ctx.random.shuffle([0, 1, 2, 3, 4, 5]).slice(0, 4), bots = who.map((_, i) => new Bot(match, i, 1, next));
    back = { match, bots, view: new View(ctx, match, place, who, [], false), rest: 0 };
    p.add(rect(ctx, -262, 0, 440, 700, '#14244a', 60)).alpha = 0.42;
    const x = -262, size = l === 'en' ? 66 : l === 'ja' ? 54 : 80;
    if (has('emblem')) p.picture(x, 212, 'emblem', 190, 95);
    p.text(x, 136, TEXT.title[l], size, { color: COLORS.cream, outline: { color: COLORS.ink, width: 10 }, shadow: { color: '#14204466', dy: -5, blur: 4 } });
    p.text(x, 84, TEXT.sub[l], 16, { ...LIGHT, font: 'text', width: 420 });
    p.button(x, 24, 300, 62, TEXT.one[l], () => ctx.goto('setup', 'one'), 'primary');
    p.button(x, -48, 300, 54, TEXT.two[l], () => ctx.goto('setup', 'two'));
    p.button(x, -114, 300, 54, TEXT.online[l], () => ctx.goto('lobby'));
    p.button(x, -178, 220, 46, TEXT.help[l], () => ctx.goto('help'), 'small');
    if (net(ctx).invited && !net(ctx).room) ctx.time.after(0.05, () => ctx.goto('lobby'));
  },
  update(_ctx, dt) {
    page?.focus.update();
    if (!back) return;
    back.rest = Math.min(back.rest + dt, 5 * TICK);
    while (back.rest >= TICK) { back.rest -= TICK; back.match.update(TICK, back.bots.map((b) => b.hands(TICK))); for (const e of back.match.news.splice(0)) back.view.tell(e); }
    back.view.draw(dt, true);
  },
  leave() { back = null; page = null; },
};

/** The beach where players are chosen: they stand on the sand of the chosen place. */
export class Yard {
  readonly stage: Stage3D; private men: (Figure | null)[] = []; private ids: string[] = []; private tide: Tide;
  constructor(ctx: Ctx, place: PlaceId, private spots: { x: number; z: number }[], private aim: { x: number; y: number; far: number }) {
    this.stage = scenery(ctx, place); this.tide = new Tide(this.stage, place); this.stage.view.fov = 30;
  }
  set(n: number, who: number | null, team: number): void {
    const id = who === null ? '' : who + '/' + team;
    if (this.ids[n] === id) return;
    this.ids[n] = id; this.men[n]?.remove(); this.men[n] = null;
    if (who === null) return;
    const f = (this.men[n] = new Figure(this.stage, who, team)); f.at(this.spots[n].x, 0, this.spots[n].z); f.look(180 + (team ? -14 : 14), true);
  }
  glad(n: number): void { this.men[n]?.act('glad', 0, 1.2); }
  spot(n: number, y: number): { x: number; y: number } | null { return this.stage.toScreen(this.spots[n].x, y, this.spots[n].z); }
  update(dt: number): void {
    this.tide.update(dt); this.men.forEach((m) => { m?.rest('idle'); m?.update(dt); });
    this.stage.view.look({ x: this.aim.x, y: this.aim.y + 1.1, z: -this.aim.far }, { x: this.aim.x, y: this.aim.y, z: 0 });
  }
}

export interface Choice { place: PlaceId; level: Level; goal: number; together: boolean; who: number[] }
const FIRST: Choice = { place: 'bank', level: 0, goal: 7, together: false, who: [0, 3, 2, 4] };
export const choiceOf = (ctx: Ctx): Choice => ({ ...FIRST, ...ctx.save.get<Partial<Choice>>('ebb.choice', {}) });
export const keepChoice = (ctx: Ctx, more: Partial<Choice>): void => ctx.save.set('ebb.choice', { ...choiceOf(ctx), ...more });

/** The three places as cards; also used in the online room. */
export function places(ctx: Ctx, p: Page, x0: number, y: number, w: number, now: PlaceId, pick: ((t: PlaceId) => void) | null): void {
  const l = langOf(ctx), h = w * 0.74;
  ORDER.forEach((id, i) => {
    const x = x0 + (i - 1) * (w + 12), on = id === now, iw = w - 12, ih = h - 34, sky = PLACE[id];
    if (pick) p.button(x, y, w, h, '', () => pick(id), on ? 'cardOn' : 'card'); else p.plate(x, y, w, h, on ? 'rowMe' : 'row', 2);
    if (has('post_' + id)) p.picture(x, y + 13, 'post_' + id, iw, ih);
    else { p.add(rect(ctx, x, y + 13 + ih * 0.2, iw, ih * 0.6, sky.mood.sky.top, p.layer + 4)); p.add(rect(ctx, x, y + 13 - ih * 0.18, iw, ih * 0.2, sky.sea, p.layer + 5)); p.add(rect(ctx, x, y + 13 - ih * 0.38, iw, ih * 0.24, sky.sand, p.layer + 5)); }
    p.text(x, y - h / 2 + 13, PLACES[id][l], l === 'en' ? 14 : 16, { width: w });
    if (on) p.text(x + iw / 2 - 14, y + h / 2 - 20, '✓', 24, { font: 'text', color: COLORS.gold, outline: { color: COLORS.ink, width: 5 } });
  });
}

let yard: Yard | null = null, shown: PlaceId | null = null;
export const setup: SceneDef = {
  controls: 'none',
  enter(ctx, data) {
    const two = data === 'two', l = langOf(ctx), first = choiceOf(ctx);
    ctx.audio.music('beach', { volume: 0.5 });
    shown = first.place;
    yard = new Yard(ctx, first.place, two ? [{ x: 0.1, z: 0 }, { x: 1.95, z: 0 }] : [{ x: 0, z: 0 }], two ? { x: -2.0, y: 1.0, far: 12 } : { x: -2.0, y: 1.0, far: 10.5 });
    const build = (again?: { at: number; used: boolean }): void => {
      page?.clear();
      const p = (page = new Page(ctx)), c = choiceOf(ctx), aid = ctx.save.get<boolean>('ebb.aid', true);
      const set = (more: Partial<Choice>): void => { const s = p.focus.state; keepChoice(ctx, more); if (more.place && more.place !== shown) { ctx.goto('setup', data); return; } build(s); };
      p.add(rect(ctx, -388, 0, 900, 700, '#14244a', 60)).alpha = 0.78;
      p.text(-462, 236, TEXT[two ? 'two' : 'one'][l], 30, { ...LIGHT, align: 'left' });
      places(ctx, p, -211, 142, 160, c.place, (place) => set({ place }));
      let y = 44;
      const row = (label: string, make: (y: number) => void): void => { p.text(-462, y, label, 19, { ...LIGHT, align: 'left', width: 200 }); make(y); y -= 53; };
      if (two) row(TEXT.mode[l], (q) => p.keys(-132, q, 172, [[false, TEXT.against[l]], [true, TEXT.together[l]]], c.together, (together) => set({ together }), 40));
      row(TEXT.rivals[l], (q) => p.keys(-132, q, 112, [[0, TEXT.easy[l]], [1, TEXT.middle[l]], [2, TEXT.hard[l]]], c.level, (level) => set({ level: level as Level }), 40));
      row(TEXT.goal[l], (q) => p.keys(-132, q, 112, [[7, '7'], [11, '11'], [15, '15']], c.goal, (goal) => set({ goal }), 40, true));
      row(TEXT.aid[l], (q) => p.keys(-132, q, 172, [[true, TEXT.on[l]], [false, TEXT.off[l]]], aid, (on) => { ctx.save.set('ebb.aid', on); build(p.focus.state); }, 40));
      p.text(-212, y + 14, TEXT.aidNote[l], 15, { ...LIGHT, font: 'text', width: 490 });
      const at = p.items.length;
      p.button(-140, -222, 280, 64, TEXT.start[l], () => { const s: Setup = { mode: two ? (c.together ? 'together' : 'against') : 'one', place: c.place, level: c.level, goal: c.goal, aid, who: team(c, two) }; ctx.goto(two ? 'duel' : 'play', s); }, 'primary');
      p.button(-376, -222, 150, 52, TEXT.back[l], () => ctx.goto('title'));
      // Whoever stands there, with arrows on both sides.
      (two ? [0, 1] : [0]).forEach((n) => {
        const t = two && !c.together ? n : 0; yard!.set(n, c.who[n], t);
        const at = yard!.spot(n, 0) ?? { x: 250, y: -120 }, taken = two ? c.who[1 - n] : -1;
        const go = (by: number): void => { let q = c.who[n]; do q = (q + by + 6) % 6; while (q === taken); const who = [...c.who]; who[n] = q; for (const k of [0, 1, 2, 3]) if (k !== n && who[k] === q) who[k] = c.who[n]; set({ who }); yard!.glad(n); };
        const x = two ? (n ? 368 : 180) : 270;
        p.plate(x, -196, two ? 178 : 300, 62, t ? 'blue' : 'coral');
        p.text(x, two ? -187 : -196, CAST[c.who[n]].name[l], two ? 23 : 30, LIGHT);
        if (two) p.text(x, -210, TEXT[n ? 'p2' : 'p1'][l], 15, { ...LIGHT, font: 'text' });
        p.button(x - (two ? 66 : 122), -196, 40, 44, '<', () => go(-1), 'dot'); p.button(x + (two ? 66 : 122), -196, 40, 44, '>', () => go(1), 'dot'); void at;
      });
      p.focus.start(again?.at ?? at, again?.used);
    };
    build();
    yard.update(0); build();
  },
  update(_ctx, dt) { page?.focus.update(); yard?.update(dt); },
  leave() { page = null; yard = null; },
};
/** Who stands where on the court: two on one side, two on the other. */
function team(c: Choice, two: boolean): number[] {
  const [a, b, d, e] = c.who;
  return two && !c.together ? [a, d, b, e] : [a, b, d, e];
}

let tide: Tide | null = null;
export const help: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const l = langOf(ctx), p = (page = new Page(ctx)), s = scenery(ctx, 'bank'); tide = new Tide(s, 'bank');
    s.view.fov = 40; s.view.look({ x: 0, y: 6, z: -16 }, { x: 0, y: 2.4, z: 4 });
    p.plate(0, 26, 860, 440);
    p.text(0, 208, TEXT.help[l], 34);
    HOW.forEach(([head, text], i) => { const y = 138 - i * 84; p.plate(0, y, 800, 76, i % 2 ? 'row' : 'rowMe', 1); p.text(-385, y, head[l], 21, { align: 'left', width: 190, color: COLORS.coral }); p.text(-185, y, text[l], l === 'en' ? 15 : 16, { align: 'left', width: 565, font: 'text' }); });
    p.text(0, -174, `${TEXT.keysOne[l]}`, 17, { font: 'text', color: COLORS.pale });
    p.button(0, -230, 200, 54, TEXT.back[l], () => ctx.goto('title'), 'primary'); p.focus.start(0);
  },
  update(_ctx, dt) { page?.focus.update(); tide?.update(dt); },
  leave() { page = null; tide = null; },
};
export type { Item };
