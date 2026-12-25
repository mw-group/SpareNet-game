// Karakuri Clash: wooden puppets duel on a small theatre stage, one against one.
//
// fighters.ts  every move of the four puppets as numbers
// rules.ts     the fight itself, in steps of 1/60 second, without pictures
// ai.ts        the computer opponent
// poses.ts     how the puppets stand and strike; figure.ts moves their parts
// look.ts      pictures, colours, panels; words.ts every word in three languages; kit.ts small helpers
// duel.ts      one fight on two machines; pace.ts keeps them side by side; link.ts sends and hears; friends.ts the room

import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { fx, type ParticleDef } from '../../../engine/api/fx';
import { skin } from '../../../engine/api/skin';
import { Brain, type Skill } from './ai';
import { learn, ORDER, type FighterDef, type FighterId, type MoveId } from './fighters';
import { Figure } from './figure';
import { COLORS, IMAGES, LACQUER, stageOf, TINT, type StageId } from './look';
import { Fight, FULL_HP, FULL_METER, KEY, type Fig, type Happening, type Shot } from './rules';
import { BUTTONS, HOW, ROLES, TEXT, THEATRE, type Words } from './words';
import { hear, MUSIC, SOUNDS } from './sounds';
import { choice, CLOSE, FLOOR, Focus, H, type Item, langOf, type Lang, PLAYERS, rect, scenery, SIDE, stand, STEP, W, write } from './kit';
import { codeScene, invitation, pairScene, roomScene, tally, noteWin } from './friends';
import type { Duel } from './duel';
import { Link } from './link';

const FONTS = {
  num: 'fonts/sign.ttf',
  sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' },
  title: { ja: 'fonts/title.ttf', en: 'fonts/sign.ttf', zh: 'fonts/title-zh.ttf' },
};


// ───────── Light and dust ─────────

const chips = (color: string[], n: number, speed: number): ParticleDef => ({ look: 'shard', count: n, life: [0.35, 0.75], speed: [speed * 0.4, speed], gravity: 900, size: [13, 6], color, pickColor: true, spin: [200, 700], alpha: [1, 1, 0] });

function blow(power: number, tint: string): ParticleDef[] {
  const big = Math.min(2, 0.7 + power * 0.45);
  return [
    { look: 'soft', count: 1, life: 0.13, size: [80 * big, 130 * big], color: '#fff2c8', alpha: [0.95, 0], glow: true },
    { look: 'spark', count: Math.round(6 + power * 5), life: [0.16, 0.34], speed: [190 * big, 460 * big], drag: 4, size: [30 * big, 5], color: ['#ffffff', '#ffd77a', tint], face: 'flight', glow: true },
    { look: 'ring', count: 1, life: 0.24, size: [20 * big, 128 * big], grow: 'out', color: tint, alpha: [0.75, 0] },
  ];
}
const BLOCKED: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.2, size: [22, 84], grow: 'out', color: '#a9e4ff', alpha: [0.85, 0] },
  { look: 'spark', count: 7, life: [0.12, 0.26], speed: [120, 300], drag: 4, size: [20, 4], color: ['#ffffff', '#8fd6ff'], face: 'flight', glow: true },
];
const DUST: ParticleDef = { look: 'smoke', count: 7, life: [0.3, 0.6], speed: [30, 110], angle: 90, spread: 170, area: 14, drag: 3, gravity: -30, size: [14, 38], color: '#e8d8bd', alpha: [0.5, 0.3, 0] };
const PAPER: ParticleDef = { look: 'paper', count: 12, life: [0.5, 1.1], speed: [120, 320], drag: 2.4, gravity: 160, size: [15, 10], color: ['#ffffff', '#ff7a4c', '#f3ead6'], pickColor: true, spin: [120, 460], alpha: [1, 1, 0] };
const FLOWER: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.22, size: [60, 170], color: '#ffe3a0', alpha: [0.9, 0], glow: true },
  { look: 'spark', count: 26, life: [0.35, 0.7], speed: [170, 330], drag: 3, gravity: 170, size: [24, 4], color: ['#ffffff', '#ffd45e', '#ff6a3c'], face: 'flight', glow: true },
  { look: 'star', count: 10, life: [0.4, 0.8], speed: [80, 210], drag: 3, gravity: 120, size: [16, 2], color: ['#ff8ad0', '#8fe3ff', '#ffe27a'], pickColor: true, glow: true },
];
const EMBER: ParticleDef = { look: 'spark', life: [0.2, 0.42], speed: [30, 120], drag: 2, gravity: 200, area: 10, size: [18, 3], color: ['#fff6cf', '#ffc24a', '#ff6a3c'], face: 'flight', glow: true };
/** What a hand, a foot or the pole leaves behind while it strikes. */
const SWEEP: ParticleDef = { look: 'soft', count: 1, life: [0.2, 0.28], size: [30, 8], sizeVary: 0.1, alpha: [0.62, 0], glow: true };
const PUFF: ParticleDef = { look: 'smoke', count: 2, life: [0.25, 0.45], speed: [10, 40], angle: 90, spread: 160, area: 6, drag: 3, gravity: -20, size: [8, 22], color: '#e8d8bd', alpha: [0.36, 0] };
/** What drifts through the air of each stage: slow, small, behind the puppets. */
const AIR: Record<StageId, [ParticleDef, number]> = {
  theatre: [{ look: 'soft', life: [5, 8], speed: [5, 16], area: 420, size: [5, 7], color: '#ffe6b0', alpha: [0, 0.6, 0.6, 0], glow: true }, 5],
  sao: [{ look: 'leaf', life: [6, 9], speed: [16, 34], angle: 250, spread: 40, area: 480, size: [17, 15], color: ['#9fd08a', '#6fae78', '#d5dc8a'], pickColor: true, spin: [20, 70], alpha: [0, 0.9, 0.9, 0] }, 2.2],
  tsubame: [{ look: 'paper', life: [6, 9], speed: [20, 44], angle: 200, spread: 30, area: 500, size: [12, 11], color: ['#fff2e0', '#ffc9a0', '#ff9a74'], pickColor: true, spin: [20, 90], alpha: [0, 0.85, 0.85, 0] }, 2],
  iwao: [{ look: 'soft', life: [5, 8], speed: [4, 14], area: 420, size: [5, 6], color: '#ffe0a0', alpha: [0, 0.7, 0.7, 0], glow: true }, 7],
  hibana: [{ look: 'spark', life: [2.5, 4], speed: [10, 26], angle: 270, spread: 60, area: 420, size: [9, 4], color: ['#ffe27a', '#ff9ad0', '#8fe3ff'], pickColor: true, face: 'flight', alpha: [0, 0.8, 0], glow: true }, 5],
};
const AURA: ParticleDef = { look: 'soft', life: [0.4, 0.8], speed: [40, 110], angle: 90, spread: 40, area: 34, gravity: -120, size: [22, 4], color: ['#fff3b0', '#ffb347', '#ff6a3c'], alpha: [0.7, 0.5, 0], glow: true };

// ───────── Showing a fight ─────────

/** Draws one fight: figures, shots, light and sound. Used by the fight itself and behind the title. */
class Show {
  figures: [Figure, Figure];
  private shots = new Map<number, { actor: Actor; stop(): void }>();
  private light: ReturnType<typeof fx>;
  private night: Actor;
  private dark = 0;
  private rest = 0;
  /** A wrong guess about the other machine moves a puppet; it glides there instead of jumping. */
  private soft = [0, 0];

  constructor(private ctx: Ctx, readonly fight: Fight, stage: StageId, private quiet = false) {
    this.light = fx(ctx, { layer: 40, limit: 700 });
    const [air, rate] = AIR[stage];
    this.light.emitter(air, { x: 0, y: 60, rate, layer: 5 });
    this.figures = [new Figure(ctx, fight.figs[0].def.id, FLOOR, 10), new Figure(ctx, fight.figs[1].def.id, FLOOR, 13, 1, fight.figs[0].def.id === fight.figs[1].def.id)];
    this.night = rect(ctx, 0, 0, 1500, 900, '#0a0614', 6);
    this.night.alpha = 0;
    this.after();
    this.draw(1);
  }

  private play(name: string, volume = 0.7, rate = 1): void { if (!this.quiet) hear(this.ctx, name, { volume, rate }); }

  /** Call after every step of the fight. */
  after(moved?: readonly [number, number]): void {
    const f = this.fight;
    this.news();
    this.figures.forEach((g, i) => {
      this.soft[i] = Math.max(-80, Math.min(80, this.soft[i] + (moved?.[i] ?? 0))) * 0.8;
      if (Math.abs(this.soft[i]) < 0.5) this.soft[i] = 0;
      const me = this.soft[i] ? { ...f.figs[i], x: f.figs[i].x + this.soft[i] } : f.figs[i];
      g.step(me, f);
      if (g.trod) this.light.burst(PUFF, me.x - me.face * 6, FLOOR + 3, { layer: 9 });
      if (g.sweep) {
        const [from, to] = g.sweep, power = Math.min(1, me.move!.dmg / 110), n = Math.min(6, 1 + Math.floor(Math.hypot(to[0] - from[0], to[1] - from[1]) / 12));
        for (let k = 1; k <= n; k++) this.light.burst(SWEEP, from[0] + ((to[0] - from[0]) * k) / n, from[1] + ((to[1] - from[1]) * k) / n, { color: ['#ffffff', TINT[g.id]], scale: Math.min(1.7, 0.7 + power), layer: 38 });
      }
      if (g.id === 'hibana') g.holding(me.state === 'attack' && Boolean(me.move?.shot) && me.t < me.move!.s);
    });
    if (this.dark > 0) this.dark--;
  }

  /** Only light and sound of what happened. */
  news(): void { for (const e of this.fight.events) this.event(e); }

  /** Call once a frame; `part` is how far the time is between two steps. */
  draw(part: number): void {
    const ctx = this.ctx, f = this.fight;
    for (const g of this.figures) g.draw(part);
    const goal = this.dark > 0 ? 0.62 : 0;
    this.night.alpha += (goal - this.night.alpha) * 0.2;
    this.night.x = ctx.camera.x;
    for (const s of f.shots) if (s.age > 0 && !this.shots.has(s.id)) this.shots.set(s.id, this.shotOf(s));
    for (const [id, v] of this.shots) {
      const s = f.shots.find((q) => q.id === id);
      if (!s) { v.stop(); v.actor.kill(); this.shots.delete(id); continue; }
      v.actor.x = s.x + (f.stop ? 0 : s.vx * (part - 1)); v.actor.y = FLOOR + s.y + (f.stop ? 0 : s.vy * (part - 1));
      v.actor.angle -= f.stop ? 0 : Math.sign(s.vx) * 7;
    }
  }

  private shotOf(s: Shot): { actor: Actor; stop(): void } {
    const big = s.move.shot!.size[1] / 40, size = 40 * Math.min(1.7, big);
    const actor = this.ctx.world.spawn(IMAGES.spark_ball
      ? { x: s.x, y: FLOOR + s.y, image: 'spark_ball', size: { width: size * 1.25, height: size * 1.25 }, layer: 30 }
      : { x: s.x, y: FLOOR + s.y, shape: { kind: 'circle', radius: size * 0.42, color: '#ffd45e' }, layer: 30 });
    const e = this.light.emitter(EMBER, { follow: actor, rate: 46 * Math.min(1.5, big), scale: Math.min(1.5, big) } as never);
    return { actor, stop: () => e.stop() };
  }

  private event(e: Happening): void {
    const light = this.light, x = e.x, y = FLOOR + e.y, who = this.fight.figs[e.side], id = who?.def.id, tint = TINT[id] ?? '#ffcf6b';
    const foe = this.fight.figs[e.side ? 0 : 1]?.def.id;
    switch (e.kind) {
      case 'hit': {
        light.burst(blow(e.power, tint), x, y);
        light.burst(foe === 'tsubame' ? { ...PAPER, count: 4 + Math.round(e.power * 2) } : chips(foe === 'iwao' ? ['#b5713c', '#7a4522', '#e0a468'] : ['#e2c49a', '#b98a55', '#f3e0c0'], 3 + Math.round(e.power * 2.4), 330), x, y);
        if (id === 'tsubame' && e.power > 1) light.burst(PAPER, x, y);
        if (e.move?.shot) light.burst(FLOWER, x, y, { scale: 0.8 });
        const power = e.power * (e.move?.hits ? 0.6 : 1);
        this.play(power > 1.3 ? 'big' : power > 0.8 ? 'heavy' : 'light', 0.75, 1 + ((e.combo ?? 1) - 1) * 0.03);
        break;
      }
      case 'guard': light.burst(BLOCKED, x, y); this.play('guard', 0.55); break;
      case 'swing': this.play(e.power > 1.2 ? 'whoosh' : 'swing', 0.35, 0.95 + (id === 'tsubame' ? 0.2 : id === 'iwao' ? -0.15 : 0)); break;
      case 'jump': light.burst(DUST, x, FLOOR + 4, { amount: 0.7 }); this.play('jump', 0.3); break;
      case 'dash': light.burst(DUST, x, FLOOR + 4); this.play('dash', 0.4); break;
      case 'land': light.burst(DUST, x, FLOOR + 4, { amount: e.power, scale: 0.8 + e.power * 0.3 }); this.play('land', 0.25 + e.power * 0.2, e.power > 1 ? 0.8 : 1); break;
      case 'throw': this.play('grab', 0.6); break;
      case 'break': light.burst(BLOCKED, x, y, { scale: 1.5 }); this.play('guard', 0.8, 0.8); break;
      case 'slam':
        light.burst(blow(e.power + 0.6, tint), x, FLOOR + 26); light.burst(DUST, x, FLOOR + 6, { amount: 2.4, scale: 1.5 });
        light.burst(chips(['#c98f56', '#8a5a30', '#f0cf9c'], 10, 430), x, FLOOR + 14);
        this.play('slam', 0.9); this.shake(3, 0.14);
        break;
      case 'shot': light.burst(FLOWER[1], x, y, { amount: 0.4, scale: 0.6 }); this.play('shot', 0.55); break;
      case 'burst': light.burst(FLOWER, x, y); this.play('burst', 0.5); break;
      case 'clash': light.burst(FLOWER, x, y, { scale: 0.9 }); this.play('burst', 0.6); break;
      case 'super':
        this.dark = 62; this.play('super', 0.85);
        light.burst([{ look: 'ring', count: 1, life: 0.5, size: [30, 330], grow: 'out', color: tint, alpha: [0.9, 0] }, { look: 'spark', count: 30, life: [0.3, 0.7], speed: [120, 420], drag: 2.4, size: [34, 4], color: ['#ffffff', '#ffe9a8', tint], face: 'flight', glow: true }], x, y);
        break;
      case 'ko': light.burst(blow(3, tint), x, FLOOR + 84, { scale: 1.3 }); this.play('ko', 1); this.shake(4, 0.2); break;
      case 'round': this.play('clap', 0.6); break;
      case 'fight': this.play('gong', 0.7); break;
      case 'time': this.play('gong', 0.8, 0.8); break;
      case 'rise': light.burst(DUST, x, FLOOR + 4, { amount: 0.6 }); break;
      case 'over': break;
    }
  }

  private shake(n: number, s: number): void { if (!this.quiet) this.ctx.camera.shake(n, s); }

  /** Light round a puppet whose gauge is full. */
  glow(dt: number): void {
    this.rest -= dt;
    if (this.rest > 0) return;
    this.rest = 0.07;
    this.fight.figs.forEach((f, i) => { if (f.meter >= FULL_METER && this.fight.phase === 'fight') this.light.burst({ ...AURA, count: 1 }, this.figures[i].hand[0] * f.face * 0.2 + f.x, FLOOR + f.y + 40, { layer: 9 }); });
  }

  confetti(x: number): void { this.light.burst('confetti', x, 120, { layer: 130 }); }
}

// ───────── Buttons of the players ─────────

/** Buttons held by these players, as bits. A press shorter than a step is kept until the next one. */
class Hands {
  private late = [0, 0];
  constructor(private ctx: Ctx) {}
  private read(n: 0 | 1, how: 'down' | 'pressed'): number {
    const i = this.ctx.input, p = PLAYERS[n];
    return (i[how](p.light) ? KEY.light : 0) | (i[how](p.kick) ? KEY.kick : 0) | (i[how](p.heavy) ? KEY.heavy : 0) | (i[how](p.special) ? KEY.special : 0);
  }
  frame(): void { for (const n of [0, 1] as const) this.late[n] |= this.read(n, 'pressed'); }
  held(n: 0 | 1): number {
    const s = this.ctx.input.stick(PLAYERS[n].move);
    const keys = (s.x < -0.38 ? KEY.left : s.x > 0.38 ? KEY.right : 0) | (s.y > 0.55 ? KEY.up : s.y < -0.5 ? KEY.down : 0) | this.read(n, 'down') | this.late[n];
    this.late[n] = 0;
    return keys;
  }
}

// ───────── Title ─────────

type Mode = 'ladder' | 'duo' | 'train' | 'net';
/** The computer that shows itself on the title and trains with the player. */
let spar!: Skill;
/** Fetches entry `i` of the board. */
const skillOf = async (ctx: Ctx, i: number): Promise<Skill> => (await ctx.content.get<{ skill: Skill }>('ladder', i)).skill;
let demo: { fight: Fight; brains: Brain[]; show: Show; acc: number } | null = null;
let focus: Focus | null = null;

function startDemo(ctx: Ctx): void {
  const a = ctx.random.int(0, 3), b = (a + ctx.random.int(1, 3)) % 4;
  const fight = new Fight(ORDER[a], ORDER[b], { rounds: 9 }), seed = ctx.random.int(1, 1e6);
  // Skip the greeting.
  for (let i = 0; i < 100; i++) fight.step(0, 0);
  demo = { fight, brains: [new Brain(spar, seed), new Brain(spar, seed + 1)], show: new Show(ctx, fight, 'theatre', true), acc: 0 };
}

const title = {
  controls: 'none' as const,
  async enter(ctx: Ctx) {
    // Every play begins here, so all scenes after it have what the puppets can do.
    learn(await ctx.content.get<Record<FighterId, FighterDef>>('fighters'));
    spar = await skillOf(ctx, 0);
    const code = invitation(ctx);
    if (code) { ctx.goto('room', { code }); return; }
    const lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [];
    // The menu stands to the left of the two who fight behind it.
    const at = -SIDE, left = at - 262;
    ctx.camera.x = at;
    ctx.audio.music('song', { volume: 0.5 });
    scenery(ctx, 'theatre');
    startDemo(ctx);
    rect(ctx, at, 0, 1500, 900, '#12081a', 60).alpha = 0.22;
    write(ctx, at, 188, TEXT.title[lang], lang === 'en' ? 84 : 98, { font: 'title', gradient: ['#fff3c4', '#f0a63a'], outline: { color: '#5a1420', width: 10 }, shadow: { color: '#00000088', dy: -7, blur: 6 } });
    write(ctx, at, 118, TEXT.sub[lang], 21, { width: 760 });
    const go = (mode: Mode) => (): void => ctx.goto('select', { mode });
    choice(ctx, items, left, 42, 330, 66, TEXT.ladder[lang], go('ladder'), 'primary');
    choice(ctx, items, left, -36, 330, 58, TEXT.duo[lang], () => ctx.goto('pair'));
    choice(ctx, items, left - 86, -110, 158, 54, TEXT.train[lang], go('train'), 'side');
    choice(ctx, items, left + 86, -110, 158, 54, TEXT.help[lang], () => ctx.goto('help'), 'side');
    const best = ctx.save.get<number>('karakuri.best', 0);
    if (best > 0) {
      s.panel({ x: left, y: -186, width: 300, height: 42, style: 'plate', layer: 109 });
      write(ctx, left - 64, -186, TEXT.best[lang], 20);
      write(ctx, left + 62, -186, String(best), 24, { font: 'num', color: COLORS.gold });
    }
    focus = new Focus(ctx, items);
  },
  update(ctx: Ctx, dt: number) {
    if (focus?.update()) return;
    if (!demo) return;
    demo.acc = Math.min(demo.acc + dt, STEP * 4);
    while (demo.acc >= STEP) {
      demo.acc -= STEP;
      const f = demo.fight;
      f.step(demo.brains[0].keys(f, 0), demo.brains[1].keys(f, 1));
      demo.show.after();
    }
    demo.show.draw(demo.acc / STEP);
  },
  leave() { demo = null; focus = null; },
};

const help = {
  controls: 'none' as const,
  enter(ctx: Ctx) {
    const lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [];
    scenery(ctx, 'theatre');
    rect(ctx, 0, 0, 1500, 900, '#12081a', 60).alpha = 0.45;
    s.panel({ x: 0, y: 14, width: 820, height: 410, layer: 100 });
    write(ctx, 0, 180, TEXT.help[lang], 40, { color: COLORS.gold });
    HOW.forEach((h, i) => write(ctx, 0, 118 - i * 60, h[lang], 20, { width: 750 }));
    choice(ctx, items, 0, -222, 220, 54, TEXT.back[lang], () => ctx.goto('title'), 'primary');
    focus = new Focus(ctx, items);
  },
  update() { focus?.update(); },
  leave() { focus = null; },
};

// ───────── Choosing ─────────

const select = {
  controls: 'none' as const,
  enter(ctx: Ctx, data?: unknown) {
    const { mode = 'ladder', first } = (data ?? {}) as { mode?: Mode; first?: FighterId };
    const lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [];
    ctx.camera.x = 0;
    scenery(ctx, 'theatre');
    rect(ctx, 0, 0, 1500, 900, '#12081a', 0).alpha = 0.55;
    const head = mode === 'duo' ? (first ? TEXT.choose2 : TEXT.choose1) : first ? TEXT.chooseFoe : TEXT.choose;
    write(ctx, 0, 226, head[lang], 38, { color: COLORS.gold, font: 'title' });
    ORDER.forEach((id, i) => {
      const x = (i - 1.5) * 222, act = (): void => {
        hear(ctx, 'clap', { volume: 0.5 });
        if (mode === 'ladder') ctx.goto('board', newRun(id));
        else if (!first) ctx.goto('select', { mode, first: id });
        else ctx.goto('play', { mode, a: first, b: id, level: 0, stage: mode === 'train' ? 'theatre' : id } satisfies PlayData);
      };
      const card = s.panel({ x, y: 10, width: 206, height: 356, style: 'card', layer: 5 });
      stand(ctx, id, x, -62, 212, 20);
      write(ctx, x, -88, ROLES[id].name[lang], 32, { color: TINT[id] });
      write(ctx, x, -134, ROLES[id].what[lang], 16, { width: 184 });
      card.onTap(act);
      items.push({ x, y: 10, w: 206, h: 356, act });
    });
    if (mode === 'duo') write(ctx, -120, -212, TEXT.keys[lang], 20);
    choice(ctx, items, mode === 'ladder' ? 0 : 372, mode === 'ladder' ? -214 : -224, 170, 48, TEXT.back[lang], () => (first ? ctx.goto('select', { mode }) : ctx.goto(mode === 'duo' ? 'pair' : 'title')));
    focus = new Focus(ctx, items);
  },
  update() { focus?.update(); },
  leave() { focus = null; },
};

// ───────── The board: climbing it, one opponent after the other ─────────

interface Run { me: FighterId; level: number; foes: FighterId[]; at: number; score: number }
interface PlayData { mode: Mode; a: FighterId; b: FighterId; level: number; stage: StageId; run?: Run; /** On the board: how well the opponent plays. */ skill?: Skill; /** Online: this page was loaded again in the middle of the fight and asks for it; then the fight it was given. */ back?: boolean; duel?: Duel }

/** The level the points and the reports count with: the same for everybody. */
const STRENGTH = 3;

function newRun(me: FighterId): Run {
  const others = ORDER.filter((id) => id !== me);
  // The other three, then one's own shadow on the theatre stage.
  return { me, level: STRENGTH, foes: [...others, me], at: 0, score: 0 };
}

const board = {
  controls: 'none' as const,
  enter(ctx: Ctx, data?: unknown) {
    const run = data as Run, lang = langOf(ctx), s = skin(ctx, LACQUER), items: Item[] = [], last = run.at === run.foes.length - 1, foe = run.foes[run.at];
    const stage: StageId = last ? 'theatre' : foe;
    ctx.camera.x = 0;
    scenery(ctx, stage);
    rect(ctx, 0, 0, 1500, 900, '#12081a', 0).alpha = 0.5;
    s.panel({ x: -220, y: 6, width: 400, height: 430, style: 'card', layer: 5 });
    write(ctx, -220, 182, TEXT.board[lang], 30, { color: COLORS.gold, font: 'title' });
    const name = (i: number): string => (i === run.foes.length - 1 ? TEXT.shadow[lang] : '') + ROLES[run.foes[i]].name[lang];
    // Names from the top down; mine stands just under the next opponent.
    const lines: { text: string; mine: boolean; done: boolean }[] = [];
    for (let i = run.foes.length - 1; i >= 0; i--) { if (i === run.at - 1) lines.push({ text: ROLES[run.me].name[lang], mine: true, done: false }); lines.push({ text: name(i), mine: false, done: i < run.at }); }
    if (run.at === 0) lines.push({ text: ROLES[run.me].name[lang], mine: true, done: false });
    lines.forEach((l, i) => {
      const y = 122 - i * 62;
      s.panel({ x: -220, y, width: l.mine ? 330 : 296, height: 52, style: l.mine ? 'mine' : 'plate', layer: 6 });
      write(ctx, -220, y, l.text, 26, { color: l.mine ? '#ffffff' : l.done ? '#a89a8c' : COLORS.paper, layer: 20 });
    });
    stand(ctx, foe, 200, -118, 270, 20);
    write(ctx, 200, 196, name(run.at), 46, { font: 'title', color: TINT[foe] });
    write(ctx, 200, -146, (last ? THEATRE : ROLES[foe].stage)[lang], 20);
    choice(ctx, items, 200, -208, 250, 62, TEXT.start[lang], () => void skillOf(ctx, run.at).then((skill) => ctx.goto('play', { mode: 'ladder', a: run.me, b: foe, level: run.level, stage, run, skill } satisfies PlayData)), 'primary');
    choice(ctx, items, 400, -224, 118, 44, TEXT.toTitle[lang], () => ctx.goto('title'), 'small');
    focus = new Focus(ctx, items);
  },
  update() { focus?.update(); },
  leave() { focus = null; },
};

// ───────── The fight on the stage ─────────

type Partner = 'stand' | 'guard' | 'jump' | 'spar';
interface Live {
  data: PlayData; fight: Fight; show: Show; hands: Hands; brain: Brain | null; acc: number; hud: Hud; done: number; slow: number; partner: Partner; tick: number; asked: boolean; view: View;
  /** The other machine, when the fight is played online, and the open menu. */
  link: Link | null; menu: Actor[] | null;
}
let live: Live | null = null;

/** Everything that keeps its place and size on the screen while the view moves and comes closer. */
class Pins {
  private list: { a: Actor; x: number; y: number; wide: number; high: number }[] = [];
  add<T extends Actor>(a: T): T { this.list = this.list.filter((q) => q.a.alive); this.list.push({ a, x: a.x, y: a.y, wide: 1, high: 1 }); return a; }
  move(a: Actor, x: number): void { const p = this.list.find((q) => q.a === a); if (p) p.x = x; }
  size(a: Actor, wide: number, high = 1): void { const p = this.list.find((q) => q.a === a); if (p) { p.wide = wide; p.high = high; } }
  follow(view: Ctx['camera']): void {
    const k = 1 / view.zoom;
    for (const p of this.list) if (p.a.alive) { p.a.x = view.x + p.x * k; p.a.y = view.y + p.y * k; p.a.scaleX = p.wide * k; p.a.scaleY = p.high * k; }
  }
}

/** The view keeps both in the middle and comes closer when they are near each other. It is slow on purpose, and small changes of the distance do not move it. */
class View {
  private goal = 1; private speed = 0;
  step(ctx: Ctx, f: Fight, dt: number): void {
    const cam = ctx.camera, [a, b] = f.figs, apart = Math.abs(a.x - b.x);
    const near = f.phase === 'over' ? 1 : Math.max(1, Math.min(CLOSE, W / (apart + 400)));
    if (f.phase === 'over' || Math.abs(near - this.goal) > 0.07) this.goal = near;
    // Back faster than closer, so that nobody leaves the picture.
    const pull = this.goal < cam.zoom ? 5 : 2.4;
    this.speed += ((this.goal - cam.zoom) * pull * pull - 2 * pull * this.speed) * dt;
    cam.zoom = Math.max(1, Math.min(cam.zoom + this.speed * dt, W / (apart + 170)));
    const side = SIDE + (W / 2) * (1 - 1 / cam.zoom), mid = Math.max(-side, Math.min(side, (a.x + b.x) / 2));
    cam.x += (mid - cam.x) * (1 - Math.exp(-dt * 6));
    cam.x = Math.max(-side, Math.min(side, cam.x));
    // The floor stays at the same height of the screen.
    cam.y = FLOOR - FLOOR / cam.zoom;
  }
}

class Hud {
  readonly pins = new Pins();
  private bars: { now: Actor; shown: Actor; meter: Actor; full: Actor; combo: Actor; small: Actor; lamps: Actor[]; hold: number }[] = [];
  private clock: Actor;
  private banner: Actor | null = null;
  private words: Actor;
  private wordLeft = 0;
  private bannerLeft = 0;
  private bannerAge = 0;
  readonly WIDE = 330;

  private below: Actor;
  private way: Actor;

  constructor(private ctx: Ctx, private fight: Fight, private data: PlayData, private lang: Lang, names?: [string, string]) {
    const s = skin(ctx, LACQUER), pin = this.pins;
    fight.figs.forEach((f, i) => {
      const d = i ? 1 : -1, x = d * 246, id = f.def.id;
      pin.add(s.panel({ x, y: 226, width: this.WIDE + 16, height: 34, style: 'trough', layer: 100 }));
      const shown = pin.add(rect(ctx, x, 226, this.WIDE, 20, '#fff0c9', 101, 5));
      const now = pin.add(s.panel({ x, y: 226, width: this.WIDE, height: 20, style: 'health', layer: 102 }));
      pin.add(s.panel({ x: d * 266, y: 199, width: 240, height: 18, style: 'trough', layer: 100 }));
      const meter = pin.add(s.panel({ x: d * 266, y: 199, width: 230, height: 9, style: 'meter', layer: 101 }));
      const full = pin.add(write(ctx, d * 266, 176, TEXT.ready[lang], 15, { color: COLORS.gold }));
      pin.add(s.panel({ x: d * 438, y: 218, width: 64, height: 64, style: 'seal', layer: 103 }));
      if (IMAGES[id + '_face']) pin.size(pin.add(ctx.world.spawn({ x: d * 438, y: 219, image: id + '_face', size: { width: 54, height: 54 }, layer: 104 })), i ? -1 : 1);
      else pin.add(write(ctx, d * 438, 218, ROLES[id].name.ja.slice(0, 1), 30, { color: TINT[id], font: 'title', outline: undefined }));
      pin.add(write(ctx, d * 346, 253, (names ? `${names[i]} ` : data.mode === 'duo' ? `${i + 1}P ` : i && data.run && data.run.at === data.run.foes.length - 1 ? TEXT.shadow[lang] : '') + ROLES[id].name[lang], 19, { color: '#fff' }));
      const lamps = [0, 1].map((n) => pin.add(ctx.world.spawn({ x: d * (96 + n * 24), y: 253, shape: { kind: 'circle', radius: 8, color: '#ffb52e' }, layer: 104 })));
      [0, 1].forEach((n) => pin.add(ctx.world.spawn({ x: d * (96 + n * 24), y: 253, shape: { kind: 'circle', radius: 10, color: '#2a1420' }, layer: 103 })));
      const combo = pin.add(write(ctx, d * 372, 88, '', 54, { font: 'num', color: '#ffc247' })), small = pin.add(write(ctx, d * 372, 46, TEXT.hits[lang], 22, { color: COLORS.paper }));
      this.bars.push({ now, shown, meter, full, combo, small, lamps, hold: 0 });
    });
    pin.add(s.panel({ x: 0, y: 224, width: 92, height: 66, style: 'seal', layer: 103 }));
    this.clock = pin.add(write(ctx, 0, 225, data.mode === 'train' ? '∞' : '60', 38, { font: 'num', layer: 105 }));
    this.words = pin.add(write(ctx, 0, 132, '', 44, { font: 'title', layer: 130 }));
    this.below = pin.add(write(ctx, 0, 14, '', 26, { layer: 130, width: 620 }));
    this.way = pin.add(write(ctx, 0, 134, '', 15, { font: 'num', layer: 104 }));
    this.step(0);
  }

  /** A quiet line in the middle, as long as it is true. */
  note(text: string): void { this.below.setText(text); }
  /** How long the way to the other machine is. */
  line(ms: number): void { this.way.setText(ms ? `${ms} ms` : ''); }

  say(text: string, seconds: number): void { 
    // A text with two colours loses them when its words change, so it is made anew.
    this.banner?.kill();
    const b = this.banner = this.pins.add(write(this.ctx, 0, 62, text, 92, { font: 'title', gradient: ['#fff6cf', '#f3a02e'], outline: { color: '#5a1420', width: 9 }, shadow: { color: '#00000088', dy: -6, blur: 5 }, layer: 130 }));
    this.pins.size(b, 1.35, 1.35);
    this.bannerAge = 0;
    this.bannerLeft = seconds;
  }

  /** The name of a finale, on the side of the one who does it. */
  call(text: string, side: 0 | 1): void { this.words.setText(text); this.words.visible = true; this.pins.move(this.words, side ? 210 : -210); this.wordLeft = 1.1; }

  step(dt: number): void {
    const f = this.fight;
    f.figs.forEach((g, i) => {
      const b = this.bars[i], d = i ? 1 : -1, out = d * (246 + this.WIDE / 2), meterOut = d * (266 + 115);
      const fill = (a: Actor, v: number, edge: number, wide: number): void => { const k = Math.max(0.0001, v); this.pins.size(a, k); a.visible = v > 0.002; this.pins.move(a, edge - d * (wide * k) / 2); };
      fill(b.now, g.hp / FULL_HP, out, this.WIDE); fill(b.shown, g.shown / FULL_HP, out, this.WIDE); fill(b.meter, g.meter / FULL_METER, meterOut, 230);
      b.full.visible = g.meter >= FULL_METER && f.phase !== 'over';
      b.lamps.forEach((l, n) => { l.visible = g.wins > n; });
      // Hits are counted on the side of the one who strikes.
      const foe = f.figs[i ? 0 : 1];
      if (foe.combo >= 2) { b.combo.setText(String(foe.combo)); b.hold = f.phase === 'over' ? 0 : 1; } else b.hold -= dt;
      b.combo.visible = b.small.visible = b.hold > 0;
      b.combo.alpha = b.small.alpha = Math.min(1, Math.max(0, b.hold * 3));
    });
    if (this.data.mode !== 'train') this.clock.setText(String(Math.ceil(f.clock / 60)));
    this.bannerAge += dt;
    if (this.banner) { const k = 1 + 0.35 * (1 - Math.min(1, this.bannerAge / 0.18)) ** 2; this.pins.size(this.banner, k, k); }
    this.bannerLeft -= dt; if (this.bannerLeft <= 0) { this.banner?.kill(); this.banner = null; }
    this.wordLeft -= dt; if (this.wordLeft <= 0) this.words.visible = false;
    this.pins.follow(this.ctx.camera);
  }
}

const play = {
  controls: ['move1', 'light', 'kick', 'heavy', 'special'],
  enter(ctx: Ctx, data?: unknown) {
    const d = data as PlayData, lang = langOf(ctx), s = skin(ctx, LACQUER);
    ctx.camera.x = 0;
    ctx.audio.music('battle', { volume: 0.45 });
    scenery(ctx, d.stage);
    // A little darker than drawn, so that the puppets stand out.
    if (IMAGES[stageOf(d.stage).image]) rect(ctx, 0, 0, 1300, 600, '#140a20', -45).alpha = 0.2;
    const link = d.mode === 'net' ? new Link(ctx, d) : null;
    if (link) { enterNet(ctx, d, link, lang); return; }
    const fight = new Fight(d.a, d.b, { practice: d.mode === 'train' });
    const show = new Show(ctx, fight, d.stage), hud = new Hud(ctx, fight, d, lang);
    live = { data: d, fight, show, hud, hands: new Hands(ctx), brain: d.mode === 'duo' ? null : new Brain(d.skill ?? spar, ctx.random.int(1, 1e9)), acc: 0, done: 0, slow: 0, partner: 'stand', tick: 0, asked: false, view: new View(), link: null, menu: null };
    ctx.platform.event('level_start', { mode: d.mode, a: d.a, b: d.b, level: d.level + 1 });
    const pause = s.button({ x: 0, y: 166, width: 52, height: 38, label: 'II', style: 'small', layer: 110, onTap: () => void ask(ctx) });
    hud.pins.add(pause.actor);
    if (d.mode === 'train') {
      const names: Partner[] = ['stand', 'guard', 'jump', 'spar'];
      const mate = s.button({ x: 90, y: 128, width: 176, height: 38, label: `${TEXT.dummy[lang]}：${TEXT.stand[lang]}`, style: 'small', layer: 110, onTap: () => {
        const l = live!; l.partner = names[(names.indexOf(l.partner) + 1) % 4]; mate.label = `${TEXT.dummy[lang]}：${TEXT[l.partner][lang]}`;
      } });
      const list = moveList(ctx, d.a, lang, hud.pins);
      hud.pins.add(mate.actor);
      hud.pins.add(s.button({ x: -90, y: 128, width: 160, height: 38, label: TEXT.moves[lang], style: 'small', layer: 110, onTap: () => list.forEach((a) => { a.visible = !a.visible; }) }).actor);
    }
  },
  update(ctx: Ctx, dt: number) {
    const l = live;
    if (!l) return;
    if (l.link) { netFrame(ctx, l, l.link, dt); return; }
    if (ctx.input.pressed('pause')) void ask(ctx);
    const f = l.fight, lang = langOf(ctx);
    l.hands.frame();
    // The last blow is seen slowly.
    const pace = f.phase === 'ko' && f.t < 34 ? 0.4 : 1;
    l.acc = Math.min(l.acc + dt * pace, STEP * 5);
    while (l.acc >= STEP) {
      l.acc -= STEP;
      const one = l.data.mode === 'duo' ? l.hands.held(0) : l.hands.held(0) | l.hands.held(1);
      f.step(one, l.data.mode === 'duo' ? l.hands.held(1) : partner(l));
      l.show.after();
      for (const e of f.events) tell(l, e, lang);
    }
    l.show.draw(l.acc / STEP);
    l.show.glow(dt);
    l.view.step(ctx, f, dt);
    l.hud.step(dt);
    if (f.phase === 'over') { l.done += dt; if (l.done > 1.7 && !l.asked) { l.asked = true; void finish(ctx, l, lang); } }
    focus?.update();
  },
  leave() { live = null; focus = null; },
};

// ───────── The fight with another machine ─────────

/** Puts the stage up for the fight as it is now: at its start, or in the middle after a reload. */
function enterNet(ctx: Ctx, d: PlayData, link: Link, lang: Lang): void {
  const fight = link.duel?.fight ?? new Fight(d.a, d.b), s = skin(ctx, LACQUER);
  const names = ([0, 1] as const).map((i) => (i === link.side ? TEXT.you[lang] : TEXT.foe[lang])) as [string, string];
  const show = new Show(ctx, fight, d.stage), hud = new Hud(ctx, fight, d, lang, names);
  live = { data: d, fight, show, hud, hands: new Hands(ctx), brain: null, acc: 0, done: 0, slow: 0, partner: 'stand', tick: 0, asked: false, view: new View(), link, menu: null };
  hud.pins.add(s.button({ x: 0, y: 166, width: 52, height: 38, label: 'II', style: 'small', layer: 110, onTap: () => menu(ctx, live!) }).actor);
}

function netFrame(ctx: Ctx, l: Live, link: Link, dt: number): void {
  const lang = langOf(ctx);
  if (ctx.input.pressed('pause')) menu(ctx, l);
  // After a reload the fight itself has only now arrived: everything is built anew round it.
  if (link.given) { ctx.goto('play', { ...l.data, a: link.given.fight.figs[0].def.id, b: link.given.fight.figs[1].def.id, back: false, duel: link.given } satisfies PlayData); return; }
  const f = l.fight;
  l.hands.frame();
  const duel = link.duel;
  link.frame(dt);
  if (duel && !l.asked) {
    l.acc = link.started ? Math.min(l.acc + dt * link.pace.rate(), STEP * 5) : 0;
    while (l.acc >= STEP) {
      l.acc -= STEP;
      const held = l.hands.held(0) | l.hands.held(1);
      if (duel.step(l.menu ? 0 : held)) l.show.after(duel.moved); else { l.acc = 0; l.show.news(); }
      for (const e of f.events) tell(l, e, lang);
    }
  }
  l.show.draw(l.acc / STEP);
  l.show.glow(dt);
  l.view.step(ctx, f, dt);
  l.hud.line(duel && link.heard ? Math.round(link.pace.way / 5) * 5 : 0);
  const word = link.state();
  l.hud.note(l.asked || l.menu || !word ? '' : TEXT[word][lang]);
  l.hud.step(dt);
  if ((link.end || (duel?.winner != null && f.phase === 'over')) && !l.asked) {
    l.done += link.end ? 9 : dt;
    if (l.done > 1.7) { l.asked = true; l.menu?.forEach((a) => a.kill()); l.menu = null; ctx.platform.mayLeave(false); l.hud.note(''); l.hud.step(0); finishNet(ctx, l, link, lang); }
  }
  focus?.update();
}

/** The menu of an online fight: the fight goes on behind it. */
function menu(ctx: Ctx, l: Live): void {
  if (l.asked) return;
  if (l.menu) { l.menu.forEach((a) => a.kill()); l.menu = null; focus = null; ctx.platform.mayLeave(false); return; }
  const lang = langOf(ctx), s = skin(ctx, LACQUER), pin = l.hud.pins, items: Item[] = [], out: Actor[] = [];
  out.push(pin.add(s.panel({ x: 0, y: 14, width: 470, height: 200, style: 'card', layer: 134 })), pin.add(write(ctx, 0, 66, TEXT.goesOn[lang], 24, { layer: 136, width: 400 })));
  const add = (x: number, label: string, act: () => void, style?: string): void => { out.push(pin.add(s.button({ x, y: -22, width: 190, height: 56, label, style, layer: 135, onTap: act }).actor)); items.push({ x: x + ctx.camera.x, y: -22, w: 190, h: 56, act }); };
  add(-104, TEXT.resume[lang], () => menu(ctx, l), 'primary');
  add(104, TEXT.leave[lang], () => { l.link!.room.leave(); ctx.goto('title'); });
  l.menu = out; ctx.platform.mayLeave(true);
  focus = new Focus(ctx, items);
}

function finishNet(ctx: Ctx, l: Live, link: Link, lang: Lang): void {
  const s = skin(ctx, LACQUER), items: Item[] = [], pin = l.hud.pins, end = link.end, winner = link.duel?.winner ?? null;
  const mine = end === 'left' || end === 'silent' || (!end && winner === link.side), none = end === 'lost' || end === 'away';
  const head = none ? TEXT.broken : winner === 2 && !end ? TEXT.draw : mine ? TEXT.youWin : TEXT.youLose;
  // Only fights that were fought to the end count.
  if (!end && winner !== null) noteWin(link.room, winner === 2 ? null : link.players[winner].id);
  const line = end === 'left' ? TEXT.foeLeft : end === 'silent' ? TEXT.foeSilent : end === 'away' ? TEXT.wasAway : end === 'lost' ? TEXT.offline : null;
  hear(ctx, mine || winner === 2 ? 'win' : 'lose', { volume: 0.6 });
  if (mine) l.show.confetti(ctx.camera.x);
  ctx.platform.event('level_end', { mode: 'online', won: mine, end: end ?? 'fought' });
  const add = (x: number, w: number, label: string, act: () => void, style?: string): void => {
    pin.add(s.button({ x, y: 30, width: w, height: 56, label, style, layer: 135, onTap: act }).actor);
    items.push({ x: x + ctx.camera.x, y: 30, w, h: 56, act });
  };
  pin.add(s.panel({ x: 0, y: 86, width: 610, height: 184, style: 'card', layer: 125 }));
  pin.add(write(ctx, 0, 144, head[lang], 44, { font: 'title', gradient: ['#fff6cf', '#f3a02e'], width: 500, layer: 136 }));
  if (line) pin.add(write(ctx, 0, 94, line[lang], 21, { layer: 136, width: 540 }));
  else { const n = tally(link.room), k = link.side; pin.add(write(ctx, 0, 94, `${n[link.players[k].id] ?? 0} - ${n[link.players[k ? 0 : 1].id] ?? 0}`, 34, { font: 'num', color: COLORS.gold, layer: 136 })); }
  const leave = (): void => { link.room.leave(); ctx.goto('title'); };
  if (end === 'lost') add(0, 230, TEXT.toTitle[lang], leave, 'primary');
  else {
    add(-196, 170, TEXT.again[lang], () => ctx.goto('room', { ready: !end }), 'primary');
    add(8, 216, TEXT.other[lang], () => ctx.goto('room'));
    add(202, 150, TEXT.leave[lang], leave);
  }
  pin.follow(ctx.camera);
  focus = new Focus(ctx, items);
}

/** What the other side does: the computer, or in practice a patient partner. */
function partner(l: Live): number {
  const f = l.fight, me = f.figs[1], foe = f.figs[0];
  l.tick++;
  if (l.data.mode !== 'train' || l.partner === 'spar') return l.brain!.keys(f, 1);
  const away = foe.x > me.x ? KEY.left : KEY.right;
  if (l.partner === 'jump') return l.tick % 70 < 4 ? KEY.up : 0;
  if (l.partner === 'guard') { const m = foe.move; return foe.state === 'attack' || f.shots.length || me.state === 'guard' ? away | (m?.level === 'low' ? KEY.down : 0) : 0; }
  return 0;
}

function tell(l: Live, e: Happening, lang: Lang): void {
  const f = l.fight, role = ROLES[f.figs[e.side].def.id];
  if (e.kind === 'round') l.hud.say(lang === 'en' ? `${TEXT.round.en} ${f.round}` : lang === 'zh' ? `第${'一二三四五'[f.round - 1] ?? f.round}${TEXT.round.zh}` : `${'一二三四五'[f.round - 1] ?? f.round}${TEXT.round.ja}`, 1);
  if (e.kind === 'fight') l.hud.say(TEXT.fight[lang], 0.7);
  if (e.kind === 'ko') l.hud.say(TEXT.ko[lang], 1.7);
  if (e.kind === 'time') l.hud.say(TEXT.time[lang], 1.7);
  if (e.kind === 'super') l.hud.call(role.super[lang], e.side);
}

/** The moves of a puppet, on a board that can be put away. */
function moveList(ctx: Ctx, id: FighterId, lang: Lang, pins: Pins): Actor[] {
  const s = skin(ctx, LACQUER), r = ROLES[id], b = (k: keyof typeof BUTTONS): string => BUTTONS[k][lang], x = -322;
  const rows: [string, string][] = [[b('special'), r.special[lang]], [`→ ＋ ${b('special')}`, r.special2[lang]], [`↓ ＋ ${b('special')}`, r.super[lang]], [`→ ＋ ${b('heavy')}`, { ja: '投げ', en: 'Throw', zh: '投' }[lang]], [`↓ ＋ ${b('heavy')}`, { ja: '足ばらい', en: 'Sweep', zh: '扫腿' }[lang]], [[b('light'), b('kick'), b('heavy'), b('special')].join(' → '), '']];
  const out = [pins.add(s.panel({ x, y: 62, width: 292, height: 190, style: 'card', layer: 100 }))];
  rows.forEach(([keys, name], i) => {
    const y = 136 - i * 29.5;
    out.push(pins.add(write(ctx, name ? x - 76 : x, y, keys, 16, { color: COLORS.gold })));
    if (name) out.push(pins.add(write(ctx, x + 62, y, name, 16)));
  });
  return out;
}

/** The pause window. */
async function ask(ctx: Ctx): Promise<void> {
  const l = live, lang = langOf(ctx);
  if (!l || l.fight.phase === 'over') return;
  const n = await ctx.ui.dialog({ title: TEXT.paused[lang], text: `${ROLES[l.data.a].name[lang]}  ―  ${ROLES[l.data.b].name[lang]}`, buttons: [TEXT.resume[lang], TEXT.other[lang], TEXT.toTitle[lang]], back: 0 });
  if (n === 1) ctx.goto('select', { mode: l.data.mode });
  if (n === 2) ctx.goto('title');
}

async function finish(ctx: Ctx, l: Live, lang: Lang): Promise<void> {
  const { fight: f, data: d } = l, s = skin(ctx, LACQUER), items: Item[] = [], pin = l.hud.pins, won = f.winner === 0;
  const add = (x: number, y: number, w: number, label: string, act: () => void, style?: string): void => {
    pin.add(s.button({ x, y, width: w, height: 56, label, style, layer: 135, onTap: act }).actor);
    items.push({ x: x + ctx.camera.x, y, w, h: 56, act });
  };
  // Health kept and rounds not given away count.
  const gain = d.run && won ? Math.round((1000 + f.figs[0].hp + (f.figs[1].wins === 0 ? 500 : 0)) * (1 + d.level * 0.5)) : 0, total = (d.run?.score ?? 0) + gain;
  if (d.run) await ctx.content.result('ladder', d.run.at, { won, score: gain, rank: total || undefined });
  let head = f.winner === 2 ? TEXT.draw[lang] : ROLES[f.figs[f.winner as 0 | 1].def.id].name[lang] + TEXT.wins[lang];
  let line = '', score = 0;
  const again = (): void => ctx.goto('play', d);
  // Two players get no line of text, so their sheet is lower and leaves the winner in view.
  const lean = d.mode !== 'ladder' || !d.run;
  pin.add(s.panel({ x: 0, y: lean ? 108 : 86, width: lean ? 610 : 560, height: lean ? 140 : 184, style: 'card', layer: 125 }));
  if (d.mode === 'ladder' && d.run) {
    const run = d.run;
    ctx.platform.event('level_end', { level: run.at + 1, won, score: run.score });
    const last = run.at === run.foes.length - 1;
    // A win the platform did not take opens nothing: the same fight again.
    if (won && (last || ctx.content.reached('ladder') > run.at)) {
      line = TEXT.score[lang]; score = total;
      hear(ctx, 'win', { volume: 0.7 });
      l.show.confetti(ctx.camera.x);
      if (last) {
        head = TEXT.champion[lang];
        if (total > ctx.save.get<number>('karakuri.best', 0)) ctx.save.set('karakuri.best', total);
        ctx.platform.event('game_over', { score: total, level: d.level + 1 });
        add(-130, 30, 240, TEXT.other[lang], () => ctx.goto('select', { mode: 'ladder' }), 'primary');
        add(130, 30, 230, TEXT.toTitle[lang], () => ctx.goto('title'));
      } else add(0, 30, 260, TEXT.next[lang], () => void ctx.platform.ads.break().then(() => ctx.goto('board', { ...run, at: run.at + 1, score: total })), 'primary');
    } else {
      line = f.winner === 1 ? TEXT.lost[lang] : '';
      hear(ctx, 'lose', { volume: 0.6 });
      if (run.score > ctx.save.get<number>('karakuri.best', 0)) ctx.save.set('karakuri.best', run.score);
      add(-130, 30, 240, TEXT.again[lang], again, 'primary');
      add(130, 30, 230, TEXT.toTitle[lang], () => { ctx.platform.event('game_over', { score: run.score, level: d.level + 1 }); ctx.goto('title'); });
    }
  } else {
    hear(ctx, 'win', { volume: 0.7 });
    l.show.confetti(ctx.camera.x);
    add(-196, 74, 170, TEXT.again[lang], again, 'primary');
    add(8, 74, 216, TEXT.other[lang], () => ctx.goto('select', { mode: d.mode }));
    add(202, 74, 150, TEXT.toTitle[lang], () => ctx.goto('title'));
  }
  pin.add(write(ctx, 0, 144, head, 44, { font: 'title', gradient: ['#fff6cf', '#f3a02e'], width: 500, layer: 136 }));
  if (line) pin.add(write(ctx, score ? -52 : 0, 94, line, 24, { layer: 136 }));
  if (score) pin.add(write(ctx, 44, 94, String(score), 28, { font: 'num', color: COLORS.gold, layer: 136 }));
  pin.follow(ctx.camera);
  focus = new Focus(ctx, items);
}

// ───────── The game ─────────

export type { MoveId, Fig };

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    sounds: SOUNDS,
    music: MUSIC,
    fonts: FONTS,
  },
  actions: {
    move1: { kind: 'stick', label: 'Move', keys: 'wasd' },
    light: { kind: 'button', label: BUTTONS.light.en, keys: ['KeyF'] },
    kick: { kind: 'button', label: BUTTONS.kick.en, keys: ['KeyG'] },
    heavy: { kind: 'button', label: BUTTONS.heavy.en, keys: ['KeyH'] },
    special: { kind: 'button', label: BUTTONS.special.en, keys: ['KeyT'] },
    move2: { kind: 'stick', player: 2, label: 'Move (2P)', keys: 'arrows' },
    light2: { kind: 'button', player: 2, label: `${BUTTONS.light.en} (2P)`, keys: ['KeyJ', 'Numpad1'] },
    kick2: { kind: 'button', player: 2, label: `${BUTTONS.kick.en} (2P)`, keys: ['KeyK', 'Numpad2'] },
    heavy2: { kind: 'button', player: 2, label: `${BUTTONS.heavy.en} (2P)`, keys: ['KeyL', 'Numpad3'] },
    special2: { kind: 'button', player: 2, label: `${BUTTONS.special.en} (2P)`, keys: ['KeyI', 'Numpad0'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: { title, help, select, board, play, pair: pairScene, code: codeScene, room: roomScene },
});
