// One race on the screen: it moves the riders in steps of 1/60 second, whoever steers them, and shows the end.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { fx, type Fx, type ParticleDef } from '../../../engine/api/fx';
import { net } from '../../../engine/api/net';
import { skin } from '../../../engine/api/skin';
import { CAST, type RiderId } from './cast';
import { Ears } from './ears';
import { Player } from './hands';
import { Chart, Hud, Lights } from './hud';
import { Link, type Start } from './link';
import { COLORS, has, METAL } from './look';
import { hear } from './sounds';
import { Rival, STRENGTH, type Level } from './rival';
import { Race, TICK, type Hands, type News } from './rules';
import { fetchTrack, ORDER, track, trackHere, type TrackId } from './tracks';
import { called, clock, langOf, LIGHT, nth, Page, rect, write, type Lang } from './ui';
import { fetchLand, landHere, View } from './view';
import { BUTTONS, held, TEXT, THING_HOW, THING_NAMES, TRACKS } from './words';

export interface Setup {
  mode: 'one' | 'two' | 'net'; track: TrackId; riders: RiderId[];
  /** Which of the riders are people at this machine. */
  mine: number[]; level: Level; aid: boolean;
  /** A tour over all tracks: the points so far, one number for each rider. */
  tour?: { points: number[] };
}
export const POINTS = [10, 7, 5, 3, 2, 1];
const CONFETTI: ParticleDef = { look: 'paper', count: 70, life: [1.6, 2.8], speed: [160, 520], angle: 90, spread: 120, gravity: 420, drag: 1.4, size: [14, 10], color: ['#e8574a', '#f2b33d', '#fffaf0', '#3f9bd0', '#57b072'], pickColor: true, spin: [80, 300], alpha: [1, 1, 0] };

interface Game {
  setup: Setup; race: Race; view: View; huds: Hud[]; players: Player[]; rivals: (Rival | null)[]; chart: Chart; lights: Lights[]; ears: Ears; fx: Fx; link: Link | null;
  /** The quick start is still to be told, for each person here. */
  tellQuick: (string | null)[];
  rest: number; page: Page | null; over: number; ended: boolean; lang: Lang; places: number[]; hush: number; offFor: number[]; draftSaid: number;
}
let now: Game | null = null;
/** Counts the comings and goings: whoever has left while a road was still on its way does not start it any more. */
let visits = 0;
/** For the automatic test rides: steers instead of the people. */
export const helper: { ride: boolean } = { ride: false };

/** The keys, told before the first few races, in the words of what the player has in the hands. */
function keys(ctx: Ctx, which: 'keysOne' | 'keysLeft' | 'keysRight'): (() => string) | null {
  if (ctx.save.get<number>('blot.races', 0) >= 4) return null;
  return () => TEXT[ctx.input.device === 'pad' ? 'keysPad' : ctx.input.device === 'touch' ? 'keysTouch' : which][langOf(ctx)];
}

/** What the button for using a thing is called in the hands of this person; told until it is known. */
function hintUse(ctx: Ctx, seat: 'one' | 'left' | 'right'): (() => string) | null {
  if (ctx.save.get<number>('blot.used', 0) >= 4) return null;
  return () => ctx.input.device === 'pad' ? 'X' : ctx.input.device === 'touch' ? BUTTONS.use[langOf(ctx)] : seat === 'right' ? 'Ctrl / .' : 'E';
}

function begin(ctx: Ctx, data: unknown): Game {
  const lang = langOf(ctx), online = !data;
  let setup: Setup, link: Link | null = null, race!: Race;
  if (online) {
    link = new Link(ctx, () => race);
    const s = link.start;
    setup = { mode: 'net', track: s.track, riders: s.riders.map((r) => r.rider), mine: [link.mine], level: STRENGTH, aid: s.riders[link.mine]?.aid ?? true };
  } else setup = data as Setup;
  const { riders, mine, level, aid } = setup, kart = (id: RiderId) => CAST.find((c) => c.id === id)!.kart;
  race = new Race(track(setup.track), riders.map(kart), riders.map((_, i) => (mine.includes(i) && aid ? 1 : 0)), (link ? link.round.seed : ctx.random.int(1, 9999)) + mine[0]);
  if (link) race.time = link.late ? link.time : Math.max(-3.4, Math.min(link.time, 0));
  race.people = link ? link.start.riders.flatMap((r, i) => (r.seat >= 0 ? [i] : [])) : mine;
  const view = new View(ctx, race, setup.track, riders, mine), two = mine.length > 1;
  const seed = link ? link.round.seed % 97 : ctx.random.int(0, 96);
  const g: Game = {
    setup, race, view, link, lang, fx: fx(ctx, { layer: 95 }),
    huds: mine.map((i, n) => new Hud(ctx, race, i, two ? (n ? 240 : -240) : 0, two ? 480 : 960, keys(ctx, two ? (n ? 'keysRight' : 'keysLeft') : 'keysOne'), hintUse(ctx, two ? (n ? 'right' : 'left') : 'one'))),
    players: mine.map((_, n) => new Player(ctx, two ? (n ? 'right' : 'left') : 'one')),
    rivals: riders.map((_, i) => (mine.includes(i) ? null : new Rival(race, i, level, seed + i))),
    chart: two ? new Chart(ctx, race, race.track, riders, mine, 0, -196, 120) : new Chart(ctx, race, race.track, riders, mine, 394, 118, 140),
    lights: two ? [new Lights(ctx, -240), new Lights(ctx, 240)] : [new Lights(ctx, 0)],
    ears: new Ears(ctx, race, mine), rest: 0, page: null, over: 0, ended: false, places: mine.map(() => 0), hush: 0, offFor: mine.map(() => 0), draftSaid: 0,
    tellQuick: mine.map((_, n) => (ctx.save.get<boolean>('blot.quick', false) || ctx.save.get<number>('blot.races', 0) >= 4 ? null : n ? 'Shift' : lang === 'en' ? 'Space' : lang === 'ja' ? 'スペース' : '空格')),
  };
  if (two) { rect(ctx, 0, 0, 5, 560, '#26304a', 69); rect(ctx, 0, 0, 1.5, 560, COLORS.cream, 69); }
  return g;
}

function tell(ctx: Ctx, g: Game, e: News): void {
  const n = g.setup.mine.indexOf(e.rider), hud = g.huds[n], l = g.lang, me = n >= 0;
  const at = me ? 1 : 0.25;
  switch (e.what) {
    case 'hop': if (me) hear(ctx, 'hop', { volume: 0.3 }); break;
    case 'land': if (me && e.hard > 0.25) hear(ctx, 'land', { volume: 0.2 + e.hard * 0.4 }); if (e.hard > 0.3) g.view.burst(e.rider, 6, 0.7); break;
    case 'charge': if (me) hear(ctx, `charge${e.level}`, { volume: 0.35 }); break;
    case 'burst': if (me) { hear(ctx, e.from === 'band' ? 'band' : 'burst', { volume: 0.3 + e.power * 0.3, rate: 0.9 + e.power * 0.2 }); if (e.from === 'start') { ctx.save.set('blot.quick', true); hud.say(TEXT.quick[l], 26, COLORS.gold); } } break;
    case 'stall': if (me) hud.say(TEXT.stall[l], 26, '#ffb08a'); break;
    case 'draft': if (me && g.draftSaid++ < 2) hud.say(TEXT.draft[l], 22, '#cfe6ff', 1); break;
    case 'bump': { const m = me || g.setup.mine.includes(e.other); if (m && g.hush <= 0) { g.hush = 0.25; hear(ctx, 'bump', { volume: 0.25 + e.hard * 0.4 }); } break; }
    case 'wall': if (me && e.hard > 0.12) hear(ctx, 'wall', { volume: 0.2 + e.hard * 0.5 }); if (e.hard > 0.3) g.view.burst(e.rider, 5, 0.7); break;
    case 'parcel': if (me) hear(ctx, 'parcel', { volume: 0.4 }); g.view.burst(e.rider, 7, 0.6, 'paper'); break;
    case 'star': if (me) hear(ctx, 'score', { volume: 0.16, rate: 1.05 + e.count * 0.08 }); break;
    case 'got': if (me) { hear(ctx, 'got', { volume: 0.4 }); 
        // What it does is told the first time each of them is held, its name some times more.
        const known = ctx.save.get<string[]>('blot.known', []);
        if (!known.includes(e.thing)) { ctx.save.set('blot.known', [...known, e.thing]); hud.say(THING_NAMES[e.thing][l], 24, '#ffe9b0', 3.6, held(THING_HOW[e.thing][l], l, ctx.input.device)); }
        else if (ctx.save.get<number>('blot.used', 0) < 16) hud.say(THING_NAMES[e.thing][l], 20, '#ffe9b0', 1.8);
      }
      break;
    case 'use':
      if (me) ctx.save.set('blot.used', ctx.save.get<number>('blot.used', 0) + 1);
      if (e.thing !== 'band' && e.thing !== 'key') hear(ctx, e.thing, { volume: 0.5 * at });
      if (g.setup.mine.includes(e.aim)) g.huds[g.setup.mine.indexOf(e.aim)].say(TEXT[e.thing === 'clip' ? 'hooked' : 'chased'][l], 22, '#ffd28a', 1.2);
      if (e.drop?.kind === 'plane' && g.setup.mine.includes(e.drop.aim)) g.huds[g.setup.mine.indexOf(e.drop.aim)].say(TEXT.chased[l], 22, '#ffd28a', 1.2);
      break;
    case 'keyed': hear(ctx, 'key', { volume: 0.55 * at }); break;
    case 'pop': hear(ctx, 'pop', { volume: 0.5 * at }); g.view.burst(e.rider, 8, 0.8, 'smoke'); break;
    case 'noted': hear(ctx, 'note', { volume: 0.55 * at }); break;
    case 'hit': {
      if (e.kind !== 'note') { hear(ctx, 'hit', { volume: 0.55 * at }); g.view.burst(e.rider, 8, 0.8, e.kind === 'ink' ? 'spray' : 'smoke'); }
      const by = g.setup.mine.indexOf(e.by); if (by >= 0 && !me) { hear(ctx, 'score', { volume: 0.4 }); g.huds[by].say(`${TEXT.hit[l]} ${CAST.find((c) => c.id === g.setup.riders[e.rider])!.name[l]}`, 22, COLORS.gold, 1.2); }
      break;
    }
    case 'lap': {
      if (!me) break;
      const r = g.race.riders[e.rider], k = r.laps.length, last = r.lap === g.race.track.plan.laps, t = r.laps[k - 1] - (r.laps[k - 2] ?? 0);
      hear(ctx, last ? 'last' : 'lap', { volume: 0.5 });
      hud.say(last ? `${TEXT.last[l]}  ${clock(t)}` : `${TEXT.lap[l]} ${k}  ${clock(t)}`, 27, last ? COLORS.gold : COLORS.cream, 2);
      break;
    }
    case 'done': {
      if (!me) break;
      const place = g.race.order.indexOf(e.rider) + 1;
      hear(ctx, place === 1 ? 'win' : 'done', { volume: 0.65 });
      hud.say(place === 1 ? `${TEXT.finish[l]}  ${nth(1, l)}!` : `${TEXT.finish[l]}  ${nth(place, l)}`, 36, place === 1 ? COLORS.gold : COLORS.cream, 3);
      const x = g.setup.mine.length > 1 ? (n ? 240 : -240) : 0;
      if (place <= 3) g.fx.burst(CONFETTI, x, 60, { amount: place === 1 ? 1 : 0.4 });
      break;
    }
  }
}

/** The results of a race are kept: best time and best round of every road, the places are kept by the platform. */
export interface Kept { best: Record<string, number>; lap: Record<string, number> }
export const kept = (ctx: Ctx): Kept => ctx.save.get<Kept>('blot.kept', { best: {}, lap: {} });
function keep(ctx: Ctx, g: Game): boolean {
  const k = kept(ctx), id = g.setup.track;
  let fresh = false;
  for (const i of g.setup.mine) {
    const r = g.race.riders[i]; if (r.laps.length < g.race.track.plan.laps) continue;
    const lap = Math.min(...r.laps.map((t, n) => t - (r.laps[n - 1] ?? 0)));
    if (r.time < (k.best[id] ?? 1e9)) { fresh = k.best[id] !== undefined; k.best = { ...k.best, [id]: r.time }; }
    if (lap < (k.lap[id] ?? 1e9)) k.lap = { ...k.lap, [id]: lap };
  }
  ctx.save.set('blot.kept', k);
  // Alone against the computer the place counts. The platform keeps the best of every road, and the ranking is their sum.
  if (g.setup.mode === 'one') { const place = g.race.order.indexOf(g.setup.mine[0]); void ctx.content.result('tracks', ORDER.indexOf(id), { won: place === 0, score: (POINTS[place] ?? 0) * (g.setup.level + 1) * 10 }); }
  return fresh;
}

function sheet(ctx: Ctx, g: Game): void {
  const { setup, race, lang: l } = g, tour = setup.tour, order = race.order, p = (g.page = new Page(ctx, 150)), n = order.length, fresh = keep(ctx, g);
  ctx.input.controls('none');
  ctx.save.set('blot.races', ctx.save.get<number>('blot.races', 0) + 1);
  ctx.platform.event('level_end', { level: ORDER.indexOf(setup.track) + 1, place: Math.min(...setup.mine.map((i) => order.indexOf(i) + 1)) });
  const points = tour ? tour.points.map((v, i) => v + (POINTS[order.indexOf(i)] ?? 0)) : [];
  const last = setup.track === ORDER[ORDER.length - 1], h = 164 + n * 36, top = h / 2;
  if (tour && !last) void fetchLand(ctx, ORDER[ORDER.indexOf(setup.track) + 1]);
  p.add(rect(ctx, 0, 0, 1500, 900, '#1a2036', 146)).alpha = 0.38;
  p.plate(0, 0, 600, h);
  p.text(0, top - 38, TRACKS[setup.track][l], 27);
  if (fresh) p.text(206, top - 38, TEXT.fresh[l], 16, { color: COLORS.orange });
  order.forEach((i, k) => {
    const y = top - 86 - k * 36, me = setup.mine.includes(i), c = CAST.find((q) => q.id === setup.riders[i])!;
    p.plate(0, y, 540, 32, me ? 'rowMe' : 'row', 2);
    if (k < 1 && has('cup')) p.picture(-240, y, 'cup', 28, 28, 12); else p.text(-240, y, String(k + 1), 19, { color: k < 3 ? COLORS.orange : COLORS.pale });
    p.add(ctx.world.spawn({ x: -208, y, layer: 162, shape: { kind: 'circle', radius: 8, color: c.color } }));
    p.text(-188, y, who(g, i), 17, { font: 'text', align: 'left' });
    p.text(tour ? 100 : 252, y, g.link?.left(g.link.start.riders[i].seat) ? '–' : clock(race.riders[i].time), 17, { font: 'text', align: 'right' });
    if (tour) p.text(252, y, `+${POINTS[k] ?? 0}   ${points[i]} ${TEXT.points[l]}`, 17, { font: 'text', align: 'right', color: COLORS.pale });
  });
  const y = -top + 46;
  if (setup.mode === 'net') { p.button(-110, y, 210, 56, TEXT.again[l], () => ctx.goto('lobby'), 'primary'); p.button(120, y, 180, 50, TEXT.leave[l], () => { net(ctx).room?.leave(); ctx.goto('title'); }); }
  else if (tour && !last) { p.button(-90, y, 250, 56, TEXT.next[l], () => ctx.goto('race', { ...setup, track: ORDER[ORDER.indexOf(setup.track) + 1], tour: { points } }), 'primary'); p.button(140, y, 160, 50, TEXT.leave[l], () => ctx.goto('setup', setup.mode)); }
  else if (tour) p.button(0, y, 250, 56, TEXT.total[l], () => standing(ctx, g, points), 'primary');
  else {
    const next = ORDER[(ORDER.indexOf(setup.track) + 1) % ORDER.length];
    void fetchLand(ctx, next);
    p.button(-178, y, 212, 56, TEXT.next[l], () => ctx.goto('race', { ...setup, track: next }), 'primary'); p.button(36, y, 184, 50, TEXT.again[l], () => ctx.goto('race', setup)); p.button(208, y, 134, 50, TEXT.back[l], () => ctx.goto('setup', setup.mode));
  }
}
/** The end of a tour. */
function standing(ctx: Ctx, g: Game, points: number[]): void {
  const { setup, lang: l } = g, order = points.map((_, i) => i).sort((a, b) => points[b] - points[a]);
  g.page?.clear(); ctx.platform.mayLeave(false);
  const p = (g.page = new Page(ctx, 150)), top = 40 + order.length * 20 + 60;
  p.add(rect(ctx, 0, 0, 1500, 900, '#1a2036', 146)).alpha = 0.38;
  p.plate(0, 0, 520, top * 2);
  p.text(0, top - 40, TEXT.total[l], 30);
  order.forEach((i, k) => {
    const y = top - 90 - k * 40; p.plate(0, y, 460, 35, setup.mine.includes(i) ? 'rowMe' : 'row', 2);
    if (k < 1 && has('cup')) p.picture(-200, y, 'cup', 34, 34, 12); else p.text(-200, y, String(k + 1), 21, { color: k < 3 ? COLORS.orange : COLORS.pale });
    p.text(-160, y, who(g, i), 19, { font: 'text', align: 'left' }); p.text(212, y, `${points[i]} ${TEXT.points[l]}`, 19, { font: 'text', align: 'right' });
  });
  if (setup.mine.includes(order[0])) { hear(ctx, 'win', { volume: 0.7 }); g.fx.burst(CONFETTI, 0, 120, { amount: 1.5, layer: 170 }); }
  p.button(0, -top + 46, 220, 54, TEXT.back[l], () => ctx.goto('setup', setup.mode), 'primary');
}
function who(g: Game, i: number): string {
  const name = CAST.find((q) => q.id === g.setup.riders[i])!.name[g.lang], seat = g.link?.start.riders[i].seat ?? -1;
  if (seat >= 0) return `${name} · ${called(g.link!.round.players.find((p) => p.seat === seat)?.name, g.lang) || '?'}${g.link!.left(seat) ? ` (${TEXT.left[g.lang]})` : ''}`;
  if (!g.setup.mine.includes(i)) return name;
  return g.setup.mine.length > 1 ? `${name} · ${TEXT[i === g.setup.mine[0] ? 'p1' : 'p2'][g.lang]}` : `${name} · ${TEXT.you[g.lang]}`;
}

function pause(ctx: Ctx, g: Game): void {
  if (g.page || g.ended) return;
  const l = g.lang, p = (g.page = new Page(ctx, 150)), close = (): void => { p.clear(); g.page = null; ctx.platform.mayLeave(false); };
  ctx.platform.mayLeave(true);
  p.add(rect(ctx, 0, 0, 1500, 900, '#1a2036', 146)).alpha = 0.45;
  p.plate(0, 0, 380, 330);
  p.text(0, 122, TEXT[g.link ? 'menu' : 'pause'][l], 30);
  p.button(0, 58, 270, 58, TEXT.resume[l], close, 'primary');
  if (g.link) { p.text(0, -76, TEXT.goesOn[l], 16, { font: 'text', color: COLORS.pale }); p.button(0, -18, 230, 48, TEXT.leave[l], () => { g.link!.room.leave(); ctx.goto('title'); }); }
  else {
    p.button(-72, -12, 136, 46, TEXT.again[l], () => ctx.goto('race', g.setup), 'small'); p.button(72, -12, 136, 46, TEXT.leave[l], () => ctx.goto('setup', g.setup.mode), 'small');
    p.text(0, -62, TEXT.aid[l], 17, { color: COLORS.pale });
    const set = (on: boolean): void => { g.setup.aid = on; ctx.save.set('blot.aid', on); g.setup.mine.forEach((i) => { g.race.riders[i].help = on ? 1 : 0; }); close(); pause(ctx, g); };
    p.keys(0, -100, 110, [[true, TEXT.on[l]], [false, TEXT.off[l]]], g.setup.aid, set, 38);
  }
}

export const race: SceneDef = {
  controls: ['driveA', 'slideA', 'useA'],
  async enter(ctx, data) {
    const visit = ++visits, id = data ? (data as Setup).track : (net(ctx).room!.round!.data as Start).track;
    if (!landHere(id) || !trackHere(id)) {
      // The land is usually there already, the menus fetch it as soon as it is chosen; the road itself comes from the platform now.
      const l = langOf(ctx), wait = [rect(ctx, 0, 0, 1500, 900, '#3a4668', 60), write(ctx, 0, 26, TRACKS[id][l], 34, { ...LIGHT, layer: 91 }), write(ctx, 0, -22, TEXT.loading[l], 18, { ...LIGHT, font: 'text', layer: 91 })];
      await Promise.all([fetchLand(ctx, id), fetchTrack(ctx, id)]);
      if (visit !== visits) return;
      for (const a of wait) a.kill();
    }
    const g = (now = begin(ctx, data));
    ctx.audio.music(g.view.air.music, { volume: 0.34 });
    const both = g.setup.mode === 'two';
    skin(ctx, METAL).button({ x: both ? 0 : -442, y: both ? 238 : 230, width: both ? 34 : 46, height: both ? 36 : 44, label: 'II', style: 'dot', layer: 75, onTap: () => pause(ctx, g) });
    const name = write(ctx, 0, 66, TRACKS[g.setup.track][g.lang], 30, { ...LIGHT, layer: 91 });
    ctx.time.after(2.6, () => { void name.tween({ alpha: 0 }, 0.4).then(() => { if (name.alive) name.kill(); }); });
    if (g.link) g.link.onWord = (e) => tell(ctx, g, e);
    if (g.link) g.link.onNews = (what, peer) => g.huds[0].say(what === 'gone' ? `${called(peer?.name, g.lang) || '?'} ${TEXT.gone[g.lang]}` : what === 'back' ? 'OK' : TEXT[what === 'down' ? 'down' : 'offline'][g.lang], 22, '#ffb08a', 2.4);
    ctx.platform.event('level_start', { level: ORDER.indexOf(g.setup.track) + 1 });
    g.view.jump(); g.view.draw(1, 0.016);
  },
  update(ctx, dt) {
    const g = now; if (!g) return;
    const { race: r, view, link, setup } = g;
    if (ctx.input.pressed('pause') && !g.ended) { if (g.page) { g.page.clear(); g.page = null; ctx.platform.mayLeave(false); } else { pause(ctx, g); return; } }
    g.page?.focus.update();
    if (now !== g) return;
    // A window stops the race, but not one with friends.
    if (g.page && !g.ended && !link) { g.ears.update(dt, true); view.draw(1, 0); return; }
    g.hush -= dt;
    const mine: Hands[] = g.players.map((p) => p.read(dt, r));
    let ahead = dt;
    if (link) { const late = link.time - (r.time + g.rest); ahead = Math.abs(late) > 0.6 ? Math.max(0, late) : dt * (1 + Math.max(-0.08, Math.min(0.08, late))); }
    g.rest = Math.min(g.rest + ahead, link ? 0.6 : 5 * TICK);
    while (g.rest >= TICK) {
      g.rest -= TICK;
      link?.place();
      const hands = r.riders.map((q, i): Hands | null => {
        if (r.told.has(i)) return null;
        const n = setup.mine.indexOf(i);
        // Over the line the kart is taken home by itself.
        if (n >= 0 && !q.time && !helper.ride) return mine[n];
        return (g.rivals[i] ??= new Rival(r, i, STRENGTH, i)).hands();
      });
      for (const e of r.step(hands)) { link?.tell(e); tell(ctx, g, e); }
      view.after();
    }
    link?.after(dt);
    view.draw(g.rest / TICK, dt);
    const order = r.order;
    g.huds.forEach((h, n) => {
      h.update(dt, order);
      const q = r.riders[setup.mine[n]], place = order.indexOf(setup.mine[n]) + 1;
      if (g.places[n] && place < g.places[n] && r.time > 4 && !q.time && g.hush <= 0) { g.hush = 0.5; hear(ctx, 'pass', { volume: 0.4 }); }
      g.places[n] = place;
      g.offFor[n] = q.off && q.v < 15 && !q.spin ? g.offFor[n] + dt : 0;
      if (g.offFor[n] > 2.5) { g.offFor[n] = -4; h.say(TEXT.off_road[g.lang], 24, '#ffd28a'); }
    });
    // At the third light, early enough for slow hands and too late for a false start.
    if (r.time > -0.8 && r.time < -0.2) g.tellQuick.forEach((key, n) => {
      if (!key) return;
      const name = ctx.input.device === 'pad' ? 'A' : ctx.input.device === 'touch' ? BUTTONS.slide[g.lang] : key;
      g.tellQuick[n] = null; g.huds[n].say(TEXT.nowPress[g.lang].replace('*', name), 28, COLORS.gold, 0.9, '', 22);
    });
    g.chart.update();
    g.lights.forEach((q, n) => { const k = q.update(r.time, dt, ctx); if (!k || n) return; hear(ctx, k === 4 ? 'go' : 'count', { volume: 0.5 }); if (k === 4) g.huds.forEach((h) => h.say(TEXT.go[g.lang], 40, '#b8f0c0', 0.9)); });
    g.ears.update(dt, g.ended);
    if (g.ended) return;
    if (link) { if (link.result) { link.result.forEach((t, i) => { r.riders[i].time = t; }); g.ended = true; g.page?.clear(); g.page = null; ctx.time.after(0.8, () => { if (now === g) sheet(ctx, g); }); } return; }
    // The sheet comes a moment after the last person is in; with two, nobody waits longer than 25 seconds.
    const people = setup.mine.map((i) => r.riders[i].time), done = people.filter((t) => t).length;
    if (done) g.over += dt;
    if ((done === people.length && r.time - Math.max(...people) > 3.2) || g.over > 25) { r.close(); g.ended = true; g.page?.clear(); g.page = null; sheet(ctx, g); }
  },
  leave() { now = null; visits++; },
};
