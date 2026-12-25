// One Actor, Nine Roles: put every costume on before the curtain rises, then peel from one role to the next in front of the house.
// Files: rules.ts (bodies, roles, 36 plays, the solver; proved by check-plays.mjs), play.ts (rehearsal and performance), words.ts (all texts), art.ts and ink.ts (everything painted), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, FULLH, H, INK, NIGHT, RED, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { done, earned, Figure, keep, kept, okay, playScene, purse, tour, type Kept } from './play';
import { CHESTS, dress, FIRST, PIECES, plain, PLAYS, ROLES, SHOP, type Play } from './rules';
import { hear, SOUNDS } from './sounds';
import { GOODS, PIP, PLAY, ROLE, say, SEASON, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };
/** Costumes he owns: those of the first eight plays and what is in the chests. */
const owned = (k: Kept): number[] => [...FIRST, ...(k.own.includes('chest1') ? CHESTS[0] : []), ...(k.own.includes('chest2') ? CHESTS[1] : [])];

function titleScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx);
  clear(ctx, 'title'); ctx.audio.music('quiet', { volume: 0.5, fade: 1 }); s.pic('title', 0, 0, 0); s.pic('fringe', 0, 640 + 60, 1);
  t('title').split('\n').forEach((x, i) => { const a = s.print(0, [472, 470, 470][L] - i * [118, 150, 150][L], x, [112, 150, 150][L], i ? '#f7c325' : CREAM, 6, 690, INK); void s.run(0.4, (q) => { a.scaleX = a.scaleY = 0.92 + 0.08 * easeOut(q); }, i * 0.1); });
  // He stands there in everything; every few seconds one layer goes and another role looks out.
  const stack = [19, 16, 25, 5, 12, 10, 26, 27, 6, 17, 0], f = new Figure(s, 0.96, 3); f.x = 0; f.y = -160; f.dress(stack); f.face('f-glad');
  let c = 0, worn = stack.slice(), last = 0;
  ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; f.lift = Math.abs(Math.sin(c * 1.6)) * 5; f.place(); if (c - last > 1.9) { last = c; worn = worn.length > 2 ? worn.slice(0, -1) : stack.slice(); f.dress(worn); } } });
  s.plate('dark', 0, -436, 690, 66, 5); s.text(0, -436, t('intro'), 32, CREAM, 6, { width: 670 });
  const any = earned(k) > 0; s.button(0, -540, 470, 112, t('start'), 6, 'start', () => (any ? ctx.goto('bill', { page: Math.min(3, Math.max(0, [0, 1, 2, 3].filter((q) => okay(k, q * 9 + 1)).pop() ?? 0)) }) : ctx.goto('play', { kind: 'season', n: 0 })), { look: 'primary', size: 48, first: true });
}

const head = (ctx: Ctx, s: Stage, k: Kept, title: string, back: () => void): void => {
  s.button(-308, 584, 84, 84, '', 5, 'back', back, { icon: 'back', back: true }); s.print(-20, 584, title, 48, CREAM, 5, 420);
  s.plate('chip', 282, 584, 138, 66, 5); s.pic('starOn', 240, 585, 6, 0.8); s.print(304, 584, String(purse(k)), 32, INK, 6, 74); void ctx;
};

/** The playbill: a season on each page. */
function billScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), page = Math.max(0, Math.min(3, (data as { page?: number } | undefined)?.page ?? 0)), over = done(k), free = okay(k, page * 9 + (page ? 0 : 1)) || page === 0;
  clear(ctx, 'lobby'); ctx.audio.music('quiet', { volume: 0.5, fade: 1 }); s.pic('lobby', 0, 0, 0); head(ctx, s, k, t('bill'), () => ctx.goto('title'));
  SEASON.forEach((x, i) => { const px = (i - 1.5) * 172, f = s.plate(i === page ? 'now' : 'card', px, 484, 160, 74, 4); s.print(px, 484, x[L], 32, INK, 5, 140); s.press([f], 160, 74, 'page-' + i, () => ctx.goto('bill', { page: i })); });
  const target = Array.from({ length: 9 }, (_v, i) => page * 9 + i).find((n) => !over[n] && okay(k, n));
  let said: ReturnType<Stage['text']>['actor'] | null = null; const speak = (x: string): void => { said?.kill(); said = s.text(0, -430, x, 28, CREAM, 6, { width: 660, max: 2 }).actor; };
  for (let i = 0; i < 9; i++) {
    const n = page * 9 + i, x = ((i % 3) - 1) * 232, y = 326 - Math.floor(i / 3) * 254, can = okay(k, n), got = k.stars[n] ?? [], now = n === target, f = s.plate(!can ? 'shut' : now ? 'now' : over[n] ? 'done' : 'card', x, y, 220, 240, 4);
    s.print(x - 84, y + 92, String(n + 1), 27, can ? '#8d8272' : '#8b99c9', 5, 50);
    if (!can) { s.pic('lock', x, y + 10, 5, 1); s.press([f], 220, 240, 'shut-' + n, () => { hear(ctx, 'nope', { volume: 0.4 }); speak(page === 0 ? t('firstLast') : t('locked', SEASON[page - 1][L])); }); continue; }
    const r = PLAYS[n].roles, two = [r[r.length - 1], r[0]]; two.forEach((q, j) => { s.pic('prop' + q, x + (j ? 34 : -34), y + 60, 5, 0.86); });
    s.text(x, y - 14, PLAY[n][0][L], 29, INK, 5, { width: 200, max: 2 });
    for (let j = 0; j < 3; j++) s.pic(got[j] ? 'starOn' : 'starOff', x + (j - 1) * 52, y - 86, 5, 0.72);
    s.press([f], 220, 240, 'play-' + n, () => ctx.goto('play', { kind: 'season', n: n }), { first: now || (target === undefined && !i) });
  }
  s.plate('dark', 0, -430, 700, 74, 5); const c = over.slice(page * 9, page * 9 + 9).filter(Boolean).length; speak(!free ? t('locked', SEASON[page - 1][L]) : page < 3 && c < 6 ? t('season', `${SEASON[page][L]} ${c}/6`) : PIP[page % PIP.length][L]);
  const roam = over.slice(27).filter(Boolean).length >= 6, list: [string, string, string][] = [['shop', 'chest1', 'shop'], ['album', 'album', 'album'], ...(roam ? [['tour', 'tour', 'tour'], ['own', 'write', 'own']] as [string, string, string][] : [])], w = list.length > 2 ? 172 : 340;
  list.forEach(([scene, icon, key], i) => { const x = (i - (list.length - 1) / 2) * (w + 8); if (list.length > 2) s.button(x, -540, w, 116, t(key), 5, scene, () => ctx.goto(scene), { icon: icon, stack: true, size: 26 }); else s.button(x, -540, w, 100, t(key), 5, scene, () => ctx.goto(scene), { icon: icon, size: 32 }); });
}

function shopScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), page = (data as { page?: number } | undefined)?.page ?? (done(k).filter(Boolean).length > 12 ? 1 : 0), n = done(k).filter(Boolean).length;
  clear(ctx, 'lobby'); s.pic('lobby', 0, 0, 0); head(ctx, s, k, t('shop'), () => ctx.goto('bill', { page: Math.min(3, Math.floor(n / 9)) }));
  [0, 1].forEach((q) => { const list = SHOP.slice(q * 6, q * 6 + 6), x = q ? 172 : -172, f = s.plate(q === page ? 'now' : 'card', x, 484, 330, 74, 4); list.forEach((g, i) => { const nm = /gown|poster/.test(g.id) ? null : g.id; if (nm) s.pic(nm, x - 120 + i * 48, 484, 5, 0.66); else if (g.id.startsWith('gown')) s.pic(g.id, x - 120 + i * 48, 484, 5, 0.11); else s.pic(g.id, x - 120 + i * 48, 484, 5, 0.22); }); s.press([f], 330, 74, 'half-' + q, () => ctx.goto('shop', { page: q })); });
  SHOP.slice(page * 6, page * 6 + 6).forEach((g, i) => {
    const y = 364 - i * 158, have = k.own.includes(g.id), open = n >= g.after, gown = g.id.startsWith('gown') ? Number(g.id.slice(4)) : -1, poor = g.price - purse(k), [name, what] = GOODS[g.id];
    s.plate(have ? 'done' : open ? 'card' : 'shut', 0, y, 700, 146, 4); const c = open || have ? INK : '#a9b4da';
    if (gown >= 0) s.pic(g.id, -286, y, 5, 0.23); else if (g.id.startsWith('poster')) s.pic(g.id, -286, y, 5, 0.46); else s.pic(g.id, -286, y, 5, 1.4);
    s.text(-218, y + 32, name[L], 32, c, 5, { width: 330, align: 'left', max: 1 }); s.text(-218, y - 24, what[L], 25, open || have ? '#6d6252' : '#a9b4da', 5, { width: 330, align: 'left', max: 2 });
    if (have) { if (gown >= 0) s.button(248, y, 170, 84, k.gown === gown ? t('worn') : t('wear'), 5, 'wear-' + gown, () => { k.gown = k.gown === gown ? -1 : gown; keep(ctx, k); hear(ctx, 'on', { volume: 0.6 }); ctx.goto('shop', { page: page }); }, { size: 27, look: k.gown === gown ? 'gold' : undefined }); else { s.pic('tick', 248, y, 5, 1); } }
    else if (!open) s.text(248, y, t('later', g.after), 25, '#a9b4da', 5, { width: 160, max: 2 });
    else { s.button(248, y + (poor > 0 ? 16 : 0), 160, 80, '', 5, 'buy-' + g.id, () => { if (poor > 0) { hear(ctx, 'nope', { volume: 0.5 }); return; } k.own.push(g.id); if (gown >= 0) k.gown = gown; keep(ctx, k); hear(ctx, 'coin', { volume: 0.7 }); ctx.goto('shop', { page: page }); }, { look: poor > 0 ? 'dull' : 'gold', first: poor <= 0 }); s.pic('starOn', 220, y + (poor > 0 ? 19 : 3), 7, 0.72); s.print(268, y + (poor > 0 ? 19 : 3), String(g.price), 34, INK, 7, 50); if (poor > 0) s.text(248, y - 46, t('poor', poor), 24, '#6d6252', 6, { width: 190, max: 1 }); }
  });
}

/** One photograph for each finished season: the role that closed each play. */
function albumScene(ctx: Ctx, data?: unknown): void {
  const { s, L, k, t } = maker(ctx), page = (data as { page?: number } | undefined)?.page ?? 0, over = done(k), all = over.slice(page * 9, page * 9 + 9).every(Boolean);
  clear(ctx, 'lobby', 'title'); s.pic('lobby', 0, 0, 0); head(ctx, s, k, t('album'), () => ctx.goto('bill', { page: page }));
  SEASON.forEach((x, i) => { const px = (i - 1.5) * 172, f = s.plate(i === page ? 'now' : 'card', px, 484, 160, 74, 4); s.print(px, 484, x[L], 32, INK, 5, 140); s.press([f], 160, 74, 'page-' + i, () => ctx.goto('album', { page: i }), { first: i === page }); });
  s.plate('card', 0, 40, 696, 760, 4); s.box(0, 60, 650, 660, all ? NIGHT : '#cbbfa6', 4.2, 6);
  if (!all) { s.pic('lock', 0, 150, 5, 1.6); s.text(0, 20, t('albumNone'), 32, INK, 5, { width: 540, max: 3 }); }
  else {
    const seen: number[] = []; for (let i = 0; i < 9; i++) { const r = PLAYS[page * 9 + i].roles; seen.push([...r].reverse().find((q) => !seen.includes(q)) ?? r[0]); }
    seen.forEach((r, i) => { const row = i < 4 ? 0 : 1, m = row ? 5 : 4, c = row ? i - 4 : i, f = new Figure(s, 0.52, 5 + row); f.x = (c - (m - 1) / 2) * (row ? 126 : 142); f.y = row ? -110 : 190; f.dress(plain(r)); f.face(i % 3 ? 'f-glad' : 'f-calm'); f.place(); });
    s.print(0, -308, `${SEASON[page][L]}`, 34, INK, 5, 500);
  }
  [0, 1, 2].forEach((i) => { const x = (i - 1) * 210; if (k.own.includes(('poster' + i) as 'poster0')) s.pic('poster' + i, x, -476, 5, 0.86); else s.plate('shut', x, -476, 150, 210, 4); });
}

function tourScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx); clear(ctx, 'lobby'); s.pic('lobby', 0, 0, 0); head(ctx, s, k, t('tour'), () => ctx.goto('bill', { page: 3 }));
  s.plate('card', 0, 130, 680, 720, 4); s.pic('tour', 0, 370, 5, 3);
  s.text(0, 190, t('tourText', k.streak, k.best), 31, INK, 5, { width: 600, max: 4 });
  // A postmark for every town, ten on a card.
  for (let i = 0; i < 10; i++) { const x = ((i % 5) - 2) * 122, y = -10 - Math.floor(i / 5) * 118, a = s.pic(i < k.stage % 10 || (k.stage > 0 && k.stage % 10 === 0) ? 'stamp' : 'starOff', x, y, 5, i < k.stage % 10 || (k.stage > 0 && k.stage % 10 === 0) ? 1.5 : 0.8); a.angle = (i * 37) % 30 - 15; }
  s.print(0, -196, t('tourOn', k.stage + 1), 40, RED, 5, 500);
  s.button(0, -350, 480, 116, t('tourGo'), 5, 'go', () => { const same = k.now?.kind === 'tour' && k.now.n === k.stage && k.now.play; ctx.goto('play', { kind: 'tour', n: k.stage, play: same || tour(k.stage, owned(k), () => ctx.random.next()) }); }, { look: 'primary', size: 44, first: true });
}

/** Twenty-seven roles to put in any order; the solver says at once whether anybody can play it. */
function ownScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx); clear(ctx, 'lobby'); s.pic('lobby', 0, 0, 0); head(ctx, s, k, t('own'), () => ctx.goto('bill', { page: 3 }));
  const marks: ReturnType<Stage['pic']>[][] = []; let said: ReturnType<Stage['text']>['actor'] | null = null, play: Play | null = null;
  const speak = (x: string): void => { said?.kill(); said = s.text(0, -466, x, 28, CREAM, 6, { width: 660, max: 2 }).actor; };
  const faces = ROLES.map((_r, i) => {
    const x = ((i % 6) - 2.5) * 117, y = 456 - Math.floor(i / 6) * 172, on = s.plate('card', x, y, 112, 164, 4), now = s.plate('done', x, y, 112, 164, 4.1); s.pic('role' + i, x - 16, y + 22, 5, 0.72); s.pic('prop' + i, x + 32, y + 46, 5, 0.5); s.print(x, y - 62, ROLE[i][L], 24, INK, 5, 106);
    s.press([on, now], 112, 164, 'role-' + i, () => { const a = k.mine.indexOf(i); if (a >= 0) k.mine.splice(a, 1); else if (k.mine.length < 9) k.mine.push(i); keep(ctx, k); hear(ctx, 'paper', { volume: 0.4 }); show(); }, { first: !i }); return { now: now, x: x, y: y };
  });
  const [go, , ] = s.button(0, -574, 420, 100, t('ownGo'), 5, 'go', () => { if (!play) { hear(ctx, 'nope', { volume: 0.5 }); return; } ctx.goto('play', { kind: 'own', n: k.mine.reduce((a, b) => (a * 29 + b + 1) % 1000003, 0), play: play }); }, { look: 'primary', size: 40 });
  s.plate('dark', 0, -466, 700, 80, 5);
  const show = (): void => {
    for (const m of marks) for (const a of m) a.kill(); marks.length = 0; faces.forEach((f, i) => { const a = k.mine.indexOf(i); f.now.visible = a >= 0; if (a >= 0) marks.push([s.plate('now', f.x + 34, f.y - 14, 42, 42, 6), s.print(f.x + 34, f.y - 14, String(a + 1), 27, RED, 7, 40)]); });
    play = null; if (k.mine.length < 2) { speak(t('ownText')); go.alpha = 0.5; return; }
    const all = PIECES.map((_p, i) => i), three = dress(k.mine, 3, all, 80), way = three && three.flat().length <= 20 ? three : null; go.alpha = way ? 1 : 0.5; if (!way) { speak(t('ownNo')); return; }
    const used = way.flat(), rest = all.filter((p) => !used.includes(p)); play = { roles: k.mine.slice(), hands: 3, least: used.length, way: way, more: rest.filter((_p, i) => i % 3 === 0).slice(0, Math.min(5, 24 - used.length)) }; speak(t('ownYes', used.length));
  };
  show();
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { quiet: 'sfx/quiet.mp3', show: 'sfx/show.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-en.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    walk: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    use: key('Put on, take off', 'Space'), undo: key('One step back', 'KeyZ'), back: key('Menu', 'Escape'), see: key('Next scene', 'Tab'), up: key('Curtain up', 'Enter'), try: key('Press', 'Enter'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' }, bill: { enter: billScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' },
    album: { enter: albumScene, controls: 'none' }, tour: { enter: tourScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' },
  },
});
void FULLH;
