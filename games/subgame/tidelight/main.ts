// Tidelight. An endless runner in 3D: a lighthouse keeper's child runs along a causeway while the
// tide comes in behind. Light collected on the way fills a lamp; a full lamp lights the next
// lighthouse, which drives the tide back and brings another time of day.
//
// models.ts builds everything that is seen, course.ts lays out the road, run.ts holds the rules.
// This file has the scenes, the score display, the menus and the goals.
import { defineGame, type Actor, type Color, type Ctx, type UIBar, type UIText } from '../../../engine/api/core';
import { Run, Shore, type Count, type Listener, type Tally } from './run';
import { Runner } from './runner';
import { GOALS, TEXT, langOf, type Lang, type Words } from './text';

const W = 540;
const H = 960;
const PAL = { ink: '#14213dd9', paper: '#fffaf0', gold: '#ffd34d', dim: '#c3d0e6', main: '#e2574c', side: '#2a4a78', tide: '#4fc3dc', tideHot: '#ff7f6e' };

// ───────── goals ─────────

interface Goals { done: number; next: number; slots: number[] }
const ORDER: Count[] = ['light', 'jump', 'meters', 'slide', 'lamp', 'gift', 'boat', 'dark'];
const goalKind = (n: number): Count => ORDER[n % ORDER.length];
const goalSize = (n: number): number => { const g = GOALS[goalKind(n)]; return g.base + g.more * Math.floor(n / ORDER.length); };
const goalText = (n: number, l: Lang): string => GOALS[goalKind(n)].text[l].replace('n', String(goalSize(n)));
const reached = (n: number, t: Tally): boolean => t[goalKind(n)] >= goalSize(n);
const loadGoals = (ctx: Ctx): Goals => ctx.save.get<Goals>('goals', { done: 0, next: 3, slots: [0, 1, 2] });
/** Every third goal raises the multiplier by one. */
const factorOf = (g: Goals): number => Math.min(10, 1 + Math.floor(g.done / 3));

// ───────── menus ─────────

/** A column of buttons for finger, mouse and keys, with texts around it. */
class Menu {
  private all: Actor[] = [];
  private items: { box: Actor; y: number; fn: () => void }[] = [];
  private frame: Actor;
  private at = 0;
  private wait = 0.25;
  private shut = false;
  constructor(private ctx: Ctx, private width = 300, shade?: Color) {
    if (shade) this.all.push(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W, height: H, color: shade }, layer: 50 }));
    this.frame = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: width + 10, height: 74, color: PAL.gold, radius: 22 }, layer: 52 });
    this.frame.visible = false;
    this.all.push(this.frame);
  }
  panel(y: number, w: number, h: number, color: Color = PAL.ink): void { this.all.push(this.ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: w, height: h, color, radius: 22 }, layer: 51 })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.paper, align: 'left' | 'center' | 'right' = 'center'): Actor {
    const a = this.ctx.world.spawn({ x, y, text: { text, size, color }, layer: 55 });
    if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
    this.all.push(a);
    return a;
  }
  button(y: number, label: string, fn: () => void, main = false): void {
    const box = this.ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: this.width, height: 64, color: main ? PAL.main : PAL.side, radius: 18 }, layer: 53 });
    this.all.push(box);
    this.text(0, y, label, 28);
    const go = (): void => { if (this.shut || this.wait > 0) return; this.ctx.audio.play('tap', { volume: 0.7 }); fn(); };
    box.onTap(go);
    this.items.push({ box, y, fn: go });
  }
  update(dt: number): void {
    this.wait -= dt;
    if (this.shut || !this.items.length) return;
    const input = this.ctx.input, d = (input.pressed('slide') ? 1 : 0) - (input.pressed('jump') ? 1 : 0);
    if (d) { this.at = this.frame.visible ? (this.at + d + this.items.length) % this.items.length : 0; this.frame.visible = true; this.frame.y = this.items[this.at].y; }
    if (input.pressed('ok')) this.items[this.at].fn();
  }
  close(): void { this.shut = true; for (const a of this.all) a.kill(); }
}

// ───────── score display ─────────

class Hud {
  private score: UIText;
  private light: UIText;
  private factor: UIText;
  private lamp: UIBar;
  private tide: UIBar;
  private gift: UIBar;
  private plates: Actor[] = [];
  private toastText: UIText;
  private toastPlate: Actor;
  private toastLeft = 0;
  private shown = '';
  private pauseParts: Actor[];

  constructor(private ctx: Ctx, onPause: () => void) {
    const ui = ctx.ui, plate = (x: number, y: number, w: number, h: number): void => { this.plates.push(ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color: '#14213d99', radius: 16 }, layer: 40 })); };
    plate(-160, H / 2 - 52, 196, 76); plate(76, H / 2 - 52, 236, 76);
    this.score = ui.text({ anchor: 'top-left', dx: 26, dy: -20, text: '0', size: 38, color: PAL.paper, align: 'left' });
    this.factor = ui.text({ anchor: 'top-left', dx: 26, dy: -62, text: '×1', size: 18, color: PAL.gold, align: 'left' });
    const disc = (x: number, y: number, radius: number, color: Color): void => { this.plates.push(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer: 41 })); };
    disc(-18, H / 2 - 38, 9, PAL.gold); disc(-18, H / 2 - 38, 4, '#fffbe0'); disc(-18, H / 2 - 68, 8, PAL.tide); disc(-14, H / 2 - 65, 4, PAL.paper);
    this.lamp = ui.bar({ anchor: 'top', dx: 66, dy: -31, width: 136, height: 14, color: PAL.gold, value: 0 });
    this.tide = ui.bar({ anchor: 'top', dx: 66, dy: -61, width: 136, height: 14, color: PAL.tide, value: 0 });
    this.light = ui.text({ anchor: 'top', dx: 166, dy: -24, text: '0', size: 22, color: PAL.paper });
    this.gift = ui.bar({ anchor: 'bottom', dy: 60, width: 220, height: 12, color: '#7fe0a0', value: 0 });
    this.gift.visible = false;
    const px = W / 2 - 40, py = H / 2 - 52, hit = ctx.world.spawn({ x: px, y: py, shape: { kind: 'rect', width: 64, height: 76, color: '#14213d99', radius: 16 }, layer: 40 });
    this.pauseParts = [hit, ...[-8, 8].map((d) => ctx.world.spawn({ x: px + d, y: py, shape: { kind: 'rect', width: 7, height: 26, color: PAL.paper, radius: 3 }, layer: 41 }))];
    for (const a of this.pauseParts) a.onTap(onPause);
    this.toastPlate = ctx.world.spawn({ x: 0, y: H / 2 - 160, shape: { kind: 'rect', width: 460, height: 58, color: PAL.ink, radius: 18 }, layer: 40 });
    this.toastText = ui.text({ anchor: 'top', dy: -145, text: '', size: 23, color: PAL.gold });
    this.toast('', 0);
  }
  show(on: boolean): void {
    for (const u of [this.score, this.factor, this.light, this.lamp, this.tide]) u.visible = on;
    for (const a of [...this.plates, ...this.pauseParts]) a.visible = on;
    if (!on) { this.gift.visible = false; this.toast('', 0); }
  }
  toast(text: string, seconds = 2.2): void {
    this.toastLeft = seconds;
    this.toastText.set(text); this.toastText.visible = this.toastPlate.visible = seconds > 0;
  }
  private barLamp = -1;
  private barTide = -1;
  private barGift = -1;
  update(dt: number, run: Run): void {
    const text = String(Math.floor(run.tally.score));
    if (text !== this.shown) { this.shown = text; this.score.set(text); this.light.set(String(run.tally.light)); }
    // Bars are drawn again only when they have moved by a pixel or so.
    const lamp = Math.round(run.lamp * 100), tide = Math.round(run.tide * 100);
    if (lamp !== this.barLamp) { this.barLamp = lamp; this.lamp.set(run.lamp); }
    if (tide !== this.barTide) { this.barTide = tide; this.tide.set(run.tide); }
    const g = Math.round(Math.max(run.gifts.shell / run.giftTime.shell, run.gifts.kite / run.giftTime.kite) * 100);
    if (g !== this.barGift) { this.barGift = g; this.gift.visible = g > 0; if (g > 0) this.gift.set(g / 100); }
    if (this.toastLeft > 0) { this.toastLeft -= dt; if (this.toastLeft <= 0) this.toast('', 0); }
  }
  setFactor(n: number): void { this.factor.set('×' + n); }
}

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
  private flash: Actor;

  constructor(private ctx: Ctx) {
    this.lang = langOf(ctx);
    this.words = TEXT[this.lang];
    this.goals = loadGoals(ctx);
    const on: Listener = {
      sound: (name, volume = 1, rate = 1) => ctx.audio.play(name === 'light' ? 'light' + (1 + Math.min(5, Math.floor((rate - 1) / 0.12))) : name, { volume }),
      say: (what) => {
        const w = this.words;
        if (what === 'hit') { this.flash.alpha = 0.45; void this.flash.tween({ alpha: 0 }, 0.45); if (!this.toldTide) { this.toldTide = true; this.hud.toast(w.why, 3.2); } return; }
        this.hud.toast(what === 'lamp' ? w.lit : w[what]);
      },
      over: () => void this.finish(),
    };
    this.run = new Run(ctx, on);
    this.run.factor = factorOf(this.goals);
    this.hud = new Hud(ctx, () => this.pause());
    this.hud.setFactor(this.run.factor);
    this.flash = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W, height: H, color: PAL.tide }, layer: 30 });
    this.flash.alpha = 0;
    ctx.audio.music('run', { volume: 0.5 });
    ctx.platform.event('level_start');
    if (ctx.save.get<number>('runs', 0) < 2) this.words.hints.forEach((h, i) => ctx.time.after(0.4 + i * 2.1, () => { if (!this.run.over) this.hud.toast(h, 2); }));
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
      this.hud.toast('✓ ' + goalText(n, this.lang));
      this.ctx.audio.play('goal', { volume: 0.8 });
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
    const w = this.words, m = (this.menu = new Menu(this.ctx, 300, '#0b1430b0'));
    this.hud.show(false);
    m.text(0, 235, w.pause, 46);
    m.text(0, 176, w.goals, 22, PAL.gold);
    this.goals.slots.forEach((n, i) => goalLine(m, 132 - i * 42, n, this.lang, this.run.tally));
    m.button(-40, w.resume, () => { m.close(); this.menu = null; this.hud.show(true); }, true);
    m.button(-122, w.retry, () => this.ctx.goto('play'));
    m.button(-204, w.home, () => this.ctx.goto('title'));
  }

  /** The tide has closed over the runner. */
  private async finish(): Promise<void> {
    const { ctx, words: w } = this;
    this.hud.show(false);
    if (!this.revived && ctx.platform.ads.rewardReady) {
      this.revived = true;
      const m = (this.menu = new Menu(ctx, 340, '#0b1430b0'));
      m.text(0, 120, w.reviveTitle, 42);
      m.button(10, w.revive, async () => {
        const seen = await ctx.platform.ads.reward();
        m.close(); this.menu = null;
        if (seen) { this.run.revive(); this.hud.show(true); } else this.result();
      }, true);
      m.button(-74, w.giveUp, () => { m.close(); this.menu = null; this.result(); });
      return;
    }
    this.result();
  }
  private result(): void { this.ctx.goto('result', { ...this.run.tally, score: Math.floor(this.run.tally.score), mood: this.run.shore.mood }); }
}

/** One goal with its progress; `tally` is the run it is measured against. */
function goalLine(m: Menu, y: number, n: number, lang: Lang, tally: Tally | null): void {
  const ok = !!tally && reached(n, tally);
  m.text(-200, y, (ok ? '✓ ' : '・ ') + goalText(n, lang), 21, ok ? PAL.gold : PAL.paper, 'left');
  if (tally && !ok) m.text(200, y, `${Math.floor(tally[goalKind(n)])} / ${goalSize(n)}`, 19, PAL.dim, 'right');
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

let back: Backdrop | null = null;
let menu: Menu | null = null;
let play: Play | null = null;

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    sounds: Object.fromEntries(['light1', 'light2', 'light3', 'light4', 'light5', 'light6', 'step', 'jump', 'slide', 'hit', 'splash', 'pop', 'gift', 'ready', 'lamp', 'goal', 'wave', 'tap'].map((n) => [n, `sfx/${n}.wav`])),
    music: { run: 'sfx/run.wav' },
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
        ctx.audio.music(null);
        back = new Backdrop(ctx, 0, true);
        const m = (menu = new Menu(ctx));
        // A dark copy behind the letters keeps them readable on any sky.
        for (const [dx, dy, c] of [[4, -4, '#14213d'], [0, 0, PAL.paper]] as [number, number, Color][]) m.text(dx, 318 + dy, w.title, lang === 'zh' ? 110 : 76, c);
        for (const [dx, dy, c] of [[2, -2, '#14213d'], [0, 0, PAL.gold]] as [number, number, Color][]) m.text(dx, 240 + dy, w.subtitle, 25, c);
        if (best > 0) { m.panel(196, 230, 38, '#14213d99'); m.text(0, 196, `${w.best} ${best}`, 21); }
        m.button(-205, w.start, () => ctx.goto('play'), true);
        m.button(-287, w.rank, () => ctx.platform.rank.show());
        m.panel(-398, 470, 136, '#14213d99');
        goals.slots.forEach((n, i) => goalLine(m, -362 - i * 36, n, lang, null));
      },
      update(_ctx: Ctx, dt: number) { back?.update(dt); menu?.update(dt); },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx) { play = new Play(ctx); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },

    result: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const t = data as Tally & { mood: number }, lang = langOf(ctx), w = TEXT[lang], goals = loadGoals(ctx), before = ctx.save.get<number>('best', 0);
        ctx.audio.music(null);
        menu = null;
        back = new Backdrop(ctx, t.mood, false);
        if (t.score > before) ctx.save.set('best', t.score);
        const shown = [...goals.slots], factor = factorOf(goals);
        for (const n of shown) if (reached(n, t)) { goals.done++; goals.slots[goals.slots.indexOf(n)] = goals.next++; }
        ctx.save.set('goals', goals);
        ctx.platform.rank.submit(t.score);
        ctx.platform.event('game_over', { score: t.score, meters: Math.floor(t.meters), light: t.light, lamp: t.lamp });
        await ctx.platform.ads.break();

        const m = (menu = new Menu(ctx));
        m.panel(110, 480, 640);
        m.text(0, 388, w.lose, 40, PAL.tide);
        m.text(0, 334, w.score, 21, PAL.dim);
        const score = m.text(0, 282, '0', 66);
        m.text(0, 230, t.score > before ? w.newBest : `${w.best} ${before}`, 23, t.score > before ? PAL.gold : PAL.dim);
        [[w.meters, Math.floor(t.meters) + ' m'], [w.light, String(t.light)], [w.lamp, String(t.lamp)]].forEach(([name, value], i) => {
          m.text((i - 1) * 150, 180, name, 19, PAL.dim); m.text((i - 1) * 150, 146, value, 31);
        });
        m.text(0, 92, w.goals, 22, PAL.gold);
        shown.forEach((n, i) => goalLine(m, 50 - i * 40, n, lang, t));
        const now = factorOf(goals);
        m.text(0, -88, `${w.factor} ×${factor}` + (now > factor ? ` → ×${now}` : ''), 22, now > factor ? PAL.gold : PAL.dim);
        if (now > factor) ctx.audio.play('goal');
        let up = 0;
        const stop = ctx.time.every(0.04, () => { up = Math.min(t.score, up + Math.max(7, Math.ceil(t.score / 24))); if (score.alive) score.setText(String(up)); if (up >= t.score) stop(); });
        m.button(-270, w.retry, () => ctx.goto('play'), true);
        m.button(-352, w.rank, () => ctx.platform.rank.show());
      },
      update(_ctx: Ctx, dt: number) { back?.update(dt); menu?.update(dt); },
    },
  },
});
