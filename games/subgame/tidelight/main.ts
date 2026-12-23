// Tidelight. An endless runner in 3D: a lighthouse keeper's child runs along a causeway while the
// tide comes in behind. Light collected on the way fills a lamp; a full lamp lights the next
// lighthouse, which drives the tide back and brings another time of day.
//
// models.ts builds everything that is seen, course.ts lays out the road, run.ts holds the rules.
// look.ts and effects.ts say how the flat parts look, panels.ts has the menus and the score display.
// This file has the scenes and the goals.
import { defineGame, type Ctx } from '../../../engine/api/core';
import type { Emitter } from '../../../engine/api/fx';
import { MOTES, PEARLS, gift } from './effects';
import { FONTS, GILT, IMAGES, PAL, dress, type Kit } from './look';
import { MODELS } from './models';
import { H, Hud, Menu, W } from './panels';
import { Run, Shore, type Count, type Listener, type Tally } from './run';
import { Runner } from './runner';
import { GOALS, TEXT, langOf, type Lang, type Words } from './text';
import { hear, MUSIC, SOUNDS } from './sounds';


// ───────── goals ─────────

interface Goals { done: number; next: number; slots: number[] }
const ORDER: Count[] = ['light', 'jump', 'meters', 'slide', 'lamp', 'gift', 'boat', 'dark'];
const goalKind = (n: number): Count => ORDER[n % ORDER.length];
const goalSize = (n: number): number => { const g = GOALS[goalKind(n)]; return g.base + g.more * Math.floor(n / ORDER.length); };
const goalText = (n: number, l: Lang): string => GOALS[goalKind(n)].text[l].replace(/\bn\b/, String(goalSize(n)));
const reached = (n: number, t: Tally): boolean => t[goalKind(n)] >= goalSize(n);
const loadGoals = (ctx: Ctx): Goals => ctx.save.get<Goals>('goals', { done: 0, next: 3, slots: [0, 1, 2] });
/** Every third goal raises the multiplier by one. */
const factorOf = (g: Goals): number => Math.min(10, 1 + Math.floor(g.done / 3));

// ───────── play ─────────

class Play {
  private run: Run;
  private hud: Hud;
  private menu: Menu | null = null;
  private words: Words;
  private lang: Lang;
  private goals: Goals;
  private told = new Set<number>();
  private revived = false;
  /** The first hit of a run says what the tide does. */
  private toldTide = false;
  private from: { x: number; y: number } | null = null;

  constructor(private ctx: Ctx, private kit: Kit) {
    this.lang = langOf(ctx);
    this.words = TEXT[this.lang];
    this.goals = loadGoals(ctx);
    const on: Listener = {
      sound: (name, volume = 1, rate = 1) => hear(ctx, name === 'light' ? 'light' + (1 + Math.min(5, Math.floor((rate - 1) / 0.12))) : name, { volume }),
      say: (what) => {
        const w = this.words;
        if (what === 'hit') { if (!this.toldTide) { this.toldTide = true; this.hud.toast('ic-tide', w.why, 3.2); } return; }
        this.hud.toast(what === 'lamp' ? 'ic-lamp' : what === 'near' ? 'ic-tide' : 'ic-' + what, what === 'lamp' ? w.lit : w[what]);
      },
      over: () => void this.finish(),
    };
    this.run = new Run(ctx, on, kit.fire);
    this.run.factor = factorOf(this.goals);
    this.hud = new Hud(ctx, kit, () => this.pause());
    this.hud.setFactor(this.run.factor);
    ctx.audio.music('run', { volume: 0.5 });
    ctx.platform.event('level_start');
    if (ctx.save.get<number>('runs', 0) < 2) this.words.hints.forEach((h, i) => ctx.time.after(0.4 + i * 2.1, () => { if (!this.run.over) this.hud.toast('ic-light', h.split('|')[ctx.input.device === 'touch' ? 0 : 1], 2); }));
    ctx.save.set('runs', ctx.save.get<number>('runs', 0) + 1);
  }

  update(dt: number): void {
    if (this.menu) { this.menu.update(dt); return; }
    this.control();
    if (this.menu) return;
    this.run.update(dt);
    if (this.menu) return;
    this.hud.update(dt, this.run);
    for (const n of this.goals.slots) if (!this.told.has(n) && reached(n, this.run.tally)) {
      this.told.add(n);
      this.hud.toast('ic-light', goalText(n, this.lang));
      hear(this.ctx, 'goal', { volume: 0.8 });
    }
  }

  private control(): void {
    const { input } = this.ctx, r = this.run, p = input.pointer;
    if (input.pressed('pause')) { this.pause(); return; }
    if (input.pressed('left')) r.steer(-1);
    if (input.pressed('right')) r.steer(1);
    if (input.pressed('jump')) r.jump();
    if (input.pressed('slide')) r.slide();
    // A swipe counts as soon as the finger has gone far enough; it need not be lifted for the next one.
    if (p.pressed) this.from = { x: p.x, y: p.y };
    if (!p.down) this.from = null;
    if (!this.from) return;
    const dx = p.x - this.from.x, dy = p.y - this.from.y;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 36) return;
    if (Math.abs(dx) > Math.abs(dy)) r.steer(dx > 0 ? 1 : -1); else if (dy > 0) r.jump(); else r.slide();
    this.from = { x: p.x, y: p.y };
  }

  pause(): void {
    if (this.menu || this.run.over) return;
    const w = this.words, m = (this.menu = new Menu(this.ctx, this.kit, 340, '#0a1430a8'));
    this.hud.show(false);
    this.ctx.platform.mayLeave(true);
    m.panel(152, 490, 324);
    m.text(0, 258, w.pause, 50, { ...GILT, font: 'title' });
    m.text(0, 202, w.goals, 23, { color: PAL.gold });
    this.goals.slots.forEach((n, i) => goalLine(m, 154 - i * 44, n, this.lang, this.run.tally));
    m.button(-70, w.resume, () => { m.close(); this.menu = null; this.hud.show(true); this.ctx.platform.mayLeave(false); }, true);
    m.button(-158, w.retry, () => this.ctx.goto('play'), false, 0.05);
    m.button(-246, w.home, () => this.ctx.goto('title'), false, 0.1);
  }

  /** The tide has closed over the runner. */
  private async finish(): Promise<void> {
    const { ctx, words: w } = this;
    this.hud.show(false);
    if (!this.revived && ctx.platform.ads.rewardReady) {
      this.revived = true;
      const m = (this.menu = new Menu(ctx, this.kit, 380, '#0a1430a8'));
      m.panel(140, 480, 160);
      m.text(0, 140, w.reviveTitle, 40, { ...GILT, font: 'title' });
      m.button(10, w.revive, async () => {
        const seen = await ctx.platform.ads.reward();
        m.close(); this.menu = null;
        if (seen) { this.run.revive(); this.hud.show(true); } else this.result();
      }, true);
      m.button(-80, w.giveUp, () => { m.close(); this.menu = null; this.result(); }, false, 0.05);
      return;
    }
    this.result();
  }
  private result(): void { this.ctx.goto('result', { ...this.run.tally, score: Math.floor(this.run.tally.score), mood: this.run.shore.mood }); }
}

/** One goal with its progress; `tally` is the run it is measured against. */
function goalLine(m: Menu, y: number, n: number, lang: Lang, tally: Tally | null): void {
  const ok = !!tally && reached(n, tally);
  m.icon(-192, y, 'ic-light', 30, ok || !tally ? 1 : 0.35);
  m.text(-168, y, goalText(n, lang), 22, ok ? { color: PAL.gold } : {}, 'left');
  if (tally && !ok) m.text(202, y, `${Math.floor(tally[goalKind(n)])} / ${goalSize(n)}`, 19, { color: PAL.dim }, 'right');
}

// ───────── title and result ─────────

/** The shore gliding past, with the child running ahead. */
class Backdrop {
  private shore: Shore;
  private kid: Runner;
  private z = 0;
  private time = 0;
  constructor(ctx: Ctx, mood: number, private running: boolean) {
    this.shore = new Shore(ctx, mood);
    this.kid = new Runner(this.shore.stage);
    this.update(0.001);
  }
  update(dt: number): void {
    this.time += dt;
    this.z += dt * (this.running ? 7 : 1.2);
    this.shore.update(dt, this.z);
    this.kid.pose(dt, { x: 0, y: 0, z: this.z, pose: this.running ? 'run' : 'stand', speed: 7, lean: 0, lamp: 0.75, ground: 0, bubble: false, blink: !this.running });
    const v = this.shore.stage.view;
    v.fov = 56;
    v.look({ x: -2.6 + Math.sin(this.time * 0.25) * 0.5, y: 2.3, z: this.z - 5.6 }, { x: 0.1, y: 0.75, z: this.z + 1.5 });
  }
}

/** Sparks of lantern light over the shore. */
function motes(kit: Kit): Emitter { return kit.fire.emitter(MOTES, { x: 0, y: -60, rate: 5, layer: 10 }); }

let back: Backdrop | null = null;
let menu: Menu | null = null;
let play: Play | null = null;

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    models: MODELS,
    fonts: FONTS,
    sounds: SOUNDS,
    music: MUSIC,
  },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '→', keys: ['ArrowRight', 'KeyD'] },
    jump: { kind: 'button', label: '↑', keys: ['ArrowUp', 'KeyW', 'Space'] },
    slide: { kind: 'button', label: '↓', keys: ['ArrowDown', 'KeyS'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], goals = loadGoals(ctx), best = ctx.save.get<number>('best', 0);
        ctx.audio.music('shore', { volume: 0.5 });
        const kit = dress(ctx), latin = lang === 'en';
        back = new Backdrop(ctx, 0, true);
        motes(kit);
        const m = (menu = new Menu(ctx, kit));
        m.text(0, 334, w.title, lang === 'zh' ? 168 : latin ? 76 : 92, { ...GILT, font: 'title', outline: { color: PAL.ink, width: 8 }, spacing: latin ? 2 : 4 });
        m.panel(232, latin ? 420 : 400, 52, 'banner');
        m.text(0, 233, w.subtitle, 24, { color: '#ffeab8' });
        if (best > 0) { m.panel(180, 220, 44, 'plaque'); m.text(0, 181, `${w.best} ${best}`, 21, { color: PAL.paper }); }
        m.button(-176, w.start, () => ctx.goto('play'), true, 0.1);
        m.button(-262, w.rank, () => ctx.platform.rank.show(), false, 0.16);
        m.panel(-388, 490, 180);
        goals.slots.forEach((n, i) => goalLine(m, -353 - i * 35, n, lang, null));
      },
      update(_ctx: Ctx, dt: number) { back?.update(dt); menu?.update(dt); },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx) { play = new Play(ctx, dress(ctx)); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },

    result: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const t = data as Tally & { mood: number }, lang = langOf(ctx), w = TEXT[lang], goals = loadGoals(ctx), before = ctx.save.get<number>('best', 0);
        ctx.audio.music('shore', { volume: 0.5 });
        menu = null;
        const kit = dress(ctx), record = t.score > before;
        back = new Backdrop(ctx, t.mood, false);
        motes(kit);
        if (t.score > before) ctx.save.set('best', t.score);
        const shown = [...goals.slots], factor = factorOf(goals);
        for (const n of shown) if (reached(n, t)) { goals.done++; goals.slots[goals.slots.indexOf(n)] = goals.next++; }
        ctx.save.set('goals', goals);
        ctx.platform.rank.submit(t.score);
        ctx.platform.event('game_over', { score: t.score, meters: Math.floor(t.meters), light: t.light, lamp: t.lamp });
        await ctx.platform.ads.break();

        const m = (menu = new Menu(ctx, kit));
        m.panel(112, 500, 660);
        m.text(0, 388, w.lose, lang === 'en' ? 36 : 42, { font: 'title', gradient: ['#e6fbff', PAL.tide], outline: { color: PAL.ink, width: 4 } });
        m.text(0, 338, w.score, 21, { color: PAL.dim });
        const score = m.text(0, 283, '0', 70, { ...GILT, font: 'number' });
        if (record) { m.panel(226, 250, 46, 'plaque'); m.text(0, 227, w.newBest, 24, { color: PAL.gold }); }
        else m.text(0, 227, `${w.best} ${before}`, 23, { color: PAL.dim });
        ([['ic-kite', w.meters, Math.floor(t.meters) + ' m'], ['ic-light', w.light, String(t.light)], ['ic-lamp', w.lamp, String(t.lamp)]]).forEach(([sign, name, value], i) => {
          const x = (i - 1) * 146;
          m.icon(x - 38, 146, sign, 40);
          m.text(x + 4, 182, name, 18, { color: PAL.dim });
          m.text(x - 14, 145, value, 25, { font: 'number' }, 'left');
        });
        m.text(0, 96, w.goals, 23, { color: PAL.gold });
        shown.forEach((n, i) => goalLine(m, 50 - i * 46, n, lang, t));
        const now = factorOf(goals);
        m.text(0, -112, `${w.factor}  ×${now}`, 23, { color: now > factor ? PAL.gold : PAL.dim });
        if (now > factor) hear(ctx, 'goal');
        let up = 0;
        const stop = ctx.time.every(0.04, () => {
          up = Math.min(t.score, up + Math.max(7, Math.ceil(t.score / 24)));
          if (score.alive) score.setText(String(up));
          if (up < t.score) return;
          stop();
          if (record) kit.fire.burst(gift(PAL.light), 0, 283, { scale: 1.3, layer: 54 });
        });
        if (record) kit.fire.emitter(PEARLS, { x: 0, y: H / 2 + 20, rate: 7, layer: 54 });
        m.button(-272, w.retry, () => ctx.goto('play'), true, 0.1);
        m.button(-358, w.rank, () => ctx.platform.rank.show(), false, 0.16, -88, 164);
        m.button(-358, w.home, () => ctx.goto('title'), false, 0.16, 88, 164);
      },
      update(_ctx: Ctx, dt: number) { back?.update(dt); menu?.update(dt); },
    },
  },
});
