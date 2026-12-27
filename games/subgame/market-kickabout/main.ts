// Market Kickabout: three against three and a keeper on each side, in a covered market after closing time. Alone,
// two at one device, or up to four over the net; the computer takes every free place.
//
// rules.ts   the whole match: figures, ball, computer players, keepers (check-match.mjs, check-people.mjs)
// link.ts    who moves the match on: this device alone, or together with others over the net
// play.ts    the match on the screen: hands, events, sounds, the end
// scene.ts   the yard, the figures and their motions, the marks, the viewer
// hud.ts     score board, bars, great words
// attract.ts the match behind the menus
// menu.ts    choice of stalls and strength, how to play
// lobby.ts   meeting friends over the net
// kit.ts     words, buttons, panels, the frame for gamepads
// look.ts    every picture, colours, styles, the models made in blender/
// effects.ts particles
// sounds.ts  the sounds, written by art-tool/sound/install.mjs
// words.ts   every word in English, Japanese and Chinese

import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { Attract } from './attract';
import { L, Screen, type Kind } from './kit';
import { lobbyScene } from './lobby';
import { CREAM, GOLD, H, IMAGES, LATER, MODELS, W } from './look';
import { before, help } from './menu';
import { playScene } from './play';
import { MUSIC, SOUNDS } from './sounds';

let attract: Attract | null = null;
function titleScene(ctx: Ctx, from?: unknown): void {
  attract = null;
  const n = net(ctx);
  // Someone who follows an invitation, or opened the page again in the middle of a match, goes straight to the yard.
  const yard = n.invited ?? ctx.save.get<string>('yard', '');
  if (from === undefined && yard && !n.room) { ctx.goto('lobby', yard); return; }
  const s = new Screen(ctx);
  attract = new Attract(s);
  void ctx.load(LATER);
  ctx.audio.music('title', { volume: 0.4, fade: 1 });
  const x = -350, name = s.say('title');
  s.sign(x, 254, name, s.fit(name, 84, 520), CREAM, L.hud);
  s.sign(x, 184, s.say('subtitle'), s.fit(s.say('subtitle'), 27, 560), GOLD, L.hud);
  let open = false;
  const shut = (): void => { open = false; };
  let y = 112;
  const add = (tag: string, kind: Kind, fn: () => void): void => { s.button(x, y, 390, 74, s.say(tag), kind, tag, L.hud, () => { if (!open) fn(); }); y -= 81; };
  add('solo', 'red', () => { open = true; before(s, 'solo', shut); });
  add('cup', 'red', () => { open = true; before(s, 'cup', shut); });
  add('duo', 'blue', () => { open = true; before(s, 'duo', shut); });
  add('pair', 'blue', () => { open = true; before(s, 'pair', shut); });
  add('online', 'blue', () => ctx.goto('lobby'));
  add('help', 'wood', () => { open = true; help(s, shut); });
}

export default defineGame({
  musicFade: true,
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: IMAGES, models: MODELS, later: LATER, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign.ttf', zh: 'sign-zh.ttf', en: 'sign.ttf' }, 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  // One person may use both sides of the keyboard. The order gives the buttons of a gamepad: A, X, B, Y.
  actions: {
    moveA: { kind: 'stick', label: 'Move', keys: 'wasd' },
    passA: { kind: 'button', label: 'Pass', keys: ['KeyF', 'Space'] },
    shootA: { kind: 'button', label: 'Shoot', keys: ['KeyG'] },
    runA: { kind: 'button', label: 'Run', keys: ['ShiftLeft'] },
    menu: { kind: 'button', label: 'Menu', keys: ['Escape', 'KeyP'] },
    moveB: { kind: 'stick', label: 'Move (right)', keys: 'arrows', player: 2 },
    passB: { kind: 'button', label: 'Pass (right)', keys: ['KeyK', 'Numpad1'], player: 2 },
    shootB: { kind: 'button', label: 'Shoot (right)', keys: ['KeyL', 'Numpad2'], player: 2 },
    runB: { kind: 'button', label: 'Run (right)', keys: ['KeyM', 'ShiftRight', 'Numpad3'], player: 2 },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter: titleScene, update: (_ctx, dt) => attract?.update(dt) },
    lobby: { controls: 'none', ...lobbyScene() },
    play: { controls: ['moveA', 'passA', 'shootA', 'runA'], ...playScene() },
  },
});
