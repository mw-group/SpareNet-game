// Until It Looks Up: twelve rolls nobody washed. A photograph comes up in the tray, the clue gets clear, and so does the man who keeps his head down.
//
// rules.ts  seventy-two photographs, the clocks of a sheet, tools, the questions     check-rolls.mjs  proof by simulated people
// wash.ts  one roll: strip, tray, rope     pages.ts  title, table, telephone, shelf, album, wall, guests, the last sheet
// words.ts  all words    chalk.ts  the chalk    art.ts  every picture, drawn by program until a file replaces it    kit.ts  writing, menus, saved progress    sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterAlbum, enterCall, enterDone, enterGuests, enterLast, enterLetter, enterRolls, enterRoom, enterShop, enterTitle, enterWall } from './pages';
import { MUSIC, SOUNDS } from './sounds';
import { enterRoll } from './wash';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Move the hand', keys: 'both' }, lift: b('Lift the sheet, choose', ['Space']), lens: b('Lens', ['KeyL']), back: b('Back', ['Backspace']), card: b('Put the card down', ['KeyC']), ok: b('Choose', ['Enter']), hand: b('Cover with the hand', ['KeyH']), hold: b('Cover with the hand', ['KeyJ']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, room: { enter: enterRoom, controls: none }, call: { enter: enterCall, controls: none }, roll: { enter: enterRoll, controls: none }, done: { enter: enterDone, controls: none }, shop: { enter: enterShop, controls: none }, rolls: { enter: enterRolls, controls: none }, album: { enter: enterAlbum, controls: none }, wall: { enter: enterWall, controls: none }, guests: { enter: enterGuests, controls: none }, letter: { enter: enterLetter, controls: none }, last: { enter: enterLast, controls: none } },
});
