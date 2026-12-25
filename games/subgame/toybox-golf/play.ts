// Toybox Golf, one hole: pulling the ball back, watching it roll, and what comes after.

import type { Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { BLUE, clamp, CREAM, easeBack, easeIn, GOLD, GREEN, GREY, Group, INK, L, mix, PLUM, RED, Stage } from './kit';
import { belt, brick, COATS, door, drum, honey, look, pit, puddle, tape, towel, train, type Part } from './look';
import { Ghosts, listen, mateName, Sheet, tags } from './friends';
import { party as current, tidy } from './party';
import { holeCount, openHole, Panel, progress, room, showHelp, startMusic } from './pieces';
import { after, BOX, pointsOf, POWERS, shoot, SPARE, starsOf, startOf, step, STEP, trainAt, TURNS, type Box, type Coat, type Hole, type Roll } from './rules';
import { hear } from './sounds';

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
  // With friends the round says which hole it is; without, the one that was chosen.
  const party = (data as { friends?: boolean }).friends ? current() : null, online = !!party?.room, built = party?.k ?? 0;
  const index = party?.hole ?? (data as { hole: number }).hole;
  const hole = party ? party.board : (data as { board: Hole }).board;
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => hear(ctx, name, { volume: volume, rate: rate });
  let state = party ? party.man.state : startOf(hole);
  let strokes = party ? party.man.strokes : 0;
  let limit = hole.par + SPARE;
  let roll: Roll | null = null;
  let busy = false;
  let covered = false;
  let helped = false;

  // ── the box ──
  room(s);
  const midY = (BOX.b + BOX.t) / 2, high = BOX.t - BOX.b;
  s.box(0, midY - 12, 716, high + 84, '#1c274640', L.back + 1, 26);
  // The rim is built of yellow bricks, so that the studs stay round at any length.
  for (const [x, y, w, h] of [[0, midY + high / 2 + 20, 716, 42], [0, midY - high / 2 - 20, 716, 42], [-338, midY, 40, high + 4], [338, midY, 40, high + 4]]) new Group(ctx, brick(w, h, 2), x, y, L.back + 2);
  s.pic('floor', 0, midY, L.floor);

  const lay = (list: Box[] | undefined, art: (w: number, h: number, i: number) => Part[], layer: number): Group[] => (list ?? []).map((b, i) => {
    const g = new Group(ctx, art(b[2], b[3], i), b[0], b[1], layer);
    g.angle = b[4] ?? 0;
    g.refresh();
    return g;
  });
  lay(hole.pits, pit, L.zone);
  lay(hole.belts, belt, L.zone);
  lay(hole.water, puddle, L.zone + 1);
  lay(hole.honey, honey, L.zone + 1);
  lay(hole.tape, tape, L.zone + 1);
  lay(hole.towel, towel, L.zone + 1);
  // Arrows run along the belts.
  for (const b of hole.belts ?? []) {
    const a = ((b[4] ?? 0) * Math.PI) / 180, n = Math.max(2, Math.round(b[2] / 80)), rows = Math.max(1, Math.round(b[3] / 130));
    for (let i = 0; i < n; i++) for (let k = 0; k < rows; k++) {
      const arrow = new Group(ctx, look('arrow'), 0, 0, L.zone + 1);
      arrow.angle = b[4] ?? 0;
      const side = ((k + 0.5) / rows - 0.5) * b[3];
      s.each(() => {
        const at = ((i / n + ctx.time.now * (60 / b[2])) % 1 - 0.5) * (b[2] - 40);
        arrow.at(b[0] + Math.cos(a) * at - Math.sin(a) * side, b[1] + Math.sin(a) * at + Math.cos(a) * side);
        arrow.fade(0.85 * Math.min(1, (1 - Math.abs(at) / (b[2] / 2 - 20)) * 4));
      });
    }
  }
  new Group(ctx, look('cup'), hole.cup[0], hole.cup[1], L.low, ['cup']);
  const flag = new Group(ctx, [['i', 'flag', 26, 50]], hole.cup[0], hole.cup[1], L.wall + 3);
  s.each(() => { flag.angle = 1.5 * Math.sin(ctx.time.now * 0.8); flag.refresh(); });
  (hole.pipes ?? []).forEach(([x, y, ox, oy, angle]) => {
    new Group(ctx, look('pipe'), x, y, L.low);
    const a = (angle * Math.PI) / 180;
    new Group(ctx, look('mouth'), ox, oy, L.low);
    // White on cream would not show, so this arrow has a green disc behind it.
    const arrow = new Group(ctx, [['c', 0, 0, 16, '#27a968'], ['i', 'arrow', 1, 0, 24, 24]], 0, 0, L.low);
    arrow.angle = angle;
    s.each(() => { const k = 52 + 3 * Math.sin(ctx.time.now * 2); arrow.at(ox + Math.cos(a) * k, oy + Math.sin(a) * k); });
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
        const k = 1 - ((ctx.time.now * 0.22 + i / 3) % 1);
        ring.scaleX = ring.scaleY = Math.max(0.01, k);
        ring.alpha = (roll?.coat ?? state.coat) === 'magnet' ? 0.1 * (1 - k * 0.6) : 0.03;
      });
    }
    new Group(ctx, look('magnet'), x, y, L.wall);
  });
  for (const t of hole.trains ?? []) {
    // The rails, then the train.
    const cx = t.box[0] + t.dx / 2, cy = t.box[1] + t.dy / 2;
    const long = Math.abs(t.dx) + t.box[2] - 20;
    for (let i = 0; i < long / 34; i++) s.box(cx - long / 2 + 12 + i * 34, cy, 12, 48, '#a87a4a', L.low, 3);
    for (const e of [-13, 13]) { s.box(cx, cy + e - 2, long, 7, '#6d7690', L.low, 3); s.box(cx, cy + e, long, 5, '#c3cadb', L.low, 2); }
    const g = new Group(ctx, train(t.box[2], t.box[3]), t.box[0], t.box[1], L.wall);
    s.each(() => { const b = trainAt(t, roll?.clock ?? state.clock); g.at(b[0], b[1]); });
  }

  // ── head-up display ──
  s.pic('bar', 0, HUD_Y + 14, L.hud - 2);
  s.sign(-252, HUD_Y + 8, party ? s.say('holeOf', `${party.k + 1} / ${party.holes.length}`) : s.say('hole', index), 32, CREAM, L.hud);
  s.text(-84, HUD_Y + 6, s.say('par', hole.par), 29, CREAM, L.hud);
  const strokeText = s.sign(100, HUD_Y + 8, s.say('strokes', 0), 31, GOLD, L.hud);
  const showStrokes = (): void => strokeText.setText(s.say('strokes', `${strokes} / ${limit}`));
  showStrokes();
  s.icon('btn-menu', 300, HUD_Y + 6, 0.95, L.hud, 'pause', () => pause());
  // What the ball carries, in words.
  const chip = s.skin('chip', 0, -508, 440, 60, L.hud);
  const chipDot = (Object.keys(COATS) as Coat[]).map((c) => ({ coat: c, art: new Group(ctx, look('ball-' + c), -188, -508, L.hud + 1) }));
  const chipText = s.text(20, -508, '', 27, INK, L.hud + 1);
  const tip = s.text(0, -574, s.say('tip' + index), 27, CREAM, L.hud);

  // ── the ball ──
  const balls = (Object.keys(COATS) as Coat[]).map((c) => ({ coat: c, art: new Group(ctx, look('ball-' + c), 0, 0, L.ball) }));
  const shadow = s.dot(0, 0, 15, '#1c2746', L.ball - 1);
  shadow.alpha = 0.25;
  const mark = ctx.world.spawn({ x: state.x, y: state.y, tags: ['ball'] });
  const rush = s.fx.emitter(FX.rush, { follow: mark, rate: 50, layer: L.ball - 1 });
  rush.on = false;
  let shown: Coat | '' = '';
  let size = 1;
  const showBall = (x: number, y: number, coat: Coat): void => {
    for (const b of balls) {
      if (b.coat !== coat) { if (shown !== coat) b.art.at(5000, 0); continue; }
      b.art.scale = size;
      // Red and blue roll over each other as the ball moves on.
      if (coat === 'magnet') b.art.angle -= Math.min(20, Math.hypot(x - mark.x, y - mark.y)) * 1.2;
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
    s.fx.burst(FX.shot, state.x, state.y);
    party?.stroke(state, turn, power);
    roll = shoot(state, turn, power);
    was = { x: roll.x, y: roll.y };
  };

  // ── rolling ──
  let debt = 0, trail = 0;
  /** Where the ball was one step ago: the picture lies between the two, so that it moves evenly at every frame rate. */
  let was = { x: 0, y: 0 };
  const news = (r: Roll): void => {
    const v = Math.hypot(r.vx, r.vy);
    switch (r.news) {
      case 'wall': sound('wall', clamp(v / 420, 0.15, 1)); if (v > 110) s.fx.burst(FX.wall, r.x, r.y, { scale: clamp(v / 420, 0.5, 1) }); break;
      case 'drum': sound('drum'); s.fx.burst(FX.boing, r.x, r.y); break;
      case 'stick': sound('stick'); s.fx.burst(FX.sticky, r.x, r.y, { amount: 0.6 }); break;
      case 'cling': sound('cling'); s.fx.burst(FX.pull, r.x, r.y); break;
      case 'wet': case 'honey': case 'magnet': case 'dry': sound(r.news); s.fx.burst({ wet: FX.wet, honey: FX.sticky, magnet: FX.pull, dry: FX.wiped }[r.news], r.x, r.y); break;
      case 'pipe': sound('pipe'); s.fx.burst(FX.whoosh, r.x, r.y); break;
      case 'door': sound('door'); break;
    }
    if (r.news === 'door') (hole.buttons ?? []).forEach(([x, y, n], i) => {
      if (!(r.open & (1 << n)) || !doors[n] || doors[n].scale < 1) return;
      buttons[i].kill();
      buttons[i] = new Group(ctx, look('pressed'), x, y, L.low);
      const d = doors[n];
      s.fx.burst(FX.opened, d.x, d.y);
      void s.run(0.25, (k) => { d.scale = Math.max(0.01, 1 - k); d.refresh(); }).then(() => d.at(5000, 0));
    });
  };
  s.each((dt) => {
    rush.on = !!roll && (!covered || online) && Math.hypot(roll.vx, roll.vy) > 260;
    if (!roll || (covered && !online)) return;
    debt = Math.min(debt + dt, 0.1);
    while (debt >= STEP && !roll.end) { debt -= STEP; was = { x: roll.x, y: roll.y }; step(hole, roll); if (roll.news) news(roll); }
    const jump = Math.hypot(roll.x - was.x, roll.y - was.y) > 20, k = roll.end || jump ? 1 : debt / STEP;
    showBall(mix(was.x, roll.x, k), mix(was.y, roll.y, k), roll.coat);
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
      s.fx.burst(FX.holed, hole.cup[0], hole.cup[1]);
      await s.run(0.22, (k) => { size = 1 - 0.6 * k; showBall(mix(x, hole.cup[0], k), mix(y, hole.cup[1], k), r.coat); });
      size = 0.01;
      showBall(hole.cup[0], hole.cup[1], r.coat);
      if (party) { state = after(state, r); void carded(strokes, word(strokes)); return; }
      void won();
      return;
    }
    state = party ? tidy(after(state, r)) : after(state, r);
    // Told at once, before the little scene at the pit.
    const out = strokes >= limit;
    if (party && !out) party.lie(state, r.end);
    if (r.end === 'pit') {
      sound('pit');
      s.fx.burst(FX.fell, x, y);
      await s.run(0.3, (k) => { size = Math.max(0.01, 1 - k); showBall(x, y - 16 * easeIn(k), r.coat); });
      s.shout(clamp(x, -200, 200), y, s.say('splash'), 34, CREAM, 0.4);
      await s.run(0.25, (k) => { size = Math.max(0.01, easeBack(k)); showBall(state.x, state.y, state.coat); }, 0.3);
      size = 1;
    }
    showBall(state.x, state.y, state.coat);
    if (party && !out && !online) { pass(); return; }
    if (out) { if (party) void carded(limit + 1, 'lost'); else void lost(); return; }
    busy = false;
    ready.y = -100;
  };

  // ── input ──
  let wasDown = false, held = 0;
  s.each((dt) => {
    const p = ctx.input.pointer;
    const released = !p.down && wasDown;
    wasDown = p.down;
    if (busy || covered || (online && party!.room!.now() < party!.began)) { from = null; hideAim(); return; }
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
  const go = (n: number): void => { void openHole(ctx, n); };
  let menu: Panel | null = null;
  const pause = (): void => {
    if (party) { if (!sheet && !menu) friendsMenu(); return; }
    if (covered || size < 0.9) return;
    covered = true; ctx.platform.mayLeave(true);
    const p = new Panel(s, 640, s.say('paused'));
    p.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; ctx.platform.mayLeave(false); });
    p.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { p.close(); showHelp(s, () => { covered = false; ctx.platform.mayLeave(false); }); });
    p.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => go(index));
    p.button(0, -170, 420, 80, s.say('toHoles'), GREEN, 'holes', () => ctx.goto('holes'));
  };

  const word = (n: number): string => (n === 1 ? 'ace' : n < hole.par ? 'under' : n === hole.par ? 'even' : 'over');

  // ── with friends ──
  let sheet: Sheet | null = null, quiet = 0;
  const ghosts = party ? new Ghosts(s, party, hole) : null;
  const row = party ? tags(s, party) : null;
  const friendsMenu = (): void => {
    covered = true; ctx.platform.mayLeave(true);
    const p = menu = new Panel(s, online ? 520 : 560, s.say(online ? 'menu' : 'paused')), shut = (): void => { p.close(); menu = null; covered = false; ctx.platform.mayLeave(false); };
    p.button(0, 130, 420, 92, s.say('goOn'), RED, 'resume', shut);
    p.button(0, 10, 420, 80, s.say('help'), GREEN, 'help', () => { shut(); if (!sheet) { covered = true; ctx.platform.mayLeave(true); showHelp(s, () => { covered = !!sheet; ctx.platform.mayLeave(false); }); } });
    p.button(0, -100, 420, 80, s.say(online ? 'leave' : 'toTitle'), GREEN, 'leave', () => { party!.room?.leave(); ctx.goto('title'); });
    if (online) p.text(0, -190, s.say('goesOn'), 25, GREY);
  };
  /** The own card is written; what follows depends on the others. */
  const carded = async (score: number, how: string): Promise<void> => {
    busy = true;
    ready.y = 5000;
    party!.card(score);
    if (size < 0.9) showBall(5000, 5000, state.coat);
    sound(how === 'lost' || how === 'timeUp' ? 'lose' : 'win', 0.7);
    s.shout(0, 60, s.say(how), 56, CREAM, 1.1);
    if (!online) { await s.run(1.5, () => undefined); if (!party!.complete) pass(); return; }
    tip.setText(s.say(how === 'lost' ? 'outWait' : how === 'timeUp' ? 'timeWait' : 'inWait'));
  };
  /** One device: the next player's ball. */
  const pass = (): void => {
    party!.man.state = state;
    party!.pass();
    state = party!.man.state;
    strokes = party!.man.strokes;
    size = 1;
    showStrokes();
    showBall(state.x, state.y, state.coat);
    ghosts!.rest();
    s.shout(0, 60, s.say('turnOf', mateName(s, party!, party!.man)), 50, CREAM, 0.8);
    busy = false;
    ready.y = -100;
  };
  if (party) {
    listen(s, party, ghosts!, (key) => tip.setText(s.say(key)));
    if (party.done(party.man)) { busy = true; size = 0.01; showBall(5000, 5000, state.coat); ready.y = 5000; tip.setText(s.say('inWait')); }
    s.shout(0, 60, online ? s.say('holeOf', party.k + 1) : s.say('turnOf', mateName(s, party, party.man)), 60, CREAM, 0.9);
    s.each((dt) => {
      party.tick();
      if (party.k !== built) { ctx.goto('play', { friends: true }); return; }
      ghosts!.busy = !!roll || size < 0.9;
      ghosts!.step(dt);
      row!(dt);
      // After a reload the strokes so far arrive a moment after the scene was built.
      if (!roll && !busy && strokes !== party.man.strokes) { state = party.man.state; strokes = party.man.strokes; showStrokes(); showBall(state.x, state.y, state.coat); }
      const mine = party.done(party.man);
      if (online && mine && !busy) { busy = true; from = null; hideAim(); showBall(5000, 5000, state.coat); tip.setText(s.say('inWait')); }
      if (online && !mine && !roll && !busy && party.left <= 0) { from = null; hideAim(); void carded(limit + 1, 'timeUp'); }
      if (!party.complete || sheet) return;
      // Everybody is in: a breath, then the score sheet.
      if ((quiet += dt) < 1.4) return;
      menu?.close(); menu = null; ctx.platform.mayLeave(false);
      covered = true;
      sheet = new Sheet(s, party);
    });
  }

  const won = async (): Promise<void> => {
    covered = true;
    const stars = starsOf(hole, strokes), points = pointsOf(hole, strokes);
    const old = ctx.content.best('holes', index - 1);
    const verdict = await ctx.content.result('holes', index - 1, { won: true, score: points });
    if (verdict.ok) {
      for (let i = 0; i < index; i++) saved.stars[i] = saved.stars[i] || 0;
      saved.stars[index - 1] = Math.max(saved.stars[index - 1], stars);
      ctx.save.set('progress', saved);
    }
    ctx.platform.event('level_end', { level: index, won: true, score: points, stars: stars, strokes: strokes });
    await s.run(0.7, () => undefined);
    sound('win');
    // A result the platform did not take opens nothing.
    const last = index === holeCount(ctx), goesOn = !last && ctx.content.open('holes', index);
    const p = new Panel(s, 680, s.say(word(strokes)));
    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 140, y = 200 + (i === 1 ? 24 : 0);
      p.art(look('nostar'), x, y, 1.9);
      if (i < stars) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = p.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.fx.burst(FX.starLands, x, y, { layer: L.panel + 2 });
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
      });
    }
    p.text(0, 96, `${s.say('strokes', strokes)}  /  ${s.say('par', hole.par)}`, 30, GREY);
    p.sign(0, 42, last ? s.say('all') : s.say('score', points) + (verdict.ok && points > old && old ? '   ' + s.say('record') : ''), last ? 32 : 38);
    p.button(0, -64, 440, 100, s.say(goesOn ? 'next' : 'toHoles'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (goesOn) go(index + 1); else ctx.goto('holes'); });
    });
    p.button(-112, -196, 212, 80, s.say('again'), GREEN, 'again', () => go(index));
    p.button(112, -196, 212, 80, s.say(last ? 'toTitle' : 'toHoles'), GREEN, 'holes', () => ctx.goto(last ? 'title' : 'holes'));
  };

  const lost = async (): Promise<void> => {
    covered = true;
    await s.run(0.4, () => undefined);
    sound('lose');
    const offered = !helped && ctx.platform.ads.rewardReady;
    const p = new Panel(s, offered ? 580 : 440, s.say('lost'));
    const give = async (): Promise<void> => {
      ctx.platform.event('level_end', { level: index, won: false, score: 0, strokes: strokes });
      await ctx.content.result('holes', index - 1, { won: false });
    };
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
    p.button(0, offered ? 0 : 70, 420, 92, s.say('again'), RED, 'again', () => { void give().then(() => ctx.platform.ads.break()).then(() => go(index)); });
    p.button(0, offered ? -120 : -60, 420, 80, s.say('toHoles'), GREEN, 'holes', () => { void give().then(() => ctx.goto('holes')); });
  };

  if ((index === 1 || party) && !saved.seen) {
    covered = true;
    showHelp(s, () => { covered = !!sheet; saved.seen = true; ctx.save.set('progress', saved); });
  }
}
