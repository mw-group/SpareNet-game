// The pages round the rail: title, ten days, haberdashery, sample book, shop window, what the day brought.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clamp, type Item, keep, L, load, Menu, PAPER, pic, RED, rise, text } from './kit';
import type { Ended, PlayData } from './play';
import * as R from './rules';
import { hear } from './sounds';
import { CUTS, fill, GOODS, TEXT, TITLE } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, n: number): Actor => { pic(ctx, 'plate_s', 520, 316, 40, { width: 210, height: 70 }); pic(ctx, 'spool', 460, 318, 41, { width: 48, height: 52 }); return text(ctx, 540, 320, String(n), 38, 41, { font: 'num', color: '#ffe28a' }); };
const head = (ctx: Ctx, words: string): void => { text(ctx, -606, 314, words, 58, 20, { font: 'sign', align: 'left', width: 860, outline: { color: '#2c1b36', width: 12 } }); };
const small = { ...PAPER, align: 'left' as const };
const play = (ctx: Ctx, d: PlayData): void => ctx.goto('play', d);
const ground = (ctx: Ctx, k: number, dark = 0.55): void => { pic(ctx, 'room' + k, 0, 0, 0); const v = ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1300, height: 740, color: '#1d1126' } }); v.alpha = dark; ctx.audio.music('song', { volume: 0.28 }); ctx.platform.mayLeave(true); };

// ───────── Title: two coats are pushed together, again and again, and somebody walks off in the third ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), first = !s.seen.includes('lesson'), done = s.won >= 10; ground(ctx, 0, 0); pic(ctx, 'rail', 0, 196, 5);
  const [a, b] = TITLE[lang], size = { en: 92, ja: 104, zh: 112 }[lang], title = text(ctx, 0, 286, lang === 'en' ? `${a} ${b}` : a + b, size, 30, { font: 'sign', color: '#ffe28a', outline: { color: '#2c1b36', width: 22 } }); title.scaleX = title.scaleY = 0.6; void title.tween({ scaleX: 1, scaleY: 1 }, 0.5, 'back');
  pic(ctx, 'plate', 0, -336, 29, { width: 1120, height: 46 }); text(ctx, 0, -334, TEXT.tagline[lang], 28, 30);
  const boss = [pic(ctx, 'boss_body', -520, -196, 8), pic(ctx, 'boss', -520, -84, 9)]; void boss; const boyB = pic(ctx, 'boy_body', 530, -196, 8), boy = pic(ctx, 'boy', 530, -84, 9); void boyB; void boy;
  const pairs: [string, string][] = [['201', '012'], ['318', '032'], ['024', '221'], ['136', '208'], ['210', '324']]; let i = 0, t = 0, L1: Actor | null = null, R1: Actor | null = null, M: Actor | null = null, sewn = false;
  const read = (q: string): R.Coat => ({ id: 0, s: +q[0], c: +q[1], t: parseInt(q[2], 16) }), begin = (): void => { L1?.kill(); R1?.kill(); M?.kill(); M = null; const [p, q] = pairs[i++ % pairs.length]; L1 = pic(ctx, 'c' + p, -900, 100, 10); R1 = pic(ctx, 'c' + q, 900, 100, 10); void L1.tween({ x: -170 }, 0.7, 'out'); void R1.tween({ x: 170 }, 0.7, 'out'); t = 0; sewn = false; };
  begin();
  const items: Item[] = [{ x: 0, y: -130, w: 480, h: 132, size: lang === 'en' ? 42 : 48, image: 'btn_main', label: TEXT.start[lang], pick: first ? () => play(ctx, { day: 0 }) : () => ctx.goto('days') }]; const more: [string, 'btn_good' | 'btn_side', () => void][] = first ? [] : [[TEXT.book[lang], 'btn_side', () => ctx.goto('book')], [TEXT.window[lang], 'btn_side', () => ctx.goto('window')]]; if (done) more.unshift([TEXT.endless[lang], 'btn_good', () => play(ctx, { size: s.size })]); more.forEach(([label, image, pick], k) => items.push({ x: (k - (more.length - 1) / 2) * 336, y: -254, w: 326, h: 104, size: lang === 'en' && label.length > 14 ? 25 : lang === 'ja' && label.length > 7 ? 25 : 32, image, label, pick }));
  const menu = new Menu(ctx, items); loop(ctx, (dt) => { menu.step(dt); t += dt; if (t > 1.3 && L1 && R1 && !sewn) { const k = clamp((t - 1.3) / 0.5, 0, 1); L1.x = -170 + 130 * k; R1.x = 170 - 130 * k; if (k === 1) { sewn = true; const [p, q] = pairs[(i - 1) % pairs.length], m = R.sew(read(p), read(q), 1)!; L1.kill(); R1.kill(); L1 = R1 = null; M = pic(ctx, 'c' + R.code(m), 0, 100, 12); M.scaleX = 1.35; void M.tween({ scaleX: 1.08, scaleY: 1.08 }, 0.35, 'back'); hear(ctx, 'sew', 0.4); } } if (sewn && t > 3.6 && M) { M.x += dt * 1500; if (M.x > 900) begin(); } }); rise(ctx);
}

// ───────── Ten days ─────────

export function enterDays(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), open = Math.min(10, s.won + 1); let sel = clamp((raw as { at?: number } | undefined)?.at ?? s.won, 0, open - 1); ground(ctx, 1); head(ctx, TEXT.days[lang]); purse(ctx, s.spools);
  const place = (i: number): [number, number] => [-500 + (i % 5) * 250, 172 - Math.floor(i / 5) * 184], items: Item[] = [], SHOW = ['210', '121', '002', '224', '134', '015', '320', '215', '308', '02b'];
  for (let i = 0; i < 10; i++) { const [x, y] = place(i), shut = i >= open; pic(ctx, shut ? 'tile_off' : 'tile', x, y, 5, { width: 238, height: 176 }); if (shut) pic(ctx, 'lock', x, y, 7); else { const c = pic(ctx, 'm' + SHOW[i], x - 52, y + 2, 7, { width: 104, height: 146 }); void c; text(ctx, x + 54, y + 42, String(i + 1), 54, 8, { font: 'num', color: i < s.won ? '#8cffd8' : '#ffe28a', outline: { color: '#2c1b36', width: 8 } }); for (let k = 0; k < 3; k++) { const p = pic(ctx, 'spool', x + 24 + k * 32, y - 14, 8, { width: 28, height: 31 }); p.alpha = s.empty[i * 3 + k] ? 1 : 0.2; } if (s.bells[i]) pic(ctx, 'bell', x + 54, y - 52, 8, { width: 38, height: 42 }); } items.push({ x, y, w: 230, h: 170, stay: true, off: shut, pick: () => { if (shut) return; if (sel === i) play(ctx, { day: i }); else { sel = i; info(); } } }); }
  const ring = pic(ctx, 'tile_on', 0, 0, 6, { width: 254, height: 192 }); pic(ctx, 'card_w', -190, -232, 10, { width: 880, height: 226 }); let card: Actor[] = [];
  const tips = [TEXT.rule, TEXT.trims, TEXT.ends, TEXT.plain, TEXT.any, TEXT.scissors, TEXT.jacket, TEXT.rush, TEXT.brass, TEXT.last], info = (): void => { for (const a of card) a.kill(); const [x, y] = place(sel); ring.x = x; ring.y = y; const e = s.empty.slice(sel * 3, sel * 3 + 3).filter(Boolean).length; card = [text(ctx, -594, -162, fill(TEXT.day, lang, sel + 1), 44, 12, { ...small, font: 'sign', width: 400 }), text(ctx, -594, -216, tips[sel][lang], lang === 'zh' ? 28 : 26, 12, { ...small, width: 810 }), text(ctx, -594, -266, `${fill(TEXT.pass, lang, R.DAYS[sel].pass)}  ·  ${fill(TEXT.full, lang, R.DAYS[sel].full)}`, 30, 12, { ...small, color: RED, width: 500 }), text(ctx, -594, -308, s.top[sel] ? `${fill(TEXT.best, lang, s.top[sel])}  ·  ${TEXT.empty[lang]} ${e}/3` : ' ', 26, 12, { ...small, width: 600 })]; };
  const goods = s.won > 0; items.push({ x: 444, y: -178, w: 360, h: 122, size: 44, image: 'btn_main', label: TEXT.go[lang], pick: () => play(ctx, { day: sel }) }, { x: goods ? 356 : 444, y: -298, w: goods ? 172 : 300, h: 100, size: lang === 'en' ? 28 : 28, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }); if (goods) items.push({ x: 534, y: -298, w: 180, h: 100, size: 26, image: 'btn_good', label: lang === 'en' ? 'Shop' : lang === 'ja' ? '買い物' : '买东西', pick: () => ctx.goto('shop') });
  const menu = new Menu(ctx, items, 10, () => ctx.goto('title')); info(); let was = menu.index; loop(ctx, (dt) => { menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < open && ctx.input.device !== 'touch' && !ctx.input.pointer.down) { sel = was; info(); } } }); rise(ctx);
}

// ───────── Haberdashery ─────────

export function enterShop(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), next = raw as PlayData | undefined, won = load(ctx).won; ground(ctx, 2); head(ctx, TEXT.shop[lang]); let live: Actor[] = [], menu: Menu | null = null, coins = purse(ctx, 0); const out = (): void => (next ? play(ctx, next) : ctx.goto('days')), goods = R.SHOP.filter((g) => g.from <= won), later = R.SHOP.find((g) => g.from > won); if (later) { pic(ctx, 'plate', 150, -300, 9, { width: 600, height: 62 }); text(ctx, 150, -298, fill(TEXT.later, lang, later.from), 28, 10); }
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const s = load(ctx), items: Item[] = []; coins.kill(); coins = text(ctx, 540, 320, String(s.spools), 38, 41, { font: 'num', color: '#ffe28a' });
    goods.forEach((g, i) => { const y = 168 - i * 164, have = s.gear[g.id], price = g.prices[have]; live.push(pic(ctx, 'card_w', 0, y, 5, { width: 1200, height: 160 }), pic(ctx, 'icon_' + g.id, -506, y + 4, 6, { width: 112, height: 112 }), text(ctx, -424, y + 32, GOODS[g.id].name[lang], 40, 6, { ...small, font: 'sign', width: 380 }), text(ctx, -424, y - 28, GOODS[g.id].tip[lang], lang === 'en' ? 25 : 27, 6, { ...small, width: 700 })); for (let k = 0; k < g.prices.length; k++) { const p = pic(ctx, 'peg', 0 + k * 44, y + 32, 6, { width: 34, height: 46 }); p.alpha = k < have ? 1 : 0.25; live.push(p); }
      if (price) live.push(pic(ctx, 'spool', 386, y + 6, 63, { width: 40, height: 44 })); items.push({ x: 440, y, w: 270, h: 112, size: 40, image: 'btn_good', label: price ? '  ' + price : TEXT.sold[lang], off: !price || s.spools < price, stay: true, pick: () => { const q = load(ctx); if (!price || q.spools < price) return; q.spools -= price; q.gear[g.id]++; keep(ctx, q); hear(ctx, 'buy'); ctx.platform.event('buy', { what: g.id, step: q.gear[g.id] }); draw(menu!.index); } }); });
    items.push({ x: -440, y: -300, w: 310, h: 108, size: 32, image: next ? 'btn_main' : 'btn_side', label: next ? TEXT.go[lang] : TEXT.back[lang], pick: out }); menu = new Menu(ctx, items, clamp(index, 0, items.length - 1), out);
  };
  draw(0); loop(ctx, (dt) => menu?.step(dt)); rise(ctx);
}

// ───────── The sample book: a page for each cut, a row for each cloth ─────────

export function enterBook(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), doll = (raw as { doll?: number } | undefined)?.doll; let page = 0, menu: Menu | null = null, live: Actor[] = []; if (doll !== undefined && s.book.length) page = +s.book[s.book.length - 1][0]; ground(ctx, 0); head(ctx, doll === undefined ? TEXT.book[lang] : TEXT.pick[lang]); if (doll === undefined) { pic(ctx, 'plate', 330, 316, 9, { width: 580, height: 62 }); text(ctx, 330, 318, fill(TEXT.bookTip, lang, s.book.length), 27, 10); } const out = (): void => (doll === undefined ? ctx.goto('title') : ctx.goto('window', { at: doll }));
  const cell = (i: number): [number, number] => [-581 + (i % 15) * 83, 190 - Math.floor(i / 15) * 116], ring = pic(ctx, 'cell_on', 0, 900, 63);
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const items: Item[] = []; for (let c = 0; c < 4; c++) R.TRIMS.forEach((t, k) => { const code = `${page}${c}${t.toString(16)}`, [x, y] = cell(c * 15 + k), got = s.book.includes(code); live.push(pic(ctx, got ? 'cell_got' : 'cell', x, y, 4, { width: 80, height: 112 })); if (got) live.push(pic(ctx, 'm' + code, x, y, 5, { width: 70, height: 98 })); if (got && doll !== undefined) items.push({ x, y, w: 80, h: 112, pick: () => { const q = load(ctx); q.dolls[doll] = code; keep(ctx, q); hear(ctx, 'wear'); ctx.goto('window', { at: doll }); } }); });
    if (!s.book.length) { live.push(pic(ctx, 'plate', 0, 16, 9, { width: 800, height: 70 }), text(ctx, 0, 18, TEXT.nothing[lang], 30, 10)); }
    const tabs = items.length; CUTS.forEach((n, k) => items.push({ x: -250 + k * 226, y: -300, w: 218, h: 100, size: lang === 'ja' ? 22 : 28, image: k === page ? 'btn_main' : 'btn_side', label: n[lang], stay: true, pick: () => { page = k; hear(ctx, 'page'); draw(-1 - k); } })); items.push({ x: -520, y: -300, w: 210, h: 100, size: 28, image: 'btn_good', label: TEXT.back[lang], pick: out }); menu = new Menu(ctx, items, index < 0 ? tabs - 1 - index : tabs + 4, out);
  };
  draw(doll === undefined ? 1 : -1 - page); loop(ctx, (dt) => { menu?.step(dt); const it = menu?.item; ring.visible = !!it && !it.image; if (it) { ring.x = it.x; ring.y = it.y; } }); rise(ctx);
}

// ───────── The shop window: nobody gives marks, but people look ─────────

export function enterWindow(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), at = (raw as { at?: number } | undefined)?.at ?? 0; ground(ctx, 2, 0.2); pic(ctx, 'window', 0, 14, 2); head(ctx, TEXT.window[lang]); const items: Item[] = [];
  for (let i = 0; i < 3; i++) { const x = -330 + i * 330, d = pic(ctx, 'dummy', x, -40, 10); d.scaleX = d.scaleY = 1.35; if (s.dolls[i]) { const c = pic(ctx, 'w' + s.dolls[i], x, -40, 11); c.scaleX = c.scaleY = 1.35; } items.push({ x, y: -36, w: 250, h: 310, pick: () => { if (s.book.length) ctx.goto('book', { doll: i }); else ctx.goto('window', { at: i }); } }); }
  pic(ctx, 'plate', 150, -312, 20, { width: 900, height: 62 }); text(ctx, 150, -310, s.book.length ? TEXT.dressTip[lang] : TEXT.nothing[lang], 27, 21); items.push({ x: -470, y: -308, w: 280, h: 104, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }); const menu = new Menu(ctx, items, at, () => ctx.goto('title')), ring = pic(ctx, 'tile_on', 0, 0, 12, { width: 270, height: 330 });
  // Outside, people go by; most of them have looked into this window before.
  let wait = 0.2, k = 0; const walkers: { a: Actor[]; v: number; t: number }[] = [], worn = s.dolls.filter(Boolean); loop(ctx, (dt) => {
    menu.step(dt); const it = menu.item; ring.visible = !!it && !it.image; if (it) { ring.x = it.x; ring.y = it.y; } wait -= dt; if (wait < 0 && walkers.length < 3) { wait = 2.6; const who = 'g' + (k * 3) % 8, v = k % 2 ? -90 : 90, x = -v * 6.6, coat = worn.length && k % 4 !== 3 ? worn[k % worn.length] : R.code({ s: k % 4, c: (k * 3 + 1) % 4, t: 0 }); k++; const a = [pic(ctx, who + '_body', x, 30, 5), pic(ctx, 'w' + coat, x, 30, 5.1), pic(ctx, who + (worn.includes(coat) ? '_glad' : ''), x, 116, 5.2)]; a.forEach((q) => { q.scaleX = q.scaleY = 0.72; q.alpha = 0.92; }); a[2].y = 30 + 78; walkers.push({ a, v, t: 0 }); }
    for (const w of [...walkers]) { w.t += dt; w.a.forEach((q, i) => { q.x += w.v * dt; q.y = [30, 30, 108][i] + Math.abs(Math.sin(w.t * 5)) * 6; }); const e = Math.abs(w.a[0].x); for (const q of w.a) q.alpha = clamp((585 - e) / 50, 0, 0.92); if (w.a[0].x * Math.sign(w.v) > 590) { for (const q of w.a) q.kill(); walkers.splice(walkers.indexOf(w), 1); } }
  }); rise(ctx);
}

// ───────── What the day brought ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, lang = L(ctx), s = load(ctx), free = e.size !== undefined, day = e.day ?? 0, end = !free && e.first && day === 9; ground(ctx, e.won ? 0 : 1, 0.4); ctx.platform.ads.break?.();
  const title = free ? (e.empty ? TEXT.none[lang] : fill(TEXT.over, lang, e.left ?? 0)) : e.won ? TEXT.won[lang] : TEXT.lost[lang]; text(ctx, 0, 296, title, lang === 'en' ? 58 : 66, 20, { font: 'sign', color: e.won ? '#ffe28a' : '#ffffff', outline: { color: '#2c1b36', width: 15 } }); hear(ctx, e.won ? 'won' : 'lost');
  pic(ctx, 'boss_body', -500, 40, 5); pic(ctx, e.won ? 'boss_glad' : 'boss', -500, 152, 6); if (e.bell) { pic(ctx, 'bell', 520, 170, 6, { width: 110, height: 122 }); hear(ctx, 'bell'); }
  pic(ctx, 'card', -60, 118, 8, { width: 660, height: 226 }); text(ctx, -350, 172, TEXT.points[lang], 34, 9, { ...small, width: 240 }); text(ctx, 240, 174, free ? String(e.score) : `${e.score} / ${R.DAYS[day].pass}`, 54, 9, { font: 'num', color: e.won ? '#1c7a5a' : RED, align: 'right', width: 400 }); text(ctx, -350, 114, free ? fill(TEXT.record, lang, s.best) : TEXT.empty[lang], 30, 9, { ...small, width: 400 }); if (!free) for (let k = 0; k < 3; k++) { const p = pic(ctx, k < e.empties ? 'bell' : 'bell_off', 122 + k * 50, 116, 9, { width: 44, height: 49 }); if (k >= e.empties) { p.alpha = 1; p.kill(); pic(ctx, 'spool', 122 + k * 50, 116, 9, { width: 34, height: 38 }).alpha = 0.18; } } text(ctx, -350, 58, TEXT.pay[lang], 34, 9, { ...small, width: 240 }); pic(ctx, 'spool', 130, 60, 9, { width: 40, height: 44 }); text(ctx, 240, 60, '+' + e.pay, 46, 9, { font: 'num', color: RED, align: 'right', width: 100 });
  if (e.bell) { pic(ctx, 'plate', 0, 236, 21, { width: 660, height: 52 }); text(ctx, 0, 238, TEXT.bell[lang], 27, 22); }
  if (end) { pic(ctx, 'card_w', 0, -112, 8, { width: 1180, height: 216 }); [TEXT.end1, TEXT.end2, TEXT.end3].forEach((w, i) => text(ctx, 0, -56 - i * 54, w[lang], lang === 'ja' ? 27 : 29, 9, { ...PAPER, width: 1130 })); }
  else if (e.fresh.length) { pic(ctx, 'card_w', 0, -112, 8, { width: 1180, height: 216 }); text(ctx, -470, -112, TEXT.fresh[lang], 30, 9, { ...PAPER, font: 'sign', width: 180 }); const m = Math.min(11, e.fresh.length), st = Math.min(110, 900 / m); e.fresh.slice(0, m).forEach((c, i) => { const a = pic(ctx, 'm' + c, -330 + st / 2 + i * st, -110, 9, { width: 112, height: 157 }); a.scaleX = a.scaleY = 0.1; ctx.time.after(0.4 + i * 0.1, () => { hear(ctx, 'sew', 0.4); void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); }); }); }
  else { pic(ctx, 'plate', 0, -112, 8, { width: 940, height: 66 }); text(ctx, 0, -110, free ? fill(e.empty ? TEXT.emptied : TEXT.same, lang, s.size) : e.won ? TEXT.ends[lang] : TEXT.think[lang], 28, 9); }
  const able = !free && R.SHOP.some((g) => g.from <= s.won && s.gear[g.id] < g.prices.length && s.spools >= g.prices[s.gear[g.id]]), next: PlayData = free ? { size: s.size } : { day: e.won ? Math.min(9, day + 1) : day }, items: Item[] = [{ x: 0, y: -290, w: 370, h: 124, size: 38, image: 'btn_main', label: !free && e.won && day < 9 ? TEXT.next[lang] : TEXT.again[lang], pick: () => play(ctx, next) }];
  if (free) items.push({ x: 350, y: -290, w: 290, h: 108, size: lang === 'ja' ? 25 : 30, image: 'btn_good', label: TEXT.window[lang].length > 9 ? TEXT.book[lang] : TEXT.window[lang], pick: () => ctx.goto(TEXT.window[lang].length > 9 ? 'book' : 'window') }); else if (s.won > 0) items.push({ x: 350, y: -290, w: 290, h: 108, size: lang === 'en' ? 27 : 30, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop', next) }); items.push({ x: -350, y: -290, w: 290, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => (free || end ? ctx.goto('title') : ctx.goto('days', { at: next.day })) });
  const menu = new Menu(ctx, items, able && !end ? 1 : 0); loop(ctx, (dt) => menu.step(dt)); rise(ctx);
}
