// The Doorman Won't Say: watch who gets in, find the rule nobody tells you, and dress three stubborn friends so that they get in too.
// Files: rules.ts (things to wear, forty rules, fifty evenings; proved by check-doors.mjs), play.ts (an evening at the door), words.ts (all texts), art.ts and deco.ts (everything painted), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, H, INK, W as WIDE } from './art';
import { Sheet, Stage } from './kit';
import { bookSheet, Doll, done, keep, kept, playScene, purse, seated, type Kept } from './play';
import { could, dice, evening, free, fromCode, LETTERS, NIGHTS, share, SHOP, STREETS, streetOf, toCode, type Look } from './rules';
import { hear, SOUNDS } from './sounds';
import { GOODS, RULE, say, STREET, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };
/** What a friend wears when nobody asks: the two things she insists on and quiet company for them. */
const usual = (f: number): Look => { const c = could(f); return c[Math.floor(dice(f * 77 + 3)() * c.length)].slice() as Look; };

function titleScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx); clear(ctx, 'title'); ctx.audio.music('evening', { volume: 0.4, fade: 1 }); s.pic('title', 0, 0, 0);
  t('title').split('\n').forEach((x, i) => { s.print(0, [470, 460, 460][L] - i * [112, 142, 150][L], x, [94, 116, 140][L], CREAM, 6, 680, INK); });
  s.plate('dark', 0, -440, 660, 62, 8); s.text(0, -440, t('intro'), 30, CREAM, 9, { width: 640, max: 1 });
  s.pic('door5', 0, 20, 2, 1.08); const man = s.pic('porter', 0, -74, 3, 0.94); s.pic('nod', 0, -74, 2.9, 0.94); s.pic('shake', 0, -74, 2.9, 0.94);
  // The queue: one after the other steps up; he nods or he does not.
  const line: Look[] = [[3, 3, 5, 1, 2, 2], [1, 0, 1, 3, 0, 4], [2, 4, 3, 2, 2, 3], [1, 2, 1, 0, 1, 1]], who = [100, 106, 107, 101]; line.forEach((o, i) => { new Doll(s, who[i], [-262, -132, 132, 262][i], [-214, -262, -262, -214][i], 0.94, 5 + (i % 3 ? 1 : 0), o); });
  let c = 0; ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; const q = c % 5.2; man.setImage(q < 2.6 ? 'porter' : q < 3.6 ? (Math.floor(c / 5.2) % 2 ? 'nod' : 'shake') : 'porter'); } });
  const over = done(k), n = over.findIndex((v, i) => !v && free(over, i)), any = over.some(Boolean); s.button(0, -540, 480, 112, t('start'), 6, 'start', () => (any ? ctx.goto('street', { page: streetOf(n < 0 ? 49 : n) }) : ctx.goto('play', k.now?.kind === 'season' ? undefined : { kind: 'season', n: 0, ...NIGHTS[0] })), { look: 'primary', size: 46, first: true });
}

const head = (s: Stage, k: Kept, title: string, back: () => void): void => {
  s.button(-308, 584, 84, 84, '', 5, 'back', back, { icon: 'back', back: true }); s.print(-10, 584, title, 46, CREAM, 5, 440);
  s.plate('chip', 282, 584, 138, 66, 5); s.pic('button', 244, 584, 6, 0.74); s.print(304, 584, String(purse(k)), 32, INK, 6, 74);
};

/** A street with its doors; six places in a row above. */
function streetScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), page = Math.max(0, Math.min(5, (data as { page?: number } | undefined)?.page ?? 0)), over = done(k), from = STREETS[page], many = STREETS[page + 1] - from;
  clear(ctx, 'street' + page); ctx.audio.music('evening', { volume: 0.4, fade: 1 }); s.pic('street' + page, 0, 0, 0); head(s, k, STREET[page][L], () => ctx.goto('title'));
  STREET.forEach((_x, i) => { const px = (i - 2.5) * 117, open = free(over, STREETS[i]), f = s.plate(i === page ? 'now' : open ? 'card' : 'shut', px, 488, 113, 80, 4), p = s.pic('sign' + i, px, 488, 5, 0.95); if (!open) p.alpha = 0.5; s.press([f], 113, 80, 'page-' + i, () => ctx.goto('street', { page: i })); });
  const target = Array.from({ length: many }, (_v, i) => from + i).find((n) => !over[n] && free(over, n)), cols = page === 5 ? 5 : 4, cw = 708 / cols, size = page === 5 ? 0.37 : 0.45;
  let said: ReturnType<Stage['text']>['actor'] | null = null; const speak = (x: string): void => { said?.kill(); said = s.text(0, -420, x, 28, CREAM, 6, { width: 670, max: 1 }).actor; };
  for (let i = 0; i < many; i++) {
    const n = from + i, x = ((i % cols) - (cols - 1) / 2) * cw, y = 296 - Math.floor(i / cols) * 278, can = free(over, n), got = k.stars[n] ?? [], now = n === target, f = s.plate(can ? (now ? 'now' : over[n] ? 'done' : 'card') : 'shut', x, y, cw - 8, 264, 4);
    const d = s.pic((over[n] ? 'wide' : 'door') + page, x, y + 26, 5, size); if (!can) d.alpha = 0.35; s.print(x, y - 76, String(n + 1), 30, can ? INK : '#b98f86', 5, 60);
    if (!can) s.pic('lock', x, y + 14, 6, 0.9); else for (let j = 0; j < 3; j++) s.pic(got[j] ? 'starOn' : 'starOff', x + (j - 1) * 38, y - 110, 5, 0.52);
    s.press([f], cw - 8, 264, (can ? 'night-' : 'shut-') + n, () => { if (!can) { hear(ctx, 'nope', { volume: 0.4 }); speak(page ? t('locked', STREET[page - 1][L]) : t('before')); return; } ctx.goto('play', { kind: 'season', n: n, ...NIGHTS[n] }); }, { first: now || (target === undefined && !i) });
  }
  // What was bought stands in every street.
  const put: [string, number, number, number][] = [['fire', 262, -196, 0.9], ['lamps', -326, -222, 1], ['fountain', 0, -266, 0.95], ['boxes', -180, -306, 1], ['sign', -240, -200, 0.8], ['lion', 170, -284, 0.95], ['cat', 290, -302, 0.85]]; put.forEach(([id, x, y, z], i) => { if (k.own.includes(id as 'cat')) s.pic(id, x, y, 2 + i * 0.05, z); }); if (k.own.includes('lamps')) s.pic('lamps', 338, -222, 2.4, 1);
  s.plate('dark', 0, -420, 700, 62, 5); speak(free(over, from) || page === 0 ? t('bill', STREET[page][L], over.slice(from, from + many).filter(Boolean).length, many) : t('locked', STREET[page - 1][L]));
  const list: [string, string][] = [['shop', 'shop'], ['hall', 'hall'], ['book', 'book'], ...(over[49] ? [['own', 'cap']] as [string, string][] : [])], w = 700 / list.length; list.forEach(([key, icon], i) => s.button((i - (list.length - 1) / 2) * w, -540, w - 8, 120, t(key), 5, key, () => (key === 'book' ? bookSheet(s, k, []) : ctx.goto(key, { page: page })), { icon: icon, stack: true, size: 27 }));
}

function shopScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), d = data as { page?: number; half?: number } | undefined, n = done(k).filter(Boolean).length, half = d?.half ?? (SHOP.slice(0, 6).every((g) => k.own.includes(g.id)) ? 1 : 0), again = { page: d?.page, half: half };
  clear(ctx, 'wall'); s.pic('wall', 0, 0, 0); head(s, k, t('shop'), () => ctx.goto('street', { page: d?.page }));
  [0, 1].forEach((q) => { const x = q ? 176 : -176, f = s.plate(q === half ? 'now' : 'card', x, 488, 340, 76, 4); SHOP.slice(q * 6, q * 6 + 6).forEach((g, i) => s.pic(g.id === 'uniform' ? 'cap' : g.id, x - 130 + i * 52, 488, 5, ['folder', 'runner', 'glass', 'uniform'].includes(g.id) ? 0.7 : g.id === 'lamps' ? 0.3 : 0.38)); s.press([f], 340, 76, 'half-' + q, () => ctx.goto('shop', { page: d?.page, half: q })); });
  SHOP.slice(half * 6, half * 6 + 6).forEach((g, i) => {
    const y = 366 - i * 166, have = k.own.includes(g.id), open = n >= g.after, poor = g.price - purse(k), [name, what] = GOODS[g.id], small = ['folder', 'runner', 'glass', 'uniform'].includes(g.id), c = have || open ? INK : '#d9b9b0', c2 = have || open ? '#6b4a3a' : '#c49a92';
    s.plate(have ? 'done' : open ? 'card' : 'shut', 0, y, 704, 154, 4); s.pic(g.id === 'uniform' ? 'cap' : g.id, -288, y, 5, small ? 1.4 : g.id === 'lamps' ? 0.68 : g.id === 'fountain' || g.id === 'fire' ? 0.7 : 0.8);
    s.text(-220, y + 40, name[L], 32, c, 5, { width: 320, align: 'left', max: 1 }); s.text(-220, y - 26, what[L], 25, c2, 5, { width: 330, align: 'left', max: 3 });
    if (have) { if (g.id === 'uniform') s.button(248, y, 170, 84, k.wear ? t('worn') : t('wear'), 5, 'wear', () => { k.wear = !k.wear; keep(ctx, k); hear(ctx, 'cloth', { volume: 0.6 }); ctx.goto('shop', again); }, { size: 27, look: k.wear ? 'primary' : undefined }); else s.pic('tick', 248, y, 5, 1); }
    else if (!open) s.text(248, y, t('later', g.after), 25, '#d9b9b0', 5, { width: 160, max: 2 });
    else { const up = poor > 0 ? 14 : 0; s.button(248, y + up, 164, 82, '', 5, 'buy-' + g.id, () => { if (poor > 0) { hear(ctx, 'nope', { volume: 0.5 }); return; } k.own.push(g.id); if (g.id === 'uniform') k.wear = true; keep(ctx, k); hear(ctx, 'coin', { volume: 0.7 }); ctx.platform.event('buy', { id: g.id }); ctx.goto('shop', again); }, { look: poor > 0 ? 'dull' : 'primary', first: poor <= 0 }); s.pic('button', 218, y + up + 3, 7, 0.7); s.print(270, y + up + 3, String(g.price), 34, poor > 0 ? CREAM : INK, 7, 50); if (poor > 0) s.text(248, y - 50, t('poor', poor), 24, '#6b4a3a', 6, { width: 190, max: 1 }); }
  });
}

/** The long table: everybody who got in once has a chair. */
function hallScene(ctx: Ctx, data?: unknown): void {
  const { s, k, t } = maker(ctx), sat = seated(k); clear(ctx, 'party'); ctx.audio.music('inside', { volume: 0.45, fade: 1 }); s.pic('party', 0, 0, 0); s.plate('dark', -10, 584, 440, 74, 4); head(s, k, t('hall'), () => ctx.goto('street', { page: (data as { page?: number } | undefined)?.page ?? 5 }));
  [5, 5, 4].reduce((a, m, row) => { const y = 366 - row * 290; for (let i = 0; i < m; i++) { const f = a + i, x = (i - (m - 1) / 2) * 134; if (sat.includes(f)) new Doll(s, 100 + f, x, y - 20, 0.8, 3 + row * 4, usual(f)); else { const c = s.box(x, y - 14, 82, 130, '#2c0b17', 3 + row * 4, 10); c.alpha = 0.55; s.pic('none', x, y, 3.2 + row * 4, 0.7); } } s.pic('table', 0, y - 128, 5 + row * 4, 1); for (let i = 0; i < 6; i++) if (sat.length > row * 4) s.pic('dish' + ((i + row * 3) % 8), (i - 2.5) * 112, y - 82, 5.2 + row * 4, 0.76); return a + m; }, 0);
  s.plate('dark', 0, -440, 700, 70, 20); s.text(0, -440, sat.length === 14 ? t('hallAll') : t('hallText', sat.length), 28, CREAM, 21, { width: 670, max: 1 });
  if (done(k)[49]) s.button(0, -550, 440, 104, t('own'), 20, 'own', () => ctx.goto('own'), { look: 'primary', icon: 'cap', size: 36, first: true }); else s.button(0, -550, 440, 100, t('street'), 20, 'street', () => ctx.goto('street', { page: (data as { page?: number } | undefined)?.page ?? 0 }), { size: 36, first: true });
}

/** The door is ours: one or two rules, a code for a friend, or a door the game thinks up. */
function ownScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx); clear(ctx, 'wall'); s.pic('wall', 0, 0, 0); head(s, k, t('own'), () => ctx.goto('street', { page: 5 })); let page = 0, part = new Sheet(); const outer = s.sheet;
  const start = (rules: number[]): boolean => { const n = 100 + rules[0] * 41 + (rules[1] ?? 0), e = evening(rules, dice(n * 13 + 1)); if (!e) return false; ctx.goto('play', { kind: 'own', n: n, rules: e.rules, friends: e.friends }); return true; };
  const show = (): void => {
    const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part; const w = k.mine.length ? share(k.mine) : 0, good = k.mine.length > 0 && !!evening(k.mine, dice(3)), pct = Math.round(w * 100);
    for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 174, a = s.plate(i === page ? 'now' : 'card', x, 494, 168, 62, 4); s.print(x, 494, `${i * 10 + 1}–${i * 10 + 10}`, 28, INK, 5, 150); s.press([a], 168, 62, 'page-' + i, () => { page = i; show(); }, { quiet: true }); }
    for (let i = 0; i < 10; i++) { const r = page * 10 + i + 1, y = 420 - i * 74, on = k.mine.includes(r), a = s.plate(on ? 'done' : 'card', 0, y, 700, 68, 4); s.text(-330, y, RULE[r][L], 27, INK, 5, { width: 590, align: 'left', max: 1 }); if (on) s.pic('tick', 314, y, 5, 0.72); s.press([a], 700, 68, 'rule-' + r, () => { if (on) k.mine.splice(k.mine.indexOf(r), 1); else { if (k.mine.length > 1) k.mine.shift(); k.mine.push(r); } keep(ctx, k); hear(ctx, 'paper', { volume: 0.5 }); show(); }, { quiet: true, first: !i }); }
    s.plate('dark', 0, -326, 700, 62, 5); s.text(0, -326, !k.mine.length ? t('ownText') : good ? t('ownWide', pct) : t('ownBad', pct, t(w < 0.5 ? 'tight' : 'loose')), 28, CREAM, 6, { width: 670, max: 1 });
    s.button(-178, -416, 340, 100, t('play'), 5, 'try', () => { if (!good || !start(k.mine.slice())) hear(ctx, 'nope', { volume: 0.5 }); }, { look: good ? 'primary' : 'dull', size: 36, icon: 'knock' });
    s.button(178, -416, 340, 100, t('code'), 5, 'code', () => { if (!good) { hear(ctx, 'nope', { volume: 0.5 }); return; } s.open((close) => { s.plate('veil', 0, 0, 980, 1700, 40); s.plate('card', 0, 0, 640, 520, 41); s.text(0, 170, t('code'), 36, INK, 42, { width: 560 }); s.print(0, 30, [...toCode(k.mine)].join(' '), 110, '#8c1f33', 42, 560); s.button(0, -170, 320, 96, t('go'), 42, 'close', close, { back: true, first: true, size: 33 }); }); }, { look: good ? undefined : 'dull', size: 27 });
    s.sheet = outer; if (at) s.focus(at);
  };
  show();
  s.button(-178, -548, 340, 96, t('enter'), 5, 'enter', () => {
    s.open((close) => {
      s.plate('veil', 0, 0, 980, 1700, 40); s.plate('card', 0, 0, 690, 900, 41); let word = ''; const said = s.text(0, 380, t('enter'), 34, INK, 42, { width: 600 }).actor; const cell = [0, 1, 2, 3].map((i) => { s.plate('cell', (i - 1.5) * 124, 250, 112, 130, 42); return s.print((i - 1.5) * 124, 250, '-', 72, '#8c1f33', 43, 90); }); const put = (): void => cell.forEach((a, i) => { a.setText(word[i] ?? '-'); });
      [...LETTERS].forEach((c, i) => s.button(((i % 5) - 2) * 126, 100 - Math.floor(i / 5) * 106, 116, 96, c, 42, 'key-' + c, () => { if (word.length > 3) word = ''; word += c; put(); if (word.length === 4) { const r = fromCode(word); if (!r || !start(r)) { hear(ctx, 'nope', { volume: 0.5 }); said.setText(t('codeBad')); } } }, { size: 40, first: !i }));
      s.button(0, -372, 320, 88, t('go'), 42, 'close', close, { back: true, size: 32 });
    });
  }, { size: 30 });
  s.button(178, -548, 340, 96, t('surprise'), 5, 'surprise', () => { for (let i = 0; i < 200; i++) { const a = 1 + Math.floor(ctx.random.next() * 40), b = ctx.random.next() < 0.6 ? 1 + Math.floor(ctx.random.next() * 40) : a, r = a === b ? [a] : [a, b], w = share(r); if (k.last.includes(r.join()) || w < 0.05 || w > 0.9) continue; if (r.length > 1 && (Math.abs(w - share([a])) < 0.03 || Math.abs(w - share([b])) < 0.03)) continue; if (start(r)) return; } }, { size: 30 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { evening: 'sfx/evening.mp3', inside: 'sfx/inside.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    use: key('Put on', 'Space'), undo: key('One step back', 'KeyZ'), back: key('Menu', 'Escape'), call: key('Watch one more', 'KeyN'), knock: key('Knock', 'Enter'), try: key('Press', 'Enter'),
  },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, street: { enter: streetScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, hall: { enter: hallScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' } },
});
