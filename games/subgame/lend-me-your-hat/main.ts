// Lend Me Your Hat: neighbours on a square lend each other hats, scarves and shoes; three in a row with two things alike march off to the drum.
// Files: rules.ts (the square as numbers; proved by check-parade.mjs), play.ts (one evening), words.ts (all texts), art.ts and clay.ts (everything pressed out of clay), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, H, INK, NAVY, TOMATO, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { Doll, keep, kept, me, squareScene, starsOf } from './play';
import { hear, SOUNDS } from './sounds';
import { OWN, say, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; return { s: s, L: L, t: (key, ...v) => say(W[key], L, ...v) }; };
/** A figure that breathes a little. */
const alive = (ctx: Ctx, d: Doll, seed: number, high = 6): Doll => { let c = seed; ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; if (!d.gone) { d.hop = Math.abs(Math.sin(c * 1.7)) * high; d.place(); } } }); return d; };

function titleScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), k = kept(ctx), any = k.stars.length > 0;
  clear(ctx, 'title'); ctx.audio.music('title', { volume: 0.5, fade: 1 }); s.pic('title', 0, 0, 0);
  const lines = t('title').split('\n'), size = [122, 150, 150][L];
  lines.forEach((x, i) => { const a = s.print(0, 500 - i * size * 1.1, x, size, i ? '#fff4dd' : TOMATO, 6, 700, i ? NAVY : '#fff4dd'); void s.run(0.4, (q) => { a.scaleX = a.scaleY = 0.9 + 0.1 * easeOut(q); }, i * 0.1); });
  // Three who have two things alike, and somebody who looks at the hat in the middle.
  const row: [number, number, number, number, number][] = [[-252, 0, 0, 0, 0], [-84, 0, 0, 2, 1], [84, 0, 0, 4, 2], [252, 1, 3, 3, 3]];
  row.forEach(([x, h, w, f, id]) => { const d = alive(ctx, new Doll(s, { wear: [h, w, f], what: 0, id: id }, 1.5, 4), id * 0.4); d.x = x; d.y = -250; d.look(id === 3 ? 'face4' : 'face2'); d.place(); });
  s.plate('dark', 0, -398, 690, 80, 5); s.text(0, -398, t('intro'), 31, CREAM, 6, { width: 660, max: 2 });
  s.button(0, -526, 480, 122, t('start'), 6, 'start', () => (any ? ctx.goto('nights') : ctx.goto('square', { n: 0 })), { look: 'primary', size: 50, first: true });
}

/** Twelve evenings on a wall calendar, and what opens afterwards. */
function nightsScene(ctx: Ctx): void {
  const { s, t } = maker(ctx), k = kept(ctx), open = Math.min(11, Array.from({ length: 12 }, (_v, i) => i).find((i) => !(k.stars[i] > 0)) ?? 11), end = (k.stars[11] ?? 0) > 0;
  clear(ctx, 'evening'); ctx.audio.music('title', { volume: 0.5, fade: 1 }); s.pic('evening', 0, 0, 0);
  s.button(-308, 494, 84, 84, '', 5, 'back', () => ctx.goto('title'), { icon: 'back', back: true }); s.print(0, 494, t('nights'), 48, CREAM, 5, 420);
  s.plate('chip', 282, 494, 140, 66, 5); s.pic('candy', 240, 494, 6, 0.72); s.print(302, 494, String(k.candy), 32, INK, 6, 80);
  for (let i = 0; i < 12; i++) {
    const x = ((i % 3) - 1) * 226, y = 350 - Math.floor(i / 3) * 172, can = i <= open, n = k.stars[i] ?? 0, now = i === open && !end, face = s.plate(now ? 'picked' : !can ? 'dark' : n === 2 ? 'done' : 'card', x, y, 212, 158, 4);
    if (!can) { s.pic('lock', x, y, 5, 0.9); continue; }
    s.print(x, y + 34, String(i + 1), 60, now ? TOMATO : INK, 5, 120); s.pic(n > 0 ? 'starOn' : 'starOff', x - 32, y - 34, 5, 0.78); s.pic(n > 1 ? 'starOn' : 'starOff', x + 32, y - 34, 5, 0.78);
    s.press([face], 212, 158, 'night-' + (i + 1), () => ctx.goto('square', { n: i }), { first: i === open });
  }
  const wide = 344; s.button(-178, -336, wide, 96, t('trunk'), 5, 'trunk', () => ctx.goto('trunk'), { icon: 'trunk', size: 32 }); s.button(178, -336, wide, 96, t('photo'), 5, 'photo', () => ctx.goto('photo'), { icon: 'photo', size: 32 });
  if (end) { s.button(-178, -450, wide, 96, t('sunday'), 5, 'sunday', () => ctx.goto('square', { n: 12 }), { icon: 'sun', size: 32, look: 'navy' }); s.button(178, -450, wide, 96, t('myself'), 5, 'myself', () => ctx.goto('square', { n: 13 }), { icon: 'me', size: 32, look: 'navy' }); }
  const d = alive(ctx, me(s, k, 0, end ? -566 : -496, end ? 0.85 : 1.2, 5), 0, 5); d.look('face2'); s.text(end ? 190 : 200, end ? -566 : -496, starsOf(k) + ' / 24', 34, CREAM, 5, { width: 200 }); s.pic('starOn', end ? 100 : 118, end ? -564 : -494, 5, 0.8);
}

/** Twenty things only for show. The first costs 10 sweets, each further one 1 more. */
function trunkScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), k = kept(ctx);
  clear(ctx, 'evening'); s.pic('evening', 0, 0, 0); s.button(-308, 494, 84, 84, '', 5, 'back', () => ctx.goto('nights'), { icon: 'back', back: true }); s.print(0, 494, t('trunk'), 48, CREAM, 5, 380);
  s.plate('chip', 282, 494, 140, 66, 5); s.pic('candy', 240, 494, 6, 0.72); const purse = s.print(302, 494, String(k.candy), 32, INK, 6, 80);
  let d: Doll | null = null, said: ReturnType<Stage['text']>['actor'] | null = null; const cards: ReturnType<Stage['pic']>[][] = [];
  const price = (): number => 10 + k.own.length, speak = (x: string): void => { said?.kill(); said = s.text(120, 330, x, 30, CREAM, 6, { width: 380, max: 4 }).actor; };
  s.plate('card', -218, 312, 240, 260, 4);
  const show = (): void => { d?.kill(); d = me(s, k, -218, 302, 1.5, 5); d.look('face2'); d.place(); purse.setText(String(k.candy)); cards.forEach(([face, on, a, tag], i) => { const mine = k.own.includes(i); on.visible = k.on[OWN[i].part] === i; void face; a.alpha = mine ? 1 : 0.8; if (tag) tag.visible = !mine; }); };
  const rows = 5;
  OWN.forEach((o, i) => {
    const x = ((i % 4) - 1.5) * 172, y = 108 - Math.floor(i / 4) * 144, face = s.plate('card', x, y, 162, 134, 4), on = s.plate('picked', x, y, 162, 134, 4.2), a = s.pic('own' + i, x, y + 16 + (o.part === 0 ? -44 : o.part === 1 ? 20 : 50) * 1.15, 5, 1.15), tag = s.pic('candy', x + 62, y + 48, 5.5, 0.5);
    s.print(x, y - 46, say(o.name, L), 24, INK, 6, 154); cards.push([face, on, a, tag]);
    s.press([face, on], 162, 134, 'own-' + i, () => {
      if (!k.own.includes(i)) { const c = price(); if (k.candy < c) { hear(ctx, 'nope', { volume: 0.5 }); speak(t('poor', c - k.candy)); return; } k.candy -= c; k.own.push(i); k.on[o.part] = i; hear(ctx, 'coin'); } else k.on[o.part] = k.on[o.part] === i ? null : i;
      hear(ctx, 'pop', { volume: 0.5 }); keep(ctx, k); show(); speak(k.own.length === 20 ? t('empty') : t('price', price()));
    }, { first: !i });
  });
  void rows; show(); speak(k.own.length === 20 ? t('empty') : t('wearIt') + '\n' + t('price', price()));
}

/** All 125 ways to be dressed, a page for each hat. Who has marched off stands in the picture. */
function photoScene(ctx: Ctx, page = 0): void {
  const { s, t } = maker(ctx), k = kept(ctx);
  clear(ctx, 'evening'); s.pic('evening', 0, 0, 0); s.button(-308, 494, 84, 84, '', 5, 'back', () => ctx.goto('nights'), { icon: 'back', back: true }); s.print(0, 494, t('photo'), 48, CREAM, 5, 420);
  for (let h = 0; h < 5; h++) { const x = (h - 2) * 138, face = s.plate(h === page ? 'picked' : 'card', x, 372, 130, 104, 4); s.pic('w0-' + h, x, 372 - 38, 5, 0.9); s.press([face], 130, 104, 'page-' + h, () => ctx.goto('photo', h), { first: h === page }); }
  s.plate('card', 0, -66, 700, 740, 4);
  for (let i = 0; i < 25; i++) { const x = ((i % 5) - 2) * 136, y = 230 - Math.floor(i / 5) * 146, a = [page, Math.floor(i / 5), i % 5] as [number, number, number], there = k.album.includes(page * 25 + i); if (there) { const d = new Doll(s, { wear: a, what: 0, id: i + page }, 0.98, 5 + Math.floor(i / 5)); d.x = x; d.y = y; d.look('face2'); d.place(); } else { for (const n of [`w0-${a[0]}`, `w1-${a[1]}`, `w2-${a[2]}`]) s.pic(n, x, y, 5, 0.98).alpha = 0.2; } }
  s.plate('dark', 0, -520, 690, 90, 4); s.text(0, -520, k.album.length === 125 ? t('photoAll') : t('photoText', k.album.length), 30, CREAM, 6, { width: 650, max: 2 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { title: 'sfx/title.mp3', square: 'sfx/square.mp3', last: 'sfx/last.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-en.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    use: key('Somebody, next thing', 'Space'), part2: key('Scarf', 'Digit2'), back: key('Menu', 'Escape'), part3: key('Shoes', 'Digit3'), part1: key('Hat', 'Digit1'), try: key('Press', 'Enter'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    nights: { enter: nightsScene, controls: 'none' },
    square: { enter: squareScene, controls: 'none' },
    trunk: { enter: trunkScene, controls: 'none' },
    photo: { enter: photoScene, controls: 'none' },
  },
});
