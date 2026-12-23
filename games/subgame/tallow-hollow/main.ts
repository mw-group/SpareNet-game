// The Last Night of Tallow Hollow: a first-person adventure among the wax dead.
//
// The great candle of a town of candle makers has gone out, and the dead walk the streets wrapped in wax.
// A stranger comes with the last cable car and, led by a voice on the radio, goes through the town, the
// wax works and the crypt to light it again.
//
// rules.ts   walking, shooting, the dead, doors and keys, without any drawing; check-areas.mjs plays it
// maps.ts    the three areas
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size, the style of buttons and panels
// models.ts  the list of models made in Blender (scripts in blender/) and a few plain shapes
// place.ts   builds an area out of its plan, with the light of its lamps
// figures.ts which motion the dead make when
// scene.ts   what is seen of the rules
// effects.ts particles
// hud.ts     health, ammunition, goal, radio
// kit.ts     words, buttons and panels on the flat screen
// menu.ts    the settings
// play.ts    the game scene
// main.ts    the title, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import * as E from './effects';
import { L, Panel, Screen } from './kit';
import { CREAM, GOLD, H, IMAGES, PALE, W } from './look';
import { settings } from './menu';
import { FILES } from './models';
import { playScene, type PlayData, type Saved } from './play';
import type { Level } from './rules';

function titleScene(ctx: Ctx): void {
  const s = new Screen(ctx);
  ctx.audio.music('title', { volume: 0.4, fade: 1 });
  s.pic('bg-title', 0, 0, 0);
  s.fx.emitter(E.motes, { x: 0, y: 0, rate: 5 });
  const saved = ctx.save.get<Saved | null>('candle', null);
  const x = -330;
  s.sign(x, 214, s.say('title'), s.lang === 'en' ? 76 : 104, CREAM, L.hud);
  s.sign(x, 126, s.say('subtitle'), 38, GOLD, L.hud);
  let open: Panel | null = null;
  const free = (fn: () => void) => (): void => { if (!open) fn(); };
  let y = 14;
  const add = (label: string, kind: 'red' | 'gold' | 'blue', tag: string, fn: () => void): void => { s.button(x, y, 360, 88, label, kind, tag, L.hud, free(fn)); y -= 100; };
  if (saved) add(s.say('resume'), 'red', 'resume', () => ctx.goto('play', { saved: saved.state, tally: saved.tally } satisfies PlayData));
  add(s.say('start'), saved ? 'gold' : 'red', 'start', () => { open = levels(s, () => { open = null; }); });
  add(s.say('settings'), 'blue', 'settings', () => { open = settings(s, () => { open = null; }); });
}

function levels(s: Screen, done: () => void): Panel {
  const p = new Panel(s, 840, 560, s.say('choose'));
  (['easy', 'normal', 'hard'] as const).forEach((name, i) => {
    const y = 108 - i * 104;
    p.button(-244, y, 260, 84, s.say(name), i === 1 ? 'red' : i ? 'gold' : 'blue', name, () => s.ctx.goto('play', { area: 'town', level: i as Level } satisfies PlayData));
    p.left(-90, y, s.say(name + 'Text'), 23, PALE, 460);
  });
  p.button(0, -206, 240, 72, s.say('back'), 'blue', 'back', () => { p.close(); done(); });
  return p;
}

const SOUNDS = ['tap', 'shot-pistol', 'shot-coach', 'arc', 'reload-pistol', 'reload-coach', 'click', 'swing', 'hit', 'clink', 'crack', 'melt', 'burst', 'splash', 'moan', 'moan-high', 'roar', 'bubble', 'hurt', 'find', 'heal', 'take', 'door', 'gate', 'locked', 'steam', 'kindle', 'paper', 'goal', 'radio', 'step', 'win', 'lose'];
const MUSIC = ['title', 'town', 'works', 'tower', 'boss'];
const files = (names: string[], pre = ''): Record<string, string> => Object.fromEntries(names.map((n) => [n, pre + n + '.wav']));

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    models: FILES,
    sounds: files(SOUNDS),
    music: files(MUSIC, 'music-'),
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    fire: { kind: 'button', label: 'Fire', keys: ['Mouse0', 'Space'] },
    use: { kind: 'button', label: 'Use', keys: ['KeyE', 'KeyF'] },
    reload: { kind: 'button', label: 'Reload', keys: ['KeyR'] },
    swap: { kind: 'button', label: 'Gun', keys: ['KeyQ'] },
    run: { kind: 'button', label: 'Run', keys: ['ShiftLeft', 'ShiftRight'] },
    wheel: { kind: 'button', label: 'Next', keys: ['WheelDown'] },
    back: { kind: 'button', label: 'Previous', keys: ['WheelUp'] },
    gun1: { kind: 'button', label: '1', keys: ['Digit1'] },
    gun2: { kind: 'button', label: '2', keys: ['Digit2'] },
    gun3: { kind: 'button', label: '3', keys: ['Digit3'] },
    menu: { kind: 'button', label: 'Menu', keys: ['KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter: titleScene },
    play: { controls: ['move', 'fire', 'use', 'reload', 'swap'], ...playScene() },
  },
});
