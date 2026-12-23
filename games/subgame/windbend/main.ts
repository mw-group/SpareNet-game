// Windbend: motorbikes on six roads, for one to four people.
//
// track.ts    a road as a line of marks; tracks.ts the six roads; rules.ts how a bike goes, in steps of 1/60 second
// rival.ts    the riders of the computer; check-races.mjs lets them race on every road without any picture
// hands.ts    what a person steers; link.ts the riders of friends on other machines
// play.ts     one race from the lights to the sheet with the results; view.ts its picture; hud.ts what stands over it;
//             ears.ts engine, wind and tyres
// menu.ts     title, choice of road and rider, how to ride; lobby.ts the room of an online race
// cast.ts     the riders; look.ts light, colours, plates; words.ts every word in three languages; ui.ts small helpers
// blender/    makes land, scenery, bikes and riders; make-world.mjs and make-maps.py write what is worked out from the roads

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
    fonts: { sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' }, title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/sign-zh.ttf' } },
  },
  // One person may use both sides of the keyboard; with two, the left one has A and D, the right one the arrows.
  actions: {
    rideA: { kind: 'stick', label: 'Ride', keys: 'wasd' },
    slideA: { kind: 'button', label: 'Slide', keys: ['Space', 'ShiftLeft'] },
    brakeA: { kind: 'button', label: 'Brake', keys: ['KeyQ'] },
    gasA: { kind: 'button', label: 'Throttle', keys: ['KeyE'] },
    rideB: { kind: 'stick', label: 'Ride (right)', keys: 'arrows', player: 2 },
    slideB: { kind: 'button', label: 'Slide (right)', keys: ['Enter', 'ShiftRight', 'Slash'], player: 2 },
    brakeB: { kind: 'button', label: 'Brake (right)', keys: ['Period'], player: 2 },
    gasB: { kind: 'button', label: 'Throttle (right)', keys: ['Comma'], player: 2 },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  scenes: { title, setup, help, lobby, race },
  start: 'title',
});
