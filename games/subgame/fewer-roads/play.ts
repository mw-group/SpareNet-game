// One map, from the mayor's ribbon to the quiet evening.
import type { Actor, Ctx, Vec2 } from '../../../engine/api/core';
import { BRICK, CREAM, FADED, forget, GREEN, INK, TRIP } from './art';
import { clamp, easeBoth, easeOut, H, Stage, W as WIDE, type ButtonLook } from './kit';
import { MAPS } from './maps';
import { houseAt, MAP, quarterOf } from './plan';
import { between, carry, clue, cutOff, goalOf, settle, type Day, type Town, type Way } from './rules';
import { hear, honk } from './sounds';
import { Cars, dotsOn, Roads } from './traffic';
import { DRIVERS, HOUSES, MAYOR, QUARTERS, say, W } from './words';

export const L = { back: -20, map: -10, road: 0, car: 10, house: 20, mark: 26, sign: 30, label: 36, card: 44, panel: 50, text: 60, veil: 100, sheet: 110, sheetText: 120 };

export interface Record1 { days: number; alone: boolean }
export const doneMaps = (ctx: Ctx): Record<string, Record1> => ctx.save.get<Record<string, Record1>>('done', {});
interface Try { shut: number[]; average: number }
interface Kept { shut: number[]; tries: Try[] }
export interface Order { map: number; town?: Town }

/** The card about one crowd lies over what is said. */
const LOOK = 70;
const minutes = (v: number): string => v.toFixed(1);

class Play {
  readonly s: Stage;
  readonly quarter: number;
  readonly town: Town;
  private phase: 'intro' | 'plan' | 'drive' | 'calm' = 'intro';
  private shut: number[] = [];
  private tries: Try[] = [];
  private day: Day;
  private from: Day | null = null;
  private to: Day | null = null;
  private clock = 0;
  private pace = 1;
  private paintWait = 0;
  private hornWait = 1;
  private roads: Roads;
  private cars: Cars;
  private signs = new Map<number, Actor>();
  private rings = new Map<number, Actor>();
  private chalk = false;
  private view = -1;
  private viewActors: Actor[] = [];
  private tags: Actor[] = [];
  private tagPlates: Actor[] = [];
  private big!: Actor;
  private mark!: Actor;
  private dayText!: Actor;
  private tray: Actor[] = [];
  private speech: Actor[] = [];
  private tryLabel!: Actor;
  private chalkFace: Actor[] = [];
  private card: Actor[] = [];
  private cardRoad = -1;
  private press: { x: number; y: number; t: number; held: boolean } | null = null;
  private clueRing: Actor[] = [];
  private low: number;
  private high: number;

  constructor(readonly ctx: Ctx, readonly order: Order) {
    const s = this.s = new Stage(ctx);
    s.menu = false;
    this.town = order.town ?? MAPS[order.map];
    this.quarter = quarterOf(order.map);
    const first = settle(this.town, []), kept = ctx.save.get<Kept | null>(this.key, null);
    if (kept) { this.shut = kept.shut; this.tries = kept.tries; }
    const last = this.tries[this.tries.length - 1];
    this.day = last ? settle(this.town, last.shut) : first;
    this.low = this.town.best - 2; this.high = first.average + 4;

    s.pic('desk', 0, 0, L.back);
    s.pic('map' + this.quarter, MAP.x, MAP.y, L.map);
    this.roads = new Roads(ctx, this.town, order.map, L.road);
    this.roads.paint(this.day, last?.shut ?? []);
    this.cars = new Cars(ctx, this.town, this.roads, this.day, last?.shut ?? [], L.car);
    this.houses();
    this.top();
    this.bottom();
    for (const r of this.shut) this.plant(r, false);
    this.showDay();
    this.showAverage(this.day.average);
    this.retag();
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(dt) });
    ctx.audio.music('town', { volume: 0.32, fade: 1 });
    ctx.platform.event('level_start', { level: order.map + 1 });
    if (this.tries.length || order.map < 0) { this.phase = 'plan'; this.morning(); } else this.ribbon();
  }
  private get key(): string { return 'map-' + this.order.map; }
  private say(key: string, ...v: (string | number)[]): string { return say(W[key], this.s.lang, ...v); }
  private save(): void { if (this.order.map >= 0) this.ctx.save.set(this.key, { shut: this.shut, tries: this.tries } as Kept); }

  // ───────── The screen ─────────

  private houses(): void {
    const s = this.s, used = new Set(this.town.roads.flatMap((r) => [r[0], r[1]]));
    for (const h of used) {
      const p = houseAt(this.order.map, h);
      s.pic('house' + h, p.x, p.y + 10, L.house, 0.92);
      const name = say(HOUSES[h], s.lang), w = Math.max(56, name.length * (s.lang ? 25 : 13.5) + 22);
      s.plate('pill', p.x, p.y - 47, w, 33, L.house + 1);
      s.text(p.x, p.y - 44, name, 24, INK, L.house + 2, { width: 200 });
    }
    // Small flags where each crowd is going, stacked when several go to the same place.
    const at = new Map<number, number>();
    this.town.trips.forEach(([, to], t) => { const n = at.get(to) ?? 0; at.set(to, n + 1); const p = houseAt(this.order.map, to); s.pic('flag', p.x + 48 - n * 2, p.y + 36 + n * 20, L.house + 3, 0.72); s.pic('dot' + t, p.x + 36 - n * 2, p.y + 14 + n * 20, L.house + 4, 0.9); });
  }
  private top(): void {
    const s = this.s, map = this.order.map;
    s.button(-308, 592, 74, 66, '', L.panel, 'pause', () => this.pause(), { icon: 'menu', back: true });
    const title = map < 0 ? say(QUARTERS[8], s.lang) : `${say(QUARTERS[this.quarter], s.lang)}  ${map + 1}`;
    s.print(0, 606, title, 34, CREAM, L.panel, 380);
    this.dayText = s.text(0, 568, ' ', 23, '#cfe0d2', L.panel, { width: 300 }).actor;
    // The signs that are still in the cupboard.
    for (let i = 0; i < this.town.signs; i++) this.tray.push(s.pic('sign', 322 - (this.town.signs - 1 - i) * 62, 592, L.panel, 0.82));
    s.plate('strip', 0, 476, 700, 112, L.panel);
    this.big = s.print(-262, 488, '00.0', 58, CREAM, L.text, 150);
    s.text(-262, 445, this.say('average'), 19, '#cfe0d2', L.text, { width: 170 });
    // A long scale: green where the town wants to be, red where it stands.
    const x0 = -150, w = 470;
    s.box(x0 + w / 2, 478, w + 8, 26, '#16302f', L.text, 13);
    const goal = this.scale(goalOf(this.town));
    s.box(x0 + (goal - x0) / 2, 478, goal - x0, 18, GREEN, L.text + 1, 9);
    s.box(goal + (x0 + w - goal) / 2, 478, x0 + w - goal, 18, '#8c4a3c', L.text + 1, 9);
    s.box(goal, 478, 5, 40, CREAM, L.text + 2, 2);
    s.text(clamp(goal, x0 + 60, x0 + w - 60), 443, this.say('lastYear', minutes(this.town.best)), 20, CREAM, L.text, { width: 240 });
    this.mark = s.pic('car2', 0, 479, L.text + 3, 1.55);
  }
  private scale(v: number): number { return -150 + clamp((v - this.low) / (this.high - this.low), 0.02, 0.98) * 470; }
  private showAverage(v: number): void { this.big.setText(minutes(v)); this.mark.x = this.scale(v); }
  private showDay(): void { this.dayText.setText(this.say('day', this.tries.length + 1)); }

  private bottom(): void {
    const s = this.s;
    s.plate('strip', 0, -494, 704, 268, L.panel - 1);
    const tools: [string, string, () => void][] = [['eye', 'watch', () => this.look(this.view + 1)]];
    if (this.quarter >= 3) tools.push(['paper', 'paper', () => this.news()]);
    if (this.quarter >= 4) tools.push(['piece', 'chalk', () => this.setChalk(!this.chalk)]);
    tools.forEach(([icon, tag, go], i) => { const b = s.button(-298 + i * 98, -564, 88, 88, '', L.panel, tag, go, { icon: icon }); if (tag === 'chalk') this.chalkFace = b; });
    const w = 640 - tools.length * 98 + 14, b = s.button(346 - w / 2, -564, w, 92, this.say('try'), L.panel, 'try', () => this.go(), { look: 'primary', size: 36 });
    this.tryLabel = b[1];
    // Roads for the frame of keys and gamepad.
    this.town.roads.forEach((_r, i) => { const m = this.roads.middle(i), face = s.box(m.x, m.y, 50, 50, '#ffd45e55', L.mark, 25); face.alpha = 0; s.press([face], 50, 50, 'road', () => this.touch(i), { keys: true, first: i === (this.town.roads.length >> 1) }); });
  }

  /** Somebody says something: the mayor, a driver, the old driver. */
  private speak(who: string, text: string): void {
    const s = this.s;
    for (const a of this.speech) a.kill();
    const face = s.pic(who, -276, -436, L.text, 0.86), paper = s.plate('note', 74, -436, 542, 116, L.panel + 1), t = s.text(74, -434, text, 28, INK, L.text, { width: 500, max: 3 }).actor;
    this.speech = [face, paper, t];
    void s.fade([face, paper, t], 0.2);
  }

  // ───────── Signs ─────────

  private touch(r: number): void {
    if (this.phase !== 'plan' || r < 0) return;
    if (this.chalk) {
      const old = this.rings.get(r);
      if (old) { old.kill(); this.rings.delete(r); return; }
      if (this.rings.size >= 2) { const k = this.rings.keys().next().value as number; this.rings.get(k)?.kill(); this.rings.delete(k); }
      const m = this.roads.middle(r);
      this.rings.set(r, this.s.pic('chalk', m.x, m.y, L.mark, 0.92));
      hear(this.ctx, 'unsign', { volume: 0.4 });
      return;
    }
    if (this.shut.includes(r)) { this.shut = this.shut.filter((x) => x !== r); this.pull(r); this.save(); this.refresh(); return; }
    // With a single sign, tapping another road simply moves it.
    const next = this.town.signs === 1 ? [r] : [...this.shut, r];
    if (next.length > this.town.signs) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak('mayor-puzzled', this.say('noMore')); return; }
    const lost = cutOff(this.town, next);
    if (lost >= 0) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak('driver' + ((this.order.map + 5 + lost * 7 + 24) % 23), this.say('stranded')); return; }
    for (const x of this.shut) if (!next.includes(x)) this.pull(x);
    this.shut = next;
    this.plant(r, true);
    this.save();
    this.refresh();
    if (this.order.map === 0 && !this.tries.length) this.speak('mayor-puzzled', this.say('ready'));
  }
  /** A sign stands at the roadside until the day begins. */
  private plant(r: number, fresh: boolean): void {
    const m = this.roads.middle(r), a = this.s.pic('sign', m.x, m.y + 8, L.sign, 0.95);
    this.signs.set(r, a);
    if (fresh) { hear(this.ctx, 'sign', { volume: 0.8 }); void this.s.run(0.3, (k) => { if (!a.alive) return; a.y = m.y + 8 + (1 - easeOut(Math.min(1, k * 1.6))) * 60 + (k > 0.62 ? Math.sin((k - 0.62) / 0.38 * Math.PI) * 6 : 0); }); }
    this.supply();
  }
  private pull(r: number): void {
    const a = this.signs.get(r);
    this.signs.delete(r);
    hear(this.ctx, 'unsign', { volume: 0.7 });
    if (a) { const y = a.y; void this.s.run(0.2, (k) => { if (a.alive) { a.y = y + 40 * k; a.alpha = 1 - k; } }).then(() => a.kill()); }
    this.supply();
  }
  private supply(): void { this.tray.forEach((a, i) => { a.alpha = i < this.town.signs - this.shut.length ? 1 : 0.22; }); }
  private refresh(): void { this.hideCard(); this.retag(); }

  // ───────── A day ─────────

  private go(): void {
    if (this.phase === 'drive') { this.pace = 5; return; }
    if (this.phase === 'calm') { this.result(); return; }
    if (this.phase !== 'plan') return;
    const last = this.tries[this.tries.length - 1]?.shut ?? [];
    if (last.length === this.shut.length && last.every((r) => this.shut.includes(r))) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak('mayor-flat', this.tries.length ? this.say('noSign') : this.help()); return; }
    this.look(-1);
    this.setChalk(false);
    for (const a of this.clueRing) a.kill();
    this.phase = 'drive'; this.clock = 0; this.pace = 1;
    this.from = carry(this.town, this.day, this.shut); this.to = settle(this.town, this.shut);
    this.cars.change(this.from, this.shut);
    this.cars.pace = 0.27;
    this.tryLabel.setText(this.say('faster'));
    hear(this.ctx, 'snip', { volume: 0.4 });
  }
  private drive(dt: number): void {
    const { from, to, town } = this;
    if (!from || !to) return;
    const before = this.clock;
    this.clock += dt * this.pace;
    const k = easeBoth(clamp((this.clock - 0.9) / 6.4, 0, 1));
    this.day = between(town, from, to, k);
    this.showAverage(this.day.average);
    this.paintWait -= dt;
    if (this.paintWait <= 0) { this.paintWait = 0.1; this.roads.paint(this.day, this.shut); this.retag(); }
    if (Math.floor(before / 1.2) !== Math.floor(this.clock / 1.2)) this.cars.change(this.day, this.shut);
    if (this.clock >= 7.9) this.evening(to);
  }
  private evening(day: Day): void {
    const old = this.tries.length ? this.tries[this.tries.length - 1].average : settle(this.town, []).average, plain = settle(this.town, []).average;
    this.day = day; this.from = this.to = null;
    this.roads.paint(day, this.shut);
    this.showAverage(day.average);
    this.cars.change(day, this.shut);
    this.cars.pace = 0.42;
    this.tryLabel.setText(this.say('try'));
    this.tries.push({ shut: this.shut.slice(), average: day.average });
    this.retag();
    this.ctx.platform.event('day', { level: this.order.map + 1, day: this.tries.length, minutes: Math.round(day.average * 10) / 10 });
    if (day.average <= goalOf(this.town) + 1e-6) { this.calm(); return; }
    this.phase = 'plan';
    this.save();
    this.showDay();
    const n = this.tries.length;
    if (n >= 3 && this.order.map >= 0) { this.morning(); return; }
    const gain = plain - day.average, better = old - day.average;
    if (gain > 0.3) this.speak('mayor-flat', this.say('better'));
    else if (gain < -0.3) this.speak('mayor-sulk', this.say('worse'));
    else if (this.town.signs === 2 && this.shut.length < 2 && n > 1) this.speak('mayor-puzzled', this.say('sameOne'));
    else this.speak('mayor-flat', this.say(Math.abs(better) < 0.05 || gain > -0.31 ? 'same' : 'worse'));
  }
  /** What is said when the player looks at the map in the morning. */
  private morning(): void {
    const n = this.tries.length;
    this.showDay();
    if (n >= 3 && this.order.map >= 0 && !(n === 0)) {
      const names = (r: number): string[] => this.town.roads[r].slice(0, 2).map((h) => say(HOUSES[h], this.s.lang)), second = n >= 7 && this.town.signs > 1, r = clue(this.town, second);
      this.speak('old', this.say(second ? 'clue2' : 'clue1', ...names(r)));
      for (const a of this.clueRing) a.kill();
      this.clueRing = (second ? [clue(this.town, false), r] : [r]).map((x) => { const m = this.roads.middle(x); return this.s.pic('chalk', m.x, m.y, L.mark, 1.05); });
      return;
    }
    this.speak(this.order.map < 0 ? 'mayor-proud' : 'mayor-flat', this.help());
  }
  private help(): string {
    const m = this.order.map, d = this.ctx.input.device;
    if (m === 0) return this.say(d === 'keys' ? 'firstKeys' : d === 'pad' ? 'firstPad' : 'first');
    const key = m < 0 ? (this.town.signs > 1 ? 'two' : 'narrow') : ['', 'narrow', 'hold', 'narrow', 'hold', 'narrow', 'colours', 'hold', 'newPaper', 'two', 'narrow', 'newChalk', 'two', 'hold', 'newGlass', 'two', 'narrow', 'two', 'hold', 'narrow', 'three', 'two', 'narrow', 'hold'][m];
    return this.say(key);
  }

  private calm(): void {
    this.phase = 'calm';
    const { ctx, s } = this, days = this.tries.length, alone = days <= 3, done = doneMaps(ctx), old = done[this.order.map];
    if (this.order.map >= 0) {
      done[this.order.map] = { days: Math.min(old?.days ?? 99, days), alone: alone || !!old?.alone };
      ctx.save.set('done', done);
      ctx.save.set(this.key, null);
      ctx.platform.rank.submit(Object.values(done).reduce((n, d) => n + (d.alone ? 150 : 100), 0));
    }
    ctx.platform.event('level_end', { level: this.order.map + 1, won: true, days: days, alone: alone });
    hear(ctx, 'win', { volume: 0.7 });
    this.town.trips.forEach(([, to], t) => { const p = houseAt(this.order.map, to); void s.run(0.01, () => s.fx.burst('confetti', p.x, p.y + 20, { scale: 0.7, amount: 0.7, color: [TRIP[t], CREAM, '#f5c451', GREEN], glow: false }), 0.2 + t * 0.35); });
    void s.run(0.01, () => undefined, 2.3).then(() => this.result());
  }
  private shown = false;
  private result(): void {
    if (this.shown) return;
    this.shown = true;
    const { s, ctx, order } = this, map = order.map, q = this.quarter, days = this.tries.length, alone = days <= 3, before = settle(this.town, []).average, now = this.day.average, lastOf = map >= 0 && quarterOf(map + 1) !== q;
    hear(ctx, 'page', { volume: 0.8 });
    s.open((close) => {
      const T = L.sheetText;
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      const page = s.plate('news', 0, 20, 640, 1090, L.sheet);
      page.angle = -0.8;
      s.print(0, 505, this.say('paperName'), 46, INK, T, 560);
      for (const y of [470, 462]) s.box(0, y, 570, y === 470 ? 5 : 2, INK, T);
      s.text(-280, 442, map < 0 ? say(QUARTERS[8], s.lang) : say(QUARTERS[q], s.lang), 21, FADED, T, { width: 260, align: 'left' });
      s.text(190, 442, this.say('day', days), 21, FADED, T, { width: 200 });
      s.print(0, 384, this.say('passed', minutes(before - now)), 58, INK, T, 560);
      s.text(0, 330, this.say('why'), 27, FADED, T);
      // Before and after, as two columns of a paper.
      const tall = 142, k = tall / before;
      [[before, -120, BRICK, 'before'], [now, 120, GREEN, 'after']].forEach(([v, x, c, w]) => {
        const h = (v as number) * k, bar = s.box(x as number, 116 + h / 2, 130, h, c as string, T, 8);
        s.print(x as number, 116 + h + 24, minutes(v as number), 34, INK, T + 1, 150); s.text(x as number, 94, this.say(w as string), 22, FADED, T);
        bar.scaleY = 0.02; bar.y = 116;
        void s.run(0.7, (t) => { if (bar.alive) { bar.scaleY = Math.max(0.02, easeOut(t)); bar.y = 116 + h / 2 * easeOut(t); } }, 0.15);
      });
      s.box(0, 114, 440, 4, INK, T);
      if (map >= 0) { s.pic(alone ? 'star' : 'hollow', -150, 48, T, 0.8); s.text(-118, 48, this.say(alone ? 'alone' : 'told'), 25, INK, T, { width: 360, align: 'left' }); if (alone) hear(ctx, 'star', { volume: 0.6 }); }
      const quote = (who: string, text: string, y: number): void => { s.pic(who, -222, y, T, 0.82); s.text(62, y, text, 25, INK, T, { width: 420, max: 4 }); };
      quote('driver' + (map < 0 ? 3 : map), say(DRIVERS[map < 0 ? 3 : map], s.lang), -56);
      if (map < 0 || lastOf || map === 0) quote(map === 23 ? 'mayor-laugh' : lastOf ? 'mayor-sulk' : 'mayor-puzzled', say(map < 0 ? MAYOR[1].pass : MAYOR[q].pass, s.lang), -196);
      else this.pair(-196);
      const wide = 270;
      if (map < 0) s.button(0, -330, 420, 88, this.say('edit'), T, 'edit', () => ctx.goto('blank'), { look: 'road', first: true });
      else if (map < 23) s.button(0, -330, 420, 92, this.say('next'), T, 'next', () => { void ctx.platform.ads.break().then(() => ctx.goto('play', { map: map + 1 } as Order)); }, { look: 'road', first: true });
      else s.button(0, -330, 420, 92, this.say('finished'), T, 'end', () => ctx.goto('end'), { look: 'road', first: true });
      s.button(-148, -436, wide, 78, this.say('look'), T, 'look', () => { close(); this.shown = false; this.speak('mayor-puzzled', this.say(this.day.ways.filter((w, i) => w.trip === 0 && this.day.flow[i] > 0.02).length > 1 ? 'equal' : 'hold')); this.look(0); }, { size: 26 });
      s.button(148, -436, wide, 78, this.say('toMaps'), T, 'maps', () => ctx.goto('maps'), { size: 26, back: true });
    });
  }
  /** Which signs did it. */
  private pair(y: number): void {
    const s = this.s, n = this.shut.length;
    this.shut.forEach((r, i) => { const x = (i - (n - 1) / 2) * 270, [a, b] = this.town.roads[r]; s.pic('house' + a, x - 78, y, L.sheetText, 0.62); s.pic('sign', x, y - 4, L.sheetText, 0.72); s.pic('house' + b, x + 78, y, L.sheetText, 0.62); });
  }

  // ───────── Looking ─────────

  /** Shows one crowd: every way it uses, with the minutes. Once more: the next crowd, then all again. */
  private look(trip: number): void {
    const { s, town } = this;
    if (trip >= town.trips.length) trip = -1;
    if (this.phase === 'drive' || this.phase === 'intro') return;
    this.view = trip;
    for (const a of this.viewActors) a.kill();
    this.viewActors = [];
    this.cars.only(trip);
    this.hideCard();
    if (trip < 0) return;
    const keep = s.sheet.actors.length, { ways, flow, time } = this.day, [a, b, n] = town.trips[trip];
    const long = (w: Way): number => w.arcs.reduce((m, x) => m + time[x], 0);
    const used = ways.map((w, i) => ({ w: w, n: flow[i] })).filter((x) => x.w.trip === trip && x.n > 0.02).sort((x, y) => y.n - x.n), idle = ways.filter((w, i) => w.trip === trip && flow[i] <= 0.02).sort((x, y) => long(x) - long(y));
    used.forEach(({ w }, i) => { for (const p of dotsOn(this.roads, w, 26, (i - (used.length - 1) / 2) * 9)) s.pic('dot' + trip, p.x, p.y, L.mark, 0.95); });
    // The card covers what is said below.
    const rows = [...used.map((x) => x.w).slice(0, 4), ...idle.slice(0, used.length < 3 ? 1 : 0)], h = 86 + rows.length * 50, y = -498 + h / 2;
    s.plate('note', 0, y, 690, h, LOOK);
    s.pic('dot' + trip, -316, y + h / 2 - 26, LOOK + 1, 1.1);
    s.text(-300, y + h / 2 - 26, this.say('drives', say(HOUSES[a], s.lang), say(HOUSES[b], s.lang), n), 23, INK, LOOK + 1, { width: 600, align: 'left' });
    rows.forEach((w, i) => {
      const v = y + h / 2 - 72 - i * 50, on = i < used.length;
      w.nodes.forEach((h1, j) => { const x = -306 + j * 62, p = s.pic('house' + h1, x, v, LOOK + 1, 0.42); if (!on) p.alpha = 0.45; if (j) s.box(x - 31, v - 2, 12, 4, on ? TRIP[trip] : FADED, LOOK + 1, 2); });
      s.print(270, v, this.say('minutes', minutes(long(w))), 26, on ? INK : FADED, LOOK + 1, 130);
    });
    s.text(0, y - h / 2 + 22, this.say(used.length > 1 ? 'equal' : 'oneWay'), 19, FADED, LOOK + 1, { width: 650, max: 1 });
    this.viewActors = s.sheet.actors.slice(keep);
    const shown = this.viewActors;
    void s.fade(shown, 0.15);
  }
  private setChalk(on: boolean): void {
    if (this.chalk === on) return;
    this.chalk = on;
    for (const a of this.chalkFace.slice(1)) a.scaleX = a.scaleY = on ? 1.25 : 1;
  }
  /** Small numbers on the roads: always with the telescope, else only where a sign or a finger is. */
  private retag(): void {
    if (this.quarter < 5) return;
    const s = this.s;
    this.town.roads.forEach((_r, i) => {
      const m = this.roads.middle(i), used = [i * 2, i * 2 + 1].filter((a) => this.day.load[a] > 0.02), arcs = used.length ? used : [i * 2], text = this.signs.has(i) && this.phase !== 'plan' ? '' : arcs.map((a) => String(Math.round(this.day.time[a]))).join('|');
      if (!this.tags[i]) { const p = this.tagPlace(i, m); this.tagPlates[i] = s.plate('pill', p.x, p.y, 50, 33, L.label); this.tags[i] = s.text(p.x, p.y + 3, '00', 19, INK, L.label + 1, { width: 60 }).actor; }
      this.tags[i].setText(text || ' ');
      this.tagPlates[i].visible = !!text;
    });
  }
  private tagPlace(i: number, m: Vec2): Vec2 { const v = this.roads.shapes[i], dx = v[24].x - v[0].x, dy = v[24].y - v[0].y, far = Math.hypot(dx, dy), k = 34 * (Math.abs(dy) > Math.abs(dx) ? Math.sign(dy) : -Math.sign(dx)); return { x: m.x + dy / far * k, y: m.y - dx / far * k }; }

  private showCard(r: number): void {
    if (this.cardRoad === r) return;
    this.hideCard();
    this.cardRoad = r;
    const s = this.s, [a, b, base] = this.town.roads[r], m = this.roads.middle(r), keep = s.sheet.actors.length, x = m.x < 0 ? 186 : -186, arcs = [r * 2, r * 2 + 1].filter((c) => this.day.load[c] > 0.02), shut = this.tries.length ? this.tries[this.tries.length - 1].shut.includes(r) : false;
    const lines = shut ? [this.say('closed')] : arcs.length ? arcs.map((c) => this.say('nowCars', minutes(this.day.load[c]).replace('.0', ''), minutes(this.day.time[c]).replace('.0', ''))) : [this.say('empty')];
    // It lies in the corner of the map farthest from the road, never on it.
    const h = 86 + lines.length * 32, y = MAP.y + (m.y < MAP.y ? 1 : -1) * (MAP.height / 2 - h / 2 - 8);
    s.plate('note', x, y, 316, h, L.card);
    s.text(x, y + h / 2 - 26, `${say(HOUSES[a], s.lang)} – ${say(HOUSES[b], s.lang)}`, 21, INK, L.card + 1, { width: 290, max: 1 });
    lines.forEach((t, i) => s.text(x, y + h / 2 - 58 - i * 32, t, 24, BRICK, L.card + 1, { width: 290, max: 1 }));
    s.text(x, y - h / 2 + 23, this.say('ifEmpty', base), 18, FADED, L.card + 1, { width: 290, max: 1 });
    this.card = s.sheet.actors.slice(keep);
  }
  private hideCard(): void { for (const a of this.card) a.kill(); this.card = []; this.cardRoad = -1; }

  private news(): void {
    if (this.phase === 'drive') return;
    hear(this.ctx, 'page', { volume: 0.7 });
    const s = this.s;
    s.open((close) => {
      const T = L.sheetText, list = this.tries.slice(-7).reverse(), first = settle(this.town, []).average;
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      s.plate('news', 0, 0, 640, 980, L.sheet).angle = 0.6;
      s.print(0, 434, this.say('paperName'), 44, INK, T, 560);
      for (const y of [400, 392]) s.box(0, y, 570, y === 400 ? 5 : 2, INK, T);
      s.text(0, 362, this.say('tried'), 27, FADED, T);
      const row = (y: number, label: string, shut: number[], average: number): void => {
        s.text(-286, y, label, 21, FADED, T, { width: 110, align: 'left' });
        shut.forEach((r, i) => { const x = -118 + i * 166, [a, b] = this.town.roads[r]; s.pic('house' + a, x - 38, y, T, 0.5); s.pic('sign', x + 2, y - 2, T + 1, 0.4); s.pic('house' + b, x + 42, y, T, 0.5); });
        if (!shut.length) s.text(-40, y, this.say('openAll'), 22, FADED, T, { width: 260 });
        s.print(245, y, minutes(average), 34, average < first - 0.3 ? GREEN : average > first + 0.3 ? BRICK : INK, T, 110);
      };
      list.forEach((t, i) => row(296 - i * 78, this.say('day', this.tries.length - i), t.shut, t.average));
      if (!list.length) s.text(0, 200, this.say('none'), 26, INK, T);
      s.box(0, -262, 570, 2, INK, T);
      row(-306, this.say('before'), [], first);
      s.button(0, -406, 300, 82, this.say('back'), T, 'back', close, { back: true, first: true, size: 30 });
    });
  }

  private pause(): void {
    if (this.phase === 'intro') return;
    const { s, ctx } = this;
    ctx.platform.mayLeave(true);
    s.open((close) => {
      const T = L.sheetText, b = (y: number, key: string, tag: string, go: () => void, o: ButtonLook = {}): void => { s.button(0, y, 440, 88, this.say(key), T, tag, go, { size: 32, ...o }); };
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      s.plate(undefined, 0, 20, 560, 640, L.sheet);
      s.print(0, 268, this.say('pause'), 46, INK, T, 480);
      s.pic('bench', 0, 172, T, 0.9);
      b(60, 'resume', 'resume', close, { look: 'road', back: true, first: true });
      b(-46, 'reset', 'reset', () => { ctx.save.set(this.key, null); ctx.goto('play', this.order); });
      if (this.order.map < 0) b(-152, 'edit', 'edit', () => ctx.goto('blank')); else b(-152, 'toMaps', 'maps', () => ctx.goto('maps'));
      s.text(0, -244, this.say('narrow'), 21, FADED, T, { width: 480 });
    }, () => ctx.platform.mayLeave(false));
  }

  /** The mayor opens his new roads, and the whole town slows down. */
  private ribbon(): void {
    const { s, ctx, order } = this, q = this.quarter, open = MAYOR[q].open, from = this.town.best, to = this.day.average;
    const close = s.open((done) => {
      const T = L.sheetText, veil = s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      const face = s.pic('mayor-proud', 0, 210, T, 2.1), band = s.pic('ribbon', 0, 0, T + 2, 1.24), cut = s.pic('scissors', 190, 70, T + 3, 1.2);
      s.plate('note', 0, -140, 620, 130, L.sheet); s.text(0, -140, say(open, s.lang), 29, INK, T, { width: 560, max: 3 });
      const last = s.text(0, -262, this.say('lastYear', minutes(from)), 30, '#cfe0d2', T).actor, num = s.print(0, -350, minutes(from), 92, CREAM, T, 300), bar = s.box(0, -414, 300, 8, GREEN, T, 4);
      last.alpha = 1; bar.alpha = 1; face.alpha = 1;
      const x = cut.x;
      void s.run(0.7, (k) => { if (cut.alive) cut.x = x - 190 * easeBoth(k); }, 0.7).then(() => {
        if (!band.alive) return;
        hear(ctx, 'snip', { volume: 0.7 });
        const y = band.y;
        void s.run(0.5, (k) => { if (band.alive) { band.y = y - 90 * k * k; band.alpha = 1 - k; cut.alpha = 1 - k; } });
        let lastHorn = 0;
        void s.run(2.2, (k) => { if (!num.alive) return; num.setText(minutes(from + (to - from) * easeOut(k))); if (k - lastHorn > 0.16) { lastHorn = k; honk(ctx, q); } }, 0.3);
      });
      s.press([veil], 10, 10, 'go-on', done, { first: true, back: true, quiet: true });
      s.button(0, -520, 330, 90, this.say(order.map === 0 ? 'start' : 'resume'), T, 'on', done, { look: 'road', size: 34 });
    }, () => { this.phase = 'plan';
      if (order.map !== 0) { this.morning(); return; }
      // The first time everybody sees which way the whole crowd takes, and only then where the sign could go.
      this.look(0);
      void s.run(0.01, () => undefined, 4).then(() => { if (this.view >= 0) this.look(-1); this.morning(); this.pointAt(clue(this.town, false)); });
    });
    void close;
  }
  private pointAt(r: number): void { const m = this.roads.middle(r), a = this.s.pic('chalk', m.x, m.y, L.mark, 1.1); this.clueRing = [a]; void this.s.fade([a], 0.5); }

  // ───────── Every frame ─────────

  private tick(dt: number): void {
    const { ctx, s } = this, p = ctx.input.pointer;
    this.cars.tick(this.phase === 'drive' ? dt * this.pace : dt);
    if (this.phase === 'drive') this.drive(dt);
    // Horns: the longer everybody needs, the more often.
    this.hornWait -= dt;
    if (this.hornWait <= 0) {
      const jam = clamp((this.day.average - goalOf(this.town)) / Math.max(1, settledGap(this.town)), 0, 1.4);
      if (jam > 0.05 && s.depth === 0) honk(ctx, this.quarter);
      this.hornWait = jam > 0.05 ? ctx.random.range(1.4, 3.2) / jam : 1;
    }
    if (s.depth > 0) { this.press = null; return; }
    if (this.phase === 'plan') {
      if (ctx.input.pressed('try')) this.go();
      if (ctx.input.pressed('eye')) this.look(this.view + 1);
    } else if (this.phase === 'drive' && ctx.input.pressed('try')) this.go();
    // A finger: short on a road is a sign, long is a look at its minutes. The mouse looks by hovering.
    const inside = Math.abs(p.x - MAP.x) < MAP.width / 2 && Math.abs(p.y - MAP.y) < MAP.height / 2;
    if (p.pressed && inside && s.calm <= 0) {
      if (this.view >= 0) { this.look(-1); } else this.press = { x: p.x, y: p.y, t: 0, held: false };
    } else if (this.press) {
      this.press.t += dt;
      if (p.down) { if (this.press.t > 0.32) { this.press.held = true; const r = this.roads.at(p.x, p.y); if (r >= 0) this.showCard(r); else this.hideCard(); } }
      else { const { x, y, held } = this.press; this.press = null; this.hideCard(); if (!held) this.touch(this.roads.at(x, y)); }
    } else if (ctx.input.device === 'keys' && !p.down) {
      const mark = s.marked && s.marked.layer === L.mark ? this.roads.at(s.marked.x, s.marked.y) : -1, r = mark >= 0 ? mark : inside && !s.marked && this.view < 0 ? this.roads.at(p.x, p.y, 20) : -1;
      if (r >= 0 && this.phase !== 'intro') this.showCard(r); else if (this.cardRoad >= 0) this.hideCard();
    } else if (ctx.input.device === 'pad') {
      const r = s.marked && s.marked.layer === L.mark ? this.roads.at(s.marked.x, s.marked.y) : -1;
      if (r >= 0) this.showCard(r); else if (this.cardRoad >= 0) this.hideCard();
    }
  }
}
const gaps = new Map<Town, number>();
/** How many minutes lie between the jam and the quiet evening. */
function settledGap(town: Town): number { let g = gaps.get(town); if (g === undefined) { g = settle(town, []).average - town.best; gaps.set(town, g); } return g; }

export function playScene(ctx: Ctx, data?: unknown): void {
  const order = (data as Order | undefined) ?? { map: 0 };
  // Only one large sheet is kept in memory.
  for (let q = 0; q < 9; q++) if (q !== quarterOf(order.map)) forget(ctx, 'map' + q);
  forget(ctx, 'title');
  forget(ctx, 'atlas');
  new Play(ctx, order);
}
