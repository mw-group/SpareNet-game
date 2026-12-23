// Toy Train Yard, one level: the clock, the taps, the trains, and what comes after.

import type { Actor, Ctx } from '../../../engine/api/core';
import type { Emitter } from '../../../engine/api/fx';
import { DAYS } from './days';
import * as FX from './effects';
import { clamp, CREAM, easeBack, GOLD, GREEN, GREY, Group, INK, L, PLUM, RED, Stage, W } from './kit';
import { along, engine, face, grooves, look, mark, station } from './look';
import { cellX, cellY, layRails, mat, Panel, progress, showHelp, startMusic, total } from './pieces';
import { AGAIN, busy, CAR, flip, HEARTS, over, planOf, pointsOf, present, startOf, starsOf, step, UNIT, type Cell, type News, type Side, type Train } from './rules';
import { YARDS } from './yards';
import { hear } from './sounds';

const HUD_Y = 622;
const TRAY = -372;
const CLOCK_Y = -560;
/** A coming train shows on its tunnel this many ticks before. */
const SOON = 4 * UNIT;

const COLORS = [0, 1, 2, 3, 4];

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const level = (data as { level: number }).level;
  const day = DAYS[level - 1];
  const p = planOf(YARDS[day.yard]);
  const coming = day.coming;
  const state = startOf(p);
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => hear(ctx, name, { volume: volume, rate: rate });
  /** The clock stands still while the player looks; a panel blocks everything. */
  let looking = true;
  let blocked = false;
  let helped = false;
  let debt = 0;

  mat(s);
  layRails(s, p);

  // ── tunnels and stations ──
  const badges = p.tunnels.map((cell) => {
    const x = cellX(cell), y = cellY(cell);
    new Group(ctx, look('tunnel'), x, y, L.roof);
    const out = (Object.values((p.cells[cell] as Cell).ways)[0] as Side[])[0];
    const dx = [0, 1, 0, -1][out], dy = [1, 0, -1, 0][out];
    s.box(x + dx * 40, y + dy * 40, dx ? 18 : 56, dx ? 56 : 18, '#26304a', L.roof, 6);
    const ring = s.dot(x, y, 34, '#ffffff', L.roof + 1);
    const signs = COLORS.map((n) => new Group(ctx, [['i', 'disc' + n], mark(n, 0, 0, 1.3)], 5000, y, L.roof + 2));
    return { x: x, y: y, ring: ring, signs: signs };
  });
  const homes = p.stations.map((cell, n) => new Group(ctx, station(n), cellX(cell), cellY(cell), L.roof));

  // ── switches ──
  interface Lever { kind: 'turn' | 'signal'; n: number; x: number; y: number }
  const levers: Lever[] = [];
  const ways = p.turns.map((cell, n) => {
    const x = cellX(cell), y = cellY(cell), c = p.cells[cell] as Cell;
    const from = Number(Object.keys(c.ways)[0]) as Side, outs = c.ways[from] as Side[];
    s.pic('turntable', x, y, L.floor);
    levers.push({ kind: 'turn', n: n, x: x, y: y });
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'turn-' + n] });
    return outs.map((to) => {
      const g = new Group(ctx, [...face(from, to, 'gold'), ...grooves(from, to, '#a8720ccc')], x, y, L.active);
      const a = along(from, to, 1);
      // An arrow at the way out.
      const arrow = new Group(ctx, look('arrow'), x + a.x * 0.8, y + a.y * 0.8, L.active + 1);
      arrow.angle = a.angle;
      arrow.scale = 1.1;
      arrow.refresh();
      return [g, arrow];
    });
  });
  const lights = p.signals.map((cell, n) => {
    const x = cellX(cell), y = cellY(cell), c = p.cells[cell] as Cell;
    const from = Number(Object.keys(c.ways)[0]) as Side, to = (c.ways[from] as Side[])[0];
    const end = along(from, to, 0.93), up = [0, 2].includes(to);
    const sx = up ? 42 : end.x * 0.55, sy = up ? end.y * 0.55 : 42;
    const red = s.pic('signal-red', x + sx, y + sy, L.sign), green = s.pic('signal-green', x + sx, y + sy, L.sign);
    const bar = s.pic('gate', x + end.x, y + end.y, L.sign);
    bar.angle = up ? 0 : 90;
    levers.push({ kind: 'signal', n: n, x: x + sx * 0.6, y: y + sy * 0.6 });
    ctx.world.spawn({ x: x + sx * 0.6, y: y + sy * 0.6, tags: ['button', 'signal-' + n] });
    return { red: red, green: green, bar: bar };
  });
  const showLevers = (): void => {
    ways.forEach((pair, n) => pair.forEach((parts, i) => parts.forEach((g) => g.fade(state.turns[n] === i ? 1 : 0))));
    lights.forEach((l, n) => { l.red.alpha = l.bar.alpha = state.red[n] ? 1 : 0; l.green.alpha = state.red[n] ? 0 : 1; });
  };
  showLevers();

  // ── waggons waiting on the rails ──
  const waiting = p.waggons.map((cell) => {
    const c = p.cells[cell] as Cell, from = Number(Object.keys(c.ways)[0]) as Side, a = along(from, (c.ways[from] as Side[])[0], 0.5);
    const g = new Group(ctx, look('waggon'), cellX(cell) + a.x, cellY(cell) + a.y, L.train - 1);
    g.angle = a.angle;
    g.refresh();
    return g;
  });
  s.each(() => waiting.forEach((g, w) => {
    const left = state.waggons[w] - state.tick;
    // A new waggon grows during the last ticks before it stands there.
    const k = present(state, w) ? 1 : clamp(1 - left / (AGAIN * 0.2), 0, 1);
    if (g.scale !== Math.max(0.01, k)) { g.scale = Math.max(0.01, k); g.refresh(); }
    g.fade(present(state, w) ? 1 : k * 0.5);
  }));

  // ── head-up display ──
  s.pic('bar', 0, HUD_Y + 14, L.hud - 2);
  s.sign(-256, HUD_Y + 8, s.say('level', level), 32, CREAM, L.hud);
  const hearts = Array.from({ length: HEARTS }, (_, i) => { new Group(ctx, look('noheart'), -120 + i * 48, HUD_Y + 6, L.hud); return new Group(ctx, look('heart'), -120 + i * 48, HUD_Y + 6, L.hud + 1); });
  const load = new Group(ctx, look('waggon'), 76, HUD_Y + 6, L.hud);
  const loadText = s.sign(158, HUD_Y + 8, '', 31, CREAM, L.hud);
  s.icon('btn-menu', 300, HUD_Y + 6, 0.95, L.hud, 'pause', () => menu());
  const showHud = (): void => {
    hearts.forEach((h, i) => h.fade(i < state.hearts ? 1 : 0));
    loadText.setText(`${state.brought} / ${day.goal}`);
  };
  showHud();

  // ── the tray: trains to come and the clock ──
  s.pic('tray', 0, TRAY - 164, L.tray);
  s.text(-268, -424, s.say('coming'), 26, CREAM, L.tray + 1);
  const queue = Array.from({ length: 7 }, (_, i) => COLORS.map((n) => {
    const g = new Group(ctx, engine(n, 0.95), 5000, -424, L.tray + 1);
    g.scale = i ? 1 : 1.25;
    return g;
  }));
  const showQueue = (): void => queue.forEach((set, i) => {
    const c = coming[state.next + i];
    set.forEach((g, n) => g.at(c && c[2] === n ? -156 + i * 72 + (i ? 10 : 0) : 5000, -424));
  });
  showQueue();
  const tips: Record<number, string> = { 1: 'tip1', 2: 'tip2', 3: 'tip3', 4: 'tip4', 5: 'tip5', 6: 'tip6', 10: 'tip10', 22: 'tip10' };
  s.text(0, -650, s.say(tips[level] ?? 'tipA'), 25, CREAM, L.tray + 1);
  let clockParts: Actor[] = [];
  const showClock = (): void => {
    for (const a of clockParts) a.kill();
    const label = !looking ? 'stop' : state.tick ? 'resume' : 'start';
    clockParts = s.button(0, CLOCK_Y, 460, 104, s.say(label), looking ? RED : PLUM, L.tray + 1, 'clock', () => setLooking(!looking));
  };
  // The picture turns pale while the clock stands still.
  const veil = s.box(0, 98, W + 40, 940, '#ffffff', L.floor + 1);
  veil.alpha = 0;
  const setLooking = (on: boolean): void => {
    if (blocked) return;
    looking = on;
    sound('clock');
    showClock();
  };
  showClock();
  s.each((dt) => { veil.alpha += ((looking && state.tick ? 0.35 : 0) - veil.alpha) * Math.min(1, dt * 5); });
  const clock = ctx.world.spawn({ x: 0, y: 0, tags: ['ticks'] });

  // ── trains ──
  const trains = new Map<number, Group[]>();
  const steam: Emitter[] = [];
  s.each(() => { for (const e of steam) e.on = !looking && !blocked; });
  const carsOf = (t: Train): Group[] => {
    let cars = trains.get(t.id);
    if (!cars) { cars = [new Group(ctx, engine(t.color), 5000, 0, L.train)]; trains.set(t.id, cars); steam.push(s.fx.emitter(FX.steam, { follow: cars[0].parts[0].a, rate: 2.5, layer: L.roof - 1 })); }
    while (cars.length < t.cars) cars.push(new Group(ctx, look('car' + t.color), 5000, 0, L.train));
    return cars;
  };
  const showTrains = (part: number): void => {
    for (const t of state.trains) carsOf(t).forEach((g, i) => {
      const d = t.front + (t.waits ? 0 : part) - CAR / 2 - i * CAR, n = Math.floor(d / UNIT), pass = t.path[Math.min(n, t.path.length - 1)];
      // Inside a tunnel or a station nothing shows.
      if (d < UNIT / 2 || (t.end && d > (t.path.length - 0.5) * UNIT)) { g.at(5000, 0); return; }
      const a = along(pass.from, pass.to, clamp(d / UNIT - Math.min(n, t.path.length - 1), 0, 1));
      g.angle = a.angle;
      g.at(cellX(pass.cell) + a.x, cellY(pass.cell) + a.y);
    });
  };
  const drop = (id: number, burst: boolean): void => {
    const cars = trains.get(id) ?? [];
    trains.delete(id);
    for (const g of cars) {
      if (!burst || g.x > 4000) { g.kill(); continue; }
      const x = g.x, y = g.y, vx = ctx.random.range(-160, 160), vy = ctx.random.range(120, 300), turn = ctx.random.range(-240, 240), a0 = g.angle;
      g.layer = L.effect;
      void s.run(0.8, (k) => { g.angle = a0 + turn * k; g.at(x + vx * k, y + vy * k - 260 * k * k); g.fade(1 - k * k); }).then(() => g.kill());
    }
  };
  const lose = (): void => {
    const h = hearts[Math.max(0, state.hearts)];
    s.fx.burst(FX.heartLost, h.x, h.y, { layer: L.hud + 2 });
    showHud();
  };
  const tell = (n: News): void => {
    const x = cellX(n.cell), y = cellY(n.cell);
    if (n.kind === 'start') { sound('train', 0.7); showQueue(); }
    if (n.kind === 'waggon') { sound('waggon'); s.fx.burst(FX.coupled, x, y); s.shout(x, y + 34, '+1', 32, GOLD, 0.15); }
    if (n.kind === 'home') {
      const t = state.trains.find((q) => q.id === n.train), extra = (t?.cars ?? 1) - 1, home = homes[(p.cells[n.cell] as Cell).station];
      sound('home', 1, 1 + extra * 0.06);
      s.fx.burst(FX.home, x, y, { amount: Math.min(2, 0.8 + extra * 0.2) });
      s.shout(x, y + 30, '+' + (100 + extra * 150), 34, GOLD, 0.35);
      void s.run(0.3, (k) => { home.scale = 1 + 0.1 * Math.sin(k * Math.PI); home.refresh(); });
      if (extra) void s.run(0.25, (k) => { load.scale = 1 + 0.35 * Math.sin(k * Math.PI); load.refresh(); });
      showHud();
    }
    if (n.kind === 'wrong') {
      const home = homes[(p.cells[n.cell] as Cell).station];
      sound('wrong');
      s.shout(clamp(x, -190, 190), y + 40, s.say('wrong'), 36, CREAM, 0.6);
      s.fx.burst(FX.wrong, x, y);
      void s.run(0.35, (k) => { home.at(x + 6 * Math.sin(k * Math.PI), y); });
      lose();
    }
    if (n.kind === 'crash') {
      sound('crash');
      s.fx.burst(FX.crash, x, y);
      s.shout(clamp(x, -220, 220), y + 40, s.say('crash'), 46, CREAM, 0.6);
      drop(n.train, true);
      if (n.other !== undefined && n.other !== n.train) drop(n.other, true);
      lose();
    }
    if (n.kind === 'out') drop(n.train, false);
  };
  s.each((dt) => {
    if (blocked || looking) return;
    const tick = day.pace / UNIT;
    debt = Math.min(debt + dt, 0.12);
    while (debt >= tick && !over(coming, state)) {
      debt -= tick;
      step(p, coming, state);
      for (const n of state.news) tell(n);
    }
    clock.x = state.tick;
    showTrains(clamp(debt / tick, 0, 1));
    if (over(coming, state)) { blocked = true; void (state.hearts > 0 ? won() : lost()); }
  });
  // The next train shows on its tunnel, and the ring closes until it leaves.
  s.each(() => badges.forEach((b, tunnel) => {
    const c = coming.slice(state.next).find((q) => q[1] === tunnel), left = c ? c[0] - state.tick : 999, on = left < SOON;
    b.signs.forEach((g, n) => { if ((g.x < 4000) !== (on && c?.[2] === n)) g.at(on && c?.[2] === n ? b.x : 5000, b.y); });
    b.ring.alpha = on ? 1 : 0;
    b.ring.scaleX = b.ring.scaleY = 1 + 0.45 * clamp(left / SOON, 0, 1);
  }));

  // ── input ──
  const use = (l: Lever): void => {
    if (l.kind === 'signal') {
      state.red[l.n] = !state.red[l.n];
      sound(state.red[l.n] ? 'red' : 'green');
      const lamp = lights[l.n].red;
      s.fx.burst(FX.lamp(state.red[l.n] ? '#ff6b6b' : '#5ee08f'), lamp.x, lamp.y);
    } else if (flip(p, state, l.n)) {
      sound('switch');
      s.fx.burst(FX.turned, l.x, l.y);
    } else {
      sound('nope');
      s.shout(l.x, l.y + 40, s.say('locked'), 28, CREAM, 0.2);
    }
    showLevers();
  };
  let chosen = -1;
  const pickRing = s.dot(5000, 0, 66, RED, L.floor);
  pickRing.alpha = 0.55;
  s.each(() => {
    if (blocked) return;
    const q = ctx.input.pointer;
    if (q.pressed && q.y > TRAY && q.y < HUD_Y - 60) {
      chosen = -1;
      const near = levers.map((l) => ({ l: l, d: Math.hypot(l.x - q.x, l.y - q.y) })).sort((a, b) => a.d - b.d)[0];
      if (near && near.d < 66) use(near.l);
    }
    if (ctx.input.pressed('clock')) setLooking(!looking);
    const dir = (ctx.input.pressed('right') ? 1 : 0) - (ctx.input.pressed('left') ? 1 : 0);
    if (dir) chosen = chosen < 0 ? (dir > 0 ? 0 : levers.length - 1) : (chosen + dir + levers.length) % levers.length;
    if (chosen >= 0 && ctx.input.pressed('use')) use(levers[chosen]);
    pickRing.x = chosen < 0 ? 5000 : levers[chosen].x;
    pickRing.y = chosen < 0 ? 0 : levers[chosen].y;
  });
  // A switch under a train is locked: its disc shows it.
  const locks = p.turns.map((cell) => s.pic('locked', cellX(cell), cellY(cell), L.floor + 2));
  s.each(() => locks.forEach((d, n) => { d.alpha = busy(state, p.turns[n]) ? 1 : 0; }));

  // ── panels ──
  const go = (n: number): void => { ctx.platform.event('level_start', { level: n }); ctx.goto('play', { level: n }); };
  const menu = (): void => {
    if (blocked) return;
    blocked = true; ctx.platform.mayLeave(true);
    const m = new Panel(s, 640, s.say('paused'));
    m.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { m.close(); blocked = false; ctx.platform.mayLeave(false); });
    m.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { m.close(); showHelp(s, () => { blocked = false; ctx.platform.mayLeave(false); }); });
    m.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => go(level));
    m.button(0, -170, 420, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const won = async (): Promise<void> => {
    const stars = starsOf(day.goal, state), points = pointsOf(state);
    const old = saved.best[level - 1] || 0;
    saved.best[level - 1] = Math.max(old, points);
    saved.stars[level - 1] = Math.max(saved.stars[level - 1] || 0, stars);
    saved.open = Math.max(saved.open, Math.min(DAYS.length, level + 1));
    for (let i = 0; i < saved.open; i++) { saved.best[i] = saved.best[i] || 0; saved.stars[i] = saved.stars[i] || 0; }
    ctx.save.set('progress', saved);
    ctx.platform.rank.submit(total(saved));
    ctx.platform.event('level_end', { level: level, won: true, score: points, stars: stars, waggons: state.brought });
    await s.run(0.9, () => undefined);
    sound('win');
    const last = level === DAYS.length;
    const m = new Panel(s, 800, s.say('won'));
    // Every star says what it stands for.
    const got: [boolean, string][] = [[true, s.say('starEnd')], [state.hearts === HEARTS, s.say('starClean')], [state.brought >= day.goal, s.say('starCars', `${state.brought} / ${day.goal}`)]];
    got.forEach(([on, text], i) => {
      const x = (i - 1) * 186, y = 238;
      m.art(look('nostar'), x, y, 1.8);
      m.text(x, y - 76, text, s.lang === 'en' ? 21 : 23, on ? INK : GREY);
      if (on) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = m.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.fx.burst(FX.starLands, x, y, { layer: L.panel + 2 });
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.8 * easeBack(k)); g.refresh(); });
      });
    });
    m.sign(0, 76, last ? s.say('all') : s.say('score', points) + (points > old && old ? '   ' + s.say('record') : ''), last ? 36 : 40);
    m.button(0, -56, 440, 100, last ? s.say('toLevels') : s.say('next'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (last) ctx.goto('levels'); else go(level + 1); });
    });
    m.button(-112, -196, 212, 80, s.say('again'), GREEN, 'again', () => go(level));
    m.button(112, -196, 212, 80, s.say(last ? 'toTitle' : 'toLevels'), GREEN, 'levels', () => ctx.goto(last ? 'title' : 'levels'));
  };

  const lost = async (): Promise<void> => {
    await s.run(1, () => undefined);
    sound('lose');
    // Hearts help only while trains are still to come.
    const offered = !helped && ctx.platform.ads.rewardReady && (state.next < coming.length || state.trains.length > 0);
    const m = new Panel(s, offered ? 580 : 440, s.say('lost'));
    const give = (): void => ctx.platform.event('level_end', { level: level, won: false, score: 0, homes: state.homes });
    if (offered) {
      m.button(0, 140, 540, 96, s.say('more'), GOLD, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          state.hearts = 2;
          showHud();
          m.close();
          blocked = false;
          looking = true;
          showClock();
        });
      });
    }
    m.button(0, offered ? 8 : 80, 420, 92, s.say('again'), RED, 'again', () => { give(); void ctx.platform.ads.break().then(() => go(level)); });
    m.button(0, offered ? -112 : -50, 420, 80, s.say('toLevels'), GREEN, 'levels', () => { give(); ctx.goto('levels'); });
  };

  if (level === 1 && !saved.seen) {
    blocked = true;
    showHelp(s, () => { blocked = false; saved.seen = true; ctx.save.set('progress', saved); });
  }
}
