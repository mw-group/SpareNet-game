// Dew & Dye, the garden itself: aiming, the flight of a shot, and showing what the rules answer.

import type { Actor, Ctx } from '../../../engine/api/core';
import { Bug } from './bug';
import * as FX from './effects';
import { clamp, CREAM, easeBack, easeIn, easeOut, GOLD, GREEN, Group, L, mix, RED, Stage } from './kit';
import { DEW, look } from './look';
import { branch, garden, levelCount, openLevel, Panel, progress, showHelp, startMusic, total } from './pieces';
import { bugs, EXTRA, fieldOf, fly, FROM, land, LEAN, near, dye, PER_BUG, PER_SHOT, pointsOf, starsOf, TOP, xOf, yOf, type Flight, type Level } from './rules';
import { hear } from './sounds';

const HUD_Y = 622;
/** Below this line the finger slides a knob; above it the finger points at the goal. */
const SLIDE_TOP = -490;
const SLIDE_Y = -574;
const REACH = 300;
/** Where ladybugs that are awake sit. */
const EDGE_Y = 572;
const CANCEL_Y = -648;
const NEXT = { x: -232, y: -408 };

const HINTS: Record<number, [string, string]> = { 2: ['hintDye', 'hintDyeText'], 11: ['hintClear', 'hintClearText'], 16: ['hintStone', 'hintStoneText'] };

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const { index, level } = data as { index: number; level: Level };
  const saved = progress(ctx);
  const sound = (name: string, rate = 1, volume = 1): void => hear(ctx, name, { volume: volume, rate: rate });
  let field = fieldOf(level);
  let shots = level.shots;
  let used = 0;
  let score = 0;
  let held = level.queue[0];
  let next = level.queue[1];
  let busy = true;
  let covered = false;
  let helped = false;
  let angle = 0;
  let asleep = bugs(field);

  // ── garden and head-up display ──
  garden(s);
  branch(s, TOP + 48);
  s.pic('bar', 0, HUD_Y + 14, L.hud - 2);
  s.sign(-256, HUD_Y + 8, s.say('level', index), 31, CREAM, L.hud);
  const bugIcon = new Group(ctx, look('awake'), -70, HUD_Y + 4, L.hud);
  bugIcon.scale = 0.8;
  bugIcon.refresh();
  const bugText = s.sign(-14, HUD_Y + 8, String(asleep), 40, CREAM, L.hud);
  const scoreText = s.sign(140, HUD_Y + 8, '0', 34, GOLD, L.hud);
  s.icon('btn-menu', 300, HUD_Y + 6, 0.95, L.hud, 'pause', () => pause());

  // ── the drops ──
  const drops: Record<number, Group> = {};
  const put = (cell: number, kind: string): Group => {
    drops[cell]?.kill();
    return (drops[cell] = new Group(ctx, look(kind), xOf(cell), yOf(cell), L.drop, ['drop', 'c' + cell, kind]));
  };
  for (let cell = 0; cell < field.length; cell++) if (field[cell] !== '.') put(cell, field[cell]);

  // ── the flower that shoots, the next drop, the shots left ──
  const leaf = new Group(ctx, look('leaf'), NEXT.x, NEXT.y - 6, L.hud);
  leaf.scale = 1.15;
  leaf.refresh();
  s.pic('stem', FROM.x, FROM.y - 74, L.vine);
  const flower = new Group(ctx, look('flower'), FROM.x, FROM.y, L.hud, ['flower']);
  let heldView = new Group(ctx, look(held), FROM.x, FROM.y, L.hud + 2, ['held', held]);
  let nextView: Group | null = new Group(ctx, look(next), NEXT.x, NEXT.y, L.hud + 2, ['next', next]);
  nextView.scale = 0.72;
  nextView.refresh();
  s.text(NEXT.x, NEXT.y - 76, s.say('next'), 25, CREAM, L.hud);
  const shotText = s.sign(232, NEXT.y, String(shots), 62, CREAM, L.hud);
  s.text(232, NEXT.y - 76, s.say('shots'), 25, CREAM, L.hud);
  ctx.world.spawn({ x: NEXT.x, y: NEXT.y, tags: ['button', 'swap'] });

  // ── the thumb's track ──
  s.skin('track', 0, SLIDE_Y, 672, 62, L.hud);
  for (let i = -6; i <= 6; i++) s.box((i * REACH) / 6, SLIDE_Y, 4, i % 3 ? 12 : 24, '#3f6b4c88', L.hud, 2);
  const knob = [s.pic('knob', 0, SLIDE_Y, L.hud + 1)];
  const note = s.text(0, -646, s.say('slide'), 24, CREAM, L.hud);

  const showShots = (): void => { shotText.setText(String(shots)); };
  const turnTo = (a: number): void => {
    angle = clamp(a, -LEAN, LEAN);
    flower.angle = -angle;
    flower.refresh();
    for (const k of knob) k.x = (angle / LEAN) * REACH;
  };

  // ── the dotted line, and what the shot would do ──
  const dots = Array.from({ length: 48 }, () => s.dot(5000, 0, 6.5, '#ffffff', L.effect));
  let ghost: Actor[] = [];
  let ghostKey = '';
  let flight: Flight | null = null;
  const hideAim = (): void => {
    for (const d of dots) d.x = 5000;
    for (const g of ghost) g.kill();
    ghost = [];
    ghostKey = '';
    flight = null;
  };
  const showAim = (): void => {
    flight = fly(field, angle);
    const gap = 36;
    let skip = 62 + ((ctx.time.now * 30) % gap), n = 0;
    for (let i = 1; i < flight.points.length; i++) {
      const a = flight.points[i - 1], b = flight.points[i];
      const long = Math.hypot(b.x - a.x, b.y - a.y);
      let at = skip;
      for (; at < long && n < dots.length; at += gap) { dots[n].x = mix(a.x, b.x, at / long); dots[n].y = mix(a.y, b.y, at / long); dots[n++].alpha = 0.95; }
      skip = at - long;
    }
    for (; n < dots.length; n++) dots[n].x = 5000;
    const key = flight.cell + held;
    if (key === ghostKey) return;
    ghostKey = key;
    for (const g of ghost) g.kill();
    ghost = [];
    const cell = flight.cell;
    if (cell < 0) return;
    const ring = s.dot(xOf(cell), yOf(cell), 34, DEW[held][0], L.effect);
    ring.alpha = 0.55;
    ghost.push(ring);
    // Drops that would change show their new colour in the middle.
    for (const c of near(cell)) {
      const color = dye(field[c], held);
      if (color !== field[c]) ghost.push(s.dot(xOf(c), yOf(c), 20, '#ffffff', L.effect), s.dot(xOf(c), yOf(c), 16, DEW[color][0], L.effect));
    }
  };

  const wait = (t: number): Promise<void> => s.run(t, () => undefined);

  /** A swap asked for while a shot is still under way happens right after it. */
  let swapLater = false;
  const swap = (): void => {
    if (busy) swapLater = !swapLater;
    if (busy || !nextView) return;
    sound('swap');
    [held, next] = [next, held];
    const a = heldView, b = nextView;
    heldView = b;
    nextView = a;
    void s.run(0.16, (k) => {
      a.scale = mix(1, 0.72, k); a.at(mix(FROM.x, NEXT.x, k), mix(FROM.y, NEXT.y, k) + 40 * Math.sin(k * Math.PI));
      b.scale = mix(0.72, 1, k); b.at(mix(NEXT.x, FROM.x, k), mix(NEXT.y, FROM.y, k) - 30 * Math.sin(k * Math.PI));
    });
    tagHeld();
  };
  // Only for automatic playtests.
  let mark: Actor | null = null;
  const tagHeld = (): void => {
    mark?.kill();
    mark = ctx.world.spawn({ x: FROM.x, y: FROM.y, tags: ['now', held, next] });
  };
  tagHeld();

  // Sleepers breathe, each in its own time.
  s.each(() => {
    for (const cell in drops) {
      const g = drops[cell];
      if (kindOf[cell] !== 'l' || g.scale < 0.95) continue;
      g.scale = 1 + 0.022 * Math.sin(ctx.time.now * 1.5 + Number(cell));
      g.refresh();
    }
  });
  /** A drop arrives: the drops around it give way and swing back once. */
  const press = (x: number, y: number, not: number): void => {
    const hit = Object.keys(drops).map(Number).filter((c) => c !== not && Math.hypot(xOf(c) - x, yOf(c) - y) < 170).map((c) => {
      const dx = xOf(c) - x, dy = yOf(c) - y, far = Math.hypot(dx, dy);
      return { c: c, g: drops[c], dx: dx / far, dy: dy / far, most: 9 * (1 - far / 190) };
    });
    void s.run(0.3, (k) => {
      const e = Math.sin(easeOut(k) * Math.PI);
      for (const h of hit) if (drops[h.c] === h.g) h.g.at(xOf(h.c) + h.dx * h.most * e, yOf(h.c) + h.dy * h.most * e);
    });
  };

  /** Ladybugs that are awake: they sit on the upper edge of the garden and stroll there. */
  const up: Bug[] = [];
  const all = asleep;
  const place = (n: number): number => (all < 2 ? 0 : -300 + (n * 600) / (all - 1));

  /** A ladybug opens its wings and flies up to the counter. */
  const wake = (x: number, y: number, late: number): void => {
    const n = up.length, home = place(n), room = Math.min(40, 260 / all);
    const bug = new Bug(s, x, y, L.fly, 0.9);
    up.push(bug);
    bug.angle = ctx.random.range(-40, 40);
    void s.run(0.01, () => undefined, late).then(async () => {
      sound('wake', ctx.random.range(0.94, 1.12));
      s.fx.burst(FX.awake, x, y);
      const light = s.fx.trail(bug.actor, { effect: FX.gold, rate: 14 });
      await bug.fly(home, EDGE_Y, 1.15, ctx.random.range(60, 130) * (home > x ? 1 : -1), 0.82);
      light.stop();
      asleep--;
      bugText.setText(String(asleep));
      void s.run(0.24, (k) => { bugIcon.scale = 0.8 * (1 + 0.3 * Math.sin(k * Math.PI)); bugIcon.refresh(); });
      if (!leaving) bug.stroll(home - room, home + room);
    });
  };
  /** The garden is awake: they all fly off, one after the other. */
  let leaving = false;
  const flyOff = (): void => {
    leaving = true;
    up.forEach((bug, i) => void s.run(0.01, () => undefined, 0.2 + i * 0.09).then(() => {
      const side = i % 2 ? 1 : -1;
      return bug.fly(side * ctx.random.range(80, 260), ctx.random.range(-60, 240), 1, side * 90, 1.1);
    }).then(() => bug.fly(ctx.random.range(-300, 300), 780, 1.1, 120 * (i % 2 ? 1 : -1), 1.1)).then(() => bug.kill()));
  };

  const shoot = async (): Promise<void> => {
    if (busy || covered || shots <= 0) return;
    const path = fly(field, angle);
    hideAim();
    if (path.cell < 0) { sound('nope'); s.shout(0, -300, s.say('noRoom'), 38, CREAM); return; }
    busy = true;
    mark?.kill();
    shots--;
    used++;
    showShots();
    sound('shoot', ctx.random.range(0.95, 1.06));
    // The flower is pushed back by the shot and swings forward again.
    const kick = (angle * Math.PI) / 180;
    void s.run(0.34, (k) => {
      const e = Math.sin(easeOut(k) * Math.PI);
      flower.scale = 1 - 0.1 * e;
      flower.at(FROM.x - 16 * e * Math.sin(kick), FROM.y - 16 * e * Math.cos(kick));
    });
    const shot = heldView, color = held;
    shot.layer = L.fly;
    s.fx.burst(FX.leaves, FROM.x, FROM.y + 20);
    const light = s.fx.trail(shot.parts[0].a, { effect: FX.trail(color), rate: 90, layer: L.fly - 1 });
    for (let i = 1; i < path.points.length; i++) {
      const a = path.points[i - 1], b = path.points[i];
      const long = Math.hypot(b.x - a.x, b.y - a.y);
      if (long > 1) await s.run(long / 2300, (k) => shot.at(mix(a.x, b.x, k), mix(a.y, b.y, k)));
      if (i < path.points.length - 1) { sound('bounce', 1, 0.5); s.fx.burst(FX.edge, b.x, b.y); }
    }
    const tx = xOf(path.cell), ty = yOf(path.cell);
    const x0 = shot.x, y0 = shot.y;
    const o = land(field, path.cell, color);
    sound('stick', 1, 0.7);
    await s.run(0.06, (k) => shot.at(mix(x0, tx, k), mix(y0, ty, k)));
    light.stop();
    shot.kill();
    const views = put(path.cell, color);
    press(tx, ty, path.cell);
    field = o.field;
    void s.run(0.18, (k) => { views.squash = 1 - 0.18 * Math.sin(k * Math.PI); if (views.parts.length) views.refresh(); });

    if (o.dyed.length) {
      sound('dye');
      for (const d of o.dyed) {
        s.fx.burst(FX.dyed(color), xOf(d.cell), yOf(d.cell));
        const g = put(d.cell, d.color);
        void s.run(0.22, (k) => { if (g.parts.length) { g.scale = Math.max(0.3, easeBack(k)); g.refresh(); } });
      }
      await wait(0.24);
    } else await wait(0.06);

    // Popping runs outward from the shot.
    const order = o.popped.slice().sort((p, q) => Math.hypot(xOf(p) - tx, yOf(p) - ty) - Math.hypot(xOf(q) - tx, yOf(q) - ty));
    const step = Math.min(0.05, 0.5 / Math.max(1, order.length));
    for (let i = 0; i < order.length; i++) {
      const g = drops[order[i]];
      const now = o.dyed.filter((d) => d.cell === order[i])[0]?.color ?? kindOf[order[i]] ?? color;
      sound('pop', 0.85 + Math.min(12, i) * 0.07, 0.8);
      s.fx.burst(FX.pop(now), g.x, g.y);
      g.kill();
      delete drops[order[i]];
      await wait(step);
    }
    o.woken.forEach((c, i) => { drops[c].kill(); delete drops[c]; s.fx.burst(FX.pop('l'), xOf(c), yOf(c)); wake(xOf(c), yOf(c), i * 0.08); });
    if (o.fallen.length) {
      if (o.fallen.length > 3) sound('fall');
      o.fallen.forEach((c) => {
        const g = drops[c];
        delete drops[c];
        const x = g.x, y = g.y;
        // A ladybug wakes on the way down.
        if (fellBugs(c)) { void s.run(0.16, (k) => g.at(x, y - 90 * easeIn(k))).then(() => { g.kill(); wake(x, y - 90, 0); }); return; }
        const vx = ctx.random.range(-90, 90), up = ctx.random.range(60, 220);
        g.layer = L.drop + 1;
        void s.run(0.95, (k) => { const t = k * 0.95; g.at(x + vx * t, y + up * t - 1500 * t * t); g.fade(1 - easeIn(k)); }).then(() => g.kill());
      });
    }
    const points = pointsOf(o) + (o.woken.length + fallenBugs) * PER_BUG;
    if (points) {
      const from = score;
      score += points;
      s.shout(clamp(tx, -260, 260), clamp(ty, -200, 420), '+' + points, clamp(34 + points / 14, 36, 72), points > 250 ? GOLD : CREAM, 0.3);
      void s.run(0.4, (k) => scoreText.setText(String(Math.round(mix(from, score, easeOut(k))))));
    }
    kinds();

    // The next drop moves up into the flower; after the last shot there is none.
    const drop = nextView;
    held = next;
    next = level.queue[used + 1];
    nextView = null;
    if (!bugs(field) || !drop) {
      drop?.kill();
      void (bugs(field) ? lost() : won());
      return;
    }
    await bringUp(drop);
    busy = false;
    if (swapLater) { swapLater = false; swap(); }
  };
  const bringUp = async (drop: Group): Promise<void> => {
    await s.run(0.14, (k) => { drop.scale = mix(0.72, 1, k); drop.at(mix(NEXT.x, FROM.x, k), mix(NEXT.y, FROM.y, k) + 30 * Math.sin(k * Math.PI)); });
    heldView = drop;
    // With one shot left there is nothing to swap with.
    if (shots > 1) {
      const n = nextView = new Group(ctx, look(next), NEXT.x, NEXT.y, L.hud + 2, ['next', next]);
      void s.run(0.14, (k) => { n.scale = Math.max(0.01, 0.72 * k); if (nextView === n && !busy) n.refresh(); }).then(() => { if (nextView === n) { n.scale = 0.72; n.refresh(); } });
      n.scale = 0.01;
      n.refresh();
    }
    tagHeld();
  };

  // What lay where before the last shot, for the colours of sparks and falling ladybugs.
  let kindOf: Record<number, string> = {};
  let fallenBugs = 0;
  const fellBugs = (c: number): boolean => { if (kindOf[c] !== 'l') return false; fallenBugs++; return true; };
  const kinds = (): void => { kindOf = {}; fallenBugs = 0; for (let c = 0; c < field.length; c++) if (field[c] !== '.') kindOf[c] = field[c]; };
  kinds();

  // ── input ──
  let mode: '' | 'slide' | 'point' | 'keys' = '';
  let off = false;
  let wasDown = false;
  let still = 0;
  s.each((dt) => {
    const p = ctx.input.pointer;
    const released = !p.down && wasDown;
    wasDown = p.down;
    note.visible = !busy;
    if (covered) { mode = ''; hideAim(); return; }
    if (p.pressed && !p.down) {
      // A tap within one frame.
      if (Math.hypot(p.x - NEXT.x, p.y - NEXT.y) < 84) { swap(); return; }
    }
    if (p.pressed && p.down) {
      mode = '';
      if (Math.hypot(p.x - NEXT.x, p.y - NEXT.y) < 84) { swap(); return; }
      if (p.y < SLIDE_TOP) mode = 'slide';
      else if (p.y > FROM.y + 70 && p.y < TOP + 60) mode = 'point';
    }
    if (p.down && (mode === 'slide' || mode === 'point')) {
      off = mode === 'slide' ? p.y < CANCEL_Y : p.y < FROM.y + 30;
      if (!off) turnTo(mode === 'slide' ? (p.x / REACH) * LEAN : (Math.atan2(p.x - FROM.x, p.y - FROM.y) * 180) / Math.PI);
    }
    const lean = (ctx.input.down('right') ? 1 : 0) - (ctx.input.down('left') ? 1 : 0);
    if (lean) {
      // A short press moves a little, a long one runs.
      still += dt;
      mode = 'keys';
      off = false;
      turnTo(angle + lean * dt * (still < 0.25 ? 14 : 70));
    } else still = 0;
    if (ctx.input.pressed('swap')) { swap(); return; }
    if (busy) { hideAim(); return; }
    if (ctx.input.pressed('shoot')) { mode = 'keys'; void shoot(); return; }
    note.setText(s.say(off && mode && mode !== 'keys' && p.down ? 'cancel' : 'slide'));
    if (released && (mode === 'slide' || mode === 'point')) {
      mode = '';
      if (off) { hideAim(); return; }
      void shoot();
      return;
    }
    if (mode && !off) showAim(); else hideAim();
  });

  // ── panels ──
  const restart = (n: number): void => void openLevel(ctx, n);
  const pause = (): void => {
    if (covered || (busy && !shots) || !bugs(field)) return;
    covered = true; ctx.platform.mayLeave(true);
    const p = new Panel(s, 640, s.say('paused'));
    p.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; ctx.platform.mayLeave(false); });
    p.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { p.close(); showHelp(s, () => { covered = false; ctx.platform.mayLeave(false); }); });
    p.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => restart(index));
    p.button(0, -170, 420, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const won = async (): Promise<void> => {
    // Every shot left is worth points.
    await wait(1.5);
    flyOff();
    await wait(0.5);
    const stars = starsOf(level, shots);
    for (let i = shots; i > 0; i--) {
      shotText.setText(String(i - 1));
      sound('pop', 1 + (shots - i) * 0.05, 0.6);
      s.fx.burst(FX.spare, 232, NEXT.y);
      score += PER_SHOT;
      scoreText.setText(String(score));
      await wait(0.08);
    }
    covered = true;
    const old = ctx.content.best('levels', index - 1);
    // The ranking adds up the best score of every level.
    const verdict = await ctx.content.result('levels', index - 1, { won: true, score: score, rank: total(ctx) - old + Math.max(old, score) });
    if (verdict.ok) {
      for (let i = 0; i < index; i++) saved.stars[i] = saved.stars[i] || 0;
      saved.stars[index - 1] = Math.max(saved.stars[index - 1], stars);
      ctx.save.set('progress', saved);
    }
    ctx.platform.event('level_end', { level: index, won: true, score: score, stars: stars, left: shots });
    sound('win');
    const last = index === levelCount(ctx);
    // A result the platform did not take opens nothing.
    const goesOn = !last && verdict.reached >= index;
    const p = new Panel(s, 660, last ? s.say('all') : s.say('won'));
    for (let i = 0; i < 3; i++) {
      p.icon('nostar', (i - 1) * 140, 190 + (i === 1 ? 24 : 0), 1.9);
      if (i < stars) void wait(0.3 + i * 0.28).then(() => {
        const g = p.icon('star', (i - 1) * 140, 190 + (i === 1 ? 24 : 0), 0.01);
        sound('star', 1 + i * 0.12);
        s.fx.burst(FX.starLands, g.x, g.y, { layer: L.panel + 2 });
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
      });
    }
    p.sign(0, 78, s.say('score', score), 46);
    if (verdict.ok && score > old && old) p.text(0, 24, s.say('record'), 28, RED);
    p.button(0, -60, 440, 100, s.say(goesOn ? 'nextLevel' : 'toLevels'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (goesOn) restart(index + 1); else ctx.goto('levels'); });
    });
    p.button(-112, -190, 212, 80, s.say('again'), GREEN, 'again', () => restart(index));
    p.button(112, -190, 212, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const lost = async (): Promise<void> => {
    await wait(0.9);
    sound('lose');
    covered = true;
    const offered = !helped && ctx.platform.ads.rewardReady;
    const p = new Panel(s, offered ? 620 : 500, s.say('lost'));
    const top = offered ? 190 : 130;
    p.icon('l', -165, top, 1.1);
    p.text(28, top, s.say('left', bugs(field)), 34);
    // Only a level that was won has a score, so a loss is handed in without one.
    const give = async (): Promise<void> => {
      ctx.platform.event('level_end', { level: index, won: false, score: score, left: 0 });
      await ctx.content.result('levels', index - 1, { won: false });
    };
    if (offered) {
      p.button(0, 80, 520, 92, s.say('more', EXTRA), GOLD, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          p.close();
          covered = false;
          shots += EXTRA;
          showShots();
          void bringUp(new Group(ctx, look(held), NEXT.x, NEXT.y, L.hud + 2)).then(() => { busy = false; });
        });
      });
    }
    p.button(0, offered ? -50 : 0, 420, 92, s.say('again'), RED, 'again', () => { void give().then(() => ctx.platform.ads.break()).then(() => restart(index)); });
    p.button(0, offered ? -170 : -120, 420, 80, s.say('toLevels'), GREEN, 'levels', () => { void give().then(() => ctx.goto('levels')); });
  };

  // The dew settles, then a word about what is new here.
  turnTo(0);
  for (const cell of Object.keys(drops)) {
    const g = drops[+cell];
    g.scale = 0.01;
    g.refresh();
    void s.run(0.28, (k) => { if (g.parts.length) { g.scale = Math.max(0.01, easeBack(k)); g.refresh(); } }, Math.floor(+cell / 9) * 0.05);
  }
  const begin = (): void => { busy = false; };
  const hint = HINTS[index];
  if (index === 1 && !saved.seen) {
    covered = true;
    showHelp(s, () => { covered = false; saved.seen = true; ctx.save.set('progress', saved); begin(); });
  } else if (hint && !(saved.stars[index - 1] > 0)) {
    covered = true;
    const p = new Panel(s, 500, s.say(hint[0]));
    if (index === 2) p.mixes(120);
    else if (index === 11) { p.icon('b', -90, 120, 1.1); p.text(-28, 120, '+', 34); p.icon('w', 34, 120, 1.1); p.text(92, 120, '=', 34); p.icon('b', 150, 120, 1.1); }
    else p.icon('s', 0, 120, 1.5);
    p.text(0, 6, s.say(hint[1]), 31);
    p.button(0, -150, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); covered = false; begin(); });
  } else void wait(0.45).then(begin);
}
