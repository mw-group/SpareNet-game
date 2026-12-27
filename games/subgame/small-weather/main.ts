// Small Weather: raise a small cloud for thirty days. How it is treated decides which weather it becomes.
//
// design.md    the idea, the days, the twelve weathers: read it first
// rules.ts     what forms a cloud, without any drawing; check-life.mjs plays thousands of lives with it
// content/     what the platform keeps: the morning scenes, the twelve weathers, the numbers; store.ts fetches it
// events.ts    which scene a morning brings; words.ts everything else that is said
// home.ts      the room, the days and nights; trips.ts walk, music box, stroking; talk.ts the sheet with the words
// cloud.ts     the cloud: body, face, its own small weather
// ending.ts    the thirty-first morning; book.ts the book of weathers
// kit.ts       colours, buttons and their focus; look.ts pictures; effects.ts particles; state.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { book } from './book';
import { Cloud } from './cloud';
import { ending } from './ending';
import { Home } from './home';
import { CREAM, Heap, INK, L, SOFT, Stage } from './kit';
import { IMAGES, LATER } from './look';
import { newLife, type FormId } from './rules';
import { MUSIC, SOUNDS } from './sounds';
import { loadBook, loadLife, saveLife } from './state';
import { fetchAll } from './store';
import { NAMES } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), l = loadLife(ctx), b = loadBook(ctx);
  // Asked for early, so that it is there when a life begins.
  void fetchAll(ctx);
  if (MUSIC.title) ctx.audio.music('title', { volume: 0.5, fade: 1 });
  s.pic('bg-title', 0, 0, L.back, 1.02);
  const size = s.lang === 'en' ? 72 : 92, name = s.sign(0, 470, s.say('title'), size, CREAM, L.hud), sub = s.text(0, 392, s.say('subtitle'), 30, CREAM, L.hud);
  void s.run(0.9, (k) => { name.alpha = sub.alpha = k; });
  const c = new Cloud(s, l ? 'c-' + l.kid : 'c-wisp', L.cloud);
  c.jump(420, 200); c.haste = 0.8; c.tx = 20; c.ty = 130; c.life = l;
  let way = 0;
  s.each((dt) => { way += dt; if (way > 5) { c.tx = Math.sin(way * 0.35) * 150; c.ty = 130 + Math.sin(way * 0.27) * 60; } });
  const met = Object.keys(b.forms).length, fresh = (): void => ctx.goto('home', { fresh: true });
  let y = -300;
  if (l) { s.button({ x: 0, y: y, w: 440, h: 96, label: s.say('resume'), note: `${s.line(NAMES[l.name])}  ·  ${s.say('day', l.day)}`, main: true, layer: L.hud, tag: 'resume', go: () => ctx.goto('home') }); y -= 108; }
  s.button({ x: 0, y: y, w: 440, h: 92, label: s.say(l ? 'restart' : met ? 'again' : 'start'), main: !l, layer: L.hud, tag: 'start', go: () => {
    if (!l) { fresh(); return; }
    // What would be lost is asked about once.
    const h = new Heap(), shut = (): void => { h.clear(); s.deep--; };
    s.deep++;
    h.add(s.box(0, 0, 1700, 1700, '#27375f90', L.menu));
    h.add(s.panel('ui-paper', 0, 0, 640, 330, L.menu + 1));
    h.add(s.text(0, 98, s.say('sure'), 34, INK, L.menu + 2));
    h.add(s.text(0, 40, s.say('sureText', s.line(NAMES[l.name])), 26, SOFT, L.menu + 2));
    h.add(s.button({ x: -145, y: -76, w: 250, h: 84, label: s.say('no'), main: true, layer: L.menu + 3, tag: 'no', go: shut }));
    h.add(s.button({ x: 145, y: -76, w: 250, h: 84, label: s.say('yes'), layer: L.menu + 3, tag: 'yes', go: fresh }));
    s.lead('no');
  } });
  y -= 104;
  if (met) s.button({ x: 0, y: y, w: 440, h: 84, label: `${s.say('book')}  ${met}/12`, layer: L.hud, tag: 'book', go: () => ctx.goto('book', { from: 'title' }) });
  s.lead(l ? 'resume' : 'start');
}

function homeScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), old = (data as { fresh?: boolean } | undefined)?.fresh ? null : loadLife(ctx), l = old ?? newLife(() => ctx.random.next());
  if (!old) { saveLife(ctx, l); ctx.platform.event('level_start', {}); }
  void new Home(s, l, !old).begin();
}
function endScene(ctx: Ctx): void {
  const l = loadLife(ctx);
  if (!l) { ctx.goto('title'); return; }
  void ending(new Stage(ctx), l);
}
function bookScene(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { from?: string; open?: FormId };
  void book(new Stage(ctx), d.from ?? 'title', d.open);
}

/** A scene that needs what the platform keeps. */
const kept = (scene: (ctx: Ctx, data?: unknown) => void) => (ctx: Ctx, data?: unknown): void => { void fetchAll(ctx).then(() => scene(ctx, data)); };

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' }, later: LATER },
  actions: {
    walk: { kind: 'stick', label: 'Steer', keys: 'both' },
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'Space', 'KeyE'] }, back: { kind: 'button', label: 'Menu', keys: ['Escape', 'Backspace', 'KeyX'] },
  },
  musicFade: true,
  start: 'title',
  // Everything can be done by touching it, so no pads are drawn on phones.
  scenes: { title: { enter: titleScene, controls: 'none' }, home: { enter: kept(homeScene), controls: 'none' }, ending: { enter: kept(endScene), controls: 'none' }, book: { enter: kept(bookScene), controls: 'none' } },
});
