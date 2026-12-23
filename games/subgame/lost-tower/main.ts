// The Lost-Property Tower: climb floor by floor, count every fight beforehand, beat the Demon King, bring the princess home.
//
// rules.ts   what a step does: fights, doors, things to pick up, trade. Nothing is random
// beasts.ts  the monsters' numbers
// floors.ts  the plans of all floors
// solve.ts   looks for ways through; check-tower.mjs proves the tower with it, the game warns with it
// story.ts   what people say and do
// letters.ts the princess's and the king's letters, the lords' words, the two endings
// words.ts   buttons, hints, names, in English, Japanese and Chinese
// look.ts    every picture with its size, colours, where the board lies
// kit.ts     animation, words, buttons, panels, the frame for a gamepad
// board.ts   one floor on the screen
// play.ts    the climb: hands, fights, the numbers above, taking back
// panels.ts  talk, trade, monster book, flying, bookmarks, menu, help
// effects.ts particles
// sounds.ts  the sounds, written by art-tool/sound/install.mjs
// main.ts    the title, the end, and the game itself

import { type Actor, defineGame, type ActionDef, type Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { easeBack, Panel, Stage } from './kit';
import { ENDINGS } from './letters';
import { BROWN, CREAM, GOLD, END, H, IMAGES, INK, L, LATER, W } from './look';
import { clock, helpPanel } from './panels';
import { kept, playScene } from './play';
import { begin, type Level, type State } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), old = kept(ctx, 0);
  if (MUSIC.title) ctx.audio.music('title', { volume: 0.4 });
  s.pic('bg-title', 0, 0, L.back);
  s.fx.emitter(FX.motes, { x: 0, y: 100, rate: 3, layer: L.effect });
  const name = s.sign(0, 508, s.say('title'), s.lang === 'en' ? 56 : s.lang === 'ja' ? 88 : 104, GOLD, L.hud);
  // The sky behind the small words is bright, so they stand on a dark ribbon.
  const low = s.lang === 'zh' ? 392 : 366, words = s.text(0, low, s.say('subtitle'), 28, CREAM, L.hud);
  s.box(0, low, words.width + 60, words.height + 26, '#2a1c3d', L.hud - 2, 26).alpha = 0.62;
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  // The letter from the window above.
  const bird = s.pic('note', 0, 0, L.hud - 1, 0.7);
  s.each(() => { const t = ctx.time.now * 0.24; bird.x = 190 * Math.sin(t); bird.y = 210 + 46 * Math.sin(t * 2.1); bird.angle = 9 * Math.cos(t * 2.1); bird.scaleX = Math.cos(t) > 0 ? -1 : 1; });
  let y = -300;
  if (old) { s.button(0, y, 430, 104, s.say('resume') + '  ·  ' + s.say('floor', old.s.floor + 1), 'red', L.hud, 'resume', () => ctx.goto('play')); y -= 118; }
  s.button(0, y, 430, 98, s.say('start'), old ? 'blue' : 'red', L.hud, 'start', () => levels(s, !!old));
  s.button(0, y - 112, 430, 84, s.say('help'), 'gold', L.hud, 'help', () => helpPanel(s, () => undefined));
}

function levels(s: Stage, old: boolean): void {
  const box = new Panel(s, 760, s.say('level'), 660);
  ([0, 1, 2] as Level[]).forEach((l) => {
    const y = 236 - l * 158;
    box.button(0, y, 420, 92, s.say('level' + l), l === 1 ? 'red' : l ? 'blue' : 'gold', 'level-' + l, () => { box.close(); s.ctx.goto('play', begin(l)); });
    box.text(0, y - 66, s.say('about' + l), 24);
  });
  if (old) box.text(0, -248, s.say('over'), 23);
  box.button(0, -308, 240, 78, s.say('back'), 'blue', 'back', () => box.close());
}

/** The end, page by page, then the numbers of the climb. */
async function overScene(ctx: Ctx, data?: unknown): Promise<void> {
  const s = new Stage(ctx), h = data as State | undefined;
  if (!h) { ctx.goto('title'); return; }
  const which = h.told.name ? 2 : 1, pages = ENDINGS[which];
  ctx.save.set('end' + which, true);
  if (MUSIC.home) ctx.audio.music('home', { volume: 0.42 });
  s.box(0, 0, W + 40, H + 40, '#241c2b', L.back);
  await ctx.load(['end' + which, ...END]);
  const pic = s.pic('end' + which, 0, 262, L.back + 2);
  s.fx.emitter(FX.motes, { x: 0, y: 260, rate: 2.4, layer: L.effect });
  void s.run(1.2, (k) => { pic.alpha = k; });
  const page = (n: number): void => {
    const last = n === pages.length - 1, all: Actor[] = [s.skin('panel', 0, -290, 690, 350, L.hud)];
    const text = s.text(-295, -262, s.pick(pages[n]), s.lang === 'en' ? 25 : 27, INK, L.hud + 1, { width: 590, align: 'left' });
    all.push(text, ...s.button(0, -526, 260, 88, s.say(last ? 'fin' : 'next'), 'red', L.hud + 2, 'ok', () => { hear(ctx, 'page', { volume: 0.6 }); for (const a of all) a.kill(); if (last) numbers(s, h, which); else page(n + 1); }));
    text.alpha = 0; void s.run(0.4, (k) => { text.alpha = k; });
  };
  page(0);
}

function numbers(s: Stage, h: State, which: 1 | 2): void {
  const box = new Panel(s, 820, s.say(which === 2 ? 'fetched' : 'brought'), 640);
  box.pic(which === 2 ? 'king' : 'hero', -108, 236, 1.7); box.pic('doll', 0, 220, which === 2 ? 1.5 : 1.2); box.pic('princess', 108, 236, 1.7);
  const lines: [string, string][] = [['level', s.say('level' + h.level)], ['time', clock(h.time)], ['beaten', String(h.beaten)], ['hp', String(h.hp)]];
  lines.forEach(([k, v], i) => { box.text(-230, 96 - i * 52, s.say(k === 'level' ? 'strength' : k), 27, { align: 'left' }); box.sign(230, 96 - i * 52, v, 28, BROWN, 'right'); });
  if (which === 1) {
    // The climb goes on where it stood, so the other ending is only a walk away.
    box.text(0, -186, h.buttons >= 5 ? s.say('almost') : s.say('lacking', 5 - h.buttons), 25, { width: 530 });
    box.button(-150, -318, 284, 88, s.say('toTitle'), 'blue', 'title', () => s.ctx.goto('title'));
    box.button(150, -318, 284, 88, s.say('intower'), 'red', 'tower', () => s.ctx.goto('play'));
  } else box.button(0, -318, 300, 90, s.say('toTitle'), 'red', 'title', () => s.ctx.goto('title'));
  s.fx.burst('win', 0, 200, { layer: L.panel + 30 });
}

const key = (label: string, ...keys: string[]): ActionDef => ({ kind: 'button', label: label, keys: keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { later: LATER, images: IMAGES, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: {
    // On a gamepad: A use, X take back, B close, Y monster book, RB fly, LB bookmarks; Start opens the menu.
    walk: { kind: 'stick', label: 'Walk', keys: 'both' },
    use: key('OK', 'Enter', 'Space'), undo: key('Take back', 'KeyZ', 'KeyU'), back: key('Close', 'Backspace', 'Escape'), book: key('Book', 'KeyB'),
    fly: key('Fly', 'KeyF'), save: key('Bookmarks', 'KeyK'), menu: key('Menu', 'KeyP'),
  },
  start: 'title',
  // Everything can be done with one finger on the board, so no pads are drawn.
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, over: { enter: overScene, controls: 'none' } },
});
