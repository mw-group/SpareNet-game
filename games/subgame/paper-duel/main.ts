// Paper Duel: a card game in turns. Folded animals stay on the desk and fight things paper fears.
//
// rules.ts    cards, enemies, battles and runs, without any drawing
// words.ts    every word in English, Japanese and Chinese
// look.ts     cards and enemies drawn from shapes, replaced one by one by pictures
// kit.ts      colours, animation and buttons
// pieces.ts   the desk, cards, panels and the saved run
// fight.ts    the battle scene
// between.ts  the scenes between battles
// main.ts     the title, the end of a run, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { cardsScene, deskScene, offerScene } from './between';
import { fightScene } from './fight';
import { BLUE, clamp, CREAM, easeBack, easeOut, GOLD, GREEN, Group, H, INK, L, RED, Stage, W } from './kit';
import { IMAGES, look } from './look';
import { battlesDone, DARK_WOOD, deskTop, follow, PLUM, progress, showHelp, startMusic } from './pieces';
import { LEVELS, newRun, type Run } from './rules';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  deskTop(s);
  const saved = progress(ctx);
  const run = ctx.save.get<Run | null>('run', null);

  // A sheet of paper with the animals standing on it.
  s.box(10, 200, 620, 560, '#00000022', L.desk, 6, -2);
  s.box(0, 210, 620, 560, CREAM, L.desk, 6, -2);
  s.box(0, 210, 616, 2, '#e2d8c2', L.desk, 0, -2);
  s.box(0, 210, 2, 556, '#e2d8c2', L.desk, 0, -2);
  const cast: [string, number, number, number][] = [['dragon', 0, 150, 2.2], ['crane', -195, 150, 1.6], ['fox', 200, 120, 1.6], ['frog', -115, 5, 1.3], ['butterfly', 205, 255, 1], ['rabbit', 95, 0, 1.25]];
  cast.forEach(([name, x, y, scale], i) => {
    const g = new Group(ctx, look(name), x, y, L.beast);
    g.scale = scale;
    s.each(() => { g.angle = 3 * Math.sin(ctx.time.now * 1.7 + i); g.at(x, y + 6 * Math.sin(ctx.time.now * 2 + i * 1.3)); });
  });
  const size = s.lang === 'en' ? 96 : s.lang === 'ja' ? 86 : 122;
  const back = s.text(4, 402, s.say('title'), size, '#e7b7a8', L.panel);
  const name = s.text(0, 408, s.say('title'), size, RED, L.panel);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 322, s.say('subtitle'), 25, '#7a6a58', L.panel);

  let level = clamp(run?.level ?? saved.open, 1, saved.open);
  const start = (): void => {
    ctx.platform.event('level_start', { level: level });
    follow(ctx, newRun(level, () => ctx.random.next()));
  };
  const begin = (): void => {
    if (saved.seen) start();
    else showHelp(s, () => { saved.seen = true; ctx.save.set('progress', saved); start(); });
  };
  let y = -160;
  if (run) { s.button(0, y, 440, 100, s.say('resume'), RED, L.panel, 'resume', () => follow(ctx, run)); y -= 118; }
  s.button(0, y, 440, 100, s.say('start'), run ? BLUE : RED, L.panel, 'start', begin);
  y -= 118;

  // Levels open one after the other.
  const ring = s.box(0, y, 88, 88, RED, L.hud, 19);
  const note = s.text(0, y - 68, '', 24, DARK_WOOD, L.panel);
  const mark = (): void => {
    ring.x = -176 + (level - 1) * 88;
    note.setText(s.say('level', level) + (saved.open < LEVELS ? '   ·   ' + s.say('locked', saved.open) : ''));
  };
  for (let i = 0; i < LEVELS; i++) {
    const x = -176 + i * 88;
    const open = i < saved.open;
    const face = s.box(x, y, 74, 74, open ? CREAM : '#9c7048', L.hud + 1, 14);
    s.text(x, y, String(i + 1), 36, open ? INK : '#7d5836', L.hud + 2);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) { level = i + 1; mark(); }
    });
  }
  mark();
  y -= 136;
  s.button(-114, y, 212, 76, s.say('help'), PLUM, L.panel, 'help', () => showHelp(s, () => undefined));
  s.button(114, y, 212, 76, s.say('ranking'), PLUM, L.panel, 'ranking', () => ctx.platform.rank.show());
  s.text(0, 590, s.say('best', saved.best), 30, DARK_WOOD, L.panel);
}

/** The end of a run, won or lost. */
function overScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  const { run, won } = data as { run: Run; won: boolean };
  deskTop(s);
  const saved = progress(ctx);
  const opened = won && run.level === saved.open && run.level < LEVELS;
  if (opened) saved.open = run.level + 1;
  if (won) run.score += run.heart * 10;
  const record = run.score > saved.best;
  if (record) saved.best = run.score;
  ctx.save.set('run', null);
  ctx.save.set('progress', saved);
  ctx.platform.rank.submit(run.score);
  ctx.platform.event('level_end', { level: run.level, won: won, score: run.score, battles: battlesDone(run.at) });
  ctx.platform.event('game_over', { level: run.level, score: run.score });
  ctx.audio.play(won ? 'clear' : 'lose');

  s.box(8, 192, 620, 760, '#00000022', L.desk, 8, 1.5);
  s.box(0, 200, 620, 760, CREAM, L.desk, 8, 1.5);
  s.text(0, 500, s.say(won ? 'clear' : 'lost'), s.lang === 'en' ? 46 : 50, won ? RED : PLUM, L.hud);
  const names = won ? ['dragon', 'crane', 'fox'] : ['soggy'];
  names.forEach((name, i) => {
    const x = (i - (names.length - 1) / 2) * 190;
    const g = new Group(ctx, look(name), x, 340, L.beast);
    g.scale = 1.6;
    s.each(() => { g.at(x, 330 + (won ? 20 * Math.abs(Math.sin(ctx.time.now * 3 + i)) : 0)); });
  });
  if (won) for (let i = 0; i < 6; i++) ctx.time.after(0.2 + i * 0.35, () => s.spark(ctx.random.range(-240, 240), ctx.random.range(380, 560), [GOLD, RED, BLUE][i % 3], 16, 520, 500));
  s.text(0, 200, s.say('level', run.level) + (won ? '' : '   ·   ' + s.say('reached', battlesDone(run.at) + 1)), 28, '#7a6a58', L.hud);
  const line = s.text(0, 120, s.say('score', 0), 60, INK, L.hud);
  void s.run(0.9, (k) => line.setText(s.say('score', Math.round(run.score * easeOut(k)))), 0.2);
  s.text(0, 55, record ? s.say('record') : s.say('best', saved.best), 30, record ? RED : '#7a6a58', L.hud);
  if (opened) s.text(0, 0, s.say('opened', saved.open), 32, GREEN, L.hud);
  // The deck that was played, small.
  run.deck.slice(0, 20).forEach((c, i) => {
    const row = Math.floor(i / 10), count = Math.min(10, run.deck.length - row * 10);
    const g = new Group(ctx, look(c.id), ((i % 10) - (count - 1) / 2) * 56, -66 - row * 54, L.beast);
    g.scale = 0.48;
    g.refresh();
  });
  s.button(0, -290, 420, 100, s.say('again'), RED, L.hud, 'again', () => {
    void ctx.platform.ads.break().then(() => {
      const level = opened ? saved.open : run.level;
      ctx.platform.event('level_start', { level: level });
      follow(ctx, newRun(level, () => ctx.random.next()));
    });
  });
  s.button(-109, -416, 202, 80, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
  s.button(109, -416, 202, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'pick', 'nope', 'draw', 'play', 'fold', 'crease', 'tear', 'hit', 'block', 'guard', 'mend', 'stick', 'turn', 'smash', 'hurt', 'cut', 'blow', 'grow', 'soak', 'win', 'lose', 'clear']) sounds[name] = name + '.wav';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { desk: 'desk.wav' } },
  actions: {
    card1: key('1', 'Digit1'), card2: key('2', 'Digit2'), card3: key('3', 'Digit3'), card4: key('4', 'Digit4'),
    card5: key('5', 'Digit5'), card6: key('6', 'Digit6'), card7: key('7', 'Digit7'), card8: key('8', 'Digit8'),
    place1: key('Q', 'KeyQ'), place2: key('W', 'KeyW'), place3: key('E', 'KeyE'),
    use: key('OK', 'Enter'), end: key('End', 'Space'),
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    fight: { enter: fightScene, controls: 'none' },
    offer: { enter: offerScene, controls: 'none' },
    desk: { enter: deskScene, controls: 'none' },
    cards: { enter: cardsScene, controls: 'none' },
    over: { enter: overScene, controls: 'none' },
  },
});
