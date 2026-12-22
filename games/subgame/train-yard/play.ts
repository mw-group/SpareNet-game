// Toy Train Yard, one level: the clock, the taps, the trains, and what comes after.

import type { Actor, Ctx } from '../../../engine/api/core';
import { DAYS } from './days';
import { BLUE, clamp, CREAM, easeBack, GOLD, GREEN, Group, INK, L, PLUM, RED, Stage, W } from './kit';
import { along, COLORS, look, mark, rail } from './look';
import { cellX, cellY, layRails, mat, Panel, progress, showHelp, startMusic, total } from './pieces';
import { AGAIN, busy, CAR, flip, HEARTS, over, planOf, pointsOf, present, startOf, starsOf, step, UNIT, type Cell, type News, type Side, type Train } from './rules';
import { YARDS } from './yards';

const HUD_Y = 622;
const TRAY = -372;
const CLOCK_Y = -560;
/** A coming train shows on its tunnel this many ticks before. */
const SOON = 4 * UNIT;

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const level = (data as { level: number }).level;
  const day = DAYS[level - 1];
  const p = planOf(YARDS[day.yard]);
  const coming = day.coming;
  const state = startOf(p);
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => ctx.audio.play(name, { volume: volume, rate: rate });
  /** The clock stands still while the player looks; a panel blocks everything. */
  let looking = true;
  let blocked = false;
  let helped = false;
  let debt = 0;

  mat(s);
  s.box(0, 98, W + 40, 896, '#dcefd6', L.back + 1);
  layRails(s, p);

  // ── tunnels and stations ──
  const badges = p.tunnels.map((cell) => {
    const x = cellX(cell), y = cellY(cell);
    new Group(ctx, look('tunnel'), x, y, L.roof);
    const out = (Object.values((p.cells[cell] as Cell).ways)[0] as Side[])[0];
    const dx = [0, 1, 0, -1][out], dy = [1, 0, -1, 0][out];
    s.box(x + dx * 40, y + dy * 40, dx ? 18 : 56, dx ? 56 : 18, '#26304a', L.roof, 6);
    const ring = s.dot(x, y, 34, '#ffffff', L.roof + 1);
    const signs = COLORS.map(([face], n) => new Group(ctx, [['c', 0, 0, 28, face], ...mark(n, 0, 0, 1.3)], 5000, y, L.roof + 2));
    return { x: x, y: y, ring: ring, signs: signs };
  });
  const homes = p.stations.map((cell, n) => new Group(ctx, look('station' + n), cellX(cell), cellY(cell), L.roof));

  // ── switches ──
  interface Lever { kind: 'turn' | 'signal'; n: number; x: number; y: number }
  const levers: Lever[] = [];
  const ways = p.turns.map((cell, n) => {
    const x = cellX(cell), y = cellY(cell), c = p.cells[cell] as Cell;
    const from = Number(Object.keys(c.ways)[0]) as Side, outs = c.ways[from] as Side[];
    s.dot(x, y, 56, '#ffffff', L.floor);
    s.dot(x, y, 50, '#9fd0ea', L.floor + 1);
    levers.push({ kind: 'turn', n: n, x: x, y: y });
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'turn-' + n] });
    return outs.map((to) => {
      const g = new Group(ctx, [...rail(from, to, 1, GOLD), ...rail(from, to, 2, '#c98a10')], x, y, L.active);
      const a = along(from, to, 1);
      // An arrow at the way out.
      const arrow = new Group(ctx, [['r', -4, 7, 22, 8, '#ffffff', 3, -40], ['r', -4, -7, 22, 8, '#ffffff', 3, 40], ['r', -5, 7, 18, 5, RED, 2, -40], ['r', -5, -7, 18, 5, RED, 2, 40]], x + a.x * 0.8, y + a.y * 0.8, L.active + 1);
      arrow.angle = a.angle;
      arrow.scale = 1.5;
      arrow.refresh();
      return [g, arrow];
    });
  });
  const lights = p.signals.map((cell, n) => {
    const x = cellX(cell), y = cellY(cell), c = p.cells[cell] as Cell;
    const from = Number(Object.keys(c.ways)[0]) as Side, to = (c.ways[from] as Side[])[0];
    const end = along(from, to, 0.93), up = [0, 2].includes(to);
    const sx = up ? 42 : end.x * 0.55, sy = up ? end.y * 0.55 : 42;
    s.dot(x + sx, y + sy, 23, INK, L.sign);
    const red = s.dot(x + sx, y + sy, 17, '#ff4b55', L.sign + 1), green = s.dot(x + sx, y + sy, 17, '#43d17a', L.sign + 1);
    const glint = s.dot(x + sx - 5, y + sy + 6, 4, '#ffffff', L.sign + 2);
    glint.alpha = 0.8;
    const bar = s.box(x + end.x, y + end.y, up ? 60 : 10, up ? 10 : 60, '#ff4b55', L.sign, 4);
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
  s.box(0, HUD_Y + 8, W + 40, 132, BLUE, L.hud - 2);
  s.box(0, HUD_Y - 58, W + 40, 6, '#1b4d6c', L.hud - 2);
  s.text(-262, HUD_Y + 6, s.say('level', level), 32, CREAM, L.hud);
  const hearts = Array.from({ length: HEARTS }, (_, i) => { new Group(ctx, look('noheart'), -120 + i * 48, HUD_Y + 6, L.hud); return new Group(ctx, look('heart'), -120 + i * 48, HUD_Y + 6, L.hud + 1); });
  const load = new Group(ctx, look('waggon'), 76, HUD_Y + 6, L.hud);
  const loadText = s.text(158, HUD_Y + 6, '', 32, '#ffffff', L.hud);
  s.button(296, HUD_Y + 6, 92, 64, '', '#1b4d6c', L.hud, 'pause', () => menu());
  for (const y of [-11, 0, 11]) s.box(296, HUD_Y + 6 + y, 36, 5, CREAM, L.hud + 1, 2);
  const showHud = (): void => {
    hearts.forEach((h, i) => h.fade(i < state.hearts ? 1 : 0));
    loadText.setText(`${state.brought} / ${day.goal}`);
  };
  showHud();

  // ── the tray: trains to come and the clock ──
  s.box(0, (TRAY - 700) / 2, W + 40, 700 + TRAY, '#f1dcb8', L.tray);
  s.box(0, TRAY, W + 40, 8, '#d3b27c', L.tray);
  s.text(-268, -424, s.say('coming'), 26, '#7a5a2a', L.tray + 1);
  const queue = Array.from({ length: 7 }, (_, i) => COLORS.map((_c, n) => {
    const g = new Group(ctx, [...look('engine' + n), ['c', 0, 0, 14, COLORS[n][0]], ...mark(n, 0, 0, 0.95)], 5000, -424, L.tray + 1);
    g.scale = i ? 1 : 1.25;
    return g;
  }));
  const showQueue = (): void => queue.forEach((set, i) => {
    const c = coming[state.next + i];
    set.forEach((g, n) => g.at(c && c[2] === n ? -156 + i * 72 + (i ? 10 : 0) : 5000, -424));
  });
  showQueue();
  const tips: Record<number, string> = { 1: 'tip1', 2: 'tip2', 3: 'tip3', 4: 'tip4', 5: 'tip5', 6: 'tip6', 10: 'tip10', 22: 'tip10' };
  s.text(0, -650, s.say(tips[level] ?? 'tipA'), 25, '#7a5a2a', L.tray + 1);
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
  s.each((dt) => { veil.alpha += ((looking && state.tick ? 0.35 : 0) - veil.alpha) * Math.min(1, dt * 8); });
  const clock = ctx.world.spawn({ x: 0, y: 0, tags: ['ticks'] });

  // ── trains ──
  const trains = new Map<number, Group[]>();
  const carsOf = (t: Train): Group[] => {
    let cars = trains.get(t.id);
    if (!cars) { cars = [new Group(ctx, [...look('engine' + t.color), ...mark(t.color, 1, 0, 0.8)], 5000, 0, L.train)]; trains.set(t.id, cars); }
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
    s.spark(h.x, h.y, '#ff5d6c', 8, 260, 500);
    showHud();
  };
  const tell = (n: News): void => {
    const x = cellX(n.cell), y = cellY(n.cell);
    if (n.kind === 'start') { sound('train', 0.7); showQueue(); }
    if (n.kind === 'waggon') { sound('waggon'); s.spark(x, y, '#ffffff', 8, 260, 0); s.shout(x, y + 34, '+1', 32, GOLD, 0.15); }
    if (n.kind === 'home') {
      const t = state.trains.find((q) => q.id === n.train), extra = (t?.cars ?? 1) - 1, home = homes[(p.cells[n.cell] as Cell).station];
      sound('home', 1, 1 + extra * 0.06);
      s.spark(x, y, GOLD, 10 + extra * 4, 380, 500);
      s.shout(x, y + 30, '+' + (100 + extra * 150), 34, GOLD, 0.35);
      void s.run(0.3, (k) => { home.scale = 1 + 0.16 * Math.sin(k * Math.PI); home.refresh(); });
      if (extra) void s.run(0.25, (k) => { load.scale = 1 + 0.35 * Math.sin(k * Math.PI); load.refresh(); });
      showHud();
    }
    if (n.kind === 'wrong') {
      const home = homes[(p.cells[n.cell] as Cell).station];
      sound('wrong');
      s.shout(clamp(x, -190, 190), y + 40, s.say('wrong'), 36, '#ffb3b8', 0.6);
      void s.run(0.4, (k) => { home.at(x + 10 * Math.sin(k * Math.PI * 5) * (1 - k), y); });
      lose();
    }
    if (n.kind === 'crash') {
      sound('crash');
      s.spark(x, y, '#ffffff', 14, 460, 300);
      s.spark(x, y, GOLD, 14, 420, 300);
      s.shout(clamp(x, -220, 220), y + 40, s.say('crash'), 46, '#ffb3b8', 0.6);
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
    } else if (flip(p, state, l.n)) {
      sound('switch');
      s.spark(l.x, l.y, GOLD, 5, 200, 0);
    } else {
      sound('nope');
      s.shout(l.x, l.y + 40, s.say('locked'), 28, '#ffffff', 0.2);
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
  const locks = p.turns.map((cell) => s.dot(cellX(cell), cellY(cell), 50, '#c3c9d4', L.floor + 2));
  s.each(() => locks.forEach((d, n) => { d.alpha = busy(state, p.turns[n]) ? 1 : 0; }));

  // ── panels ──
  const go = (n: number): void => { ctx.platform.event('level_start', { level: n }); ctx.goto('play', { level: n }); };
  const menu = (): void => {
    if (blocked) return;
    blocked = true;
    const m = new Panel(s, 640, s.say('paused'), BLUE);
    m.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { m.close(); blocked = false; });
    m.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { m.close(); showHelp(s, () => { blocked = false; }); });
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
    const m = new Panel(s, 800, s.say('won'), RED);
    // Every star says what it stands for.
    const got: [boolean, string][] = [[true, s.say('starEnd')], [state.hearts === HEARTS, s.say('starClean')], [state.brought >= day.goal, s.say('starCars', `${state.brought} / ${day.goal}`)]];
    got.forEach(([on, text], i) => {
      const x = (i - 1) * 186, y = 238;
      m.art(look('nostar'), x, y, 1.8);
      m.text(x, y - 76, text, s.lang === 'en' ? 21 : 23, on ? INK : '#8a94a8');
      if (on) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = m.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.spark(x, y, GOLD, 10, 420, 500);
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.8 * easeBack(k)); g.refresh(); });
      });
    });
    m.text(0, 76, last ? s.say('all') : s.say('score', points) + (points > old && old ? '   ' + s.say('record') : ''), last ? 36 : 40);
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
    const m = new Panel(s, offered ? 580 : 440, s.say('lost'), PLUM);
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
