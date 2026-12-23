// One night, for one hero or for two: who stands where, what the yokai do, how it is fought and how it ends.
//
// Everything on the field is pooled: actors are created once, then hidden and reused, and every kind has a hard cap.
// The night moves all actors and checks all contacts itself, so a menu freezes the field simply by not stepping it.
//
// Two heroes share one level but choose their own powers. At one device both are moved here and the camera stands
// farther off; over the network this page moves its own hero and link.ts says who decides what.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import type { Emitter } from '../../../engine/api/fx';
import type { Bar } from '../../../engine/api/skin';
import * as E from './effects';
import { Hero } from './hero';
import {
  BOSS_AT, BURN, clamp, clock, FEET, Figure, FIRE, fire, GATE_RUN, GILT, H, HIDDEN, HOP, hush, IMAGES, KIND_ORDER, KINDS, langOf, LAYER, makeDecor, Menu, MOMENTS, animate, OUT, PAL, PAUSE_AT,
  picture, placeDecor, Pool, REST, RUN_SECONDS, Score, SHADE, sfx, sk, STAGES, TALL, TEXT, tick, UPGRADES, W, WEAPONS, WELL_FULL, WIDE, wrap,
  type Bullet, type Decor, type Foe, type Gem, type Kind, type Lang, type Letters, type Outcome, type Shot, type Stand, type UpId, type Words,
} from './kit';
import type { Event, Link, Told } from './link';
import { around, behind, blocks, layYard, ONE, placeYard, slide, TWO, type Prop } from './yard';

/** How much more comes for two: time between new yokai, how many at once, their health, that of the great ones, and the souls for a level. */
const MANY = { every: 0.6, cap: 1.6, hp: 1.3, elite: 1.5, boss: 1.9, need: 1.75 };
/** How far two may be apart, at one device and over the network. */
const ROPE = { near: { x: 540, y: 850 }, far: { x: 500, y: 840 } };
/** Standing this close for so many seconds helps the other up. */
const HELP_REACH = 74, HELP_SECONDS = 3;
/** Seconds to choose a power while somebody waits at another machine. */
const CHOICE = 15;
const KIND_LIST = Object.keys(KINDS) as Kind[], UP_LIST = Object.keys(UPGRADES) as UpId[];
const tenth = (v: number): number => Math.round(v * 10) / 10;
/** What both pages know of a yokai, also when it is no longer on the field of one of them. */
interface Known { hp: number; kind: Kind; elite: boolean; dead: boolean; f: Foe | null }
/** Why the field stands still for somebody at another machine, too. */
type Held = '' | 'soon' | 'where' | 'down' | 'lost' | 'level' | 'rest' | 'other' | 'partner';

/** The same numbers on both pages. */
function dice(seed: number): { range(a: number, b: number): number; shuffle<T>(list: T[]): T[] } {
  const next = (): number => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return {
    range: (a, b) => a + next() * (b - a),
    shuffle: (list) => { const l = list.slice(); for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; },
  };
}

export class Run {
  private t: Words;
  private lang: Lang;
  private mode: 'play' | 'menu' | 'dying' | 'over' = 'play';
  private menus: Menu[] = [];
  private time = 0;
  private freeze = 0;

  readonly two: boolean;
  /** The hero of this page; at one device the first one. */
  private me: Hero;
  private heroes: Hero[];
  /** One pixel of the usual view is so many here: 1.25 when two share the picture. */
  private k: number;
  private revived = false;

  private level = 1;
  private xp = 0;
  /** How many lights were gathered quickly one after the other: their sounds climb. */
  private chain = 0;
  private chainAt = -9;
  private queued = 0;
  private kills = 0;
  private rest: Actor[] = [];
  private bossDown = false;
  private music: Score;

  private foes: Record<Kind, Pool<Foe>>;
  private live: Foe[] = [];
  private shots: Pool<Shot>;
  private bullets: Pool<Bullet>;
  private gems: Record<'gem' | 'gemBig' | 'peach', Pool<Gem>>;
  private ground: { a: Actor; x: number; y: number }[] = [];
  private dark: Actor;
  private red: Actor;
  private flies: Emitter;
  private gloom: Emitter | null = null;
  private decor: Decor[];
  private stands: Stand[] = [];
  private things: Prop[];
  private fading: Foe[] = [];
  private hintLeft = true;
  private charge: Actor;
  /** Shows at the edge of the picture where the partner is. */
  private marker: Actor[] = [];

  private spawnTimer = 0.6;
  private moment = 0;
  private nextId = 1;
  private hintStep = 0;
  private hintTime = 0;
  private moved = 0;

  /** Everything fixed to the screen, with its place measured from the middle. */
  private hud: { a: Actor; dx: number; dy: number }[] = [];
  private timeText: Actor;
  private levelText: Actor;
  private killText: Actor;
  private banner: Actor;
  private bannerPlate: Actor;
  private bannerLeft = 0;
  private xpBar: Bar;
  private bossBar: Bar;
  private bossFrame: Actor;
  private bossName: Actor;
  private shownSecond = -1;

  // For two only.
  private records = new Map<number, Known>();
  private picked = new Set<number>();
  /** How many levels have been handed out, and who still has to choose. */
  private opened = 0;
  private choosing = new Set<number>();
  private limit = 0;
  private asked = 0;
  private resting = -1;
  private held: Held = '';
  private wondering = 0;
  private fallen = 0;
  private turnOf = 0;
  private clockTo = 0;
  private hpDue = 2;
  private done = false;
  private lastCount = 0;

  constructor(private ctx: Ctx, two: boolean, private link: Link | null) {
    this.two = two;
    this.lang = langOf(ctx);
    this.t = TEXT[this.lang];
    const w = ctx.world, k = (this.k = two && !link ? 1.25 : 1), me = link ? link.me : 0;
    ctx.camera.zoom = 1 / k;
    for (let i = 0; i < 12; i++) this.ground.push({ a: w.spawn({ x: 0, y: 0, ...picture('ground', 1.004), layer: LAYER.ground }), x: (i % 3) * 512, y: Math.floor(i / 3) * 512 });
    this.decor = makeDecor(ctx, two ? WIDE : 1);
    this.things = two ? layYard(link ? dice(link.round.seed) : ctx.random, TWO) : layYard(ctx.random);
    for (const p of this.things) this.stands.push(this.stand(p));
    this.dark = w.spawn({ x: 0, y: 0, ...picture('dark', k), layer: LAYER.dark });
    this.red = w.spawn({ x: 0, y: 0, ...picture('red', k), layer: LAYER.dark + 0.1 });
    this.red.alpha = 0;
    this.flies = fire.emitter(E.FIREFLIES, { x: 0, y: 0, rate: 5, layer: LAYER.dark + 0.5 });
    this.heroes = (two ? [0, 1] : [0]).map((i) => new Hero(ctx, i, !link || i === me));
    this.me = this.heroes[me];
    if (two) this.heroes.forEach((h, i) => { h.x = i ? 44 : -44; h.flip = i ? -1 : 1; });
    if (link) { ctx.camera.x = this.me.x; this.marker = [w.spawn({ x: HIDDEN, y: 0, ...picture('w-enso', 0.62), layer: LAYER.hud }), w.spawn({ x: HIDDEN, y: 0, ...picture(me ? 'heroBody' : 'heroBody2', 0.72), layer: LAYER.hud + 1 })]; }
    this.charge = w.spawn({ x: HIDDEN, y: 0, ...picture('stroke-red'), layer: LAYER.warn });
    this.charge.visible = false;

    const many = (n: number): number => (two && n > 1 ? Math.ceil(n * MANY.cap) + 4 : n);
    const foe = (kind: Kind) => new Pool<Foe>(many(KINDS[kind].cap), () => ({
      on: false, id: 0, kind, fig: new Figure(ctx, kind, LAYER.prop + 1 + KIND_ORDER[kind] * 0.5, 'foe'), x: 0, y: 0, vx: 0, vy: 0, kx: 0, ky: 0,
      hp: 1, full: 1, size: 1, r: 1, age: 0, punch: 0, act: 0, step: 0, orb: 0, slow: false, flip: 1, elite: false,
      shade: w.spawn({ x: HIDDEN, y: 0, ...picture('shadow'), layer: LAYER.shadow }), out: 0, well: null,
      to: 0, look: 0, ex: 0, ey: 0, born: 0, orb2: 0, turn: 0,
    }));
    this.foes = { lantern: foe('lantern'), wisp: foe('wisp'), umbrella: foe('umbrella'), wall: foe('wall'), crow: foe('crow'), ink: foe('ink'), boss: foe('boss') };
    this.shots = new Pool<Shot>(two ? 60 : 36, () => ({ on: false, by: 0, fig: new Figure(ctx, 'shot', LAYER.shot), x: 0, y: 0, vx: 0, vy: 0, angle: 0, life: 0, age: 0, pierce: 0, hit: [] }));
    this.bullets = new Pool<Bullet>(44, () => ({ on: false, fig: new Figure(ctx, 'bullet', LAYER.shot + 1, 'bullet'), x: 0, y: 0, vx: 0, vy: 0, life: 0 }));
    const gem = (kind: Gem['kind'], cap: number) => new Pool<Gem>(many(cap), () => ({ on: false, key: 0, fig: new Figure(ctx, kind, LAYER.gem, 'gem'), kind, x: 0, y: 0, value: 1, pull: 0, age: 0 }));
    this.gems = { gem: gem('gem', 50), gemBig: gem('gemBig', 8), peach: gem('peach', 4) };

    const pin = (a: Actor, dx: number, dy: number): Actor => { if (k !== 1) a.scaleX = a.scaleY = k; this.hud.push({ a, dx: dx * k, dy: dy * k }); return a; };
    const board = (dx: number, dy: number, width: number, height: number): void => { pin(sk.panel({ x: 0, y: 0, width, height, style: 'plaque', layer: LAYER.hud }), dx, dy); };
    const word = (dx: number, dy: number, text: string, size: number, color: Color, more: Letters = {}): Actor => pin(w.spawn({ x: 0, y: 0, text: { text, size, color, align: 'center', font: 'text', shadow: SHADE, ...more }, layer: LAYER.hud + 2 }), dx, dy);
    const top = Math.min(ctx.screen.height, H * 1.2) / 2;
    // A bar lies inside its gold frame, clear of the ornaments at both ends.
    const frame = (dy: number, width: number, height: number): Actor => pin(sk.panel({ x: 0, y: 0, width, height, style: 'frame', layer: LAYER.hud }), 0, dy);
    frame(top - 17, W - 16, 24);
    this.xpBar = sk.bar({ x: 0, y: 0, width: W - 58, height: 13, value: 0, layer: LAYER.hud + 1 });
    pin(this.xpBar.actor, 0, top - 17);
    board(-W / 2 + 66, top - 56, 116, 46);
    board(W / 2 - 92, top - 56, 168, 46);
    board(0, top - 72, 158, 78);
    this.levelText = word(-W / 2 + 66, top - 56, this.t.level + ' 1', 25, PAL.gold);
    this.killText = word(W / 2 - 92, top - 56, this.t.kills + ' 0', 24, PAL.text);
    this.timeText = word(0, top - 60, clock(RUN_SECONDS), 40, PAL.text, { gradient: ['#ffffff', '#ffdf9a'] });
    word(0, top - 93, this.t.dawnIn, 19, '#e6d9b8');
    this.bossFrame = frame(top - 156, 440, 28);
    this.bossBar = sk.bar({ x: 0, y: 0, width: 394, height: 16, value: 1, color: '#b06cf0', layer: LAYER.hud + 1 });
    pin(this.bossBar.actor, 0, top - 156);
    this.bossName = word(0, top - 130, this.t.bossName, 25, PAL.text, { font: 'brush', gradient: ['#ffffff', '#cda6ff'], outline: { color: '#180c30', width: 4 } });
    this.showBoss(false);
    this.bannerPlate = pin(w.spawn({ x: 0, y: 0, ...picture('stroke-ink'), layer: LAYER.hud }), 0, 268);
    this.bannerPlate.alpha = 0.9;
    this.banner = word(0, 268, ' ', 27, PAL.gold, { gradient: ['#fff6cf', '#f0bf5c'] });
    ctx.platform.event('level_start');
    this.music = new Score(ctx);
    this.hint(this.byDevice(two && !link ? this.t.twoHint : this.t.hintMove), 60);
    this.rest = ctx.input.device === 'touch' ? [pin(sk.panel({ x: 0, y: 0, width: 84, height: 74, style: 'plaque', layer: LAYER.hud }), PAUSE_AT.x, PAUSE_AT.y), ...[-9, 9].map((d) => pin(w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 8, height: 26, color: PAL.gold }, layer: LAYER.hud + 1 }), PAUSE_AT.x + d, PAUSE_AT.y))] : [];
    if (link) this.connect(link);
  }

  /** A text may hold three: for a finger | for keys | for a gamepad. */
  private byDevice(text: string): string { return text.split('|')[['touch', 'keys', 'pad'].indexOf(this.ctx.input.device)]; }

  // ───── derived numbers ─────

  private get need(): number { return Math.round((3 + Math.floor(this.level * 2.2 + this.level * this.level * 0.18)) * (this.two ? MANY.need : 1)); }
  private get score(): number { return this.kills * 10 + Math.floor(this.time) * 10 + (this.bossDown ? 3000 : 0); }
  /** Two are in the night right now. A partner who has left no longer makes it harder. */
  private get pair(): boolean { return this.two && this.heroes.every((h) => !h.gone && !h.asleep); }
  private get lead(): boolean { return !this.link || this.link.lead; }
  private other(h: Hero): Hero { return this.heroes[1 - h.seat]; }
  /** The middle between two; both pages lay the yard around it. */
  private middle(): { x: number; y: number } {
    const [a, b] = this.heroes;
    if (a.gone) return b;
    return b.gone ? a : { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
  }
  private weakest(): Hero { return this.heroes.reduce((a, b) => (b.mine && b.stands && (!a.mine || !a.stands || b.hp / b.maxHp < a.hp / a.maxHp) ? b : a)); }
  private newId(): number { return this.nextId++ + this.me.seat * 1e5; }

  /** The pause button for fingers, in the bottom right corner. True when it was just pressed. */
  private rested(): boolean {
    const { camera } = this.ctx, { k } = this;
    return this.rest.length > 0 && this.ctx.input.pointers.some((p) => p.pressed && Math.hypot(p.x - camera.x - PAUSE_AT.x * k, p.y - camera.y - PAUSE_AT.y * k) < 56 * k);
  }

  private hint(text: string, seconds: number): void { this.banner.setText(text); this.banner.scaleX = this.banner.scaleY = this.k * Math.min(1, 425 / Math.max(1, this.banner.width)); this.showBanner(true); this.bannerLeft = seconds; }
  private showBanner(on: boolean): void { this.banner.visible = this.bannerPlate.visible = on; }

  // ───── frame ─────

  update(dt: number): void {
    tick(dt);
    if (this.mode !== 'over' && this.mode !== 'dying') this.music.update(this.time >= BOSS_AT && !this.bossDown ? 'battle' : (['night1', 'night2', 'night3', 'night4'] as const)[Math.min(3, Math.floor(this.time / 60))]);
    if (this.link) this.link.after(dt, () => this.tell());
    if (this.mode === 'menu') { for (const m of this.menus) m.update(dt); return; }
    if (this.mode === 'over') return;
    if (this.freeze > 0) { this.freeze -= dt; return; }
    if (this.mode === 'dying') return;
    if (this.link && this.hold(dt)) return;
    if (this.ctx.input.pressed('menu') || this.rested()) {
      if (!this.link) { this.openPause(); return; }
      this.link.tell('rest', 1);
    }

    this.time += dt;
    this.fingers();
    for (const h of this.heroes) { if (h.mine) this.steer(h, dt); else this.follow(h, dt); }
    this.hints(dt);
    if (this.two) this.mend(dt);
    this.tend(dt);
    if (this.lead) this.direct(dt);
    this.moveFoes(dt);
    for (const h of this.heroes) if (h.stands) this.fight(h, dt);
    this.moveShots(dt);
    this.moveBullets(dt);
    this.moveGems(dt);
    this.draw(dt);
    if (this.mode !== 'play') return;
    if (this.two) this.judge(dt);
    else if (this.time >= RUN_SECONDS) this.finish(true);
    else if (this.queued > 0) this.openLevelUp();
  }

  // ───── the heroes ─────

  /** Besides the engine's stick, dragging anywhere on the field works as a stick that starts under the finger. */
  private fingers(): void {
    const { input, camera } = this.ctx, { k } = this;
    // Measured before the camera moves in this frame.
    if (!this.two || this.link) {
      const h = this.me, p = input.pointer;
      h.tip.x = p.x - camera.x; h.tip.y = p.y - camera.y;
      if (p.pressed) h.pad = { ...h.tip };
      if (!p.down) h.pad = null;
      return;
    }
    for (const f of input.pointers) {
      const x = (f.x - camera.x) / k, y = (f.y - camera.y) / k;
      // The left half of the picture belongs to the first, the right half to the second.
      if (f.pressed) { const h = this.heroes[x < 0 ? 0 : 1]; if (!h.pad) { h.finger = f.id; h.pad = { x, y }; } }
      const h = this.heroes.find((q) => q.pad && q.finger === f.id);
      if (!h) continue;
      h.tip.x = x; h.tip.y = y;
      if (!f.down) h.pad = null;
    }
    for (const h of this.heroes) if (h.pad && !input.pointers.some((f) => f.id === h.finger)) h.pad = null;
  }

  private steer(h: Hero, dt: number): void {
    const { input } = this.ctx, a = input.stick('move'), b = input.stick('move2'), shared = this.two && !this.link;
    let ix = shared ? (h.seat ? b.x : a.x) : a.x + b.x, iy = shared ? (h.seat ? b.y : a.y) : a.y + b.y;
    if (h.pad) {
      let dx = h.tip.x - h.pad.x, dy = h.tip.y - h.pad.y;
      const len = Math.hypot(dx, dy);
      // The origin trails a finger that has gone too far, so reversing direction is instant.
      if (len > 62) { const k = 1 - 62 / len; h.pad.x += dx * k; h.pad.y += dy * k; dx -= dx * k; dy -= dy * k; }
      if (len > 8) { ix = dx / 46; iy = dy / 46; }
    }
    if (h.down) ix = iy = 0;
    const len = Math.hypot(ix, iy);
    if (len > 1) { ix /= len; iy /= len; }
    const k = 1 - Math.exp(-dt * 16);
    h.vx += (ix * h.speed - h.vx) * k;
    h.vy += (iy * h.speed - h.vy) * k;
    const before = h.y - FEET, x0 = h.x, y0 = h.y;
    // The feet are what bumps into things. A push from a hit slides along them too.
    const at = slide(this.things, h.x + h.vx * dt, before + h.vy * dt, 11, ix, iy, h.speed * dt, false);
    h.x = at.x; h.y = at.y + FEET;
    if (this.two) this.rope(h, x0, y0);
    this.gate(h, before, h.y - FEET);
    if (Math.abs(ix) > 0.15) h.flip = ix > 0 ? 1 : -1;
    h.walk += Math.hypot(h.vx, h.vy) * dt * 0.06;
    h.safe -= dt;
    if (len > 0.3) this.moved += dt;
  }
  /** Two stay near each other: at one device within the picture, over the network close enough to help. */
  private rope(h: Hero, x0: number, y0: number): void {
    const o = this.other(h), far = this.link ? ROPE.far : ROPE.near;
    if (o.gone || o.asleep) return;
    if (Math.abs(h.x - o.x) > far.x && Math.abs(h.x - o.x) > Math.abs(x0 - o.x)) { h.x = x0; h.vx = 0; }
    if (Math.abs(h.y - o.y) > far.y && Math.abs(h.y - o.y) > Math.abs(y0 - o.y)) { h.y = y0; h.vy = 0; }
  }
  /** The hero of the other page goes where that page said, a little ahead for the time it took. */
  private follow(h: Hero, dt: number): void {
    const w = h.told;
    h.safe -= dt;
    if (!w || h.gone) return;
    w.age += dt;
    const t = Math.min(w.age, 0.35), x = w.x + w.vx * t, y = w.y + w.vy * t, k = Math.hypot(x - h.x, y - h.y) > 260 ? 1 : 1 - Math.exp(-dt * 11);
    h.x += (x - h.x) * k; h.y += (y - h.y) * k;
    const calm = 1 - Math.exp(-dt * 14);
    h.vx += ((w.age > 0.6 ? 0 : w.vx) - h.vx) * calm; h.vy += ((w.age > 0.6 ? 0 : w.vy) - h.vy) * calm;
    if (Math.abs(h.vx) > 28) h.flip = h.vx > 0 ? 1 : -1;
    h.walk += Math.hypot(h.vx, h.vy) * dt * 0.06;
  }

  /** Tutorial lines follow what the player has actually done. */
  private hints(dt: number): void {
    this.hintTime += dt;
    if (this.hintStep === 0 && this.moved > (this.two ? 2.5 : 1)) { this.hintStep = 1; this.hintTime = 0; this.hint(this.t.hintAttack, 4); }
    else if (this.hintStep === 1 && this.hintTime > 5) { this.hintStep = 2; this.hintTime = 0; this.hint(this.t.hintGem, 4); }
    else if (this.hintStep === 2 && this.hintTime > 6) { this.hintStep = 3; if (this.hintLeft) this.hint(this.t.hintLantern, 5); }
    if (this.bannerLeft > 0) { this.bannerLeft -= dt; if (this.bannerLeft <= 0) this.showBanner(false); }
  }

  /** Who has fallen gets up when the other stands beside them for a few seconds. */
  private mend(dt: number): void {
    for (const h of this.heroes) {
      if (!h.down || h.gone) continue;
      const o = this.other(h), near = o.stands && Math.hypot(o.x - h.x, o.y - h.y) < HELP_REACH;
      h.help = clamp(h.help + (near ? dt / HELP_SECONDS : -dt / 8), 0, 1);
      if (h.help >= 1 && h.mine) { this.link?.tell('up'); this.rise(h); }
    }
  }
  private lieDown(h: Hero): void {
    if (h.down) return;
    h.down = true; h.help = 0; h.hp = 0; h.pad = null; h.showPad(false);
    for (const s of h.shikis) s.show(false);
    h.aura.visible = false;
    fire.burst(E.FALL, h.x, h.y);
    sfx(this.ctx, 'hurt', 1);
    if (this.other(h).stands) this.hint(this.link && h.mine ? this.t.youDown : this.t.helpDown, 6);
  }
  private rise(h: Hero): void {
    if (!h.down) return;
    h.down = false; h.help = 0; h.hp = h.maxHp * 0.5; h.safe = 2.5; h.vx = h.vy = 0;
    this.shove(h.x, h.y, 170, 420);
    fire.burst(E.RISE, h.x, h.y); fire.burst(E.HEAL, h.x, h.y);
    sfx(this.ctx, 'heal', 0.9);
    this.hint(this.t.upAgain, 2);
  }
  /** Lies on the ground; the bar over them fills while they are helped. */
  private drawDown(h: Hero): void {
    h.fig.order(LAYER.shadow + 0.7);
    for (const [part, a] of [[0, 20], [1, 8], [2, -6], [3, 0], [4, 0], [5, 30]]) h.fig.pose(part, a);
    h.fig.put(h.x, h.y - FEET + 14, h.flip, TALL, TALL, 82 * h.flip);
    h.fig.only(0, false); h.fig.only(4, false);
    h.fig.alpha(0.85);
    h.shade.x = h.x; h.shade.y = h.y - FEET; h.shade.scaleX = 1.3;
    h.glow.alpha = 0;
    h.guard.x = h.x; h.guard.y = h.y - 14; h.guard.alpha = 0.3 + 0.55 * h.help;
  }

  // ───── things in the yard ─────

  private stand(p: Prop): Stand {
    const w = this.ctx.world, spawn = (name: string, layer: number): Actor => { const a = w.spawn({ x: HIDDEN, y: 0, ...picture(name), layer }); a.alpha = 0; return a; };
    const q: Stand = { p, fig: new Figure(this.ctx, p.kind, LAYER.prop), glow: 0, show: 0 };
    if (p.kind === 'stoneLantern') {
      q.out = new Figure(this.ctx, 'lanternOut', LAYER.prop + 0.1);
      q.ring = spawn('sigil-fire', LAYER.aura - 0.5);
      q.light = spawn('fire', LAYER.decor + 3);
    } else if (REST[p.kind as 'well']) q.light = spawn('jade', p.kind === 'well' ? LAYER.prop + 0.2 : LAYER.decor + 3);
    return q;
  }

  /** Lanterns burn, the jizo heals, the well fills. All of it starts by coming close; there is no extra button. */
  private tend(dt: number): void {
    for (const h of this.heroes) h.boost = Math.max(0, h.boost - dt);
    this.things.forEach((p, i) => {
      p.rest = Math.max(0, p.rest - dt);
      if (p.kind === 'stoneLantern' && p.on > 0) {
        p.on -= dt; p.tick -= dt;
        if (p.on <= 0) p.rest = REST.stoneLantern;
        const pulse = p.tick <= 0;
        if (pulse) p.tick = 0.5;
        // Its fire counts for whoever lit it.
        const by = this.heroes[p.by], h = by.gone || by.asleep ? this.me : by;
        for (const f of this.live) {
          if (!f.on || Math.hypot(f.x - p.x, f.y - p.ground - 10) > FIRE + f.r * 0.6) continue;
          f.slow = true;
          if (pulse) { this.strike(f, 4 + this.time / 32, 0, h); if (f.kind !== 'boss') fire.burst(E.BURN, f.x, f.y - f.r * 0.3); }
        }
        return;
      }
      for (const h of this.heroes) {
        if (!h.mine || (this.two && !h.stands)) continue;
        const near = Math.hypot(h.x - p.x, h.y - FEET - p.ground);
        if (p.rest <= 0 && ((p.kind === 'stoneLantern' && p.on <= 0 && near < 58) || (p.kind === 'jizo' && near < 50 && h.hp < h.maxHp - 4))) { this.link?.tell('use', i); this.use(p, h); }
      }
    });
  }
  /** Something in the yard starts to work for a hero, here or on the other page. */
  private use(p: Prop, h: Hero): void {
    p.by = h.seat;
    if (p.kind === 'stoneLantern') {
      p.on = BURN; p.tick = 0.35; this.hintLeft = false;
      fire.burst(E.KINDLE, p.x, p.y + 12);
      sfx(this.ctx, 'kindle', 0.8);
      this.shove(p.x, p.ground, 150, 430);
    } else if (p.kind === 'jizo') {
      p.rest = REST.jizo;
      this.heal(h, 15);
      fire.burst(E.BLESS, p.x, p.y);
    } else if (p.kind === 'torii') {
      p.rest = REST.torii;
      h.boost = GATE_RUN;
      fire.burst(E.GATE, p.x, p.ground + 50);
      sfx(this.ctx, 'gate', 0.8);
      this.shove(p.x, p.ground, 210, 520);
      for (const b of this.bullets.items) if (b.on) { fire.burst(E.FIZZLE, b.x, b.y); b.on = false; b.fig.show(false); }
    }
  }

  /** Walking through a shrine gate cleanses: ink in the air is gone, yokai are thrown back, the feet get light. */
  private gate(h: Hero, from: number, to: number): void {
    this.things.forEach((p, i) => {
      if (p.kind !== 'torii' || p.rest > 0 || Math.abs(h.x - p.x) > 36 || (from - p.ground) * (to - p.ground) > 0 || from === to) return;
      this.link?.tell('use', i);
      this.use(p, h);
    });
  }


  /** Throws back every yokai around a point, but not the Lord of the Night. */
  private shove(x: number, y: number, reach: number, force: number): void {
    for (const f of this.live) {
      const dx = f.x - x, dy = f.y - y, d = Math.hypot(dx, dy) || 1;
      if (f.on && f.kind !== 'boss' && d < reach) { const k = force / (f.elite ? 3 : 1); f.kx += (dx / d) * k; f.ky += (dy / d) * k; f.punch = 1; }
    }
  }

  /** A small yokai falls into the well. When it has had enough, it gives back what it took. */
  private swallow(f: Foe, p: Prop): void {
    f.well = p;
    fire.burst(E.SPLASH, p.x, p.y + 9);
    sfx(this.ctx, 'splash', 0.7, 0.1);
    this.strike(f, f.hp + 1, 0, this.link ? this.me : this.chase(f));
    this.link?.tell('well', this.things.indexOf(p));
    this.fill(p);
  }
  private fill(p: Prop): void {
    if (++p.taken < WELL_FULL || !this.lead) return;
    const value = Math.ceil(this.need * 0.6), key = this.link ? this.newId() : 0;
    this.link?.tell('over', this.things.indexOf(p), key, value);
    this.overflow(p, value, key);
  }
  private overflow(p: Prop, value: number, key: number): void {
    p.taken = 0; p.rest = REST.well;
    this.addGem('gemBig', p.x, p.ground - 48, value, key);
    fire.burst(E.BLESS, p.x, p.y);
  }


  private drawYard(dt: number): void {
    if (this.two) { const m = this.middle(); placeYard(this.things, m.x, m.y, TWO); } else placeYard(this.things, this.ctx.camera.x, this.ctx.camera.y);
    const ease = 1 - Math.exp(-dt * 5);
    for (const q of this.stands) {
      const p = q.p, lit = p.on > 0;
      q.show += ((lit ? 1 : 0) - q.show) * ease;
      q.fig.put(p.x, p.y);
      // One of the two pictures is always solid, so nothing shines through while they change.
      if (q.out) { q.out.put(p.x, p.y); q.fig.alpha(clamp(q.show * 3, 0, 1)); q.out.alpha(clamp((1 - q.show) * 1.5, 0, 1)); }
      // A soft light says that a thing can be used; while it rests there is none.
      const calm = 0.5 + 0.12 * Math.sin(this.time * 1.6 + p.x);
      const want = lit ? Math.min(1, p.on) : p.rest > 0 ? 0 : p.kind === 'stoneLantern' ? 0.32 : calm;
      q.glow += (want - q.glow) * ease;
      if (q.light) {
        const size = p.kind === 'torii' ? 0.62 : p.kind === 'well' ? 0.24 : p.kind === 'jizo' ? 0.5 : 0.45 + 0.7 * q.show;
        q.light.x = p.x; q.light.y = p.kind === 'torii' ? p.ground + 26 : p.kind === 'well' ? p.y + 9 : p.y;
        q.light.scaleX = size; q.light.scaleY = p.kind === 'well' ? size * 0.5 : size; q.light.alpha = q.glow;
      }
      if (q.ring) {
        const s = (FIRE / 92) * (0.75 + 0.25 * q.show);
        q.ring.x = p.x; q.ring.y = p.ground + 10; q.ring.scaleX = q.ring.scaleY = s; q.ring.angle = this.time * 7; q.ring.alpha = 0.6 * q.show;
        if (lit && p.tick > 0.25 && p.tick - dt <= 0.25) fire.burst(E.EMBER, p.x, p.y + 14);
      }
    }
  }
  /** True when a figure at this place has to be drawn behind something that stands before it. */
  private hidden(x: number, ground: number, half: number): boolean {
    for (const p of this.things) if (behind(p, x, ground, half)) return true;
    return false;
  }

  // ───── waves ─────

  private direct(dt: number): void {
    const m = MOMENTS[this.moment];
    if (m && this.time >= m.at) {
      const r = this.ctx.random, { k } = this;
      this.link?.tell('moment', this.moment);
      this.announce(this.moment);
      // At one device a crowd closes in on both, over the network on each.
      const [h, ...more] = this.pair && this.link ? this.heroes : [this.heroes.find((q) => q.stands) ?? this.me], heroes = [h, ...more], count = Math.ceil((m.count * (this.pair && m.count > 1 ? 1.5 : 1)) / heroes.length);
      if (m.what === 'ring') {
        for (const q of heroes) { const c = this.two && !this.link ? this.middle() : q; for (let i = 0; i < count; i++) { const a = (i / count) * Math.PI * 2; this.addFoe(m.kind, c.x + Math.cos(a) * 430 * k, c.y + Math.sin(a) * 430 * k, false, q.seat); } }
      } else if (m.what === 'flock') {
        const side = r.chance(0.5) ? 1 : -1;
        for (const q of heroes) { const c = this.two && !this.link ? this.middle() : q; for (let i = 0; i < count; i++) this.addFoe(m.kind, c.x + side * (340 * k + i * 26), c.y + (i - count / 2) * 46, false, q.seat); }
      } else if (m.what === 'elite') {
        const p = this.edge(h);
        this.addFoe(m.kind, p.x, p.y, true, h.seat);
      } else this.addFoe('boss', h.x, h.y + 640 * k, false, h.seat);
    }
    this.spawnTimer -= dt;
    if (this.spawnTimer > 0) return;
    let stage = STAGES[0];
    for (const s of STAGES) if (this.time >= s.from) stage = s;
    this.spawnTimer = stage.every * (this.pair ? MANY.every : 1);
    if (this.live.length >= stage.cap * (this.pair ? MANY.cap : 1)) return;
    const kinds = Object.keys(stage.mix) as Kind[];
    let roll = this.ctx.random.next() * kinds.reduce((n, k) => n + stage.mix[k]!, 0);
    const kind = kinds.find((k) => (roll -= stage.mix[k]!) < 0) ?? kinds[0];
    let h = this.me;
    if (this.two) { const up = this.heroes.filter((q) => q.stands); h = up.length ? this.ctx.random.pick(up) : h; }
    const p = this.edge(h);
    this.addFoe(kind, p.x, p.y, false, h.seat);
  }
  /** What is special about this moment is said on both pages. */
  private announce(i: number): void {
    this.moment = Math.max(this.moment, i + 1);
    const m = MOMENTS[i];
    if (m.what !== 'boss') { this.hint(m.what === 'elite' ? this.t.elite : this.t.swarm, 2.2); return; }
    this.hint(this.t.bossWarn, 3);
    this.ctx.platform.event('boss_start');
    sfx(this.ctx, 'boss', 1);
    this.music.boss();
    this.showBoss(true);
    this.bossBar.value = 1;
  }

  /** A point just outside the screen, more often on the side the player is heading to. */
  private edge(h: Hero): { x: number; y: number } {
    const r = this.ctx.random, { k, link } = this, hw = (W / 2 + 50) * k, hh = (H / 2 + 50) * k, from = h.mine ? this.ctx.camera : h, o = link && this.pair ? this.other(h) : null;
    for (let turn = 0; ; turn++) {
      let a = r.range(0, Math.PI * 2);
      if (Math.hypot(h.vx, h.vy) > 60 && r.chance(0.35)) a = Math.atan2(h.vy, h.vx) + r.range(-0.7, 0.7);
      const c = Math.cos(a), s = Math.sin(a), l = Math.min(hw / Math.max(0.001, Math.abs(c)), hh / Math.max(0.001, Math.abs(s))), x = from.x + c * l, y = from.y + s * l;
      // Not in the middle of the partner's picture.
      if (!o || turn > 7 || Math.abs(x - o.x) > hw - 20 || Math.abs(y - o.y) > hh - 20) return { x, y };
    }
  }

  private addFoe(kind: Kind, x: number, y: number, elite = false, to = 0): Foe | null {
    const f = this.foes[kind].take();
    if (!f) return null;
    const d = KINDS[kind], { pair } = this;
    const grow = kind === 'boss' ? (pair ? MANY.boss : 1) : (1 + this.time / 105) * (pair ? MANY.hp * (elite ? MANY.elite : 1) : 1);
    f.x = x; f.y = y; f.elite = elite; f.to = to;
    f.hp = f.full = d.hp * grow * (elite ? (kind === 'wall' ? 7 : 14) : 1);
    f.age = this.ctx.random.range(0, 3);
    f.act = kind === 'boss' ? 2.5 : this.ctx.random.range(0.4, 1.2);
    if (this.link) {
      f.x = Math.round(x); f.y = Math.round(y); f.hp = f.full = tenth(f.hp);
      this.ready(f, this.newId());
      this.link.tell('yokai', f.id, KIND_LIST.indexOf(kind), f.x, f.y, elite ? 1 : 0, f.full, Math.round(f.act * 100), Math.round(f.age * 100), to);
    } else this.ready(f, this.nextId++);
    return f;
  }
  /** Whatever does not depend on who has sent the yokai. */
  private ready(f: Foe, id: number): void {
    const d = KINDS[f.kind];
    f.id = id;
    f.vx = f.vy = f.kx = f.ky = f.ex = f.ey = 0;
    f.size = f.elite ? 1.9 : 1;
    f.r = d.r * f.size;
    f.punch = 0; f.step = 0; f.orb = f.orb2 = 0; f.slow = false; f.out = 0; f.well = null; f.born = 0; f.look = 0.4 + (id % 5) * 0.1;
    f.fig.alpha(1);
    if (f.kind === 'crow') {
      const h = this.heroes[f.to], a = Math.atan2(h.y - f.y, h.x - f.x);
      f.vx = Math.cos(a) * d.speed; f.vy = Math.sin(a) * d.speed;
    }
    if (f.kind === 'boss') {
      // Ink rises where he comes in, and goes with him for a moment.
      this.gloom?.stop();
      this.gloom = fire.emitter(E.GLOOM, { x: f.x, y: f.y, rate: 16, layer: LAYER.foe - 1 });
      this.gloomLeft = 6;
      this.showBoss(true);
    }
    this.live.push(f);
    if (this.link) this.records.set(id, { hp: f.hp, kind: f.kind, elite: f.elite, dead: false, f });
  }

  // ───── yokai behaviour ─────

  /** The hero a yokai is after: its own, or the partner while that one cannot be hunted. */
  private chase(f: Foe): Hero {
    const h = this.heroes[f.to];
    if (!this.two || h.stands) return h;
    const o = this.other(h);
    return o.stands ? o : h;
  }
  /** Does this page decide where the yokai is? */
  private leads(f: Foe): boolean {
    if (!this.link) return true;
    const h = this.chase(f);
    return h.stands ? h.mine : this.lead;
  }
  /** What the other page said about its place is made good softly. */
  private settle(f: Foe, dt: number): void {
    f.born = Math.min(1, f.born + dt * 4);
    f.orb2 -= dt;
    if (!f.ex && !f.ey) return;
    const k = 1 - Math.exp(-dt * 7), x = f.ex * k, y = f.ey * k;
    f.x += x; f.y += y; f.ex -= x; f.ey -= y;
  }
  /** Now and then a yokai looks round and goes for the partner who is clearly nearer. */
  private lookRound(f: Foe, h: Hero, dt: number): void {
    f.look -= dt;
    if (f.look > 0 || f.kind === 'crow' || f.step > (f.kind === 'boss' ? 0 : 1) || !this.leads(f)) return;
    f.look = 0.5;
    const o = this.other(h);
    if (o.stands && Math.hypot(o.x - f.x, o.y - f.y) < Math.hypot(h.x - f.x, h.y - f.y) * 0.72) { f.to = o.seat; this.link?.tell('turn', f.id, o.seat); }
  }


  private moveFoes(dt: number): void {
    const r = this.ctx.random;
    const live = this.live;
    for (const f of live) {
      const d = KINDS[f.kind];
      const h = this.chase(f);
      if (this.two) { this.settle(f, dt); this.lookRound(f, h, dt); }
      f.age += dt; f.act -= dt; f.orb -= dt; f.punch = Math.max(0, f.punch - dt * 6);
      const dx = h.x - f.x, dy = h.y - f.y, dist = Math.hypot(dx, dy) || 1, ux = dx / dist, uy = dy / dist;
      let v = d.speed * (f.elite ? 0.85 : 1) * (f.slow ? 0.62 : 1);
      if (f.kind === 'boss') this.moveBoss(f, dt, ux, uy, dist);
      else if (f.kind === 'umbrella') {
        // Rests, then hops.
        if (f.act <= 0) {
          f.step = f.step ? 0 : 1; f.act = f.step ? HOP : 0.6;
          const to = around(this.things, f.x, f.y - f.r, f.r * 0.6, ux, uy, f.id, this.trap(f));
          f.vx = to.x * v; f.vy = to.y * v;
          if (!f.step) fire.burst(E.DUST, f.x, f.y - 30 * f.size);
        }
        if (!f.step) { f.vx = f.vy = 0; }
      } else if (f.kind === 'ink') {
        // Keeps its distance and spits.
        const k = dist > 270 ? 1 : dist < 190 ? -0.8 : 0;
        f.vx = ux * v * k; f.vy = uy * v * k;
        if (f.act <= 0 && dist < 420) { f.act = 2.8; f.punch = 0.6; this.addBullet(f.x, f.y + 14, Math.atan2(dy - 14, dx), 165); fire.burst(E.SPIT, f.x, f.y + 18, { angle: (Math.atan2(dy, dx) * 180) / Math.PI - 90 }); }
      } else if (f.kind === 'wisp') {
        const side = Math.sin(f.age * 5) * 0.75;
        f.vx = (ux - uy * side) * v; f.vy = (uy + ux * side) * v;
      } else if (f.kind !== 'crow') { f.vx = ux * v; f.vy = uy * v; }
      const fade = Math.exp(-dt * 9);
      f.kx *= fade; f.ky *= fade;
      const solid = f.kind !== 'boss' && f.kind !== 'crow' && f.kind !== 'wisp';
      if (solid) {
        const speed = Math.hypot(f.vx, f.vy), trap = this.trap(f), foot = f.y - f.r;
        if (f.kind !== 'umbrella' && speed > 1) { const to = around(this.things, f.x, foot, f.r * 0.6, f.vx / speed, f.vy / speed, f.id, trap); f.vx = to.x * speed; f.vy = to.y * speed; }
        const at = slide(this.things, f.x + (f.vx + f.kx) * dt, foot + (f.vy + f.ky) * dt, f.r * 0.6, speed > 1 ? f.vx / speed : 0, speed > 1 ? f.vy / speed : 0, speed * dt, true, trap);
        f.x = at.x; f.y = at.y + f.r;
        if (trap && this.leads(f) && Math.hypot(f.x - trap.x, at.y - trap.ground) < 34 + f.r * 0.4) { this.swallow(f, trap); continue; }
      } else {
        f.x += (f.vx + f.kx) * dt;
        f.y += (f.vy + f.ky) * dt;
        if (f.kind === 'wisp' && f.orb <= 0) { f.orb = 0.16; fire.burst(E.FLAME, f.x, f.y - 2); }
      }
      f.slow = false;
      if (Math.abs(f.vx) > 4) f.flip = f.vx > 0 ? 1 : -1;

      // Yokai left far behind come back in from the edge; a crow that has passed is gone.
      if (f.kind !== 'boss' && (Math.abs(dx) > 520 * this.k || Math.abs(dy) > 720 * this.k)) {
        if (f.kind === 'crow') this.drop(f);
        else if (this.leads(f)) { const p = this.edge(h); f.x = p.x; f.y = p.y; f.ex = f.ey = 0; }
      }
      if (!this.two) { if (f.on && dist < f.r * 0.85 + 13) this.hurt(h, d.hurt * (f.elite ? 1.4 : 1), ux, uy); }
      else if (f.on) for (const q of this.heroes) if (q.mine && q.stands) {
        const qx = q.x - f.x, qy = q.y - f.y, l = Math.hypot(qx, qy) || 1;
        if (l < f.r * 0.85 + 13) this.hurt(q, d.hurt * (f.elite ? 1.4 : 1), qx / l, qy / l);
      }
      if (this.mode !== 'play') return;
    }
    // Neighbours push each other apart so a crowd surrounds instead of stacking.
    for (let i = 0; i < live.length; i++) {
      const a = live[i];
      if (a.kind === 'crow' || a.kind === 'boss' || !a.on) continue;
      for (let j = i + 1; j < live.length; j++) {
        const b = live[j];
        if (b.kind === 'crow' || b.kind === 'boss' || !b.on) continue;
        const dx = b.x - a.x, dy = b.y - a.y, gap = (a.r + b.r) * 0.86, q = dx * dx + dy * dy;
        if (q >= gap * gap || q < 0.01) continue;
        const l = Math.sqrt(q), push = ((gap - l) / l) * Math.min(1, dt * 9) * 0.5;
        a.x -= dx * push; a.y -= dy * push; b.x += dx * push; b.y += dy * push;
      }
    }
    const h = this.weakest();
    if (r.chance(dt * 0.02) && h.hp < h.maxHp * 0.4 && !this.gems.peach.used) {
      const p = this.edge(h), x = Math.round((p.x + h.x) / 2), y = Math.round((p.y + h.y) / 2), key = this.link ? this.newId() : 0;
      this.addGem('peach', x, y, 0, key);
      this.link?.tell('peach', key, x, y);
    }
    this.live = live.filter((f) => f.on);
  }

  /** The well that this yokai would fall into, when it is open and the yokai small enough. */
  private trap(f: Foe): Prop | undefined {
    if (f.elite || (f.kind !== 'lantern' && f.kind !== 'umbrella')) return undefined;
    for (const p of this.things) if (p.kind === 'well' && (!this.two || Math.hypot(p.x - f.x, p.ground - f.y) < 300)) return p.rest <= 0 ? p : undefined;
    return undefined;
  }

  /** The boss walks, then alternates three attacks. Each is announced before it can hurt. */
  private moveBoss(f: Foe, dt: number, ux: number, uy: number, dist: number): void {
    const angry = f.hp < f.full * 0.45;
    // step: 0 walk, 1 wind up for a charge, 2 charge, 3 wind up for a burst, 4 dazed after running into stone
    if (f.step === 0) {
      const v = KINDS.boss.speed * (angry ? 1.35 : 1) * (dist > 420 ? 2.2 : 1);
      f.vx = ux * v; f.vy = uy * v;
      if (f.act > 0) return;
      // Over the network only one page decides what he does next.
      if (!this.leads(f)) return;
      const n = Math.floor(f.age * 7) % 3;
      if (n === 2) {
        for (let i = 0; i < (this.pair ? 7 : 5); i++) { const a = (i / (this.pair ? 7 : 5)) * Math.PI * 2; this.addFoe('wisp', f.x + Math.cos(a) * 120, f.y + Math.sin(a) * 120, false, f.to); }
        f.punch = 1; f.act = angry ? 2 : 2.8;
        return;
      }
      f.turn = this.link ? this.ctx.random.range(0, 1) : 0;
      this.link?.tell('boss', n, Math.round(f.x), Math.round(f.y), Math.round(Math.atan2(uy, ux) * 1000), Math.round(f.turn * 1000));
      this.attack(f, n, Math.atan2(uy, ux));
    } else if (f.step === 1) {
      this.charge.alpha = 0.55 + 0.2 * Math.sin(this.time * 9);
      f.punch = 0.5;
      if (f.act <= 0) { f.step = 2; f.act = 0.75; this.charge.visible = false; this.charge.x = HIDDEN; }
    } else if (f.step === 2) {
      f.vx = Math.cos(this.bossAim) * 760; f.vy = Math.sin(this.bossAim) * 760;
      const wall = this.leads(f) && this.things.find((p) => (p.kind === 'stoneLantern' || p.kind === 'mossrock') && Math.hypot(p.x - f.x, p.ground - f.y + 20) < 52);
      if (wall) {
        this.link?.tell('boss', 3, Math.round(f.x), Math.round(f.y), 0, 0);
        this.crash(f);
        this.strike(f, f.full * 0.03, 0, this.link ? this.me : this.heroes[0]);
      } else if (f.act <= 0) { f.step = 0; f.act = angry ? 1.6 : 2.4; }
    } else if (f.step === 4) {
      f.vx = f.vy = 0;
      // Small lights circle over his head as long as he is dazed.
      if (f.orb <= 0) { f.orb = 0.12; fire.burst(E.DAZED, f.x + Math.cos(f.age * 4) * 70, f.y + 92 + Math.sin(f.age * 4) * 16, { layer: LAYER.hero - 1 }); }
      if (f.act <= 0) { f.step = 0; f.act = 1; }
    } else {
      f.punch = 1 - Math.max(0, f.act) / 0.7;
      if (f.act <= 0) {
        const n = angry ? 16 : 12, turn = this.link ? f.turn : this.ctx.random.range(0, 1);
        for (let i = 0; i < n; i++) this.addBullet(f.x, f.y, ((i + turn) / n) * Math.PI * 2, 150);
        f.step = 0; f.act = angry ? 1.7 : 2.6;
      }
    }
  }
  /** 0 winds up for a charge along `a`, 1 for a burst of ink. */
  private attack(f: Foe, n: number, a: number): void {
    f.vx = f.vy = 0;
    if (n) { f.step = 3; f.act = 0.7; return; }
    f.step = 1; f.act = 0.95;
    f.kx = f.ky = 0;
    this.charge.visible = true;
    this.charge.angle = (a * 180) / Math.PI;
    this.charge.x = f.x + Math.cos(a) * 350; this.charge.y = f.y + Math.sin(a) * 350;
    this.bossAim = a;
    sfx(this.ctx, 'charge', 0.8);
  }
  /** Ran into stone. */
  private crash(f: Foe): void {
    f.step = 4; f.act = 2.4; f.vx = f.vy = 0; f.punch = 1;
    this.charge.visible = false; this.charge.x = HIDDEN;
    fire.burst(E.CRASH, f.x + Math.cos(this.bossAim) * 48, f.y + Math.sin(this.bossAim) * 48);
    sfx(this.ctx, 'crash', 0.9);
  }
  private bossAim = 0;
  private gloomLeft = 0;

  private hurt(h: Hero, amount: number, ux: number, uy: number): void {
    if (h.safe > 0 || h.down || this.mode !== 'play') return;
    h.hp -= amount;
    h.safe = 0.7;
    h.vx += ux * 260; h.vy += uy * 260;
    fire.burst(E.HURT, h.x, h.y);
    this.red.alpha = 0.7;
    this.freeze = 0.04;
    sfx(this.ctx, 'hurt', 0.9);
    if (h.hp > 0) return;
    if (this.two) { this.link?.tell('down'); this.lieDown(h); } else this.fall();
  }

  // ───── the hero's attacks ─────

  private fight(h: Hero, dt: number): void {
    const { random } = this.ctx;
    h.shotTimer -= dt;
    if (h.shotTimer <= 0) {
      const near = this.nearest(h, h.up.ofuda, 430);
      if (near.length) {
        h.shotTimer = 0.62 * Math.pow(0.87, h.up.haste);
        for (let i = 0; i < h.up.ofuda; i++) {
          const f = near[i % near.length];
          // Extra talismans on the same target fan out a little.
          const fan = near.length > i ? 0 : (i % 2 ? 1 : -1) * 0.16 * Math.ceil((i - near.length + 1) / 2);
          this.addShot(h, f, fan, i === 0);
        }
        if (h.mine) sfx(this.ctx, 'shot', 0.45, 0.09);
      } else h.shotTimer = 0.1;
    }

    if (h.up.barrier) {
      const size = h.auraSize;
      h.auraTimer -= dt;
      const tick = h.auraTimer <= 0;
      let burnt = false;
      if (tick) h.auraTimer = 0.45;
      for (const f of this.live) {
        if (!f.on || Math.hypot(f.x - h.x, f.y - h.y) > size + f.r) continue;
        f.slow = true;
        if (tick) { burnt = true; this.strike(f, (4 + h.up.barrier * 3) * h.power, 0, h); }
      }
      for (const f of this.live) if (tick && f.on && f.slow && f.kind !== 'boss' && Math.hypot(f.x - h.x, f.y - h.y) <= size + f.r) fire.burst(E.SCORCH, f.x, f.y - f.r * 0.4);
      if (burnt) fire.burst(E.rim(size), h.x, h.y, { layer: LAYER.aura + 0.1 });
    }

    if (h.up.shiki) {
      const orb = h.seat ? 'orb2' : 'orb', n = h.up.shiki;
      while (h.shikis.length < n) h.shikis.push(new Figure(this.ctx, 'shiki', LAYER.shot + 2));
      for (let i = 0; i < n; i++) {
        const a = this.time * 2.7 + (i / n) * Math.PI * 2, x = h.x + Math.cos(a) * 104, y = h.y + Math.sin(a) * 104;
        // The paper spirits lean into their circle and leave a thread of light.
        h.shikis[i].put(x, y, Math.sin(a) > 0 ? -1 : 1, 1, 1 + Math.sin(this.time * 4 + i) * 0.06, Math.cos(a) * 16);
        if (h.tailTimer <= 0) fire.burst(E.SHIKI_TAIL, x, y, { layer: LAYER.shot - 0.5 });
        for (const f of this.live) {
          if (f.on && f[orb] <= 0 && f.kind !== 'boss' && Math.hypot(f.x - x, f.y - y) < f.r + 17) { f[orb] = 0.4; this.strike(f, (11 + n * 2) * h.power, 170, h); fire.burst(E.SLASH, f.x, f.y, { angle: (a * 180) / Math.PI }); }
          else if (f.on && f.kind === 'boss' && random.chance(dt * 2.2) && Math.hypot(f.x - x, f.y - y) < f.r + 17) this.strike(f, (11 + n * 2) * h.power, 0, h);
        }
      }
    }

    if (h.up.bell) {
      h.bellTimer -= dt;
      if (h.bellTimer <= 0) { h.bellTimer = 3.2; fire.burst(E.wave(h.reach), h.x, h.y, { layer: LAYER.aura + 0.2 }); }
    }

    if (h.up.thunder) {
      h.boltTimer -= dt;
      if (h.boltTimer <= 0) {
        h.boltTimer = 2.5 - h.up.thunder * 0.2;
        const seen = this.live.filter((f) => f.on && Math.abs(f.x - h.x) < W / 2 && Math.abs(f.y - h.y) < H / 2);
        for (let i = 0; i < 1 + Math.floor(h.up.thunder / 2) && seen.length; i++) this.bolt(h, random.pick(seen));
      }
    }
  }

  private nearest(h: Hero, n: number, reach: number): Foe[] {
    const list: { f: Foe; d: number }[] = [];
    for (const f of this.live) { const d = Math.hypot(f.x - h.x, f.y - h.y) - f.r; if (f.on && d < reach) list.push({ f, d }); }
    return list.sort((a, b) => a.d - b.d).slice(0, n).map((q) => q.f);
  }

  /** Where the hand with the charm is. */
  private hand(h: Hero): { x: number; y: number } {
    const a = (h.arm * Math.PI) / 180;
    return { x: h.x + h.flip * (9 + Math.cos(a + 0.2) * 23) * TALL, y: h.y + Math.sin(a + 0.2) * 23 * TALL };
  }

  private addShot(h: Hero, f: Foe, fan: number, first: boolean): void {
    const s = this.shots.take();
    if (!s) return;
    if (first) {
      // The throw itself: he turns to the nearest yokai, the arm follows through, light bursts from the hand.
      h.aim = Math.atan2(f.y - h.y, f.x - h.x);
      h.thrown = 0;
      if (Math.abs(h.vx) < 60 && Math.abs(Math.cos(h.aim)) > 0.2) h.flip = Math.cos(h.aim) > 0 ? 1 : -1;
      h.arm = this.reachTo(h, h.aim);
      const from = this.hand(h);
      fire.burst(E.muzzle(h.up.pierce > 0, h.up.power), from.x, from.y, { angle: (h.aim * 180) / Math.PI, layer: LAYER.shot + 0.2 });
    }
    const from = this.hand(h), angle = Math.atan2(f.y - from.y, f.x - from.x) + fan;
    s.x = from.x; s.y = from.y;
    s.vx = Math.cos(angle) * 540; s.vy = Math.sin(angle) * 540;
    s.angle = (angle * 180) / Math.PI;
    s.life = 0.95; s.age = 0; s.by = h.seat; s.pierce = h.up.pierce; s.hit = [];
  }

  /** The angle of the arm, as seen in the figure, that points along `a` on the field. Behind the back is out of its reach. */
  private reachTo(h: Hero, a: number): number {
    const v = (Math.atan2(Math.sin(a), Math.cos(a) * h.flip) * 180) / Math.PI;
    return clamp(v, -115, 125);
  }

  private moveShots(dt: number): void {
    // Light stays behind every flying charm; its colour tells which powers it carries.
    const looks = this.heroes.map((h) => {
      h.tailTimer -= dt;
      const tail = h.tailTimer <= 0, { pierce, power, haste } = h.up;
      if (tail) h.tailTimer = 0.032;
      return { h, power, tail, look: E.tail(pierce, power, haste), size: 1.05 + power * 0.07, long: 1 + haste * 0.04 + pierce * 0.06 };
    });
    for (const s of this.shots.items) {
      if (!s.on) continue;
      const { h, power, tail, look, size, long } = looks[s.by];
      s.life -= dt; s.age += dt; s.x += s.vx * dt; s.y += s.vy * dt;
      let gone = s.life <= 0;
      if (gone) fire.burst(E.SPENT, s.x, s.y);
      for (const f of this.live) {
        if (gone) break;
        const r = f.r + 9;
        if (!f.on || Math.abs(f.x - s.x) > r || Math.abs(f.y - s.y) > r || s.hit.indexOf(f.id) >= 0) continue;
        s.hit.push(f.id);
        this.strike(f, 10 * h.power, 120, h, s.vx / 540, s.vy / 540);
        const hx = s.x + s.vx * 0.012, hy = s.y + s.vy * 0.012;
        fire.burst(E.HIT, hx, hy, { angle: s.angle, scale: 1 + power * 0.09 });
        if (power) fire.burst(E.INK_HIT, hx, hy, { scale: 0.8 + power * 0.12 });
        if (h.mine) sfx(this.ctx, 'hit', 0.45, 0.06);
        if (s.pierce-- <= 0) gone = true;
        else fire.burst(E.THROUGH, hx, hy, { angle: s.angle });
      }
      if (gone) { s.on = false; s.fig.show(false); continue; }
      // The slip turns over about its long side while it flies, and grows out of the hand.
      const grow = Math.min(1, 0.45 + s.age * 7);
      s.fig.put(s.x, s.y, 1, size * long * grow, size * grow * (0.68 + 0.32 * Math.cos(s.age * 15)), s.angle);
      if (tail) fire.burst(look, s.x - s.vx * 0.02, s.y - s.vy * 0.02, { angle: s.angle, layer: LAYER.shot - 0.5 });
    }
  }

  private bolt(h: Hero, f: Foe): void {
    const { x, y } = f;
    fire.burst(E.BOLT, x, y + 268);
    fire.burst(E.THUNDER, x, y);
    sfx(this.ctx, 'thunder', h.mine ? 0.7 : 0.35, 0.1);
    for (const g of this.live) if (g.on && Math.hypot(g.x - x, g.y - y) < 62 + g.r) this.strike(g, (24 + h.up.thunder * 9) * h.power, 60, h);
  }

  /** `h` has dealt it. What the hero of the other page does here is only shown: the damage comes from there. */
  private strike(f: Foe, damage: number, knock: number, h: Hero, ux?: number, uy?: number): void {
    if (!f.on) return;
    f.punch = Math.max(f.punch, knock ? 1 : 0.35);
    if (!h.mine) return;
    if (f.step === 4) damage *= 1.5;
    let kx = 0, ky = 0;
    if (knock && f.kind !== 'boss') {
      const dx = ux ?? (f.x - h.x), dy = uy ?? (f.y - h.y), l = Math.hypot(dx, dy) || 1, k = knock / (f.elite ? 6 : f.kind === 'wall' ? 3 : 1);
      kx = (dx / l) * k; ky = (dy / l) * k;
      f.kx += kx; f.ky += ky;
    }
    if (this.link) {
      damage = tenth(damage);
      this.link.deal(f.id, damage, kx, ky);
      const known = this.records.get(f.id)!;
      f.hp = known.hp = tenth(known.hp - damage);
    } else f.hp -= damage;
    if (f.kind === 'boss') this.bossBar.value = Math.max(0, f.hp / f.full);
    if (f.hp <= 0) this.banish(f, h);
  }
  private count(h: Hero): void { this.kills++; h.kills++; this.killText.setText(this.t.kills + ' ' + this.kills); this.killText.scaleX = this.killText.scaleY = this.k * Math.min(1, 138 / Math.max(1, this.killText.width)); }
  private banish(f: Foe, h: Hero): void {
    const known = this.records.get(f.id);
    if (known) known.dead = true;
    this.count(h);
    fire.burst(f.kind === 'boss' ? E.BANISH : E.dissolve(KINDS[f.kind].color, f.r * 2), f.x, f.y);
    sfx(this.ctx, 'kill', 0.55, 0.07);
    f.on = false; f.out = OUT;
    this.fading.push(f);
    if (f.kind === 'boss') {
      this.bossDown = true;
      this.showBoss(false); this.charge.visible = false;
      if (!this.two) this.finish(true);
      return;
    }
    // Over the network a soul bears the number of its yokai, so that both pages speak of the same one.
    const key = this.link ? f.id : 0, rare = this.link ? (f.id * 7919) % 125 === 0 : false;
    if (f.elite) { this.freeze = 0.06; this.addGem('gemBig', f.x, f.y, this.link ? Math.min(140, Math.round(f.full / 14)) : this.need, key); this.addGem('peach', f.x + 34, f.y, 0, -key); }
    else {
      this.addGem('gem', f.x, f.y, KINDS[f.kind].soul, key);
      if (this.link ? rare : this.ctx.random.chance(0.008)) this.addGem('peach', f.x + 20, f.y, 0, -key);
    }
  }

  private drop(f: Foe): void { f.on = false; f.out = 0; f.fig.show(false); f.shade.x = HIDDEN; }

  private addBullet(x: number, y: number, angle: number, speed: number): void {
    const b = this.bullets.take();
    if (!b) return;
    b.x = x; b.y = y; b.vx = Math.cos(angle) * speed; b.vy = Math.sin(angle) * speed; b.life = 5;
  }

  private moveBullets(dt: number): void {
    for (const b of this.bullets.items) {
      if (!b.on) continue;
      b.life -= dt; b.x += b.vx * dt; b.y += b.vy * dt;
      // Whatever stands in the yard gives cover.
      if (this.things.some((p) => blocks(p, b.x, b.y, 7))) { fire.burst(E.FIZZLE, b.x, b.y); b.on = false; b.fig.show(false); continue; }
      const h = this.heroes.find((q) => (!this.two || q.stands) && Math.hypot(b.x - q.x, b.y - q.y) < 19);
      if (h && h.mine && h.safe <= 0) this.hurt(h, 9, b.vx / 200, b.vy / 200);
      if (h || b.life <= 0) { b.on = false; b.fig.show(false); } else b.fig.put(b.x, b.y);
    }
  }

  // ───── souls and levels ─────

  /** `key` names the thing for both pages; 0 when only this one is asked. */
  private addGem(kind: Gem['kind'], x: number, y: number, value: number, key = 0): void {
    if (key && this.picked.has(key)) return;
    const g = this.gems[kind].take();
    if (!g) {
      if (key) { if (kind !== 'peach') this.credit(key, value); return; }
      // At the cap the value goes to a soul already on the field, so nothing is lost.
      if (kind === 'gem') this.ctx.random.pick(this.gems.gem.items).value += value;
      return;
    }
    g.key = key; g.x = x; g.y = y; g.value = value; g.pull = 0; g.age = 0;
  }

  private moveGems(dt: number): void {
    for (const pool of [this.gems.gem, this.gems.gemBig, this.gems.peach]) for (const g of pool.items) {
      if (!g.on) continue;
      g.age += dt;
      let h = this.me;
      // At one device a soul goes to whoever is nearer; a peach that is not needed waits for the other.
      if (this.two && !this.link) { const o = this.other(h); if (!h.stands || (o.stands && Math.hypot(o.x - g.x, o.y - g.y) < Math.hypot(h.x - g.x, h.y - g.y))) h = o; }
      const dx = h.x - g.x, dy = h.y - g.y, d = Math.hypot(dx, dy) || 1, can = !this.two || h.stands;
      if (can && (g.pull > 0 || d < h.reach)) {
        g.pull += dt * 1500;
        const v = Math.min(d, (140 + g.pull) * dt);
        g.x += (dx / d) * v; g.y += (dy / d) * v;
      }
      if (can && d < 24) {
        g.on = false; g.fig.show(false);
        if (g.kind === 'peach') { this.heal(h, 30); if (g.key) { this.picked.add(g.key); this.link?.tell('soul', g.key, 0); } continue; }
        fire.burst(E.SOUL, h.x, h.y, { scale: g.kind === 'gemBig' ? 1.7 : 1 });
        if (g.key) this.credit(g.key, g.value); else this.gain(g.value);
        this.chain = this.time - this.chainAt < 0.6 ? (this.chain + 1) % 5 : 0; this.chainAt = this.time;
        sfx(this.ctx, 'soul' + (1 + this.chain), 0.55, 0.04);
        continue;
      }
      const s = Math.min(1, g.age * 6) * (1 + 0.1 * Math.sin(g.age * 6));
      g.fig.put(g.x, g.y, 1, s, s);
    }
  }
  /** Each soul counts once, whoever has it, for both. */
  private credit(key: number, value: number, told = false): void {
    if (this.picked.has(key)) return;
    this.picked.add(key);
    if (!told) this.link?.tell('soul', key, value);
    this.gain(value);
  }

  private heal(h: Hero, n: number): void {
    if (h.mine) h.hp = Math.min(h.maxHp, h.hp + n);
    fire.burst(E.HEAL, h.x, h.y);
    if (h.mine) sfx(this.ctx, 'heal', 0.8);
  }

  private gain(n: number): void {
    this.xp += n;
    while (this.xp >= this.need) { this.xp -= this.need; this.level++; this.queued++; }
    this.xpBar.value = this.xp / this.need;
    this.levelText.setText(this.t.level + ' ' + this.level);
  }

  // ───── drawing ─────

  private draw(dt: number): void {
    const cam = this.ctx.camera, to = this.two && !this.link ? this.middle() : this.me;
    const k = 1 - Math.exp(-dt * 9);
    cam.x += (to.x - cam.x) * k;
    // Two at one device may stand at opposite edges: the upper one is kept clear of the plates.
    cam.y += (to.y + (this.two && !this.link ? 45 : 0) - cam.y) * k;
    for (const g of this.ground) { g.a.x = g.x = wrap(g.x, cam.x, 1536); g.a.y = g.y = wrap(g.y, cam.y, 2048); }
    this.dark.x = this.red.x = this.flies.x = cam.x; this.dark.y = this.red.y = this.flies.y = cam.y;
    if (this.red.alpha > 0) this.red.alpha = Math.max(0, this.red.alpha - dt * 1.6);
    for (const h of this.hud) { h.a.x = cam.x + h.dx; h.a.y = cam.y + h.dy; }
    placeDecor(this.decor, cam.x, cam.y, this.two ? WIDE : 1);

    this.drawYard(dt);
    for (const h of this.heroes) {
      if (h.gone) { h.hide(); continue; }
      this.drawHero(h, dt);
      h.hpBar.actor.x = h.x; h.hpBar.actor.y = h.y - 50;
      h.hpBar.value = h.down ? h.help : clamp(h.hp / h.maxHp, 0, 1);
      if (h.up.barrier) {
        h.aura.visible = !h.down;
        h.aura.x = h.x; h.aura.y = h.y;
        h.aura.scaleX = h.aura.scaleY = h.auraSize / 92;
        h.aura.angle = this.time * 9;
        h.aura.alpha = 0.5;
      }
      this.drawPad(h);
    }
    if (this.marker.length) this.drawMarker();

    for (const f of this.live) if (f.on) this.drawFoe(f, 0);
    for (const f of this.fading) if (!f.on && f.out > 0) { f.out -= dt; if (f.out <= 0) { f.fig.show(false); f.shade.x = HIDDEN; } else this.drawFoe(f, 1 - f.out / OUT); }
    if (this.fading.length) this.fading = this.fading.filter((f) => !f.on && f.out > 0);

    if (this.gloom) {
      const boss = this.live.find((f) => f.kind === 'boss' && f.on);
      if (boss) { this.gloom.x = boss.x; this.gloom.y = boss.y - 30; }
      if ((this.gloomLeft -= dt) <= 0 || !boss) {
        this.gloom.stop(); this.gloom = null;
        // Afterwards a thin smoke stays with him.
        if (boss) { this.gloom = fire.emitter(E.SMOULDER, { x: boss.x, y: boss.y, rate: 5, layer: LAYER.foe - 1 }); this.gloomLeft = 999; }
      }
    }

    const left = Math.ceil(RUN_SECONDS - this.time);
    if (left !== this.shownSecond) { this.shownSecond = left; this.timeText.setText(clock(left)); }
  }
  private drawPad(h: Hero): void {
    h.showPad(!!h.pad);
    if (!h.pad) return;
    const cam = this.ctx.camera, { k } = this, dx = h.tip.x - h.pad.x, dy = h.tip.y - h.pad.y, l = Math.max(1, Math.hypot(dx, dy) / 46);
    h.padRing.x = h.pad.x * k + cam.x; h.padRing.y = h.pad.y * k + cam.y;
    h.padKnob.x = h.padRing.x + (dx / l) * k; h.padKnob.y = h.padRing.y + (dy / l) * k;
  }
  private drawMarker(): void {
    const o = this.other(this.me), cam = this.ctx.camera, dx = o.x - cam.x, dy = o.y - cam.y, out = !o.gone && (Math.abs(dx) > W / 2 - 4 || Math.abs(dy) > H / 2 - 4);
    const x = clamp(dx, -W / 2 + 46, W / 2 - 46), y = clamp(dy, -H / 2 + 130, H / 2 - 190);
    for (const a of this.marker) { a.visible = out; a.x = cam.x + x; a.y = cam.y + y; a.alpha = o.down ? 0.6 + 0.3 * Math.sin(this.time * 3) : 0.85; }
  }


  private drawHero(h: Hero, dt: number): void {
    if (h.down) { this.drawDown(h); return; }
    const v = Math.hypot(h.vx, h.vy), moving = Math.min(1, v / 110), side = v > 1 ? Math.abs(h.vx) / v : 1;
    const s = Math.sin(h.walk), c = Math.cos(h.walk), idle = Math.sin(this.time * 2.2) * (1 - moving);
    // The legs swing when he walks to the side and lift when he walks up or down the picture.
    const swing = 36 * moving * (0.25 + 0.75 * side), lift = 6 * moving;
    h.fig.pose(1, s * swing, 0, Math.max(0, c) * lift);
    h.fig.pose(2, -s * swing, 0, Math.max(0, -c) * lift);
    const step = s * s * 2.5 * moving, rise = step + idle * 0.8;
    // Seen from behind while he walks up the picture. The limits differ, so that he does not turn to and fro.
    h.away = h.away ? h.vy > 40 && h.vy > Math.abs(h.vx) : h.vy > 80 && h.vy > Math.abs(h.vx) * 1.5;
    h.fig.pose(3, -s * 1.6 * moving, 0, rise, 1 - idle * 0.008, 1 + idle * 0.014);
    h.fig.pose(4, -s * 1.6 * moving, 0, rise, 1 - idle * 0.008, 1 + idle * 0.014);

    // The arm: hangs and swings, is drawn back shortly before a throw, follows through after it.
    h.thrown += dt;
    const beat = 0.62 * Math.pow(0.87, h.up.haste), calm = Math.min(1, beat / 0.5), near = h.shotTimer < 0.2 && h.thrown > 0.12 ? this.nearest(h, 1, 430)[0] : undefined;
    let want = -48 + s * 16 * moving + idle * 4, quick = 7;
    if (h.thrown < 0.16) { want = this.reachTo(h, h.aim) - 16 * calm; quick = 20; }
    else if (near) { want = clamp(this.reachTo(h, Math.atan2(near.y - h.y, near.x - h.x)) + 48 * calm, -60, 140); quick = 13; }
    h.arm += (want - h.arm) * (1 - Math.exp(-dt * quick));
    h.fig.pose(0, h.arm, 0, rise); h.fig.pose(5, h.arm, 0, rise);

    const lean = -h.vx * 0.022 - h.flip * (h.thrown < 0.2 ? Math.sin((h.thrown / 0.2) * Math.PI) * 5 * calm : 0);
    h.fig.order(this.hidden(h.x, h.y - FEET, 14) ? LAYER.prop - 0.5 + h.seat * 0.1 : LAYER.hero + h.seat * 0.1);
    h.fig.put(h.x, h.y, h.flip, TALL, TALL, lean);
    const throwing = h.thrown < 0.3;
    h.fig.only(0, h.away && throwing); h.fig.only(3, !h.away); h.fig.only(4, h.away); h.fig.only(5, !h.away);
    // While nothing can hurt him a calm light lies around him; the figure itself neither blinks nor fades.
    h.guard.x = h.x; h.guard.y = h.y; h.guard.alpha += (clamp(h.safe * 2.5, 0, 0.75) - h.guard.alpha) * (1 - Math.exp(-dt * 14));
    h.shade.x = h.x; h.shade.y = h.y - FEET - 3; h.shade.scaleX = 1 - step * 0.03;

    // Light gathers in the hand and is brightest when the charm leaves it.
    const from = this.hand(h), load = clamp(1 - h.shotTimer / beat, 0, 1), flash = Math.max(0, 1 - h.thrown / 0.2);
    h.glow.x = from.x; h.glow.y = from.y + step;
    h.glow.scaleX = h.glow.scaleY = 0.13 + 0.09 * load + 0.16 * flash;
    h.glow.alpha = h.away && !throwing ? 0 : 0.35 + 0.45 * load + 0.2 * flash;

    // Dust at every step; light feet after a gate.
    h.stepTimer -= dt * (v > 60 ? 1 : 0);
    if (h.stepTimer <= 0) { h.stepTimer = h.boost > 0 ? 0.07 : 0.29; fire.burst(h.boost > 0 ? E.FLEET : E.DUST, h.x - h.flip * 6, h.y - FEET, { layer: LAYER.shadow + 0.5 }); }
  }

  /** `gone` runs from 0 to 1 while a banished yokai fades. */
  private drawFoe(f: Foe, gone: number): void {
    const hop = f.kind === 'umbrella' && f.step ? Math.sin(clamp(1 - f.act / HOP, 0, 1) * Math.PI) : 0;
    const duck = f.kind === 'umbrella' && !f.step ? clamp(1 - f.act / 0.22, 0, 1) + clamp((f.act - 0.42) / 0.18, 0, 1) * 0.8
      : f.kind === 'ink' ? clamp(1 - f.act / 0.55, 0, 1) : f.kind === 'boss' ? (f.step === 1 || f.step === 3 ? clamp(1 - f.act / 0.7, 0, 1) : f.step === 4 ? 0.8 : 0) : 0;
    const turn = f.kind === 'crow' ? (Math.atan2(f.vy, f.vx) * 180) / Math.PI - (f.flip < 0 ? 180 : 0)
      : f.kind === 'boss' ? clamp(-f.vx * 0.02, -9, 9) + (f.step === 4 ? Math.sin(f.age * 3) * 5 : 0) : 0;
    const half = f.r * (f.kind === 'boss' || f.kind === 'wall' ? 1.2 : 1.32), air = f.kind === 'crow' ? 1.5 : hop, size = f.size * (1 - gone * (f.well ? 0.75 : 0.3)) * (this.two ? 0.3 + 0.7 * f.born : 1);
    if (gone) {
      f.fig.alpha((1 - gone) * (1 - gone * 0.4));
      // Down the well, or up and away.
      if (f.well) { f.x += (f.well.x - f.x) * 0.2; f.y += (f.well.y + 6 - f.y) * 0.2; } else f.y += 0.5;
    }
    if (f.kind !== 'boss') f.fig.order((this.hidden(f.x, f.y - f.r, f.r * 0.6) && f.kind !== 'crow' ? LAYER.foe : LAYER.prop + 1) + KIND_ORDER[f.kind] * 0.5);
    animate(f.fig, f.kind, { x: f.x, y: f.y, flip: f.flip, size, age: f.age, punch: gone ? 1 - gone : f.punch, air: hop, duck, turn, lean: hop });
    const s = f.shade;
    s.x = f.x; s.y = f.y - half; s.scaleX = s.scaleY = (f.r / 27) * (1 - air * 0.25); s.alpha = (1 - gone) * (1 - air * 0.3);
  }

  // ───── menus ─────

  private showBoss(on: boolean): void { this.bossFrame.visible = this.bossBar.actor.visible = this.bossName.visible = on; }

  /** A menu over the field. `x` moves it to the side of one of two, who then alone may use it. */
  private openMenu(w: number, h: number, direct: boolean, only = -1, x = 0): Menu {
    this.mode = 'menu';
    return this.lay(w, h, direct, only, x);
  }
  private lay(w: number, h: number, direct: boolean, only = -1, x = 0): Menu {
    for (const q of this.heroes) { q.pad = null; q.showPad(false); }
    this.showBanner(false);
    this.showBoss(false);
    const { camera } = this.ctx, m = new Menu(this.ctx, camera.x + x * this.k, camera.y, w, h, { direct, k: this.k, only });
    if (!this.menus.length) m.shade('#080a18c4');
    this.menus.push(m);
    return m;
  }
  private closeMenus(): void { for (const m of this.menus) m.close(); this.menus = []; this.ctx.platform.mayLeave(false); }
  private resume(): void {
    this.closeMenus(); this.mode = 'play';
    this.showBoss(this.live.some((f) => f.on && f.kind === 'boss'));
    if (this.bannerLeft > 0) this.showBanner(true);
  }

  private openPause(): void {
    sfx(this.ctx, 'tap');
    const m = this.openMenu(330, 72, true);
    this.ctx.platform.mayLeave(true);
    m.text(155, this.t.pause, 54, PAL.text, 0, { font: 'brush', ...GILT });
    m.button(55, this.t.resume, () => this.resume(), true);
    m.button(-32, this.t.retry, () => this.ctx.goto('play', this.two ? 'two' : 'one'), false, 0.04);
    m.button(-119, this.t.home, () => this.ctx.goto('title'), false, 0.08);
    this.seals(m);
  }
  /** The seals collected so far, for two one above the other. */
  private seals(m: Menu): void {
    this.heroes.forEach((h, row) => {
      const got = UP_LIST.filter((id) => id !== 'peach' && h.up[id] > 0), wide = this.two ? 10 : 5, size = this.two ? 0.5 : 0.68, step = this.two ? 50 : 76;
      got.forEach((id, i) => {
        const x = ((i % wide) - (Math.min(wide, got.length - Math.floor(i / wide) * wide) - 1) / 2) * step, y = this.two ? 335 - row * 86 : 325 - Math.floor(i / wide) * 80;
        m.picture(x, y, 'icon-' + id, size);
        m.text(y - (this.two ? 33 : 42), String(h.up[id]), this.two ? 18 : 21, h.seat ? '#7fe0f0' : PAL.gold, x);
      });
    });
  }

  private openLevelUp(): void {
    this.queued--;
    sfx(this.ctx, 'level', 0.8);
    if (!this.two) { this.offer(this.me, (id) => { this.learn(this.me, id); this.resume(); this.breathe(this.me); }); return; }
    // At one device both choose at the same time, each on their own side.
    let left = this.heroes.length;
    const veil = this.openMenu(330, 72, false), title = veil.text(322, this.t.level + ' ' + (this.level - this.queued), 58, PAL.gold, 0, { font: 'brush', ...GILT });
    title.scaleX = title.scaleY = 0.4 * this.k;
    void title.tween({ scaleX: this.k, scaleY: this.k }, 0.3, 'back');
    for (const h of this.heroes) veil.line(258, h.seat ? this.t.blue : this.t.red, 25, 240, h.seat ? '#7fe0f0' : '#ff9a86', h.seat ? 134 : -134);
    for (const h of this.heroes) this.offer(h, (id) => {
      this.learn(h, id);
      veil.text(158, this.t.chosen, 30, PAL.gold, h.seat ? 134 : -134, { font: 'brush', ...GILT });
      if (--left > 0) return;
      this.resume();
      for (const q of this.heroes) if (q.stands) this.breathe(q);
    });
  }
  /** Three powers for one hero to choose from. */
  private offer(h: Hero, fn: (id: UpId) => void): void {
    const { random } = this.ctx, side = this.two && !this.link;
    const open = random.shuffle((Object.keys(UPGRADES) as UpId[]).filter((id) => id !== 'peach' && h.up[id] < UPGRADES[id].max));
    const picks = open.slice(0, 3);
    // Early on, always offer at least one attack the player does not have yet.
    const fresh = open.filter((id) => WEAPONS.indexOf(id) >= 0 && !h.up[id]);
    if (this.level <= 4 && fresh.length && !picks.some((id) => fresh.indexOf(id) >= 0)) picks[random.int(0, 2)] = fresh[0];
    while (picks.length < 3) { picks.push('peach'); if (!this.two) break; }

    const w = side ? 256 : 486, tall = side ? 142 : 132, m = this.openOffer(w, tall, h, side), { k } = m;
    if (!side) {
      const title = m.text(322, this.t.level + ' ' + (this.link ? this.opened + 1 : this.level), 58, PAL.gold, 0, { font: 'brush', ...GILT });
      title.scaleX = title.scaleY = 0.4;
      void title.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back');
      m.text(266, this.t.choose, 25, '#e6d9b8');
    }
    picks.forEach((id, i) => {
      const u = UPGRADES[id], y = 158 - i * (side ? 154 : 150);
      const label = (x: number, dy: number, text: string, size: number, color: Color, room = 0): Actor => {
        const a = m.spawn(x, y + dy, { text: { text, size, color, align: 'center', font: size > 26 || (side && size > 20) ? 'brush' : 'text', ...(room < 0 ? { width: -room } : {}) } }, LAYER.label);
        if (room > 0 && a.width > room) a.scaleX = a.scaleY = (k * room) / a.width;
        return a;
      };
      const tag = this.t.level + ' ' + (h.up[id] + 1), known = h.up[id] > 0;
      if (side) {
        const extras = [m.spawn(-82, y + 24, picture('icon-' + id, 0.68), LAYER.box + 1), label(38, 32, u.name[this.lang], 25, '#241a12', 150), label(0, -34, u.desc[this.lang], 17, PAL.soot, -216)];
        if (id !== 'peach') extras.push(label(38, 6, known ? tag : this.t.isNew, 17, known ? '#1d7566' : '#b5301f'));
        m.item(y, w, tall, 'card', () => fn(id), extras, i * 0.05);
        return;
      }
      const icon = IMAGES['icon-' + id]
        ? [m.spawn(-178, y, picture('icon-' + id), LAYER.box + 1)]
        : [m.spawn(-178, y, { shape: { kind: 'circle', radius: 42, color: u.color } }, LAYER.box + 1), label(-178, 0, u.seal, 44, PAL.paper)];
      const extras = [
        ...icon,
        label(42, 22, u.name[this.lang], 34, '#241a12'),
        label(42, -24, u.desc[this.lang], 21, PAL.soot),
      ];
      if (id !== 'peach') extras.push(label(178, 34, known ? tag : this.t.isNew, 20, known ? '#1d7566' : '#b5301f'));
      m.item(y, w, tall, 'card', () => fn(id), extras, i * 0.05);
    });
  }
  private openOffer(w: number, tall: number, h: Hero, side: boolean): Menu {
    if (this.link) return this.lay(w, tall, false);
    return this.openMenu(w, tall, false, side ? h.seat : -1, side ? (h.seat ? 134 : -134) : 0);
  }

  private learn(h: Hero, id: UpId): void {
    h.up[id]++;
    if (h.down || !h.mine) return;
    if (id === 'sake') this.heal(h, 35);
    if (id === 'peach') this.heal(h, h.maxHp / 2);
  }
  /** A short safe moment and a push outwards, because the player's eyes were on the cards. */
  private breathe(h: Hero): void {
    h.safe = Math.max(h.safe, 0.6);
    for (const f of this.live) {
      const dx = f.x - h.x, dy = f.y - h.y, d = Math.hypot(dx, dy) || 1;
      if (f.kind !== 'boss' && d < 170) { f.kx += (dx / d) * 420; f.ky += (dy / d) * 420; }
    }
    fire.burst(E.RISE, h.x, h.y);
  }

  // ───── together over the network ─────

  private connect(link: Link): void {
    link.onEvent = (e, seat, again) => this.hear(e, seat, again);
    link.onTold = (t, seat, age) => this.heed(t, this.heroes[seat], age);
    link.onGone = (seat) => { const h = this.heroes[seat]; if (!h || h.mine || h.gone) return; h.gone = true; h.down = false; if (this.resting === seat) this.resting = -1; this.choosing.delete(seat); this.hint(this.t.left, 4); };
    // This page was loaded anew in the middle of the night: what was sent comes again, and the partner says where all are.
    if (link.wait <= 0) { this.wondering = 2.5; hush(true); link.tell('ask'); }
  }

  /** What this page shares many times a second. */
  private tell(): Told {
    const h = this.me, r = Math.round, still = this.held !== '' || this.mode !== 'play', f: number[][] = [];
    if (!still) {
      // Not all yokai at once: a dozen now, the next dozen in the next breath.
      const own = this.live.filter((q) => q.on && this.leads(q) && !(q.kind === 'boss' && q.step === 2));
      for (let i = 0; i < Math.min(12, own.length); i++) {
        const q = own[(this.turnOf + i) % own.length];
        f.push(q.kind === 'umbrella' ? [q.id, r(q.x), r(q.y), q.step, r(q.act * 100), r(q.vx), r(q.vy)] : [q.id, r(q.x), r(q.y)]);
      }
      this.turnOf = own.length ? (this.turnOf + 12) % own.length : 0;
    }
    return { h: [r(h.x), r(h.y), r(h.vx), r(h.vy), Math.ceil(h.hp), still ? 1 : 0], t: r(this.time * 100) / 100, f };
  }
  /** What the other page has shared. */
  private heed(t: Told, h: Hero | undefined, age: number): void {
    if (!h || h.mine) return;
    const [x, y, vx, vy, hp, still] = t.h;
    if (still) age = 0;
    if (!h.told) { h.x = x; h.y = y; }
    h.told = { x, y, vx, vy, age };
    if (!h.down) h.hp = hp;
    if (!still) this.clockTo = Math.max(this.clockTo, t.t + age);
    for (const [id, fx, fy, step, act, sx, sy] of t.f) {
      const f = this.records.get(id)?.f;
      if (!f || !f.on || f.id !== id || this.leads(f)) continue;
      if (step !== undefined) { f.step = step; f.act = act / 100 - age; f.vx = sx; f.vy = sy; }
      const go = f.kind === 'umbrella' && !f.step ? 0 : age;
      this.place(f, fx + f.vx * go, fy + f.vy * go);
    }
  }
  private place(f: Foe, x: number, y: number): void {
    f.ex = x - f.x; f.ey = y - f.y;
    // Too far to walk: it goes out here and comes up there.
    if (Math.hypot(f.ex, f.ey) > 240) { f.x = x; f.y = y; f.ex = f.ey = 0; f.born = 0; }
  }

  /** An event of the other page, or one of this player's own from before a reload (`again`). */
  private hear(e: Event, seat: number, again: boolean): void {
    const h = this.heroes[seat], n = e.slice(1) as number[];
    if (!h) return;
    switch (e[0]) {
      case 'yokai': {
        const [id, kind, x, y, elite, full, act, age, to] = n;
        if (Math.floor(id / 1e5) === this.me.seat) this.nextId = Math.max(this.nextId, (id % 1e5) + 1);
        if (this.records.has(id)) break;
        const f = this.foes[KIND_LIST[kind]].take();
        if (!f) { this.records.set(id, { hp: full, kind: KIND_LIST[kind], elite: !!elite, dead: false, f: null }); break; }
        f.x = x; f.y = y; f.elite = !!elite; f.hp = f.full = full; f.act = act / 100; f.age = age / 100; f.to = to;
        this.ready(f, id);
        break;
      }
      case 'd': {
        const [id, damage, kx, ky] = n, known = this.records.get(id);
        if (!known) break;
        known.hp = tenth(known.hp - damage);
        const f = known.f && known.f.on && known.f.id === id ? known.f : null;
        if (f) { f.hp = known.hp; f.kx += kx; f.ky += ky; f.punch = Math.max(f.punch, 0.6); if (f.kind === 'boss') this.bossBar.value = Math.max(0, f.hp / f.full); }
        if (known.hp > 0 || known.dead) break;
        if (f) { this.banish(f, h); break; }
        known.dead = true; this.count(h);
        if (known.kind === 'boss') this.bossDown = true;
        break;
      }
      case 'soul': {
        const [key, value] = n;
        if (value) this.credit(key, value, true); else this.picked.add(key);
        for (const kind of ['gem', 'gemBig', 'peach'] as const) for (const g of this.gems[kind].items) if (g.on && g.key === key) { g.on = false; g.fig.show(false); }
        break;
      }
      case 'peach': this.nextId = Math.max(this.nextId, again ? (n[0] % 1e5) + 1 : 0); this.addGem('peach', n[1], n[2], 0, n[0]); break;
      case 'moment': this.announce(n[0]); break;
      case 'boss': {
        const f = this.live.find((q) => q.on && q.kind === 'boss');
        if (!f) break;
        const [what, x, y, a, turn] = n;
        this.place(f, x, y);
        f.turn = turn / 1000;
        if (what === 3) { f.x = x; f.y = y; f.ex = f.ey = 0; this.crash(f); } else this.attack(f, what, a / 1000);
        break;
      }
      case 'turn': { const f = this.records.get(n[0])?.f; if (f && f.id === n[0]) f.to = n[1]; break; }
      case 'use': this.use(this.things[n[0]], h); break;
      case 'well': this.fill(this.things[n[0]]); break;
      case 'over': this.nextId = Math.max(this.nextId, again ? (n[1] % 1e5) + 1 : 0); this.overflow(this.things[n[0]], n[2], n[1]); break;
      case 'level':
        if (n[0] !== this.opened + 1) break;
        this.opened = n[0]; this.limit = CHOICE;
        this.choosing = new Set(this.heroes.filter((q) => !q.gone && (q.mine || !q.asleep)).map((q) => q.seat));
        break;
      case 'learn': this.learn(h, UP_LIST[n[0]]); if (n[1] === this.opened) this.choosing.delete(seat); break;
      case 'rest': if (n[0]) { if (this.resting < 0) this.resting = seat; } else if (this.resting === seat) this.resting = -1; break;
      case 'down': this.lieDown(h); break;
      case 'up': this.rise(h); break;
      case 'state': if (again) { h.hp = n[0]; h.x = n[1]; h.y = n[2]; } this.time = Math.max(this.time, n[3] / 10); break;
      case 'ask': if (!again) this.answer(); break;
      case 'here': if (!again) this.learnPlaces(n); break;
      case 'end': this.end({ win: !!n[0], bossDown: !!n[1], time: n[2] / 10, kills: n[3], level: n[4], score: n[5], two: { kills: [n[6], n[7]], online: true, me: this.me.seat } }); break;
    }
  }
  /** Tells a page that was loaded anew where everything is. */
  private answer(): void {
    const r = Math.round, foes = this.live.filter((f) => f.on), souls = [...this.gems.gem.items, ...this.gems.gemBig.items, ...this.gems.peach.items].filter((g) => g.on && g.key);
    this.link!.tell('here', r(this.time * 100), foes.length, ...foes.flatMap((f) => [f.id, r(f.x), r(f.y)]), souls.length, ...souls.flatMap((g) => [g.key, r(g.x), r(g.y)]), ...this.things.flatMap((p) => [r(p.on * 10), r(p.rest * 10), p.taken]));
  }
  private learnPlaces(n: number[]): void {
    if (this.wondering <= 0) return;
    let i = 0;
    this.time = Math.max(this.time, n[i++] / 100);
    const seen = new Set<number>();
    for (let c = n[i++]; c > 0; c--, i += 3) { const f = this.records.get(n[i])?.f; seen.add(n[i]); if (f && f.on && f.id === n[i]) { f.x = n[i + 1]; f.y = n[i + 2]; f.ex = f.ey = 0; } }
    // A crow that has long flown away is not told of.
    for (const f of this.live) if (f.on && f.kind === 'crow' && !seen.has(f.id)) this.drop(f);
    const at = new Map<number, [number, number]>();
    for (let c = n[i++]; c > 0; c--, i += 3) at.set(n[i], [n[i + 1], n[i + 2]]);
    for (const kind of ['gem', 'gemBig', 'peach'] as const) for (const g of this.gems[kind].items) { const p = g.on && at.get(g.key); if (p) { g.x = p[0]; g.y = p[1]; } }
    for (const p of this.things) { p.on = n[i++] / 10; p.rest = n[i++] / 10; p.taken = n[i++]; }
    this.wondering = 0;
  }

  /** Everything that has to do with the other page. True while the field stands still. */
  private hold(dt: number): boolean {
    const link = this.link!, o = this.other(this.me);
    if (this.wondering > 0 && ((this.wondering -= dt) <= 0 || link.cut !== 'no')) this.wondering = 0;
    if (this.wondering <= 0) hush(false);
    const was = o.asleep;
    o.asleep = !o.gone && link.wait <= 0 && !link.awake(o.seat);
    if (o.asleep && !was) { this.choosing.delete(o.seat); if (this.resting === o.seat) this.resting = -1; }
    const now: Held = link.cut === 'lost' ? 'lost' : link.cut === 'down' ? 'down' : link.wait > 0 ? 'soon' : this.wondering > 0 ? 'where'
      : this.choosing.has(this.me.seat) ? 'level' : this.resting === this.me.seat ? 'rest' : this.choosing.size ? 'other' : this.resting >= 0 ? 'partner' : '';
    if (now !== this.held) this.change(now);
    if (now === 'soon') {
      const left = Math.ceil(link.wait);
      if (left !== this.lastCount) { this.lastCount = left; this.hint(String(left), 1); this.banner.scaleX = this.banner.scaleY = 1.5; sfx(this.ctx, 'tap', 0.6); }
      this.draw(dt);
    }
    if (now === 'level' && (this.limit -= dt) <= 0) this.menus[0]?.choose();
    for (const m of this.menus) m.update(dt);
    if (now) return true;

    // The clock of the page that is ahead counts.
    this.clockTo += dt;
    const lag = this.clockTo - this.time;
    if (lag > 0.6) this.time = this.clockTo; else if (lag > 0) this.time += lag * Math.min(1, dt * 3);
    if ((this.hpDue -= dt) <= 0) { this.hpDue = 2; link.tell('state', Math.ceil(this.me.hp), Math.round(this.me.x), Math.round(this.me.y), Math.round(this.time * 10)); }
    // A new level opens on both pages when the word comes back, so both stop at the same place.
    this.asked -= dt;
    if (this.lead && this.level - 1 > this.opened && this.asked <= 0) { this.asked = 2; link.tell('level', this.opened + 1); }
    return false;
  }
  private change(now: Held): void {
    const chose = this.held === 'level' || this.held === 'other';
    this.held = now;
    this.closeMenus();
    if (now === '') {
      this.showBoss(this.live.some((f) => f.on && f.kind === 'boss'));
      this.showBanner(false); this.bannerLeft = 0;
      if (chose) for (const q of this.heroes) if (q.stands) this.breathe(q);
      if (this.hintStep === 0) this.hint(this.byDevice(this.t.hintMove), 60);
      return;
    }
    if (now === 'soon') return;
    if (now === 'level') {
      sfx(this.ctx, 'level', 0.8);
      this.offer(this.me, (id) => { this.learn(this.me, id); this.link!.tell('learn', UP_LIST.indexOf(id), this.opened); this.choosing.delete(this.me.seat); });
      return;
    }
    const m = this.lay(330, 72, true);
    if (now === 'rest') {
      this.ctx.platform.mayLeave(true);
      m.text(155, this.t.pause, 54, PAL.text, 0, { font: 'brush', ...GILT });
      m.button(55, this.t.resume, () => this.link!.tell('rest', 0), true);
      m.button(-32, this.t.leave, () => { this.link!.room.leave(); this.ctx.goto('title'); }, false, 0.04);
      this.seals(m);
      return;
    }
    m.line(40, { lost: this.t.lost, down: this.t.cut, where: this.t.connecting, other: this.t.pickOther, partner: this.t.partnerRest }[now], 32, 480, PAL.text, 0, { font: 'brush', ...GILT });
    if (now === 'lost' || now === 'down' || now === 'partner') m.button(-60, now === 'partner' ? this.t.leave : this.t.home, () => { this.link!.room.leave(); this.ctx.goto('title'); }, false, 0.1);
  }

  // ───── ending ─────

  /** Two: the night is lost when nobody stands, and won at dawn or without its lord. One page says it for both. */
  private judge(dt: number): void {
    this.fallen = this.heroes.some((h) => h.stands) ? 0 : this.fallen + dt;
    const win = this.bossDown || this.time >= RUN_SECONDS;
    if (!this.done && this.lead && (win || this.fallen > 1.2)) {
      this.done = true;
      const o: Outcome = { win, bossDown: this.bossDown, time: Math.min(RUN_SECONDS, this.time), kills: this.kills, level: this.level, score: this.score, two: { kills: [this.heroes[0].kills, this.heroes[1].kills], online: !!this.link, me: this.me.seat } };
      if (this.link) this.link.tell('end', win ? 1 : 0, o.bossDown ? 1 : 0, Math.round(o.time * 10), o.kills, o.level, o.score, ...o.two!.kills); else this.end(o);
      return;
    }
    if (!this.link && this.queued > 0 && !this.done) this.openLevelUp();
  }
  private outcome: Outcome | null = null;
  private end(o: Outcome): void {
    if (this.outcome) return;
    this.outcome = o;
    this.closeMenus();
    if (this.link?.room.me.host && this.link.room.phase === 'playing') this.link.room.finish();
    if (o.win) { this.finish(true); return; }
    this.mode = 'over';
    this.showBoss(false); this.charge.visible = false;
    this.music.stop();
    sfx(this.ctx, 'over', 0.9);
    this.hint(this.t.bothDown, 9);
    this.ctx.time.after(1.8, () => this.leave(false));
  }

  private fall(): void {
    const h = this.me;
    this.mode = 'dying';
    h.hide();
    this.freeze = 0.12;
    fire.burst(E.FALL, h.x, h.y);
    this.music.stop();
    sfx(this.ctx, 'over', 0.9);
    this.ctx.time.after(1.2, () => {
      if (!this.revived && this.ctx.platform.ads.rewardReady) this.openRevive();
      else this.leave(false);
    });
  }

  private openRevive(): void {
    const m = this.openMenu(330, 72, false);
    m.text(155, this.t.reviveTitle, 48, PAL.text, 0, { font: 'brush', ...GILT });
    m.text(95, this.t.dawnIn + ' ' + clock(RUN_SECONDS - this.time), 26, PAL.gold);
    m.button(0, this.t.revive, () => {
      void this.ctx.platform.ads.reward().then((ok) => { if (ok) this.revive(); else this.leave(false); });
    }, true);
    m.button(-90, this.t.giveUp, () => this.leave(false), false, 0.05);
  }

  private revive(): void {
    const h = this.me;
    this.revived = true;
    h.hp = h.maxHp * 0.6;
    h.hpBar.actor.visible = true;
    for (const f of this.live) if (f.kind !== 'boss' && !f.elite) { fire.burst(E.dissolve(KINDS[f.kind].color, f.r * 2), f.x, f.y); this.drop(f); }
    this.live = this.live.filter((f) => f.on);
    for (const b of this.bullets.items) if (b.on) { b.on = false; b.fig.show(false); }
    h.safe = 2.5;
    this.resume();
    this.heal(h, 0);
  }

  private finish(win: boolean): void {
    if (this.mode === 'over') return;
    this.mode = 'over';
    this.showBoss(false); this.showBanner(false); this.charge.visible = false;
    for (const h of this.heroes) h.showPad(false);
    this.music.stop();
    sfx(this.ctx, 'dawn', 0.9);
    fire.emitter(E.PETALS, { x: this.ctx.camera.x + 120, y: this.ctx.camera.y + 200, rate: 26, layer: LAYER.label });
    // Daylight washes over the field and the remaining yokai fade.
    for (const f of this.live) if (f.on) f.fig.alpha(0.35);
    const cam = this.ctx.camera;
    const light = this.ctx.world.spawn({ x: cam.x, y: cam.y, shape: { kind: 'rect', width: W * 1.4 * this.k, height: H * 1.2 * this.k, color: '#ffd9a0' }, layer: LAYER.shade });
    light.alpha = 0;
    void light.tween({ alpha: 1 }, 1.6, 'in');
    this.ctx.time.after(1.8, () => this.leave(win));
  }

  private leave(win: boolean): void {
    this.mode = 'over';
    const o: Outcome = this.outcome ?? { win, bossDown: this.bossDown, time: Math.min(RUN_SECONDS, this.time), kills: this.kills, level: this.level, score: this.score };
    this.closeMenus();
    this.ctx.goto('result', o);
  }
}
