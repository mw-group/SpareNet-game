// The calm pages: title, the tall house whose windows are the mornings, things for the town, the end of the year.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CORAL, GOLD, MILK, NIGHT, THING } from './art';
import { DAYS, SEASON, seasonOf } from './days';
import { clamp, dayOpen, fit, type Item, keep, L, lampsOf, load, Menu, pic, PRICE, rise, seasonOpen, starsOf, text, wide } from './kit';
import { TALK } from './lines';
import { hear } from './sounds';
import { SLOTS, Town } from './street';
import { LAST, today } from './walk';
import { fill, NAME, TEXT, THINGS, TITLE, YEAR } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => f(Math.min(dt, 0.05)) }); };
const calm = (ctx: Ctx): void => { ctx.audio.music('song', { volume: 0.3 }); ctx.platform.mayLeave(true); };
const nowSeason = (done: boolean[]): number => { const i = done.findIndex((v) => !v); return i < 0 ? 0 : seasonOf(i); };

// ───────── Title ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), first = !s.done[0], all = s.done[27], next = Math.max(0, s.done.findIndex((v, i) => !v && dayOpen(s, i))), season = nowSeason(s.done); calm(ctx);
  // Behind the title the first morning goes round and round: once they miss each other, once they meet.
  const town = new Town(ctx, { season, day: DAYS[0], oy: -40, put: s.put, open: all, boat: true, bare: true }), words = TITLE[lang], size = fit(words, 640, 118, 60);
  text(ctx, 0, 520, words, size, 40, { font: 'title', color: '#fff6df', outline: { color: NIGHT, width: lang === 'ja' ? 7 : 12 }, shadow: { color: '#e8604a', dy: -8 } }); pic(ctx, 'plate', 0, 424, 39, { width: 660, height: lang === 'en' ? 56 : 58 }); text(ctx, 0, 426, TEXT.tagline[lang], lang === 'en' ? 25 : 27, 40);
  const items: Item[] = [{ x: 0, y: -392, w: 460, h: 126, size: 50, image: 'btn_main', label: (first ? TEXT.start : TEXT.on)[lang], pick: () => (s.done.every(Boolean) ? ctx.goto('house') : ctx.goto('morning', { i: next })) }]; if (!first) { const half: [string, string, () => void][] = [[TEXT.house[lang], 'btn_side', () => ctx.goto('house')], [TEXT.town[lang], 'btn_side', () => ctx.goto('town')]]; half.forEach(([label, image, pick], k) => items.push({ x: k ? 160 : -160, y: -510, w: 306, h: 96, size: fit(label, 250, 32), image, label, pick })); pic(ctx, 'star', -40, -596, 40, { width: 42, height: 50 }); text(ctx, 20, -598, String(lampsOf(s)), 32, 40, { font: 'num' }); }
  if (all) { const seed = today(), done = s.daily === String(seed); items.push({ x: 0, y: -290, w: 460, h: 96, size: 36, image: 'btn_good', label: TEXT.daily[lang], off: done, stay: done, pick: () => { if (done) hint(TEXT.today[lang]); else ctx.goto('morning', { seed }); } }); }
  let say: Actor[] = []; const hint = (w: string): void => { for (const a of say) a.kill(); say = [pic(ctx, 'plate', 0, -206, 70, { width: 560, height: 60 }), text(ctx, 0, -204, w, 28, 71)]; for (const a of say) void a.tween({ alpha: 0 }, 2.6, 'in').then(() => a.kill()); };
  if (first) ctx.time.after(0.8, () => { for (const n of ['panel', 'card', 'card_on', 'dial', 'pin', 'btn_side', 'time', 'wish', 'wish_ok', 'hand', 'say', 'f0', 'f1', 'f0_ok', 'f1_ok', 'pause']) pic(ctx, n, 0, 1500, 0).kill(); });
  let t = 0, turn = 0; const ways = [[0, 0], [0, 1]], late = [...ways[0]]; const good = DAYS[0]; void good; const menu = new Menu(ctx, items); loop(ctx, (dt) => { menu.step(dt); t += dt * 0.9; if (t > LAST + 1) { t = 0; turn = 1 - turn; late[0] = ways[turn][0]; late[1] = ways[turn][1]; } town.show(clamp(t, 0, LAST), late, dt); }); rise(ctx);
}

// ───────── The house of mornings ─────────

export function enterHouse(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), s = load(ctx), nextOne = s.done.findIndex((v, i) => !v && dayOpen(s, i)), asked = (raw as { at?: number } | undefined)?.at; let sel = asked !== undefined && asked >= 0 ? asked : Math.max(0, nextOne), card: Actor[] = [], reading: Menu | null = null, sheet: Actor[] = []; calm(ctx);
  pic(ctx, `sky${nowSeason(s.done)}`, 0, 0, 0); pic(ctx, 'house', 0, 152, 2); pic(ctx, 'star', 262, 588, 5, { width: 50, height: 60 }); text(ctx, 318, 584, `${starsOf(s)}`, 34, 5, { font: 'num', color: NIGHT }); text(ctx, -330, 586, TEXT.house[lang], 40, 5, { color: NIGHT, align: 'left', width: 400 });
  const place = (i: number): [number, number] => { const k = seasonOf(i), q = i - SEASON[k], top = [480, 212, 44, -124][k]; if (k === 0) return q < 5 ? [(q - 2) * 124, top - 92] : [(q - 6.5) * 124, top - 200]; const m = SEASON[k + 1] - SEASON[k]; return [(q - (m - 1) / 2) * (m === 7 ? 93 : 106), top - 98]; }, items: Item[] = [];
  YEAR.forEach((y, k) => { const top = [480, 212, 44, -124][k]; text(ctx, -308, top - 25, y[lang], 27, 6, { color: NIGHT, align: 'left', width: 200 }); if (!seasonOpen(s, k)) text(ctx, 310, top - 25, fill(TEXT.shut, lang, YEAR[Math.max(0, k - 1)][lang]), 24, 6, { color: NIGHT, align: 'right', width: 480 }); });
  for (let i = 0; i < 28; i++) { const [x, y] = place(i), open = dayOpen(s, i); pic(ctx, s.done[i] ? 'win_on' : open ? 'win' : 'win_off', x, y, 5, { width: 82, height: 100 }); text(ctx, x, y + 6, String(i + 1), 38, 6, { font: 'num', color: s.done[i] ? NIGHT : open ? MILK : '#5f5880' }); if (s.done[i]) pic(ctx, s.both[i] ? 'star' : 'star_off', x + 32, y - 34, 7, { width: 36, height: 43 }); items.push({ x, y, w: 90, h: 108, stay: true, pick: () => { if (sel === i && open) { ctx.goto('morning', { i }); return; } sel = i; info(); } }); }
  const ring = pic(ctx, 'win_ring', 0, 0, 8, { width: 98, height: 116 }); pic(ctx, 'panel', 0, -470, 10, { width: 720, height: 350 });
  const info = (): void => {
    for (const a of card) a.kill(); const [x, y] = place(sel), d = DAYS[sel], open = dayOpen(s, sel); ring.x = x; ring.y = y; card = [text(ctx, -320, -340, fill(TEXT.day, lang, sel + 1), 40, 12, { align: 'left', width: 420 })]; d.rounds.forEach((_, k) => card.push(pic(ctx, `f${k}`, -284 + k * 82, -418, 12, { width: 76, height: 82 })));
    if (!open) card.push(text(ctx, 210, -386, (seasonOpen(s, seasonOf(sel)) ? TEXT.wait[lang] : fill(TEXT.shut, lang, YEAR[seasonOf(sel) - 1][lang])), 26, 12, { width: 270 })); go.forEach((a) => { a.visible = open; }); tell.forEach((a) => { a.visible = s.done[sel]; });
  };
  const go = [pic(ctx, 'btn_main', 222, -396, 12, { width: 250, height: 112 }), text(ctx, 222, -393, TEXT.start[lang], 38, 13)], tell = [pic(ctx, 'btn_good', 116, -542, 12, { width: 430, height: 104 }), text(ctx, 116, -539, TEXT.story[lang], 32, 13)], goLit = pic(ctx, 'btn_main_on', 222, -396, 12.1, { width: 250, height: 112 }), tellLit = pic(ctx, 'btn_good_on', 116, -542, 12.1, { width: 430, height: 104 });
  items.push({ x: 222, y: -396, w: 250, h: 112, stay: true, pick: () => { if (dayOpen(s, sel)) ctx.goto('morning', { i: sel }); else hear(ctx, 'nope'); } }, { x: 116, y: -542, w: 430, h: 104, stay: true, pick: () => { if (s.done[sel]) read(); else hear(ctx, 'nope'); } }, { x: -226, y: -542, w: 220, h: 104, size: 32, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') });
  const read = (): void => {
    const close = (): void => { reading?.remove(); reading = null; for (const a of sheet) a.kill(); sheet = []; }, lines = TALK[sel].flatMap((talk, k) => (DAYS[sel].blank && k === DAYS[sel].wish.length && !s.both[sel] ? [] : [...(k ? [null] : []), ...talk])); let y = 0; const size = lines.length > 8 ? 25 : 28, room = lines.map((l) => (l ? Math.ceil((wide(l[lang]) * size * 0.53) / 500) * size * 1.35 + 12 : 14)), h = room.reduce((a, b) => a + b, 0) + 250; sheet = [ctx.world.spawn({ x: 0, y: 0, layer: 78, shape: { kind: 'rect', width: 1500, height: 1500, color: '#2b2f55cc' } }), pic(ctx, 'sheet', 0, 20, 79, { width: 690, height: h }), text(ctx, 0, 20 + h / 2 - 54, fill(TEXT.day, lang, sel + 1), 38, 80, { color: NIGHT })]; y = 20 + h / 2 - 96;
    lines.forEach((l, k) => { if (l) sheet.push(pic(ctx, `f${l.who}`, -292, y - room[k] / 2, 80, { width: 48, height: 52 }), text(ctx, -254, y - room[k] / 2, l[lang], size, 80, { color: NIGHT, align: 'left', width: 550 })); y -= room[k]; }); reading = new Menu(ctx, [{ x: 0, y: 20 - h / 2 + 74, w: 300, h: 100, size: 34, image: 'btn_main', label: TEXT.back[lang], pick: close }], 0, close, 82);
  };
  const menu = new Menu(ctx, items, clamp(sel, 0, 27), () => ctx.goto('title'), 12); let was = menu.index; info(); loop(ctx, (dt) => { if (reading) { reading.step(dt); return; } menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < 28 && ctx.input.device !== 'touch' && !ctx.input.pointer.down) { sel = was; info(); } } goLit.visible = menu.index === 28 && dayOpen(s, sel); tellLit.visible = menu.index === 29 && s.done[sel]; }); rise(ctx);
}

// ───────── Things for the town ─────────

export function enterTown(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx), season = nowSeason(s.done), town = new Town(ctx, { season, day: null, oy: 40, put: s.put, open: s.done[27], boat: true }); let sel = -1, rings: Actor[] = [], lamps: Actor | null = null, tiles: Actor[] = [], words: Actor | null = null, slot = 0, placing = false; calm(ctx);
  pic(ctx, 'plate', -100, 588, 40, { width: 480, height: 72 }); text(ctx, -100, 591, TEXT.town[lang], 38, 41, {}); pic(ctx, 'plate', 256, 588, 40, { width: 170, height: 72 }); pic(ctx, 'star', 212, 590, 41, { width: 46, height: 55 }); pic(ctx, 'panel', 0, -434, 34, { width: 720, height: 424 }); pic(ctx, 'plate', 0, -262, 36, { width: 690, height: 58 });
  const say = (w: string): void => { words?.kill(); words = text(ctx, 0, -260, w, fit(w, 640, 28, 24), 37); }, place = (i: number): [number, number] => [-294 + (i % 7) * 98, -350 - Math.floor(i / 7) * 124], items: Item[] = [];
  const paint = (): void => { for (const a of tiles) a.kill(); tiles = []; lamps?.kill(); lamps = text(ctx, 282, 591, String(lampsOf(s)), 36, 41, { font: 'num' }); THING.forEach((n, i) => { const [x, y] = place(i), have = s.put[i] >= 0; tiles.push(pic(ctx, sel === i ? 'card_on' : 'card', x, y, 36, { width: 94, height: 116 }), pic(ctx, 't_' + n, x, y + (have ? 2 : 14), 37, { width: 82, height: 86 })); if (!have) { const can = lampsOf(s) >= PRICE[i]; tiles.push(pic(ctx, 'star', x - 15, y - 38, 38, { width: 26, height: 31 }), text(ctx, x + 14, y - 39, String(PRICE[i]), 26, 38, { font: 'num', color: can ? GOLD : '#a9b1de' })); } }); };
  const showRings = (): void => { for (const a of rings) a.kill(); rings = []; if (!placing) return; SLOTS.forEach((_, q) => { if (s.put.some((v, k) => v === q && k !== sel)) return; const [x, y] = town.slot(q), a = pic(ctx, 'spot', x, y, 27, { width: 92, height: 52 }); a.state.q = q; rings.push(a); }); if (!rings.some((a) => a.state.q === slot)) slot = (rings[0]?.state.q as number) ?? 0; }, free = (q: number): boolean => rings.some((a) => a.state.q === q);
  const pick = (i: number): void => { sel = i; const have = s.put[i] >= 0, need = PRICE[i] - lampsOf(s); if (!have && need > 0) { placing = false; hear(ctx, 'nope', 0.6); say(`${THINGS[i][lang]}: ${fill(TEXT.need, lang, need)}`); } else { placing = true; hear(ctx, 'tap', 0.6); slot = have ? s.put[i] : 0; say(`${THINGS[i][lang]}: ${(have ? TEXT.move : TEXT.put)[lang]}`); } showRings(); paint(); };
  const drop = (q: number): void => { if (!placing || !free(q)) return; const had = s.put[sel] >= 0; s.put[sel] = q; keep(ctx, s); ctx.platform.event('thing', { name: THING[sel], slot: q, moved: had }); hear(ctx, had ? 'tap' : 'buy', 0.8); placing = false; town.furnish(s.put); showRings(); say(THINGS[sel][lang]); sel = -1; paint(); };
  THING.forEach((_, i) => { const [x, y] = place(i); items.push({ x, y, w: 94, h: 118, stay: true, pick: () => pick(i) }); }); items.push({ x: 0, y: -584, w: 340, h: 92, size: 34, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') });
  const menu = new Menu(ctx, items, 0, () => ctx.goto('title'), 38), lit = pic(ctx, 'win_ring', 0, 0, 39, { width: 98, height: 120 }); paint(); say(TEXT.buy[lang]); let t = 5, held = '0,0', fresh = 0;
  loop(ctx, (dt) => { t += dt; town.show(6, [], dt); const inp = ctx.input, keys = inp.device !== 'touch'; lit.visible = keys && !placing && menu.index < 14; if (menu.index < 14) [lit.x, lit.y] = place(menu.index); rings.forEach((a) => { const mine = keys && a.state.q === slot; a.scaleX = a.scaleY = mine ? 1.2 + Math.sin(t * 4) * 0.05 : 1; a.alpha = mine || !keys ? 1 : 0.6; });
    if (!placing) { fresh = 0; menu.step(dt); return; } fresh += dt; const p = inp.pointer; if (p.pressed && fresh > 0.1) { let best = -1, least = 62; for (const a of rings) { const g = Math.hypot(a.x - p.x, (a.y - p.y) * 1.3); if (g < least) { least = g; best = a.state.q as number; } } if (best >= 0) { drop(best); return; } if (p.y < -290) { const i = THING.findIndex((_, k) => { const [x, y] = place(k); return Math.abs(p.x - x) < 49 && Math.abs(p.y - y) < 61; }); if (i >= 0) { pick(i); fresh = 0; } else if (p.y < -530) { ctx.goto('title'); } } }
    const st = inp.stick('move'), dx = st.x > 0.5 ? 1 : st.x < -0.5 ? -1 : 0, dy = st.y > 0.5 ? 1 : st.y < -0.5 ? -1 : 0, now = `${dx},${dy}`; if (now !== held && (dx || dy)) { const from = town.slot(slot); let best = -1, least = 1e9; for (const a of rings) { const gx = a.x - from[0], gy = a.y - from[1], along = gx * dx + gy * dy, g = along + (Math.abs(gx * dy) + Math.abs(gy * dx)) * 1.6; if (along > 8 && g < least) { least = g; best = a.state.q as number; } } if (best >= 0) { slot = best; hear(ctx, 'tap', 0.4, 1.2); } } held = now;
    if (fresh > 0.25 && (inp.pressed('ok') || inp.pressed('a1'))) drop(slot); else if (inp.pressed('back') || inp.pressed('pause')) { placing = false; sel = -1; showRings(); paint(); say(TEXT.buy[lang]); } }); rise(ctx);
}

// ───────── The year is over ─────────

export function enterEnd(ctx: Ctx): void {
  const lang = L(ctx), s = load(ctx); calm(ctx); const town = new Town(ctx, { season: 3, day: DAYS[27], oy: -30, put: s.put, open: true, boat: true }), late = [0, 2, 1, 1, 0]; let t = 0; hear(ctx, 'won', 0.8);
  pic(ctx, 'plate', 0, 500, 40, { width: 690, height: 150 }); text(ctx, 0, 502, TEXT.end[lang], lang === 'en' ? 36 : 40, 41, { width: 640, color: '#ffe9ad' }); pic(ctx, 'say', 0, -402, 40, { width: 660, height: 170 }); text(ctx, 0, -400, TEXT.end2[lang], 30, 41, { color: NIGHT, width: 580 }); void CORAL; void NAME;
  const menu = new Menu(ctx, [{ x: 0, y: -560, w: 420, h: 114, size: 40, image: 'btn_main', label: TEXT.on[lang], pick: () => ctx.goto('title') }]); loop(ctx, (dt) => { t += dt * 0.7; if (t > LAST + 1) t = 0; menu.step(dt); town.glad = new Set([0, 1, 2, 3, 4]); town.show(clamp(t, 0, LAST), late, dt); }); rise(ctx);
}
