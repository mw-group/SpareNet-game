// Everyone Chips In: a village puts coins into one box and whoever has bad luck takes some out. Seven years, twenty-eight seasons, three villages.
// Files: rules.ts (one season as numbers; proved by check-chips.mjs), play.ts (a village: deciding, what happens, the winter meeting), words.ts (forty houses, all texts),
// art.ts and felt.ts (everything cut out of felt and sewn on), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, H, INK, spot, STRIP, SUN, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { bests, going, homePic, start, starsOf, villageScene } from './play';
import { FULL, type Town } from './rules';
import { hear, SOUNDS } from './sounds';
import { RULE, say, SEASON, VILLAGE, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; t: (line: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; return { s: s, L: L, t: (line, ...v) => say(line, L, ...v) }; };

function titleScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), g = going(ctx);
  clear(ctx, 'title'); ctx.audio.music('home', { fade: 1 }); s.pic('title', 0, 0, 0);
  // Every letter is its own patch, sewn on one after the other.
  let n = 0;
  t(W.title).split('\n').forEach((line, row) => {
    const bits = L ? [...line] : [line], w = L ? Math.min(158, 680 / bits.length) : 0, y = 470 - row * (L ? w + 12 : 166);
    bits.forEach((c, i) => { const x = L ? (i - (bits.length - 1) / 2) * w : 0, tilt = ((n * 37) % 7) - 3, k = L ? w / 158 : 1.16, a = s.pic((L ? 'tile' : 'wide') + ((n * 3) % 8), x, y, 4, k), b = s.print(x, y, c, L ? 104 * k : 108, '#fffaf0', 5, L ? w * 1.4 : 440, '#26345c'); a.angle = b.angle = L ? tilt : 0; for (const q of [a, b]) { const to = q.scaleX; q.scaleX = q.scaleY = 0.01; void s.run(0.4, (z) => { const e = z < 0.7 ? easeOut(z / 0.7) * 1.1 : 1.1 - 0.1 * ((z - 0.7) / 0.3); q.scaleX = q.scaleY = to * e; }, 0.1 + n * 0.09); } n++; });
  });
  [[-284, -86, 1.5, 0], [-128, -50, 1.35, 7], [272, -98, 1.5, 3], [104, -66, 1.35, 10], [-268, -262, 1.55, 16], [276, -268, 1.55, 14]].forEach(([x, y, k, i], q) => { s.pic('house' + i, x, y, 2, k); const a = s.pic('glow', x, y, 3, k); a.alpha = 0; void s.run(0.6, (z) => { a.alpha = z; }, 0.9 + q * 0.18); });
  s.pic('box', 0, -262, 3, 0.92); for (let i = 0; i < 46; i++) s.pic('coin', -104 + (i % 10) * 23 + (Math.floor(i / 10) % 2) * 3, -326 + Math.floor(i / 10) * 14, 3.5 + i * 0.002, 0.92);
  s.plate('dark', 0, -428, 690, 106, 5); s.text(0, -428, t(W.intro), 28, CREAM, 6, { width: 650, max: 3 });
  s.button(g || bests(ctx)[0] ? -80 : 0, -558, 460, 112, t(g ? W.goOn : W.start), 6, 'start', () => { if (g) { ctx.goto('village'); return; } if (bests(ctx)[0]) { ctx.goto('choose'); return; } start(ctx, 0); ctx.goto('village'); }, { look: 'primary', size: 46, first: true });
  if (g || bests(ctx)[0]) s.button(248, -558, 160, 112, '', 6, 'villages', () => ctx.goto('choose'), { icon: 'zone1' });
}

/** Three villages as three large patches, each with its own rule. */
function chooseScene(ctx: Ctx): void {
  const { s, t } = maker(ctx), best = bests(ctx), g = going(ctx);
  clear(ctx, 'title'); ctx.audio.music('home', { fade: 1 }); s.pic('title', 0, 0, 0); s.box(0, 0, 724, 1284, '#1b2747', 1).alpha = 0.45;
  s.button(-304, 586, 92, 80, '', 5, 'back', () => ctx.goto('title'), { icon: 'back', back: true }); s.print(30, 588, t(W.villages), 52, CREAM, 5, 480);
  VILLAGE.forEach((name, v) => {
    const y = 370 - v * 336, open = v === 0 || !!best[v - 1], b = best[v], face = s.plate(open ? 'card' : 'dark', 0, y, 680, 316, 4);
    for (const z of [0, 1, 2]) for (let i = 0; i < [[4, 1, 1], [2, 2, 2], [1, 2, 2]][v][z]; i++) s.pic('house' + ((v * 5 + z * 3 + i * 7) % 18), -262 + i * 58, y + 96 - z * 84, 5, 0.72).alpha = open ? 1 : 0.3;
    s.print(120, y + 104, t(name), 50, open ? INK : CREAM, 5, 380); s.text(120, y + 28, open ? t(RULE[v]) : t(W.locked, t(VILLAGE[v - 1])), 27, open ? '#5a607a' : '#c3cbe2', 5, { width: 390, max: 3 });
    if (open) { [0, 1, 2].forEach((i) => s.pic(b?.stars[i] ? 'star' : 'noStar', 20 + i * 62, y - 58, 5, 0.8)); s.pic('lamp', 220, y - 58, 5, 0.8); s.text(270, y - 58, String(b?.lamps ?? 0), 32, INK, 5, { width: 80, max: 1 }); }
    if (g && g.town.village === v) { s.plate('picked', 120, y - 118, 300, 56, 5); s.text(120, y - 118, t(W.year, Math.floor(g.town.turn / 4) + 1, t(SEASON[g.town.turn % 4])), 28, INK, 6, { width: 280, max: 1 }); }
    if (open) s.press([face], 680, 316, 'village-' + (v + 1), () => { if (!g || g.town.village !== v) start(ctx, v); ctx.goto('village'); }, { first: v === (g?.town.village ?? Math.max(0, best.findIndex((x) => !x))) });
  });
}

/** Seven years are over: the children's picture of the village, and what was luck and what was counting. */
function endScene(ctx: Ctx): void {
  const { s, t } = maker(ctx), T = ctx.save.get<Town | null>('ended', null); if (!T) { ctx.goto('title'); return; }
  const all = bests(ctx).slice(), stars = starsOf(T), old = all[T.village], sum = (x: boolean[] | undefined): number => (x ?? []).filter(Boolean).length, better = !old || sum(stars) > sum(old.stars) || (sum(stars) === sum(old.stars) && T.houses.length > old.lamps); if (better) { all[T.village] = { stars: stars, lamps: T.houses.length }; ctx.save.set('best', all); }
  clear(ctx, 'ground1'); ctx.audio.music('home', { fade: 1 }); ctx.platform.event('level_end', { level: T.village + 1, clear: true, lamps: T.houses.length, broken: T.broken.length });
  s.box(0, 0, 724, 1284, '#26345c', 0); const k = 0.8, oy = 104; s.pic('ground1', 0, oy, 1, k);
  s.box(0, -330, 724, 660, '#26345c', 2); s.box(0, 610, 724, 70, '#26345c', 2); for (const a of [-1, 1]) s.box(a * 328, 300, 80, 620, '#26345c', 2);
  const n = [0, 0, 0]; T.houses.forEach((h, i) => { const [x, y] = spot(h.zone, n[h.zone]++), a = s.pic(homePic(h), x * k, y * k + oy, 3 + (n[h.zone] > 7 ? 1 : 0), 0.78), g = s.pic('glow', x * k, y * k + oy, 6, 0.8); a.angle = ((i * 5) % 9) - 4; g.alpha = 0; void s.run(0.4, (q) => { g.alpha = q; }, 0.6 + i * 0.1); });
  ([[3, -322, STRIP[1] - 22, 0.6], [4, 304, STRIP[2] + 18, 0.8], [5, 302, STRIP[0] - 48, 0.8], [6, 302, STRIP[1] + 6, 0.8]] as const).forEach(([i, x, y, z]) => { if (T.things[i]) s.pic('thing' + i, x * k, y * k + oy, 4, z); });
  s.print(0, 596, t(VILLAGE[T.village]) + (t('  |　|　')) + t(W.end), 42, CREAM, 8, 660);
  s.text(0, 72, t(T.things[6] ? W.map : W.noMap), 27, '#c3cbe2', 8, { width: 640, max: 2 });
  [W.goal1, W.goal2, W.goal3].forEach((g, i) => { const x = (i - 1) * 228; s.plate(stars[i] ? 'picked' : 'dark', x, -36, 216, 124, 8); const a = s.pic(stars[i] ? 'star' : 'noStar', x, -14, 9, 1.05); void a; s.text(x, -72, t(g), 25, stars[i] ? INK : '#c3cbe2', 9, { width: 206, max: 1 }); });
  const sky = T.broken.filter((b) => b.sky).length, lines = [t(W.lamps, T.houses.length) + ' / ' + FULL, T.broken.length ? t(W.brokenN, T.broken.length) : t(W.kept), ...(T.broken.length ? [t(W.bySky, sky) + t(', |、|，') + t(W.byCount, T.broken.length - sky)] : []), t(W.gone, T.leftPrice), t(W.helped, T.helped)];
  s.plate('card', 0, -262, 680, 296, 8); lines.forEach((x, i) => s.text(0, -262 + ((lines.length - 1) / 2 - i) * 52, x, i ? 28 : 38, INK, 9, { width: 630, max: 1 }));
  const every = all.every(Boolean); if (every) s.text(0, -436, t(W.allDone), 25, SUN, 9, { width: 660, max: 2 }); hear(ctx, 'build', { volume: 0.4 });
  s.button(-176, -556, 330, 108, t(W.villages), 8, 'villages', () => ctx.goto('choose'), { look: 'primary', size: 34, first: true }); s.button(176, -556, 330, 108, t(W.again), 8, 'again', () => { start(ctx, T.village); ctx.goto('village'); }, { size: 32 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: { home: 'sfx/home.mp3', town: 'sfx/town.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-en.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // 'Dash' is the engine's name for the minus key. The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    use: key('Press', 'Space'), less: key('One coin less', 'Dash', 'NumpadSubtract'), back: key('Menu', 'Escape'), more: key('One coin more', 'Equal', 'NumpadAdd'),
    try: key('Press', 'Enter'),
    guest1: key('First guest', 'Digit1'), guest2: key('Second guest', 'Digit2'), guest3: key('Third guest', 'Digit3'), river: key('River', 'KeyQ'), slope: key('Slope', 'KeyW'), sea: key('Sea', 'KeyE'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    choose: { enter: chooseScene, controls: 'none' },
    village: { enter: villageScene, controls: 'none' },
    end: { enter: endScene, controls: 'none' },
  },
});
