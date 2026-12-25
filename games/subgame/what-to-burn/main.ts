// What Shall We Burn: thirty nights of snow, one stove, forty things of the house, and somebody at the window who asks for the one that was burnt.
//
// rules.ts  things, days, cold, callers     night.ts  one night as numbers     check-winter.mjs  proof of both
// house.ts  dusk and night on the screen    pages.ts  title, day, dawn, album, wall, endings
// things.ts  names and stories of the forty things    words.ts  all other words    scratch.ts  the knife    art.ts  every picture, drawn by program until a file replaces it    kit.ts  writing, menus, saved progress    sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { enterHouse } from './house';
import { H, W } from './kit';
import { enterAlbum, enterDawn, enterDay, enterDream, enterEnd, enterPast, enterTitle, enterWall } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y.
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, ok: b('Choose, put into the stove', ['Space', 'Enter']), wood: b('One bundle of wood', ['KeyF']), bank: b('Hold: bank the fire', ['KeyS']), back: b('Back', ['Backspace']), a1: b('Answer 1', ['Digit1']), a2: b('Answer 2', ['Digit2']), a3: b('Answer 3', ['Digit3']), a4: b('Answer 4', ['Digit4']), roll: b('Choose'), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, day: { enter: enterDay, controls: none }, house: { enter: enterHouse, controls: none }, dawn: { enter: enterDawn, controls: none }, dream: { enter: enterDream, controls: none }, past: { enter: enterPast, controls: none }, end: { enter: enterEnd, controls: none }, album: { enter: enterAlbum, controls: none }, wall: { enter: enterWall, controls: none } },
});
