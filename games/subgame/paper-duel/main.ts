// Paper Duel: a card game in turns. Folded animals stay on the desk and fight things paper fears.
//
// rules.ts    battles and runs, without any drawing
// content/    cards, enemies and levels, kept by the platform
// words.ts    every word in English, Japanese and Chinese
// look.ts     every picture with its size on screen
// effects.ts  particles for every event
// kit.ts      colours, animation and buttons
// pieces.ts   the desk, cards, panels and the saved run
// fight.ts    the battle scene
// between.ts  the scenes between battles
// duel.ts     the rules for two people, without any drawing
// lobby.ts    the way to a friend: one device, a new room, a room code
// versus.ts   the match of two people
// main.ts     the title, the end of a run, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { cardsScene, deskScene, offerScene } from './between';
import { fightScene } from './fight';
import * as FX from './effects';
import { BLUE, BROWN, clamp, CREAM, easeBack, easeOut, GOLD, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { lobbyScene } from './lobby';
import { IMAGES, look } from './look';
import { alive, battlesDone, bestOf, deskTop, follow, levelCount, opened, openLevel, progress, showHelp, startMusic } from './pieces';
import { newRun, type Run } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';
import { versusScene } from './versus';

/** A new run from the first battle on. */
async function start(ctx: Ctx, level: number): Promise<void> {
  await openLevel(ctx, level);
  ctx.platform.event('level_start', { level: level });
  void follow(ctx, newRun(level, () => ctx.random.next()));
}

function titleScene(ctx: Ctx, from?: unknown): void {
  // Someone who follows an invitation, or opened the page again in the middle of a match, goes straight to the room.
  const n = net(ctx), room = n.invited ?? ctx.save.get<string>('room', '');
  if (from === undefined && room && !n.room) { ctx.goto('lobby', room); return; }
  const s = new Stage(ctx);
  s.menu = true;
  startMusic(ctx);
  deskTop(s);
  const saved = progress(ctx);
  const levels = levelCount(ctx), last = opened(ctx), best = bestOf(ctx);
  const kept = ctx.save.get<Run | null>('run', null), run = kept && kept.level <= last ? kept : null;
  // On the way already while the title is looked at.
  if (run) void openLevel(ctx, run.level);

  // A sheet of paper with the animals standing on it.
  s.pic('title-sheet', 0, 200, L.desk, 1.08);
  const cast: [string, number, number, number][] = [['dragon', 0, 150, 2.2], ['crane', -195, 150, 1.6], ['fox', 200, 120, 1.6], ['frog', -115, 5, 1.3], ['butterfly', 205, 255, 1], ['rabbit', 95, 0, 1.25]];
  cast.forEach(([name, x, y, scale], i) => alive(s, name, x, y, scale, L.beast, i));
  const size = s.lang === 'en' ? 96 : s.lang === 'ja' ? 86 : 122;
  const name = s.sign(0, 560, s.say('title'), size, CREAM, L.panel);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 400, s.say('subtitle'), 28, BROWN, L.panel);

  let level = clamp(run?.level ?? last, 1, last);
  const begin = (): void => {
    if (saved.seen) void start(ctx, level);
    else showHelp(s, () => { saved.seen = true; ctx.save.set('progress', saved); void start(ctx, level); });
  };
  let y = run ? -172 : -190;
  if (run) { s.button(0, y, 440, 100, s.say('resume'), RED, L.panel, 'resume', () => void follow(ctx, run)); y -= 104; }
  s.button(0, y, 440, 100, s.say('start'), run ? BLUE : RED, L.panel, 'start', begin);
  y -= run ? 104 : 116;
  s.button(0, y, 440, 90, s.say('friend1'), GREEN, L.panel, 'friend', () => ctx.goto('lobby'));
  y -= run ? 116 : 134;

  // Levels open one after the other.
  const ring = s.box(0, y, 84, 84, GOLD, L.hud, 20);
  const note = s.text(0, y - 60, '', 24, CREAM, L.panel);
  const mark = (): void => {
    ring.x = -176 + (level - 1) * 88;
    note.setText(s.say('level', level) + (last < levels ? '   ·   ' + s.say('locked', last) : ''));
  };
  for (let i = 0; i < levels; i++) {
    const x = -176 + i * 88;
    const open = i < last;
    const face = s.pic('coin', x, y, L.hud + 1, 1.42);
    if (!open) face.alpha = 0.35;
    s.sign(x, y, String(i + 1), 34, INK, L.hud + 2).alpha = open ? 1 : 0.5;
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    s.spot(face, () => {
      hear(ctx, open ? 'tap' : 'nope', { volume: 0.85 });
      if (open) { level = i + 1; mark(); }
    });
  }
  mark();
  y -= run ? 116 : 130;
  s.button(-114, y, 212, 76, s.say('help'), PLUM, L.panel, 'help', () => showHelp(s, () => undefined));
  s.button(114, y, 212, 76, s.say('ranking'), PLUM, L.panel, 'ranking', () => ctx.platform.rank.show());
  if (best) s.text(0, 650, s.say('best', best), 28, GOLD, L.panel);
}

/** The end of a run, won or lost. */
async function overScene(ctx: Ctx, data?: unknown): Promise<void> {
  const s = new Stage(ctx);
  s.menu = true;
  const { run, won } = data as { run: Run; won: boolean };
  deskTop(s);
  if (won) run.score += run.heart * 10;
  const before = opened(ctx), old = bestOf(ctx);
  const verdict = await ctx.content.result('levels', run.level - 1, { won: won, score: run.score, rank: run.score });
  ctx.save.set('run', null);
  const next = opened(ctx) > before, record = verdict.ok && run.score > old;
  ctx.platform.event('level_end', { level: run.level, won: won, score: run.score, battles: battlesDone(run.at) });
  ctx.platform.event('game_over', { level: run.level, score: run.score });
  hear(ctx, won ? 'clear' : 'lose', { volume: 0.85 });

  s.skin('panel', 0, 190, 650, 760, L.desk);
  s.skin('banner', 0, 556, 600, 112, L.desk);
  s.sign(0, 562, s.say(won ? 'clear' : 'lost'), s.lang === 'en' ? 42 : 48, CREAM, L.hud);
  const names = won ? ['dragon', 'crane', 'fox'] : ['soggy'];
  names.forEach((name, i) => {
    const x = (i - (names.length - 1) / 2) * 190;
    const a = alive(s, name, x, 372, 1.7, L.beast, i);
    if (won) for (let n = 0; n < 3; n++) ctx.time.after(0.5 + i * 0.25 + n * 2.4, a.hop);
  });
  if (won) for (let i = 0; i < 6; i++) ctx.time.after(0.2 + i * 0.6, () => s.fx.burst(FX.confetti, ctx.random.range(-260, 260), 640));
  s.text(0, 200, s.say('level', run.level) + (won ? '' : '   ·   ' + s.say('reached', battlesDone(run.at) + 1)), 28, BROWN, L.hud);
  const line = s.sign(0, 130, s.say('score', 0), 60, INK, L.hud);
  void s.run(0.9, (k) => line.setText(s.say('score', Math.round(run.score * easeOut(k)))), 0.2);
  s.text(0, 55, record ? s.say('record') : s.say('best', old), 30, record ? RED : BROWN, L.hud);
  if (next) s.text(0, 0, s.say('opened', opened(ctx)), 32, GREEN, L.hud);
  // The deck that was played, small.
  run.deck.slice(0, 20).forEach((c, i) => {
    const row = Math.floor(i / 10), count = Math.min(10, run.deck.length - row * 10);
    const g = new Group(ctx, look(c.id), ((i % 10) - (count - 1) / 2) * 56, -66 - row * 54, L.beast);
    g.scale = 0.48;
    g.refresh();
  });
  s.button(0, -290, 420, 100, s.say('again'), RED, L.hud, 'again', () => {
    void ctx.platform.ads.break().then(() => start(ctx, next ? opened(ctx) : run.level));
  });
  s.button(-109, -416, 202, 80, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title', 'home'));
  s.button(109, -416, 202, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad; the stick is also the arrow keys.
    walk: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    use: key('OK', 'Enter'), end: key('End', 'Space'), back: key('Back', 'Backspace'), menu: key('Menu', 'Escape', 'KeyP'),
    card1: key('1', 'Digit1'), card2: key('2', 'Digit2'), card3: key('3', 'Digit3'), card4: key('4', 'Digit4'),
    card5: key('5', 'Digit5'), card6: key('6', 'Digit6'), card7: key('7', 'Digit7'), card8: key('8', 'Digit8'),
    place1: key('Q', 'KeyQ'), place2: key('W', 'KeyW'), place3: key('E', 'KeyE'),
  },
  start: 'title',
  // Everything can be done with the pointer; keys and gamepad are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    fight: { enter: fightScene, controls: 'none' },
    offer: { enter: offerScene, controls: 'none' },
    desk: { enter: deskScene, controls: 'none' },
    cards: { enter: cardsScene, controls: 'none' },
    lobby: lobbyScene(),
    versus: versusScene(),
    over: { enter: overScene, controls: 'none' },
  },
});
