// Upstairs Billiards: eight-ball, nine-ball and trick shots in a small room above a rainy street, against three
// guests, with a friend at the same device or at a distance.
//
// physics.ts how the balls slide, roll, spin and fall; the same on every machine (check-balls.mjs)
// rules.ts   eight-ball and nine-ball (check-rules.mjs)
// brain.ts   how the computer thinks about a shot
// match.ts   frames, score, the moves that are sent
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size, the style of buttons and panels, the models made in blender/
// scene.ts   the room, the balls, the cue, the aiming line, the viewer
// hud.ts     players, score, strength, place of the tip, messages
// effects.ts particles
// sounds.ts  the sounds, written by art-tool/sound/install.mjs
// kit.ts     words, buttons and panels on the flat screen
// menu.ts    settings, choice of a match
// lobby.ts   meeting a friend over the net
// puzzles.ts the trick shots; check-puzzles.mjs proves them and keeps how in assets/ways.json
// play.ts    the game scene
// main.ts    the title, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import * as E from './effects';
import { L, Panel, Screen, type Kind } from './kit';
import { lobbyScene } from './lobby';
import { CREAM, GOLD, H, IMAGES, MODELS, W } from './look';
import type { Mode, Setup } from './match';
import { GUESTS, guests, puzzles, settings, two, type Choice } from './menu';
import { playScene } from './play';
import { MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx, from?: unknown): void {
  const n = net(ctx);
  // Someone who follows an invitation, or opened the page again in the middle of a match, goes straight to the table.
  const table = n.invited ?? ctx.save.get<string>('table', '');
  if (from === undefined && table && !n.room) { ctx.goto('lobby', table); return; }
  const s = new Screen(ctx);
  ctx.audio.music('title', { volume: 0.42, fade: 1 });
  s.pic('bg-title', 0, 0, 0);
  s.fx.emitter(E.motes, { x: 0, y: 0, rate: 4 });
  const x = -350;
  s.sign(x, 236, s.say('title'), s.lang === 'en' ? 62 : 84, CREAM, L.hud);
  s.sign(x, 166, s.say('subtitle'), 28, GOLD, L.hud);
  let open: Panel | null = null;
  const shut = (): void => { open = null; };
  const go = (mode: Mode, c: Choice, skill: number, names: [string, string], faces: [string, string]): void => ctx.goto('play', { mode: mode, game: c.game, race: c.race, skill: skill, seed: ctx.random.int(1, 2e9), names: names, faces: faces, me: 0 } satisfies Setup);
  let y = 96;
  const add = (tag: string, kind: Kind, fn: () => void): void => { s.button(x, y, 380, 74, s.say(tag), kind, tag, L.hud, () => { if (!open) fn(); }); y -= 80; };
  add('solo', 'red', () => { open = guests(s, (skill, c) => go('solo', c, skill, [s.say('you'), s.say(GUESTS[skill])], ['face-you', 'face-' + GUESTS[skill]]), shut); });
  add('duo', 'gold', () => { open = two(s, (c) => go('duo', c, 0, [s.say('p1'), s.say('p2')], ['face-you', 'face-guest']), shut); });
  add('online', 'gold', () => ctx.goto('lobby'));
  add('free', 'green', () => go('free', { game: 'free', race: 1 }, 0, [s.say('free'), ''], ['face-you', 'face-guest']));
  add('puzzle', 'green', () => { open = puzzles(s, shut); });
  add('settings', 'green', () => { open = settings(s, null, shut); });
  if (from === 'puzzles') open = puzzles(s, shut);
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    models: MODELS,
    sounds: SOUNDS,
    music: MUSIC,
    data: { ways: 'ways.json' },
    fonts: { sign: { ja: 'sign.ttf', zh: 'sign-zh.ttf', en: 'sign.ttf' }, 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    turn: { kind: 'stick', label: 'Aim', keys: 'arrows' },
    tip: { kind: 'stick', label: 'Tip', keys: 'wasd' },
    shoot: { kind: 'button', label: 'Shoot', keys: ['Space'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    fine: { kind: 'button', label: 'Fine', keys: ['ShiftLeft', 'ShiftRight'] },
    centre: { kind: 'button', label: 'Centre', keys: ['KeyX'] },
    view: { kind: 'button', label: 'View', keys: ['KeyV'] },
    pocket: { kind: 'button', label: 'Pocket', keys: ['KeyC'] },
    stop: { kind: 'button', label: 'Cancel', keys: ['KeyQ'] },
    higher: { kind: 'button', label: 'Higher', keys: ['WheelDown'] },
    lower: { kind: 'button', label: 'Lower', keys: ['WheelUp'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter: titleScene },
    lobby: { controls: 'none', ...lobbyScene() },
    play: { controls: 'none', ...playScene() },
  },
});
