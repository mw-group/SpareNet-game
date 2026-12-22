// Toybox Golf, one hole: pulling the ball back, watching it roll, and what comes after.

import type { Ctx } from '../../../engine/api/core';
import { HOLES } from './holes';
import { BLUE, clamp, CREAM, easeBack, easeIn, GOLD, GREEN, Group, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { brick, COATS, door, drum, honey, look, pit, puddle, tape, towel, train, type Part } from './look';
import { Panel, progress, room, showHelp, startMusic, total } from './pieces';
import { after, BOX, pointsOf, POWERS, shoot, SPARE, starsOf, startOf, step, STEP, trainAt, TURNS, type Box, type Coat, type Roll } from './rules';

const HUD_Y = 622;
/** A pull this long is the hardest shot. */
const PULL = 270;
const SHORT = 20;
/** How far ahead the aiming line shows. */
const AHEAD = 250;
const EXTRA = 3;

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const index = (data as { hole: number }).hole;
  const hole = HOLES[index - 1];
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => ctx.audio.play(name, { volume: volume, rate: rate });
  let state = startOf(hole);
  let strokes = 0;
  let limit = hole.par + SPARE;
  let roll: Roll | null = null;
  let busy = false;
  let covered = false;
  let helped = false;

  // ── the box ──
  room(s);
  const midY = (BOX.b + BOX.t) / 2, high = BOX.t - BOX.b;
  s.box(6, midY - 14, 708, high + 68, '#33384d2e', L.back + 2, 18);
  s.box(0, midY - 6, 708, high + 64, '#c98f1c', L.back + 3, 16);
  s.box(0, midY, 708, high + 60, '#ffc93f', L.back + 3, 16);
  s.box(0, midY, 640, high, '#f7ecd2', L.floor);
  for (let i = 0; i < 9; i++) for (let k = 0; k < 13; k++) s.dot(-288 + i * 72, BOX.b + 34 + k * 71, 9, '#efe0be', L.floor);
  for (let i = 0; i < 9; i++) for (const y of [BOX.t + 15, BOX.b - 15]) s.dot(-304 + i * 76, y, 9, '#ffdd80', L.floor);

  const lay = (list: Box[] | undefined, art: (w: number, h: number, i: number) => Part[], layer: number): Group[] => (list ?? []).map((b, i) => {
    const g = new Group(ctx, art(b[2], b[3], i), b[0], b[1], layer);
    g.angle = b[4] ?? 0;
    g.refresh();
    return g;
  });
  lay(hole.pits, pit, L.zone);
  lay(hole.belts, (w, h) => [['r', 0, 0, w, h, '#8b93a8', 8], ['r', 0, 0, w, h - 16, '#b9c0d0', 4]], L.zone);
  lay(hole.water, puddle, L.zone + 1);
  lay(hole.honey, honey, L.zone + 1);
  lay(hole.tape, tape, L.zone + 1);
  lay(hole.towel, towel, L.zone + 1);
  // Arrows run along the belts.
  for (const b of hole.belts ?? []) {
    const a = ((b[4] ?? 0) * Math.PI) / 180, n = Math.max(2, Math.round(b[2] / 80)), rows = Math.max(1, Math.round(b[3] / 130));
    for (let i = 0; i < n; i++) for (let k = 0; k < rows; k++) {
      const arrow = new Group(ctx, [['r', 0, 9, 32, 9, '#ffffff', 3, -40], ['r', 0, -9, 32, 9, '#ffffff', 3, 40]], 0, 0, L.zone + 1);
      arrow.angle = b[4] ?? 0;
      const side = ((k + 0.5) / rows - 0.5) * b[3];
      s.each(() => {
        const at = ((i / n + ctx.time.now * (90 / b[2])) % 1 - 0.5) * (b[2] - 40);
        arrow.at(b[0] + Math.cos(a) * at - Math.sin(a) * side, b[1] + Math.sin(a) * at + Math.cos(a) * side);
        arrow.fade(0.85 * Math.min(1, (1 - Math.abs(at) / (b[2] / 2 - 20)) * 4));
      });
    }
  }
  new Group(ctx, look('cup'), hole.cup[0], hole.cup[1], L.low, ['cup']);
  const flag = new Group(ctx, look('flag'), hole.cup[0], hole.cup[1], L.wall + 3);
  s.each(() => { flag.angle = 3 * Math.sin(ctx.time.now * 2); flag.refresh(); });
  (hole.pipes ?? []).forEach(([x, y, ox, oy, angle]) => {
    new Group(ctx, look('pipe'), x, y, L.low);
    const a = (angle * Math.PI) / 180;
    new Group(ctx, look('mouth'), ox, oy, L.low);
    const arrow = new Group(ctx, [['r', 0, 8, 28, 8, '#187a48', 3, -40], ['r', 0, -8, 28, 8, '#187a48', 3, 40]], 0, 0, L.low);
    arrow.angle = angle;
    s.each(() => { const k = 46 + 6 * Math.sin(ctx.time.now * 5); arrow.at(ox + Math.cos(a) * k, oy + Math.sin(a) * k); });
  });
  const buttons = (hole.buttons ?? []).map(([x, y]) => new Group(ctx, look('button'), x, y, L.low));
  lay(hole.walls, (w, h, i) => brick(w, h, i + index), L.wall);
  const doors = lay(hole.doors, door, L.wall);
  (hole.drums ?? []).forEach(([x, y, r]) => new Group(ctx, drum(r), x, y, L.wall));
  (hole.magnets ?? []).forEach(([x, y]) => {
    // Rings show how far the pull reaches; they wake up with a magnetic ball.
    for (let i = 0; i < 3; i++) {
      const ring = s.dot(x, y, 270, '#e8433f', L.zone);
      s.each(() => {
        const k = 1 - ((ctx.time.now * 0.5 + i / 3) % 1);
        ring.scaleX = ring.scaleY = Math.max(0.01, k);
        ring.alpha = (roll?.coat ?? state.coat) === 'magnet' ? 0.1 * (1 - k * 0.6) : 0.03;
      });
    }
    new Group(ctx, look('magnet'), x, y, L.wall);
  });
  for (const t of hole.trains ?? []) {
    // The rails, then the train.
    const cx = t.box[0] + t.dx / 2, cy = t.box[1] + t.dy / 2;
    for (const e of [-12, 12]) s.box(cx, cy + e, Math.abs(t.dx) + t.box[2] - 20, 5, '#a8b0c2', L.low, 2);
    const g = new Group(ctx, train(t.box[2], t.box[3]), t.box[0], t.box[1], L.wall);
    s.each(() => { const b = trainAt(t, roll?.clock ?? state.clock); g.at(b[0], b[1]); });
  }

  // ── head-up display ──
  s.box(0, HUD_Y + 8, W + 40, 132, BLUE, L.hud - 2);
  s.box(0, HUD_Y - 58, W + 40, 6, '#1f5fa8', L.hud - 2);
  s.text(-262, HUD_Y + 6, s.say('hole', index), 32, CREAM, L.hud);
  s.text(-88, HUD_Y + 6, s.say('par', hole.par), 30, '#cfe6ff', L.hud);
  const strokeText = s.text(96, HUD_Y + 6, '', 34, '#ffffff', L.hud);
  const showStrokes = (): void => strokeText.setText(s.say('strokes', `${strokes} / ${limit}`));
  showStrokes();
  s.button(296, HUD_Y + 6, 92, 64, '', '#1f5fa8', L.hud, 'pause', () => pause());
  for (const x of [287, 305]) s.box(x, HUD_Y + 6, 8, 28, CREAM, L.hud + 1, 3);
  // What the ball carries, in words.
  const chip = s.box(0, -508, 440, 58, CREAM, L.hud, 29);
  const chipDot = (Object.keys(COATS) as Coat[]).map((c) => ({ coat: c, art: new Group(ctx, look('ball-' + c), -188, -508, L.hud + 1) }));
  const chipText = s.text(20, -508, '', 27, INK, L.hud + 1);
  s.text(0, -574, s.say('tip' + index), 27, '#48607f', L.hud);

  // ── the ball ──
  const balls = (Object.keys(COATS) as Coat[]).map((c) => ({ coat: c, art: new Group(ctx, look('ball-' + c), 0, 0, L.ball) }));
  const shadow = s.dot(0, 0, 15, '#33384d', L.ball - 1);
  shadow.alpha = 0.18;
  const mark = ctx.world.spawn({ x: state.x, y: state.y, tags: ['ball'] });
  let shown: Coat | '' = '';
  let size = 1;
  const showBall = (x: number, y: number, coat: Coat): void => {
    for (const b of balls) {
      if (b.coat !== coat) { if (shown !== coat) b.art.at(5000, 0); continue; }
      b.art.scale = size;
      b.art.angle = coat === 'magnet' && roll ? b.art.angle + 6 : coat === 'magnet' ? b.art.angle : 0;
      b.art.at(x, y);
    }
    shadow.x = size > 0.9 ? x + 4 : 5000; shadow.y = y - 6;
    mark.x = x; mark.y = y;
    if (shown !== coat) {
      shown = coat;
      for (const c of chipDot) c.art.at(c.coat === coat ? -188 : 5000, -508);
      chipText.setText(s.say(coat));
      void s.run(0.2, (k) => { chip.scaleX = chip.scaleY = 1 + 0.07 * Math.sin(k * Math.PI); });
    }
  };
  showBall(state.x, state.y, state.coat);

  // ── aiming ──
  let turn = TURNS / 4;
  let power = 0;
  let from: { x: number; y: number } | null = null;
  let keys = false;
  const dots = Array.from({ length: 12 }, (_, i) => s.dot(5000, 0, 6.5 - i * 0.25, INK, L.effect));
  const band = s.box(5000, 0, 100, 12, RED, L.hud + 3, 6);
  const knob = s.dot(5000, 0, 13, RED, L.hud + 3);
  const ready = ctx.world.spawn({ x: 0, y: -100, tags: ['ready'] });
  const hideAim = (): void => { for (const d of dots) d.x = 5000; band.x = knob.x = 5000; };
  const showAim = (): void => {
    const a = (turn / TURNS) * Math.PI * 2, k = power / POWERS;
    const long = 24 + k * 120;
    band.x = state.x - Math.cos(a) * (long / 2 + 20); band.y = state.y - Math.sin(a) * (long / 2 + 20);
    band.scaleX = long / 100; band.scaleY = 1.2 - k * 0.5;
    band.angle = (a * 180) / Math.PI;
    knob.x = state.x - Math.cos(a) * (long + 20); knob.y = state.y - Math.sin(a) * (long + 20);
    // The first part of the real way: the same steps the ball will take.
    const r = shoot(state, turn, power);
    let gone = 0, n = 0;
    while (!r.end && gone < AHEAD && n < dots.length) {
      const x = r.x, y = r.y;
      step(hole, r);
      gone += Math.min(20, Math.hypot(r.x - x, r.y - y));
      if (gone >= (n + 1) * (AHEAD / dots.length)) { dots[n].x = r.x; dots[n].y = r.y; dots[n].alpha = 0.85 - n * 0.05; n++; }
    }
    for (; n < dots.length; n++) dots[n].x = 5000;
  };

  const fire = (): void => {
    hideAim();
    keys = false;
    busy = true;
    ready.y = 5000;
    strokes++;
    showStrokes();
    sound('hit', clamp(0.35 + (power / POWERS) * 0.65, 0.35, 1));
    s.spark(state.x, state.y, '#ffffff', 5, 200, 0);
    roll = shoot(state, turn, power);
  };

  // ── rolling ──
  let debt = 0, trail = 0;
  const news = (r: Roll): void => {
    const v = Math.hypot(r.vx, r.vy);
    switch (r.news) {
      case 'wall': sound('wall', clamp(v / 420, 0.15, 1)); if (v > 160) s.spark(r.x, r.y, '#ffffff', 3, 160, 0); break;
      case 'drum': sound('drum'); s.spark(r.x, r.y, '#f2689f', 7, 320, 0); break;
      case 'stick': sound('stick'); s.spark(r.x, r.y, COATS.honey, 7, 150, 200); break;
      case 'cling': sound('cling'); s.spark(r.x, r.y, GOLD, 8, 240, 0); break;
      case 'wet': case 'honey': case 'magnet': case 'dry': sound(r.news); s.spark(r.x, r.y, COATS[r.news], 12, 280, 300); break;
      case 'pipe': sound('pipe'); s.spark(r.x, r.y, '#3cc47f', 10, 300, 0); break;
      case 'door': sound('door'); break;
    }
    if (r.news === 'door') (hole.buttons ?? []).forEach(([x, y, n], i) => {
      if (!(r.open & (1 << n)) || !doors[n] || doors[n].scale < 1) return;
      buttons[i].kill();
      buttons[i] = new Group(ctx, look('pressed'), x, y, L.low);
      const d = doors[n];
      s.spark(d.x, d.y, '#c9b9f5', 14, 360, 400);
      void s.run(0.25, (k) => { d.scale = Math.max(0.01, 1 - k); d.refresh(); }).then(() => d.at(5000, 0));
    });
  };
  s.each((dt) => {
    if (!roll || covered) return;
    debt = Math.min(debt + dt, 0.1);
    while (debt >= STEP && !roll.end) { debt -= STEP; step(hole, roll); if (roll.news) news(roll); }
    showBall(roll.x, roll.y, roll.coat);
    // A wet ball drips and a sticky one leaves spots.
    trail += Math.hypot(roll.vx, roll.vy) * dt;
    if (trail > 46 && (roll.coat === 'wet' || roll.coat === 'honey')) {
      trail = 0;
      const d = s.dot(roll.x + ctx.random.range(-6, 6), roll.y + ctx.random.range(-6, 6), ctx.random.range(3, 6), COATS[roll.coat], L.low - 1);
      void s.run(1.6, (k) => { d.alpha = 0.6 * (1 - k); }).then(() => d.kill());
    }
    if (roll.end) { const r = roll; roll = null; debt = 0; void settle(r); }
  });
  const settle = async (r: Roll): Promise<void> => {
    const x = r.x, y = r.y;
    if (r.end === 'cup') {
      sound('cup');
      await s.run(0.22, (k) => { size = 1 - 0.6 * k; showBall(mix(x, hole.cup[0], k), mix(y, hole.cup[1], k), r.coat); });
      size = 0.01;
      showBall(hole.cup[0], hole.cup[1], r.coat);
      void won();
      return;
    }
    state = after(state, r);
    if (r.end === 'pit') {
      sound('pit');
      await s.run(0.3, (k) => { size = Math.max(0.01, 1 - k); showBall(x, y - 16 * easeIn(k), r.coat); });
      s.shout(clamp(x, -200, 200), y, s.say('splash'), 34, '#ffffff', 0.4);
      await s.run(0.25, (k) => { size = Math.max(0.01, easeBack(k)); showBall(state.x, state.y, state.coat); }, 0.3);
      size = 1;
    }
    showBall(state.x, state.y, state.coat);
    if (strokes >= limit) { void lost(); return; }
    busy = false;
    ready.y = -100;
  };

  // ── input ──
  let wasDown = false, held = 0;
  s.each((dt) => {
    const p = ctx.input.pointer;
    const released = !p.down && wasDown;
    wasDown = p.down;
    if (busy || covered) { from = null; hideAim(); return; }
    if (p.pressed && p.down && p.y < HUD_Y - 70) { from = { x: p.x, y: p.y }; keys = false; }
    if (from) {
      const dx = from.x - p.x, dy = from.y - p.y, d = Math.hypot(dx, dy);
      // The place where the finger lifts counts too: it can be newer than the last frame.
      if (p.down || released) {
        power = d < SHORT ? 0 : clamp(Math.round((d / PULL) * POWERS), 2, POWERS);
        if (power) turn = (Math.round((Math.atan2(dy, dx) / (Math.PI * 2)) * TURNS) + TURNS) % TURNS;
      }
      if (power) showAim(); else hideAim();
      if (released) { from = null; if (power) fire(); }
      return;
    }
    const lean = (ctx.input.down('left') ? 1 : 0) - (ctx.input.down('right') ? 1 : 0);
    const push = (ctx.input.down('more') ? 1 : 0) - (ctx.input.down('less') ? 1 : 0);
    if (lean || push) {
      if (!keys) { keys = true; power = power || POWERS / 2; }
      // One small move at once, then steadily while the key is held.
      const first = held === 0;
      held += dt;
      if (first || held > 0.25) {
        turn = (turn + lean * (first ? 1 : Math.max(1, Math.round(dt * 150))) + TURNS) % TURNS;
        power = clamp(power + push, 2, POWERS);
      }
    } else held = 0;
    if (keys && ctx.input.pressed('shoot')) { fire(); return; }
    if (keys) showAim();
  });

  // ── panels ──
  const go = (n: number): void => { ctx.platform.event('level_start', { level: n }); ctx.goto('play', { hole: n }); };
  const pause = (): void => {
    if (covered || size < 0.9) return;
    covered = true;
    const p = new Panel(s, 640, s.say('paused'), BLUE);
    p.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; });
    p.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { p.close(); showHelp(s, () => { covered = false; }); });
    p.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => go(index));
    p.button(0, -170, 420, 80, s.say('toHoles'), GREEN, 'holes', () => ctx.goto('holes'));
  };

  const won = async (): Promise<void> => {
    const stars = starsOf(hole, strokes), points = pointsOf(hole, strokes);
    for (let i = 0; i < 4; i++) s.spark(hole.cup[0], hole.cup[1], [GOLD, RED, BLUE, GREEN][i], 10, 520, 500);
    const old = saved.best[index - 1] || 0;
    saved.best[index - 1] = Math.max(old, points);
    saved.stars[index - 1] = Math.max(saved.stars[index - 1] || 0, stars);
    saved.open = Math.max(saved.open, Math.min(HOLES.length, index + 1));
    for (let i = 0; i < saved.open; i++) { saved.best[i] = saved.best[i] || 0; saved.stars[i] = saved.stars[i] || 0; }
    ctx.save.set('progress', saved);
    ctx.platform.rank.submit(total(saved));
    ctx.platform.event('level_end', { level: index, won: true, score: points, stars: stars, strokes: strokes });
    covered = true;
    await s.run(0.7, () => undefined);
    sound('win');
    const last = index === HOLES.length;
    const word = strokes === 1 ? 'ace' : strokes < hole.par ? 'under' : strokes === hole.par ? 'even' : 'over';
    const p = new Panel(s, 680, s.say(word), strokes <= hole.par ? RED : PLUM);
    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 140, y = 200 + (i === 1 ? 24 : 0);
      p.art(look('nostar'), x, y, 1.9);
      if (i < stars) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = p.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.spark(x, y, GOLD, 10, 420, 500);
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
      });
    }
    p.text(0, 96, `${s.say('strokes', strokes)}  /  ${s.say('par', hole.par)}`, 34, '#6c7a92');
    p.text(0, 42, last ? s.say('all') : s.say('score', points) + (points > old && old ? '   ' + s.say('record') : ''), last ? 36 : 40);
    p.button(0, -64, 440, 100, last ? s.say('toHoles') : s.say('next'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (last) ctx.goto('holes'); else go(index + 1); });
    });
    p.button(-112, -196, 212, 80, s.say('again'), GREEN, 'again', () => go(index));
    p.button(112, -196, 212, 80, s.say(last ? 'toTitle' : 'toHoles'), GREEN, 'holes', () => ctx.goto(last ? 'title' : 'holes'));
  };

  const lost = async (): Promise<void> => {
    covered = true;
    await s.run(0.4, () => undefined);
    sound('lose');
    const offered = !helped && ctx.platform.ads.rewardReady;
    const p = new Panel(s, offered ? 560 : 420, s.say('lost'), PLUM);
    const give = (): void => ctx.platform.event('level_end', { level: index, won: false, score: 0, strokes: strokes });
    if (offered) {
      p.button(0, 130, 540, 96, s.say('more', EXTRA), GOLD, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          limit += EXTRA;
          showStrokes();
          p.close();
          covered = false;
          busy = false;
          ready.y = -100;
        });
      });
    }
    p.button(0, offered ? 0 : 70, 420, 92, s.say('again'), RED, 'again', () => { give(); void ctx.platform.ads.break().then(() => go(index)); });
    p.button(0, offered ? -120 : -60, 420, 80, s.say('toHoles'), GREEN, 'holes', () => { give(); ctx.goto('holes'); });
  };

  if (index === 1 && !saved.seen) {
    covered = true;
    showHelp(s, () => { covered = false; saved.seen = true; ctx.save.set('progress', saved); });
  }
}
