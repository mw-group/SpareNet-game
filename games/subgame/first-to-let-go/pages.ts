// The pages round the kitchen table: title, ten houses, the cupboard, several people, the landlord's list, the wall, the morning after.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK } from './art';
import { clamp, type Item, keep, L, load, Menu, PAPER, pic, RED, rise, text } from './kit';
import type { Ended, PlayData } from './play';
import * as R from './rules';
import { hear } from './sounds';
import { BOT_NAMES, CHORE_NAMES, fill, HOUSE_NAMES, HOUSE_TIPS, SHOP_TEXT, TEXT, TITLE } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, n: number, x = 526): Actor => { pic(ctx, 'plate_s', x, 316, 40, { width: 200, height: 66 }); pic(ctx, 'candy0', x - 56, 316, 41, { width: 68, height: 46 }); return text(ctx, x + 28, 318, String(n), 36, 41, { font: 'num' }); };
const head = (ctx: Ctx, words: string): void => { text(ctx, -606, 314, words, 60, 20, { font: 'sign', align: 'left', width: 800, outline: { color: INK, width: 13 } }); };
const small = { ...PAPER, align: 'left' as const };
const play = (ctx: Ctx, d: PlayData): void => ctx.goto('play', d);
const ground = (ctx: Ctx, k: number): void => { pic(ctx, 'room' + k, 0, 0, 0); ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1300, height: 740, color: INK + '9a' } }); ctx.audio.music('song', { volume: 0.3 }); ctx.platform.mayLeave(true); };
const widthOf = (s: string, size: number): number => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 255 ? 1 : 0.58), 0) * size;

// ───────── Title: they have been sitting there for a while ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), first = !s.seen.includes('lesson'); ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.3 }); pic(ctx, 'room0', 0, 0, 0);
  const folk = ['zhou', 'tim', 'qiao', 'stone'], xs = [-520, -330, 330, 524], who = folk.map((n, i) => ({ n, a: pic(ctx, n, xs[i], 70, 3), pad: pic(ctx, `pad${i}_on`, xs[i], -194, 5), arm: pic(ctx, 'arm_' + n, xs[i], -132, 6), f: '' }));
  pic(ctx, 'jar_back', 0, 34, 8, { width: 330, height: 350 }); pic(ctx, 'jar', 0, 34, 10, { width: 330, height: 350 }); let sweets: Actor[] = [], t = 0, n = 0, gone = -1;
  const [a, b] = TITLE[lang], size = { en: 118, ja: 104, zh: 132 }[lang]; for (const [i, r] of [a, b].entries()) { const q = text(ctx, i ? 40 : -40, 266 - i * (size + 6), r, size, 30, { font: 'sign', color: i ? '#ffd52e' : '#ffffff', outline: { color: INK, width: 24 } }); q.angle = i ? 2 : -2; const to = q.y; q.y += 330; void q.tween({ y: to }, 0.5 + i * 0.12, 'back'); }
  pic(ctx, 'plate', 0, -336, 29, { width: 1180, height: 44 }); text(ctx, 0, -334, TEXT.tagline[lang], 28, 30);
  const items: Item[] = [{ x: 0, y: -186, w: 460, h: 128, size: lang === 'en' ? 42 : 48, image: 'btn_main', label: TEXT.start[lang], pick: first ? () => play(ctx, { house: 0 }) : () => ctx.goto('houses') }, { x: first ? 0 : -172, y: -276, w: 330, h: 84, size: 30, image: 'btn_good', label: TEXT.party[lang], pick: () => ctx.goto('party') }]; if (!first) items.push({ x: 172, y: -276, w: 330, h: 84, size: 30, image: 'btn_side', label: TEXT.wall[lang], pick: () => ctx.goto('wall') });
  const menu = new Menu(ctx, items), face = (i: number, f: string): void => { const w = who[i]; if (w.f === f) return; w.f = f; const m = w.n + (f ? '_' + f : ''); pic(ctx, m, 0, 900, 0).kill(); w.a.setImage(m); };
  loop(ctx, (dt) => { menu.step(dt); t += dt; const k = Math.floor(t / 0.6); if (k !== n && gone < 0) { n = k; if (n <= 13) { const row = Math.floor((n - 1) / 4), c = pic(ctx, 'candy' + ((n * 3) % 5), -100 + ((n - 1) % 4) * 68 + (row % 2) * 10, 170, 9, { width: 76, height: 51 }); c.angle = (n * 47) % 40 - 20; void c.tween({ y: -106 + row * 48 }, 0.22, 'in'); sweets.push(c); } if (n === 5) face(1, 'tell'); if (n === 7) face(0, 'tell'); if (n === 9) face(2, 'tell'); if (n >= 11) { gone = 1 - (Math.floor(t) % 2); who.forEach((_, i) => face(i, i === gone ? 'sigh' : i === 3 ? '' : 'glad')); who[gone].arm.y = -110; for (const c of sweets) void c.tween({ x: xs[gone], y: 40, scaleX: 0.4, scaleY: 0.4 }, 0.4, 'in').then(() => c.kill()); sweets = []; t = 0; n = 0; } } if (gone >= 0 && t > 2.4) { who[gone].arm.y = -132; gone = -1; t = 0; n = 0; who.forEach((_, i) => face(i, '')); } }); rise(ctx);
}

// ───────── Ten houses ─────────

export function enterHouses(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), open = Math.min(10, s.won + 1); let sel = clamp((raw as { at?: number } | undefined)?.at ?? s.won, 0, open - 1); ground(ctx, 2); head(ctx, TEXT.houses[lang]); purse(ctx, s.candy); pic(ctx, 'plate_s', 316, 316, 40, { width: 190, height: 66 }); pic(ctx, 'spoon', 256, 316, 41, { width: 28, height: 54 }); text(ctx, 336, 318, `${s.spoons.filter(Boolean).length}/10`, 34, 41, { font: 'num' });
  const place = (i: number): [number, number] => [-500 + (i % 5) * 250, 172 - Math.floor(i / 5) * 184], items: Item[] = []; for (let i = 0; i < 10; i++) { const [x, y] = place(i), shut = i >= open; pic(ctx, shut ? 'tile_off' : 'tile', x, y, 5, { width: 238, height: 176 }); if (shut) pic(ctx, 'lock', x, y, 7); else { pic(ctx, 'house' + i, x - 34, y + 2, 7, { width: 142, height: 138 }); text(ctx, x + 70, y + 40, String(i + 1), 48, 8, { font: 'num', color: i < s.won ? '#4fb457' : RED, outline: { color: INK, width: 7 } }); pic(ctx, s.spoons[i] ? 'spoon' : 'spoon_off', x + 70, y - 34, 8, { width: 34, height: 66 }); } items.push({ x, y, w: 230, h: 170, stay: true, off: shut, pick: () => { if (shut) return; if (sel === i) play(ctx, { house: i }); else { sel = i; info(); } } }); }
  const ring = pic(ctx, 'tile_on', 0, 0, 6, { width: 252, height: 190 }); pic(ctx, 'sheet_w', -170, -232, 10, { width: 920, height: 236 }); let card: Actor[] = [];
  const info = (): void => { for (const a of card) a.kill(); const [x, y] = place(sel), h = R.HOUSES[sel]; ring.x = x; ring.y = y; card = [text(ctx, -594, -162, HOUSE_NAMES[sel][lang], 42, 12, { ...small, font: 'sign', width: 560 }), text(ctx, -594, -212, HOUSE_TIPS[sel][lang], 26, 12, { ...small, width: 620 }), text(ctx, -594, -260, fill(TEXT.goal, lang, h.goal), 32, 12, { ...small, color: RED, width: 400 }), text(ctx, -594, -304, `${fill(TEXT.spoon, lang, h.spoon)} · ${fill(TEXT.chores, lang, h.list.length)}`, 26, 12, { ...small, width: 640 })]; h.folk.forEach((f, i) => { const xx = 46 + i * 88; card.push(pic(ctx, f, xx + (3 - h.folk.length) * 44, -270, 12, { width: 100, height: 118 })); }); };
  items.push({ x: 454, y: -178, w: 336, h: 120, size: 44, image: 'btn_main', label: TEXT.go[lang], pick: () => play(ctx, { house: sel }) }, { x: 370, y: -298, w: 172, h: 100, size: 28, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 540, y: -298, w: 172, h: 100, size: 28, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop') });
  const menu = new Menu(ctx, items, 10, () => ctx.goto('title')); info(); let was = menu.index; loop(ctx, (dt) => { menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < open && ctx.input.device !== 'touch' && !ctx.input.pointer.down) { sel = was; info(); } } }); rise(ctx);
}

// ───────── The cupboard ─────────

export function enterShop(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), next = raw as PlayData | undefined; ground(ctx, 1); head(ctx, TEXT.shop[lang]); let live: Actor[] = [], menu: Menu | null = null, coins = purse(ctx, 0); const out = (): void => (next ? play(ctx, next) : ctx.goto('houses')), goods = R.SHOP.filter((g) => g.from <= load(ctx).won), later = R.SHOP.find((g) => g.from > load(ctx).won); if (later) { pic(ctx, 'plate', 110, -300, 9, { width: 640, height: 60 }); text(ctx, 110, -298, fill(TEXT.later, lang, later.from), 28, 10); }
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const s = load(ctx), items: Item[] = []; coins.kill(); coins = text(ctx, 554, 318, String(s.candy), 36, 41, { font: 'num' });
    goods.forEach((g, i) => { const y = 172 - i * 160, have = s.gear[g.id], price = g.prices[have]; live.push(pic(ctx, 'sheet_w', 0, y, 5, { width: 1190, height: 158 }), pic(ctx, 'icon_' + g.id, -500, y + 2, 6, { width: 116, height: 116 }), text(ctx, -416, y + 28, SHOP_TEXT[g.id].name[lang], 40, 6, { ...small, font: 'sign', width: 420 }), text(ctx, -416, y - 28, SHOP_TEXT[g.id].tip[lang], 27, 6, { ...small, width: 680 })); for (let k = 0; k < g.prices.length; k++) { const p = pic(ctx, 'pip', 60 + k * 40, y + 30, 6, { width: 34, height: 38 }); p.alpha = k < have ? 1 : 0.22; live.push(p); }
      if (price) live.push(pic(ctx, 'candy1', 380, y + 3, 63, { width: 62, height: 42 })); items.push({ x: 436, y, w: 262, h: 114, size: 38, image: 'btn_good', label: price ? '   ' + price : TEXT.full[lang], off: !price || s.candy < price, stay: true, pick: () => { const q = load(ctx); if (!price || q.candy < price) return; q.candy -= price; q.gear[g.id]++; keep(ctx, q); hear(ctx, 'buy'); ctx.platform.event('buy', { what: g.id, step: q.gear[g.id] }); draw(menu!.index); } }); });
    items.push({ x: -440, y: -300, w: 300, h: 108, size: 32, image: next ? 'btn_main' : 'btn_side', label: next ? TEXT.go[lang] : TEXT.back[lang], pick: out }); menu = new Menu(ctx, items, clamp(index, 0, items.length - 1), out);
  };
  draw(0); loop(ctx, (dt) => menu?.step(dt)); rise(ctx);
}

// ───────── Several people ─────────

export function enterParty(ctx: Ctx): void {
  const lang = L(ctx); ground(ctx, 0); head(ctx, TEXT.party[lang]); let live: Actor[] = [], menu: Menu | null = null; const extra = load(ctx).won >= 10;
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const s = load(ctx), put = (f: (q: typeof s) => void) => (): void => { const q = load(ctx); f(q); keep(ctx, q); draw(menu!.index); }, items: Item[] = [], start = (d: Partial<PlayData>): void => play(ctx, { people: s.people, secret: s.secret, blind: s.blind && extra, ...d });
    live.push(text(ctx, -460, 208, TEXT.people[lang], 36, 10, { outline: { color: INK, width: 8 } })); for (let n = 2; n <= 6; n++) items.push({ x: -250 + (n - 2) * 150, y: 206, w: 136, h: 108, size: 48, image: n === s.people ? 'btn_main' : 'btn_side', label: String(n), stay: true, pick: put((q) => { q.people = n; }) });
    for (let i = 0; i < s.people; i++) live.push(pic(ctx, 'p' + i, -500 + i * 200, 70, 6, { width: 140, height: 165 }));
    const row = (yy: number, label: string, on: boolean, tip: string, pick: () => void, off = false): void => { items.push({ x: -420, y: yy, w: 360, h: 104, size: 30, image: on ? 'btn_good' : 'btn_side', label, stay: true, off, pick }); live.push(pic(ctx, 'plate', 200, yy, 5, { width: 830, height: 84 }), text(ctx, 200, yy + 2, off ? TEXT.after[lang] : tip, 25, 6, { width: 780 })); };
    row(-66, s.secret ? TEXT.secret[lang] : TEXT.open[lang], s.secret, s.secret ? TEXT.secretTip[lang] : TEXT.openTip[lang], put((q) => { q.secret = !q.secret; })); if (extra) { row(-168, TEXT.blind[lang], s.blind, TEXT.blindTip[lang], put((q) => { q.blind = !q.blind; })); items.push({ x: 60, y: -286, w: 330, h: 112, size: 30, image: 'btn_good', label: TEXT.lord[lang], pick: () => ctx.goto('list') }); } else { live.push(pic(ctx, 'plate', 0, -168, 5, { width: 1230, height: 84 }), text(ctx, 0, -166, TEXT.keys[lang], 25, 6, { width: 1190 })); }
    items.push({ x: 430, y: -286, w: 380, h: 126, size: 44, image: 'btn_main', label: TEXT.go[lang], pick: () => start({}) }, { x: -440, y: -286, w: 280, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }); menu = new Menu(ctx, items, index < 0 ? items.length - 2 : clamp(index, 0, items.length - 1), () => ctx.goto('title'));
  };
  draw(-1); loop(ctx, (dt) => menu?.step(dt)); rise(ctx);
}

/** The landlord writes the list of the night: any chores in any order, six to fourteen of them. */
export function enterList(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), list: R.Chore[] = []; ground(ctx, 1); head(ctx, TEXT.lord[lang]); pic(ctx, 'plate', 0, 238, 5, { width: 1230, height: 66 }); text(ctx, 0, 240, TEXT.lordTip[lang], 26, 6, { width: 1190 }); const items: Item[] = R.CHORES.map((z, i) => ({ x: -500 + (i % 6) * 200, y: 128 - Math.floor(i / 6) * 160, w: 190, h: 152, image: 'tile', stay: true, pick: () => { if (list.length < 14) { list.push(z); show(); } } }));
  R.CHORES.forEach((z, i) => { const { x, y } = items[i]; pic(ctx, 'do_' + z, x, y + 16, 62, { width: 88, height: 81 }); text(ctx, x, y - 50, CHORE_NAMES[z][lang], widthOf(CHORE_NAMES[z][lang], 25) > 172 ? 22 : 25, 62, { ...PAPER, width: 186 }); for (let k = 0; k < R.DREAD[z][1]; k++) pic(ctx, 'pip', x + 74, y + 48 - k * 22, 62, { width: 20, height: 23 }); });
  let live: Actor[] = []; const show = (): void => { for (const a of live) a.kill(); live = list.length ? list.flatMap((z, k) => { const x = -590 + k * 84; return [pic(ctx, 'note', x + 6, -168, 10, { width: 84, height: 92 }), pic(ctx, 'do_' + z, x + 5, -170, 11, { width: 58, height: 53 })]; }) : [pic(ctx, 'plate', 0, -168, 10, { width: 760, height: 60 }), text(ctx, 0, -166, TEXT.list[lang], 28, 11)]; }; show();
  items.push({ x: 410, y: -290, w: 380, h: 116, size: 36, image: 'btn_main', label: TEXT.ready[lang], stay: true, pick: () => { if (list.length < 6) { hear(ctx, 'nope'); return; } play(ctx, { people: s.people, secret: s.secret, blind: s.blind, list, lord: true }); } }, { x: 40, y: -290, w: 300, h: 106, size: 30, image: 'btn_good', label: TEXT.wipe[lang], stay: true, pick: () => { list.pop(); show(); } }, { x: -440, y: -290, w: 280, h: 106, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('party') }); const menu = new Menu(ctx, items, 0, () => ctx.goto('party')); const ring = pic(ctx, 'tile_on', 0, 0, 63, { width: 206, height: 168 }); loop(ctx, (dt) => { menu.step(dt); ring.visible = menu.index < 12; const it = menu.item; if (it) { ring.x = it.x; ring.y = it.y; } }); rise(ctx);
}

/** Spoons and proud faces hang here. */
export function enterWall(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx); pic(ctx, 'room0', 0, 0, 0); ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1300, height: 740, color: INK + '66' } }); ctx.audio.music('song', { volume: 0.3 }); ctx.platform.mayLeave(true); head(ctx, TEXT.wall[lang]); for (let i = 0; i < 10; i++) { const x = -540 + i * 120; pic(ctx, s.spoons[i] ? 'spoon' : 'spoon_off', x, 176, 5, { width: 66, height: 128 }); text(ctx, x, 92, String(i + 1), 26, 6, { font: 'num', outline: { color: INK, width: 6 } }); }
  R.CHORES.forEach((z, i) => { const x = -510 + (i % 6) * 204, y = -20 - Math.floor(i / 6) * 150, on = s.proud.includes(z); pic(ctx, on ? 'tile' : 'tile_off', x, y, 5, { width: 194, height: 144 }); const a = pic(ctx, 'do_' + z, x, y, 6, { width: 104, height: 95 }); a.alpha = on ? 1 : 0.35; if (on) pic(ctx, 'proud', x, y + 8, 7, { width: 76, height: 38 }); });
  pic(ctx, 'plate', 170, -300, 9, { width: 880, height: 62 }); text(ctx, 170, -298, fill(TEXT.proudTip, lang, R.PROUD), 25, 10, { width: 860 }); const menu = new Menu(ctx, [{ x: -450, y: -300, w: 280, h: 106, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }], 0, () => ctx.goto('title')); loop(ctx, (dt) => menu.step(dt)); rise(ctx);
}

// ───────── The morning after ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, y = e.night, lang = L(ctx), s = load(ctx), solo = e.house !== undefined, h = e.house ?? 0, H = R.HOUSES[h], end = solo && e.first && h === 9; ground(ctx, e.won ? 0 : 2); ctx.platform.ads.break?.();
  const look = (i: number): string => (y.bot[i] ? (y.bot[i] as string) : 'p' + i), name = (i: number): string => (y.bot[i] ? BOT_NAMES[y.bot[i] as R.Bot][lang] : solo ? '' : fill(TEXT.player, lang, i + 1)), order = y.score.map((v, i) => ({ v, i })).sort((a, b) => b.v - a.v), title = solo ? (e.won ? TEXT.won[lang] : TEXT.lost[lang]) : fill(TEXT.sleeps, lang, name(order[0].i));
  text(ctx, 0, 300, title, lang === 'en' ? 56 : 62, 20, { font: 'sign', outline: { color: INK, width: 15 } }); hear(ctx, e.won ? 'won' : 'lost');
  // Who did what, chore by chore.
  pic(ctx, 'sheet_w', 0, 138, 5, { width: 1230, height: 236 }); text(ctx, 0, 222, TEXT.who[lang], 27, 6, PAPER); const step = Math.min(110, 1170 / y.list.length); y.list.forEach((z, k) => { const x = (k - (y.list.length - 1) / 2) * step, l = y.log.find((q) => q.chore === k), kk = Math.min(1, step / 100); pic(ctx, 'do_' + z, x, 170, 6, { width: 72 * kk, height: 66 * kk }); if (!l) return; if (l.who < 0) { text(ctx, x, 104, '×', 44, 6, { font: 'num', color: RED }); return; } pic(ctx, look(l.who) + (l.gain < 0 ? '_sigh' : '_glad'), x, 104, 6, { width: 76 * kk, height: 90 * kk }); text(ctx, x, 48, String(l.price), 26, 7, { font: 'num', color: l.gain < 0 ? RED : '#2d8648' }); });
  if (end) { pic(ctx, 'card', 0, -108, 10, { width: 1100, height: 210 }); [TEXT.end1, TEXT.end2, TEXT.end3].forEach((t, i) => text(ctx, 0, -50 - i * 54, t[lang], 30, 11, { ...PAPER, width: 1040 })); }
  else if (solo) {
    pic(ctx, 'card', -230, -108, 10, { width: 640, height: 200 }); pic(ctx, e.won ? 'p0_glad' : 'p0_sigh', -460, -104, 11, { width: 150, height: 177 }); text(ctx, -350, -66, TEXT.score[lang], 32, 11, { ...small, width: 220 }); text(ctx, -22, -64, `${y.score[0] + R.START}/${H.goal}`, 56, 11, { font: 'num', color: e.won ? '#2d8648' : RED, align: 'right', width: 260 }); text(ctx, -350, -146, TEXT.gained[lang], 30, 11, { ...small, width: 260 }); text(ctx, -22, -144, '+' + e.pay, 48, 11, { font: 'num', color: RED, align: 'right', width: 200 });
    pic(ctx, 'card', 370, -108, 10, { width: 480, height: 200 }); if (e.spoon) { const g = pic(ctx, 'spoon', 230, -106, 12, { width: 84, height: 164 }); g.angle = 16; g.scaleX = g.scaleY = 2.4; g.alpha = 0; ctx.time.after(0.7, () => { hear(ctx, 'spoon'); void g.tween({ scaleX: 1, scaleY: 1, alpha: 1 }, 0.3, 'in'); }); text(ctx, 420, -106, TEXT.spoonGot[lang], 34, 12, { ...PAPER, font: 'sign', width: 300 }); } else if (e.proud.length) { pic(ctx, 'do_' + e.proud[0], 230, -106, 12, { width: 110, height: 100 }); pic(ctx, 'proud', 230, -98, 13); text(ctx, 420, -106, TEXT.proudNew[lang], 30, 12, { ...PAPER, width: 280 }); } else { pic(ctx, 'spoon_off', 230, -106, 12, { width: 70, height: 136 }); text(ctx, 420, -106, fill(TEXT.spoon, lang, H.spoon), 30, 12, { ...PAPER, width: 290 }); }
  } else {
    const st = Math.min(230, 1180 / y.n); order.forEach(({ v, i }, k) => { const x = (k - (y.n - 1) / 2) * st; pic(ctx, 'tile', x, -112, 9, { width: st - 6, height: 206 }); pic(ctx, look(i) + (k ? '' : '_glad'), x, -86, 10, { width: 124, height: 147 }); text(ctx, x, -180, String(v), 50, 11, { font: 'num', color: v < 0 ? RED : '#2d8648', outline: { color: INK, width: 7 } }); if (!k) { const c = pic(ctx, 'crown', x, 200, 12); void c.tween({ y: 2 }, 0.8, 'bounce'); } });
    if (e.lord) { const n = -y.score.reduce((a, b) => a + b, 0); pic(ctx, 'plate', 0, 264, 21, { width: 560, height: 52 }).y = 252; text(ctx, 0, 254, fill(TEXT.earned, lang, n), 28, 22); }
  }
  const able = R.SHOP.some((g) => g.from <= s.won && s.gear[g.id] < g.prices.length && s.candy >= g.prices[s.gear[g.id]]), base: PlayData = { house: e.house, people: e.people, list: e.lord ? e.list : undefined, secret: e.secret, blind: e.blind, lord: e.lord }, next: PlayData = solo ? { house: e.won ? Math.min(9, h + 1) : h } : base;
  const items: Item[] = solo ? [{ x: 0, y: -290, w: 360, h: 124, size: 38, image: 'btn_main', label: e.won && h < 9 ? TEXT.next[lang] : TEXT.again[lang], pick: () => play(ctx, next) }, { x: 340, y: -290, w: 280, h: 108, size: 30, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop', next) }, { x: -340, y: -290, w: 280, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('houses', { at: next.house }) }] : [{ x: 170, y: -290, w: 360, h: 124, size: 38, image: 'btn_main', label: TEXT.again[lang], pick: () => play(ctx, next) }, { x: -190, y: -290, w: 280, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('party') }];
  const menu = new Menu(ctx, items, able && solo && !end ? 1 : 0); loop(ctx, (dt) => menu.step(dt)); rise(ctx);
}
