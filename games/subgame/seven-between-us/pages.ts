// The pages between the streets: title, fourteen towns, the shop, the wall of hats, hat day, the reckoning.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK, ready } from './art';
import { clamp, CREAM, doll, EDGE, helpLine, inUse, type Item, keep, L, load, Menu, PAPER, pic, RED, rise, text, WALL } from './kit';
import type { Ended, PlayData } from './play';
import { hatsOf, type Kind, KINDS as ALL, type Odd, PARTS } from './rules';
import { hear } from './sounds';
import { TOWNS } from './towns';
import { fill, KINDS, ODDS, PARTS_TEXT, TEXT, TOWN_NAMES, TOWN_TIPS } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, n: number): Actor => { pic(ctx, 'plate_s', 540, 318, 40, { width: 172, height: 60 }); pic(ctx, 'coin', 484, 318, 41); return text(ctx, 556, 321, String(n), 34, 41, { font: 'num' }); };
const back = (ctx: Ctx): void => { pic(ctx, 'street', 0, 0, 0); ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1300, height: 740, color: INK + '99' } }); };
const head = (ctx: Ctx, words: string): void => { text(ctx, -606, 320, words, 54, 20, { font: 'sign', align: 'left', width: 700, outline: { color: INK, width: 12 } }); };
const small = { ...PAPER, align: 'left' as const };
/** The next street she would play. */
const go = (ctx: Ctx, d: PlayData): void => ctx.goto('play', d);

// ───────── Title ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), saved = load(ctx), first = saved.won === 0 && !saved.seen.includes('lesson'), hats = hatsOf(inUse(saved)); ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.34 }); pic(ctx, 'street', 0, 0, 0);
  // Seven letters' worth of hats: the title swings on a board over the street.
  const rows = { en: ['SEVEN', 'BETWEEN US'], ja: ['弾はぜんぶで', '七つ'], zh: ['一共只有', '七颗'] }[lang], sizes = { en: [100, 76], ja: [84, 124], zh: [88, 136] }[lang];
  rows.forEach((r, i) => { const t = text(ctx, 0, (lang === 'en' ? 286 : 300) - i * (lang === 'en' ? 104 : 114), r, sizes[i], 20, { font: 'sign', color: i ? '#ff5a48' : '#ffd76a', outline: { color: INK, width: 18 } }), y = t.y; t.y += 260; void t.tween({ y }, 0.45 + i * 0.12, 'back'); });
  pic(ctx, 'plate', 0, 66, 18, { width: 920, height: 60 }); text(ctx, 0, 69, TEXT.tagline[lang], lang === 'zh' ? 28 : 30, 19);
  const me = doll(ctx, 'me', -530, -190, 12, hats, 2, 's0', saved.wear), foe = doll(ctx, 'quick', 530, -190, 12, 1, 2, 's0'); for (const a of foe) a.scaleX = -1; void me;
  const gun = pic(ctx, 'gun_full', -446, -212, 13, { width: 128, height: 64 }), cork = pic(ctx, 'cork', 0, 0, 14, { width: 88, height: 88 }), hat = foe[2]; let t = 0, shot = false; const hx = hat.x, hy = hat.y;
  for (const [x, y] of [[-560, -300], [-300, -318], [-250, -236], [250, -300], [318, -238], [560, -318]]) pic(ctx, 'cork', x, y, 11);
  const items: Item[] = [{ x: 0, y: -118, w: 420, h: 126, size: 50, image: 'btn_main', label: TEXT.start[lang], pick: first ? () => go(ctx, { town: 0, street: 0 }) : () => ctx.goto('map') }];
  if (!first) items.push({ x: -150, y: -244, w: 280, h: 96, image: 'btn_side', label: TEXT.wall[lang], pick: () => ctx.goto('wall') }, { x: 150, y: -244, w: 280, h: 96, image: 'btn_side', label: TEXT.fair[lang], off: saved.won < 14, pick: () => ctx.goto('fair') });
  helpLine(ctx, 0, -328, { keys: TEXT.keys[lang], pad: TEXT.pad[lang], touch: TEXT.touch[lang] }); const menu = new Menu(ctx, items);
  loop(ctx, (dt) => { menu.step(dt); t += dt; const f = (t % 5) - 1.6, k = clamp(f / 0.6, 0, 1); cork.visible = f > 0 && f < 1.7; cork.x = f < 0.6 ? -380 + k * 860 : 480 - Math.min(1, (f - 0.6) / 0.7) * 90; cork.y = f < 0.6 ? -206 + k * 90 : -116 - Math.min(1, (f - 0.6) / 0.7) ** 2 * 160; cork.angle = -t * 200; if (f < 0 !== shot) { shot = f < 0; gun.setImage(shot ? 'gun_full' : 'gun'); } const u = clamp((f - 0.6) / 1.1, 0, 1), down = clamp((f - 2.6) / 0.5, 0, 1); hat.x = hx; hat.y = hy + (f > 0.6 ? Math.sin(Math.min(1, u) * Math.PI * 0.5) * 150 * (1 - down) : 0); hat.angle = f > 0.6 ? u * 360 : 0; });
  rise(ctx);
}

// ───────── Fourteen towns ─────────

export function enterMap(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), saved = load(ctx), open = Math.min(14, saved.won + 1); let sel = clamp((raw as { at?: number } | undefined)?.at ?? saved.won, 0, open - 1); ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.3 }); back(ctx); head(ctx, TEXT.map[lang]); purse(ctx, saved.coins);
  pic(ctx, 'plate_s', 340, 318, 40, { width: 190, height: 60 }); pic(ctx, 'medal', 278, 320, 41, { width: 45, height: 54 }); text(ctx, 362, 321, `${saved.donkeys.filter(Boolean).length}/14`, 30, 41, { font: 'num' });
  const at = (i: number): [number, number] => [-528 + (i % 7) * 176, 176 - Math.floor(i / 7) * 226], items: Item[] = [], star: (Kind | '')[] = TOWNS.map((t) => t.fresh ?? '');
  for (let i = 0; i < 14; i++) {
    const [x, y] = at(i), shut = i >= open; pic(ctx, shut ? 'poster_shut' : 'poster', x, y, 5, { width: 164, height: 212 });
    if (shut) pic(ctx, 'lock', x, y, 7); else { text(ctx, x, y + 74, String(i + 1), 34, 7, { font: 'num', color: RED }); const k = star[i] || (i % 2 ? 'quick' : 'folk'); doll(ctx, k, x, y - 26, 7, 1, 1.2); if (i < saved.won) pic(ctx, saved.donkeys[i] ? 'medal' : 'medal_off', x + 52, y + 74, 8, { width: 45, height: 54 }); }
    items.push({ x, y, w: 164, h: 212, stay: true, off: shut, pick: () => { if (shut) return; if (sel === i) go(ctx, { town: i, street: 0 }); else { sel = i; info(); } } });
  }
  const frame = pic(ctx, 'poster_on', 0, 0, 6, { width: 172, height: 222 }); pic(ctx, 'sheet_s', -206, -244, 10, { width: 830, height: 184 }); let card: Actor[] = [];
  const info = (): void => { for (const a of card) a.kill(); const [x, y] = at(sel); frame.x = x; frame.y = y; card = [text(ctx, -590, -198, `${sel + 1}  ${TOWN_NAMES[sel][lang]}`, 42, 12, { ...small, font: 'sign', width: 720 }), text(ctx, -590, -252, TOWN_TIPS[sel][lang], 28, 12, { ...small, width: 780 }), text(ctx, -590, -300, saved.donkeys[sel] ? TEXT.clean[lang] : TEXT.notClean[lang], 26, 12, { ...small, color: '#8a5f3a', width: 780 })]; };
  items.push({ x: 424, y: -196, w: 380, h: 104, size: 40, image: 'btn_main', label: TEXT.go[lang], pick: () => go(ctx, { town: sel, street: 0 }) }, { x: 326, y: -302, w: 184, h: 88, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 522, y: -302, w: 184, h: 88, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop') });
  const menu = new Menu(ctx, items, 14, () => ctx.goto('title')); info(); let was = menu.index; loop(ctx, (dt) => { menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < open && ctx.input.device !== 'touch' && !ctx.input.pointer.down) { sel = was; info(); } } }); rise(ctx);
}

// ───────── The shop with its mirror ─────────

export function enterShop(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), next = raw as PlayData | undefined; ctx.platform.mayLeave(true); back(ctx); head(ctx, TEXT.shop[lang]); let live: Actor[] = [], menu: Menu | null = null, coins = purse(ctx, 0), clock = 0; const goods = PARTS.filter((p) => p.from <= load(ctx).won), out = (): void => (next ? go(ctx, next) : ctx.goto('map'));
  pic(ctx, 'mirror_glass', -466, -30, 5, { width: 320, height: 448 }); const later = PARTS.find((p) => p.from > load(ctx).won); if (later) { pic(ctx, 'plate', 130, -318, 9, { width: 640, height: 56 }); text(ctx, 130, -315, fill(TEXT.later, lang, later.from), 26, 10); }
  let me: Actor[] = [];
  const draw = (index: number): void => {
    for (const a of [...live, ...me]) a.kill(); live = []; menu?.remove(); const s = load(ctx), g = inUse(s), items: Item[] = []; coins.kill(); coins = text(ctx, 556, 321, String(s.coins), 34, 41, { font: 'num' }); me = doll(ctx, 'me', -466, -130, 7, hatsOf(g), 1.7, 'd0', s.wear);
    for (let i = 0; i < 2 + g.pocket; i++) me.push(pic(ctx, 'cork', -466 + (i - (1 + g.pocket) / 2) * 50, -226, 8));
    goods.forEach((p, i) => {
      const y = 214 - i * 104, have = s.gear[p.id], price = p.prices[have], off = s.off.includes(p.id); live.push(pic(ctx, 'sheet_s', 164, y, 5, { width: 880, height: 98 }), pic(ctx, 'part_' + p.id, -216, y + 2, 6), text(ctx, -156, y + 22, PARTS_TEXT[p.id].name[lang], lang === 'en' ? 22 : 30, 6, { ...small, font: 'sign', width: 330 }), text(ctx, -156, y - 22, PARTS_TEXT[p.id].tip[lang], 25, 6, { ...small, width: 440 }));
      for (let k = 0; k < p.prices.length; k++) live.push(pic(ctx, k < have ? 'cork' : 'cork_off', 160 + k * 42, y + 24, 6)); if (have) items.push({ x: 334, y: y + 2, w: 116, h: 76, size: 24, image: 'btn_side', label: off ? TEXT.put[lang] : TEXT.off[lang], stay: true, pick: () => { const q = load(ctx); q.off = off ? q.off.filter((k) => k !== p.id) : [...q.off, p.id]; keep(ctx, q); draw(menu!.index); } });
      items.push(price ? { x: 496, y: y + 2, w: 188, h: 82, size: 30, image: 'btn_good', label: fill(TEXT.buy, lang, price), off: s.coins < price, stay: true, pick: () => { const q = load(ctx); if (q.coins < price) return; q.coins -= price; q.gear[p.id]++; q.off = q.off.filter((k) => k !== p.id); keep(ctx, q); hear(ctx, 'buy'); ctx.platform.event('buy', { what: p.id, step: q.gear[p.id] }); draw(menu!.index); for (const a of me.slice(2)) { const y0 = a.y; a.y += 40; void a.tween({ y: y0 }, 0.3, 'back'); } } } : { x: 496, y: y + 2, w: 188, h: 82, size: 26, image: 'btn_good', label: TEXT.full[lang], off: true, stay: true, pick: () => {} });
    });
    items.push({ x: -466, y: -316, w: 300, h: 76, image: next ? 'btn_main' : 'btn_side', label: next ? TEXT.go[lang] : TEXT.back[lang], pick: out }); menu = new Menu(ctx, items, clamp(index, 0, items.length - 1), out);
  };
  const s = load(ctx); draw(Math.max(0, goods.findIndex((p) => s.gear[p.id] < p.prices.length && s.coins >= p.prices[s.gear[p.id]]))); loop(ctx, (dt) => { clock += dt; menu?.step(dt); }); rise(ctx);
}

// ───────── The wall of hats ─────────

export function enterWall(ctx: Ctx): void {
  const lang = L(ctx); ctx.platform.mayLeave(true); back(ctx); head(ctx, TEXT.wall[lang]); let live: Actor[] = [], menu: Menu | null = null; const list: ('me' | Kind)[] = ['me', ...ALL]; pic(ctx, 'plate', 0, -224, 9, { width: 900, height: 60 }); text(ctx, 0, -221, TEXT.wallTip[lang], 28, 10);
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const s = load(ctx), items: Item[] = list.map((k, i) => {
      const x = -496 + (i % 5) * 248, y = 160 - Math.floor(i / 5) * 226, n = k === 'me' ? WALL : s.hats[k], own = n >= WALL, on = s.wear === k; live.push(pic(ctx, on ? 'poster_on' : 'poster', x, y, 5, { width: 232, height: 212 })); const h = pic(ctx, 'hat_' + k, x, y + 34, 6, { width: 144, height: 80 }); if (!own) h.alpha = 0.35; live.push(h, text(ctx, x, y - 32, k === 'me' ? { en: 'Qiqi', ja: '七七', zh: '七七' }[lang] : KINDS[k][lang], 26, 6, { ...PAPER, width: 220 }), text(ctx, x, y - 72, own ? (on ? TEXT.worn[lang] : TEXT.wear[lang]) : fill(TEXT.need, lang, n), 26, 6, { color: own ? '#2f7a4a' : '#8a5f3a', font: own ? 'body' : 'num' }));
      return { x, y, w: 232, h: 212, stay: true, off: !own, pick: () => { if (!own) return; const q = load(ctx); q.wear = k; keep(ctx, q); hear(ctx, 'boing', 0.6); draw(i); } };
    });
    items.push({ x: 0, y: -304, w: 280, h: 92, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }); menu = new Menu(ctx, items, index, () => ctx.goto('title'));
  };
  draw(10); const mark = pic(ctx, 'aim', 0, 0, 12, { width: 230, height: 210 }); loop(ctx, (dt) => { menu?.step(dt); const it = menu?.item; mark.visible = !!it && !it.image && ctx.input.device !== 'touch'; if (it) { mark.x = it.x; mark.y = it.y; } }); rise(ctx);
}

// ───────── Hat day and four odd streets ─────────

export function enterFair(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx); ctx.platform.mayLeave(true); back(ctx); head(ctx, TEXT.fair[lang]); purse(ctx, s.coins); pic(ctx, 'sheet_t', -330, -10, 5, { width: 560, height: 560 }); doll(ctx, 'me', -330, 34, 7, hatsOf(inUse(s)), 1.2, 'd0', s.wear); text(ctx, -330, -58, TEXT.fairTip[lang], 27, 7, { ...PAPER, width: 480 }); text(ctx, -330, -122, fill(TEXT.best, lang, s.best), 36, 7, { font: 'sign', color: RED });
  const items: Item[] = [{ x: -330, y: -212, w: 400, h: 108, size: 38, image: 'btn_main', label: TEXT.go[lang], pick: () => go(ctx, { town: -1, street: 0, fair: true }) }]; pic(ctx, 'plate', 300, 244, 9, { width: 600, height: 56 }); text(ctx, 300, 247, TEXT.oddTip[lang], 26, 10);
  (['three', 'five', 'quick', 'catch'] as Odd[]).forEach((o, i) => { const y = 156 - i * 104; items.push({ x: 300, y, w: 600, h: 94, size: 30, image: 'btn_good', label: ODDS[o][lang], pick: () => go(ctx, { town: -1, street: 0, odd: o }) }); if (s.odd.includes(o)) pic(ctx, 'mark', 556, y + 4, 62); });
  items.push({ x: 150, y: -290, w: 280, h: 92, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 450, y: -290, w: 280, h: 92, image: 'btn_side', label: TEXT.rank[lang], stay: true, pick: () => ctx.platform.rank.show() }); const menu = new Menu(ctx, items, 0, () => ctx.goto('title')); loop(ctx, (dt) => menu.step(dt)); rise(ctx);
}

// ───────── The reckoning ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, lang = L(ctx), s = load(ctx), special = !!e.fair || !!e.odd, end = !special && e.first && e.town === 13; ctx.platform.mayLeave(true); ctx.platform.ads.break?.(); back(ctx); ready(ctx, ['coin']); if (end) ctx.audio.music('song', { volume: 0.34 });
  text(ctx, 0, 300, e.fair ? TEXT.fair[lang] : e.odd ? ODDS[e.odd][lang] : TOWN_NAMES[e.town][lang], 60, 20, { font: 'sign', outline: { color: INK, width: 14 } }); pic(ctx, 'sheet', 0, 16, 5, { width: 1000, height: 480 });
  // All the hats of the town in a heap: one can see what one did.
  const heap: string[] = []; for (const [k, n] of Object.entries(e.sum ?? {})) for (let i = 0; i < (n ?? 0); i++) heap.push(k); heap.sort((a, b) => (a.charCodeAt(1) * 7 + a.length) % 5 - ((b.charCodeAt(1) * 7 + b.length) % 5)); const shown = heap.slice(0, 66); let i = 0; for (let row = 0; i < shown.length; row++) { const n = Math.max(1, 11 - row); for (let k = 0; k < n && i < shown.length; k++, i++) { const x = -270 + (k - (n - 1) / 2) * 36, y = -156 + row * 24, a = pic(ctx, 'hat_' + shown[i], x, y + 420, 6 + row * 0.1 + k * 0.01); void ctx.time.after(0.3 + i * 0.018, () => void a.tween({ y }, 0.28, 'in')); } }
  if (e.fair || e.odd) doll(ctx, 'me', -270, -70, 7, hatsOf(inUse(s)), 1.6, 'd0', s.wear);
  const row = (y: number, name: string, value: string): void => { text(ctx, 20, y, name, 30, 7, { ...small, width: 330 }); text(ctx, 440, y, value, 36, 7, { ...PAPER, font: 'num', align: 'right', width: 150 }); };
  if (end) [TEXT.end1, TEXT.end2, TEXT.end3].forEach((t, k) => text(ctx, 230, 170 - k * 92, t[lang], 28, 7, { ...PAPER, width: 470 }));
  else { row(178, TEXT.hats[lang], String(e.down)); if (!e.fair) row(120, special ? TEXT.town[lang] : TEXT.streets[lang], '+' + (special ? e.pay : e.pay + (e.town * 3 + 15) * 2)); }
  if (e.fair) text(ctx, 230, 90, e.record ? TEXT.record[lang] : fill(TEXT.best, lang, s.best), 38, 7, { font: 'sign', color: RED });
  if (!special) { const y = end ? -92 : 30; pic(ctx, e.clean ? 'medal' : 'medal_off', 66, y, 7, { width: 75, height: 90 }); text(ctx, 118, y, e.clean ? TEXT.clean[lang] : TEXT.notClean[lang], 26, 7, { ...small, width: 340 }); if (e.badge) ctx.time.after(0.9, () => hear(ctx, 'badge')); }
  pic(ctx, 'coin', 60, -166, 7); text(ctx, 104, -164, TEXT.sum[lang], 30, 7, { ...small, width: 200 }); text(ctx, 440, -164, String(s.coins), 40, 7, { ...PAPER, font: 'num', align: 'right', width: 200, color: RED });
  const next: PlayData = { town: Math.min(13, e.town + 1), street: 0 }, able = PARTS.some((p) => p.from <= s.won && s.gear[p.id] < p.prices.length && s.coins >= p.prices[s.gear[p.id]]);
  const items: Item[] = special ? [{ x: -170, y: -290, w: 320, h: 108, size: 34, image: 'btn_main', label: TEXT.once[lang], pick: () => go(ctx, { town: -1, street: 0, odd: e.odd, fair: e.fair }) }, { x: 170, y: -290, w: 320, h: 108, size: 34, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('fair') }]
    : end ? [{ x: -170, y: -290, w: 320, h: 108, size: 34, image: 'btn_main', label: TEXT.fair[lang], pick: () => ctx.goto('fair') }, { x: 170, y: -290, w: 320, h: 108, size: 34, image: 'btn_side', label: TEXT.map[lang], pick: () => ctx.goto('map') }]
      : [{ x: 0, y: -290, w: 360, h: 108, size: 36, image: 'btn_main', label: e.town < 13 ? TEXT.next[lang] : TEXT.map[lang], pick: () => (e.town < 13 ? go(ctx, next) : ctx.goto('map')) }, { x: 330, y: -290, w: 270, h: 100, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop', e.town < 13 ? next : undefined) }, { x: -330, y: -290, w: 270, h: 100, image: 'btn_side', label: TEXT.map[lang], pick: () => ctx.goto('map', { at: next.town }) }];
  const menu = new Menu(ctx, items, able && !special && !end ? 1 : 0); loop(ctx, (dt) => menu.step(dt)); rise(ctx); void CREAM; void EDGE;
}
