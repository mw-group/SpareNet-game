// Seven Days, One Suitcase: pack little, dress every morning for the weather and the plan, wash two things a night, collect stamps.
// Files: rules.ts (clothes, places, stamps, washing; proved by check-trips.mjs), play.ts (packing, a day, the end of a trip), words.ts (all texts), art.ts and gouache.ts (everything painted), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CORAL, CREAM, FILES, H, INK, SW, TEAL, W as WIDE } from './art';
import { Sheet, Stage } from './kit';
import { dayScene, Figure, home, keep, kept, packScene, purse, tile, type Kept } from './play';
import { ANYWHERE, MANY, medal, PIECES } from './rules';
import { hear, SOUNDS } from './sounds';
import { PIECE, PLACE, say, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };

function titleScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx); clear(ctx, 'title'); ctx.audio.music('quiet', { volume: 0.5, fade: 1 }); s.pic('title', 0, 0, 0);
  t('title').split('\n').forEach((x, i) => { s.print(0, 500 - i * [104, 112, 142][L], x, [92, 92, 130][L], CREAM, 6, 690, INK); });
  s.plate('dark', 0, [310, 310, 240][L], 600, 56, 5); s.text(0, [310, 310, 240][L], t('intro'), 28, CREAM, 6, { width: 580, max: 1 });
  // Every few seconds something else to wear; the case stays the same.
  const sets = [[1, -1, 8, 14, 20, 24], [5, -1, 9, -1, 23, -1], [6, -1, 12, -1, 22, 24], [3, 7, 13, 18, 23, 25], [0, -1, 10, -1, 21, -1], [2, -1, 11, 19, 22, -1]], man = new Figure(s, -90, -160, 1.4, 3, sets[0], 'f-glad'); s.pic('bag', 190, -322, 3.5, 1.25);
  let c = 0, at = 0; ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; const n = Math.floor(c / 2.6) % sets.length; if (n !== at) { at = n; man.wear(sets[n]); } } });
  s.button(0, -548, 480, 112, t('start'), 6, 'start', () => (home(k, 0) ? ctx.goto('map', { small: k.now?.small ?? false }) : ctx.goto('day')), { look: 'primary', size: 50, first: true });
}

const head = (s: Stage, k: Kept, title: string, back: () => void): void => { s.button(-308, 584, 84, 84, '', 5, 'back', back, { icon: 'back', back: true }); s.print(-10, 584, title, 44, CREAM, 5, 440); s.plate('chip', 280, 584, 146, 66, 5); s.pic('coin', 240, 585, 6, 0.8); s.print(304, 584, String(purse(k)), 34, INK, 6, 74); };
const floor = (s: Stage): void => { s.box(0, 0, 980, 1700, '#1f3a4d', 0); s.pic('floor', 0, 400, 0.1); };

/** Twelve posters on a wall; later the same with a handbag, and a letter to anywhere. */
function mapScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), all = home(k, 11), small = all && !!(data as { small?: boolean } | undefined)?.small, book = small ? k.tight : k.best; clear(ctx, 'floor'); ctx.audio.music('quiet', { volume: 0.5, fade: 1 }); floor(s); head(s, k, t('map'), () => ctx.goto('title'));
  const open = (i: number): boolean => (small ? i === 0 || (k.tight[i - 1] ?? 0) > 0 : home(k, i - 1)), target = Array.from({ length: 12 }, (_v, i) => i).find((i) => !(book[i] > 0) && open(i)), top = all ? 350 : 420; let said: ReturnType<Stage['text']>['actor'] | null = null; const speak = (x: string): void => { said?.kill(); said = s.text(0, -444, x, 28, CREAM, 6, { width: 670, max: 1 }).actor; };
  if (all) [false, true].forEach((q) => { const x = q ? 176 : -176, f = s.plate(q === small ? 'now' : 'card', x, 498, 340, 66, 4); s.pic(q ? 'small' : 'coin', x - 116, 498, 5, 0.7); s.print(x + 20, 498, t(q ? 'small' : 'big'), 31, INK, 5, 220); s.press([f], 340, 66, q ? 'small' : 'big', () => ctx.goto('map', { small: q })); });
  for (let i = 0; i < 12; i++) {
    const x = ((i % 3) - 1) * 238, y = top - Math.floor(i / 3) * 214, can = open(i), n = book[i] ?? 0, now = i === target, f = s.plate(!can ? 'shut' : now ? 'now' : 'photo', x, y, 228, 204, 4), p = s.pic('p' + i, x, y + 14, 5, 212 / SW); p.scaleY = 0.88 * p.scaleX; if (!can) p.alpha = 0.3;
    s.print(x, y - 82, PLACE[i][0][L], 25, can ? INK : CREAM, 6, 210); if (!can) s.pic('lock', x, y + 16, 6, 1); if (medal(n)) s.pic('medal' + medal(n), x + 80, y + 66, 6, 0.5); if (n) { s.plate('chip', x - 74, y + 76, 64, 36, 6); s.print(x - 74, y + 76, String(n), 26, INK, 7, 54); }
    s.press([f], 228, 204, (can ? 'trip-' : 'shut-') + i, () => { if (!can) { hear(ctx, 'nope', { volume: 0.4 }); speak(t('locked', PLACE[i - 1][0][L])); return; } if (k.now?.trip && k.now.place === i && k.now.small === small) ctx.goto('day'); else ctx.goto('pack', { place: i, small: small }); }, { first: now || (target === undefined && !i) });
  }
  s.plate('dark', 0, -444, 700, 58, 5); const w = k.now?.trip; speak(w ? t('resume', PLACE[w.place][0][L], w.day + 1) : small ? t('smallText') : all ? t('anyText') : PLACE[target ?? 0][1][L]);
  const list: [string, string, () => void][] = [['shop', 'robe', () => ctx.goto('shop', { small: small })], ...(w ? [['on', 'mail', () => ctx.goto('day')]] as [string, string, () => void][] : []), ...(all ? [['any', 'mail', () => (k.now?.trip && k.now.place === ANYWHERE ? ctx.goto('day') : ctx.goto('pack', { place: ANYWHERE, small: false }))]] as [string, string, () => void][] : [])], bw = list.length > 2 ? 230 : 344;
  list.forEach(([key, icon, go], i) => s.button((i - (list.length - 1) / 2) * (bw + 8), -548, bw, 104, t(key), 5, key, go, { icon: icon, size: 30, look: key === 'on' ? 'primary' : key === 'shop' ? 'gold' : undefined }));
}

/** Everything one can own, with what it can do; grandmother's stories come after the last trip. */
function shopScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), told = home(k, 11), small = (data as { small?: boolean } | undefined)?.small; clear(ctx, 'floor'); ctx.audio.music('quiet', { volume: 0.5, fade: 1 }); floor(s); head(s, k, t('shop'), () => ctx.goto('map', { small: small }));
  let at = Array.from({ length: MANY }, (_v, i) => i).find((i) => !k.own.includes(i) && PIECES[i].price <= purse(k)) ?? 0, part = new Sheet(); const outer = s.sheet, order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25];
  const show = (): void => {
    const f0 = s.where(); part.kill(); part = new Sheet(); s.sheet = part; const q = PIECES[at], have = k.own.includes(at), poor = q.price - purse(k), hid = q.kind === 1 || q.kind === 5;
    s.plate('card', 0, 404, 706, 262, 4); tile(s, at, -246, 404, 190, 236, 5, 'tile'); s.text(-128, 498, PIECE[at][0][L], 36, INK, 5, { width: 440, align: 'left', max: 1 });
    const row = (y: number, name: string, n: number, max: number, color: string): void => { s.text(-128, y, name, 26, '#6b5a48', 5, { width: 130, align: 'left', max: 1 }); for (let i = 0; i < max; i++) s.box(26 + i * 28, y, 22, 20, i < n ? color : '#e2d5b6', 5, 5); };
    row(448, t('warm'), q.warm, 5, CORAL); if (!hid) row(414, t('smart'), q.fine, 3, '#7c3a5c'); else if (at === 24) s.text(-128, 414, t('smart') + '  +0.5', 26, '#7c3a5c', 5, { width: 240, align: 'left' }); row(380, t('cells'), Math.ceil(q.cells), 5, '#b8683a'); if (q.cells % 1) s.text(176, 380, String(q.cells), 25, INK, 5, { width: 60 });
    s.text(268, 432, q.wears > 90 ? '' : t('wears') + ' ' + q.wears, 25, '#6b5a48', 5, { width: 130, max: 1 }); if (q.dry) s.pic('rain', 268, 384, 5, 0.7);
    s.text(-128, 316, have ? (told ? PIECE[at][1][L] : t('secret')) : '', 25, TEAL, 5, { width: 450, align: 'left', max: 2 });
    if (!have) { s.button(146, 316, 260, 74, '', 6, 'buy', () => { if (poor > 0) { hear(ctx, 'nope', { volume: 0.5 }); return; } k.own.push(at); keep(ctx, k); hear(ctx, 'coin', { volume: 0.7 }); ctx.platform.event('buy', { id: at }); ctx.goto('shop', { small: small }); }, { look: poor > 0 ? 'dull' : 'primary' }); s.pic('coin', 66, 319, 8, 0.66); s.print(118, 319, String(q.price), 34, poor > 0 ? INK : CREAM, 8, 60); s.print(206, 319, poor > 0 ? t('poor', poor) : t('buy'), 29, poor > 0 ? INK : CREAM, 8, 110); }
    order.forEach((i, n) => { const x = ((n % 6) - 2.5) * 118, y = 196 - Math.floor(n / 6) * 152, own = k.own.includes(i), g = tile(s, i, x, y, 118, 150, 5, i === at ? 'now' : own ? 'on' : 'tile'); if (own) s.pic('tick', x + 42, y + 56, 7, 0.5); else { s.plate('chip', x, y - 56, 74, 32, 6); s.print(x, y - 56, String(PIECES[i].price), 25, PIECES[i].price <= purse(k) ? CORAL : '#6b5a48', 7, 50); } s.press([g], 112, 144, 'piece-' + i, () => { at = i; hear(ctx, 'cloth', { volume: 0.4 }); show(); }, { quiet: true, first: i === at }); });
    s.sheet = outer; if (f0) s.focus(f0);
  };
  show();
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { quiet: 'sfx/quiet.mp3', walk: 'sfx/walk.mp3', rainy: 'sfx/rainy.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'arrows' }, use: key('Put on, take off', 'Space'), undo: key('Take the last thing off', 'KeyZ'), back: key('Menu', 'Escape'), go: key('Step outside', 'Enter'), try: key('Press', 'Enter') },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, pack: { enter: packScene, controls: 'none' }, day: { enter: dayScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' } },
});
