// Mochi Toss: a puzzle about sticking things together. Throw mochi onto a wobbly road, then let the rice ball
// roll. It must reach its lunch box over boards, seesaws and lanterns that hold only where a mochi glues them,
// weighs them down or catches them.
//
// rules.ts   the pieces, the flight of a mochi, how it sticks, winning and losing, without any drawing
// content/   the 15 levels, kept by the platform and not in the game; proved by check-levels.mjs
// look.ts    everything drawn from shapes, replaced one by one by pictures
// words.ts   every word in Japanese, English and Chinese
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { physics } from '../../../engine/api/physics';
import { EFFECT, IMAGES, Look, PAL, THEMES, Thrower, W, H, backdrop, circle, clamp, label, lookOf, lunchBox, put, rect, riceBall, sweet, themeOf } from './look';
import { Field, GRASS, GRAVITY, HAND, flight, launch, surface, type Aim, type Landing, type Level, type Thing } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';
import { type Lang, NAMES, TEXT, TIPS, langOf } from './words';

/** Load every sound early, silently, so the first throw is not late. */
function warmSounds(ctx: Ctx): void {
  for (const name of Object.keys(SOUNDS)) ctx.audio.play(name, { volume: 0 });
}

const SAVE = 'progress', SET = 'levels';
/** The fewest mochi of every level, only to be shown; 0 means not solved yet. What is open and the best scores are kept by the platform. */
interface Progress { used: number[] }

function loadProgress(ctx: Ctx): Progress {
  const p = ctx.save.get<Progress | null>(SAVE, null);
  return { used: Array.from({ length: ctx.content.count(SET) }, (_, i) => p?.used?.[i] ?? 0) };
}
/** Asks the platform for a level and begins it. One that is not open leads back to the title, where all levels are. */
function start(ctx: Ctx, level: number): void {
  if (!ctx.content.open(SET, level)) { ctx.goto('title'); return; }
  void ctx.content.get<Level>(SET, level).then((plan) => ctx.goto('play', { level, plan } satisfies PlayData));
}
/** How many mochi a level gives; known before it is open. */
const mochiOf = (ctx: Ctx, level: number): number => ctx.content.info<{ mochi: number }>(SET, level)?.mochi ?? 0;

interface PlayData { level: number; plan: Level; aims?: Aim[]; rolls?: number; hints?: number }
interface ResultData { level: number; score: number; used: number; rolls: number; time: number }

// ───────── Menus ─────────

interface MenuItem { x: number; y: number; w: number; h: number; text: string; size?: number; primary?: boolean; enabled?: boolean; onPick: () => void }

/** Buttons that work by touch, by mouse and by keyboard. `row` is how many stand side by side. */
class Menu {
  private items: { def: MenuItem; back: Actor; ring: Actor }[];
  private held: string | null = null;
  private age = 0;
  private done = false;
  constructor(private ctx: Ctx, defs: MenuItem[], private index: number, private row: number) {
    this.items = defs.map((def, i) => {
      const on = def.enabled !== false;
      const ring = sweet(ctx, 'choice', def.x, def.y, def.w + 12, def.h + 12, 50);
      const back = sweet(ctx, def.primary ? 'main' : 'side', def.x, def.y, def.w, def.h, 51);
      if (def.text) label(ctx, def.x, def.y, def.text, def.size ?? 23, on ? PAL.text : PAL.dim, 52);
      if (!on) back.alpha = 0.45;
      back.onTap(() => { if (on) { this.index = i; this.pick(); } });
      return { def, back, ring };
    });
  }
  get current(): number { return this.index; }
  private pick(): void {
    const it = this.items[this.index];
    if (this.done || this.age < 0.5) return;
    this.done = true;
    hear(this.ctx, 'select');
    void it.back.tween({ scaleX: 0.92, scaleY: 0.86 }, 0.07);
    this.ctx.time.after(0.13, () => it.def.onPick());
  }
  /** Allow another choice, for items that do not leave the scene. */
  again(): void {
    this.done = false;
    for (const it of this.items) void it.back.tween({ scaleX: 1, scaleY: 1 }, 0.1);
  }
  step(dt: number): void {
    this.age += dt;
    const s = this.ctx.input.stick('aim'), dx = s.x > 0.5 ? 1 : s.x < -0.5 ? -1 : 0, dy = s.y > 0.5 ? -1 : s.y < -0.5 ? 1 : 0, now = dx + ',' + dy;
    if (now !== this.held) {
      const fresh = this.held !== null, i = this.index + dx + dy * this.row;
      this.held = now;
      if (fresh && !this.done && i !== this.index && this.items[i] && this.items[i].def.enabled !== false) { this.index = i; hear(this.ctx, 'move', { volume: 0.6 }); }
    }
    this.items.forEach((it, i) => { it.ring.visible = i === this.index; });
    if (this.ctx.input.pressed('toss') || this.ctx.input.pressed('go')) this.pick();
  }
}

/** A small mochi for counting. */
function bead(ctx: Ctx, x: number, y: number, layer: number, on: boolean, size = 1): Actor[] {
  if (IMAGES.mochi_air) { const a = ctx.world.spawn({ x, y, layer, image: 'mochi_air', size: { width: 26 * size, height: 26 * size } }); a.alpha = on ? 1 : 0.25; return [a]; }
  const base = put(ctx, x, y - size, layer, circle(10 * size, on ? PAL.mochiShade : PAL.panelLit));
  return on ? [base, put(ctx, x, y, layer + 0.01, circle(9 * size, PAL.mochi)), put(ctx, x - 3 * size, y + size, layer + 0.02, circle(1.3 * size, PAL.ink)), put(ctx, x + 3 * size, y + size, layer + 0.02, circle(1.3 * size, PAL.ink))] : [base];
}

// ───────── Title ─────────

/** A line of help that names what the player has in the hands: keys, a gamepad or fingers; it changes with it at any time. */
function follow(ctx: Ctx, line: Actor, texts: Record<'keys' | 'pad' | 'touch', Record<Lang, string>>, lang: Lang): void {
  let is = '';
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now !== is && line.alive) { is = now; line.setText(texts[now][lang]); } } });
}

function enterTitle(ctx: Ctx, raw?: unknown): void {
  const lang = langOf(ctx), progress = loadProgress(ctx), count = ctx.content.count(SET), open = ctx.content.reached(SET) + 1, wall = backdrop(ctx, 0), thrower = new Thrower(ctx);
  warmSounds(ctx);
  ctx.audio.music('dusk', { volume: 0.45 });
  const size = lang === 'en' ? 74 : 88;
  const title = label(ctx, 0, 192, TEXT.title[lang], size, PAL.white, 60, {
    font: 'sign',
    gradient: ['#ffffff', '#ffd98a'], outline: { color: '#b93027', width: 10 }, shadow: { color: '#4e1214', dy: -7, blur: 2 },
  });
  label(ctx, 0, 122, TEXT.tagline[lang], 20, PAL.text);
  follow(ctx, label(ctx, 0, GRASS - 16, TEXT.keys[lang], 17, PAL.text), { keys: TEXT.keys, pad: TEXT.pad, touch: TEXT.touch }, lang);

  const next = progress.used.findIndex((_, i) => !ctx.content.won(SET, i)), asked = (raw as { level?: number } | undefined)?.level;
  const at = (i: number): { x: number; y: number } => ({ x: -178 + (i % 5) * 104, y: 58 - Math.floor(i / 5) * 86 });
  const menu = new Menu(ctx, progress.used.map((_, i) => ({
    ...at(i), w: 94, h: 74, text: '', enabled: i < open, onPick: () => start(ctx, i),
  })), clamp(asked ?? (next < 0 ? 0 : next), 0, open - 1), 5);
  for (let i = 0; i < count; i++) {
    const { x, y } = at(i), used = progress.used[i], mochi = mochiOf(ctx, i);
    label(ctx, x, y + 13, String(i + 1), 32, i < open ? PAL.text : PAL.dim);
    sweet(ctx, 'inset', x, y - 20, 82, 25, 52);
    // Beads show the mochi of the level; those saved in the best try stay white.
    for (let k = 0; k < mochi; k++) bead(ctx, x + (k - (mochi - 1) / 2) * 15, y - 20, 53, used > 0 && k < mochi - used + 1, 0.62);
  }
  const name = label(ctx, 30, -176, '', 24, PAL.text);
  sweet(ctx, 'plate', 30, -176, 420, 40, 40);

  // The rabbit throws a mochi over the menu now and then.
  const air = new Look(ctx, 'mochi_air', 30, [[0, 0, circle(13, PAL.mochiShade)], [0, 1, circle(12, PAL.mochi)], [-4, 2, circle(1.6, PAL.ink)], [4, 2, circle(1.6, PAL.ink)]]);
  const sparks = fx(ctx, { layer: 31 });
  let t = 0, fly = -1, wait = 1.5, v = { x: 300, y: 500 }, shown = -1;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      if (fly >= 0) {
        fly += dt;
        const p = flight(v, fly);
        air.place(p.x, p.y, -fly * 400);
        if (p.y < GRASS + 8) { sparks.burst(EFFECT.flour, p.x, p.y); fly = -1; wait = ctx.random.range(1.6, 3.6); }
      } else {
        const r = thrower.rest;
        air.place(r.x, r.y);
        wait -= dt;
        if (wait <= 0) { v = launch({ x: ctx.random.range(60, 420), y: GRASS, high: true }) ?? v; fly = 0; thrower.throwNow(); }
      }
      thrower.step(dt);
      title.y = 192 + Math.sin(t * 1.5) * 4;
      if (menu.current !== shown) {
        shown = menu.current;
        name.setText(`${NAMES[shown][lang]}    ${TEXT.best[lang]} ${ctx.content.best(SET, shown)}`);
      }
      wall(dt);
      menu.step(dt);
    },
  });
  wall(0);
}

// ───────── Result ─────────

function enterResult(ctx: Ctx, raw?: unknown): void {
  const r = raw as ResultData, lang = langOf(ctx), theme = themeOf(r.level), wall = backdrop(ctx, theme), sparks = fx(ctx, { layer: 24 }), thrower = new Thrower(ctx);
  const last = r.level === ctx.content.count(SET) - 1, mochi = mochiOf(ctx, r.level), progress = loadProgress(ctx), newBest = r.score > ctx.content.best(SET, r.level);
  thrower.cheer = true;
  progress.used[r.level] = progress.used[r.level] ? Math.min(progress.used[r.level], r.used) : r.used;
  ctx.save.set(SAVE, progress);
  ctx.platform.event('level_end', { level: r.level + 1, score: r.score, time: Math.round(r.time), mochi: r.used });
  // The platform opens what comes next and adds up the best result of every level for the ranking.
  const told = ctx.content.result(SET, r.level, { won: true, score: r.score });
  ctx.audio.music(THEMES[theme].song, { volume: 0.42 });

  sweet(ctx, 'panel', 0, 108, 620, 266, 49);
  const head = label(ctx, 0, 196, TEXT.won[lang], 40, PAL.gold);
  head.scaleX = head.scaleY = 0.4;
  void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
  const count = label(ctx, 0, 140, '0', 54, PAL.text, 60, { font: 'num' });
  for (let k = 0; k < mochi; k++) {
    const x = (k - (mochi - 1) / 2) * 46;
    bead(ctx, x, 84, 53, false, 1.6);
    if (k < mochi - r.used + 1) ctx.time.after(0.7 + k * 0.22, () => { for (const a of bead(ctx, x, 84, 54, true, 1.6)) { a.scaleX = a.scaleY = 0.3; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); } hear(ctx, 'stick', { volume: 0.5 }); });
  }
  label(ctx, 0, 40, `${TEXT.used[lang]} ${r.used} / ${mochi}    ${TEXT.tries[lang]} ${r.rolls}`, 19, PAL.dim);
  const note = last ? TEXT.ending : newBest ? TEXT.newBest : null;
  if (note) label(ctx, 0, 8, note[lang], 19, PAL.gold);

  let leaving = false;
  /** Leave through the platform's ad break: this is the natural pause of the game. */
  const leave = (scene: string, level: number): void => {
    if (leaving) return;
    leaving = true;
    void Promise.all([ctx.platform.ads.break(), told]).then(() => { if (scene === 'play') start(ctx, level); else ctx.goto(scene, { level }); });
  };
  const items: Pick<MenuItem, 'text' | 'primary' | 'onPick'>[] = [];
  if (!last) items.push({ text: TEXT.next[lang], primary: true, onPick: () => leave('play', r.level + 1) });
  items.push({ text: TEXT.again[lang], primary: last, onPick: () => leave('play', r.level) });
  items.push({ text: TEXT.rank[lang], onPick: () => { ctx.platform.rank.show(); menu.again(); } });
  items.push({ text: TEXT.toTitle[lang], onPick: () => leave('title', r.level) });
  const menu: Menu = new Menu(ctx, items.map((it, i) => ({ ...it, x: (i - (items.length - 1) / 2) * 186, y: -66, w: 170, h: 62 })), 0, 99);

  const ball = riceBall(ctx, 20);
  let t = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      count.setText(String(Math.round(r.score * clamp((t - 0.2) / 0.9, 0, 1))));
      if (ctx.random.chance(dt * 3)) sparks.burst('confetti', ctx.random.range(-440, 440), ctx.random.range(-60, 200), { amount: 0.5, scale: 0.8 });
      ball.place(Math.sin(t * 0.8) * 300, GRASS + 14 + Math.abs(Math.sin(t * 5)) * 22, (-Math.sin(t * 0.8) * 300 * 180) / Math.PI / 15);
      thrower.step(dt);
      wall(dt);
      menu.step(dt);
    },
  });
  wall(0);
}

// ───────── Play ─────────

const DOTS = 26;

function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = raw as PlayData, lang = langOf(ctx), level = data.plan, theme = themeOf(data.level);
  const wall = backdrop(ctx, theme), thrower = new Thrower(ctx), sparks = fx(ctx, { layer: 30 }), box = lunchBox(ctx, level.goal.x, level.goal.y);
  const fresh = !data.aims;
  let rolls = data.rolls ?? 0, hints = data.hints ?? 0, quiet = true, over = 0, lid = 0, wobble = 0;
  if (fresh) ctx.audio.music(THEMES[theme].song, { volume: 0.42 });
  if (fresh) ctx.platform.event('level_start', { level: data.level + 1 });

  /** Seconds since a mochi landed, how hard the ball was last squeezed, and how far a piece still rocks from a hit. Only for the eye. */
  const ages = new Map<Thing, number>(), rock = new Map<Thing, number>();
  let clock = 0, squeeze = 0, crumbs = 0, wake = 0, gleam = 1;

  // ── The field and its looks ──
  const looks = new Map<Thing, Look>();
  const field = new Field(level, {
    physics: physics(ctx, { gravity: { x: 0, y: -GRAVITY } }),
    spawn: (look, _piece, x, y, angle) => { const a = ctx.world.spawn({ x, y, tags: [look] }); a.angle = angle; return a; },
    on: (what, x, y, power) => { if (!quiet) react(what, x, y, power); },
  });
  const ballLook = riceBall(ctx, 18);
  const ropes = field.things.flatMap((th, i) => (th.piece?.rope ? [{ a: field.things[i - (th.piece.back ?? 1)], b: th, line: put(ctx, 0, 0, 11.5, rect(100, 2.5, PAL.rope)) }] : []));
  for (const th of field.things) if (th.piece?.pin) put(ctx, th.piece.pin.x, th.piece.pin.y, 12.9, circle(6, PAL.iron));

  /** Threads of mochi from a landed one to everything it holds. */
  const dress = (m: Thing): Look => {
    const look = lookOf(ctx, m), a = (-m.actor.angle * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
    for (const o of m.holds) {
      const { d, nx, ny } = surface(o, m.actor);
      if (d < 5) continue;
      const len = d + 10, mx = (-nx * len) / 2, my = (-ny * len) / 2;
      look.add([mx * c - my * s, mx * s + my * c, rect(len, 11, PAL.mochi, 5), (Math.atan2(ny, nx) * 180) / Math.PI - m.actor.angle]);
    }
    return look;
  };
  const place = (): void => {
    for (const th of field.things) {
      let look = looks.get(th);
      if (!look) { look = th.look === 'mochi' ? dress(th) : lookOf(ctx, th); looks.set(th, look); }
      let angle = th.actor.angle, sx = 1, sy = 1;
      const age = ages.get(th), swing = rock.get(th);
      // A landed mochi quivers like jelly, what it hit rocks a little, lanterns sway while they wait.
      if (age !== undefined) { const q = Math.exp(-5 * age) * Math.cos(age * 17) * 0.3; sx = 1 + q; sy = 1 - q; }
      if (swing) angle += Math.sin(swing * 13) * swing * 2.2;
      if (th.look === 'lantern') { const q = Math.sin(clock * 1.8 + th.actor.x) * 0.02; sx = 1 + q; sy = 1 - q; if (field.phase === 'plan') angle += Math.sin(clock * 1.2 + th.actor.x * 0.05) * 3; }
      look.place(th.actor.x, th.actor.y, angle, sx, sy);
    }
    const b = field.ball.actor;
    // Waiting, the rice ball rocks to and fro; rolling, it gives a little at every knock.
    const q = squeeze * 0.22 + (field.phase === 'plan' ? Math.sin(clock * 3) * 0.02 : 0);
    ballLook.place(b.x, b.y - (field.phase === 'plan' ? q * 14 : 0), b.angle + (field.phase === 'plan' ? Math.sin(clock * 1.5) * 7 : 0), 1 + q, 1 - q);
    for (const r of ropes) {
      const dx = r.b.actor.x - r.a.actor.x, dy = r.b.actor.y - r.a.actor.y;
      r.line.x = r.a.actor.x + dx / 2;
      r.line.y = r.a.actor.y + dy / 2;
      r.line.angle = (Math.atan2(dy, dx) * 180) / Math.PI;
      r.line.scaleX = Math.hypot(dx, dy) / 100;
    }
  };
  for (const a of data.aims ?? []) field.place(a);
  quiet = false;

  // ── Aim ──
  const aim: Aim = { x: 60, y: 60, high: true };
  if (data.aims?.length) Object.assign(aim, data.aims[data.aims.length - 1]);
  let land: Landing | null = null, dirty = true;
  const dots = Array.from({ length: DOTS }, (_, i) => put(ctx, 0, 0, 25, circle(4.2 - i * 0.07, PAL.white)));
  const ring = put(ctx, 0, 0, 24, circle(27, PAL.white)), core = put(ctx, 0, 0, 24.1, circle(12, PAL.mochi));
  const cross = [put(ctx, 0, 0, 26, rect(22, 3, PAL.accent, 1)), put(ctx, 0, 0, 26, rect(3, 22, PAL.accent, 1))];
  const waiting = new Look(ctx, 'mochi_air', 7.3, [[0, 0, circle(13, PAL.mochiShade)], [0, 1, circle(12, PAL.mochi)], [-4, 2, circle(1.6, PAL.ink)], [4, 2, circle(1.6, PAL.ink)]]);
  const air = new Look(ctx, 'mochi_air', 28, [[0, 0, circle(14, PAL.mochiShade)], [0, 1, circle(13, PAL.mochi)], [-4, 2, circle(1.7, PAL.ink)], [4, 2, circle(1.7, PAL.ink)]]);
  const showAim = (time: number): void => {
    const on = field.phase === 'plan' && !field.flying && field.left > 0;
    if (on && dirty) {
      dirty = false;
      const v = launch(aim);
      land = v && field.landing(v);
      const end = land ? land.t : 1.5;
      dots.forEach((d, i) => { const p = v ? flight(v, (end * (i + 0.6)) / DOTS) : HAND; d.x = p.x; d.y = p.y; });
      far.visible = !v;
    }
    const v = launch(aim);
    dots.forEach((d, i) => { d.visible = on && !!v; d.alpha = 0.45 + 0.4 * Math.sin(time * 9 - i * 0.7); });
    ring.visible = core.visible = on && !!land;
    if (land) {
      // The ring turns golden when the mochi will hold more than one thing.
      ring.x = core.x = land.x; ring.y = core.y = land.y;
      gold.x = land.x; gold.y = land.y;
      ring.scaleX = ring.scaleY = 1 + Math.sin(time * 5) * 0.06;
      ring.alpha = 0.35; core.alpha = 0.75;
    }
    gold.visible = on && !!land && land.near.length > 0;
    gold.alpha = 0.55 + 0.2 * Math.sin(time * 5);
    for (const c of cross) { c.visible = on; c.x = aim.x; c.y = aim.y; }
    if (!on) far.visible = false;
  };
  const gold = put(ctx, 0, 0, 24.05, circle(25, PAL.gold));
  const far = label(ctx, 0, 196, TEXT.far[lang], 22, PAL.accent, 45);
  far.visible = false;

  // ── Buttons and counters ──
  interface Btn { back: Actor; text: Actor; on: () => boolean }
  const buttons: Btn[] = [];
  const button = (x: number, w: number, text: string, style: string, on: () => boolean, act: () => void, y = GRASS - 9): Btn => {
    const b: Btn = { back: sweet(ctx, style, x, y, w, 46, 41), text: label(ctx, x, y + 2, text, 20, PAL.text, 42), on };
    b.back.onTap(() => { if (!on()) return; act(); b.back.scaleX = 0.94; b.back.scaleY = 0.88; void b.back.tween({ scaleX: 1, scaleY: 1 }, 0.12); });
    buttons.push(b);
    return b;
  };
  const planning = (): boolean => field.phase === 'plan' && !field.flying;
  const doToss = (): void => {
    if (!planning()) return;
    if (field.left <= 0) { say(0, 150, TEXT.empty[lang], PAL.text); return; }
    if (field.toss({ ...aim })) thrower.throwNow();
    else hear(ctx, 'undo', { volume: 0.4 });
  };
  const doArc = (): void => { aim.high = !aim.high; dirty = true; arc.text.setText(aim.high ? TEXT.high[lang] : TEXT.low[lang]); hear(ctx, 'move', { volume: 0.6 }); };
  const doUndo = (): void => {
    const m = field.undo();
    if (!m) return;
    looks.get(m)?.kill();
    ages.delete(m);
    sparks.burst(EFFECT.flour, m.actor.x, m.actor.y);
    looks.delete(m);
    dirty = true;
    hear(ctx, 'undo');
  };
  let hurry = false;
  /** Asked for while a mochi is still in the air, it starts when that one has landed. */
  const doGo = (): void => { hurry = field.flying !== null; if (field.go()) { rolls++; roll.text.setText(TEXT.stop[lang]); } };
  const back = (): void => ctx.goto('play', { level: data.level, plan: level, aims: field.aims.map((a) => ({ ...a })), rolls, hints } satisfies PlayData);
  button(-396, 128, TEXT.toss[lang], 'main', () => planning() && field.left > 0, doToss);
  const arc = button(-272, 100, aim.high ? TEXT.high[lang] : TEXT.low[lang], 'side', () => planning() && field.left > 0, doArc);
  button(-164, 100, TEXT.undo[lang], 'side', () => planning() && field.aims.length > 0, doUndo);
  // One button for both, since a hidden button would still take the taps of the one behind it.
  const roll = button(388, 150, TEXT.go[lang], 'go', () => field.phase === 'plan' || field.phase === 'roll', () => (field.phase === 'roll' ? back() : doGo()));
  // After two failed rolls a hint may be asked for; each one shows the next throw of a plan that works.
  const hintButton = button(-56, 100, TEXT.hint[lang], 'hint', () => planning() && rolls >= 2 && hints < level.aims.length, () => { hints++; hear(ctx, 'hint'); showHints(); });
  const marks: Actor[] = [];
  const showHints = (): void => {
    for (const a of marks) a.kill();
    marks.length = 0;
    level.aims.slice(0, hints).forEach((h, i) => {
      marks.push(put(ctx, h.x, h.y, 23, circle(20, '#ffd16688')), put(ctx, h.x, h.y, 23.1, circle(14, PAL.panel)), label(ctx, h.x, h.y, String(i + 1), 18, PAL.gold, 23.2));
    });
  };
  showHints();

  const TOP = H / 2 - 28;
  sweet(ctx, 'plate', -W / 2 + 92, TOP, 164, 42, 40);
  const slots = Array.from({ length: level.mochi }, (_, i) => { const x = -W / 2 + 34 + i * 28; bead(ctx, x, TOP, 41, false, 1.1); return bead(ctx, x, TOP, 41.5, true, 1.1); });
  const name = `${data.level + 1}  ${NAMES[data.level][lang]}`;
  sweet(ctx, 'plate', 296, TOP, 248, 42, 40);
  label(ctx, 296, TOP, name, 20, PAL.text, 41);
  const pause = sweet(ctx, 'round', W / 2 - 34, TOP, 44, 44, 41);
  put(ctx, W / 2 - 40, TOP, 42, rect(5, 16, PAL.text, 2));
  put(ctx, W / 2 - 28, TOP, 42, rect(5, 16, PAL.text, 2));
  const halt = (): void => {
    void ctx.ui.dialog({ title: TEXT.paused[lang], text: name, buttons: [TEXT.resume[lang], TEXT.clear[lang], TEXT.toTitle[lang]], back: 0 }).then((i) => {
      if (i === 1) ctx.goto('play', { level: data.level, plan: level, aims: [], rolls, hints } satisfies PlayData);
      if (i === 2) ctx.goto('title', { level: data.level });
    });
  };
  pause.onTap(halt);
  const tip = TIPS[data.level];
  const tipActors = tip && fresh ? [sweet(ctx, 'plate', 0, GRASS + 34, Math.min(920, 60 + tip[lang].length * (lang === 'en' ? 10.4 : 19.5)), 38, 40), label(ctx, 0, GRASS + 34, tip[lang], 18, PAL.text, 41)] : [];

  const say = (x: number, y: number, text: string, color: string, size = 24): void => {
    const a = label(ctx, x, y, text, size, color, 46), plate = sweet(ctx, 'plate', x, y, text.length * size * (lang === 'en' ? 0.6 : 1) + 48, size + 22, 45.9);
    ctx.time.after(1.3, () => { void a.tween({ alpha: 0 }, 0.3).then(() => a.kill()); void plate.tween({ alpha: 0 }, 0.3).then(() => plate.kill()); });
  };

  let lastBump = -1;
  function react(what: string, x: number, y: number, power: number): void {
    if (what === 'throw') hear(ctx, 'throw');
    else if (what === 'stick' || what === 'glue') {
      hear(ctx, what);
      sparks.burst(what === 'glue' ? EFFECT.glue : EFFECT.flour, x, y);
      const m = field.things[field.things.length - 1];
      if (field.phase === 'plan' && m.look === 'mochi') { ages.set(m, 0); for (const o of m.holds) if (!o.fixed) rock.set(o, 1); }
      dirty = true;
    } else if (what === 'gone') dirty = true;
    else if (what === 'go') { hear(ctx, 'go'); hear(ctx, 'creak', { volume: 0.5 }); for (const a of tipActors) a.visible = false; }
    else if (what === 'bump') { if (clock - lastBump > 0.12 && power > 0.12) { lastBump = clock; squeeze = Math.max(squeeze, power); hear(ctx, 'bump', { volume: power * 0.7 }); if (power > 0.25) sparks.burst(EFFECT.knock, x, y - 10, { amount: 0.5 + power }); } }
    else if (what === 'won') {
      over = 1.5; lid = 0.01; thrower.cheer = true;
      ctx.audio.music(null);
      hear(ctx, 'win');
      sparks.burst('win', x, y);
    } else if (what === 'lost') {
      over = 1.5;
      hear(ctx, 'fail');
      thrower.sad = true;
      if (y < GRASS + 40) sparks.burst(EFFECT.tumble, x, Math.max(y - 10, GRASS));
      say(0, 60, TEXT.lost[lang], PAL.gold);
      ctx.platform.event('missed', { level: data.level + 1, mochi: field.aims.length });
    }
  }

  // ── Every frame ──
  let grab: { x: number; y: number; ax: number; ay: number; moved: number; time: number; near: boolean } | null = null;
  const steer = (dt: number): void => {
    const p = ctx.input.pointer, s = ctx.input.stick('aim');
    if (s.x || s.y) {
      wobble = Math.min(1, wobble + dt * 1.6);
      const speed = 60 + wobble * 340;
      aim.x += s.x * speed * dt;
      aim.y += s.y * speed * dt;
      dirty = true;
    } else wobble = 0;
    // Press anywhere to move the cross there; press on the cross to drag it without covering it, or tap it to throw.
    const onPanel = p.y > TOP - 24 && (p.x < -300 || p.x > 170);
    if (p.pressed && p.y > GRASS + 16 && !onPanel) {
      const near = Math.hypot(p.x - aim.x, p.y - aim.y) < 46;
      if (!near) { aim.x = p.x; aim.y = p.y; dirty = true; }
      grab = { x: p.x, y: p.y, ax: aim.x, ay: aim.y, moved: 0, time: clock, near };
    }
    if (grab && p.down) {
      const dx = p.x - grab.x, dy = p.y - grab.y;
      grab.moved = Math.max(grab.moved, Math.hypot(dx, dy));
      if (grab.moved > 4) { aim.x = grab.ax + dx; aim.y = grab.ay + dy; dirty = true; }
    } else if (grab) {
      if (grab.near && grab.moved <= 6 && clock - grab.time < 0.35) doToss();
      grab = null;
    }
    aim.x = clamp(aim.x, -380, W / 2 - 6);
    aim.y = clamp(aim.y, GRASS + 4, H / 2 - 20);
  };
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      clock += dt;
      if (ctx.input.pressed('pause')) halt();
      if (planning()) {
        steer(dt);
        if (ctx.input.pressed('toss')) doToss();
        if (ctx.input.pressed('arc')) doArc();
        if (ctx.input.pressed('undo')) doUndo();
        if (ctx.input.pressed('go')) doGo();
      } else {
        grab = null;
        if (field.phase === 'plan' && ctx.input.pressed('go')) hurry = true;
        if (field.phase === 'roll' && field.rolling > 0.3 && ctx.input.pressed('undo')) back();
      }
      field.update(dt);
      for (const [m, a] of ages) ages.set(m, a + dt);
      for (const [o, a] of rock) if (a > 0) rock.set(o, Math.max(0, a - dt * 2)); else rock.delete(o);
      squeeze *= Math.exp(-9 * dt);
      const roller = field.ball.actor, pace = field.ball.body ? Math.hypot(field.ball.body.vx, field.ball.body.vy) : 0;
      if (field.phase === 'roll' && pace > 60 && (crumbs -= dt) <= 0) { crumbs = 0.09; sparks.burst(EFFECT.grain, roller.x, roller.y - 8); }
      if (field.flying && (wake -= dt) <= 0) { wake = 0.022; sparks.burst(EFFECT.wake, field.flying.actor.x, field.flying.actor.y); }
      if ((gleam -= dt) <= 0) { gleam = 0.9; if (field.phase !== 'lost') sparks.burst(EFFECT.wish, level.goal.x, level.goal.y + 34); }
      if (ctx.random.chance(dt * 1.1)) sparks.burst(EFFECT.seed, ctx.random.range(-200, W / 2 + 60), ctx.random.range(0, H / 2));
      if (theme === 1 && ctx.random.chance(dt * 1.6)) sparks.burst(EFFECT.glow, ctx.random.range(-W / 2, W / 2), ctx.random.range(GRASS, GRASS + 170));
      thrower.aim = field.phase === 'plan' ? clamp((aim.high ? 0.5 : -0.5) + aim.y / 420, -1, 1) : 0;
      if (hurry && !field.flying) doGo();
      place();
      const f = field.flying, rest = thrower.rest;
      air.visible = !!f;
      if (f) air.place(f.actor.x, f.actor.y, f.actor.angle);
      waiting.visible = field.left > 0 && !f;
      waiting.place(rest.x, rest.y);
      showAim(clock);
      for (const b of buttons) { const on = b.on(); b.back.alpha = on ? 1 : 0.35; b.text.alpha = on ? 1 : 0.5; }
      for (const a of [hintButton.back, hintButton.text]) a.visible = rolls >= 2 && hints < level.aims.length && field.phase === 'plan';
      slots.forEach((s, i) => { for (const a of s) a.visible = i < field.left; });
      ballLook.show('eye', clock % 3.1 > 0.12);
      thrower.step(dt);
      if (lid > 0) { lid = Math.min(1, lid + dt * 1.6); box.lid(lid); }
      if (over > 0) {
        over -= dt;
        if (over <= 0) {
          if (field.phase === 'won') {
            const used = Math.max(1, field.aims.length), score = 1000 + (level.mochi - used) * 500 + Math.max(0, 5 - rolls) * 100;
            ctx.goto('result', { level: data.level, score, used, rolls, time: field.rolling } satisfies ResultData);
          } else back();
        }
      }
      wall(dt);
    },
  });
  place();
  showAim(0);
  wall(0);
}

/** Cut by tools/fonts.mjs to the characters used here; see fonts.json. */
/** `num`: the 0 of the Chinese font looks like a box. */
const FONTS = { num: 'fonts/sign.ttf', sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign-en.ttf', zh: 'fonts/sign-zh.ttf' } };

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { fonts: FONTS, images: IMAGES, sounds: SOUNDS, music: MUSIC },
  actions: {
    aim: { kind: 'stick', label: 'Aim', keys: 'both' },
    toss: { kind: 'button', label: 'Throw', keys: ['Space'] },
    arc: { kind: 'button', label: 'High / low', keys: ['KeyX', 'KeyQ'] },
    undo: { kind: 'button', label: 'Undo', keys: ['KeyZ', 'Backspace'] },
    go: { kind: 'button', label: 'Roll', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    // Everything is tapped directly, so the touch pads would only cover it.
    title: { enter: enterTitle, controls: 'none' },
    play: { enter: enterPlay, controls: 'none' },
    result: { enter: enterResult, controls: 'none' },
  },
});
