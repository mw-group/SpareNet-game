// Hedgehog's Basket, one level: the leaves, the three tools, the hedgehog, and what comes after.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BROWN, BUTTONS, CREAM, clamp, easeBack, easeIn, easeOut, GOLD, GREEN, Group, INK, L, PLUM, RED, Stage } from './kit';
import { Hog } from './hog';
import * as FX from './effects';
import { CELL, chip, look } from './look';
import { levelCount, moss, openLevel, Panel, progress, showHelp, startMusic, TOOL_COLORS } from './pieces';
import { around, BAD, basket, certain, count, done, EMPTY, GOOD, goodLeft, badLeft, HEARTS, hidden, pick, pointsOf, read, sign, startOf, STONE, turn, type Start } from './rules';
import { hear } from './sounds';

type Tool = 'turn' | 'pick' | 'sign';
const TOOLS: Tool[] = ['turn', 'pick', 'sign'];
const HUD_Y = 622;
const TRAY = -340;
/** Where the hedgehog stands. */
const HOME = -262;
const FEET = -494;
const TOOL_Y = -580;

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const { level, board } = data as { level: number; board: Start };
  const b = read(board.rows, board.start);
  const state = startOf(b);
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => hear(ctx, name, { volume: volume, rate: rate });
  let tool: Tool = 'turn';
  /** A panel blocks everything. */
  let blocked = false;
  let helped = false;
  let hints = 0;

  // ── the board ──
  moss(s);
  const size = Math.min(122, 654 / b.w, 836 / b.h), k0 = size / CELL;
  const px = (i: number): number => ((i % b.w) - (b.w - 1) / 2) * size;
  const py = (i: number): number => 108 + ((b.h - 1) / 2 - Math.floor(i / b.w)) * size;
  const put = (name: string, i: number, layer: number, tags: string[] = []): Group => {
    const g = new Group(ctx, look(name), px(i), py(i), layer, tags);
    g.scale = k0;
    g.refresh();
    return g;
  };
  s.skin('frame', 0, 108, b.w * size + 56, b.h * size + 56, L.back + 2);
  /** The ground of one place. */
  const ground = (name: string, i: number, layer: number): Actor => s.pic(name, px(i), py(i), layer, (size - 3) / 94);
  const leaves: (Group | null)[] = b.kind.map((kind, i) => {
    ground('soil', i, L.soil);
    if (kind === STONE) { put('stone', i, L.soil + 1); return null; }
    const x = i % b.w, y = Math.floor(i / b.w);
    return put('leaf' + ((x * 5 + y * 11 + ((x * y) % 3)) % 4), i, L.leaf, ['leaf', 'leaf-' + i]);
  });
  const signs = new Map<number, Group>();
  /** Numbers on the turned leaves; they turn pale when nothing around is left to think about. */
  const told = new Map<number, Actor[]>();
  const tell = (i: number): void => {
    ground('open', i, L.soil + 1);
    const good = count(b, i, GOOD), bad = count(b, i, BAD), parts: Actor[] = [];
    if (!b.hides[i] && !good && !bad) return;
    ([['good', good, -21, 1], ['bad', bad, 22, 2]] as const).forEach(([kind, n, dx, hide]) => {
      const secret = b.hides[i] === hide;
      const g = new Group(ctx, chip(kind, secret ? 'unknown' : n ? 'full' : 'zero'), px(i) + dx * k0, py(i), L.number);
      g.scale = k0;
      g.refresh();
      parts.push(...g.parts.map((p) => p.a), s.sign(px(i) + dx * k0, py(i), secret ? '?' : String(n), 31 * k0, secret || n ? CREAM : BROWN, L.number + 1));
    });
    told.set(i, parts);
  };
  const showTold = (): void => told.forEach((parts, i) => {
    const over = !around(b, i).some((k) => state.view[k] === 'closed');
    for (const a of parts) a.alpha = over ? 0.4 : 1;
  });
  /** The leaf sails away. */
  const lift = (i: number, wait: number): void => {
    const g = leaves[i];
    if (!g) return;
    leaves[i] = null;
    signs.get(i)?.kill();
    signs.delete(i);
    s.fx.burst(FX.lift, g.x, g.y);
    const side = ctx.random.range(-50, 50), spin = ctx.random.range(-120, 120), y = g.y, x = g.x;
    void s.run(0.42, (k) => {
      g.angle = spin * k;
      g.scale = k0 * (1 + 0.15 * Math.sin(k * Math.PI));
      g.at(x + side * k, y + 70 * easeOut(k));
      g.fade(1 - easeIn(k));
      if (k > 0) g.layer = L.effect;
    }, wait).then(() => g.kill());
  };
  b.kind.forEach((_, i) => { if (state.view[i] === 'open') { leaves[i]?.kill(); leaves[i] = null; tell(i); } });
  showTold();

  // ── head-up display ──
  s.pic('plank', 0, HUD_Y + 8, L.hud - 2);
  s.line(-262, HUD_Y + 6, s.say('level', level), 32, CREAM, L.hud);
  const hearts = Array.from({ length: HEARTS }, (_, i) => { new Group(ctx, look('noheart'), -142 + i * 44, HUD_Y + 6, L.hud); return new Group(ctx, look('heart'), -142 + i * 44, HUD_Y + 6, L.hud + 1); });
  const small = (name: string, x: number): Group => { const g = new Group(ctx, look(name), x, HUD_Y + 6, L.hud); g.scale = 0.78; g.refresh(); return g; };
  const goodIcon = small('good', 14);
  small('bad', 140);
  const goodText = s.sign(72, HUD_Y + 6, '', 27, CREAM, L.hud), badText = s.sign(204, HUD_Y + 6, '', 27, CREAM, L.hud);
  s.icon('btn-menu', 306, HUD_Y + 6, 1, L.hud, 'pause', () => menu());
  const showHud = (): void => {
    hearts.forEach((h, i) => h.fade(i < state.hearts ? 1 : 0));
    goodText.setText(`${basket(state)}/${basket(state) + goodLeft(b, state)}`);
    badText.setText(`${signs.size}/${badLeft(b, state)}`);
  };
  showHud();

  // ── the tray: the hedgehog, what it says, the hint, the tools ──
  s.pic('tray', 0, TRAY - 174, L.tray);
  const hog = new Hog(s, HOME, FEET, L.tray + 3, 0.92);
  const bubble = s.pic('bubble', 20, -430, L.tray + 1);
  const speech = s.text(28, -430, '', 24, INK, L.tray + 2);
  /** One movement at a time; what comes in between is left out. */
  let moving = false;
  const act1 = (go: () => Promise<void>): void => {
    if (moving) return;
    moving = true;
    void go().then(() => { moving = false; });
  };
  const speak = (key: string): void => {
    speech.setText(s.say(key));
    void s.run(0.24, (k) => { bubble.scaleX = bubble.scaleY = 1 + 0.03 * Math.sin(k * Math.PI); });
    if (key.startsWith('hint') || key === 'few' || key === 'signed') act1(() => hog.point());
  };
  const tips: Record<number, string> = { 1: 'tip1', 2: 'tip2', 3: 'tip3', 6: 'tip6', 7: 'tip6', 9: 'tip9', 10: 'tip9', 13: 'tip13', 14: 'tip13' };
  speech.setText(s.say(tips[level] ?? 'tipA'));
  s.button(282, -430, 130, 100, s.say('hint'), PLUM, L.tray + 1, 'hint', () => hint());

  const faces = TOOLS.map((name, n) => {
    const x = (n - 1) * 226;
    const rim = s.box(x, TOOL_Y, 226, 132, GOLD, L.tray + 1, 34);
    const face = s.skin(BUTTONS[TOOL_COLORS[name]], x, TOOL_Y, 208, 114, L.tray + 2);
    const g = new Group(ctx, look(name === 'turn' ? 'leaf2' : name === 'pick' ? 'basket' : 'sign'), x - 52, TOOL_Y, L.tray + 3);
    g.scale = name === 'turn' ? 0.7 : 0.92;
    g.refresh();
    s.sign(x + 38, TOOL_Y + 3, s.say(name), s.lang === 'zh' ? 40 : 28, CREAM, L.tray + 3);
    ctx.world.spawn({ x: x, y: TOOL_Y, tags: ['button', name] });
    face.onTap(() => { if (!blocked) choose(name); });
    return { name: name, rim: rim, g: g };
  });
  const showTool = (): void => faces.forEach((f) => { f.rim.alpha = f.name === tool ? 1 : 0; });
  const choose = (name: Tool): void => {
    if (tool !== name) sound('tap');
    tool = name;
    showTool();
    const f = faces.find((q) => q.name === name);
    if (f) { const base = name === 'turn' ? 0.7 : 0.92; void s.run(0.2, (k) => { f.g.scale = base * (1 + 0.2 * Math.sin(k * Math.PI)); f.g.refresh(); }); }
  };
  showTool();

  // ── what a tap does ──
  /** A frame around a place. It leaves the numbers beside it free. */
  const frame = (color: string, wide: number, layer: number): Group => {
    const e = size / 2 - 2, l = size + wide - 3;
    return new Group(ctx, [['r', 0, e, l, wide, color, 3], ['r', 0, -e, l, wide, color, 3], ['r', e, 0, wide, l, color, 3], ['r', -e, 0, wide, l, color, 3]], 5000, 0, layer);
  };
  const hintRing = frame('#fff27a', 10, L.sign + 1);
  let hinted = -1;
  s.each(() => { if (hinted >= 0) { hintRing.scale = 1.02 + 0.02 * Math.sin(ctx.time.now * 2); hintRing.refresh(); } });
  const showHint = (i: number): void => { hinted = i; hintRing.at(i < 0 ? 5000 : px(i), i < 0 ? 0 : py(i)); };
  const hint = (): void => {
    if (blocked) return;
    const useful = certain(b, state).known.filter((k) => k.what !== BAD);
    // Every board can be reasoned out, so something is always certain; the search is only a safety net.
    const found = useful[0] ?? b.kind.map((what, cell) => ({ cell: cell, what: what })).find((k) => hidden(state, k.cell) && (k.what === GOOD || k.what === EMPTY));
    if (!found) return;
    if (hinted !== found.cell) hints++;
    sound('hint');
    s.fx.burst(FX.hint, px(found.cell), py(found.cell), { layer: L.effect });
    showHint(found.cell);
    speak(found.what === GOOD ? 'hintGood' : 'hintNone');
  };
  const shake = (i: number): void => {
    const g = leaves[i], sg = signs.get(i);
    sound('nope');
    void s.run(0.25, (k) => { const x = px(i) + 5 * Math.sin(k * Math.PI); if (g && leaves[i] === g) g.at(x, py(i)); if (sg && signs.get(i) === sg) sg.at(x, py(i)); });
  };
  const hurt = (i: number): void => {
    sound('ouch');
    const h = hearts[Math.max(0, state.hearts)];
    s.fx.burst(FX.heartLost, h.x, h.y, { layer: L.hud + 2 });
    s.fx.burst(FX.spores, px(i), py(i));
    act1(() => hog.fright(-30, state.hearts <= 0));
  };
  const fly = (i: number): void => {
    const n = basket(state) - 1, to = hog.spotAt(n), g = put('good', i, L.fly), x = g.x, y = g.y;
    s.fx.burst(FX.found, x, y);
    s.fx.trail(g.parts[0].a, { effect: FX.wake, rate: 40, layer: L.fly - 1 });
    s.shout(x, y + 30, '+50', 32, GOLD, 0.15);
    void s.run(0.14, (k) => { g.scale = k0 * (1 + 0.25 * k); g.refresh(); })
      .then(() => s.run(0.5, (k) => { g.scale = k0 * 1.25 + (0.46 - k0 * 1.25) * k; g.at(x + (to.x - x) * easeOut(k), y + (to.y - y) * easeIn(k) + 90 * Math.sin(k * Math.PI)); }))
      .then(() => { g.kill(); hog.carry(n); });
    // It jumps towards the mushroom and catches it with its spines.
    void s.run(0.2, () => undefined).then(() => act1(() => hog.hop(30)));
    void s.run(0.3, (k) => { goodIcon.scale = 0.78 * (1 + 0.3 * Math.sin(k * Math.PI)); goodIcon.refresh(); });
  };
  const act = (i: number, with_: Tool): void => {
    if (b.kind[i] === STONE) return;
    const was = state.view[i];
    if (was === 'open') {
      if (!told.has(i) || !around(b, i).some((k) => state.view[k] === 'closed')) return;
      turn(b, state, i);
      if (!state.news.length) { sound('nope'); if (!b.hides[i]) speak('few'); return; }
    } else if (!hidden(state, i)) return;
    else if (with_ === 'sign') {
      sign(state, i);
      if (state.view[i] === 'sign') {
        const g = put('sign', i, L.sign);
        signs.set(i, g);
        sound('sign');
        s.fx.burst(FX.planted, px(i), py(i) - 24);
        void s.run(0.2, (k) => { g.scale = k0 * Math.max(0.01, easeBack(k)); g.refresh(); });
      } else { signs.get(i)?.kill(); signs.delete(i); sound('unsign'); }
      showTold();
      showHud();
      return;
    } else if (was === 'sign') { shake(i); speak('signed'); return; }
    else if (with_ === 'pick') pick(b, state, i); else turn(b, state, i);

    let opened = 0;
    for (const n of state.news) {
      const c = n.cell, far = Math.hypot((c % b.w) - (i % b.w), Math.floor(c / b.w) - Math.floor(i / b.w));
      if (c === hinted) showHint(-1);
      lift(c, n.kind === 'open' ? far * 0.045 : 0);
      if (n.kind === 'open') { opened++; tell(c); }
      // A pale mushroom stays behind, so the numbers around it can still be counted.
      if (n.kind === 'basket') { ground('open', c, L.soil + 1); put('good', c, L.number).fade(0.32); sound('pick', 1, 1 + basket(state) * 0.03); fly(c); }
      if (n.kind === 'ouch') { hurt(c); speak('oops0'); }
      if (n.kind === 'spoilt') {
        ground('open', c, L.soil + 1);
        put(b.kind[c] === GOOD ? 'good' : 'bad', c, L.number);
        put('cross', c, L.number + 1).fade(0.9);
        hurt(c);
        speak(b.kind[c] === GOOD ? 'oops1' : 'oops2');
      }
    }
    if (opened) sound(opened > 3 ? 'sweep' : 'leaf', 1, ctx.random.range(0.92, 1.1));
    showTold();
    showHud();
    if (state.hearts <= 0) { blocked = true; void lost(); } else if (done(b, state)) { blocked = true; void won(); }
  };

  // ── input: a leaf is used when the finger leaves it, so sliding away calls it off ──
  const cellAt = (x: number, y: number): number => {
    const c = Math.floor(x / size + b.w / 2), r = Math.floor((108 - y) / size + b.h / 2);
    return c < 0 || r < 0 || c >= b.w || r >= b.h ? -1 : r * b.w + c;
  };
  const touch = frame('#2f6fe0', 7, L.sign + 2);
  let held = -1;
  let key = -1;
  s.each(() => {
    if (blocked) { held = -1; touch.at(5000, 0); return; }
    const q = ctx.input.pointer;
    if (q.pressed) { held = q.y > TRAY && q.y < HUD_Y - 60 ? cellAt(q.x, q.y) : -1; if (held >= 0) key = -1; }
    if (held >= 0 && cellAt(q.x, q.y) !== held) held = -1;
    if (held >= 0 && !q.down) { const i = held; held = -1; act(i, tool); }
    // Keys: arrows walk over the board, 1 2 3 choose a tool, Enter uses it.
    const dx = (ctx.input.pressed('right') ? 1 : 0) - (ctx.input.pressed('left') ? 1 : 0), dy = (ctx.input.pressed('down') ? 1 : 0) - (ctx.input.pressed('up') ? 1 : 0);
    if (dx || dy) {
      if (key < 0) key = b.start;
      else key = clamp((key % b.w) + dx, 0, b.w - 1) + clamp(Math.floor(key / b.w) + dy, 0, b.h - 1) * b.w;
    }
    for (const t of TOOLS) if (ctx.input.pressed(t)) choose(t);
    if (key >= 0 && ctx.input.pressed('use')) act(key, tool);
    const show = held >= 0 ? held : key;
    if (show < 0) touch.at(5000, 0); else touch.at(px(show), py(show));
  });

  // ── panels ──
  const go = (n: number): void => void openLevel(ctx, n);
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
    showHint(-1);
    const got: [boolean, string][] = [[true, 'starEnd'], [state.hearts === HEARTS && !helped, 'starClean'], [hints === 0, 'starSelf']];
    const stars = got.filter(([on]) => on).length, points = pointsOf(b, state);
    const old = ctx.content.best('boards', level - 1);
    const verdict = await ctx.content.result('boards', level - 1, { won: true, score: points });
    if (verdict.ok) {
      for (let i = 0; i < level; i++) saved.stars[i] = saved.stars[i] || 0;
      saved.stars[level - 1] = Math.max(saved.stars[level - 1], stars);
      ctx.save.set('progress', saved);
    }
    ctx.platform.event('level_end', { level: level, won: true, score: points, stars: stars, hints: hints });
    await s.run(0.7, () => undefined);
    // The wind takes the last leaves and shows what was under them.
    sound('sweep');
    b.kind.forEach((kind, i) => {
      if (!hidden(state, i)) return;
      if (kind === BAD) put('bad', i, L.number);
      lift(i, ((i % b.w) + Math.floor(i / b.w)) * 0.04);
    });
    // Home with the harvest: the hedgehog walks off past its own words.
    speech.setText('');
    void s.run(0.25, (k) => { bubble.alpha = 1 - k; });
    hog.happy = true;
    void hog.hop(34).then(() => hog.walk(150, 190));
    await s.run(1.9, () => undefined);
    sound('win');
    const last = level === levelCount(ctx);
    // A result the platform did not take opens nothing.
    const goesOn = !last && verdict.reached >= level;
    const m = new Panel(s, 800, s.say('won'));
    // Every star says what it stands for.
    got.forEach(([on, text], i) => {
      const x = (i - 1) * 186, y = 238;
      m.art(look('nostar'), x, y, 1.8);
      m.text(x, y - 76, s.say(text), 23, on ? INK : '#9a8a78');
      if (on) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = m.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.fx.burst(FX.starLands, x, y, { layer: L.panel + 2 });
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.8 * easeBack(k)); g.refresh(); });
      });
    });
    m.sign(0, 76, last ? s.say('all') : s.say('score', points) + (verdict.ok && points > old && old ? '   ' + s.say('record') : ''), last ? 34 : 40);
    m.button(0, -56, 440, 100, goesOn ? s.say('next') : s.say('toLevels'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (goesOn) go(level + 1); else ctx.goto('levels'); });
    });
    m.button(-112, -196, 212, 80, s.say('again'), GREEN, 'again', () => go(level));
    m.button(112, -196, 212, 80, s.say(goesOn ? 'toLevels' : 'toTitle'), GREEN, 'levels', () => ctx.goto(goesOn ? 'levels' : 'title'));
  };

  const lost = async (): Promise<void> => {
    await s.run(1, () => undefined);
    sound('lose');
    // Hearts help only while good mushrooms are left.
    const offered = !helped && ctx.platform.ads.rewardReady && !done(b, state);
    const m = new Panel(s, offered ? 580 : 440, s.say('lost'));
    const give = async (): Promise<void> => {
      ctx.platform.event('level_end', { level: level, won: false, score: 0, picked: basket(state) });
      await ctx.content.result('boards', level - 1, { won: false });
    };
    if (offered) {
      m.button(0, 140, 540, 96, s.say('more'), GOLD, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          state.hearts = 2;
          showHud();
          m.close();
          blocked = false;
        });
      });
    }
    m.button(0, offered ? 8 : 80, 420, 92, s.say('again'), RED, 'again', () => { void give().then(() => ctx.platform.ads.break()).then(() => go(level)); });
    m.button(0, offered ? -112 : -50, 420, 80, s.say('toLevels'), GREEN, 'levels', () => { void give().then(() => ctx.goto('levels')); });
  };

  if (level === 1 && !saved.seen) {
    blocked = true;
    showHelp(s, () => { blocked = false; saved.seen = true; ctx.save.set('progress', saved); });
  }
}
