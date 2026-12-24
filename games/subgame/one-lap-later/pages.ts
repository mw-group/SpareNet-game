// The pages round the planets: title, the vine with twelve stars, the workshop under the old scale, the sheet after a landing.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { POSES, ready, SMALL } from './art';
import { badgeSum, clamp, coatsOf, EDGE, helpLine, type Item, keep, L, load, Menu, PAPER, pic, rise, type Saved, text } from './kit';
import { PLANETS } from './planets';
import type { Ended, PlayData } from './play';
import { PARTS } from './rules';
import { Globe, LOW, sizeOf } from './scene';
import { hear } from './sounds';
import { fill, KINDS, PARTS_TEXT, SCALE_SAYS, STARS, TEXT } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, n: number): Actor => { pic(ctx, 'plate_s', 262, 590, 40); pic(ctx, 'core', 206, 594, 41); return text(ctx, 280, 595, String(n), 32, 41, { font: 'num' }); };
const coatNow = (s: Saved): number => Math.min(s.coat, coatsOf(s) - 1);
const head = (ctx: Ctx, words: string): void => { text(ctx, -330, 594, words, 50, 20, { font: 'sign', align: 'left', outline: { color: '#1b1f3f', width: 8 } }); };

/** Big letters on scraps of paper, laid by hand: no two at the same angle. */
function letters(ctx: Ctx, words: string, y: number, size: number, step: number): void {
  const list = [...words], x0 = -((list.length - 1) * step) / 2;
  list.forEach((ch, i) => {
    if (ch === ' ') return; const x = x0 + i * step, dy = (i % 2 ? -1 : 1) * 8, box = pic(ctx, i % 2 ? 'tag_on' : 'tag', x, y + dy, 20 + i * 0.1, { width: Math.max(step * 1.1, size * 1.05), height: size * 1.36 }), t = text(ctx, x, y + dy, ch, size, 20.05 + i * 0.1, { font: 'sign', color: i % 2 ? '#a02f4e' : '#33284a' });
    box.angle = t.angle = ((i * 37 + words.length * 5) % 13) - 6;
  });
}

// ───────── Title ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), saved = load(ctx), first = saved.won === 0, coat = coatNow(saved), open = saved.won >= 12; ctx.platform.mayLeave(true);
  ready(ctx, SMALL); ready(ctx, POSES.map((p) => `xiaoman${coat}_${p}`)); pic(ctx, 'sky0', 0, 0, 0); ctx.audio.music('song', { volume: 0.34 });
  const rows = { en: ['One Lap', 'Later'], ja: ['撃ったら', '一周'], zh: ['子弹', '绕一圈'] }[lang]; rows.forEach((r, i) => letters(ctx, r, 536 - i * (lang === 'en' ? 126 : 160), lang === 'en' ? 86 : 112, lang === 'en' ? 88 : 140));
  pic(ctx, 'plate_l', 0, 266, 18, { width: 650, height: 66 }); text(ctx, 0, 270, TEXT.tagline[lang], lang === 'ja' ? 26 : 28, 19);
  // The whole game in one picture: she stands, the bean comes round hotter, she jumps, the bug bursts.
  const globe = new Globe(ctx, 0, 'planet_title', -158), girl = pic(ctx, `xiaoman${coat}_stand`, 0, 0, 12, { width: 104, height: 111 }), shade = pic(ctx, 'shadow', 0, 0, 8, { width: 74, height: 18 }), bean = pic(ctx, 'bean1', 0, 0, 11, { width: 62, height: 62 }), bug = pic(ctx, 'fuzz0', 0, 0, 9, { width: 74, height: 68 }), sparks = fx(ctx, { layer: 30 });
  const tail = Array.from({ length: 6 }, (_, i) => pic(ctx, 'tail1', 0, 0, 10, { width: 22 - i * 2.6, height: 22 - i * 2.6 }));
  let t = 0, clock = 0, heat = 0, popped = false, pose = '', note: Actor[] = [];
  const go = (scene: string, data?: unknown) => (): void => ctx.goto(scene, data);
  const say = (): void => { for (const a of note) a.kill(); const l = [pic(ctx, 'plate_l', 0, -330, 70), text(ctx, 0, -326, TEXT.endlessShut[lang], 28, 71)]; note = l; ctx.time.after(2.2, () => { for (const a of l) if (a.alive) a.kill(); }); };
  const items: Item[] = [{ x: 0, y: first ? -470 : -436, w: 420, h: 120, size: 48, image: 'btn_main', label: TEXT.start[lang], pick: first ? go('play', { no: 0 } satisfies PlayData) : go('map') }];
  if (!first) items.push({ x: -230, y: -540, w: 222, h: 84, size: 28, image: 'btn_side', label: TEXT.shop[lang], pick: go('shop') }, { x: 0, y: -540, w: 222, h: 84, size: lang === 'zh' ? 28 : 24, image: 'btn_good', label: TEXT.endless[lang], off: !open, stay: !open, pick: open ? go('play', { no: 0, endless: true } satisfies PlayData) : say }, { x: 230, y: -540, w: 222, h: 84, size: 28, image: 'btn_side', label: TEXT.rank[lang], stay: true, pick: () => ctx.platform.rank.show() });
  helpLine(ctx, 0, -607, { keys: TEXT.keys[lang], pad: TEXT.pad[lang], touch: TEXT.touch[lang] });
  const menu = new Menu(ctx, items);
  loop(ctx, (dt) => {
    clock += dt; t += dt; menu.step(dt); globe.follow(0, dt);
    const a = 8 + t * 120, hit = t >= 3.5, u = clamp((t - 2.66) / 0.5, 0, 1), h = u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0, now = a >= 360 ? 3 : a >= 180 ? 2 : 1, p = h > 0 ? 'jump' : hit ? 'glad' : 'stand';
    if (now !== heat) { heat = now; bean.setImage(`bean${now}`); for (const x of tail) x.setImage(`tail${now}`); }
    if (p !== pose) { pose = p; girl.setImage(`xiaoman${coat}_${p}`); }
    globe.set(girl, 0, 52 + h * 104); globe.set(shade, 0, 2); bean.visible = !hit; globe.set(bean, a, LOW); tail.forEach((x, i) => { x.visible = !hit; x.alpha = 0.75 - i * 0.11; globe.set(x, a - Math.min(a - 8, 6 + i * 4.4), LOW); });
    bug.visible = !hit && t > 1.4; bug.scaleX = -1; globe.set(bug, 78 - clamp(t - 1.9, 0, 2) * 6, 30 + Math.max(0, 1.9 - t) * 500); bug.setImage(`fuzz${Math.floor(clock * 5) % 2}`);
    if (hit && !popped) { popped = true; sparks.burst([{ look: 'paper', count: 16, life: [0.5, 1], speed: [90, 330], size: [22, 12], color: ['#9a62b8', '#b883d2', '#fff1d6'], pickColor: true, spin: [120, 500], gravity: 260, alpha: [1, 1, 0] }], bug.x, bug.y); }
    if (t > 5) { t = 0; popped = false; }
  });
  rise(ctx);
}

// ───────── Twelve stars on a vine ─────────

export function enterMap(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), saved = load(ctx), open = Math.min(12, saved.won + 1), all = badgeSum(saved) === 36; let sel = clamp((raw as { at?: number } | undefined)?.at ?? saved.won, 0, open - 1); ctx.platform.mayLeave(true);
  ready(ctx, SMALL); ready(ctx, ['sheet_s']); pic(ctx, 'sky0', 0, 0, 0); ctx.audio.music('song', { volume: 0.3 }); head(ctx, TEXT.map[lang]); purse(ctx, saved.cores);
  pic(ctx, 'plate_s', 82, 590, 40); pic(ctx, 'badge0', 26, 594, 41, { width: 42, height: 42 }); text(ctx, 102, 595, `${badgeSum(saved)}/36`, 28, 41, { font: 'num' });
  const at = (i: number): [number, number] => { const row = Math.floor(i / 3), k = i % 3, col = row % 2 ? 2 - k : k; return [(col - 1) * 220 + (row % 2 ? 14 : -14), -110 + row * 190 + (col === 1 ? 26 : 0)]; };
  // The vine: dots from star to star, bright as far as she has come.
  for (let i = 0; i < 11; i++) { const [a, b] = at(i), [x, y] = at(i + 1), climb = i % 3 === 2; for (let k = 1; k < 7; k++) { const f = k / 7, bend = Math.sin(f * Math.PI), d = pic(ctx, i < saved.won ? 'tail2' : 'tail1', a + (x - a) * f + (climb ? bend * 44 * Math.sign(a) : 0), b + (y - b) * f + (climb ? 0 : bend * 14), 2, { width: 12, height: 12 }); d.alpha = i < saved.won ? 0.9 : 0.3; } }
  const fruit: Actor[] = [], items: Item[] = [];
  for (let i = 0; i < 12; i++) {
    const [x, y] = at(i), shut = i >= open, big = PLANETS[i].boss ? 142 : 118; if (all) pic(ctx, 'up', x, y + big / 2 + 6, 4, { width: 44, height: 44 });
    const f = pic(ctx, `fruit${i}`, x, y, 5, { width: big, height: big }); f.angle = i * 40; fruit.push(f); if (shut) { f.alpha = 0.3; pic(ctx, 'lock', x, y, 7); }
    if (i < saved.won) for (let k = 0; k < 3; k++) pic(ctx, saved.badges[i] & (1 << k) ? `badge${k}` : `badge${k}_off`, x - 36 + k * 36, y - big / 2 - 8, 8, { width: 40, height: 40 });
    items.push({ x, y, w: 160, h: 170, stay: true, off: shut, pick: () => { if (shut) return; if (sel === i && ctx.input.device !== 'touch') ctx.goto('play', { no: i } satisfies PlayData); else { sel = i; info(); } } });
  }
  const ring = pic(ctx, 'ring', 0, 0, 6, { width: 160, height: 160 }); pic(ctx, 'sheet_s', 0, -372, 10, { width: 690, height: 250 }); let card: Actor[] = [];
  const info = (): void => {
    for (const a of card) a.kill(); const p = PLANETS[sel], kind = p.boss ?? p.fresh ?? 'fuzz', [w, h] = sizeOf(kind), k = Math.min(1.5, 130 / h, 150 / w), box = { ...PAPER, align: 'left' as const };
    card = [pic(ctx, `${kind}0`, -236, -372, 12, { width: w * k, height: h * k }), text(ctx, -136, -306, STARS[sel][lang], lang === 'en' ? 32 : 38, 12, { ...box, font: 'sign', width: 330 }), text(ctx, -136, -354, KINDS[kind].name[lang], 28, 12, { ...box, color: '#a02f4e', width: 330 }), text(ctx, -136, -418, KINDS[kind].tip[lang], 26, 12, { ...box, width: 436 })];
    for (let i = 0; i < 3; i++) card.push(pic(ctx, saved.badges[sel] & (1 << i) ? `badge${i}` : `badge${i}_off`, 190 + i * 52, -308, 12, { width: 50, height: 50 }));
  };
  items.push({ x: -226, y: -562, w: 210, h: 98, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 0, y: -562, w: 218, h: 98, size: 28, image: 'btn_good', label: TEXT.shop[lang], pick: () => ctx.goto('shop') }, { x: 228, y: -562, w: 212, h: 98, size: 38, image: 'btn_main', label: TEXT.go[lang], pick: () => ctx.goto('play', { no: sel } satisfies PlayData) });
  const menu = new Menu(ctx, items, sel, () => ctx.goto('title')); info(); let was = sel, c = 0;
  loop(ctx, (dt) => { c += dt; menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < open && was !== sel) { sel = was; info(); } } const [x, y] = at(sel); ring.x = x; ring.y = y; ring.scaleX = ring.scaleY = (PLANETS[sel].boss ? 1.12 : 1) + Math.sin(c * 4) * 0.025; fruit[sel].angle += dt * 14; });
  rise(ctx);
}

// ───────── Workshop ─────────

export function enterShop(ctx: Ctx): void {
  const lang = L(ctx), saved = load(ctx), sparks = fx(ctx, { layer: 90 }); let sel = 0, mood = 0, coat = coatNow(saved), n = badgeSum(saved) % SCALE_SAYS.length; ctx.platform.mayLeave(true);
  ready(ctx, SMALL); ready(ctx, ['sheet_s', `xiaoman${coat}_stand`]); pic(ctx, 'sky2', 0, 0, 0); ctx.audio.music('song', { volume: 0.3 }); head(ctx, TEXT.shop[lang]); const money = purse(ctx, saved.cores);
  // The old scale hangs from the top edge; she stands beside him and wears the coat.
  const scale = pic(ctx, 'scale0', -196, 388, 9, { width: 280, height: 265 }); pic(ctx, 'shadow', 130, 266, 9, { width: 110, height: 20 }); const girl = pic(ctx, `xiaoman${coat}_stand`, 130, 334, 10, { width: 132, height: 141 });
  pic(ctx, 'plate_t', 134, 474, 11, { width: 420, height: 124 }); let speech = text(ctx, 134, 476, '', 26, 12);
  const talk = (words = SCALE_SAYS[n++ % SCALE_SAYS.length][lang]): void => { speech.kill(); speech = text(ctx, 134, 476, words, 26, 12, { width: 372 }); }; talk();
  const shown = PARTS.map((p, i) => ({ p, i })).filter(({ p }) => saved.won >= p.from || p.from === Math.min(...PARTS.filter((q) => q.from > saved.won).map((q) => q.from)));
  const spot = shown.map((_, k) => { const top = Math.min(4, shown.length), rest = shown.length - 4; return k < 4 ? { x: (k - (top - 1) / 2) * 172, y: rest > 0 ? 156 : 60 } : { x: (k - 4 - (rest - 1) / 2) * 172, y: -34 }; });
  const step = (k: number): number => saved.gear[shown[k].p.id], shut = (k: number): boolean => saved.won < shown[k].p.from, full = (k: number): boolean => step(k) >= shown[k].p.prices.length, price = (k: number): number => shown[k].p.prices[step(k)] ?? 0;
  pic(ctx, 'sheet_s', 0, -276, 10, { width: 690, height: 260 }); const seed = pic(ctx, 'core', 190, -208, 12); let card: Actor[] = [];
  const pips: Actor[][] = [], marks: Actor[] = [], items: Item[] = shown.map(({ p }, k) => {
    const { x, y } = spot[k], m = pic(ctx, `part_${p.id}`, x, y + 12, 62, { width: 88, height: 90 }); marks.push(m); if (shut(k)) { m.alpha = 0.3; pic(ctx, 'lock', x, y + 8, 63); }
    pips.push(shut(k) ? [] : p.prices.map((_, j) => pic(ctx, 'tail1', x + (j - (p.prices.length - 1) / 2) * 26, y - 54, 63, { width: 18, height: 18 })));
    return { x, y, w: 164, h: 180, image: shut(k) ? 'tag_shut' : 'tag', stay: true, pick: () => { sel = k; show(); } };
  });
  const show = (): void => {
    const { p } = shown[sel], off = saved.off.includes(p.id), box = { ...PAPER, align: 'left' as const }, name = PARTS_TEXT[p.id]; for (const a of card) a.kill();
    card = [text(ctx, -300, -206, name.name[lang], 36, 12, { ...box, font: 'sign', width: 420 }), text(ctx, -300, -298, shut(sel) ? fill(TEXT.shut, lang, p.from) : name.tip[lang], 28, 12, { ...box, width: 600 })]; seed.visible = !shut(sel) && !full(sel);
    if (full(sel)) card.push(text(ctx, 220, -206, off ? TEXT.off[lang] : TEXT.full[lang], 26, 12, { color: '#2f7f79' })); else if (!shut(sel)) card.push(text(ctx, 258, -206, String(price(sel)), 38, 12, { font: 'num', color: saved.cores < price(sel) ? '#b23a5e' : '#33284a' })); money.setText(String(saved.cores));
    shown.forEach(({ p: q }, k) => { pips[k].forEach((d, j) => { const got = j < saved.gear[q.id]; d.setImage(got ? 'tail3' : 'tail1'); d.alpha = got ? 1 : 0.6; }); if (!shut(k)) marks[k].alpha = saved.off.includes(q.id) ? 0.35 : 1; });
  };
  const buy = (): void => {
    if (shut(sel) || full(sel) || saved.cores < price(sel)) { hear(ctx, 'nope'); return; }
    const id = shown[sel].p.id; saved.cores -= price(sel); saved.gear[id]++; saved.off = saved.off.filter((k) => k !== id); keep(ctx, saved); hear(ctx, 'buy'); ctx.platform.event('buy', { part: id, step: saved.gear[id] }); sparks.burst('pickup', spot[sel].x, spot[sel].y); mood = 1.4; scale.setImage('scale1'); show();
  };
  const toggle = (): void => { const id = shown[sel].p.id; if (!saved.gear[id]) { hear(ctx, 'nope'); return; } saved.off = saved.off.includes(id) ? saved.off.filter((k) => k !== id) : [...saved.off, id]; keep(ctx, saved); show(); };
  const dress = (): void => { const m = coatsOf(saved); if (m < 2) { talk(`${TEXT.coat[lang].replace(/[!！]/, '')} ${badgeSum(saved)}/6`); return; } coat = (coat + 1) % m; saved.coat = coat; keep(ctx, saved); ready(ctx, [`xiaoman${coat}_stand`]); girl.setImage(`xiaoman${coat}_stand`); void girl.tween({ scaleX: 1.12, scaleY: 0.92 }, 0.08).then(() => girl.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'back')); };
  items.push({ x: 130, y: 334, w: 150, h: 150, stay: true, pick: dress }, { x: -226, y: -466, w: 220, h: 100, size: 28, image: 'btn_good', label: TEXT.off[lang], stay: true, pick: toggle }, { x: 116, y: -466, w: 420, h: 110, size: 40, image: 'btn_main', label: TEXT.buy[lang], stay: true, pick: buy }, { x: -170, y: -578, w: 300, h: 88, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 170, y: -578, w: 300, h: 88, image: 'btn_side', label: TEXT.map[lang], pick: () => ctx.goto('map') });
  if (coatsOf(saved) > 1) { const c = text(ctx, 130, 246, TEXT.coatHint[lang], 24, 12, { outline: EDGE }); ctx.time.after(4, () => { void c.tween({ alpha: 0 }, 0.6); }); }
  const ring = pic(ctx, 'ring', 0, 0, 59, { width: 210, height: 210 }), menu = new Menu(ctx, items, 0, () => ctx.goto('title')); show(); let was = 0, c = 0;
  loop(ctx, (dt) => { c += dt; menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < shown.length && was !== sel) { sel = was; show(); } } ring.x = spot[sel].x; ring.y = spot[sel].y; ring.scaleX = ring.scaleY = 1 + Math.sin(c * 4) * 0.02; scale.angle = Math.sin(c * 0.9) * 2; if (mood > 0 && (mood -= dt) <= 0) { scale.setImage('scale0'); talk(); } });
  rise(ctx);
}

// ───────── After a landing ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, lang = L(ctx), saved = load(ctx), hadCoats = coatsOf(saved), had = badgeSum(saved), sparks = fx(ctx, { layer: 90 }), last = !e.endless && e.no === 11 && e.won && saved.won < 12, good = e.won || e.endless; let fresh = 0, record = false;
  ctx.platform.mayLeave(true); saved.cores += e.cores;
  if (e.endless) { record = e.laps > saved.laps; saved.laps = Math.max(saved.laps, e.laps); ctx.platform.event('game_over', { endless: true, laps: Math.floor(e.laps) }); void ctx.platform.rank.submit(Math.floor(e.laps)); }
  else { if (e.won) { const now = e.badges.reduce((a, b, i) => a | (b ? 1 << i : 0), 0); fresh = now & ~saved.badges[e.no]; saved.badges[e.no] |= now; saved.won = Math.max(saved.won, e.no + 1); } ctx.platform.event(e.won ? 'level_end' : 'game_over', { level: e.no + 1, time: Math.round(e.time), reds: e.reds }); }
  keep(ctx, saved); const coat = coatNow(saved); ready(ctx, SMALL); ready(ctx, ['sheet']); pic(ctx, `sky${e.endless ? 1 : Math.floor(e.no / 4)}`, 0, 0, 0);
  // The star itself on top, whole or gnawed to the flesh, with her on it.
  const star = pic(ctx, good ? `fruit${e.no}` : `flesh${e.no}`, 0, 340, 3, { width: 330, height: 330 }), girl = pic(ctx, `xiaoman${coat}_${good ? 'glad' : 'hurt'}`, 0, 556, 5, { width: 128, height: 137 }), all: Actor[] = [], put = (a: Actor): Actor => { all.push(a); return a; };
  put(pic(ctx, 'sheet', 0, -56, 10, { width: 660, height: 580 })); put(text(ctx, 0, 172, e.endless ? TEXT.endless[lang] : STARS[e.no][lang], 34, 12, PAPER)); put(text(ctx, 0, 112, e.endless ? `${TEXT.laps[lang]}  ${Math.floor(e.laps)}` : TEXT[e.won ? 'won' : e.hearts <= 0 ? 'faint' : 'lost'][lang], 46, 12, { font: 'sign', color: good ? '#2f7f79' : '#a02f4e' }));
  const row = (i: number, words: string, value: string): void => { const y = 40 - i * 48; put(text(ctx, -262, y, words, 28, 12, { ...PAPER, align: 'left', width: 380 })); put(text(ctx, 262, y, value, 32, 12, { ...PAPER, font: 'num', align: 'right', width: 200 })); };
  if (e.endless) row(0, TEXT.best[lang], String(Math.floor(saved.laps))); else row(0, TEXT.longest[lang], `${Math.round(e.longest)}°`); row(1, TEXT.reds[lang], String(e.reds)); row(2, TEXT.cores[lang], `+${e.cores}`);
  if (!e.endless) [TEXT.peelBadge, TEXT.ownBadge, TEXT.redBadge].forEach((words, i) => {
    const y = -122 - i * 58, got = !!(saved.badges[e.no] & (1 << i)), is = !!(fresh & (1 << i)), s = put(pic(ctx, got && !is ? `badge${i}` : `badge${i}_off`, -236, y, 12, { width: 56, height: 56 })); put(text(ctx, -196, y + 2, words[lang], 28, 12, { ...PAPER, align: 'left', width: 450 }));
    if (is) ctx.time.after(0.8 + i * 0.35, () => { s.setImage(`badge${i}`); s.scaleX = s.scaleY = 2.2; void s.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); hear(ctx, 'badge', 1, 1 + i * 0.12); sparks.burst('pickup', s.x, s.y); });
  }); else put(pic(ctx, 'moon', 0, -210, 12, { width: 150, height: 150 }));
  for (const a of all) { const y = a.y; a.y -= 1100; void a.tween({ y }, 0.5, 'out'); }
  const note = last ? TEXT.ending : badgeSum(saved) === 36 && had < 36 ? TEXT.all : coatsOf(saved) > hadCoats ? TEXT.coat : record ? TEXT.record : null;
  if (note) { pic(ctx, 'plate_t', 0, 248, 13, { width: 660, height: 96 }); text(ctx, 0, 251, note[lang], 29, 14, { width: 600 }); if (last) for (let i = 0; i < 6; i++) ctx.time.after(0.6 + i * 0.5, () => sparks.burst('confetti', -260 + i * 104, 300)); }
  const leave = (f: () => void) => (): void => { void ctx.platform.ads.break().then(f); }, again = (): void => ctx.goto('play', { no: e.no, endless: e.endless } satisfies PlayData), next = !e.endless && e.won && e.no < 11, onward = (): void => ctx.goto('play', (last ? { no: 0, endless: true } : { no: e.no + 1 }) satisfies PlayData);
  const menu = new Menu(ctx, [
    { x: 0, y: -416, w: 420, h: 116, size: 44, image: 'btn_main', label: next ? TEXT.next[lang] : last ? TEXT.endless[lang] : TEXT.again[lang], pick: leave(next || last ? onward : again) },
    { x: -230, y: -546, w: 222, h: 96, size: 28, image: 'btn_side', label: next ? TEXT.again[lang] : TEXT.back[lang], pick: leave(next ? again : () => ctx.goto('title')) },
    { x: 0, y: -546, w: 222, h: 96, size: 28, image: 'btn_good', label: TEXT.shop[lang], pick: leave(() => ctx.goto('shop')) },
    { x: 230, y: -546, w: 222, h: 96, size: 28, image: 'btn_side', label: TEXT.map[lang], pick: leave(() => ctx.goto('map', { at: next ? e.no + 1 : e.no })) },
  ]);
  let c = 0; loop(ctx, (dt) => { c += dt; menu.step(dt); star.angle = c * 6; girl.y = 566 + (good ? Math.abs(Math.sin(c * 4)) * 14 : 0); });
  rise(ctx);
}
