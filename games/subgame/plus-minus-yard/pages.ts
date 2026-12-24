// The pages round the yard: title, the wire with fifteen tags, the workbench, the book of six shots, the time card.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { ready, SMALL } from './art';
import { bits, clamp, EDGE, HEAD, helpLine, type Item, keep, L, load, Menu, PAPER, pic, rankOf, rise, starSum, text } from './kit';
import type { Ended, PlayData } from './play';
import { YARDS } from './levels';
import { PUZZLES } from './puzzles';
import { type Gear, PARTS } from './rules';
import { hear } from './sounds';
import { fill, PART_NAMES, PART_TEXTS, TEXT, YARD_NAMES } from './words';

const loop = (ctx: Ctx, f: (dt: number) => void): void => { ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => f(dt) }); };
const purse = (ctx: Ctx, x: number, y: number, n: number): Actor => { pic(ctx, 'strip_s', x, y, 40); pic(ctx, 'copper', x - 54, y, 41, { width: 32, height: 32 }); return text(ctx, x + 14, y + 1, String(n), 26, 41, { font: 'num' }); };
const starCount = (ctx: Ctx, x: number, y: number, n: number): void => { pic(ctx, 'strip_s', x, y, 40); pic(ctx, 'star', x - 54, y, 41, { width: 32, height: 32 }); text(ctx, x + 14, y + 1, `${n} / 45`, 24, 41, { font: 'num' }); };

// ───────── Title ─────────

export function enterTitle(ctx: Ctx): void {
  const lang = L(ctx), saved = load(ctx), first = saved.won === 0 && !saved.seen.includes('lesson'), sparks = fx(ctx, { layer: 30 });
  ready(ctx, SMALL);
  pic(ctx, 'yard0', 0, 0, 0);
  ctx.audio.music('song', { volume: 0.34 });
  // The sign hangs on two chains from the crane and swings a little.
  const parts = [pic(ctx, 'tin', 0, 172, 20, { width: 860, height: 250 }), text(ctx, 0, 102, TEXT.tagline[lang], 27, 21.5), text(ctx, 0, 212, TEXT.title[lang], lang === 'en' ? 104 : lang === 'ja' ? 72 : 122, 21, { font: 'sign', color: '#fff0d2', outline: { color: '#2b2130', width: 8 }, shadow: { color: '#2b213099', dy: -6 } })];
  const chains = [-290, 290].map((x) => pic(ctx, 'cable', x, 336, 19, { width: 12, height: 130 })), signs = [pic(ctx, 'plus', -412, 268, 22, { width: 104, height: 104 }), pic(ctx, 'minus', 412, 268, 22, { width: 104, height: 104 })];
  // A little scene of its own: a car falls on a dog, over and over.
  const car = pic(ctx, 'car', 0, 0, 12), dog = pic(ctx, 'dog0', 0, 0, 11), cable = pic(ctx, 'cable', 0, 0, 10), minus = pic(ctx, 'minus', 0, 0, 14, { width: 44, height: 44 }), plus = pic(ctx, 'plus', 0, 0, 14, { width: 44, height: 44 });
  pic(ctx, 'engine', 470, -178, 9); pic(ctx, 'pipe', 545, -172, 9); pic(ctx, 'drum0', 300, -168, 9); pic(ctx, `zero${Math.max(1, rankOf(saved))}`, 388, -154, 9);
  const x0 = -430; let t = 0, boomed = false, said = false;
  const go = (scene: string, data?: unknown) => () => ctx.goto(scene, data);
  const items: Item[] = [{ x: 0, y: -46, w: 340, h: 92, image: 'btn_main', size: 34, label: TEXT.start[lang], pick: first ? go('play', { mode: 'yard', no: 0 } satisfies PlayData) : go('yards') }];
  const say = (words: string) => () => { if (said) return; said = true; const a = [pic(ctx, 'strip_l', 0, -322, 52), text(ctx, 0, -321, words, 27, 53)]; ctx.time.after(2.4, () => { said = false; for (const q of a) q.kill(); }); };
  if (!first) {
    const book = saved.won >= 3, night = saved.won >= 15;
    items.push({ x: -190, y: -150, w: 250, h: 74, image: 'btn_side', label: TEXT.bench[lang], pick: go('bench') }, { x: 80, y: -150, w: 250, h: 74, image: 'btn_side', label: TEXT.book[lang], off: !book, stay: !book, pick: book ? go('book') : say(TEXT.bookShut[lang]) });
    items.push({ x: -190, y: -238, w: 250, h: 74, image: 'btn_good', label: TEXT.night[lang], off: !night, stay: !night, pick: night ? go('play', { mode: 'night', no: 0 } satisfies PlayData) : say(TEXT.nightShut[lang]) }, { x: 80, y: -238, w: 250, h: 74, image: 'btn_side', label: TEXT.rank[lang], stay: true, pick: () => ctx.platform.rank.show() });
    purse(ctx, 540, 320, saved.copper); starCount(ctx, 540, 262, starSum(saved));
  }
  helpLine(ctx, 0, -322, { keys: TEXT.keys[lang], pad: TEXT.pad[lang], touch: TEXT.touch[lang] });
  const menu = new Menu(ctx, items);
  let clock = 0;
  loop(ctx, (dt) => {
    clock += dt; t += dt;
    const sway = Math.sin(clock * 0.9) * 1.1; for (const p of parts) p.angle = sway; signs.forEach((s, i) => { s.y = 262 + Math.sin(clock * 1.6 + i * 2) * 8; s.angle = Math.sin(clock * 1.1 + i) * 9; }); chains.forEach((c) => { c.angle = sway; });
    const walk = Math.min(1, t / 2.2), fall = clamp((t - 2.4) / 0.42, 0, 1), after = t - 2.82;
    dog.visible = after < 0; dog.x = x0 - 230 + walk * 230; dog.y = -176 + (t < 2.2 ? Math.abs(Math.sin(t * 9)) * 3 : 10); dog.setImage(t < 2.2 ? (Math.floor(t * 7) % 2 ? 'dog1' : 'dog0') : 'dog2');
    minus.visible = t > 1.9 && after < 0; minus.x = dog.x; minus.y = dog.y + 52; plus.visible = t > 1.2 && after < 0; plus.x = x0; car.x = x0;
    car.y = after < 0 ? 40 - fall * fall * 214 : -174 + Math.max(0, Math.sin(after * 9) * 14 * Math.exp(-after * 5)); plus.y = car.y + 54; car.angle = after < 0 ? Math.sin(clock * 1.4) * 2 : 0; cable.x = x0; cable.visible = after < 0 && fall === 0; cable.scaleY = 1.6; cable.y = 230;
    if (after > 0 && !boomed) { boomed = true; sparks.burst('hit', x0, -176, { scale: 1.3 }); sparks.burst('dust', x0, -200); }
    if (after > 1.6) { car.alpha = clamp(2.4 - after, 0, 1); } if (after > 2.6) { t = 0; boomed = false; car.alpha = 1; }
    menu.step(dt);
  });
  rise(ctx);
}

// ───────── Fifteen tags on three wires ─────────

export function enterYards(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), saved = load(ctx), at = (raw as { at?: number } | undefined)?.at, open = Math.min(15, saved.won + 1);
  ready(ctx, SMALL); pic(ctx, 'board', 0, 0, 0); ctx.audio.music('song', { volume: 0.3 });
  text(ctx, -600, 324, TEXT.yards[lang], 40, 20, { font: HEAD[lang], align: 'left', outline: EDGE });
  starCount(ctx, 330, 322, starSum(saved)); purse(ctx, 520, 322, saved.copper);
  const items: Item[] = [];
  for (let i = 0; i < 15; i++) {
    const col = i % 5, row = Math.floor(i / 5), x = -480 + col * 240, y = 124 - row * 164 + Math.abs(col - 2) * 6 - 12, shut = i >= open, boss = [4, 9, 14].includes(i);
    items.push({ x, y, w: 190, h: 138, image: `tag_${shut ? 'shut' : i === saved.won ? 'next' : boss ? 'boss' : 'open'}`, off: shut, stay: shut, pick: () => { if (!shut) ctx.goto('play', { mode: 'yard', no: i } satisfies PlayData); } });
    text(ctx, x, y + 14, String(i + 1), 42, 62, { font: 'num', ...(boss && !shut && i !== saved.won ? {} : PAPER), ...(shut ? { color: '#4b4454' } : {}) });
    if (shut) pic(ctx, 'lock', x, y - 26, 62, { width: 34, height: 38 }); else { text(ctx, x, y - 17, YARD_NAMES[i][lang], lang === 'en' ? 22 : 24, 62, boss && i !== saved.won ? {} : PAPER); for (let s = 0; s < 3; s++) pic(ctx, saved.stars[i] & (1 << s) ? 'star' : 'star_off', x - 30 + s * 30, y - 44, 62, { width: 27, height: 27 }); }
  }
  items.push({ x: -470, y: -316, w: 220, h: 70, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') }, { x: 470, y: -316, w: 240, h: 70, image: 'btn_side', label: TEXT.bench[lang], pick: () => ctx.goto('bench') });
  const ring = pic(ctx, 'aim', 0, 0, 59, { width: 214, height: 214 });
  const menu = new Menu(ctx, items, clamp(at ?? saved.won, 0, open - 1), () => ctx.goto('title'));
  let c = 0;
  loop(ctx, (dt) => { c += dt; menu.step(dt); const it = menu.item; if (it) { ring.visible = it.y > -290; ring.x = it.x; ring.y = it.y - 4; ring.angle = c * 26; } });
  rise(ctx);
}

// ───────── Workbench ─────────

export function enterBench(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), saved = load(ctx), sparks = fx(ctx, { layer: 90 });
  ready(ctx, SMALL); pic(ctx, 'bench', 0, 0, 0); ctx.audio.music('song', { volume: 0.3 });
  text(ctx, -600, 324, TEXT.bench[lang], 40, 20, { font: HEAD[lang], align: 'left', outline: EDGE });
  const money = purse(ctx, 540, 322, saved.copper);
  // The gun lies on the bench, bigger with every part.
  const gun = pic(ctx, `gun${rankOf(saved)}`, -430, 40, 10, { width: 200, height: 360 }); gun.angle = 14;
  pic(ctx, `zero${Math.max(1, rankOf(saved))}`, -540, -170, 11, { width: 100, height: 130 });
  const spot = PARTS.map((_, i) => ({ x: -110 + (i % 4) * 190, y: i < 4 ? 168 : -8 })); let sel = (raw as { sel?: number } | undefined)?.sel ?? 0;
  const cost = (i: number): number => PARTS[i].prices[saved.gear[PARTS[i].id as keyof Gear]] ?? 0, shut = (i: number): boolean => saved.won < PARTS[i].from;
  pic(ctx, 'card', 170, -196, 10, { width: 800, height: 240 });
  const name = text(ctx, -170, -132, '', 30, 12, { ...PAPER, align: 'left', font: HEAD[lang] }), about = text(ctx, -170, -190, ' ', 25, 12, { ...PAPER, align: 'left', width: 420 }), price = text(ctx, 430, -150, '', 30, 12, { ...PAPER, font: 'num' });
  pic(ctx, 'copper', 370, -150, 12, { width: 34, height: 34 });
  const pips: Actor[][] = [], buy = (i: number): void => {
    const p = PARTS[i], n = saved.gear[p.id];
    if (shut(i) || n >= p.prices.length || saved.copper < p.prices[n]) { hear(ctx, 'nope'); return; }
    saved.copper -= p.prices[n]; saved.gear[p.id]++; keep(ctx, saved); hear(ctx, 'buy'); ctx.platform.event('buy', { part: p.id, step: n + 1 });
    sparks.burst('sparks', spot[i].x, spot[i].y); sparks.burst('pickup', -430, 90, { scale: 1.6 }); void gun.tween({ scaleX: 1.12, scaleY: 1.12 }, 0.1).then(() => gun.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back')); show();
  };
  const items: Item[] = PARTS.map((p, i) => {
    const { x, y } = spot[i]; pic(ctx, `part_${p.id}`, x, y + 14, 62, { width: 78, height: 78 }).alpha = shut(i) ? 0.35 : 1; if (shut(i)) pic(ctx, 'lock', x, y + 8, 63);
    pips.push(p.prices.map((_, k) => pic(ctx, 'dot_line', x + (k - (p.prices.length - 1) / 2) * 24, y - 44, 63, { width: 16, height: 16 })));
    return { x, y, w: 164, h: 150, image: shut(i) ? 'tag_shut' : 'tag_open', stay: true, pick: () => { if (sel === i && ctx.input.device !== 'touch') buy(i); else { sel = i; show(); } } };
  });
  const good = { x: 440, y: -224, w: 230, h: 76, image: 'btn_main', label: TEXT.buy[lang], stay: true, pick: () => buy(sel) };
  items.push(good, { x: -470, y: -316, w: 220, h: 70, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') });
  const ring = pic(ctx, 'aim', 0, 0, 59, { width: 204, height: 204 }), menu = new Menu(ctx, items, sel, () => ctx.goto('title'));
  const show = (): void => {
    const p = PARTS[sel], n = saved.gear[p.id], done = n >= p.prices.length;
    name.setText(PART_NAMES[p.id][lang]); about.setText(shut(sel) ? fill(TEXT.from, lang, p.from + 1) : PART_TEXTS[p.id][lang] + (done ? `\n${TEXT.full[lang]}` : saved.copper < cost(sel) ? `\n${TEXT.poor[lang]}` : '')); price.setText(done ? '–' : String(cost(sel)));
    money.setText(String(saved.copper)); PARTS.forEach((q, i) => pips[i].forEach((d, k) => { d.alpha = k < saved.gear[q.id] ? 1 : 0.25; }));
  };
  show(); let c = 0, was = menu.index;
  loop(ctx, (dt) => { c += dt; menu.step(dt); if (menu.index !== was) { was = menu.index; if (was < 7) { sel = was; show(); } } ring.x = spot[sel].x; ring.y = spot[sel].y - 4; ring.angle = c * 26; });
  rise(ctx);
}

// ───────── The book ─────────

export function enterBook(ctx: Ctx, raw?: unknown): void {
  const lang = L(ctx), saved = load(ctx), solved = saved.pages.filter(Boolean).length, open = Math.min(30, solved + 3);
  ready(ctx, SMALL); pic(ctx, 'bench', 0, 0, 0); pic(ctx, 'book', 0, 26, 1); ctx.audio.music('song', { volume: 0.3 });
  text(ctx, -440, 254, TEXT.book[lang], 38, 12, { ...PAPER, font: HEAD[lang], align: 'left' }); text(ctx, 470, 254, `${solved} / 30`, 30, 12, { ...PAPER, font: 'num', align: 'right' });
  const items: Item[] = PUZZLES.map((p, i) => {
    const x = -390 + (i % 6) * 156 + 6, y = 168 - Math.floor(i / 6) * 86, shut = i >= open, done = saved.pages[i], w = 138, h = 76;
    text(ctx, x - 34, y + 3, String(i + 1), 32, 62, { font: 'num', color: shut ? '#b8a88e' : '#3a2c3c' });
    if (shut) pic(ctx, 'lock', x + 30, y, 62, { width: 28, height: 31 });
    // Six little dots: the shots that were not needed stay bright. The star means nobody has done it in fewer.
    else for (let k = 0; k < 6; k++) { const d = pic(ctx, k < (done || 6) ? 'dot_plus' : 'dot_line', x + 10 + (k % 3) * 18, y + 10 - Math.floor(k / 3) * 19, 62, { width: 14, height: 14 }); d.alpha = done ? 1 : 0.25; }
    if (done && done <= p.best) pic(ctx, 'star', x - 34, y - 28, 63, { width: 24, height: 24 });
    return { x, y, w, h, off: shut, stay: shut, pick: () => { if (!shut) ctx.goto('play', { mode: 'puzzle', no: i } satisfies PlayData); } };
  });
  items.push({ x: -470, y: -316, w: 220, h: 70, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('title') });
  const from = (raw as { at?: number } | undefined)?.at ?? saved.pages.findIndex((p) => !p), ring = pic(ctx, 'aim', 0, 0, 59, { width: 130, height: 130 }), menu = new Menu(ctx, items, clamp(from, 0, open - 1), () => ctx.goto('title'));
  let c = 0; loop(ctx, (dt) => { c += dt; menu.step(dt); const it = menu.item; if (it) { ring.visible = it.y > -290; ring.x = it.x; ring.y = it.y; ring.angle = c * 26; } });
  rise(ctx);
}

// ───────── The time card ─────────

export function enterResult(ctx: Ctx, raw?: unknown): void {
  const e = raw as Ended, lang = L(ctx), saved = load(ctx), before = rankOf(saved), had = starSum(saved), sparks = fx(ctx, { layer: 90 }), firstEnd = e.mode === 'yard' && e.no === 14 && e.won && saved.won < 15;
  ready(ctx, SMALL);
  let fresh = 0;
  if (e.mode === 'yard') { saved.copper += e.copper; if (e.won) { const now = e.stars.reduce((a, s, i) => a | (s ? 1 << i : 0), 0); fresh = now & ~saved.stars[e.no]; saved.stars[e.no] |= now; saved.won = Math.max(saved.won, e.no + 1); } ctx.platform.event(e.won ? 'level_end' : 'game_over', { level: e.no + 1, shots: e.shots, hardest: Math.round(e.hardest), time: Math.round(e.time) }); }
  let record = false;
  if (e.mode === 'night') { record = e.time > saved.night; saved.night = Math.max(saved.night, e.time); saved.chain = Math.max(saved.chain, e.chain); saved.copper += e.copper; ctx.platform.event('game_over', { night: true, time: Math.round(e.time), chain: e.chain }); ctx.platform.rank.submit(Math.round(e.time)); }
  if (e.mode === 'puzzle' && e.won) { const old = saved.pages[e.no]; record = !old || e.shots < old; saved.pages[e.no] = old ? Math.min(old, e.shots) : e.shots; ctx.platform.event('level_end', { page: e.no + 1, shots: e.shots }); }
  keep(ctx, saved);
  const stars = starSum(saved);

  pic(ctx, 'yard1', 0, 0, 0); const veil = ctx.world.spawn({ x: 0, y: 0, layer: 1, shape: { kind: 'rect', width: 1700, height: 1000, color: '#17112a' } }); veil.alpha = 0.5;
  // The card slides into the clock and comes out stamped.
  const X = -190, all: Actor[] = [pic(ctx, 'card', X, 14, 10, { width: 640, height: 620 })], put = (a: Actor): Actor => { all.push(a); return a; };
  const title = e.mode === 'puzzle' ? fill(TEXT.page, lang, e.no + 1) : e.mode === 'night' ? TEXT.night[lang] : `${fill(TEXT.yardNo, lang, e.no + 1)}  ${YARD_NAMES[e.no][lang]}`;
  put(text(ctx, X, 238, title, 28, 12, PAPER)); put(text(ctx, X, 190, e.mode === 'puzzle' ? TEXT[e.won ? 'clear' : 'empty'][lang] : TEXT[e.won ? 'won' : 'lost'][lang], lang === 'en' ? 34 : 32, 12, { ...PAPER, font: HEAD[lang], color: e.won ? '#3f7a52' : '#b5402f' }));
  const row = (i: number, words: string, value: string): void => { const y = 116 - i * 49; put(text(ctx, X - 250, y, words, 24, 12, { ...PAPER, align: 'left' })); put(text(ctx, X + 250, y, value, 30, 12, { ...PAPER, font: 'num', align: 'right' })); };
  const minutes = `${Math.floor(e.time / 60)}:${String(Math.floor(e.time) % 60).padStart(2, '0')}`;
  if (e.mode === 'yard') { row(0, TEXT.hard[lang], e.hardest.toFixed(0)); row(1, TEXT.chain[lang], `×${e.chain}`); row(2, TEXT.shots[lang], String(e.shots)); row(3, TEXT.copper[lang], `+${e.copper}`); }
  if (e.mode === 'night') { row(0, TEXT.time[lang], minutes); row(1, TEXT.best[lang], `${Math.floor(saved.night / 60)}:${String(Math.floor(saved.night) % 60).padStart(2, '0')}`); row(2, TEXT.chain[lang], `×${e.chain}`); row(3, TEXT.copper[lang], `+${e.copper}`); }
  if (e.mode === 'puzzle') { row(0, TEXT.shots[lang], `${e.shots} / 6`); row(1, TEXT.fewest[lang], saved.pages[e.no] ? String(saved.pages[e.no]) : '–'); }
  const plan = e.mode === 'yard' ? [TEXT.starGate[lang], fill(TEXT.starHard, lang, YARDS[e.no].hardest), fill(TEXT.starShots, lang, YARDS[e.no].shots)] : [];
  plan.forEach((words, i) => {
    const y = -92 - i * 46, got = !!(saved.stars[e.no] & (1 << i)), is = !!(fresh & (1 << i)), s = put(pic(ctx, got && !is ? 'star' : 'star_off', X - 236, y, 12, { width: 38, height: 38 })); put(text(ctx, X - 204, y + 1, words, 25, 12, { ...PAPER, align: 'left' }));
    if (is) ctx.time.after(0.8 + i * 0.35, () => { s.setImage('star'); s.scaleX = s.scaleY = 2.2; void s.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); hear(ctx, 'star', 1, 1 + i * 0.12); sparks.burst('pickup', s.x, s.y); });
  });
  for (const a of all) { const y = a.y; a.y += 720; void a.tween({ y }, 0.5, 'out'); }
  const face = pic(ctx, e.won || e.mode === 'night' ? 'aman_happy' : 'aman_sad', 400, 196, 12, { width: 180, height: 196 }); face.angle = 3; pic(ctx, `zero${e.won ? Math.max(1, rankOf(saved)) : 4}`, 524, 176, 12, { width: 100, height: 130 });
  const note = firstEnd ? TEXT.ending : stars === 45 && had < 45 ? TEXT.goal : rankOf(saved) > before ? TEXT.newFace : record && e.mode !== 'yard' ? TEXT.record : null;
  if (note) { pic(ctx, 'bubble', 372, 62, 13, { width: 480, height: 110 }).scaleY = -1; text(ctx, 372, 54, note[lang], 25, 14, { ...PAPER, width: 420 }); if (firstEnd) for (let i = 0; i < 6; i++) ctx.time.after(0.6 + i * 0.5, () => sparks.burst('confetti', -500 + i * 200, 240)); }
  const go = (f: () => void) => (): void => { void ctx.platform.ads.break().then(f); };
  const list: { words: string; image: string; f: () => void }[] = [];
  const again = { words: TEXT.again[lang], image: 'btn_side', f: () => ctx.goto('play', { mode: e.mode, no: e.no } satisfies PlayData) };
  if (e.mode === 'yard' && e.won && e.no < 14) list.push({ words: TEXT.next[lang], image: 'btn_main', f: () => ctx.goto('play', { mode: 'yard', no: e.no + 1 } satisfies PlayData) }, again);
  else if (e.mode === 'puzzle' && e.won && e.no < 29) list.push({ words: fill(TEXT.page, lang, e.no + 2), image: 'btn_main', f: () => ctx.goto('play', { mode: 'puzzle', no: e.no + 1 } satisfies PlayData) }, again);
  else list.push({ ...again, image: 'btn_main' });
  if (e.mode !== 'puzzle') list.push({ words: TEXT.bench[lang], image: 'btn_good', f: () => ctx.goto('bench') });
  list.push({ words: TEXT[e.mode === 'yard' ? 'yards' : e.mode === 'puzzle' ? 'book' : 'back'][lang], image: 'btn_side', f: () => ctx.goto(e.mode === 'yard' ? 'yards' : e.mode === 'puzzle' ? 'book' : 'title', { at: e.no }) });
  const menu = new Menu(ctx, list.map((b, i) => ({ x: 390, y: -34 - i * 86, w: 300, h: 80, image: b.image, label: b.words, pick: go(b.f) })), 0);
  loop(ctx, (dt) => menu.step(dt));
  rise(ctx);
}
