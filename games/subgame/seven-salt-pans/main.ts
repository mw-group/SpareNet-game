// Seven Salt Pans: brine runs through seven pans and six gates, gets stronger in the sun, and gives white salt if one waits for the right number.
// Files: rules.ts (one day of sun, rain and gates; proved by check-pans.mjs), store.ts (days, seasons, being away, what is kept), play.ts (the pans), pages.ts (title, merchant, season, year, shop, end), words.ts (all texts), art.ts and wash.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { titleScene } from './pages';
import { pansScene } from './play';
import { SOUNDS } from './sounds';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { title: 'sfx/title.mp3', year: 'sfx/year.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose, change', keys: 'both' }, use: key('Press, go on', 'Space'), rake: key('Rake', 'KeyR'), back: key('Pause', 'Escape'), roof: key('Roof', 'KeyC'), next: key('Go on', 'KeyN'), dump: key('Let it go', 'KeyB'), shop: key('Buy', 'KeyQ'), try: key('Press', 'Enter'), wheel: key('Go on', 'WheelDown'),
    p1: key('Gate 1', 'Digit1'), p2: key('Gate 2', 'Digit2'), p3: key('Gate 3', 'Digit3'), p4: key('Gate 4', 'Digit4'), p5: key('Gate 5', 'Digit5'), p6: key('Gate 6', 'Digit6'), p7: key('Salt', 'Digit7'),
  },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, pans: { enter: pansScene, controls: 'none' } },
});
