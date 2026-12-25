// Hot Water Runs Down: a few buckets of hot water serve a whole street, because what is left of the heat goes on to the next door.
// Files: rules.ts (mixing, cooling, thirty days, the look ahead; proved by check-days.mjs), store.ts (what is kept), play.ts (one day in the town), pages.ts (title, calendar, end), words.ts (all texts), art.ts and block.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { daysScene, endScene, titleScene } from './pages';
import { townScene } from './play';
import { SOUNDS } from './sounds';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { title: 'sfx/title.mp3', town: 'sfx/town.mp3', end: 'sfx/end.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose', keys: 'both' }, use: key('Choose, pour', 'Space'), undo: key('Step back', 'KeyZ'), back: key('Pause', 'Escape'), board: key('Slate', 'KeyQ'), night: key('Night', 'KeyN'), try: key('Press', 'Enter'),
    b1: key('Bucket 1', 'Digit1'), b2: key('Bucket 2', 'Digit2'), b3: key('Bucket 3', 'Digit3'), b4: key('Bucket 4', 'Digit4'), b5: key('Bucket 5', 'Digit5'), b6: key('Bucket 6', 'Digit6'),
  },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, town: { enter: townScene, controls: 'none' }, days: { enter: daysScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
