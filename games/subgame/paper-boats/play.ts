// One race: fingers, keys or gamepads steer, pilots steer the others, the water shows what the rules did. Alone, two at
// one device with the screen in two halves, or with friends over the network (link.ts).
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Room } from '../../../engine/api/net';
import { FINISH, LIFT, RING, STAR, splash } from './effects';
import { Hud } from './hud';
import { Link } from './link';
import { Lobby } from './lobby';
import { GILT } from './skin';
import { H, PAL, TEAM, W } from './look';
import { Panel, dress } from './panel';
import { Pilot, Race, type News } from './rules';
import { build, rivals, starsFor, type Row } from './streams';
import { TEXT, langOf, pick, type Words } from './text';
import { Water } from './water';
import { hear } from './sounds';

const STEP = 1 / 60; // longest step of the rules, seconds

/** `face`: the two at one device sit opposite each other. */
export interface Setup { mode: 'solo' | 'two' | 'online'; level: number; row: Row; wax?: boolean; face?: boolean }
let asking = false;
/** Fetches the stream and begins the race. */
export async function raceOn(ctx: Ctx, setup: Omit<Setup, 'row'>): Promise<void> {
  if (asking) return;
  asking = true;
  try { ctx.goto('play', { ...setup, row: await ctx.content.get<Row>('streams', setup.level) } satisfies Setup); } finally { asking = false; }
}
export interface Saved { stars: number[]; best: number[] }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('streams', { stars: [], best: [] });
export const clock = (t: number): string => { const n = Math.round(t * 10) / 10; return `${Math.floor(n / 60)}:${String(Math.floor(n % 60)).padStart(2, '0')}.${Math.floor((n * 10) % 10)}`; };

/** One player at this device: which boat, and where it is told to go. */
class Helm {
  want: number;
  private finger = -1;
  private from = 0;
  private keyed = false;
  /** `half`: 1 only fingers on the upper half of the screen, -1 the lower half, 0 all. */
  constructor(private ctx: Ctx, private race: Race, readonly boat: number, private half: number, private turned: boolean, private sticks: string[]) { this.want = race.boats[boat].x; }
  drop(): void { this.finger = -1; }
  /** A drag moves the place the boat steers to; the finger may be anywhere. */
  steer(): void {
    const { input } = this.ctx, me = this.race.boats[this.boat], dir = this.sticks.reduce((a, s) => a + input.stick(s).x, 0);
    if (Math.abs(dir) > 0.2) { this.want = me.x + Math.max(-1, Math.min(1, dir)) * 3; this.keyed = true; this.finger = -1; }
    else if (this.keyed) { this.keyed = false; this.want = me.x + me.vx * 0.2; }
    for (const f of input.pointers) {
      if (f.pressed && this.finger < 0 && (!this.half || f.y * this.half > 0)) { this.finger = f.id; this.from = f.x; }
      if (f.id !== this.finger) continue;
      this.want += ((f.x - this.from) / W) * (this.turned ? -12 : 12); this.from = f.x;
      if (!f.down) this.finger = -1;
    }
    if (this.finger >= 0 && !input.pointers.some((f) => f.id === this.finger)) this.finger = -1;
    this.want = Math.max(-5, Math.min(5, this.want));
  }
}

export class Play {
  readonly race: Race;
  readonly pilots: Pilot[];
  /** The boats that are steered at this device. */
  readonly helms: Helm[];
  readonly link: Link | null = null;
  private level: number;
  private water: Water;
  private words: Words;
  private bar: Panel;
  private huds: Hud[];
  private dots: Actor[] = [];
  private track: { x: number; y: number; w: number };
  private fire: Fx;
  private menu: Panel | null = null;
  /** Seconds until the start. */
  private count = 3.4;
  private said = 4;
  private after: number[];
  private done = false;
  private rows: { all: Actor[]; time: Actor }[] = [];
  private top = 0;
  /** Result of a race between people: its title, and the button that waits for the last boat. */
  private head: Actor | null = null;
  private last: (() => void) | null = null;

  constructor(private ctx: Ctx, private setup: Setup, private room: Room | null) {
    const w = (this.words = TEXT[langOf(ctx)]), level = (this.level = setup.level), stream = build(level, setup.row), { random } = ctx, { mode } = setup, two = mode === 'two', face = two && !!setup.face;
    this.race = new Race(stream, mode !== 'solo');
    this.race.boats[0].wax = !!setup.wax;
    if (room?.round) this.link = new Link(room, this.race);
    const eyes = this.link ? [this.link.me] : two ? [0, 1] : [0];
    const natures = rivals(setup.row.skill);
    this.pilots = this.race.boats.map((_, i) => new Pilot(natures[(i + 2) % 3], () => random.next()));
    this.helms = eyes.map((i, k) => new Helm(ctx, this.race, i, two ? (k ? -1 : 1) : 0, face && !k, two ? [k ? 'move2' : 'move'] : ['move', 'move2']));
    this.after = eyes.map(() => 0);
    this.fire = dress(ctx);
    this.water = new Water(ctx, stream, Math.floor(level / 2), this.race, this.fire, eyes, face); this.water.sounding = true;
    ctx.audio.music('stream', { volume: 0.42 });
    ctx.platform.event('level_start', { level: level + 1, mode });

    const b = (this.bar = new Panel(ctx, 38, 0)), top = two ? 0 : H / 2 - 48, right = W / 2 - 50;
    const t = (this.track = two ? { x: -44, y: 0, w: 346 } : { x: 0, y: H / 2 - 104, w: 420 });
    b.button(right, top, 78, two ? 62 : 72, 'plaque', () => this.pause());
    for (const d of [-9, 9]) b.plate(right + d, top, 8, 26, '#ffe9b8', 3, 5);
    b.board(t.x, t.y, t.w + 56, 26, 'frame');
    [3, 2, 1, 0].forEach((i) => { this.dots[i] = b.dot(0, t.y, eyes.includes(i) ? 11 : 8, TEAM[i], eyes.includes(i) ? 5 : 3); });
    eyes.forEach((i) => { this.dots[4 + i] = b.dot(0, t.y, 13, PAL.paper, 4); });
    this.huds = eyes.map((i, k) => new Hud(ctx, b, w, i, two ? (k || face ? 0 : H / 2) : H / 2, face && !k, two, two ? String(k + 1) : String(level + 1)));
    const hints = [...(setup.wax ? [w.waxed] : []), ...(w.hints[level + 1] ?? [])];
    this.huds.forEach((h, k) => h.hints((two ? [face ? w.dragHint : k ? w.rightHint : w.leftHint, ...hints.slice(level ? 0 : 1)] : hints).map((x) => pick(ctx, x))));
    if (this.link) {
      const names = w.boats;
      this.link.onNews = (what, i) => {
        if (what === 'lost') { this.huds[0].say(w.troubles.offline, 9); ctx.time.after(2.5, () => ctx.goto('title', 'home')); }
        else if (!this.done) this.huds[0].say(what === 'gone' ? w.left.replace('#', names[i]) : what === 'down' ? w.broken : w.back2, what === 'down' ? 30 : 3);
        if (what === 'gone' || what === 'lost') this.last?.();
      };
    }
    this.show(0);
  }

  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  /** Everybody at this device has arrived. */
  private get home(): boolean { return this.helms.every((h) => this.race.boats[h.boat].time > 0); }

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer, { race, link } = this;
    this.bar.update(dt);
    if (this.menu) {
      this.menu.update(dt);
      if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys();
      // The others do not wait: a race over the network goes on behind the menu.
      if (!this.done && !link) return;
    } else if (!this.home) {
      if (input.pressed('pause') || input.pointers.some((f) => f.pressed && this.bar.press(f.x, f.y))) { if (!this.menu) this.pause(); if (!link) return; }
      else for (const h of this.helms) h.steer();
    }
    if (this.count > -0.8) {
      this.count = link ? -link.clock : this.count - dt;
      const n = Math.ceil(this.count), spoken = n !== this.said && n <= 3 && this.count > -0.8;
      if (spoken) { this.said = n; if (n >= 0) { hear(this.ctx, n > 0 ? 'ready' : 'go', { volume: 0.7 }); if (!n) race.boats.forEach((_, i) => this.water.show(RING, i, 0, { scale: 1.3 })); } }
      for (const h of this.huds) h.count(this.count, spoken && n >= 0);
    }
    const time = link ? link.before(dt) : this.count <= 0 ? Math.min(dt, 0.1) : 0;
    if (time > 0) {
      // As many steps as the frame needs, all alike and none left over: a rest carried to the next frame shows as a jerk.
      const steps = Math.max(1, Math.ceil(time / STEP - 0.1)), step = time / steps;
      for (let k = 0; k < steps; k++) {
        const wants = race.boats.map((_, i) => this.helms.find((h) => h.boat === i)?.want ?? (link && !link.own[i] ? 0 : this.pilots[i].think(race, i, step)));
        for (const n of race.step(step, wants, link?.own)) { link?.hit(n); this.heard(n); }
      }
    }
    if (link) for (const n of link.news()) this.heard(n);
    this.helms.forEach((h, k) => { if (race.boats[h.boat].time) this.after[k] += dt; });
    const dreams = race.boats.map((_, i) => !this.helms.some((h) => h.boat === i) && (link && !link.own[i] ? link.dreams[i] : this.pilots[i].dreaming > 0));
    link?.after(dt, dreams);
    this.water.update(dt, dreams, this.after.map((a) => Math.min(1, a / 2.5) ** 2 * 0.8));
    this.show(dt);
    if (!this.done && this.home && Math.min(...this.after) > 2.4) { this.done = true; void (this.setup.mode === 'solo' ? this.result() : this.together()); }
  }
  private heard(n: News): void { this.hear(n); if (n.what === 'finish' && this.rows.length) this.list(); }

  private hear(n: News): void {
    const { boats } = this.race, b = boats[n.boat], own = (i: number): boolean => this.helms.some((h) => h.boat === i), mine = own(n.boat) || (n.what === 'knock' && own(n.other)), far = Math.min(...this.helms.map((h) => Math.abs(b.s - boats[h.boat].s)));
    this.water.react(n);
    if (far > 40) return;
    const loud = mine ? 0.8 : Math.max(0.05, 0.3 - far * 0.01);
    if (n.what === 'bump' || n.what === 'bank') {
      hear(this.ctx, 'bump', { volume: loud }); this.water.show(splash(mine ? 1 : 0.6), n.boat, 0.2);
      const duck = this.race.stream.bars.some((o) => o.kind === 'duck' && Math.abs(o.s - b.s) < 2.5);
      if (duck) hear(this.ctx, 'quack', { volume: loud });
    } else if (n.what === 'splash') { hear(this.ctx, 'splash', { volume: loud }); this.water.show(splash(1.1), n.boat, 0.1); }
    else if (n.what === 'glide') { hear(this.ctx, 'glide', { volume: loud }); if (mine) this.water.show(LIFT, n.boat, 0.5, { scale: 0.7 }); }
    else if (n.what === 'pad') hear(this.ctx, 'pad', { volume: loud });
    else if (n.what === 'knock') hear(this.ctx, 'knock', { volume: loud });
    else if (mine) {
      this.water.show(FINISH, n.boat, 1);
      hear(this.ctx, this.race.order[0] === n.boat ? 'win' : 'end', { volume: 0.85 });
      if (this.home) { for (const a of this.bar.all) a.visible = false; this.bar.open = false; }
    }
  }

  private show(dt: number): void {
    const { race, track: t } = this;
    if (!this.home) for (const h of this.huds) h.update(dt, race, this.water);
    race.boats.forEach((b, i) => { this.dots[i].x = t.x - t.w / 2 + Math.min(1, b.s / race.stream.finish) * t.w; if (this.dots[4 + i]) this.dots[4 + i].x = this.dots[i].x; });
  }

  pause(): void {
    const { ctx, words: w, setup, room } = this, m = (this.menu = new Panel(ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#0c2a38b0', 0);
    m.board(0, 60, 470, 440);
    ctx.platform.mayLeave(true);
    m.title(0, 212, room ? w.menu : w.pause, 50);
    if (room) m.text(0, 166, w.goesOn, 21, PAL.dim, 'center', 400);
    m.button(0, room ? 88 : 112, 350, 80, 'main', () => { this.tap(); m.close(); this.menu = null; for (const h of this.helms) h.drop(); ctx.platform.mayLeave(false); }, w.resume, 30);
    if (room) { m.button(0, -20, 350, 74, 'side', () => { this.tap(); room.leave(); ctx.goto('title', 'home'); }, w.leave); return; }
    m.button(0, 20, 350, 74, 'side', () => { this.tap(); ctx.goto('play', { ...setup, wax: false }); }, w.retry);
    m.button(0, -68, 350, 74, 'side', () => { this.tap(); if (setup.mode === 'two') ctx.goto('two'); else ctx.goto('map'); }, setup.mode === 'two' ? w.other : w.home);
  }

  private list(): void {
    this.race.order.forEach((i, k) => {
      const row = this.rows[i], b = this.race.boats[i];
      for (const a of [...row.all, row.time]) a.y = this.top - k * (this.setup.mode === 'solo' ? 44 : 62);
      row.time.setText(b.time ? clock(b.time) : this.words.racing);
    });
    this.last?.();
  }

  private async result(): Promise<void> {
    const { ctx, words: w, level, race } = this, me = race.boats[0], place = race.order.indexOf(0) + 1, saved = loadSaved(ctx), before = saved.best[level] ?? 0, stars = Math.max(0, starsFor(place));
    const time = Math.round(me.time * 100) / 100, better = !before || time < before;
    // Points: metres in ten seconds; the platform adds them up over the streams. A slow race counts too, as long as it was rowed to the end.
    const verdict = await ctx.content.result('streams', level, { won: stars > 0, score: Math.round((race.stream.finish / time) * 10) });
    if (verdict.ok) {
      if (better) saved.best[level] = time;
      saved.stars[level] = Math.max(saved.stars[level] ?? 0, stars);
      ctx.save.set('streams', saved);
    }
    ctx.platform.event(stars ? 'level_complete' : 'level_fail', { level: level + 1, score: place });
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), last = level + 1 >= ctx.content.count('streams'), next = !last && ctx.content.open('streams', level + 1), y = 90;
    m.board(0, y + 86, 510, 520);
    m.title(0, y + 282, last && stars ? w.end : w.place[place - 1], last && stars ? 34 : 52);
    for (let i = 0; i < 3; i++) {
      const x = -84 + i * 84, a = m.star(x, y + 208, i === 1 ? 31 : 25, false);
      if (i < stars) ctx.time.after(0.3 + i * 0.28, () => { if (!a.alive) return; a.alpha = 1; a.scaleX = a.scaleY = 1.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); this.fire.burst(STAR, x, y + 208, { layer: 58 }); });
    }
    // Those who are still on the way get their time, and perhaps another place, when they arrive.
    m.plate(0, y + 140 - (place - 1) * 44, 420, 42, '#ffffff26', 12, 1);
    for (let k = 0; k < 4; k++) m.text(-192, y + 140 - k * 44, String(k + 1), 24, PAL.dim, 'left');
    this.rows = race.boats.map((_, i) => ({ all: [m.dot(-160, 0, 10, TEAM[i], 4), m.text(-136, 0, w.crew[i], 24, PAL.paper, 'left')], time: m.text(150, 0, w.racing, 24) }));
    this.top = y + 140;
    this.list();
    m.text(0, y - 58, better && before ? w.newBest : before ? `${w.record} ${clock(before)}` : '', 22, PAL.gold);
    m.text(0, y - 110, stars || next ? '' : w.again, 22, PAL.gold);
    if (next) m.button(0, -236, 360, 80, 'main', () => { this.tap(); void raceOn(ctx, { mode: 'solo', level: level + 1 }); }, w.next, 30);
    else if (place > 1 && ctx.platform.ads.rewardReady) m.button(0, -236, 440, 80, 'main', async () => {
      m.open = false;
      const seen = await ctx.platform.ads.reward();
      m.open = true;
      if (seen) void raceOn(ctx, { mode: 'solo', level, wax: true });
    }, w.wax, 24);
    m.button(-98, -326, 184, 74, next ? 'side' : 'main', () => { this.tap(); void raceOn(ctx, { mode: 'solo', level }); }, w.retry, 23);
    m.button(98, -326, 184, 74, 'side', () => { this.tap(); ctx.goto('map'); }, w.home, 23);
  }

  /** The result of a race between people: no stars, only the order. */
  private async together(): Promise<void> {
    const { ctx, words: w, level, race, room, link, setup } = this, people = (i: number): boolean => (link ? link.person(i) : i < 2);
    this.menu?.close(); this.menu = null; this.ctx.platform.mayLeave(false);
    if (room) Lobby.over = link!.round.seed;
    ctx.platform.event('level_complete', { level: level + 1, mode: setup.mode });
    await ctx.platform.ads.break();
    const m = (this.menu = new Panel(ctx, 50, 0.35)), y = 90;
    m.board(0, y + 50, 510, 460);
    // Rows by place: whose boat it is stands behind the name.
    for (let k = 0; k < 4; k++) m.text(-196, y + 120 - k * 62, String(k + 1), 26, PAL.dim, 'left');
    this.rows = race.boats.map((_, i) => {
      const me = this.helms.findIndex((h) => h.boat === i), note = me >= 0 ? (link ? w.you : String(me + 1) + 'P') : people(i) ? '' : w.cpu;
      const name = m.text(-102, 0, w.boats[i], 25, me >= 0 ? PAL.gold : PAL.paper, 'left'), all = [m.picture(-138, 0, 'face' + i, 54), name];
      if (note) { const a = m.text(0, 0, note, 18, PAL.dim); a.x = name.x + name.width / 2 + 10 + a.width / 2; all.push(a); }
      return { all, time: m.text(158, 0, w.racing, 24) };
    });
    this.top = y + 120;
    const next = m.button(0, -210, 380, 84, 'main', () => { if (link && !link.over) return; this.tap(); if (room) ctx.goto('online'); else ctx.goto('play', setup); }, room ? w.toRoom : w.retry, 30);
    m.button(0, -306, 300, 74, 'side', () => { this.tap(); room?.leave(); ctx.goto(room ? 'title' : 'two', 'home'); }, room ? w.leave : w.other, 26);
    let title = '';
    this.last = () => {
      const first = race.order.filter(people)[0], text = link ? w.place[race.order.indexOf(link.me)] : w.wins.replace('#', w.boats[first]);
      if (text !== title) { title = text; this.head = m.swap(this.head, 0, y + 214, text, 48, PAL.paper, 420, { font: 'title', ...GILT }); }
      for (const a of next.parts) a.alpha = link && !link.over ? 0.5 : 1;
    };
    this.list();
  }
}
