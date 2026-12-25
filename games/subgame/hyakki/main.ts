// Hyakki: Night Parade. A top-down survival action game.
//
// One thumb moves the young talisman master, attacks are automatic. Survive five minutes
// until dawn, or defeat the Lord of the Night that appears after four. Alone, or two side by side.
//
// kit.ts holds the looks, words, figures, menus and tables, hero.ts one hero, run.ts the night, yard.ts what stands in the
// yard, effects.ts the particles; link.ts is a night over the network, lobby.ts and panel.ts the way to each other.
// content/ holds the numbers of a night and the powers; the platform keeps them.
import { defineGame, type Actor, type Color, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import * as E from './effects';
import { animate, clock, dress, Figure, fire, FONTS, GILT, H, IMAGES, langOf, LAYER, Menu, NIGHT, PAL, picture, TEXT, tick, W, type Night, type Outcome, type Upgrades } from './kit';
import { Link } from './link';
import { Lobby } from './lobby';
import { Run } from './run';
import { MUSIC as TUNES, SOUNDS } from './sounds';

// ───────── Title and result ─────────

/** Night sky with a moon, hills and the parade walking past. */
class Backdrop {
  private walkers: { fig: Figure; x: number; y: number; kind: string; s: number }[] = [];
  private time = 0;
  constructor(ctx: Ctx, day: boolean) {
    fire.emitter(day ? E.PETALS : E.EMBERS, { x: day ? 130 : 0, y: day ? 240 : -300, rate: day ? 9 : 7, layer: -10 });
    const rect = (y: number, h: number, color: Color, layer: number): void => { ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: W * 1.1, height: h, color }, layer }); };
    const disc = (x: number, y: number, radius: number, color: Color, layer: number): void => { ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer }); };
    const sky = day ? 'sky-day' : 'sky-night';
    if (IMAGES[sky]) ctx.world.spawn({ x: 0, y: 0, ...picture(sky), layer: -30 });
    else this.drawSky(rect, disc, day);
    const kinds = ['lantern', 'umbrella', 'wisp', 'ink', 'wall', 'crow'];
    if (!day) kinds.forEach((kind, i) => this.walkers.push({ fig: new Figure(ctx, kind, -20 + i), x: -320 + i * 125, y: -282 + (kind === 'crow' ? 110 : kind === 'wisp' ? 40 : 0), kind, s: kind === 'wall' ? 1.1 : 1.35 }));
  }
  private drawSky(
    rect: (y: number, h: number, color: Color, layer: number) => void,
    disc: (x: number, y: number, radius: number, color: Color, layer: number) => void,
    day: boolean,
  ): void {
    rect(0, H, day ? '#f0a878' : '#141a33', -30);
    rect(-290, 820, day ? '#f6c08a' : '#1c2547', -29);
    disc(120, 300, 98, day ? '#fff0c022' : '#ffe9b01c', -28);
    disc(120, 300, 72, day ? '#fff3cf' : '#ffe9b0', -27);
    disc(-190, -330, 240, day ? '#a8684f' : '#22305a', -26);
    disc(170, -390, 270, day ? '#8d5548' : '#1b2749', -25);
    rect(-502, 394, day ? '#5a3a3f' : '#10172c', -24);
  }
  update(dt: number): void {
    this.time += dt;
    this.walkers.forEach((w, i) => {
      w.x += dt * 32;
      if (w.x > 370) w.x -= 750;
      const t = this.time + i * 0.7, hop = w.kind === 'umbrella' ? Math.max(0, Math.sin(t * 4)) : 0;
      animate(w.fig, w.kind, { x: w.x, y: w.y, flip: 1, size: w.s, age: t, punch: 0, air: hop * 0.6, duck: w.kind === 'umbrella' ? Math.max(0, -Math.sin(t * 4)) * 0.6 : 0, turn: 0, lean: hop });
    });
  }
}

let backdrop: Backdrop | null = null;
let screenMenu: Menu | null = null;
let run: Run | null = null;
let lobby: Lobby | null = null;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;
type Mode = 'one' | 'two' | 'online';

/** A night and the powers, from the platform. */
const numbers = (ctx: Ctx, night: number): Promise<[Night, Upgrades]> => Promise.all([ctx.content.get<Night>('nights', night), ctx.content.get<Upgrades>('charms')]);

function updateScreen(dt: number): void { tick(dt); backdrop?.update(dt); screenMenu?.update(dt); }

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    fonts: FONTS,
    sounds: SOUNDS,
    music: TUNES,
  },
  actions: {
    // Alone, both sticks and both sets of keys move the one hero.
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    // Confirms in menus: A on a gamepad. Pause during a run: X.
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    menu: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    move2: { kind: 'stick', label: 'Move', keys: 'arrows', player: 2 },
    ok2: { kind: 'button', label: 'OK', keys: ['NumpadEnter', 'ShiftRight'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const t = TEXT[langOf(ctx)];
        ctx.audio.music('title', { volume: 0.55 });
        dress(ctx);
        backdrop = new Backdrop(ctx, false);
        const m = (screenMenu = new Menu(ctx, 0, 0, 330, 66));
        const title = m.text(230, t.title, 118, PAL.paper, 0, { font: 'brush', gradient: ['#fffbe8', '#f2b45a'], outline: { color: '#3a0f12', width: 7 }, shadow: { color: '#060812', dy: -5, blur: 10 } });
        title.scaleX = title.scaleY = 0.7;
        void title.tween({ scaleX: 1, scaleY: 1 }, 0.5, 'back');
        m.text(144, t.subtitle, 28, PAL.gold);
        const best = ctx.content.best('nights', NIGHT.one);
        if (best > 0) m.text(102, t.best + ' ' + best, 24, '#d9dff0');
        m.button(34, t.start, () => ctx.goto('play', 'one'), true, 0.15);
        m.button(-42, t.two, () => ctx.goto('two'), false, 0.2);
        m.button(-118, t.online, () => ctx.goto('online'), false, 0.25);
        m.button(-194, t.rank, () => ctx.platform.rank.show(), false, 0.3, true);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); },
    },

    /** Two at one device: who is who, and what moves them. */
    two: {
      controls: 'none',
      enter(ctx: Ctx) {
        const t = TEXT[langOf(ctx)];
        dress(ctx);
        backdrop = new Backdrop(ctx, false);
        const m = (screenMenu = new Menu(ctx, 0, 0, 330, 72)), hint = t.twoHint.split('|')[['touch', 'keys', 'pad'].indexOf(ctx.input.device)];
        m.panel(150, 500, 480);
        m.line(326, t.two, 46, 400, PAL.text, 0, { font: 'brush', ...GILT });
        [t.red, t.blue].forEach((name, i) => {
          const x = i ? 112 : -112;
          m.picture(x, 176, i ? 'hero2' : 'hero', 1.9);
          m.line(80, name, 24, 200, i ? '#7fe0f0' : '#ff9a86', x);
        });
        m.line(26, hint, 21, 420, PAL.gold);
        m.line(-14, t.twoLine, 21, 420, '#e6d9b8');
        m.button(-150, t.start, () => ctx.goto('play', 'two'), true, 0.1);
        m.button(-236, t.back, () => ctx.goto('title'), false, 0.15);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); },
    },
    /** Finding each other over the network. */
    online: {
      controls: 'none',
      async enter(ctx: Ctx) {
        ctx.audio.music('title', { volume: 0.5 }); dress(ctx); screenMenu = null; backdrop = new Backdrop(ctx, false);
        // The night is here before a friend is, so both can begin at once.
        await numbers(ctx, NIGHT.two);
        lobby = new Lobby(ctx);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); lobby?.update(dt); },
      leave() { lobby?.leave(); lobby = null; },
    },

    play: {
      // A finger anywhere steers; Run draws the pause button itself.
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const mode = (data as Mode | undefined) ?? 'one', { room } = net(ctx);
        dress(ctx);
        const [night, charms] = await numbers(ctx, mode === 'one' ? NIGHT.one : NIGHT.two);
        run = new Run(ctx, night, charms, mode !== 'one', mode === 'online' && room?.round ? new Link(room) : null);
      },
      update(_ctx: Ctx, dt: number) { run?.update(dt); },
      leave() { run = null; },
    },

    result: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const t = TEXT[langOf(ctx)];
        const o = (data as Outcome | undefined) ?? { win: false, bossDown: false, time: 0, kills: 0, level: 1, score: 0 };
        ctx.audio.music(null);
        // The title piece comes back once the last phrase of the run has died away.
        ctx.time.after(5.5, () => ctx.audio.music('title', { volume: 0.5 }));
        screenMenu = null;
        dress(ctx);
        backdrop = new Backdrop(ctx, o.win);
        // Two have a ranking and a best of their own.
        const { two } = o, night = two ? NIGHT.two : NIGHT.one, before = ctx.content.best('nights', night), { room } = net(ctx);
        if (two?.online && room?.round) Lobby.over = room.round.seed;
        const { ok } = await ctx.content.result('nights', night, { won: o.win, score: o.score, rank: o.score, ...(two ? { board: 'two' } : {}) });
        ctx.platform.event('game_over', { players: two ? 2 : 1, win: o.win, boss: o.bossDown, score: o.score, time: Math.floor(o.time), kills: o.kills, level: o.level });
        await ctx.platform.ads.break();

        const m = (screenMenu = new Menu(ctx, 0, 0, 330, 72));
        const ink = PAL.text;
        m.panel(145, 480, 450);
        const head = m.text(306, o.win ? t.win : two ? t.bothDown : t.lose, 62, PAL.gold, 0, { font: 'brush', ...GILT, ...(o.win ? {} : { gradient: ['#ffd9cc', '#e2483a'] as [Color, Color] }) });
        head.scaleX = head.scaleY = 0.5;
        void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
        if (o.bossDown) m.text(258, t.winBoss, 24, PAL.gold);
        m.text(206, t.score, 23, '#e6d9b8');
        const score = m.text(152, '0', 68, ink, 0, { gradient: ['#ffffff', '#ffdf9a'] });
        if (ok && o.score > before) m.text(96, t.newBest, 26, PAL.gold); else m.text(96, (two ? t.bestTwo : t.best) + ' ' + before, 23, '#e6d9b8');
        [[t.time, clock(o.time)], [t.kills, String(o.kills)], [t.level, String(o.level)]].forEach(([name, value], i) => {
          m.text(42, name, 21, '#e6d9b8', (i - 1) * 134);
          m.text(4, value, 34, ink, (i - 1) * 134);
        });
        if (two) {
          // Who has banished how many.
          m.panel(-140, 480, 96);
          [0, 1].forEach((i) => { m.picture(i ? 34 : -196, -138, i ? 'hero2' : 'hero', 0.8); m.line(-124, i === two.me && two.online ? t.you : i ? t.blue : t.red, 18, 130, i ? '#7fe0f0' : '#ff9a86', i ? 134 : -96); m.text(-154, t.kills + ' ' + two.kills[i], 22, ink, i ? 134 : -96); });
        }
        // The score counts up.
        let shown = 0;
        const stop = ctx.time.every(0.04, () => {
          shown = Math.min(o.score, shown + Math.max(10, Math.ceil(o.score / 22)));
          if (score.alive) score.setText(String(shown));
          if (shown >= o.score) stop();
        });
        const y = two ? -238 : -130;
        if (two?.online) m.button(y, t.toRoom, () => ctx.goto('online'), true, 0.2); else m.button(y, t.retry, () => ctx.goto('play', two ? 'two' : 'one'), true, 0.2);
        m.button(y - 84, t.rank, () => ctx.platform.rank.show(two ? 'two' : undefined), false, 0.25, true);
        m.button(y - 168, t.home, () => { if (two?.online) net(ctx).room?.leave(); ctx.goto('title'); }, false, 0.3);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); },
    },
  },
});
