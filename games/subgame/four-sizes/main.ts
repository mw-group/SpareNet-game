// Four Sizes of Me: one garden, four sizes of oneself, the same few laws for all of them; twenty-four lost things.
// Files: rules.ts (places, ways, laws; proved by check-garden.mjs), store.ts (what is kept), places.ts (how every place looks), play.ts (a place), trip.ts (walking, climbing, falling, floating between places), pages.ts (title, letter, list, plan, end), words.ts (all texts), art.ts and facet.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { endScene, letterScene, listScene, planScene, titleScene } from './pages';
import { placeScene } from './play';
import { SOUNDS } from './sounds';
import { tripScene } from './trip';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { title: 'sfx/title.mp3', garden: 'sfx/garden.mp3', end: 'sfx/end.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose, move', keys: 'both' }, use: key('Press, jump', 'Space'), list: key('List', 'KeyQ'), back: key('Pause', 'Escape'), plan: key('Garden', 'KeyM'), try: key('Press', 'Enter'), grab: key('Grab', 'KeyE'),
    s1: key('Tall', 'Digit1'), s2: key('Hand', 'Digit2'), s3: key('Knuckle', 'Digit3'), s4: key('Grain', 'Digit4'),
  },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, letter: { enter: letterScene, controls: 'none' }, place: { enter: placeScene, controls: 'none' }, trip: { enter: tripScene, controls: 'none' }, list: { enter: listScene, controls: 'none' }, plan: { enter: planScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
