// Blotter Rally: karts as big as a thumbnail on six writing desks, for one to four people.
//
// track.ts    a road as a line of marks; tracks.ts the six tracks; rules.ts how a kart goes and what the things do, in steps of 1/60 second
// rival.ts    the drivers of the computer; check-races.mjs and check-people.mjs race without any picture
// hands.ts    what a person steers; link.ts the karts of friends on other machines
// play.ts     one race from the lights to the sheet with the results; view.ts its picture; hud.ts what stands over it;
//             ears.ts motors and sliding rubber
// menu.ts     title, choice of track and driver, how to drive; lobby.ts the room of an online race
// cast.ts     the drivers; look.ts light, colours, plates; words.ts every word in three languages; ui.ts small helpers
// blender/    makes desks, things and karts; make-world.mjs and make-maps.py write what is worked out from the tracks

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './look';
import { lobby } from './lobby';
import { help, setup, title } from './menu';
import { race } from './play';
import { MUSIC, SOUNDS } from './sounds';
import { LAND_FILES, LATER, RIDER_FILES, SET_FILES } from './view';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC, models: { ...RIDER_FILES, ...LAND_FILES }, data: SET_FILES, later: LATER,
    fonts: { sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' }, title: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/title-zh.ttf' } },
  },
  // One person may use both sides of the keyboard; with two, the left one has A and D, the right one the arrows.
  actions: {
    driveA: { kind: 'stick', label: 'Drive', keys: 'wasd' },
    slideA: { kind: 'button', label: 'Slide', keys: ['Space', 'ShiftLeft'] },
    useA: { kind: 'button', label: 'Use', keys: ['KeyE', 'KeyX'] },
    driveB: { kind: 'stick', label: 'Drive (right)', keys: 'arrows', player: 2 },
    slideB: { kind: 'button', label: 'Slide (right)', keys: ['ShiftRight', 'Enter', 'Slash'], player: 2 },
    useB: { kind: 'button', label: 'Use (right)', keys: ['ControlRight', 'Period', 'Numpad0'], player: 2 },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  scenes: { title, setup, help, lobby, race },
  start: 'title',
});
