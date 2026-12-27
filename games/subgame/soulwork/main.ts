// The new game after the manner of the first of the dark ones: one land, narrow, dangerous, all of it hanging together.
//
// types.ts    what the parts agree on; docs/CONTRACT.md says it in words
// content/    the areas, the numbers of fight, foes and gear, all texts; the platform keeps them and hands them out
// map/        makes the areas and is the ground (06); fight/ the rules of blows (01); foes/ what the foes think (02); gear/ what is worn (05)
// walk.ts     how the ground carries a body; world.ts everything that happens; parts.ts puts them together
// scene.ts    what is seen, figure.ts bodies from files (models.ts), puppet.ts and boxfoe.ts bodies of blocks, camera.ts the eye
// play.ts     hands and events; hud.ts the flat screen while playing; menu.ts and ledger.ts the sheets; slips.ts papers, strokes, the steelyard; kit.ts letters; words.ts every word

import { defineGame } from '../../../engine/api/core';
import { Screen } from './kit';
import { holds } from './keep';
import { LANGS } from './langs';
import { title } from './menu';
import { COPIED, IMAGES, LATER, MODELS } from './models';
import { UI_LATER, UI_NOW } from './slips';
import { SHEETS } from './ui-atlas';
import { BUTTONS, ahead, playScene } from './play';
import { Fetching } from './slips';
import { probe } from './probe';
import { LATER_HEARD, PLAIN, SHEETS_HEARD } from './sound/ear';
import { MUSIC, SOUNDS } from './sounds';
import type { Deeds } from './types';

let page: Screen | null = null;

probe?.watch();
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  soundRate: 32000,
  soundPitch: true,
  musicFade: true,
  assets: { effects: ['relief', 'lit'], models: MODELS, images: { ...IMAGES, ...UI_NOW, ...UI_LATER }, sheets: SHEETS, laid: COPIED, later: [...LATER, ...LATER_HEARD, ...PLAIN, ...Object.keys(UI_LATER), 'ui-things'], sounds: SOUNDS, music: MUSIC, fonts: { title: 'title.ttf', ...(LANGS.includes('zh') ? { 'title-zh': 'title-zh.ttf' } : {}), body: 'body.ttf', 'body-ja': 'body-ja.ttf' } },
  // The order gives the buttons of a gamepad: A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    use: { kind: 'button', label: 'Use', keys: ['KeyE', 'Enter', 'NumEnter'] }, // The Enter of the number block; the engine knows it by this name only.
    drink: { kind: 'button', label: 'Drink', keys: ['KeyR'] },
    roll: { kind: 'button', label: 'Roll', keys: ['Space'] },
    lay: { kind: 'button', label: 'Lay', keys: ['KeyG'] },
    light: { kind: 'button', label: 'Strike', keys: ['Mouse0', 'KeyJ'] },
    guard: { kind: 'button', label: 'Guard', keys: ['Mouse2', 'KeyK'] },
    heavy: { kind: 'button', label: 'Heavy', keys: ['KeyF'] },
    lock: { kind: 'button', label: 'Lock', keys: ['Mouse1', 'Tab'] },
    // Ninth, so that its round button stands above the others and not over the edge.
    toss: { kind: 'button', label: 'Throw', keys: ['KeyQ'] },
    menu: { kind: 'button', label: 'Menu', keys: ['Escape', 'KeyP'] },
    mod: { kind: 'button', label: 'Mod', keys: ['ShiftLeft', 'ShiftRight'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      async enter(ctx) {
        probe?.save(ctx); holds(ctx); page = null; ctx.audio.music('title', { volume: 0.5, fade: 2 }); const s = new Screen(ctx); ctx.release(Object.keys(UI_LATER)); await ctx.load(['far-hills', `word-${s.lang}-title`]);
        // Whoever has pressed waits here, where there is something to see, and is told that something is on its way.
        let begun = false; const there = (): boolean => page === s;
        title(s, !!ctx.save.get<Deeds | null>('deeds', null), (fresh) => {
          if (begun) return; begun = true; s.shutAll(); const note = new Fetching(s, 0.4, 250); void ahead(ctx, there, fresh, (k) => note.far(k)).then(() => { if (there()) ctx.goto('play', { fresh }); });
        }); page = s; void ctx.load(SHEETS_HEARD); void ahead(ctx, () => there() && !begun);
      },
      update(_ctx, dt) { page?.update(dt); },
      leave() { if (page) page.over = true; page = null; },
    },
    play: { controls: BUTTONS, ...playScene() },
  },
});
