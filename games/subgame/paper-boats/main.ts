// Paper Boats. Four folded boats race down a stream in the garden. The current is not equally fast everywhere,
// and paper soaks up water: a wet boat is slow until it has been in the sun.
//
// rules.ts holds the rules and the pilots without any picture, content/ the eight streams (kept by the platform), streams.ts what becomes of them and the rivals,
// look.ts every model, water.ts the stream on the screen, play.ts one race, hud.ts what a player reads in it, link.ts a
// race over the network, lobby.ts the way to each other, panel.ts the buttons, text.ts the words. check-streams.mjs races every stream by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { H, MODELS, PAL, TEAM, W } from './look';
import { PETALS } from './effects';
import { net } from '../../../engine/api/net';
import { Lobby } from './lobby';
import { Panel, dress } from './panel';
import { Play, clock, loadSaved, raceOn, type Setup } from './play';
import { Pilot, Race } from './rules';
import { FONTS, IMAGES } from './skin';
import { SHOW, build, rivals } from './streams';
import { TEXT, langOf, pick } from './text';
import { Water } from './water';
import { hear, MUSIC, SOUNDS } from './sounds';

let menu: Panel | null = null;
let play: Play | null = null;
let lobby: Lobby | null = null;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;
/** The stream chosen last for a race between people, and how the two at one device sit. */
let chosen = 0, across: boolean | null = null;
/** Where the frame of keys and gamepad stood before a menu was drawn anew. */
let kept = -1;
let show: { race: Race; water: Water; pilots: Pilot[] } | null = null;

function menuStep(ctx: Ctx, dt: number): void {
  if (show) {
    // Behind the title the four race by themselves.
    const { race, water, pilots } = show, d = Math.min(dt, 0.05);
    for (const n of race.step(d, pilots.map((p, i) => p.think(race, i, d)))) water.react(n);
    water.update(d, pilots.map((p) => p.dreaming > 0));
    if (race.boats[0].s > race.stream.finish) { ctx.goto('title'); return; }
  }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

/** The garden behind the menus. */
function garden(ctx: Ctx): void {
  ctx.audio.music('garden', { volume: 0.5 });
  ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#86b865' }, layer: -6 });
  ctx.world.spawn({ x: 0, y: 0, image: 'map-bg', size: { width: W, height: H }, layer: -5 });
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { models: MODELS, images: IMAGES, fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: '1', keys: 'wasd' }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    move2: { kind: 'stick', label: '2', keys: 'arrows', player: 2 }, ok2: { kind: 'button', label: 'OK', keys: ['NumpadEnter'], player: 2 },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 124 : lang === 'ja' ? 76 : 74, { random } = ctx, race = new Race(build(1, SHOW)), fire = dress(ctx);
        ctx.audio.music('garden', { volume: 0.5 });
        show = { race, water: new Water(ctx, race.stream, 0, race, fire), pilots: [{ ...rivals(1)[0], slip: 99 }, ...rivals(0.6)].map((n) => new Pilot(n, () => random.next())) };
        const m = (menu = new Panel(ctx));
        m.title(0, 342, w.title, size, { outline: { color: PAL.ink, width: 9 }, spacing: lang === 'zh' ? 4 : 0 });
        m.board(0, 246, 400, 52, 'plaque'); m.text(0, 247, w.subtitle, 25, PAL.gold);
        m.button(0, -280, 400, 76, 'main', () => { hear(ctx, 'tap'); ctx.goto('map'); }, w.start, 36);
        m.button(-125, -360, 238, 68, 'side', () => { hear(ctx, 'tap'); ctx.goto('two'); }, w.two, 25);
        m.button(125, -360, 238, 68, 'side', () => { hear(ctx, 'tap'); ctx.goto('online'); }, w.online, 25);
        m.button(0, -434, 340, 64, 'side', () => { hear(ctx, 'tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { show = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx), fire = dress(ctx, 20);
        garden(ctx);
        fire.emitter(PETALS, { x: 60, y: H / 2, rate: 1.6 });
        const m = (menu = new Panel(ctx));
        m.board(42, H / 2 - 62, 396, 74, 'plaque'); m.title(42, H / 2 - 61, w.map, 34);
        m.button(-W / 2 + 60, H / 2 - 62, 88, 74, 'side', () => { hear(ctx, 'tap'); ctx.goto('title'); }, '←', 34);
        for (let i = 0; i < ctx.content.count('streams'); i++) {
          const x = i % 2 ? 128 : -128, y = 280 - Math.floor(i / 2) * 186, open = ctx.content.open('streams', i);
          const b = m.button(x, y, 236, 168, 'tile', () => { hear(ctx, 'tap'); void raceOn(ctx, { mode: 'solo', level: i }); }), flat = { shadow: undefined };
          b.on = open;
          b.parts.push(m.text(x, y + 34, String(i + 1), 54, open ? PAL.main : '#8fa9ad', 'center', undefined, { font: 'number', ...flat }));
          if (!open) { b.parts[0].alpha = 0.62; continue; }
          m.text(x, y - 12, best[i] ? clock(best[i]) : '–', 23, PAL.side, 'center', undefined, flat);
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 44, y - 46, 16, (stars[i] ?? 0) > k);
        }
        // Keys begin at the newest open card; the first button is the way back.
        m.first = m.buttons.filter((b) => b.on).length - 1;
        m.board(0, -H / 2 + 46, 300, 56, 'plaque');
        m.text(0, -H / 2 + 46, `${w.total} ${stars.reduce((a, b) => a + (b ?? 0), 0)} / ${ctx.content.count('streams') * 3}`, 25, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },
    /** Two at one device: which stream, and how they sit. */
    two: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], again = (): void => { hear(ctx, 'tap'); kept = menu?.spot ?? -1; ctx.goto('two'); };
        // On a touch screen face to face, with keys or gamepads side by side, until they choose.
        const face = across ?? ctx.input.device === 'touch';
        // A round over the network may have been on a stream that is not open here.
        chosen = Math.min(chosen, ctx.content.reached('streams'));
        dress(ctx, 20); garden(ctx);
        const m = (menu = new Panel(ctx));
        m.button(-W / 2 + 56, H / 2 - 56, 84, 70, 'side', () => { hear(ctx, 'tap'); ctx.goto('title'); }, '←', 32);
        m.board(38, H / 2 - 56, 372, 76, 'plaque'); m.swap(null, 38, H / 2 - 55, w.two, 27, PAL.paper, 320);
        m.board(0, 300, 310, 64, 'plaque'); m.title(0, 301, w.stream.replace('#', String(chosen + 1)), 30);
        const open = ctx.content.reached('streams') + 1;
        if (open > 1) for (const d of [-1, 1]) m.button(208 * d, 300, 76, 68, 'side', () => { chosen = (chosen + d + open) % open; again(); }, d < 0 ? '‹' : '›', 40);
        if (open < ctx.content.count('streams')) { m.board(0, 358, 470, 38, 'plaque'); m.swap(null, 0, 359, w.onlyOpen, 20, PAL.gold, 430); }
        m.board(0, 90, 524, 310);
        [0, 1].forEach((i) => {
          const x = i ? 118 : -118;
          m.text(x, 196, face || ctx.input.device === 'touch' ? (i ? w.lower : w.upper) : i ? w.right1 : w.left1, 23, PAL.dim);
          m.board(x, 90, 164, 156, 'tile', 1); m.picture(x, 92, 'face' + i, 120, 5);
          m.text(x, -14, w.boats[i], 25, PAL.paper); m.dot(x, 158, 9, TEAM[i], 4);
        });
        m.board(0, -140, 524, 116); m.swap(null, -190, -140, w.seats, 23, PAL.paper, 100);
        [w.across, w.beside].forEach((name, i) => m.button(-46 + i * 184, -140, 176, 66, (i === 0) === face ? 'main' : 'side', () => { across = i === 0; again(); }, name, 23));
        m.board(0, -246, 500, 56, 'plaque'); m.swap(null, 0, -245, face ? w.faceHint : pick(ctx, w.besideHint), 21, PAL.gold, 450);
        m.first = m.buttons.length;
        m.button(0, -H / 2 + 106, 400, 92, 'main', () => { hear(ctx, 'tap'); void raceOn(ctx, { mode: 'two', level: chosen, face }); }, w.start, 38);
        m.resume(kept); kept = -1;
      },
      update: menuStep,
      leave() { menu = null; },
    },
    /** Finding each other over the network. */
    online: {
      controls: 'none',
      enter(ctx: Ctx) { dress(ctx, 20); garden(ctx); lobby = new Lobby(ctx, chosen); },
      update(_ctx: Ctx, dt: number) { lobby?.update(dt); },
      leave() { if (lobby) { lobby.leave(); chosen = lobby.level; } lobby = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const setup = data as Setup; play = new Play(ctx, setup, setup.mode === 'online' ? net(ctx).room : null); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
