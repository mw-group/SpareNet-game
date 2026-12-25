// Line Over the Mast: a ship lies on the rocks in a storm. You have a gun that throws a rope, a winch, and no enemy but wind, waves and the tide.
//
// rules.ts   wind, flight of the rope, hauling, eighteen wrecks, store, forty nights      check-mast.mjs  proof of it
// words.ts   what is said, three languages     folk.ts  the 183 people who come ashore, the old man's log     sounds.ts  names of the sounds
// oil.ts     thick paint and palette knife     art.ts   every picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress
// watch.ts   one tide: the shot, seen over the gun, and the hauling, seen from the side     pages.ts  title, station, wrecks, store, log, nights, scenes
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterBook, enterChart, enterFire, enterFlags, enterMend, enterNights, enterStation, enterStore, enterTale, enterTitle } from './pages';
import { MUSIC, SOUNDS } from './sounds';
import { enterWatch } from './watch';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Aim; choose', keys: 'both' }, a1: b('Fire, haul, choose', ['Space']), rope: b('New rope', ['KeyR']), back: b('Back', ['Backspace']), glass: b('Glass', ['ShiftLeft', 'ShiftRight', 'KeyF']), more: b('Stronger charge', ['KeyE']), less: b('Weaker charge', ['KeyQ']), pull: b('Fire, haul', []), c1: b('Small charge, first person', ['Digit1']), c2: b('Medium charge, second person', ['Digit2']), c3: b('Large charge, third person', ['Digit3']), ok: b('Choose', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, station: { enter: enterStation, controls: none }, watch: { enter: enterWatch, controls: none }, fire: { enter: enterFire, controls: none }, chart: { enter: enterChart, controls: none }, store: { enter: enterStore, controls: none }, flags: { enter: enterFlags, controls: none }, book: { enter: enterBook, controls: none }, mend: { enter: enterMend, controls: none }, nights: { enter: enterNights, controls: none }, tale: { enter: enterTale, controls: none } },
});
