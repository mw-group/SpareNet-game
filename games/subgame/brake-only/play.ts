// One day at the brake, the endless day, or a riddle without water.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { DAYS, FAIR, PRICES, dice, guests, kitOf, nextGuest, person, type Item } from './days';
import { DRY } from './dry';
import { Lift, STILL, type News } from './lift';
import { helpSheet, musicButton } from './sheets-ui';
import { hear } from './sounds';
import { keep, memory, won, type Memory } from './store';
import { Panel, write, type Button } from './ui';
import { TEXT, langOf, pick, type Words } from './words';
import { View } from './view';

export type Setup = { day: number } | { dry: number } | { kind: 'long' };
const LOW = -510;
export class Play {
  private ctx: Ctx;
  private setup: Setup;
  private w: Words;
  private mem: Memory;
  private lift: Lift;
  private view: View;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private words = '';
  private count: Actor;
  private clock: Actor | null = null;
  private keys: { go: Button; door: Button; water: Button | null };
  private faces: { go: Actor; door: Actor; water: Actor | null };
  private label: Actor;
  private touchOn: Button | null = null;
  private done = false;
  private stops = 0;
  private flow: { id: number; at: number; rnd: () => number } | null = null;
  private lesson = -1;
  private frame: Actor | null = null;
  private padDoor = false;
  private hinted = new Set<string>();
  private last = -1;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; const w = (this.w = TEXT[langOf(ctx)]), mem = (this.mem = memory(ctx)), i = this.day, d = DAYS[i], riddle = 'dry' in setup ? DRY[setup.dry] : null;
    if (d) { this.lift = new Lift(d.floors, kitOf(mem.own), guests(i)); mem.tries[i] = (mem.tries[i] ?? 0) + 1; keep(ctx); if (i === 0) this.lift.cars[1].riders.push(person(90, 'baker', 3, 0, 0, () => 0)); if (mem.tries[i] > 3 && !won(mem, i)) this.lift.cars[1].riders.push(person(91, 'piano', d.floors - 1, 0, 0, () => 0)); }
    else if (riddle) this.lift = new Lift(riddle.floors, { ...FAIR, seats: 3 }, riddle.people.map(([k, f, t], q) => ({ ...person(q, k, f, t, 0, () => 0), left: 1e9 })));
    else { this.lift = new Lift(6, FAIR); this.flow = { id: 0, at: 0, rnd: dice(Math.floor(ctx.random.next() * 1e6)) }; }
    this.lift.step(1 / 120); for (const n of this.lift.news.splice(0)) void n; this.view = new View(ctx, this.lift, d?.blind); this.lift.door(); this.lift.news.length = 0;
    prepare(ctx, ['go', 'go-on', 'water', 'water-on', 'door', 'door-on', 'pause', 'home', 'clock']);
    const h = (this.hud = new Panel(ctx, 40, 0.15)); h.button(308, 588, 78, 76, 'side', () => this.pause()); h.picture(308, 592, 'pause', 33, 36);
    h.plate(-238, 588, 228, 76, 'strip'); h.picture(-318, 590, 'home', 52, 48); this.count = h.text(-212, 589, '', 30, { color: PAL.cream, font: 'num' });
    if (d) { h.plate(186, 588, 142, 76, 'strip'); h.picture(144, 588, 'clock', 44, 44); this.clock = h.text(210, 589, '', 28, { color: PAL.cream, font: 'num' }); }
    const wet = !riddle && i !== 0, spot = (x: number, wd: number, hg: number, name: string): [Button, Actor] => { const pic = h.picture(x, LOW, name, wd, hg, 2); return [h.spot(x, LOW, wd, hg, () => {}, []), pic]; };
    const [go, goPic] = spot(wet || riddle ? 0 : -84, 296, 208, 'go'), [door, doorPic] = spot(wet || riddle ? 240 : 168, 168, 176, 'door'), [water, waterPic] = wet ? spot(-240, 168, 176, 'water') : [null, null]; this.keys = { go, door, water }; this.faces = { go: goPic, door: doorPic, water: waterPic };
    this.label = h.text(go.x, LOW - 50, w.bGo, 29, { color: PAL.ink, fit: 268 }); h.text(door.x, LOW - 38, w.bDoor, 28, { color: PAL.ink, fit: 148 }); if (water) h.text(-240, LOW - 38, w.bWater, 28, { color: PAL.ink, fit: 148 });
    if (riddle) h.button(-240, LOW, 160, 120, 'side', () => ctx.goto('play', setup), w.bAgain, 29);
    ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: i + 1, dry: 'dry' in setup ? setup.dry + 1 : 0 });
    if (d) this.card(`${w.day(i + 1)}  ${w.names[i]}`, `${w.intro[i]}\n${w.goal(d.quota, d.seconds)}`); else if ('dry' in setup) this.card(`${w.riddle} ${setup.dry + 1}`, `${w.riddleLine}\n${w.least(riddle!.stops)}`); else this.card(w.long, w.longLine);
    if (i === 0 && !won(mem, 0)) this.lesson = 0; else if (i === 1 && !won(mem, 1)) this.lesson = 10; else if (d?.blind) ctx.time.after(3.4, () => this.say(w.tBlind, 5)); else if (i > 0 && mem.tries[i] > 3 && !won(mem, i)) ctx.time.after(3.4, () => this.say(w.tHelp, 5));
    this.numbers();
  }
  private get day(): number { return 'day' in this.setup ? this.setup.day : -1; }
  private card(big: string, small: string): void {
    const p = new Panel(this.ctx, 45, 0), b = p.text(0, 330, small, 29, { color: PAL.ink, width: 580 }), h = b.height, a = p.text(0, 330 + h / 2 + 40, big, 40, { color: PAL.wine, font: 'title', fit: 580 }); p.plate(0, 360, Math.max(a.width, b.width, 420) + 60, h + 136, 'sheet');
    for (const q of p.all) { q.alpha = 0; void q.tween({ alpha: 1 }, 0.2); } this.ctx.time.after(3, () => { for (const q of p.all) void q.tween({ alpha: 0 }, 0.3); this.ctx.time.after(0.35, () => p.close()); });
  }
  private say(text: string, seconds = 4): void {
    if (this.done || (this.strip && this.words === text)) return; this.strip?.close(); this.words = text; const p = (this.strip = new Panel(this.ctx, 42, 0)), t = p.text(0, -372, pick(this.ctx, text), 29, { color: PAL.cream, fit: 660 }); p.plate(0, -372, t.width + 44, 58, 'strip');
    this.ctx.time.after(seconds, () => { if (this.strip === p) { p.close(); this.strip = null; } });
  }
  private once(key: string, text: string, seconds = 4): void { if (!this.hinted.has(key)) { this.hinted.add(key); this.say(text, seconds); } }
  /** A white frame behind the key that is wanted now. */
  private point(b: Button | null): void { this.frame?.kill(); this.frame = b ? this.hud.plate(b.x, b.y + 4, b.w + 20, b.h + 16, 'mark', 1) : null; }
  private teach(): void {
    const { lift: l, w } = this, b = this.keys, was = this.last, set = (n: number, text: string, key: Button | null): void => { this.lesson = n; this.say(text, 60); this.point(key); }; void was;
    if (this.lesson === 0 && l.time > 0.4) set(1, w.tGo, b.go); else if (this.lesson === 1 && l.go) set(2, w.tStop, null); else if (this.lesson === 2 && l.state === 'stop') set(3, w.tDoor, b.door); else if (this.lesson === 3 && l.state === 'open') { this.point(null); this.lesson = l.home ? 4 : 3.5; if (this.lesson === 4) this.say(w.tBoth, 3); } else if (this.lesson === 3.5 && l.home) { this.lesson = 4; this.say(w.tBoth, 3); }
    if (this.lesson === 10 && l.time > 3.2 && l.idle && Math.abs(l.pull) < STILL * 2) set(11, w.tWater, b.water); else if (this.lesson === 11 && l.cars[l.high].water > 90) set(12, w.tWater2, b.go); else if (this.lesson === 12 && l.go) { this.lesson = 13; this.point(null); this.strip?.close(); this.strip = null; }
  }
  private numbers(): void {
    const { lift: l } = this, d = DAYS[this.day], t = d ? `${l.home}/${d.quota}` : 'dry' in this.setup ? `${l.home}/${DRY[this.setup.dry].people.length}` : `${l.home}`; write(this.count, t);
    if (this.clock && d) { const s = String(Math.max(0, Math.ceil(d.seconds - l.time))); write(this.clock, s); }
  }
  // ───────── Hands ─────────
  private hands(): void {
    const { input } = this.ctx, { lift: l } = this, p = input.pointer, s = input.stick('move'); if (p.pressed) { const b = this.hud.hit(p.x, p.y); this.touchOn = b ?? null; if (b === this.keys.door) { hear(this.ctx, 'tap', { volume: 0.5 }); l.door(); } } if (!p.down) this.touchOn = null;
    const go = this.touchOn === this.keys.go || input.down('ok'), up = input.down('water') || s.y > 0.5, door = input.pressed('door') || (s.y < -0.5 && !this.padDoor); this.padDoor = s.y < -0.5; if (door) l.door();
    if (go !== l.go) { hear(this.ctx, 'lever', { volume: 0.5, rate: go ? 1.1 : 0.9 }); this.label.setText(go ? this.w.bStop : this.w.bGo); } l.go = go; l.pour = !!this.keys.water && (this.touchOn === this.keys.water || up);
    this.faces.go.setImage(go ? 'go-on' : 'go'); this.faces.door.setImage(l.state === 'open' || l.wish ? 'door-on' : 'door'); this.faces.water?.setImage(l.pour ? 'water-on' : 'water');
  }
  update(dt: number): void {
    const { ctx, lift: l, view } = this, d = DAYS[this.day];
    if (this.over) { this.over.update(dt); if (this.done) view.update(dt); return; }
    this.hud.touch(dt); if (this.over) return;
    if (this.done) { view.update(dt); return; }
    if (ctx.input.pressed('pause') || ctx.input.pressed('back')) { this.pause(); return; }
    this.hands(); if (this.flow) while (this.flow.at < l.time + 20) { const g = nextGuest(this.flow.id, this.flow.at, 6, this.flow.rnd); this.flow.id += g.length; this.flow.at = g[0].at; l.coming.push(...g); }
    // On the first day the clock waits until the brake has been let go once.
    if (this.lesson !== 1 || l.go) l.step(Math.min(dt, 0.1)); for (const n of l.news.splice(0)) this.tidings(n); view.update(dt); this.teach(); this.numbers();
    if (d) { const left = d.seconds - l.time; if (left < 10 && Math.ceil(left) !== this.last && left > 0) { this.last = Math.ceil(left); hear(ctx, 'tap', { volume: 0.4, rate: 1.3 }); } if (left <= 0 || (!l.coming.length && !l.waiting.length && !l.cars[0].riders.length && !l.cars[1].riders.length)) this.end(); }
    else if ('dry' in this.setup) { if (l.home === DRY[this.setup.dry].people.length) this.solved(); else if (l.idle && Math.abs(l.pull) < STILL && l.time > 1) this.once('stuck' + this.stops, this.w.stuck, 6); }
    else if (l.walked >= 6) this.endLong();
  }
  private tidings(n: News): void {
    const { w, mem } = this; this.view.tell(n); if (n.what === 'out') mem.rides[n.rider.kind] = (mem.rides[n.rider.kind] ?? 0) + 1; if (n.what === 'stop') { this.stops++; if (n.grade < 2) this.once('half', w.tHalf, 3); } if (n.what === 'still') this.say(w.still, 2.5); if (n.what === 'spill') this.say(w.tSoft, 3); if (n.what === 'walk' && this.flow) this.say(w.gone(this.lift.walked), 2.5);
  }
  // ───────── The end ─────────
  private end(): void {
    const { ctx, lift: l, mem, w } = this, i = this.day, d = DAYS[i], good = l.home >= d.quota, cans = Math.ceil(l.used / 100), now = good ? 1 | (l.walked ? 0 : 2) | (cans <= d.buckets ? 4 : 0) : 0, tips = good ? l.tips : l.home; this.done = true; this.strip?.close(); this.point(null);
    mem.days[i] = (mem.days[i] ?? 0) | now; mem.money += tips; if (good) mem.tries[i] = 0; keep(ctx); ctx.platform.event('level_end', { level: i + 1, won: good, home: l.home }); hear(ctx, good ? 'done' : 'lost', { volume: 0.6 });
    ctx.time.after(0.9, () => {
      const p = (this.over = new Panel(ctx, 60, 0.35)); prepare(ctx, ['landlady-glad', 'landlady-calm', 'coin', 'badge0', 'badge1', 'badge2', 'badge0-on', 'badge1-on', 'badge2-on']); p.veil('#2b1c3a80'); p.plate(0, 0, 664, good ? 850 : 720, 'sheet'); const t = good ? 336 : 286;
      p.text(0, t, good ? w.won : w.lost, 46, { color: PAL.wine, font: 'title', fit: 590 }); p.text(0, t - 66, w.came(l.home, d.quota), 31, { color: PAL.ink, fit: 590 }); let y = t - 160;
      if (good) { [1, 2, 4].forEach((bit, k) => { const x = -200 + k * 200, on = !!(now & bit); p.picture(x, y, `badge${k}`, 100); if (on) { const a = p.picture(x, y, `badge${k}-on`, 100, 100, 6); a.alpha = 0; ctx.time.after(0.3 + k * 0.3, () => { if (!a.alive) return; void a.tween({ alpha: 1 }, 0.15); hear(ctx, 'coin', { volume: 0.4, rate: 1 + k * 0.12 }); }); } p.text(x, y - 76, w.marks[k], 27, { color: PAL.ink, fit: 190 }); }); y -= 138; }
      p.text(0, y, i ? w.water(cans, d.buckets) : l.walked ? w.left(l.walked) : w.dry(l.home), 27, { color: '#6d5a86', fit: 590 }); p.text(0, y - 44, i && l.dry ? w.dry(l.dry) : l.walked && i ? w.left(l.walked) : '', 27, { color: '#6d5a86', fit: 590 });
      p.picture(-250, y - 124, `landlady-${good ? 'glad' : 'calm'}`, 80, 100); const q = p.text(50, y - 112, (good ? w.win : w.lose)[i % 3], 28, { color: PAL.ink, width: 460, align: 'left' }); q.x = 50;
      const can = (Object.keys(PRICES) as Item[]).some((k) => (PRICES[k][mem.own[k]] ?? 1e9) <= mem.money && (k !== 'seat' || i > 1)); p.picture(-70, y - 200, 'coin', 40); p.text(-38, y - 200, w.tips(tips), 30, { color: '#a8690c', align: 'left' });
      const low = good ? -262 : -190, panel = (): void => ctx.goto('panel'), again = (): void => ctx.goto('play', this.setup); if (good && i < 11 && !can) p.button(0, low, 440, 92, 'main', () => ctx.goto('play', { day: i + 1 }), w.next, 38); else if (good || can) p.button(0, low, 440, 92, 'main', panel, can ? w.buyNow : w.panel, 34); else p.button(0, low, 440, 92, 'main', again, w.again, 38);
      p.button(-112, low - 98, 212, 74, 'side', again, w.again, 26); p.button(112, low - 98, 212, 74, 'side', good && i < 11 && can ? () => ctx.goto('play', { day: i + 1 }) : panel, good && i < 11 && can ? w.next : w.panel, 26); p.back = panel; ctx.platform.mayLeave(true);
    });
  }
  private solved(): void {
    const { ctx, w, mem, stops } = this, k = (this.setup as { dry: number }).dry, least = DRY[k].stops; this.done = true; this.strip?.close(); mem.dry[k] = Math.min(mem.dry[k] ?? 999, stops); keep(ctx); hear(ctx, 'done', { volume: 0.6 }); ctx.platform.event('level_end', { level: 100 + k, won: true });
    ctx.time.after(1, () => { const p = (this.over = new Panel(ctx, 60, 0.35)), panel = (): void => ctx.goto('panel', { dry: true }); p.veil('#2b1c3a80'); p.plate(0, 0, 620, 560, 'sheet'); p.text(0, 200, w.solved, 44, { color: PAL.wine, font: 'title', fit: 540 }); p.text(0, 110, stops <= least ? w.best : `${w.stops(stops)}   ${w.least(least)}`, 32, { color: PAL.ink, fit: 540 }); prepare(ctx, ['cat-glad']); p.picture(0, 26, 'cat-glad', 80, 100); if (k < 7) p.button(0, -90, 420, 96, 'main', () => ctx.goto('play', { dry: k + 1 }), `${w.riddle} ${k + 2}`, 36); else p.button(0, -90, 420, 96, 'main', panel, w.panel, 34); p.button(-108, -200, 204, 78, 'side', () => ctx.goto('play', this.setup), w.bAgain, 27); p.button(108, -200, 204, 78, 'side', panel, w.panel, 26); p.back = panel; ctx.platform.mayLeave(true); });
  }
  private endLong(): void {
    const { ctx, w, mem, lift: l } = this, old = mem.long, n = l.home; this.done = true; this.strip?.close(); mem.long = Math.max(old, n); keep(ctx); hear(ctx, 'lost', { volume: 0.6 }); ctx.platform.event('game_over', { home: n });
    ctx.time.after(1, () => { const p = (this.over = new Panel(ctx, 60, 0.35)); p.veil('#2b1c3a80'); p.plate(0, 0, 620, 560, 'sheet'); p.text(0, 200, w.longEnd, 44, { color: PAL.wine, font: 'title', fit: 540 }); p.text(0, 104, w.served(n), 60, { color: PAL.ink, font: 'title', fit: 540 }); p.text(0, 24, n > old ? w.record : w.bestIs(old), 30, { color: '#6d5a86', fit: 540 }); p.button(0, -84, 420, 96, 'main', () => ctx.goto('play', this.setup), w.again, 36); p.button(0, -194, 300, 78, 'side', () => ctx.goto('panel'), w.panel, 28); p.back = () => ctx.goto('panel'); ctx.platform.mayLeave(true); });
  }
  private pause(): void {
    const { ctx, w } = this, p = (this.over = new Panel(ctx, 60)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }, rows: [string, () => void][] = [[w.help, () => { p.close(); this.over = helpSheet(ctx, () => this.pause()); }], [w.restart, () => ctx.goto('play', this.setup)], [w.panel, () => ctx.goto('panel')], [w.home, () => ctx.goto('title')]]; this.lift.go = this.lift.pour = false; this.touchOn = null;
    p.veil('#2b1c3aa0'); p.plate(0, 0, 580, 800, 'sheet'); p.text(0, 328, w.pause, 46, { color: PAL.wine, font: 'title', fit: 500 }); p.button(0, 222, 470, 98, 'main', close, w.resume, 38); rows.forEach(([t, fn], k) => p.button(0, 112 - k * 96, 470, 78, 'side', fn, t, 29)); musicButton(ctx, p, -280); p.back = close; ctx.platform.mayLeave(true);
  }
}
