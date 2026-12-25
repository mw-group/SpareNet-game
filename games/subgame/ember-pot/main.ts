// The Ember Pot: carry a pot of embers over the mountain; the open lid warms you, the closed one saves the fire for others.
// Files: rules.ts (miles, lid, fuel, roads; proved by check-roads.mjs), store.ts (what is kept, how a journey goes on), play.ts (road and village), pages.ts (title, map, roads, trades, way home), words.ts (all texts), art.ts and ink.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { downScene, mapScene, potterScene, titleScene } from './pages';
import { roadScene, villageScene } from './play';
import { SOUNDS } from './sounds';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { title: 'sfx/title.mp3', map: 'sfx/map.mp3', end: 'sfx/end.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Walk, stop', keys: 'both' }, use: key('Look into the pot', 'Space'), feed: key('Feed the fire', 'KeyR'), back: key('Menu', 'Escape'), pick: key('Pick up', 'KeyF'), open: key('Open the lid', 'KeyE', 'WheelUp'), shut: key('Close the lid', 'KeyQ', 'WheelDown'), hurry: key('Hurry', 'ShiftLeft'),
    try: key('Press', 'Enter'), f1: key('Moss', 'Digit1'), f2: key('Twig', 'Digit2'), f3: key('Resin coal', 'Digit3'), f4: key('Wet twig', 'Digit4'),
  },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, potter: { enter: potterScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, road: { enter: roadScene, controls: 'none' }, village: { enter: villageScene, controls: 'none' }, down: { enter: downScene, controls: 'none' } },
});
