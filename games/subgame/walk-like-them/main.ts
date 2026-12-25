// Walk Like Them: at night a long line of people who are no people passes through the old town. You walk among them, and nobody looks at you as long as you do what they do.
//
// rules.ts   the fourteen signs, the twelve streets, how the player is judged, nights by dice      check-walk.mjs  proof of it
// words.ts   every word, three languages     sounds.ts  names of the sounds     kit.ts  writing, menus, saved progress
// ink.ts     brush and wash      people.ts  the people of the line      art.ts  every picture, drawn by program until a file replaces it
// line.ts    people put together on the screen     street.ts  one walk down a street     pages.ts  title, walls, corner, stall, nights, the ends
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterBox, enterCorner, enterEnd, enterNight, enterRoles, enterStall, enterTitle, enterWall } from './pages';
import { MUSIC, SOUNDS } from './sounds';
import { enterStreet } from './street';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/brush-ja.ttf', en: 'fonts/brush-ja.ttf', zh: 'fonts/brush-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Bow, lift, turn; choose', keys: 'arrows' }, a1: b('Pick up, answer, choose', ['Space']), one: b('First answer', ['Digit1']), back: b('Back', ['Backspace']), two: b('Second answer', ['Digit2']), quick: b('One place up', ['ShiftRight', 'ShiftLeft']), three: b('Third answer', ['Digit3']), walk: b('Walk', ['ArrowRight', 'KeyD']), bow: b('Bow', ['ArrowDown', 'KeyS']), lift: b('Lift the lamp', ['ArrowUp', 'KeyW']), turn: b('Turn round', ['ArrowLeft', 'KeyA']), ok: b('Choose', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, wall: { enter: enterWall, controls: none }, corner: { enter: enterCorner, controls: none }, stall: { enter: enterStall, controls: none }, street: { enter: enterStreet, controls: none }, night: { enter: enterNight, controls: none }, box: { enter: enterBox, controls: none }, roles: { enter: enterRoles, controls: none }, end: { enter: enterEnd, controls: none } },
});
