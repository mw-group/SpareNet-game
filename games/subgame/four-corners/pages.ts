// The pages round the sheet: title, twelve washing days, the shed, playing with others, the count of the day.
import type { Actor, Ctx } from '../../../engine/api/core';
import { COLOR, INK } from './art';
import { clamp, EDGE, type Item, keep, L, load, Menu, PAPER, pic, RED, rise, text } from './kit';
import type { Ended, PlayData } from './play';
import * as R from './rules';
import { hear } from './sounds';
import { type Figure, STAND, YardView } from './view';
import { DAY_NAMES, DAY_TIPS, fill, SHOP_TEXT, TEXT } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, n: number): Actor => { pic(ctx, 'plate_s', 532, 318, 40, { width: 190, height: 66 }); pic(ctx, 'clip', 472, 318, 41, { width: 38, height: 56 }); return text(ctx, 552, 320, String(n), 36, 41, { font: 'num' }); };
const head = (ctx: Ctx, words: string): void => { text(ctx, -606, 318, words, 56, 20, { font: 'sign', align: 'left', width: 800, outline: { color: INK, width: 11 } }); };
const small = { ...PAPER, align: 'left' as const };
const go = (ctx: Ctx, d: PlayData): void => ctx.goto('play', d);
/** Behind the pages the yard lies there, a little darker. */
const behind = (ctx: Ctx, mood = 0): void => { pic(ctx, 'yard' + mood, 0, 0, 0); ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1300, height: 740, color: INK + '80' } }); };

// ───────── Title: the family plays by itself ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), first = !s.seen.includes('lesson'); ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.32 });
  const who: Figure[] = ['kid', 'boy', 'gran', 'dad'], fresh = (): R.Yard => { const q = R.open('shout', 1, R.NO_GEAR, ['good', 'good', 'gran', 'good'], [false, false, false, false], Math.floor(Math.random() * 1e6)); q.time = 1e9; q.every = 4; q.things = ['sock', 'yarn', 'pillow', 'pot', 'cat']; return q; }; let y = fresh(); const view = new YardView(ctx, who, 0, { hole: 0, hem: 0, patch: 0, wet: false });
  const rows = { en: ['Four Corners,', 'One Sheet'], ja: ['みんなで', 'シーツ'], zh: ['四个角，', '一张床单'] }[lang], size = { en: 100, ja: 128, zh: 124 }[lang]; rows.forEach((r, i) => { const t = text(ctx, 0, 262 - i * (size + 14), r, size, 30, { font: 'sign', color: i ? '#ffd34d' : '#ffffff', outline: { color: INK, width: 20 } }), to = t.y; t.y += 300; void t.tween({ y: to }, 0.5 + i * 0.12, 'back'); });
  pic(ctx, 'plate', 0, 22, 29, { width: 940, height: 64 }); text(ctx, 0, 24, TEXT.tagline[lang], 30, 30);
  const items: Item[] = [{ x: 0, y: first ? -150 : -120, w: 440, h: 138, size: 50, image: 'btn_main', label: TEXT.start[lang], pick: first ? () => go(ctx, { mode: 'day', day: 0 }) : () => ctx.goto('days') }, { x: first ? 0 : -166, y: first ? -280 : -256, w: 320, h: 104, size: 30, image: 'btn_good', label: TEXT.party[lang], pick: () => ctx.goto('party') }]; if (!first) items.push({ x: 166, y: -256, w: 320, h: 104, size: 30, image: 'btn_side', label: TEXT.shop[lang], pick: () => ctx.goto('shop') });
  const menu = new Menu(ctx, items); loop(ctx, (dt) => { menu.step(dt); R.step(y, Math.min(dt, 0.05)); for (const e of y.events.splice(0)) if (e.what === 'in' || e.what === 'lost') { const a = view.take(e.id); if (a) void a.tween({ scaleX: 0.2, scaleY: 0.2, alpha: 0 }, 0.3).then(() => a.kill()); if (e.what === 'in' && e.right) view.holders[e.at].cheer(); } view.step(y, dt); if (y.t > 600) y = fresh(); }); rise(ctx);
}

// ───────── Twelve days ─────────

export function enterDays(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), open = Math.min(12, s.won + 1); let sel = clamp((raw as { at?: number } | undefined)?.at ?? s.won, 0, open - 1), corner = s.corner; ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.3 }); behind(ctx); head(ctx, TEXT.days[lang]); purse(ctx, s.pegs);
  pic(ctx, 'plate_s', 316, 318, 40, { width: 190, height: 66 }); pic(ctx, 'gold', 256, 318, 41, { width: 38, height: 56 }); text(ctx, 336, 320, `${s.gold.filter(Boolean).length}/12`, 34, 41, { font: 'num' });
  const place = (i: number): [number, number] => [-510 + (i % 6) * 204, 172 - Math.floor(i / 6) * 180], items: Item[] = [];
  for (let i = 0; i < 12; i++) { const [x, y] = place(i), shut = i >= open; pic(ctx, shut ? 'slab_off' : 'slab_s', x, y, 5, { width: 206, height: 178 }); if (shut) pic(ctx, 'lock', x, y, 7); else { text(ctx, x - 44, y + 10, String(i + 1), 62, 7, { font: 'num', color: i < s.won ? '#46a355' : RED }); const d = R.DAYS[i]; pic(ctx, `${d.things[i === 7 ? 0 : d.things.length - 1]}_${i % 4}`, x + 40, y + 16, 7, { width: 76, height: 76 }); pic(ctx, s.gold[i] ? 'gold' : 'gold_off', x + 44, y - 48, 8, { width: 34, height: 50 }).angle = 90; } items.push({ x, y, w: 200, h: 174, stay: true, off: shut, pick: () => { if (shut) return; if (sel === i) go(ctx, { mode: 'day', day: i }); else { sel = i; info(); } } }); }
  const ring = pic(ctx, 'slab_on', 0, 0, 4, { width: 226, height: 196 }); pic(ctx, 'slab_w', -186, -230, 10, { width: 880, height: 242 }); let card: Actor[] = []; text(ctx, 150, -152, TEXT.choose[lang], 26, 12, PAPER); pic(ctx, 'sheet_i', 150, -246, 11, { width: 118, height: 94 });
  const spots: [number, number][] = [[80, -288], [220, -288], [220, -204], [80, -204]], marks = spots.map(([x, y], i) => pic(ctx, 'token_' + i, x, y, 12, { width: 66, height: 66 })), dot = pic(ctx, 'hand', 0, 0, 13, { width: 50, height: 60 });
  const mark = (): void => { marks.forEach((m, i) => { m.alpha = i === corner ? 1 : 0.55; m.scaleX = m.scaleY = i === corner ? 1.15 : 0.85; }); dot.x = spots[corner][0] + 22; dot.y = spots[corner][1] - 34; };
  spots.forEach(([x, y], i) => items.push({ x, y, w: 78, h: 78, stay: true, pick: () => { corner = i; const q = load(ctx); q.corner = i; keep(ctx, q); mark(); } }));
  const info = (): void => { for (const a of card) a.kill(); const [x, y] = place(sel), d = R.DAYS[sel]; ring.x = x; ring.y = y; card = [text(ctx, -590, -164, DAY_NAMES[sel][lang], 40, 12, { ...small, font: 'sign', width: 620 }), text(ctx, -590, -216, DAY_TIPS[sel][lang], 26, 12, { ...small, width: 620 }), text(ctx, -590, -264, fill(TEXT.need, lang, d.need), 30, 12, { ...small, color: RED, width: 300 }), text(ctx, -590, -304, fill(TEXT.gold, lang, d.need + R.GOLD), 26, 12, { ...small, color: '#8a5a1a', width: 560 })]; };
  items.push({ x: 440, y: -180, w: 330, h: 118, size: 42, image: 'btn_main', label: TEXT.go[lang], pick: () => go(ctx, { mode: 'day', day: sel }) }, { x: 356, y: -296, w: 176, h: 96, size: 28, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 530, y: -296, w: 176, h: 96, size: 28, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop') });
  const menu = new Menu(ctx, items, 16, () => ctx.goto('title')); info(); mark(); let was = menu.index; loop(ctx, (dt) => { menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < open && ctx.input.device !== 'touch' && !ctx.input.pointer.down) { sel = was; info(); } if (was >= 12 && was < 16) { corner = was - 12; const q = load(ctx); q.corner = corner; keep(ctx, q); mark(); } } }); rise(ctx);
}

// ───────── The shed ─────────

export function enterShop(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), next = raw as PlayData | undefined; ctx.platform.mayLeave(true); behind(ctx, 1); head(ctx, TEXT.shop[lang]); let live: Actor[] = [], menu: Menu | null = null, coins = purse(ctx, 0); const out = (): void => (next ? go(ctx, next) : ctx.goto('days')), goods = R.SHOP.filter((g) => g.from <= load(ctx).won), later = R.SHOP.find((g) => g.from > load(ctx).won); if (later) { pic(ctx, 'plate', 60, -300, 9, { width: 640, height: 60 }); text(ctx, 60, -298, fill(TEXT.later, lang, later.from), 28, 10); }
  const draw = (index: number): void => {
    for (const a of live) a.kill(); live = []; menu?.remove(); const s = load(ctx), items: Item[] = []; coins.kill(); coins = text(ctx, 552, 320, String(s.pegs), 36, 41, { font: 'num' });
    goods.forEach((g, i) => { const y = 176 - i * 158, have = s.gear[g.id], price = g.prices[have]; live.push(pic(ctx, 'slab_w', 0, y, 5, { width: 1160, height: 172 }), pic(ctx, 'icon_' + g.id, -478, y, 6, { width: 124, height: 114 }), text(ctx, -390, y + 28, SHOP_TEXT[g.id].name[lang], 38, 6, { ...small, font: 'sign', width: 420 }), text(ctx, -390, y - 28, SHOP_TEXT[g.id].tip[lang], 27, 6, { ...small, width: 620 })); for (let k = 0; k < g.prices.length; k++) live.push(pic(ctx, k < have ? 'clip' : 'gold_off', 60 + k * 40, y + 30, 6, { width: 32, height: 46 }));
      if (g.id === 'patch' && have) { live.push(pic(ctx, 'cloth' + s.pattern, 262, y + 2, 6, { width: 84, height: 84 })); items.push({ x: 262, y, w: 96, h: 96, stay: true, pick: () => { const q = load(ctx); q.pattern = (q.pattern + 1) % 3; keep(ctx, q); draw(menu!.index); } }); }
      if (price) live.push(pic(ctx, 'clip', 376, y + 3, 63, { width: 36, height: 54 })); items.push({ x: 432, y, w: 236, h: 108, size: 38, image: 'btn_good', label: price ? fill(TEXT.buy, lang, price) : TEXT.full[lang], off: !price || s.pegs < price, stay: true, pick: () => { const q = load(ctx); if (!price || q.pegs < price) return; q.pegs -= price; q.gear[g.id]++; keep(ctx, q); hear(ctx, 'buy'); ctx.platform.event('buy', { what: g.id, step: q.gear[g.id] }); draw(menu!.index); } }); });
    items.push({ x: -440, y: -300, w: 300, h: 104, size: 32, image: next ? 'btn_main' : 'btn_side', label: next ? TEXT.go[lang] : TEXT.back[lang], pick: out }); menu = new Menu(ctx, items, clamp(index, 0, items.length - 1), out);
  };
  draw(0); loop(ctx, (dt) => menu?.step(dt)); rise(ctx);
}

// ───────── Several people, one device ─────────

export function enterParty(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), open = s.won >= 12; ctx.platform.mayLeave(true); behind(ctx, 2); head(ctx, TEXT.party[lang]); const list: [string, string, () => void, boolean][] = [
    [TEXT.together[lang], TEXT.togetherTip[lang], () => go(ctx, { mode: 'day', day: Math.min(11, s.won), party: true }), true], [TEXT.own[lang], TEXT.ownTip[lang], () => go(ctx, { mode: 'own', day: 1, party: true, round: 0 }), true], [TEXT.team[lang], TEXT.teamTip[lang], () => go(ctx, { mode: 'team', day: 1, party: true }), true], [TEXT.shout[lang], TEXT.shoutTip[lang], () => go(ctx, { mode: 'shout', day: 1, party: true }), true], [TEXT.line[lang], TEXT.lineTip[lang], () => go(ctx, { mode: 'line', day: 1, party: true }), open]];
  const items: Item[] = list.map(([name, , pick, on], i) => ({ x: -390, y: 212 - i * 102, w: 400, h: 98, size: 32, image: i ? 'btn_good' : 'btn_main', label: name, off: !on, pick, stay: !on })); list.forEach(([, tip, , on], i) => { pic(ctx, 'plate', 220, 212 - i * 102, 5, { width: 800, height: 76 }); text(ctx, 220, 214 - i * 102, on ? tip : TEXT.shut[lang], lang === 'en' ? 25 : 27, 6, { width: 760 }); });
  items.push({ x: -390, y: -302, w: 280, h: 98, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 60, y: -302, w: 280, h: 98, size: 30, image: 'btn_side', label: TEXT.rank[lang], stay: true, pick: () => ctx.platform.rank.show() }); if (s.best) text(ctx, 420, -300, fill(TEXT.best, lang, s.best), 34, 10, { outline: EDGE }); const menu = new Menu(ctx, items, 0, () => ctx.goto('title')); loop(ctx, (dt) => menu.step(dt)); rise(ctx);
}

// ───────── The count of the day ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, lang = L(ctx), s = load(ctx), D = R.DAYS[e.day], end = e.first && e.day === 11, own = e.mode === 'own', team = e.mode === 'team'; ctx.platform.mayLeave(true); if (!own || e.round === 2) ctx.platform.ads.break?.();
  const y = R.open('own', 0, R.NO_GEAR, ['plain', 'plain', 'plain', 'plain'], [true, true, true, true], 1); y.next = 1e9; const view = new YardView(ctx, e.who, e.won ? 0 : 1, { hole: 0, hem: 0, patch: 0, wet: !e.won }); const sums = own ? e.sums ?? e.score : e.score, last = !own || (e.round ?? 0) === 2;
  const value = (i: number): number => (team ? e.score[i % 2] + e.score[(i % 2) + 2] : sums[i]), top = Math.max(value(0), value(1), value(2), value(3)), king = [0, 1, 2, 3].filter((i) => value(i) === top);
  text(ctx, 0, 296, e.mode === 'day' ? (e.won ? TEXT.won[lang] : TEXT.lost[lang]) : own ? (last ? TEXT.crown[lang] : fill(TEXT.round, lang, (e.round ?? 0) + 1)) : team ? (king.length === 4 ? TEXT.draw[lang] : TEXT.side[lang]) : e.mode === 'line' ? fill(TEXT.seconds, lang, e.time) : TEXT.home[lang], lang === 'en' ? 62 : 68, 50, { font: 'sign', outline: { color: INK, width: 14 } });
  pic(ctx, 'slab', 0, 20, 40, { width: 660, height: 420 }); const row = (yy: number, icon: string, name: string, v: string, color = '#4a2a30'): void => { pic(ctx, icon, -248, yy, 41, { width: icon === 'clip' ? 42 : 66, height: icon === 'clip' ? 62 : 66 }); text(ctx, -196, yy, name, 32, 41, { ...small, width: 330 }); text(ctx, 262, yy, v, 44, 41, { font: 'num', color, align: 'right', width: 200 }); };
  if (end) [TEXT.end1, TEXT.end2, TEXT.end3].forEach((t, i) => text(ctx, 0, 140 - i * 84, t[lang], 30, 41, { ...PAPER, width: 560 }));
  else if (own || team) [0, 1, 2, 3].forEach((i) => { const x = i === 0 || i === 3 ? -150 : 150, yy = i < 2 ? -70 : 100; pic(ctx, 'token_' + i, x - 56, yy, 41, { width: 90, height: 90 }); text(ctx, x + 46, yy, String(value(i)), 68, 41, { font: 'num', color: COLOR[i], outline: { color: INK, width: 6 } }); });
  else { row(150, 'icon_basket', TEXT.brought[lang], e.mode === 'day' ? `${e.right}/${D.need}` : String(e.right), e.won ? '#2f8a45' : RED); row(72, 'tuft', TEXT.fell[lang], String(e.lost)); }
  if (e.record) text(ctx, 0, -6, TEXT.record[lang], 44, 41, { font: 'sign', color: RED }); if (e.mode === 'day' && !end) { if (e.won) row(-6, 'sun', TEXT.forDay[lang], '+' + R.dayPay(e.day)); } if (!own && !team) row(end ? -110 : e.mode === 'day' && !e.won ? -6 : -92, 'clip', TEXT.pegs[lang], `${s.pegs}`, RED);
  if (e.gold) { const g = pic(ctx, 'gold', 372, 150, 52, { width: 100, height: 146 }); g.scaleX = g.scaleY = 2.6; g.alpha = 0; g.angle = -14; ctx.time.after(0.7, () => { hear(ctx, 'gold'); void g.tween({ scaleX: 1, scaleY: 1, alpha: 1 }, 0.3, 'in'); say(TEXT.goldGot[lang]); }); } const say = (w: string): void => { pic(ctx, 'plate', 0, -192, 45, { width: 440, height: 60 }); text(ctx, 0, -190, w, 30, 46); };
  if (own && last) for (const i of king) { const c = pic(ctx, 'crown', STAND[i][0], STAND[i][1] + 400, 52); void c.tween({ y: STAND[i][1] + 126 }, 0.8, 'bounce'); }
  const next: PlayData = { mode: 'day', day: Math.min(11, e.day + 1), party: e.party, human: e.human }, able = R.SHOP.some((g) => g.from <= s.won && s.gear[g.id] < g.prices.length && s.pegs >= g.prices[s.gear[g.id]]), home = (): void => ctx.goto(e.party ? 'party' : 'days', { at: Math.min(11, e.won ? e.day + 1 : e.day) }), retry: PlayData = { mode: e.mode, day: e.day, party: e.party, human: e.human, round: own && !last ? (e.round ?? 0) + 1 : 0, sums: own && !last ? e.sums : undefined };
  const items: Item[] = e.mode === 'day' ? [{ x: 0, y: -286, w: 340, h: 122, size: 36, image: 'btn_main', label: e.won ? (e.day < 11 ? TEXT.tomorrow[lang] : TEXT.again[lang]) : TEXT.again[lang], pick: () => go(ctx, e.won && e.day < 11 ? next : retry) }, { x: 320, y: -286, w: 270, h: 108, size: 30, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop', e.won && e.day < 11 ? next : retry) }, { x: -320, y: -286, w: 270, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: home }] : [{ x: 150, y: -286, w: 320, h: 122, size: 36, image: 'btn_main', label: own && !last ? TEXT.nextRound[lang] : TEXT.again[lang], pick: () => go(ctx, retry) }, { x: -180, y: -286, w: 280, h: 108, size: 30, image: 'btn_side', label: TEXT.back[lang], pick: home }];
  const menu = new Menu(ctx, items, able && e.mode === 'day' && !end ? 1 : 0); let t = 0; loop(ctx, (dt) => { menu.step(dt); t += dt; if (e.won) king.concat(own || team ? [] : [0, 1, 2, 3]).forEach((i) => { y.h[i] = own || team || e.mode !== 'day' ? 0 : Math.max(0, Math.sin(t * 2.4 + i * 1.5)) * 0.4; if (Math.floor(t * 1.1 + i * 0.3) !== Math.floor((t - dt) * 1.1 + i * 0.3)) view.holders[i].cheer(); }); view.step(y, 0); view.holders.forEach((h) => h.step(y.h, dt)); }); rise(ctx);
}
