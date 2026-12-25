// Magpie Bridge, the river itself: the falling piece, bridges flying away, and what comes after.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { BLUE, clamp, CREAM, easeBack, easeIn, GOLD, easeOut, GREY, Group, INK, L, mix, PLUM, ROSE, Stage, TEAL } from './kit';
import { CELL, cellX, cellY, FLOOR, hueOf, look, stoneLook, TOP } from './look';
import { Bird, Lover, Panel, progress, sky, start, startMusic } from './pieces';
import { cellsOf, CLOUD, COLS, endless, FLOCK, River, ROWS, type Beat, type Endless, type Level, type Spot } from './rules';
import { hear } from './sounds';

const PADS_Y = -608;

/** `press` runs from 1 to 0 while a stone gives way to one that fell beside it. */
interface View { group: Group; halo: Actor; kind: number; press: number }

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  // What the platform handed out: a stage, or the numbers of the endless river.
  const { stage: stageNo, level: plan, endless: wild } = data as { stage: number; level?: Level; endless?: Endless };
  const free = !!wild;
  const river = new River(wild ? endless(wild, 0) : plan!, () => ctx.random.next());
  const sound = (name: string, volume = 0.95): void => hear(ctx, name, { volume: volume });
  startMusic(ctx);
  ctx.platform.event('level_start', { level: free ? 'endless' : stageNo });

  // ── scenery ──
  sky(s);
  const midY = (TOP + FLOOR) / 2;
  const high = TOP - FLOOR;
  s.pic('river', 0, midY, L.river);
  // Darker water, so that the stones stand out.
  s.box(0, midY, 652, high, '#0a0c2e', L.river + 1).alpha = 0.35;
  for (let c = 0; c < COLS; c += 2) s.box(cellX(c), midY, CELL, high, '#8fa2ff', L.river + 1).alpha = 0.06;
  // Star dust drifts slowly with the river.
  s.fx.emitter(FX.current, { x: 0, y: midY + 120, rate: 2.4, layer: L.river + 2 });
  for (const side of [-1, 1]) s.pic('bank', side * 335, midY, L.river + 1).scaleX = side;

  // ── heading ──
  s.pic('bar', 0, 636, L.hud);
  s.sign(-236, 640, free ? s.say('endless') : s.say('stage', stageNo), 31, CREAM, L.hud + 1);
  const scoreText = s.sign(24, 640, '0', 42, GOLD, L.hud + 1);
  s.skin('chip', -180, 543, 328, 98, L.hud);
  s.skin('chip', 170, 543, 348, 98, L.hud);
  s.text(56, 543, s.say('next'), 23, CREAM, L.hud + 1);
  const goalText = s.text(-180, 543, '', 28, CREAM, L.hud + 1);
  const showGoal = (): void => {
    const b = s.say('bridges') + ' ' + river.bridges + (free ? '' : ' / ' + river.level.bridges);
    goalText.setText(river.level.clouds ? b + '\n' + s.say('clouds') + ' ' + river.cloudsLeft : b);
  };

  // The two walk towards each other as bridges are built.
  // Magpies of the bridges gather under their feet.
  const lovers = [new Lover(s, 'weaver', -285, 458, 0.72, L.hud + 3), new Lover(s, 'herder', 285, 458, 0.72, L.hud + 3)];
  let near = 0, nearTo = 0, sad = false;
  /** The piece would finish a bridge where it is now: the two lean towards each other. */
  let hot = false;
  const PERCH = [246, 186, 126, 66, 14];
  /** The birds that carry the two: `k` is how far a bird has come from the river, `away` how far it has left again. */
  let carry: { bird: Bird; slot: number; side: number; fromX: number; fromY: number; k: number; away: number }[] = [];
  let flownFrom = 0;
  const wayTo = (k: number): number => mix(285, 34, k);
  s.each((dt) => {
    const now = ctx.time.now, gap = nearTo - near;
    // They walk, they do not slide: a steady pace that ends softly.
    near += Math.sign(gap) * Math.min(Math.abs(gap), dt * Math.min(0.3, 0.05 + Math.abs(gap) * 2));
    lovers.forEach((who, i) => {
      const side = i ? 1 : -1;
      who.leanTo = sad ? side * 9 : hot ? -side * 7 : -side * 2 * near;
      who.at(side * wayTo(near), sad ? 454 : 458, dt, now + i * 2);
    });
    PERCH.forEach((x, slot) => {
      if (x < wayTo(nearTo) - 26 || !nearTo) return;
      for (const side of [-1, 1]) {
        if (carry.some((c) => c.slot === slot && c.side === side && !c.away)) continue;
        carry.push({ bird: new Bird(s, side * x, flownFrom, 0.62, L.hud + 2), slot: slot, side: side, fromX: side * (x + 60), fromY: flownFrom, k: 0, away: 0 });
      }
    });
    carry = carry.filter((c) => {
      c.k = Math.min(1, c.k + dt / 1.3);
      if (c.away || PERCH[c.slot] < wayTo(nearTo) - 26 || !nearTo) c.away += dt / 1.2;
      if (c.away >= 1) { c.bird.kill(); return false; }
      const k = easeOut(c.k), x = c.side * PERCH[c.slot];
      c.bird.angle = c.away ? 20 : 26 * (1 - k);
      c.bird.at(mix(c.fromX, x, k) + 160 * c.away * c.away, mix(c.fromY, 420, k) + 2 * Math.sin(now * 1.2 + c.slot) + 150 * c.away * c.away, now * (c.k < 1 || c.away ? 2.6 : 0.9));
      c.bird.fade(Math.min(1, c.k * 4, (1 - c.away) * 3));
      return true;
    });
  });

  // ── stones ──
  const views = new Map<number, View>();
  const makeStone = (kind: number, x: number, y: number, tags: string[] = []): View => {
    const halo = s.pic('halo', x, y, L.stone - 1);
    halo.alpha = 0;
    return { group: new Group(ctx, stoneLook(kind), x, y, L.stone, tags), halo: halo, kind: kind, press: 0 };
  };
  const place = (v: View, x: number, y: number): void => { v.group.at(x, y); v.halo.x = x; v.halo.y = y; };
  const drop = (v: View): void => { v.group.kill(); v.halo.kill(); };
  let lit = new Set<number>();
  river.cells.forEach((c, i) => { if (c) views.set(c.id, makeStone(c.kind, cellX(i % COLS), cellY(Math.floor(i / COLS)), ['stone', 'k' + c.kind])); });
  let clearing = false;
  s.each((dt) => {
    const now = ctx.time.now, glow = 0.62 + 0.06 * Math.sin(now * 1.2);
    views.forEach((v, id) => {
      if (clearing) return;
      v.halo.alpha += ((lit.has(id) ? glow : 0) - v.halo.alpha) * Math.min(1, dt * 6);
      v.press = Math.max(0, v.press - dt / 0.5);
      const give = Math.sin(v.press * Math.PI);
      if (v.kind === CLOUD) {
        // Clouds are never quite still: they swell and shrink like breath.
        v.group.scale = 1 + 0.035 * Math.sin(now * 0.9 + id) + 0.05 * give;
        v.group.squash = 1 - 0.14 * give;
      } else {
        v.group.scale = 1;
        v.group.squash = 1 - 0.1 * give;
      }
      v.group.refresh();
    });
  });
  /** The stones and clouds beside and under a landed stone give way a little. */
  const nudge = (landed: { col: number; row: number }[]): void => {
    for (const { col, row } of landed) for (const [dc, dr] of [[-1, 0], [1, 0], [0, -1]]) {
      const c = col + dc, r = row + dr;
      if (c < 0 || c >= COLS || r < 0 || r >= ROWS || landed.some((q) => q.col === c && q.row === r)) continue;
      const st = river.cells[r * COLS + c], v = st && views.get(st.id);
      if (!v || v.press > 0) continue;
      v.press = 1;
      if (v.kind === CLOUD) s.fx.burst(FX.puff, cellX(c), cellY(r));
    }
  };

  // ── the falling piece ──
  let hand: View[] = [];
  let ghosts: Actor[] = [];
  let pose = { x: 0, y: 0 };
  /** While a piece turns, how far each stone still is from its new place. */
  let swing: { x: number; y: number }[] = [];
  let squeeze = 0;
  let spots: Spot[] = [];
  const showGhost = (): void => {
    const to = river.landing();
    hot = river.willBridge();
    ghosts.forEach((g, i) => { g.x = cellX(to[i].col); g.y = cellY(to[i].row); g.visible = to[i].row < ROWS; });
  };
  const clearHand = (): void => {
    for (const v of hand) drop(v);
    for (const g of ghosts) g.kill();
    hand = [];
    ghosts = [];
  };
  const showHand = (): void => {
    clearHand();
    const p = river.piece;
    if (!p) return;
    spots = river.spots(p);
    pose = { x: 0, y: CELL * 0.6 };
    swing = p.kinds.map(() => ({ x: 0, y: 0 }));
    hand = p.kinds.map((k, i) => makeStone(k, cellX(spots[i].col), cellY(spots[i].row), ['hand', 'k' + k, 's' + p.shape]));
    ghosts = p.kinds.map((k) => s.box(0, 0, 60, 60, hueOf(k), L.ghost, 20));
    showGhost();
  };
  /** Follow the rules' piece: the picture slides after it. */
  const follow = (turned = false): void => {
    const to = river.spots(river.piece!);
    if (turned) to.forEach((q, i) => { swing[i].x += cellX(spots[i].col) - cellX(q.col); swing[i].y += cellY(spots[i].row) - cellY(q.row); });
    else { pose.x += cellX(spots[0].col) - cellX(to[0].col); pose.y += cellY(spots[0].row) - cellY(to[0].row); }
    spots = to;
    showGhost();
  };
  s.each((dt) => {
    pose.x -= pose.x * Math.min(1, dt * 26);
    pose.y -= pose.y * Math.min(1, dt * 20);
    squeeze = Math.max(0, squeeze - dt / 0.25);
    const slow = 1 - Math.min(1, dt * 18), lean = clamp(-pose.x * 0.16, -9, 9), give = 1 - 0.12 * Math.sin(squeeze * Math.PI);
    hand.forEach((v, i) => {
      swing[i].x *= slow; swing[i].y *= slow;
      // The stones lean a little into a step to the side.
      v.group.angle = lean;
      v.group.squash = give;
      place(v, cellX(spots[i].col) + pose.x + swing[i].x, cellY(spots[i].row) + pose.y + swing[i].y);
    });
    // A steady light, no blinking: the player looks here all the time.
    for (const g of ghosts) { g.alpha = hot ? 0.8 : 0.42; g.scaleX = g.scaleY = hot ? 1.08 : 1; }
    for (const v of hand) v.halo.alpha = hot ? 0.7 : 0;
  });

  let queue: Group[] = [];
  const showQueue = (): void => {
    for (const g of queue) g.kill();
    queue = [];
    river.next.slice(0, 2).forEach((n, q) => {
      const cells = cellsOf(n.shape, 0);
      const cx = (Math.min(...cells.map((c) => c[0])) + Math.max(...cells.map((c) => c[0]))) / 2;
      const cy = (Math.min(...cells.map((c) => c[1])) + Math.max(...cells.map((c) => c[1]))) / 2;
      const scale = q ? 0.3 : 0.4;
      cells.forEach(([x, y], i) => {
        const g = new Group(ctx, stoneLook(n.kinds[i]), 0, 0, L.hud + 2);
        g.scale = scale;
        g.at((q ? 282 : 172) + (x - cx) * CELL * scale, 543 + (y - cy) * CELL * scale * 0.88);
        queue.push(g);
      });
    });
  };

  // ── buttons under the river ──
  type Pad = { name: string; x: number; w: number; face: Actor; icon: Actor; push: number };
  const pad = (name: string, x: number, w: number, icon: string): Pad => {
    const face = s.skin('pad', x, PADS_Y, w, 108, L.hud + 1);
    ctx.world.spawn({ x: x, y: PADS_Y, tags: ['button', 'pad-' + name] });
    return { name: name, x: x, w: w, face: face, icon: s.pic(icon, x, PADS_Y + 3, L.hud + 2), push: 0 };
  };
  const pads: Pad[] = [pad('left', -286, 126, 'icon-left'), pad('right', -152, 126, 'icon-right'), pad('moon', 0, 154, 'newmoon'), pad('turn', 152, 126, 'icon-turn'), pad('drop', 286, 126, 'icon-drop')];
  const moonFace = s.pic('moon', 0, PADS_Y + 3, L.hud + 3);
  const moonHalo = s.pic('halo', 0, PADS_Y + 3, L.hud + 2, 1.5);
  let moonK = 0, moonPush = 0;
  s.each((dt) => {
    for (const p of pads) {
      p.push = Math.max(0, p.push - dt * 7);
      const k = 1 - 0.06 * Math.min(1, p.push * 2);
      p.face.scaleX = p.face.scaleY = p.icon.scaleX = p.icon.scaleY = k;
    }
    // The new moon grows bright as it fills.
    moonK += (river.flock / FLOCK - moonK) * Math.min(1, dt * 6);
    const full = river.ready;
    moonFace.alpha = full ? 1 : 0.85 * moonK;
    moonPush = Math.max(0, moonPush - dt / 0.5);
    moonFace.scaleX = moonFace.scaleY = (full ? 1.04 : 0.55 + 0.45 * moonK) * (1 + 0.1 * Math.sin(moonPush * Math.PI));
    moonHalo.alpha = full ? 0.75 + 0.1 * Math.sin(ctx.time.now * 1.2) : 0;
  });

  // ── flow of the game ──
  let state: 'wait' | 'fall' | 'busy' | 'over' = 'wait';
  let paused = false;
  let helped = false;
  let sink = 0, rest = 0, shifts = 0;

  const refresh = (): void => {
    showGoal();
    scoreText.setText(String(river.score));
    const before = lit;
    lit = river.lit();
    // The bank answers where stones have just taken hold of it.
    river.cells.forEach((c, i) => {
      const col = i % COLS;
      if (c && (col === 0 || col === COLS - 1) && lit.has(c.id) && !before.has(c.id)) s.fx.burst(FX.hold, col ? 326 : -326, cellY(Math.floor(i / COLS)));
    });
    nearTo = free ? (river.bridges % 4) / 4 : Math.min(1, river.bridges / river.level.bridges);
  };

  const nextPiece = (): void => {
    const ok = river.enter();
    showQueue();
    if (!ok) { void lose(); return; }
    sink = 0; rest = 0; shifts = 0;
    showHand();
    state = 'fall';
  };

  /** Lights of the bridge go to the moon and fill it. */
  const feedMoon = (stones: { col: number; row: number; kind: number }[]): void => {
    if (river.ready && moonK > 0.99) return;
    stones.filter((_, i) => i % 2 === 0).slice(0, 6).forEach((st, i) => {
      const x0 = cellX(st.col), y0 = cellY(st.row), bend = (i % 2 ? 1 : -1) * 70;
      const light = s.pic('halo', x0, y0, L.fly - 2, 0.42);
      void s.run(0.8, (k) => {
        const q = k * k * (3 - 2 * k);
        light.x = mix(x0, 0, q) + bend * Math.sin(k * Math.PI);
        light.y = mix(y0, PADS_Y, q);
        light.alpha = Math.min(1, k * 5, (1 - k) * 6);
      }, 0.15 + i * 0.07).then(() => { light.kill(); if (!moonPush) moonPush = 1; });
      light.alpha = 0;
    });
  };

  const flyAway = (stones: { col: number; row: number; kind: number }[]): void => {
    const list = [...stones].sort((a, b) => a.col - b.col);
    list.forEach((st, i) => {
      s.fx.burst(FX.lit(hueOf(st.kind)), cellX(st.col), cellY(st.row), { layer: L.effect });
      if (list.length > 14 && i % 2) return;
      const x0 = cellX(st.col), y0 = cellY(st.row);
      const b = new Bird(s, x0, y0, 0.75, L.fly);
      const lift = ctx.random.range(420, 760), side = ctx.random.range(120, 420);
      b.angle = 24;
      const dust = s.fx.trail(b.up.parts[0].a, { effect: FX.wake, rate: 22, layer: L.fly - 1 });
      void s.run(1.35, (k) => {
        b.at(x0 + side * k, y0 + lift * k * k + 40 * Math.sin(k * 6), ctx.time.now * 3.2);
        b.fade(Math.min(1, (1 - k) * 4));
      }, st.col * 0.03).then(() => { dust.stop(); b.kill(); });
    });
  };

  const settle = async (): Promise<void> => {
    let chain = 0;
    for (;;) {
      const wasReady = river.ready;
      const step = Math.floor(river.bridges / 4);
      const b = river.beat(chain + 1);
      if (!b) break;
      chain++;
      // The bridge lights up from the left bank to the right one.
      const all = b.bridges.reduce<Beat['bridges'][0]['stones']>((sum, x) => sum.concat(x.stones), []);
      sound('bridge' + Math.min(4, chain));
      clearing = true;
      await s.run(0.42, (k) => {
        for (const st of all) {
          const v = views.get(st.id)!;
          const on = clamp((k * (COLS + 3) - st.col) / 3, 0, 1);
          v.group.scale = 1 + 0.14 * Math.sin(on * Math.PI);
          v.group.refresh();
          v.halo.alpha = on;
          v.halo.scaleX = v.halo.scaleY = 1 + 0.25 * on;
        }
      });
      sound('birds', 0.8);
      flyAway(all);
      feedMoon(all);
      for (const who of lovers) who.hop();
      flownFrom = all.reduce((sum, st) => sum + cellY(st.row), 0) / all.length;
      clearing = false;
      const mid = all.reduce((sum, st) => sum + cellY(st.row), 0) / all.length;
      s.fx.burst(FX.feathers, 0, mid, { layer: L.fly });
      for (const st of all) { drop(views.get(st.id)!); views.delete(st.id); }
      for (const c of b.clouds) {
        s.fx.burst(FX.blown, cellX(c.col), cellY(c.row));
        drop(views.get(c.id)!);
        views.delete(c.id);
      }
      if (b.clouds.length) sound('cloud');
      const words = chain > 1 ? s.say('chain', chain) : b.bridges.length > 1 ? s.say('double') : s.say('bridge');
      s.shout(0, clamp(mid, FLOOR + 160, TOP - 160), words, s.lang === 'en' ? 72 : 64, chain > 1 ? GOLD : CREAM);
      s.shout(0, clamp(mid, FLOOR + 160, TOP - 160) - 74, '+' + b.score, 44, GOLD);
      refresh();
      await s.run(0.16, () => undefined);
      if (b.falls.length) {
        await s.run(0.26, (k) => {
          for (const f of b.falls) place(views.get(f.id)!, cellX(f.col), cellY(mix(f.from, f.to, easeIn(k))));
        });
        sound('land', 0.85);
        nudge(b.falls.map((f) => ({ col: f.col, row: f.to })));
        for (const f of b.falls) { const v = views.get(f.id); if (v) v.press = 1; }
      }
      if (!wasReady && river.ready) { sound('moon'); s.shout(0, PADS_Y + 120, s.say('moon'), 40, GOLD, 0.8); }
      if (wild) {
        river.level = endless(wild, river.bridges);
        if (Math.floor(river.bridges / wild.every) > step) { sound('faster'); s.shout(0, 200, s.say('faster'), 56, CREAM, 0.7); }
      }
    }
  };

  const putDown = async (hard: boolean): Promise<void> => {
    state = 'busy';
    const from = hand.map((v) => ({ x: v.group.x, y: v.group.y }));
    const moving = hand;
    hand = [];
    for (const g of ghosts) g.kill();
    ghosts = [];
    const stones = river.drop();
    hot = false;
    stones.forEach((st, i) => {
      moving[i].halo.alpha = 0;
    });
    if (hard) stones.forEach((st, i) => {
      const way = from[i].y - cellY(st.row);
      for (let d = CELL * 0.6; d < way; d += CELL * 0.8) s.fx.burst(FX.plunge, cellX(st.col), cellY(st.row) + d, { amount: 0.4 });
    });
    const far = Math.max(...stones.map((st, i) => from[i].y - cellY(st.row)));
    await s.run(clamp(far / (hard ? 5200 : 2600), 0.03, 0.3), (k) => {
      stones.forEach((st, i) => place(moving[i], mix(from[i].x, cellX(st.col), Math.min(1, k * 3)), mix(from[i].y, cellY(st.row), easeIn(k))));
    });
    // Lying stones carry other tags than falling ones, so an automatic playtest can tell them apart.
    stones.forEach((st, i) => {
      drop(moving[i]);
      moving[i] = makeStone(st.kind, cellX(st.col), cellY(st.row), ['stone', 'k' + st.kind]);
      views.set(st.id, moving[i]);
    });
    sound(hard ? 'drop' : 'land');
    stones.forEach((st) => s.fx.burst(FX.ripple, cellX(st.col), cellY(st.row) - 24));
    for (const v of moving) v.press = 1;
    nudge(stones);
    river.score += hard ? 2 : 1;
    refresh();
    await settle();
    refresh();
    // The end of the game waits while the pause panel is open.
    while (paused) await s.run(0.1, () => undefined);
    if (river.done && !free) { void win(); return; }
    if (river.over) { void lose(); return; }
    nextPiece();
  };

  const step = (dx: number): boolean => {
    if (state !== 'fall' || paused) return false;
    // Against the bank or another stone the piece only leans.
    if (!river.move(dx, 0)) { if (Math.abs(pose.x) < 2) pose.x = dx * 9; return false; }
    if (shifts++ < 12) rest = 0;
    follow();
    sound('move', 0.8);
    return true;
  };
  const down = (): boolean => {
    if (state !== 'fall' || paused || !river.move(0, -1)) return false;
    sink = 0; rest = 0;
    follow();
    return true;
  };
  const turn = (): void => {
    if (state !== 'fall' || paused) return;
    if (!river.turn()) { sound('nope', 0.6); squeeze = 1; return; }
    if (shifts++ < 12) rest = 0;
    follow(true);
    sound('turn', 0.7);
  };
  const slam = (): void => { if (state === 'fall' && !paused) void putDown(true); };
  const callMoon = (): void => {
    if (state !== 'fall' || paused) return;
    if (!river.call()) {
      // How many stones have flown for the moon so far.
      sound('nope', 0.6);
      moonPush = 1;
      s.shout(0, PADS_Y + 104, river.flock + ' / ' + FLOCK, 40, GOLD, 0.7);
      return;
    }
    sound('moon');
    const keep = { ...pose };
    showHand();
    pose = keep;
    for (const v of hand) s.fx.burst(FX.moonlight, v.group.x, v.group.y);
  };

  // ── input ──
  // Held keys and buttons repeat after a short wait.
  let held = '', heldFor = 0;
  let grab: { x: number; y: number; at: number; col: number; lastY: number; moved: boolean } | null = null;
  const act = (name: string): void => {
    const p = pads.find((q) => q.name === name);
    if (p) p.push = 1;
    if (name === 'left') step(-1);
    else if (name === 'right') step(1);
    else if (name === 'down') down();
    else if (name === 'turn') turn();
    else if (name === 'drop') slam();
    else if (name === 'moon') callMoon();
  };
  let wasDown = false;
  const input = (dt: number): void => {
    const p = ctx.input.pointer;
    let holding = '';
    for (const name of ['left', 'right', 'down']) if (ctx.input.down(name)) holding = name;
    if (ctx.input.device === 'pad') {
      const st = ctx.input.stick('slide');
      if (st.y < -0.6) holding = 'down'; else if (Math.abs(st.x) > 0.5) holding = st.x < 0 ? 'left' : 'right';
    }
    for (const name of ['turn', 'drop', 'moon']) if (ctx.input.pressed(name)) act(name);
    const over = pads.find((q) => Math.abs(p.x - q.x) < q.w / 2 + 5 && Math.abs(p.y - PADS_Y) < 64);
    if (p.pressed) {
      if (over) { if (over.name !== 'left' && over.name !== 'right') act(over.name); else if (!p.down) act(over.name); }
      else if (p.y < TOP + 20 && p.y > FLOOR - 10) grab = { x: p.x, y: p.y, at: ctx.time.now, col: 0, lastY: p.y, moved: false };
    }
    if (p.down && !grab && over && (over.name === 'left' || over.name === 'right')) holding = over.name;
    if (holding !== held) { held = holding; heldFor = 0; if (held) act(held); }
    else if (held) {
      heldFor += dt;
      const gap = held === 'down' ? 0.045 : 0.06;
      const wait = held === 'down' ? 0.045 : 0.2;
      while (heldFor > wait + gap) { heldFor -= gap; act(held); }
    }
    if (grab && p.down) {
      const col = Math.round((p.x - grab.x) / (CELL * 0.8));
      while (grab.col !== col) { const d = Math.sign(col - grab.col); step(d); grab.col += d; grab.moved = true; }
      // A slow pull down sinks the piece cell by cell.
      if (ctx.time.now - grab.at > 0.28) {
        while (grab.lastY - p.y > CELL * 0.7) { grab.lastY -= CELL * 0.7; grab.moved = true; down(); }
      }
    }
    if (grab && !p.down && (wasDown || p.pressed)) {
      const fast = ctx.time.now - grab.at < 0.32;
      if (fast && grab.y - p.y > 70 && Math.abs(p.x - grab.x) < grab.y - p.y) slam();
      else if (!grab.moved && Math.hypot(p.x - grab.x, p.y - grab.y) < 26) turn();
      grab = null;
    }
    wasDown = p.down;
  };

  s.each((dt) => {
    if (paused && ctx.input.pressed('pause')) { goOn(); return; }
    s.menus = paused || state === 'over' || state === 'wait';
    if (s.menus) { grab = null; held = ''; return; }
    if (ctx.input.pressed('pause')) { pause(); return; }
    input(dt);
    if (state !== 'fall') return;
    sink += dt;
    const probe = { ...river.piece!, row: river.piece!.row - 1 };
    if (river.fits(probe)) {
      if (sink >= river.level.pace) down();
    } else {
      rest += dt;
      if (rest > 0.5) void putDown(false);
    }
  });

  // ── panels ──
  const leave = async (scene: string, to?: { stage: number }): Promise<void> => {
    await ctx.platform.ads.break();
    if (to) start(ctx, to.stage); else ctx.goto(scene);
  };

  const intro = (): void => {
    const groups: Group[] = [];
    const lv = river.level;
    const tip = free ? 'tipEndless' : lv.tip;
    const demo = stageNo === 1 || stageNo === 2;
    const height = stageNo === 1 ? 900 : demo ? 700 : stageNo === 0 ? 690 : tip ? 520 : 390;
    const p = new Panel(s, height, free ? s.say('endless') : s.say('stage', stageNo), 620);
    let y = height / 2 - 112;
    p.text(0, y, free ? s.say('goalEndless') : s.say(lv.clouds ? 'goalClouds' : 'goal', lv.bridges), 30, INK);
    y -= 40;
    if (!free) p.text(0, y, s.say('par', lv.par[0]), 24, GREY);
    if (demo) {
      // A small picture of a finished bridge.
      y -= 124;
      p.parts.push(s.box(0, y, 480, 176, '#191c52', L.panel, 12), s.box(-236, y, 10, 176, '#7ff0c8', L.panel, 5), s.box(236, y, 10, 176, '#7ff0c8', L.panel, 5));
      const path = stageNo === 1 ? [0, 0, 1, 1, 1, 0, 0, 0] : [0, 1, 0, 1, 2, 1, 0, 1];
      path.forEach((r, i) => {
        const g = new Group(ctx, stoneLook(stageNo === 1 ? 0 : 1), 0, 0, L.panel + 1);
        g.scale = 0.7;
        g.at(-196 + i * 56, y - 54 + r * 54);
        groups.push(g);
        if (r > 0) for (let k = 0; k < r; k++) {
          const f = new Group(ctx, stoneLook(stageNo === 1 ? 1 : 0), 0, 0, L.panel + 1);
          f.scale = 0.7;
          f.at(-196 + i * 56, y - 54 + k * 54);
          f.fade(0.45);
          groups.push(f);
        }
      });
      y -= 96;
    }
    if (tip) { y -= 74; p.text(0, y, s.say(tip), 28, INK); }
    // How to play, for whatever the player holds.
    if (stageNo <= 1) {
      p.text(0, y - 130, s.say(ctx.input.device), 31, INK);
    }
    p.button(0, -height / 2 + 76, 320, 92, s.say('go'), ROSE, 'go', () => {
      p.close();
      for (const g of groups) g.kill();
      nextPiece();
    });
  };

  /** Closes the pause panel. */
  let goOn: () => void = () => undefined;
  const pause = (): void => {
    if (paused || state === 'over' || state === 'wait') return;
    paused = true; ctx.platform.mayLeave(true);
    const p = new Panel(s, 560, s.say('paused'));
    goOn = () => { p.close(); paused = false; ctx.platform.mayLeave(false); };
    p.button(0, 100, 420, 92, s.say('resume'), ROSE, 'resume', () => goOn());
    p.button(0, -20, 420, 84, s.say('retry'), BLUE, 'retry', () => { void leave('play', { stage: stageNo }); });
    p.button(0, -134, 420, 84, s.say(free ? 'back' : 'stages'), PLUM, 'stages', () => { void leave(free ? 'title' : 'stages'); });
  };
  s.icon('btn-menu', 306, 638, 0.86, L.hud + 1, 'pause', pause);

  const win = async (): Promise<void> => {
    state = 'over';
    clearHand();
    nearTo = 1;
    const stars = helped ? 1 : river.stars;
    const saved = progress(ctx);
    for (let i = 0; i < stageNo; i++) saved.stars[i] = saved.stars[i] || 0;
    saved.stars[stageNo - 1] = Math.max(saved.stars[stageNo - 1], stars);
    ctx.save.set('progress', saved);
    // The platform opens the next stage.
    const told = ctx.content.result('levels', stageNo - 1, { won: true, score: river.score });
    ctx.platform.event('level_end', { level: stageNo, won: true, score: river.score, stars: stars, pieces: river.pieces });
    ctx.platform.event('game_over', { level: stageNo, score: river.score });
    await s.run(1.1, () => undefined);
    sound('win');
    for (const who of lovers) who.hop();
    s.fx.burst(FX.meeting, 0, 456, { layer: L.fly });
    await s.run(0.7, () => undefined);
    await told;
    const p = new Panel(s, 680, s.say('won'));
    for (let i = 0; i < 3; i++) p.icon('nostar', -140 + i * 140, 186 + (i === 1 ? 20 : 0), 1.9);
    p.sign(0, 58, s.say('score', river.score), 44);
    p.text(0, 4, s.say('pieces', river.pieces) + '   ·   ' + s.say('par', river.level.par[0]), 22, GREY);
    const last = stageNo === ctx.content.count('levels');
    p.button(0, -90, 420, 96, last ? s.say('endless') : s.say('onward'), ROSE, 'next', () => { void leave('play', { stage: last ? 0 : stageNo + 1 }); });
    p.button(-108, -214, 204, 80, s.say('retry'), GOLD, 'retry', () => { void leave('play', { stage: stageNo }); });
    p.button(108, -214, 204, 80, s.say('stages'), PLUM, 'stages', () => { void leave('stages'); });
    for (let i = 0; i < stars; i++) {
      await s.run(0.28, () => undefined);
      const g = p.icon('star', -140 + i * 140, 186 + (i === 1 ? 20 : 0), 0.01);
      sound('star' + (i + 1));
      s.fx.burst(FX.starLands, g.x, g.y, { layer: L.panel + 2 });
      void s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
    }
  };

  const lose = async (): Promise<void> => {
    state = 'over';
    clearHand();
    sound('lose');
    sad = true;
    void s.run(0.6, (k) => { views.forEach((v) => { v.group.fade(1 - 0.5 * k); }); });
    await s.run(0.8, () => undefined);
    const best = ctx.content.best('endless', 0), record = free && river.score > best;
    if (free) void ctx.content.result('endless', 0, { won: false, score: river.score, rank: river.score });
    // A lost stage is handed in when the player goes, because the magpies may still carry stones away.
    const go = (scene: string, to?: { stage: number }): void => {
      if (!free) void ctx.content.result('levels', stageNo - 1, { won: false, score: 0 });
      void leave(scene, to);
    };
    ctx.platform.event('level_end', { level: free ? 'endless' : stageNo, won: false, score: river.score, stars: 0, pieces: river.pieces, bridges: river.bridges });
    ctx.platform.event('game_over', { level: free ? 'endless' : stageNo, score: river.score });
    const offer = !helped && ctx.platform.ads.rewardReady;
    const height = offer ? 680 : 570;
    const p = new Panel(s, height, s.say('lost'));
    let y = height / 2 - 110;
    p.text(0, y, s.say('score', river.score) + '   ·   ' + s.say('built', river.bridges), 36, INK);
    y -= 50;
    p.text(0, y, free ? (record ? s.say('record') : s.say('best', best)) : s.say('goal', river.level.bridges), 26, record ? ROSE : GREY);
    y -= 92;
    if (offer) {
      p.button(0, y, 480, 92, s.say('more'), TEAL, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          sad = false;
          p.close();
          for (const id of river.rescue()) {
            const v = views.get(id)!;
            s.fx.burst(FX.lit(hueOf(v.kind)), v.group.x, v.group.y, { amount: 0.5 });
            drop(v);
            views.delete(id);
          }
          views.forEach((v) => v.group.fade(1));
          refresh();
          nextPiece();
        });
      });
      y -= 116;
    }
    p.button(0, y, 420, 92, s.say('retry'), ROSE, 'retry', () => { go('play', { stage: stageNo }); });
    p.button(0, y - 112, 420, 80, s.say(free ? 'back' : 'stages'), PLUM, 'stages', () => { go(free ? 'title' : 'stages'); });
  };

  refresh();
  showQueue();
  ctx.time.after(0.25, intro);
}

