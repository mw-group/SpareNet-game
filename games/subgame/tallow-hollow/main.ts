// The Last Night of Tallow Hollow: a first-person adventure among the wax dead.
//
// The great candle of a town of candle makers has gone out, and the dead walk the streets wrapped in wax.
// A stranger comes with the last cable car and, led by a voice on the radio, goes through the town, the
// wax works and the crypt to light it again.
//
// rules.ts   walking, shooting, the dead, doors and keys, without any drawing; check-areas.mjs plays it
// content/   what is kept on the platform and not in the game's files: areas.ts the three places with everything in
//            them, numbers.ts guns and the dead
// maps.ts    makes an area out of its plan
// words.ts   buttons, hints and names in English, Japanese and Chinese
// look.ts    every picture with its size, the style of buttons and panels
// models.ts  the list of models made in Blender (scripts in blender/) and a few plain shapes
// place.ts   builds an area out of its plan, with the light of its lamps
// figures.ts which motion the dead make when
// scene.ts   what is seen of the rules
// effects.ts particles
// sounds.ts  which sound belongs to what happens
// hud.ts     health, ammunition, goal, radio
// kit.ts     words, buttons and panels on the flat screen
// menu.ts    the settings
// hands.ts   from keys, mouse and thumbs to a wish
// play.ts    the game scene
// together.ts two players over the net: who decides what, and how it is shared; check-together.mjs plays it
// lobby.ts   the way to a friend's room
// pair.ts    the game scene for two
// company.ts what it shows beside the usual
// main.ts    the title, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import * as E from './effects';
import { L, Panel, Screen } from './kit';
import { CREAM, GOLD, H, IMAGES, W } from './look';
import { lobbyScene } from './lobby';
import { PLACES } from './maps';
import { settings } from './menu';
import { FILES, LATER } from './models';
import { pairScene } from './pair';
import { playScene, type PlayData, type Saved } from './play';
import { MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx, from?: unknown): void {
  // An invite link, or a page that was opened again in the middle of a night for two, leads into the room at once.
  const n = net(ctx), room = n.invited ?? ctx.save.get('room', '');
  if (from === undefined && room && !n.room) { ctx.goto('lobby', room); return; }
  const s = new Screen(ctx);
  ctx.audio.music('title', { volume: 0.4, fade: 1 });
  s.pic('bg-title', 0, 0, 0);
  s.menus = true;
  void ctx.load(LATER);
  s.fx.emitter(E.motes, { x: 0, y: 0, rate: 5 });
  const kept = ctx.save.get<Saved | null>('candle', null);
  // A night can only go on in a place that the platform has opened.
  const saved = kept && PLACES.indexOf(kept.state.area) <= ctx.content.reached('areas') ? kept : null;
  const x = -330;
  s.sign(x, 214, s.say('title'), s.lang === 'en' ? 76 : 104, CREAM, L.hud);
  s.sign(x, 126, s.say('subtitle'), 38, GOLD, L.hud);
  let open: Panel | null = null;
  const free = (fn: () => void) => (): void => { if (!open) fn(); };
  let y = saved ? 34 : 14;
  const add = (label: string, kind: 'red' | 'gold' | 'blue', tag: string, fn: () => void): void => { s.button(x, y, 360, saved ? 80 : 88, label, kind, tag, L.hud, free(fn)); y -= saved ? 90 : 100; };
  if (saved) add(s.say('resume'), 'red', 'resume', () => ctx.goto('play', { saved: saved.state, tally: saved.tally } satisfies PlayData));
  const begin = (): void => ctx.goto('play', { area: 'town' } satisfies PlayData);
  add(s.say('start'), saved ? 'gold' : 'red', 'start', () => { if (saved) open = afresh(s, begin, () => { open = null; }); else begin(); });
  add(s.say('two'), 'gold', 'two', () => ctx.goto('lobby'));
  add(s.say('settings'), 'blue', 'settings', () => { open = settings(s, () => { open = null; }); });
}

/** Only somebody with a night of their own is asked: it would be replaced. The way back comes first, so a key pressed in haste does no harm. */
function afresh(s: Screen, begin: () => void, done: () => void): Panel {
  const p = new Panel(s, 720, 340, s.say('start'));
  p.text(0, 24, s.say('replaced'), 27, CREAM, 600);
  p.button(-160, -92, 290, 82, s.say('back'), 'blue', 'back', () => { p.close(); done(); });
  p.button(160, -92, 290, 82, s.say('begin'), 'red', 'afresh', begin);
  return p;
}

export default defineGame({
  musicFade: true,
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    models: FILES,
    later: LATER,
    sounds: SOUNDS,
    music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    fire: { kind: 'button', label: 'Fire', keys: ['Mouse0', 'Space'] },
    use: { kind: 'button', label: 'Use', keys: ['KeyE', 'KeyF'] },
    reload: { kind: 'button', label: 'Reload', keys: ['KeyR'] },
    swap: { kind: 'button', label: 'Gun', keys: ['KeyQ'] },
    run: { kind: 'button', label: 'Run', keys: ['ShiftLeft', 'ShiftRight'] },
    menu: { kind: 'button', label: 'Menu', keys: ['KeyP'] },
    // For buttons and panels only.
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter', 'Space'] },
    out: { kind: 'button', label: 'Back', keys: ['Escape'] },
    wheel: { kind: 'button', label: 'Next', keys: ['WheelDown'] },
    back: { kind: 'button', label: 'Previous', keys: ['WheelUp'] },
    gun1: { kind: 'button', label: '1', keys: ['Digit1'] },
    gun2: { kind: 'button', label: '2', keys: ['Digit2'] },
    gun3: { kind: 'button', label: '3', keys: ['Digit3'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter: titleScene },
    play: { controls: ['move', 'fire', 'use', 'reload', 'swap'], ...playScene() },
    lobby: lobbyScene(),
    pair: { controls: ['move', 'fire', 'use', 'reload', 'swap'], ...pairScene() },
  },
});
