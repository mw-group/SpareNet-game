// Ebb Court: volleyball two against two on a sandbank that the tide leaves dry, for one to four people.
//
// ball.ts    how the ball flies; match.ts the rules: whose ball it is, what a touch does, points; bot.ts the computer
// play.ts    one match on the screen; view.ts its picture; link.ts friends on other machines
// menu.ts    title, choice of place and players, how to play; lobby.ts the room of an online match
// cast.ts    the six players; look.ts places, colours, plates; words.ts every word in three languages; ui.ts small helpers
// blender/   makes players and scenery; check-match.mjs lets the computer play against itself without any picture

import { defineGame } from '../../../engine/api/core';
import { lobby } from './lobby';
import { IMAGES } from './look';
import { help, setup, title } from './menu';
import { duel, play } from './play';
import { MUSIC, SOUNDS } from './sounds';
import { MODELS } from './view';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC, models: MODELS,
    fonts: { num: { ja: 'fonts/num.ttf', en: 'fonts/num.ttf', zh: 'fonts/num.ttf' }, sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // One person may use both sides of the keyboard; with two, the left one has WASD, the right one the arrows.
  actions: {
    moveA: { kind: 'stick', label: 'Move', keys: 'wasd' },
    hitA: { kind: 'button', label: 'Hit', keys: ['Space'] },
    softA: { kind: 'button', label: 'Soft', keys: ['KeyE', 'ShiftLeft'] },
    moveB: { kind: 'stick', label: 'Move (right)', keys: 'arrows', player: 2 },
    hitB: { kind: 'button', label: 'Hit (right)', keys: ['Enter'], player: 2 },
    softB: { kind: 'button', label: 'Soft (right)', keys: ['Slash', 'ShiftRight'], player: 2 },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  scenes: { title, setup, help, lobby, play, duel },
  start: 'title',
});
