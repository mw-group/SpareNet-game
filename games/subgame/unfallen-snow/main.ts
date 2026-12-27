// The Unfallen Snow: a role-playing game with one whole story, about keeping one's word.
//
// story.md     the story, the people, the places and the idea of the fights: read it first
// content/     what the platform keeps: the chapters, the foes, the goods, the last trial; store.ts fetches it
// chapters.ts  how places and events are written down, and the chapters handed out so far
// rules.ts     fights without any drawing; foes.ts, goods.ts how their contents are written down
// walk.ts      walking, meeting people, playing events
// talk.ts      the sheet with the words; fight.ts a fight as it is seen; menu.ts the panels
// kit.ts       colours, buttons and their focus, figures; look.ts pictures; effects.ts particles
// words.ts     the words of the interface; state.ts what is saved
// check-fights.mjs, check-story.mjs prove that it can be played to the end without grinding

import { defineGame, type Ctx } from '../../../engine/api/core';
import type { Ahead } from './chapters';
import { CREAM, Heap, INK, L, SOFT, Stage } from './kit';
import { IMAGES, LATER } from './look';
import { MUSIC, SOUNDS } from './sounds';
import { event, has, level, load, newGame, save, type Game } from './state';
import { fetchTo, mayGoOn } from './store';
import { Walk } from './walk';
import { CHAPTER_NAMES } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), old = load(ctx), g = old && mayGoOn(ctx, old) ? old : null;
  // Asked for early, so that it is there when the story begins.
  void fetchTo(ctx, g?.chapter ?? 1);
  event.on = false;
  if (MUSIC.title) ctx.audio.music('title', { volume: 0.55, fade: 1 });
  s.pic('bg-title', 0, 0, L.back, 1.02);
  const size = s.lang === 'en' ? 84 : s.lang === 'ja' ? 86 : 118;
  const name = s.sign(-250, 210, s.say('title'), size, CREAM, L.hud), line = s.box(-250, 130, 520, 3, '#c8352b', L.hud), sub = s.text(-250, 98, s.say('subtitle'), 28, CREAM, L.hud);
  void s.run(0.9, (k) => { name.alpha = sub.alpha = k; line.scaleX = Math.max(0.01, k); });
  const begin = (game: Game): void => ctx.goto('play', game);
  const fresh = (): void => { const c = ctx.content.info<Ahead>('chapters', 0)!, n = newGame(c.start, c.at); save(ctx, n); ctx.platform.event('level_start', { chapter: 1 }); begin(n); };
  let y = -60;
  if (g) {
    s.button({ x: -250, y: y, w: 400, h: 86, label: s.say('resume'), note: `${g.chapter < CHAPTER_NAMES.length ? s.say('chapter', g.chapter) : s.line(CHAPTER_NAMES[g.chapter - 1])}  ·  ${s.say('level', level(g))}`, red: true, layer: L.hud, tag: 'resume', go: () => begin(g) });
    y -= 100;
  }
  s.button({ x: -250, y: y, w: 400, h: 82, label: s.say(g ? 'restart' : 'start'), red: !g, layer: L.hud, tag: 'start', go: () => {
    if (!g || !has(g, 'began')) { fresh(); return; }
    // What would be lost is asked about once.
    const h = new Heap();
    s.deep++;
    h.add(s.box(0, 0, 1700, 1000, '#141d26a8', L.menu));
    h.add(s.panel('ui-paper', 0, 0, 700, 310, L.menu + 1));
    h.add(s.text(0, 96, s.say('sure'), 34, INK, L.menu + 2));
    h.add(s.text(0, 42, s.say('sureText'), 26, SOFT, L.menu + 2));
    const shut = (): void => { h.clear(); s.deep--; };
    h.add(s.button({ x: -130, y: -64, w: 220, h: 76, label: s.say('no'), layer: L.menu + 3, tag: 'no', go: shut }));
    h.add(s.button({ x: 130, y: -64, w: 220, h: 76, label: s.say('yes'), red: true, layer: L.menu + 3, tag: 'yes', go: fresh }));
  } });
  s.lead(g ? 'resume' : 'start');
}

function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = (data as Game | undefined) ?? load(ctx);
  if (!g || !mayGoOn(ctx, g)) { ctx.goto('title'); return; }
  void fetchTo(ctx, g.chapter).then(() => new Walk(s, g).begin());
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' }, later: LATER },
  actions: {
    walk: { kind: 'stick', label: 'Walk', keys: 'both' },
    use: key('OK', 'Enter', 'Space', 'KeyE'), quick: key('Auto / faster', 'KeyF'), back: key('Menu', 'Escape', 'Backspace', 'KeyX'),
  },
  musicFade: true,
  start: 'title',
  // Everything can be done by pressing on it, so no pads are drawn on phones.
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
