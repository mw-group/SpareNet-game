// Seven Keys Till Dawn: one night as the porter of an empty hotel. A quiet ghost story in first person.
//
// The Hotel Alderhorn closes tomorrow. Every hour one walks the rounds through three storeys, finds what is not as it
// was, does what the house rules say, and brings seven lost things to the bedsides of seven guests who left long ago.
// Fear comes from stillness and small noises only: no blood, no flicker, no sudden faces.
//
// content/   what is kept on the platform and not in the game's files: house.ts the map, the furniture, everything a hand
//            can be laid on, the guests; hours.ts the eight hours with their letters, rules and answers
// plan.ts    the plan of the house, laid out when it has come: walls and what one can bump into
// spots.ts   what a thing is that a hand can be laid on
// rules.ts   walking, hands, what every hour brings, unrest, the ends; check-night.mjs plays it
// words.ts   buttons and hints in English, Japanese and Chinese; story.ts takes in what comes
//            from the platform
// look.ts    every picture with its size, the style of buttons and panels
// kit.ts     words, buttons and panels on the flat screen; menu.ts the settings
// place.ts   floors, walls and lamp light, built out of the plan
// scene.ts   what is seen of the rules
// house.ts   the parts of the model files, written by make-house.mjs, which puts the models of Codex into the house
// ears.ts    which sound belongs to what happens; sounds.ts is the list, written by the sound tool
// hands.ts   from keys, mouse and thumbs to a wish
// hud.ts     the hour, what there is to do, messages
// book.ts    the house book, letters, questions
// play.ts    the game scene
// main.ts    the title, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';
import { L, Panel, Screen } from './kit';
import { CREAM, GOLD, H, IMAGES, PALE, W } from './look';
import { settings } from './menu';
import { LATER, MODELS, playScene, type PlayData } from './play';
import type { State } from './rules';
import { MUSIC, SOUNDS } from './sounds';

const SNOW: ParticleDef[] = [{ look: 'soft', count: 1, life: [9, 13], speed: [26, 60], angle: 262, spread: 16, area: 1500, size: [5, 9], color: ['#ffffff', '#d5e0f2'], alpha: [0, 0.75, 0.75, 0] }];

function titleScene(ctx: Ctx): void {
  const s = new Screen(ctx), x = -340;
  ctx.audio.music('title', { volume: 0.45, fade: 1.5 });
  s.pic('bg-title', 0, 0, 0);
  s.menus = true;
  void ctx.load(LATER);
  s.fx.emitter(SNOW, { x: 0, y: H / 2 + 20, rate: 9 });
  const kept = ctx.save.get<State | null>('night', null);
  // A night can only go on in an hour that the platform has opened.
  const saved = kept && kept.hour <= ctx.content.reached('hours') ? kept : null;
  s.sign(x, 226, s.say('title'), s.lang === 'en' ? 50 : s.lang === 'ja' ? 50 : 66, CREAM, L.hud, { width: 600 });
  s.sign(x, 146, s.say('subtitle'), 26, GOLD, L.hud);
  let open: Panel | null = null;
  const free = (fn: () => void) => (): void => { if (!open) fn(); };
  let y = saved ? 62 : 36;
  const add = (label: string, kind: 'green' | 'rose' | 'cream', tag: string, fn: () => void): void => { s.button(x, y, 370, 86, label, kind, tag, L.hud, free(fn)); y -= 102; };
  if (saved) add(s.say('resume'), 'rose', 'resume', () => ctx.goto('play', { saved: saved } satisfies PlayData));
  const begin = (): void => ctx.goto('play', {} satisfies PlayData);
  add(s.say('start'), saved ? 'green' : 'rose', 'start', () => { if (saved) open = afresh(s, begin, () => { open = null; }); else begin(); });
  add(s.say('settings'), 'green', 'settings', () => { open = settings(s, () => { open = null; }); });
  s.text(x, -H / 2 + 46, s.say('ears'), 18, PALE, L.hud, { width: 560 });
}

/** Only somebody with a night of their own is asked: it would be replaced. The way back comes first, so a key pressed in haste does no harm. */
function afresh(s: Screen, begin: () => void, done: () => void): Panel {
  const p = new Panel(s, 720, 340, s.say('start'));
  p.text(0, 24, s.say('replaced'), 27, CREAM, 600);
  p.button(-160, -92, 290, 82, s.say('back'), 'cream', 'back', () => { p.close(); done(); });
  p.button(160, -92, 290, 82, s.say('begin'), 'rose', 'afresh', begin);
  return p;
}

export default defineGame({
  musicFade: true,
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: IMAGES, models: MODELS, later: LATER, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    use: { kind: 'button', label: 'Use', keys: ['KeyE', 'KeyF', 'Mouse0', 'Space'] },
    run: { kind: 'button', label: 'Hurry', keys: ['ShiftLeft', 'ShiftRight'] },
    // For buttons and panels only.
    out: { kind: 'button', label: 'Back', keys: ['Escape'] },
    book: { kind: 'button', label: 'Book', keys: ['KeyB', 'Tab'] },
    menu: { kind: 'button', label: 'Menu', keys: ['KeyP'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter', 'Space'] },
  },
  start: 'title',
  scenes: { title: { controls: 'none', enter: titleScene }, play: { controls: ['move', 'use', 'run'], ...playScene() } },
});
