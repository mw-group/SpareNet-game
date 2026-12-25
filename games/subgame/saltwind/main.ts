// Saltwind Flyers: small aeroplanes between ten islands, twelve jobs and a free sky.
//
// world.ts     where the islands lie and how high the ground is
// flight.ts    how the aeroplanes fly, in steps of 1/60 second, and the helping hand of the easy handling
// bump.ts      what can be flown into; solids.ts, written by blender/isles.py, says where it stands
// missions.ts  the rules of a job; pilot.ts flies them by itself (check-missions.mjs)
// content/     the twelve jobs and the balloons, kept by the platform and not in the game's files
// view.ts      the picture of the world; panel.ts the instruments, chart, marker and radio; boom.ts a crash
// menu.ts      title, jobs, free flight, help; look.ts colours and plates; words.ts every word in three languages
// blender/     makes the islands and aeroplanes; make-world.mjs, make-pictures.py the rest; sound/make.py the sounds

import { defineGame, type Actor, type Ctx, type Loop, type SceneDef } from '../../../engine/api/core';
import { fx, type Fx, type ParticleDef } from '../../../engine/api/fx';
import { skin } from '../../../engine/api/skin';
import { BIT_FILES } from './boom';
import { clamp, FREE, Helper, type Hands, type V3 } from './flight';
import { COLORS, ENAMEL, HOURS, IMAGES } from './look';
import { choice, flyFree, flyJob, Focus, free, help, jobCount, jobInfo, jobs, saved, star, title, type Free, type Item, type Order } from './menu';
import { Trip, type News, type Weather } from './missions';
import { Chart, Dials, langOf, Marker, Radio, rect, shout, write, type Lang } from './panel';
import { hear, MUSIC, SOUNDS } from './sounds';
import { ISLE_FILES, PLANE_FILES, View, type Look } from './view';
import { CRASHES, ENDS, TEXT, TIPS, TOUCH, keyed } from './words';
import { field, FIELDS, land } from './world';

const STEP = 1 / 60;

const SPARKLE: ParticleDef = { look: 'star', count: 14, life: [0.4, 0.8], speed: [80, 260], drag: 3, size: [22, 3], color: ['#fff6d8', '#ffc84a', '#ff9a3c'], pickColor: true, spin: [40, 160] };
const HALO: ParticleDef = { look: 'ring', count: 1, life: 0.5, size: [60, 420], grow: 'out', color: '#ffe9a8', alpha: [0.7, 0], sizeVary: 0 };
const FOAM: ParticleDef[] = [
  { look: 'drop', count: 34, life: [0.6, 1.1], speed: [160, 460], angle: 90, spread: 80, gravity: 760, size: [18, 8], color: ['#ffffff', '#a9dcec'], alpha: [0.9, 0.8, 0], face: 'flight' },
  { look: 'smoke', count: 10, life: [0.7, 1.4], speed: [30, 130], angle: 90, spread: 150, drag: 2, size: [30, 90], color: '#eaf7fb', alpha: [0.7, 0.4, 0] },
];
const PUFF: ParticleDef = { look: 'smoke', count: 6, life: [0.4, 0.9], speed: [20, 80], angle: 90, spread: 160, drag: 3, size: [14, 44], color: '#f3ead8', alpha: [0.5, 0.3, 0] };
const DUST: ParticleDef = { look: 'smoke', count: 16, life: [0.8, 1.6], speed: [30, 150], angle: 90, spread: 170, drag: 2.4, size: [30, 110], color: ['#d9c7a2', '#b7a588'], alpha: [0.7, 0.4, 0] };

/** Falling streaks in front of the picture. */
class Rain {
  private drops: Actor[] = []; private how = 0;
  constructor(private ctx: Ctx) {}
  update(want: number, dt: number, air: number): void {
    this.how += clamp(want - this.how, -dt * 0.2, dt * 0.2);
    if (this.how <= 0.01 && !this.drops.length) return;
    while (this.drops.length < 46) { const a = rect(this.ctx, (Math.random() - 0.5) * 980, (Math.random() - 0.5) * 560, 1.6, 34 + Math.random() * 26, '#e6f1f6', 20); a.state.v = 620 + Math.random() * 280; this.drops.push(a); }
    // The faster the flight, the more the drops come from the middle of the picture.
    const out = clamp(air / 70, 0, 1) * 1.1;
    for (const a of this.drops) {
      const v = a.state.v as number, vx = a.x * out * 1.5 - 60, vy = -v * (1 - out * 0.45) + a.y * out * 1.2;
      a.x += vx * dt; a.y += vy * dt; a.angle = (Math.atan2(vy, vx) * 180) / Math.PI + 90; a.alpha = 0.3 * this.how;
      if (a.y < -290 || Math.abs(a.x) > 500 || a.y > 300) { a.x = (Math.random() - 0.5) * 900; a.y = 80 + Math.random() * 200; }
    }
  }
}

/** Engine, wind and rain run all the time; how fast they run gives the pitch. */
class Hum {
  private loops: Record<string, Loop | null> = {};
  constructor(private ctx: Ctx) {}
  private set(name: string, volume: number, rate: number): void {
    const l = (this.loops[name] ??= volume > 0.004 ? this.ctx.audio.loop(name, { volume: 0, rate }) : null);
    if (l) { l.volume = volume; l.rate = rate; }
  }
  private power = 0;
  /** `power` below 0: the engine is off. `quiet`: under a window. */
  update(dt: number, power: number, air: number, inside: boolean, rain: number, quiet = false): void {
    const k = quiet ? 0.2 : 1;
    // An engine takes a moment to follow the lever.
    this.power += (Math.max(-0.4, power) - this.power) * (1 - Math.exp(-4 * dt));
    this.set('engine', clamp(0.13 + this.power * 0.15, 0, 0.32) * (power < 0 ? clamp(1 + this.power * 2.5, 0, 1) : 1) * (inside ? 1.15 : 0.9) * k, 0.74 + this.power * 0.62 + clamp(air / 400, 0, 0.2));
    this.set('wind', clamp((air - 12) / 90, 0, 1) * 0.3 * k, 0.8 + clamp(air / 130, 0, 0.7));
    this.set('rain', rain * 0.28 * k, 1);
  }
}

interface Flight {
  lang: Lang; trip: Trip; view: View; helper: Helper; hands: Hands; easy: boolean; flip: boolean;
  dials: Dials; chart: Chart; marker: Marker; radio: Radio; rain: Rain; hum: Hum; light: Fx;
  /** Which job, counted from 0; null in the free sky. */
  job: number | null; free: Free | null; balloons: V3[]; rest: number; look: Look;
  /** A window over the flight: paused, down, or done. */
  window: { focus: Focus; end(): void } | null; over: number;
  soft: { x: number; y: number }; warn: number; beep: number; lost: number; pull: number; gold: Set<number>;
}
let now: Flight | null = null;

function begin(ctx: Ctx, data: unknown): Flight {
  const d = data as Order, me = saved(ctx), def = d.job?.def ?? null, f = d.free ?? null, balloons = d.balloons ?? [];
  const gold = new Set(me.gold);
  let trip: Trip;
  if (def) trip = new Trip(def, def.plane, def.weather);
  else {
    const p = field(f!.place), rough = f!.sky === 'storm' ? 0.8 : f!.sky === 'rain' ? 0.5 : 0.1, speed = f!.sky === 'storm' ? 8 : f!.sky === 'rain' ? 6 : 2;
    // In the air: before the end of the strip that has no mountain behind it, and high enough.
    const hill = (h: number): number => { const a = (h * Math.PI) / 180; return Math.max(...[300, 600, 900, 1200, 1500, 1800].map((m) => land(p.x - Math.sin(a) * m, p.z - Math.cos(a) * m))); };
    const heading = hill(p.heading) <= hill(p.heading + 180) ? p.heading : (p.heading + 180) % 360, a = (heading * Math.PI) / 180, w: Weather = { sky: f!.sky, wind: { from: heading, speed, rough } };
    trip = new Trip(null, f!.plane, w, f!.air ? { at: [p.x - Math.sin(a) * 1500, Math.max(p.y + 200, hill(heading) + 100), p.z - Math.cos(a) * 1500] as V3, heading, speed: 45 } : { field: f!.place });
  }
  const view = new View(ctx, trip, me.easy, def ? null : gold, balloons), lang = langOf(ctx);
  view.lean = me.easy ? 0 : 0.35;
  const look = ctx.save.get<Look>('salt.look', 'chase');
  return {
    lang, trip, view, helper: new Helper(), hands: { ...FREE, throttle: trip.plane.onGround ? 0 : 0.6 }, easy: me.easy, flip: me.flip, dials: new Dials(ctx, trip), chart: new Chart(ctx, trip), marker: new Marker(ctx), radio: new Radio(ctx, lang), rain: new Rain(ctx), hum: new Hum(ctx), light: fx(ctx, { layer: 50 }),
    job: d.job?.n ?? null, free: f, balloons, rest: 0, look, window: null, over: 0, soft: { x: 0, y: 0 }, warn: 0, beep: 0, lost: 0, pull: 1.5, gold,
  };
}

/** Read the controls into the hands on stick and throttle. */
function read(ctx: Ctx, f: Flight, dt: number): void {
  const i = ctx.input, h = f.hands, p = f.trip.plane, s = i.stick('fly'), q = i.stick('power');
  const gas = (Math.abs(q.y) > 0.2 ? q.y : 0) + (i.down('gasUp') ? 1 : 0) - (i.down('gasDown') ? 1 : 0);
  h.throttle = clamp(h.throttle + clamp(gas, -1, 1) * dt * 0.7, 0, 1);
  h.brake = gas < -0.2 && h.throttle <= 0.02 && p.onGround ? 1 : 0;
  if (i.pressed('flaps')) { h.flaps = ((h.flaps + 1) % 3) as 0 | 1 | 2; hear(ctx, 'flaps', { volume: 0.4 }); }
  if (i.down('trimUp')) h.trim = clamp(h.trim + dt * 0.3, -1, 1);
  if (i.down('trimDown')) h.trim = clamp(h.trim - dt * 0.3, -1, 1);
  // Keys are all or nothing; the stick of an aeroplane is not.
  const y = s.y * (f.flip ? -1 : 1), rate = f.easy ? 5 : 3.4;
  f.soft.x += clamp(s.x - f.soft.x, -dt * rate, dt * rate); f.soft.y += clamp(y - f.soft.y, -dt * rate, dt * rate);
  h.rudder = Math.abs(q.x) > 0.2 ? q.x : 0;
}
function control(f: Flight): Hands {
  const p = f.trip.plane, h = f.hands;
  if (f.easy) return f.helper.fly(p, f.soft.x, f.soft.y, h);
  if (p.onGround) return { ...h, roll: 0, rudder: clamp(h.rudder + f.soft.x, -1, 1), lift: Math.max(0, f.soft.y) };
  return { ...h, roll: f.soft.x, lift: f.soft.y, rudder: clamp(h.rudder + p.slip * 1.1, -1, 1) };
}

function tell(ctx: Ctx, f: Flight, e: News): void {
  const { lang, light, trip } = f, play = (n: string, volume = 0.6, rate = 1): void => hear(ctx, n, { volume, rate });
  const here = f.view.spot(trip.plane.p) ?? { x: 0, y: -40 };
  switch (e.kind) {
    case 'ring': play('ring', 0.55, 1 + (e.n - 1) * 0.04); light.burst([HALO, SPARKLE], here.x, here.y); shout(ctx, `${e.n} / ${e.of}`, 120, '#ffe08a', 30); break;
    case 'step': {
      const s = e.step;
      if (s && 'tip' in s) { f.radio.say((on) => keyed(TIPS[s.tip], lang, f.flip, on), s.kind === 'rise' ? 900 : 8, true); if (trip.at) play('step', 0.45); }
      break;
    }
    case 'touch': {
      play('chirp', 0.5); if (e.sink > 1.8) play('thump', clamp(e.sink / 5, 0.3, 0.9));
      if (f.look !== 'cockpit') light.burst(PUFF, here.x, here.y - 24);
      if (e.strip) shout(ctx, TOUCH.find(([v]) => e.sink <= v)![1][lang], 100, e.sink < 1.8 ? '#c8f5b4' : '#ffd28a', 28);
      break;
    }
    case 'let': play('drop'); ctx.time.after(0.5, () => play('chute', 0.45)); break;
    case 'parcel': play(e.good ? 'win' : 'oh', 0.5); shout(ctx, `${(e.good ? TEXT.good : TEXT.missed)[lang]}  ${Math.round(e.miss)} m`, 110, e.good ? '#c8f5b4' : '#ffd28a', 28); break;
    case 'quit': play('stop', 0.6); break;
    case 'weather': f.view.weather(e.to.sky, e.seconds); break;
    case 'end':
      if (e.end === 'crash') {
        f.over = 2.8; f.view.crash(); f.look = 'chase'; f.radio.hush();
        play('boom', 0.95); play('crash', 0.5);
        if (trip.plane.struck?.kind === 'sea') play('splash', 0.7);
        break;
      }
      f.over = 1.3;
      if (e.end === 'sea') { play('splash', 0.8); light.burst(FOAM, here.x, here.y); } else { play('crash', 0.7); light.burst(DUST, here.x, here.y - 10); }
      break;
    case 'done': f.over = 1.4; play('win', 0.7); break;
  }
}

/** A sheet with buttons over the flight, a little to the left so that the touch buttons do not cover it. */
const ASIDE = -44;
function sheet(ctx: Ctx, f: Flight, height: number, fill: (add: (a: Actor) => Actor, items: Item[], close: () => void) => void, first = 0): void {
  const actors: Actor[] = [], items: Item[] = [], s = skin(ctx, ENAMEL);
  const buttons: { remove(): void }[] = [], add = (a: Actor): Actor => { actors.push(a); a.x += ASIDE; return a; };
  add(rect(ctx, 0, 0, 1500, 900, '#0f2436', 150)).alpha = 0.45;
  add(s.panel({ x: 0, y: 0, width: 490, height, layer: 151 }));
  const end = (): void => { actors.forEach((a) => a.kill()); buttons.forEach((b) => b.remove()); focus.end(); f.window = null; ctx.platform.mayLeave(false); };
  const put = (x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string): void => { buttons.push(choice(ctx, items, x + ASIDE, y, w, h, label, act, style, 160)); };
  sheetPut = put;
  fill(add, items, end);
  const focus = new Focus(ctx, items, 170);
  focus.start(first);
  f.window = { focus, end };
}
let sheetPut: (x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string) => void = () => undefined;

function anew(ctx: Ctx, f: Flight): void { if (f.job !== null) flyJob(ctx, f.job); else flyFree(ctx, f.free!); }
const leave = (ctx: Ctx, f: Flight): void => ctx.goto(f.job !== null ? 'jobs' : 'free', f.job !== null ? { n: f.job } : undefined);

function pause(ctx: Ctx, f: Flight): void {
  if (f.window || f.over > 0) return;
  const l = f.lang;
  sheet(ctx, f, 380, (add, _items, close) => {
    ctx.platform.mayLeave(true);
    add(write(ctx, 0, 140, TEXT.pause[l], 32, { layer: 161 }));
    sheetPut(0, 80, 300, 58, TEXT.resume[l], close, 'primary');
    sheetPut(-104, 12, 196, 50, TEXT.restart[l], () => anew(ctx, f));
    sheetPut(104, 12, 196, 50, TEXT.leave[l], () => leave(ctx, f));
    // Handling and the sense of the stick may be changed on the way.
    const redo = (): void => { close(); pause(ctx, f); };
    sheetPut(-104, -56, 196, 42, TEXT.easy[l], () => { ctx.save.set('salt.easy', true); f.easy = true; f.view.lean = 0; f.view.help(true); redo(); }, f.easy ? 'picked' : 'pick');
    sheetPut(104, -56, 196, 42, TEXT.real[l], () => { ctx.save.set('salt.easy', false); f.easy = false; f.view.lean = 0.35; f.view.help(false); redo(); }, f.easy ? 'pick' : 'picked');
    sheetPut(-104, -108, 196, 42, TEXT.upClimb[l], () => { ctx.save.set('salt.flip', false); f.flip = false; redo(); }, f.flip ? 'pick' : 'picked');
    sheetPut(104, -108, 196, 42, TEXT.upDive[l], () => { ctx.save.set('salt.flip', true); f.flip = true; redo(); }, f.flip ? 'picked' : 'pick');
    add(write(ctx, 0, -152, (f.easy ? TEXT.easyNote : TEXT.realNote)[l], 15, { font: 'text', color: COLORS.pale, layer: 161, width: 460 }));
  });
}

function down(ctx: Ctx, f: Flight): void {
  const l = f.lang, end = f.trip.plane.end as 'sea' | 'hard';
  sheet(ctx, f, 250, (add, _items, close) => {
    add(write(ctx, 0, 74, ENDS[end][l], 24, { layer: 161, width: 450 }));
    sheetPut(0, 4, 320, 60, TEXT.retry[l], () => {
      close();
      if (f.job !== null) f.trip.again();
      else {
        // Back on the nearest strip.
        const p = f.trip.plane, near = [...FIELDS].sort((a, b) => Math.hypot(a.x - p.p[0], a.z - p.p[2]) - Math.hypot(b.x - p.p[0], b.z - p.p[2]))[0];
        p.park(near); p.power = 0; p.w = [0, 0, 0];
      }
      f.hands = { ...FREE, throttle: f.trip.plane.onGround ? 0 : Math.max(0.4, f.trip.plane.power) };
      f.soft = { x: 0, y: 0 }; f.helper = new Helper(); f.view.weather(f.trip.weather.sky, 0); f.view.jump(); f.over = 0;
    }, 'primary');
    sheetPut(-92, -70, 172, 46, TEXT.restart[l], () => anew(ctx, f), 'small');
    sheetPut(92, -70, 172, 46, TEXT.leave[l], () => leave(ctx, f), 'small');
  });
}

/** After a crash the flight is over: from the beginning, or back to the list. */
function over(ctx: Ctx, f: Flight): void {
  const l = f.lang, kind = f.trip.plane.struck!.kind;
  if (f.job !== null) void ctx.content.result('jobs', f.job, { won: false });
  sheet(ctx, f, 270, (add) => {
    add(write(ctx, 0, 82, TEXT.over[l], 40, { color: COLORS.red, layer: 161, width: 460 }));
    add(write(ctx, 0, 34, CRASHES[kind][l], 20, { font: 'text', color: COLORS.pale, layer: 161, width: 450 }));
    sheetPut(0, -24, 320, 60, TEXT.again[l], () => anew(ctx, f), 'primary');
    sheetPut(0, -90, 260, 48, (f.job !== null ? TEXT.toJobs : TEXT.leave)[l], () => leave(ctx, f), 'small');
  });
}

async function finish(ctx: Ctx, f: Flight): Promise<void> {
  const l = f.lang, r = f.trip.result!, n = f.job!, { id, name } = jobInfo(ctx, n);
  const verdict = await ctx.content.result('jobs', n, { won: true, score: r.score });
  if (now !== f) return;
  if (verdict.ok) { const { stars } = saved(ctx); ctx.save.set('salt.stars', { ...stars, [id]: Math.max(stars[id] ?? 0, r.stars) }); }
  ctx.platform.event('level_end', { level: n + 1, stars: r.stars });
  const more = n + 1 < jobCount(ctx) && ctx.content.open('jobs', n + 1);
  sheet(ctx, f, 420, (add) => {
    add(write(ctx, 0, 166, name[l], 28, { layer: 161 }));
    const rows: [boolean, string, string][] = [
      [true, TEXT.doneStar[l], ''], [r.quick, TEXT.quickStar[l], `${Math.round(r.seconds)} / ${f.trip.def!.par}${TEXT.seconds[l]}`],
      [r.careful, TEXT.carefulStar[l], [r.sink !== null ? `${r.sink.toFixed(1)} m/s` : '', r.miss !== null ? `${Math.round(r.miss)} m` : ''].filter(Boolean).join(' · ')]];
    rows.forEach(([lit, word, note], i) => {
      const y = 106 - i * 48, a = add(star(ctx, -196, y, 40, lit, 161)), size = a.scaleX;
      add(write(ctx, -160, y, word, 21, { align: 'left', layer: 161 })); add(write(ctx, 212, y, note, 18, { font: 'text', align: 'right', color: COLORS.pale, layer: 161 }));
      if (!lit) return;
      a.scaleX = a.scaleY = 0.01;
      ctx.time.after(0.35 + i * 0.35, () => { if (!a.alive) return; hear(ctx, 'star', { volume: 0.5, rate: 1 + i * 0.12 }); f.light.burst(SPARKLE, -196 + ASIDE, y, { layer: 165, scale: 0.6 }); void a.tween({ scaleX: size, scaleY: size }, 0.3, 'back'); });
    });
    add(write(ctx, 0, -44, `${r.score}${TEXT.points[l]}`, 30, { color: COLORS.red, layer: 161 }));
    if (more) sheetPut(0, -104, 320, 60, TEXT.next[l], () => flyJob(ctx, n + 1), 'primary');
    sheetPut(-104, more ? -166 : -120, 196, 46, TEXT.again[l], () => anew(ctx, f), 'small');
    sheetPut(104, more ? -166 : -120, 196, 46, TEXT.list[l], () => ctx.goto('jobs', { n: more ? n + 1 : n }), 'small');
  });
}

const play: SceneDef = {
  controls: ['fly', 'gasUp', 'gasDown', 'flaps', 'view', 'drop'],
  enter(ctx, data) {
    const f = (now = begin(ctx, data));
    ctx.audio.music('sky', { volume: 0.45 });
    f.view.look = f.look;
    skin(ctx, ENAMEL).button({ x: -440, y: 236, width: 50, height: 44, label: 'II', style: 'dot', layer: 75, onTap: () => pause(ctx, f) });
    if (f.job === null) f.radio.say(TIPS.free[f.lang], 8);
    ctx.platform.event('level_start', { level: f.job === null ? 0 : f.job + 1 });
    f.dials.update(f.look, f.hands, 1);
  },
  update(ctx, dt) {
    const f = now;
    if (!f) return;
    const t = f.trip, p = t.plane, gone = p.end === 'crash';
    if (f.window) { f.window.focus.update(); if (ctx.input.pressed('pause') && !gone) f.window?.end(); f.view.draw(1, gone ? dt : 0); f.hum.update(dt, p.end || !p.engine ? -1 : p.power, p.air, f.look === 'cockpit', HOURS[f.view.sky].rain, true); return; }
    if (ctx.input.pressed('pause')) { pause(ctx, f); return; }
    read(ctx, f, dt);
    if (ctx.input.pressed('view') && !gone) { f.look = f.look === 'chase' ? 'cockpit' : 'chase'; f.view.look = f.look; ctx.save.set('salt.look', f.look); }
    if (ctx.input.pressed('drop')) t.drop();
    f.rest = Math.min(f.rest + dt, 5 * STEP);
    while (f.rest >= STEP) {
      f.rest -= STEP;
      t.tick(control(f)); f.view.after();
      for (const e of t.news.splice(0)) tell(ctx, f, e);
      if (f.job === null) balloons(ctx, f);
    }
    const part = f.rest / STEP;
    f.view.draw(part, dt);
    f.dials.update(f.look, f.hands, 1 - Math.exp(-dt * 9));
    f.chart.update(); f.radio.update(dt);
    const rolling = t.step?.kind === 'land' && p.onGround;
    f.marker.update(f.view, rolling ? null : t.goal, f.look === 'cockpit' ? -100 : -150);
    f.rain.update(HOURS[f.view.sky].rain, dt, f.look === 'cockpit' ? p.air : p.air * 0.6);
    f.hum.update(dt, p.end || !p.engine ? -1 : p.power, p.air, f.look === 'cockpit', HOURS[f.view.sky].rain);
    // Fast enough on the runway and still rolling: say once more which key lifts the nose.
    if (p.onGround && !rolling && f.hands.throttle > 0.5 && p.air > p.type.stall * 1.25) { f.pull -= dt; if (f.pull <= 0) { f.pull = 25; f.radio.say((on) => keyed(TIPS.pull, f.lang, f.flip, on), 900, true); } }
    // Warnings: the wing lets go, or nothing but sea ahead.
    f.warn -= dt; f.beep -= dt; f.lost -= dt;
    if ((p.stalled || (!f.easy && !p.onGround && p.air < p.type.stall * 1.08)) && !p.end && f.beep <= 0) { f.beep = 0.5; hear(ctx, 'stall', { volume: 0.4 }); if (p.stalled && f.warn <= 0) { f.warn = 3; shout(ctx, keyed(TEXT.stall, f.lang, f.flip, ctx.input.device), 100, '#ffb08a', 28); } }
    if (Math.max(Math.abs(p.p[0]) - 7800, Math.abs(p.p[2]) - 7000) > 0 && f.lost <= 0) { f.lost = 25; f.radio.say(TEXT.far[f.lang], 6, true); }
    if (f.over > 0) { f.over -= dt; if (f.over <= 0) { if (t.result) void finish(ctx, f); else if (gone) over(ctx, f); else if (p.end) down(ctx, f); } }
  },
  leave() { now = null; },
};

function balloons(ctx: Ctx, f: Flight): void {
  const p = f.trip.plane.p;
  f.balloons.forEach((b, n) => {
    if (f.gold.has(n) || Math.hypot(b[0] - p[0], b[1] - p[1], b[2] - p[2]) > 17) return;
    f.gold.add(n); f.view.take(n); ctx.save.set('salt.gold', [...f.gold]);
    hear(ctx, 'balloon', { volume: 0.6 });
    const at = f.view.spot(b) ?? { x: 0, y: 0 };
    f.light.burst([HALO, SPARKLE], at.x, at.y);
    shout(ctx, `${TEXT.balloons[f.lang]}  ${f.gold.size} / ${f.balloons.length}`, 110);
  });
}

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    sheets: { horizon: { file: 'horizon.png', frameWidth: 240, frameHeight: 240, anims: Object.fromEntries(Array.from({ length: 49 }, (_, i) => [`p${i}`, { frames: [i], fps: 1 }])) } },
    sounds: SOUNDS,
    music: MUSIC,
    models: { ...PLANE_FILES, ...BIT_FILES, ...ISLE_FILES },
    fonts: { num: 'fonts/title.ttf', sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' }, text: 'fonts/text.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/sign-zh.ttf' } },
  },
  actions: {
    fly: { kind: 'stick', label: 'Fly', keys: 'arrows' },
    power: { kind: 'stick', label: 'Power and rudder', keys: 'wasd' },
    gasUp: { kind: 'button', label: '▲', keys: ['KeyE'] },
    gasDown: { kind: 'button', label: '▼', keys: ['KeyQ'] },
    flaps: { kind: 'button', label: 'F', keys: ['KeyF'] },
    view: { kind: 'button', label: 'C', keys: ['KeyC'] },
    drop: { kind: 'button', label: '●', keys: ['Space'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    trimUp: { kind: 'button', label: 'Trim up', keys: ['PageUp'] },
    trimDown: { kind: 'button', label: 'Trim down', keys: ['PageDown'] },
  },
  scenes: { title, jobs, free, help, play },
  start: 'title',
});
