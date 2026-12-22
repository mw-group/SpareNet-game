// Dew & Dye, the garden itself: aiming, the flight of a shot, and showing what the rules answer.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, clamp, CREAM, easeBack, easeIn, easeOut, GOLD, GREEN, Group, L, mix, MOSS, RED, Stage, W } from './kit';
import { LEVELS } from './levels';
import { DEW, look } from './look';
import { branch, garden, Panel, progress, showHelp, startMusic, total } from './pieces';
import { bugs, EXTRA, fieldOf, fly, FROM, land, LEAN, near, dye, PER_BUG, PER_SHOT, pointsOf, starsOf, TOP, xOf, yOf, type Flight } from './rules';

const HUD_Y = 622;
/** Below this line the finger slides a knob; above it the finger points at the goal. */
const SLIDE_TOP = -490;
const SLIDE_Y = -574;
const REACH = 300;
const CANCEL_Y = -648;
const NEXT = { x: -232, y: -408 };

const HINTS: Record<number, [string, string]> = { 2: ['hintDye', 'hintDyeText'], 11: ['hintClear', 'hintClearText'], 16: ['hintStone', 'hintStoneText'] };

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const index = (data as { level: number }).level;
  const level = LEVELS[index - 1];
  const saved = progress(ctx);
  const sound = (name: string, rate = 1, volume = 1): void => ctx.audio.play(name, { volume: volume, rate: rate });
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
  s.box(0, HUD_Y + 8, W + 40, 132, MOSS, L.hud - 2);
  s.box(0, HUD_Y - 58, W + 40, 6, '#4d7a60', L.hud - 2);
  s.text(-262, HUD_Y + 6, s.say('level', index), 30, CREAM, L.hud);
  const bugIcon = new Group(ctx, look('awake'), -70, HUD_Y + 4, L.hud);
  const bugText = s.text(-14, HUD_Y + 4, String(asleep), 42, '#ffffff', L.hud);
  const scoreText = s.text(140, HUD_Y + 6, '0', 34, CREAM, L.hud);
  s.button(296, HUD_Y + 6, 92, 64, '', '#3f6b54', L.hud, 'pause', () => pause());
  for (const x of [287, 305]) s.box(x, HUD_Y + 6, 8, 28, CREAM, L.hud + 1, 3);

  // ── the drops ──
  const drops: Record<number, Group> = {};
  const put = (cell: number, kind: string): Group => {
    drops[cell]?.kill();
    return (drops[cell] = new Group(ctx, look(kind), xOf(cell), yOf(cell), L.drop, ['drop', 'c' + cell, kind]));
  };
  for (let cell = 0; cell < field.length; cell++) if (field[cell] !== '.') put(cell, field[cell]);
  // Sleepers breathe.
  s.each(() => {
    for (let cell = 0; cell < field.length; cell++) if (field[cell] === 'l' && drops[cell]) { drops[cell].scale = 1 + 0.035 * Math.sin(ctx.time.now * 2.4 + cell); drops[cell].refresh(); }
  });

  // ── the flower that shoots, the next drop, the shots left ──
  const leaf = new Group(ctx, look('leaf'), NEXT.x, NEXT.y - 6, L.hud);
  leaf.scale = 1.15;
  leaf.refresh();
  s.box(FROM.x, FROM.y - 60, 16, 110, '#5fa857', L.vine);
  const flower = new Group(ctx, look('flower'), FROM.x, FROM.y, L.hud, ['flower']);
  let heldView = new Group(ctx, look(held), FROM.x, FROM.y, L.hud + 2, ['held', held]);
  let nextView: Group | null = new Group(ctx, look(next), NEXT.x, NEXT.y, L.hud + 2, ['next', next]);
  nextView.scale = 0.72;
  nextView.refresh();
  s.text(NEXT.x, NEXT.y - 62, s.say('next'), 24, '#3d6b4d', L.hud);
  const shotText = s.text(232, NEXT.y, String(shots), 62, '#3d6b4d', L.hud);
  s.text(232, NEXT.y - 62, s.say('shots'), 24, '#3d6b4d', L.hud);
  ctx.world.spawn({ x: NEXT.x, y: NEXT.y, tags: ['button', 'swap'] });

  // ── the thumb's track ──
  s.box(0, SLIDE_Y, REACH * 2 + 66, 60, '#6da862', L.hud, 30);
  s.box(0, SLIDE_Y, REACH * 2 + 54, 48, '#cbe8b9', L.hud, 24);
  for (let i = -6; i <= 6; i++) s.box((i * REACH) / 6, SLIDE_Y, 3, i % 3 ? 12 : 24, '#8fc27f', L.hud, 1);
  const knob = [s.dot(0, SLIDE_Y - 3, 34, '#3d6b4d', L.hud + 1), s.dot(0, SLIDE_Y, 31, CREAM, L.hud + 1), s.dot(0, SLIDE_Y, 12, RED, L.hud + 1)];
  const note = s.text(0, -646, s.say('slide'), 23, '#33603f', L.hud);

  const showShots = (): void => { shotText.setText(String(shots)); };
  const turnTo = (a: number): void => {
    angle = clamp(a, -LEAN, LEAN);
    flower.angle = -angle;
    flower.refresh();
    for (const k of knob) k.x = (angle / LEAN) * REACH;
  };

  // ── the dotted line, and what the shot would do ──
  const dots = Array.from({ length: 48 }, () => s.dot(5000, 0, 6, '#3f7f5c', L.effect));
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
    let skip = 62 + ((ctx.time.now * 60) % gap), n = 0;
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

  const swap = (): void => {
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

  /** A ladybug opens its wings and flies up to the counter. */
  const wake = (x: number, y: number, late: number): void => {
    const g = new Group(ctx, look('awake'), x, y, L.fly);
    g.scale = 0.01;
    g.refresh();
    const bend = ctx.random.range(-170, 170);
    void s.run(0.22, (k) => { g.scale = Math.max(0.01, 1.25 * easeBack(k)); g.at(x, y); }, late)
      .then(() => { sound('wake', ctx.random.range(0.94, 1.12)); s.spark(x, y, GOLD, 7, 300, 200); })
      .then(() => s.run(0.75, (k) => {
        const e = easeIn(k);
        g.angle = 14 * Math.sin(k * 26);
        g.scale = mix(1.25, 0.8, k);
        g.at(mix(x, -70, e) + bend * Math.sin(k * Math.PI), mix(y, HUD_Y, e));
      }))
      .then(() => {
        g.kill();
        asleep--;
        bugText.setText(String(asleep));
        void s.run(0.2, (k) => { bugIcon.scale = 1 + 0.35 * Math.sin(k * Math.PI); bugIcon.refresh(); });
      });
  };

  const shoot = async (): Promise<void> => {
    if (busy || covered || shots <= 0) return;
    const path = fly(field, angle);
    hideAim();
    if (path.cell < 0) { sound('nope'); s.shout(0, -300, s.say('noRoom'), 38, '#ffffff'); return; }
    busy = true;
    mark?.kill();
    shots--;
    used++;
    showShots();
    sound('shoot', ctx.random.range(0.95, 1.06));
    void s.run(0.16, (k) => { flower.scale = 1 - 0.14 * Math.sin(k * Math.PI); flower.refresh(); });
    const shot = heldView, color = held;
    shot.layer = L.fly;
    for (let i = 1; i < path.points.length; i++) {
      const a = path.points[i - 1], b = path.points[i];
      const long = Math.hypot(b.x - a.x, b.y - a.y);
      if (long > 1) await s.run(long / 2300, (k) => shot.at(mix(a.x, b.x, k), mix(a.y, b.y, k)));
      if (i < path.points.length - 1) sound('bounce', 1, 0.5);
    }
    const tx = xOf(path.cell), ty = yOf(path.cell);
    const x0 = shot.x, y0 = shot.y;
    const o = land(field, path.cell, color);
    sound('stick', 1, 0.7);
    await s.run(0.06, (k) => shot.at(mix(x0, tx, k), mix(y0, ty, k)));
    shot.kill();
    const views = put(path.cell, color);
    field = o.field;
    void s.run(0.18, (k) => { views.squash = 1 - 0.18 * Math.sin(k * Math.PI); if (views.parts.length) views.refresh(); });

    if (o.dyed.length) {
      sound('dye');
      for (const d of o.dyed) {
        s.spark(xOf(d.cell), yOf(d.cell), DEW[color][0], 6, 260, 500);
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
      s.spark(g.x, g.y, DEW[now][0], 7, 420, 800);
      g.kill();
      delete drops[order[i]];
      await wait(step);
    }
    o.woken.forEach((c, i) => { drops[c].kill(); delete drops[c]; s.spark(xOf(c), yOf(c), '#ffffff', 8, 320, 500); wake(xOf(c), yOf(c), i * 0.08); });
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
      if (o.fallen.length > 5) ctx.camera.shake(6, 0.2);
    }
    const points = pointsOf(o) + (o.woken.length + fallenBugs) * PER_BUG;
    if (points) {
      const from = score;
      score += points;
      s.shout(clamp(tx, -260, 260), clamp(ty, -200, 420), '+' + points, clamp(34 + points / 14, 36, 72), points > 250 ? GOLD : '#ffffff', 0.3);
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
      if (!busy && Math.hypot(p.x - NEXT.x, p.y - NEXT.y) < 84) { swap(); return; }
    }
    if (p.pressed && p.down) {
      mode = '';
      if (Math.hypot(p.x - NEXT.x, p.y - NEXT.y) < 84) { if (!busy) swap(); return; }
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
    if (busy) { hideAim(); return; }
    if (ctx.input.pressed('swap')) { swap(); return; }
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
  const restart = (n: number): void => { ctx.platform.event('level_start', { level: n }); ctx.goto('play', { level: n }); };
  const pause = (): void => {
    if (covered || (busy && !shots) || !bugs(field)) return;
    covered = true;
    const p = new Panel(s, 640, s.say('paused'), BLUE);
    p.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; });
    p.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { p.close(); showHelp(s, () => { covered = false; }); });
    p.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => restart(index));
    p.button(0, -170, 420, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const won = async (): Promise<void> => {
    // Every shot left is worth points.
    await wait(0.9);
    const stars = starsOf(level, shots);
    for (let i = shots; i > 0; i--) {
      shotText.setText(String(i - 1));
      sound('pop', 1 + (shots - i) * 0.05, 0.6);
      s.spark(232, NEXT.y, [GOLD, '#f0605f', '#4f97ea'][i % 3], 8, 520, 500);
      score += PER_SHOT;
      scoreText.setText(String(score));
      await wait(0.08);
    }
    const old = saved.best[index - 1] || 0;
    saved.best[index - 1] = Math.max(old, score);
    saved.stars[index - 1] = Math.max(saved.stars[index - 1] || 0, stars);
    saved.open = Math.max(saved.open, Math.min(LEVELS.length, index + 1));
    for (let i = 0; i < saved.open; i++) { saved.best[i] = saved.best[i] || 0; saved.stars[i] = saved.stars[i] || 0; }
    ctx.save.set('progress', saved);
    ctx.platform.rank.submit(total(saved));
    ctx.platform.event('level_end', { level: index, won: true, score: score, stars: stars, left: shots });
    sound('win');
    covered = true;
    const last = index === LEVELS.length;
    const p = new Panel(s, 660, last ? s.say('all') : s.say('won'), RED);
    for (let i = 0; i < 3; i++) {
      p.icon('nostar', (i - 1) * 140, 190 + (i === 1 ? 24 : 0), 1.9);
      if (i < stars) void wait(0.3 + i * 0.28).then(() => {
        const g = p.icon('star', (i - 1) * 140, 190 + (i === 1 ? 24 : 0), 0.01);
        sound('star', 1 + i * 0.12);
        s.spark(g.x, g.y, GOLD, 10, 420, 500);
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
      });
    }
    p.text(0, 78, s.say('score', score), 50);
    if (score > old && old) p.text(0, 24, s.say('record'), 28, RED);
    p.button(0, -60, 440, 100, last ? s.say('toLevels') : s.say('nextLevel'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (last) ctx.goto('levels'); else restart(index + 1); });
    });
    p.button(-112, -190, 212, 80, s.say('again'), GREEN, 'again', () => restart(index));
    p.button(112, -190, 212, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const lost = async (): Promise<void> => {
    await wait(0.9);
    sound('lose');
    covered = true;
    const offered = !helped && ctx.platform.ads.rewardReady;
    const p = new Panel(s, offered ? 620 : 500, s.say('lost'), MOSS);
    const top = offered ? 190 : 130;
    p.icon('l', -165, top, 1.1);
    p.text(28, top, s.say('left', bugs(field)), 34);
    const give = (): void => ctx.platform.event('level_end', { level: index, won: false, score: score, left: 0 });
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
    p.button(0, offered ? -50 : 0, 420, 92, s.say('again'), RED, 'again', () => { give(); void ctx.platform.ads.break().then(() => restart(index)); });
    p.button(0, offered ? -170 : -120, 420, 80, s.say('toLevels'), GREEN, 'levels', () => { give(); ctx.goto('levels'); });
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
    const p = new Panel(s, 500, s.say(hint[0]), BLUE);
    if (index === 2) p.mixes(120);
    else if (index === 11) { p.icon('b', -90, 120, 1.1); p.text(-28, 120, '+', 34); p.icon('w', 34, 120, 1.1); p.text(92, 120, '=', 34); p.icon('b', 150, 120, 1.1); }
    else p.icon('s', 0, 120, 1.5);
    p.text(0, 6, s.say(hint[1]), 31);
    p.button(0, -150, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); covered = false; begin(); });
  } else void wait(0.45).then(begin);
}
