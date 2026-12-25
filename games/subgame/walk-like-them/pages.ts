// Title, the walls with their paintings, the corner before a street, the stall, the nights without a name, the letter, walking as another, the ends.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ready } from './art';
import { boxOf, fit, type Item, keep, L, load, Menu, NIGHT, PALE, pic, put, rise, type Saved, text } from './kit';
import { GROUND, partsOf, Person } from './line';
import type { Who } from './people';
import { GUIDES, invitation, nightStreet, type Sign, SIGNS, STREETS, type Ware, WARES } from './rules';
import { hear } from './sounds';
import { ENDING, GUIDE, LETTER, OPEN, ROLE, SIGN, STREET, TITLE, UI, UMBRELLA, WARE } from './words';

/** Night paper, moon and roofs; the ground too if people stand on it. */
function night(ctx: Ctx, ground = true): void { ready(ctx, ['paper', 'moon', 'far', 'ground']); pic(ctx, 'paper', 0, 0, -60, { width: 1900, height: 740 }); pic(ctx, 'moon', 440, 250, -59); for (const i of [-1, 0, 1]) { pic(ctx, 'far', i * 1280, 30, -58); if (ground) pic(ctx, 'ground', i * 1280, -264, -40, { width: 1284, height: 250 }); } }
const steps = (ctx: Ctx, fn: (dt: number) => void): Actor => ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => fn(dt) });
const button = (label: string, x: number, y: number, pick: () => void, w = 264, more: Partial<Item> = {}): Item => ({ x, y, w, h: 86, image: 'btn', label, size: fit(label, w - 52, 32, 22), pick, ...more });
/** A warm edge round the card that is chosen; buttons have their own. */
function edge(ctx: Ctx, menu: () => Menu, layer = 4): () => void { const a = boxOf(ctx, 0, 0, 1, 1, layer, '#f29a3c'); return () => { const q = menu().item; a.visible = !!q && !q.image; if (q) { a.x = q.x; a.y = q.y; a.scaleX = q.w + 14; a.scaleY = q.h + 14; } }; }
const heading = (ctx: Ctx, v: string, y = 300, size = 54, x = 0, width?: number): Actor => text(ctx, x, y, v, size, 20, { font: 'title', color: PALE, outline: { color: NIGHT, width: 7 }, width });

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), save = load(ctx); night(ctx); ready(ctx, ['w_shop', 'w_door', 'w_tile', 'btn', 'btn_on', 'dark']); (['w_tile', 'w_shop', 'w_door', 'w_tile'] as const).forEach((n, i) => pic(ctx, n, -960 + i * 640, 85, -42));
  // A line passes for ever; you are in the middle of it.
  const who: Who[] = ['plain', 'jar', 'me', 'kids', 'elder', 'umbrella', 'long'], folk = who.map((w, i) => ({ p: new Person(ctx, w, 2 + (7 - i), w === 'me', w === 'me' ? 1.1 : 1), x: (i - 2) * 178 - 60, w }));
  const v = TITLE[lang]; text(ctx, 0, 262, v, lang === 'en' ? 92 : 104, 60, { font: 'title', color: PALE, outline: { color: NIGHT, width: 9 } }); pic(ctx, 'dark', 0, 182, 59, { width: lang === 'en' ? 700 : 560, height: 56 }); text(ctx, 0, 182, UI.sub[lang], 28, 60, { color: PALE });
  const fresh = save.best[0] < 0, items: Item[] = [button(fresh ? UI.start[lang] : UI.go[lang], 0, -272, () => { if (fresh) ctx.goto('street', { street: 0, place: 6 }); else ctx.goto('corner', { street: Math.min(11, save.open - 1) }); }, 330)]; if (!fresh) items.push(button(UI.wall[lang], 330, -272, () => ctx.goto('wall'), 270));
  const menu = new Menu(ctx, items); let t = 0, f = 0;
  steps(ctx, (dt) => { t += dt; menu.step(dt); const m = t % 9; folk.forEach((q, i) => q.p.put(q.x, GROUND + 30 - (q.w === 'me' ? 14 : 0), { walk: true, act: 'none', high: 0, foot: t / 0.55 + (i % 2) * 0.5, face: q.w === 'elder' && m > 6 ? (m > 6.5 && m < 8.5 ? 2 : 1) : 0 }, dt)); if (Math.floor(t / 0.55) !== f) { f = Math.floor(t / 0.55); hear(ctx, 'step', 0.3); } }); rise(ctx);
}

export function enterWall(ctx: Ctx): void {
  const lang = L(ctx), save = load(ctx), last = save.ended; night(ctx, false); const names = ['btn', 'btn_on', 'blank', 'lock', 'seal', 'grain', 'card', 'dark']; for (let i = 0; i < 12; i++) if (save.best[i] >= 0) names.push(`wall${i}_${save.best[i]}`); ready(ctx, names);
  pic(ctx, 'dark', 0, 306, 9, { width: 620, height: 76 }); text(ctx, -60, 307, UI.wall[lang], 42, 10, { font: 'title', color: PALE }); pic(ctx, 'grain', 170, 306, 10); text(ctx, 226, 306, String(save.rice), 32, 10, { color: PALE }); const tip = text(ctx, 0, -248, '', 25, 61, { color: PALE }), items: Item[] = [];
  for (let i = 0; i < 12; i++) {
    const x = -490 + (i % 6) * 196, y = 146 - Math.floor(i / 6) * 238, open = i < save.open; pic(ctx, 'card', x, y, 5, { width: 184, height: 224 }); pic(ctx, save.best[i] >= 0 ? `wall${i}_${save.best[i]}` : 'blank', x, y + 22, 6, { width: 122, height: 158 }); if (!open) { boxOf(ctx, x, y, 174, 212, 7, '#26303a88'); pic(ctx, 'lock', x, y + 26, 8); } if (save.seal[i]) pic(ctx, 'seal', x + 62, y + 78, 8, { width: 50, height: 50 }).angle = 8;
    const long = fit(STREET[i][lang], 172, 27, 10) < 22; text(ctx, x, y - (long ? 78 : 82), STREET[i][lang], long ? 24 : fit(STREET[i][lang], 172, 27, 22), 8, { ...(open ? {} : { color: PALE }), ...(long ? { width: 176 } : {}) }); items.push({ x, y, w: 184, h: 224, stay: true, off: !open, pick: () => { if (open) ctx.goto('corner', { street: i }); else tip.setText(UI.locked[lang]); } });
  }
  const more = (k: 'night' | 'roles', x: number, w: number): Item => button(UI[k][lang], x, -302, () => { if (last) ctx.goto(k); else tip.setText(UI.after[lang]); }, w, { off: !last, stay: true });
  items.push(button(UI.back[lang], -490, -302, () => ctx.goto('title'), 220), button(UI.shop[lang], -240, -302, () => ctx.goto('stall', { street: Math.min(11, save.open - 1) }), 220), more('night', 60, 320), more('roles', 390, 310));
  const menu = new Menu(ctx, items, Math.min(11, save.open - 1), () => ctx.goto('title')), rim = edge(ctx, () => menu); steps(ctx, (dt) => { menu.step(dt); rim(); }); rise(ctx);
}

/** Before a street: whom to walk behind, what is on the slips, and one line from somebody. */
export function enterCorner(ctx: Ctx, data?: unknown): void {
  const s = Math.min(11, (data as { street?: number })?.street ?? 0), lang = L(ctx), save = load(ctx), def = STREETS[s], slips = save.own.notes, known = SIGNS.filter((r) => save.known.includes(r)), [who, line] = OPEN[s], w = who as Who, low = save.ended ? 3 : 4, first = s === 11; let place = Math.max(low, Math.min(9, save.place));
  // What is on the slips stays; empty ones are filled with what this street needs.
  const need = def.rules.filter((r) => known.includes(r)); let mine = save.slips.filter((r) => known.includes(r)).slice(0, slips); if (!mine.some((r) => need.includes(r))) mine = need.slice(0, slips); for (const r of need) if (mine.length < slips && !mine.includes(r)) mine.push(r);
  night(ctx); ready(ctx, ['sheet', 'say', 'btn', 'btn_on', 'arrow', 'arrow_l', ...known.map((r) => 'g_' + r), ...partsOf(w)]); heading(ctx, STREET[s][lang], 296, fit(STREET[s][lang], 500, 58, 36), -300, 640);
  const p = new Person(ctx, w, 6, w === 'me', 1.12); pic(ctx, 'say', -318, 186, 20, { width: 560, height: 116 }); text(ctx, -318, 187, line[lang], fit(line[lang], 960, 30, 25), 21, { width: 500 });
  const X = 300, tall = slips ? 490 : 300, top = 90, y0 = top + tall / 2; pic(ctx, 'sheet', X, top, 10, { width: 640, height: tall }); const ahead = first ? null : text(ctx, X, y0 - 102, '', 32, 12, { width: 290 });
  if (first) text(ctx, X, y0 - 100, STREET[11][lang], 44, 12, { font: 'title' }); else { text(ctx, X, y0 - 46, UI.place[lang], fit(UI.place[lang], 540, 32, 26), 12); text(ctx, X, y0 - 176, UI.more[lang], fit(UI.more[lang], 1000, 26, 24), 12, { width: 570 }); }
  const items: Item[] = [button(UI.start[lang], X + 160, -262, () => { save.place = place; save.slips = mine; keep(ctx, save); ctx.goto('street', { street: s, place }); }, 300), button(UI.shop[lang], X - 110, -262, () => ctx.goto('stall', { street: s }), 210), button(UI.wall[lang], X - 340, -262, () => ctx.goto('wall'), 220)];
  if (!first) for (const f of [-1, 1]) items.push({ x: X + f * 210, y: y0 - 104, w: 84, h: 84, image: f < 0 ? 'arrow_l' : 'arrow', stay: true, pick: () => { place = Math.max(low, Math.min(9, place + f)); show(); } });
  const marks: { r: Sign; a: Actor; i: number }[] = []; if (slips) { const ys = y0 - 246; text(ctx, X, ys, put(UI.notes[lang], slips), 27, 12); known.forEach((r, i) => { const n = Math.min(7, known.length), x = X - ((n - 1) * 78) / 2 + (i % 7) * 78, y = ys - 60 - Math.floor(i / 7) * 80, a = boxOf(ctx, x, y, 72, 74, 11, '#f0b265'); marks.push({ r, a, i: items.length }); pic(ctx, 'g_' + r, x, y, 13, { width: 56, height: 56 }); items.push({ x, y, w: 76, h: 78, stay: true, pick: () => { if (mine.includes(r)) mine = mine.filter((q) => q !== r); else { mine = [...mine, r]; if (mine.length > slips) mine.shift(); } show(); } }); }); }
  const show = (): void => { ahead?.setText(put(UI.nth[lang], place)); for (const m of marks) m.a.visible = mine.includes(m.r); }; show(); const menu = new Menu(ctx, items, 0, () => ctx.goto('wall')), tip = text(ctx, X, -186, '', 26, 21, { color: NIGHT }), rim = [0, 1, 2, 3].map(() => boxOf(ctx, 0, 0, 1, 1, 14, '#a8442f')); let t = 0;
  steps(ctx, (dt) => { t += dt; menu.step(dt); const m = marks.find((q) => q.i === menu.index), q = menu.item!; rim.forEach((a, k) => { a.visible = !!m; const v = k < 2; a.x = q.x + (v ? (k ? 38 : -38) : 0); a.y = q.y + (v ? 0 : k === 2 ? 38 : -38); a.scaleX = v ? 4 : 80; a.scaleY = v ? 80 : 4; }); tip.setText(m ? SIGN[m.r as keyof typeof SIGN][lang] : ''); p.put(-440, GROUND - 6, { walk: false, act: 'none', high: 0, foot: t, face: w === 'elder' || w === 'asker' ? 2 : 0 }, dt); }); hear(ctx, 'page', 0.5); rise(ctx);
}

export function enterStall(ctx: Ctx, data?: unknown): void {
  const street = (data as { street?: number })?.street ?? 0, lang = L(ctx), save = load(ctx), leave = (): void => ctx.goto(save.best[0] < 0 ? 'title' : 'corner', { street }); night(ctx); ready(ctx, ['btn', 'btn_on', 'grain', 'dark', 'card', ...WARES.map((q) => 'ware_' + q.id), ...partsOf('jar')]);
  const seller = new Person(ctx, 'jar', 4, false, 1.1); pic(ctx, 'dark', -80, 300, 9, { width: 560, height: 80 }); text(ctx, -160, 301, UI.shop[lang], 48, 10, { font: 'title', color: PALE }); pic(ctx, 'grain', 40, 300, 10); const purse = text(ctx, 104, 300, String(save.rice), 34, 10, { color: PALE }); pic(ctx, 'dark', 100, -180, 21, { width: 960, height: 78 }); const tip = text(ctx, 100, -178, '', 28, 22, { color: PALE, width: 900 }), items: Item[] = [], redraw: (() => void)[] = []; let shown: Ware | '' = '', over = 0; const say = (v: string): void => { tip.setText(v); over = 1.8; shown = ''; };
  WARES.forEach((q, i) => {
    const x = -270 + i * 186, y = 60, dot = (r: number, color: string, l: number): Actor[] => q.price.map((_p, k) => ctx.world.spawn({ x: x + (k - (q.price.length - 1) / 2) * 26, y: y - 54, layer: l, shape: { kind: 'circle', radius: r, color } })); pic(ctx, 'card', x, y, 5, { width: 180, height: 330 }); pic(ctx, 'ware_' + q.id, x, y + 74, 6); text(ctx, x, y - 14, WARE[q.id][0][lang], fit(WARE[q.id][0][lang], 164, 30, 22), 6); dot(9, '#c9bda3', 6); const full = dot(8, '#a8442f', 6.1), price = text(ctx, x, y - 108, '', 30, 6, { width: 160 }), g = pic(ctx, 'grain', x - 38, y - 108, 6);
    redraw.push(() => { const k = save.own[q.id], c = q.price[k], shut = save.open <= q.from; full.forEach((a, j) => (a.visible = j < k)); g.visible = c !== undefined && !shut; price.x = g.visible ? x + 18 : x; price.setText(c === undefined ? UI.sold[lang] : shut ? put(UI.later[lang], q.from + 1) : String(c)); });
    items.push({ x, y, w: 180, h: 330, stay: true, pick: () => { const k = save.own[q.id], c = q.price[k]; if (c === undefined) say(UI.sold[lang]); else if (save.open <= q.from) { hear(ctx, 'nope'); say(put(UI.later[lang], q.from + 1)); } else if (save.rice < c) { hear(ctx, 'nope'); say(`${WARE[q.id][1][lang]} ${put(UI.poor[lang], c - save.rice)}`); } else { save.rice -= c; save.own[q.id]++; keep(ctx, save); hear(ctx, 'buy'); ctx.platform.event('buy', { ware: q.id, level: k + 1 }); redraw.forEach((f) => f()); purse.setText(String(save.rice)); shown = ''; } } });
  });
  items.push(button(UI.back[lang], 380, -282, leave)); redraw.forEach((f) => f()); const menu = new Menu(ctx, items, 0, leave), rim = edge(ctx, () => menu); let t = 0;
  steps(ctx, (dt) => { t += dt; over -= dt; menu.step(dt); rim(); const id = WARES[menu.index]?.id ?? ''; if (over <= 0 && id !== shown) { shown = id; tip.setText(id ? WARE[id][1][lang] : ''); } seller.put(-530, GROUND - 6, { walk: false, act: 'none', high: 0, foot: t, face: 2 }, dt); }); rise(ctx);
}

export function enterNight(ctx: Ctx): void {
  const lang = L(ctx), save = load(ctx); night(ctx); ready(ctx, ['card', 'btn', 'btn_on', 'dark', 'i_bow', 'i_lift', 'i_turn', 'i_stop', ...SIGNS.map((r) => 'g_' + r), ...GUIDES.map((g) => `${g}_h2`)]); heading(ctx, UI.night[lang]); pic(ctx, 'dark', 0, 232, 9, { width: 760, height: 62 }); text(ctx, 0, 232, UI.pickCard[lang], fit(UI.pickCard[lang], 700, 28, 24), 10, { color: PALE });
  const all = Array.from({ length: 30 }, (_, i) => i), left = all.filter((i) => !save.cards.includes(i)), cards = ctx.random.shuffle([...(left.length >= 3 ? left : all)]).slice(0, 3), items: Item[] = [];
  cards.forEach((id, i) => {
    const v = invitation(id), x = -350 + i * 350, y = 10, c = nightStreet(v, 0).change![v.odd]!, does = [...(c.stop ? ['i_stop'] : []), ...(c.act !== 'none' ? ['i_' + c.act] : [])]; pic(ctx, 'card', x, y, 5, { width: 320, height: 370 }); text(ctx, x, y + 142, UI.changed[lang], 32, 6, { font: 'title' }); pic(ctx, 'g_' + v.odd, x - 90, y + 70, 6, { width: 92, height: 92 }); does.forEach((n, k) => pic(ctx, n, x + (does.length > 1 ? 16 + k * 78 : 60), y + 70, 6, { width: 80, height: 87 }));
    v.rules.filter((r) => r !== v.odd).forEach((r, k) => pic(ctx, 'g_' + r, x - 112 + k * 56, y - 24, 6, { width: 48, height: 48 })); pic(ctx, `${v.guide}_h2`, x - 96, y - 122, 6, { width: 90, height: 90 }); text(ctx, x + 46, y - 116, GUIDE[v.guide][lang], fit(GUIDE[v.guide][lang], 380, 26, 24), 6, { width: 196 });
    items.push({ x, y, w: 320, h: 370, pick: () => { save.known = [...new Set([...save.known, ...v.rules])]; keep(ctx, save); ctx.goto('street', { street: 0, place: save.place, card: id, night: 0 }); } });
  });
  items.push(button(UI.back[lang], -330, -270, () => ctx.goto('wall'), 240), button(UI.box[lang], 0, -270, () => ctx.goto('box'), 300)); const far = put(UI.best[lang], save.far); pic(ctx, 'dark', 350, -270, 9, { width: 330, height: 66 }); text(ctx, 350, -270, far, fit(far, 290, 28, 22), 10, { color: PALE });
  const menu = new Menu(ctx, items, 1, () => ctx.goto('wall')), rim = edge(ctx, () => menu); steps(ctx, (dt) => { menu.step(dt); rim(); }); hear(ctx, 'page'); rise(ctx);
}

/** The backs of the invitations, five on a page: in order they are a letter. */
export function enterBox(ctx: Ctx): void {
  const lang = L(ctx), save = load(ctx); night(ctx, false); ready(ctx, ['sheet', 'btn', 'btn_on', 'arrow', 'arrow_l']); heading(ctx, UI.box[lang], 312, 52); pic(ctx, 'sheet', 0, 20, 5, { width: 960, height: 490 }); let page = 0; const lines = Array.from({ length: 5 }, (_, i) => text(ctx, 0, 190 - i * 84, '', 28, 6, { width: 860 })), num = text(ctx, 0, -190, '', 26, 6);
  const show = (): void => { lines.forEach((a, i) => { const k = page * 5 + i, ok = save.cards.includes(k); a.setText(ok ? LETTER[k][lang] : UI.missing[lang]); a.alpha = ok ? 1 : 0.6; }); num.setText(`${page + 1} / 6 · ${put(UI.kept[lang], save.cards.length)}`); }, turn = (f: number) => (): void => { page = (page + f + 6) % 6; hear(ctx, 'page'); show(); }; show();
  const menu = new Menu(ctx, [button(UI.back[lang], 0, -292, () => ctx.goto('night')), { x: -560, y: 20, w: 92, h: 92, image: 'arrow_l', stay: true, pick: turn(-1) }, { x: 560, y: 20, w: 92, h: 92, image: 'arrow', stay: true, pick: turn(1) }], 0, () => ctx.goto('night')); let held = 0; steps(ctx, (dt) => { menu.step(dt); const x = ctx.input.stick('move').x, d = x > 0.6 ? 1 : x < -0.6 ? -1 : 0; if (d && d !== held) { turn(d)(); menu.index = 0; } held = d; }); rise(ctx);
}

export function enterRoles(ctx: Ctx): void {
  const lang = L(ctx), save = load(ctx); night(ctx); ready(ctx, ['card', 'btn', 'btn_on', 'seal', ...partsOf('drum'), ...partsOf('shoes')]); heading(ctx, UI.roles[lang]); const who = ['drum', 'shoes'] as const, items: Item[] = [], street = (): number => ctx.random.pick([2, 3, 4, 5, 6]);
  const folk = who.map((w, i) => { const x = -290 + i * 580; pic(ctx, 'card', x, 30, 3, { width: 520, height: 440 }); text(ctx, x + 80, 170, ROLE[w][0][lang], fit(ROLE[w][0][lang], 320, 38, 28), 6, { font: 'title', width: 340 }); text(ctx, x + 90, 40, ROLE[w][1][lang], 28, 6, { width: 270 }); if (save.role[w]) pic(ctx, 'seal', x + 200, -110, 7, { width: 80, height: 80 }).angle = 9; items.push({ x, y: 30, w: 520, h: 440, pick: () => ctx.goto('street', { street: street(), place: 6, role: w }) }); return new Person(ctx, w, 5, false, 1.05); });
  items.push(button(UI.back[lang], 0, -290, () => ctx.goto('wall'))); const menu = new Menu(ctx, items, 0, () => ctx.goto('wall')), rim = edge(ctx, () => menu, 2); let t = 0; steps(ctx, (dt) => { t += dt; menu.step(dt); rim(); folk.forEach((p, i) => p.put(-440 + i * 580, -150, { walk: true, act: 'none', high: 0, foot: t / 0.55 - (i ? 0 : 0.28), face: 0 }, dt)); }); rise(ctx);
}

/** home: the red gate of the two sisters; umbrella: the one who never turned round. */
export function enterEnd(ctx: Ctx, data?: unknown): void {
  const home = ((data as { kind?: string })?.kind ?? 'home') === 'home', lang = L(ctx), save: Saved = load(ctx), lines = home ? ENDING : UMBRELLA; night(ctx); ready(ctx, ['w_home', 's_homegate', 'child', 'dark', 'btn', 'btn_on']); for (const i of [-1, 0, 1]) pic(ctx, 'w_home', i * 640, 85, -42); if (home) { pic(ctx, 's_homegate', 120, -20, -41); ctx.audio.music('home', { volume: 0.5, fade: 2 }); save.ended = true; keep(ctx, save); }
  const me = new Person(ctx, 'me', 20, true, 1.1), other = home ? null : new Person(ctx, 'umbrella', 10, false, 1.1), ning = home ? pic(ctx, 'child', 420, GROUND + 84, 19) : null, behind = (['kids', 'elder', 'plain', 'jar'] as Who[]).map((w, i) => new Person(ctx, w, 2 + i)); if (ning) { ning.alpha = 0; void ning.tween({ alpha: 1, x: 190 }, 3); }
  pic(ctx, 'dark', 0, 262, 60, { width: 1060, height: 96 }); const words = text(ctx, 0, 263, lines[0][lang], 32, 61, { color: PALE, width: 980 }); let n = 0, t = 0, since = 0; const menu = new Menu(ctx, [button(UI.go[lang], 440, -282, () => { n++; since = 0; if (n < 3) { words.setText(lines[n][lang]); hear(ctx, 'page', 0.6); } else ctx.goto(home ? 'wall' : 'roles'); }, 264, { stay: true })]);
  steps(ctx, (dt) => { t += dt; since += dt; if (since > 0.4) menu.step(dt); me.put(-30, GROUND - 10, { walk: false, act: home && t > 1 && t < 3 ? 'bow' : 'none', high: 0, foot: t, face: home && n > 0 ? 2 : 0 }, dt); other?.put(300, GROUND, { walk: false, act: n > 0 ? 'turn' : 'none', high: 0, foot: t, face: n > 1 ? 2 : n > 0 ? 1 : 0 }, dt); behind.forEach((p, i) => p.put(-230 - i * 160, GROUND, { walk: false, act: home && t > 1.5 + i * 0.55 ? 'bow' : 'none', high: 0, foot: t, face: 0 }, dt)); }); rise(ctx);
}
