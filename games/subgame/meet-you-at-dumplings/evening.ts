// One evening at the market: eight times say it, then decide, then walk, then eat.
import type { Actor, Ctx } from '../../../engine/api/core';
import { nameOf } from './art';
import { boxOf, button, DIM, edges, fit, INK, type Item, keep, knob, load, Menu, NIGHT, once, overKnob, pic, poke, RED, RICE, rise, say, scenery, steps, text, WINE } from './kit';
import { EARS, FOLK, HABITS, Market, need, NIGHTS, ROUNDS, type Stall, STALLS, strange, type Who, WORD } from './rules';
import { hear } from './sounds';
import { HABIT, langOf, LINES, NAMES, RULE, STALL, type T, TWIN, UI } from './words';

export type Mode = 'night' | 'odd' | 'friends';
export type Rule = 'talk' | 'true' | 'lie';
/** Everything that belongs to one evening; the result page gets it back. folk: who sits there, a number is a person. */
export interface Evening { mode: Mode; night: number; folk: (Who | number)[]; habits: (number | null)[]; humans: number; pass: number; rule: Rule; seed: number; sum?: number[]; kept?: number[]; seen?: boolean }
const seedOf = (): number => Math.floor(Math.random() * 1e6) + 1;
export function newEvening(ctx: Ctx, mode: Mode, night = 0, rule: Rule = 'talk'): Evening {
  const s = load(ctx), seed = seedOf();
  if (mode === 'night') { const q = NIGHTS[night]; return { mode, night, folk: [0, ...q.folk], habits: [null, ...q.folk.map((w) => FOLK.indexOf(w))], humans: 1, pass: need(night, s.best[night] >= need(night, 0) ? 0 : s.fails[night]), rule: 'talk', seed }; }
  if (mode === 'odd') { const q = strange(night, s.odd); return { mode, night, folk: [0, ...q.folk], habits: [null, ...q.habits], humans: 1, pass: q.pass, rule: 'talk', seed }; }
  const n = s.many, rest = FOLK.slice().sort(() => Math.random() - 0.5).slice(0, Math.max(0, 4 - n)); return { mode, night: 0, folk: [...Array.from({ length: n }, (_v, i) => i), ...rest], habits: [...Array.from({ length: n }, () => null), ...rest.map((w) => FOLK.indexOf(w))], humans: n, pass: 0, rule, seed };
}
const SHORT: Record<Who, T> = { wang: ['Wang', '王さん', '王婶'], liu: ['Liu', '劉さん', '老刘'], ding: ['Ding', '丁くん', '小丁'], fu: ['Fu', '福さん', '阿福'], ling: ['Lingzi', '鈴', '铃子'], boss: ['Boss', '社長', '老板'], mei: ['Mei', '梅', '眉姐'], shu: ['Scholar', '書生', '书生'] };
/** The name of a seat. short: for the small sign under the feet. */
export function called(ctx: Ctx, e: Evening, i: number, short = false): string { const v = say(ctx), w = e.folk[i]; if (typeof w === 'number') return e.humans === 1 ? v(UI.you) : short ? (langOf(ctx) ? v(UI.player, w + 1) : 'P' + (w + 1)) : v(UI.player, w + 1); return e.folk.indexOf(w) < i ? v(short ? (['Ding 2', '兄', '他哥'] as T) : TWIN) : v(short ? SHORT[w] : NAMES[w]); }
export const faceOf = (e: Evening, i: number): string => nameOf(e.folk[i], typeof e.folk[i] !== 'number' && e.folk.indexOf(e.folk[i]) < i);

type Phase = 'intro' | 'say' | 'show' | 'real' | 'walk' | 'eat' | 'wait';
export function enterPlay(ctx: Ctx, data?: unknown): void {
  const e = (data as Evening | undefined)?.folk ? (data as Evening) : newEvening(ctx, 'night', Math.min(10, load(ctx).night)), v = say(ctx), s = load(ctx), solo = e.humans === 1, kit = solo ? s.kit : null, m = new Market(e.habits, e.seed, kit), n = e.folk.length, q = edges(ctx), first = e.mode === 'night' && e.night === 0;
  const ears = (i: number): boolean => { const w = e.folk[i]; return typeof w !== 'number' && EARS.includes(w); }; ctx.audio.music(null); ctx.audio.loop('market', { volume: 0.22 }); scenery(ctx, 'market');

  // ── the head line
  const T0 = q.top, room = Math.max(0, T0 - q.low - 1240), big = 'title'; pic(ctx, 'head', 0, T0 - 62, 40, { width: 712, height: 130 }); const nightLabel = e.mode === 'night' ? v(UI.night, e.night + 1) : e.mode === 'odd' ? v(UI.oddsub, e.night + 1) : v({ talk: UI.m_talk, true: UI.m_true, lie: UI.m_lie }[e.rule]);
  text(ctx, -232, T0 - 42, nightLabel, fit(nightLabel, 200, 34, 24), 41, { font: big, color: RICE }); const sumText = text(ctx, 40, T0 - 46, '', 46, 41, { font: big, color: '#ffe2a0' }), moons = Array.from({ length: ROUNDS }, (_v, k) => { const x = -326 + k * 31; return [pic(ctx, 'unlit', x, T0 - 84, 41, { width: 27, height: 34 }), pic(ctx, 'lit', x, T0 - 84, 41.1, { width: 29, height: 36 })]; });
  const pauseB = knob(ctx, 'k_pause', q.R - 50, T0 - 54, 38, 'pause', '', 97), bookB = knob(ctx, 'k_book', q.R - 138, T0 - 54, 38, 'book', '', 97), knobs = [pauseB, bookB]; let shown = 0;
  const count = (): void => { sumText.setText(solo ? `${Math.round(shown)} / ${e.pass}` : ''); moons.forEach(([a, b], k) => { b.visible = k < m.T.t; a.visible = !b.visible; }); };

  // ── five stalls
  const rowY = (k: number): number => T0 - 212 - k * (154 + room * 0.05), rows = STALLS.map((k) => {
    const y = rowY(k), off = pic(ctx, 's_' + k, 0, y, 2, { width: 700, height: 152 }), on = pic(ctx, `s_${k}_on`, 0, y, 2.1, { width: 700, height: 152 }), name = v(STALL[k]), number = text(ctx, -228, y - 22, '', 54, 4, { font: big, color: RED }); on.visible = false;
    pic(ctx, 'l_' + k, -306, y - 12, 4, { width: 82, height: 107 }); text(ctx, -94, y - 2, name, fit(name, langOf(ctx) ? 176 : 150, 36, 24), 4, { font: big, color: WINE }); pic(ctx, k < 3 ? 'g_split' : k === 3 ? 'g_three' : 'g_one', -98, y - 41, 4, { width: 84, height: 35 });
    const halfText = text(ctx, -98, y + 44, '½', 34, 6, { font: 'body', color: RICE, outline: { color: WINE, width: 7 } }); halfText.visible = false; return { k, y, off, on, number, food: [] as Actor[], half: halfText };
  });
  const serve = (): void => { rows.forEach((r, k) => { r.food.forEach((a) => a.kill()); r.food = []; const f = m.T.food[k]; r.number.setText(String(f)); r.number.scaleX = r.number.scaleY = 1.35; void r.number.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); for (let i = 0; i < f; i++) { const a = pic(ctx, 'i_' + k, 16 + (i % 10) * 32, r.y - 5 - Math.floor(i / 10) * 33 - (f <= 10 ? 16 : 0), 3 + i * 0.001, { width: 39, height: 30 }); a.alpha = 0; void a.tween({ alpha: 1 }, 0.1 + i * 0.012); r.food.push(a); } r.half.visible = m.T.t > 0 && m.T.went[m.T.t - 1][0] === k && solo; }); hear(ctx, 'bowls', 0.5); };

  // ── the people at the bottom
  const feet = rowY(4) - 268 - room * 0.42, gap = Math.min(108 + room * 0.3, 690 / n), Z = Math.min(0.78 + room * 0.002, (gap / 156) * 1.12), homeX = (i: number): number => (i - (n - 1) / 2) * gap;
  const floor = boxOf(ctx, 0, feet - 6, 3400, 66, 1, '#c3dbe8'); floor.alpha = 0.9; const people = e.folk.map((_w, i) => { const f = faceOf(e, i), x = homeX(i), shade = pic(ctx, 'shade', x, feet, 9, { width: 90, height: 20 }), a = pic(ctx, `b_${f}_up`, x, feet + 84 * Z, 10 + i * 0.1, { width: 156 * Z, height: 180 * Z }), nm = called(ctx, e, i, true), tag = text(ctx, x, feet - 22, nm, fit(nm, gap - 4, 24, 18), 12, { color: i < e.humans ? '#1d5a8f' : WINE }); return { f, i, a, shade, tag, x, flower: null as Actor | null, bubble: [] as Actor[], chip: null as Actor | null }; });
  const here = pic(ctx, 'here', homeX(0), feet + 172 * Z + 12, 13, { width: 34, height: 26 }); here.visible = solo;
  const strip = pic(ctx, 'strip', 0, feet - 92, 30, { width: 708, height: 104 }), line = text(ctx, 0, feet - 88, '', 30, 31, { width: 650 }), finger = pic(ctx, 'finger', 0, 0, 60, { width: 74, height: 92 }); finger.visible = false; let hint: { x: number; y: number } | null = null;
  let words0: Actor = line; const speak = (t: string, color = INK): void => { words0.kill(); words0 = text(ctx, 0, feet - 88, t, fit(t, 1240, 31, 25), 31, { width: 650, color }); };

  // ── choosing
  let phase: Phase = 'intro', focus = 0, held = 'x', turn = 0, clock = 0, says: Stall[] = [], went: Stall[] = [], sheet: { step: (dt: number) => void } | null = null, quick = false, spoken = ''; const words: Record<number, Stall> = {}, ways: Record<number, Stall> = {}, guess: Record<number, Stall> = {};
  const canPick = (): boolean => phase === 'say' || phase === 'real', barred = (k: number): boolean => phase === 'real' && e.rule === 'lie' && words[turn] === k, light = (): void => { rows.forEach((r) => { r.on.visible = canPick() && r.k === focus && ctx.input.device !== 'touch'; r.off.alpha = barred(r.k) ? 0.5 : 1; }); };
  const point = (x: number, y: number): void => { hint = { x, y }; finger.visible = true; };
  const cleanTalk = (): void => { people.forEach((p) => { p.bubble.forEach((a) => a.kill()); p.bubble = []; p.chip?.kill(); p.chip = null; }); };
  const chip = (i: number, k: Stall, j: number): void => { const a = pic(ctx, 'h_' + people[i].f, 322 - j * 45, rowY(k) + 46, 7 + j * 0.01, { width: 58, height: 58 }); a.scaleX = a.scaleY = 0.3; void a.tween({ scaleX: 1, scaleY: 1 }, 0.16, 'back'); people[i].chip = a; };
  const talks = (i: number, k: Stall): void => { const p = people[i], y = feet + 172 * Z + 34, b = pic(ctx, 'bubble', p.x, y, 14, { width: 66, height: 70 }), l = pic(ctx, 'l_' + k, p.x, y + 9, 15, { width: 42, height: 55 }); p.bubble = [b, l]; for (const a of p.bubble) { const w = a.scaleX; a.scaleX = a.scaleY = 0.2; void a.tween({ scaleX: w, scaleY: w }, 0.14, 'back'); } hear(ctx, 'hm', 0.4, 0.8 + i * 0.09); here.visible = false; void p.a.tween({ y: feet + 84 * Z + 12 }, 0.08).then(() => p.a.tween({ y: feet + 84 * Z }, 0.1)); };

  const startRound = (): void => {
    cleanTalk(); people.forEach((p) => { p.flower?.kill(); p.flower = null; p.a.setImage(`b_${p.f}_up`); p.a.x = p.x; p.a.y = feet + 84 * Z; p.a.scaleX = p.a.scaleY = 1; p.a.layer = 10 + p.i * 0.1; p.shade.x = p.x; p.shade.visible = true; p.tag.visible = true; }); here.visible = solo; serve(); count(); turn = 0; for (const k of Object.keys(guess)) delete guess[+k]; toSay();
  };
  const toSay = (): void => {
    if (e.rule === 'true') { cover(() => { phase = 'say'; speak(v(UI.tells, called(ctx, e, turn))); light(); }); return; }
    phase = 'say'; if (solo) { const t = m.T.t; speak(first && t === 0 ? v(UI.t_say) : first && t === 1 ? v(UI.t_two) : first && (t === 3 || t === 5) ? `${v(STALL[t === 3 ? 3 : 4])}: ${v(RULE[t === 3 ? 3 : 4])}` : t === ROUNDS - 1 ? v(UI.lastr) : v(UI.say)); if (first && t === 0) { focus = 0; point(60, rowY(0) - 40); } } else { speak(v(UI.tells, called(ctx, e, turn))); void people[turn].a.tween({ y: feet + 84 * Z + 16 }, 0.1).then(() => people[turn].a.tween({ y: feet + 84 * Z }, 0.12)); } light();
  };
  const toReal = (): void => {
    if (e.rule === 'true') { for (let i = 0; i < e.humans; i++) ways[i] = words[i]; go(); return; }
    if (solo) { phase = 'real'; const t = m.T.t; speak(first && t === 0 ? v(UI.t_real) : first && t === 2 ? v(UI.t_face) : spoken && t % 2 ? spoken : v(UI.real), spoken && t % 2 && !(first && t < 3) ? WINE : INK); if (first && t === 0) point(60, rowY(says[0]) - 40); else if (first && t === 2) point(people[1].x + 14, feet + 30); if (e.mode === 'night' && e.night === 2 && once(s, 'guess')) { keep(ctx, s); speak(v(UI.t_face)); point(people[1].x + 14, feet + 30); } light(); return; }
    cover(() => { phase = 'real'; if (barred(focus)) focus = (focus + 1) % 5; speak(v(UI.reals, called(ctx, e, turn))); light(); });
  };
  /** Between two people: everything is covered until the next one says that it is him. */
  const cover = (then: () => void): void => { phase = 'wait'; finger.visible = false; light(); const who = called(ctx, e, turn), a = [boxOf(ctx, 0, 0, 3400, 2400, 110, NIGHT), pic(ctx, 'panel', 0, 20, 111, { width: 600, height: 690 }), pic(ctx, 'h_' + people[turn].f, 0, 170, 112, { width: 220, height: 220 }), text(ctx, 0, 6, v(UI.hand, who), fit(v(UI.hand, who), 500, 46, 28), 112, { font: big, color: RED }), text(ctx, 0, -64, v(UI.cover), fit(v(UI.cover), 480, 30, 24), 112)], menu = new Menu(ctx, [button(v(UI.ready), 0, -200, () => { menu.remove(); a.forEach((b) => b.kill()); sheet = null; then(); }, 360, { stay: true, h: 108 })], 0, undefined, 113); sheet = menu; hear(ctx, 'paper', 0.4); };

  const choose = (k: Stall): void => {
    if (!canPick() || clock < 0.18) return; if (barred(k)) { hear(ctx, 'nope'); speak(v(UI.m_lied), RED); return; } finger.visible = false; hint = null; hear(ctx, 'tap', 0.7); const r = rows[k]; r.on.visible = true; ctx.time.after(0.12, () => light()); clock = 0;
    if (phase === 'say') { words[turn] = k; if (++turn < e.humans) { toSay(); return; } turn = 0; phase = 'show'; light(); says = m.speak(words); const seats = STALLS.map(() => 0); people.forEach((p, i) => ctx.time.after(0.12 + i * 0.16, () => { talks(i, says[i]); chip(i, says[i], seats[says[i]]++); })); const w = e.folk.findIndex((f, i) => i > 0 && typeof f !== 'number' && (i + m.T.t) % (n - 1 || 1) === 0), f = e.folk[Math.max(e.humans, w)]; spoken = typeof f !== 'number' && f && e.mode !== 'odd' ? `${v(NAMES[f])[0].toUpperCase()}${v(NAMES[f]).slice(1)}: ${v(LINES[f][(m.T.t + e.night) % 3])}` : ''; if (spoken) speak(spoken, WINE); ctx.time.after(0.12 + n * 0.16 + (solo ? 0.5 : 0.9), toReal); return; }
    ways[turn] = k; if (++turn < e.humans) { toReal(); return; } turn = 0; go();
  };

  const go = (): void => {
    phase = 'walk'; light(); finger.visible = false; went = m.walk(says, ways); const seats = STALLS.map((k) => went.filter((w) => w === k).length), at = STALLS.map(() => 0); clock = 0; speak('…');
    people.forEach((p, i) => { const k = went[i], j = at[k]++, wide = Math.min(76, 330 / seats[k]), x = 306 - j * wide, y = rowY(k) - 66, kept = says[i] === k, d = i * 0.09, z = 0.62 / Z; p.tag.visible = false; p.shade.visible = false; p.bubble.forEach((a) => a.kill()); p.bubble = []; if (!kept) p.a.setImage(`b_${p.f}_low`); ctx.time.after(d, () => { p.a.layer = 8 + k * 0.5 + j * 0.02; void p.a.tween({ x, y: y + 84 * 0.62, scaleX: z, scaleY: z }, 0.62, 'in-out').then(() => { hear(ctx, 'step', 0.35); if (kept) { p.flower = pic(ctx, 'flower', x - 22, y + 30, 9 + k * 0.5, { width: 34, height: 34 }); } }); hear(ctx, 'step', 0.25); }); });
    people.forEach((p) => { const c = p.chip; if (c) void c.tween({ alpha: 0 }, 0.3); }); here.visible = false; ctx.time.after(0.9 + n * 0.09, eat);
  };
  const eat = (): void => {
    const movedBy = solo ? m.moved(says, went) : [], word = e.rule === 'talk', res = m.eat(says, went, word); phase = 'eat'; clock = 0; quick = false; rows.forEach((r, k) => { if (went.includes(k as Stall)) r.food.forEach((a, i) => { void a.tween({ alpha: 0 }, 0.25 + (i % 5) * 0.05); }); r.half.visible = false; });
    people.forEach((p, i) => { const plus = res.ate[i] + (word && res.kept[i] ? WORD : 0), t = text(ctx, p.a.x, p.a.y + 70, `+${plus}`, i < e.humans ? 40 : 30, 20, { font: big, color: plus ? '#ffd873' : RICE, outline: { color: WINE, width: 8 } }); void t.tween({ y: t.y + 18 }, 0.5, 'out'); ctx.time.after(1.75, () => t.kill()); });
    const mineAt = went[0], there = went.filter((w) => w === mineAt).length, again = m.T.t > 1 && m.T.went[m.T.t - 2][0] === mineAt, open = mineAt === 3 && (there >= 3 || (there === 2 && !!kit?.stool)); let msg = ''; if (solo) msg = mineAt === 3 ? (open ? v(UI.pot) : there > 1 ? v(UI.broth) : v(UI.alonepot)) : mineAt === 4 ? (there === 1 ? v(UI.alone) : v(UI.clash)) : there === 1 ? v(UI.alone) : v(UI.some, there); if (solo && again && res.ate[0]) msg = v(UI.half); if (solo && res.kept[0] && !again && !(mineAt === 4 && there > 1)) msg += ' ' + v(UI.word);
    if (!solo) msg = went.filter((w) => w === 3).length >= 3 ? v(UI.pot) : went.filter((w) => w === 4).length > 1 ? v(UI.clash) : went.filter((w) => w === 3).length === 2 ? v(UI.broth) : went.filter((w) => w === 4).length === 1 ? v(UI.alone) : word ? v(UI.t_two) : '…'; speak(msg);
    hear(ctx, went.filter((w) => w === 3).length >= 3 ? 'boil' : 'slurp', 0.6); if (went.filter((w) => w === 4).length > 1) hear(ctx, 'aww', 0.4); if (people.some((_p, i) => !res.kept[i])) ctx.time.after(0.3, () => hear(ctx, 'laugh', 0.35));
    // What this round taught about the neighbours.
    const news: string[] = []; if (e.mode === 'night') { for (const i of movedBy) if (ears(i)) { const f = FOLK.indexOf(e.folk[i] as Who); if (s.moved[f] < 5) { s.moved[f]++; news.push(s.moved[f] === 5 ? v(UI.fullpage, called(ctx, e, i)) : v(UI.moved, called(ctx, e, i))); } } for (const [i, k] of Object.entries(guess)) { const f = FOLK.indexOf(e.folk[+i] as Who), ok = went[+i] === k; if (ok && !ears(+i) && s.guessed[f] < 10) s.guessed[f]++; news.push(ok ? (s.guessed[f] === 10 && !ears(+i) ? v(UI.fullpage, called(ctx, e, +i)) : v(UI.right)) : v(UI.wrong)); const p = people[+i]; const a = pic(ctx, ok ? 'tick' : 'cross', p.a.x + 24, p.a.y + 34, 21, { width: 46, height: 46 }); ctx.time.after(1.7, () => a.kill()); hear(ctx, ok ? 'right' : 'nope', 0.5); } keep(ctx, s); } if (news.length) ctx.time.after(1.15, () => { if (phase === 'eat') speak(news[news.length - 1], RED); });
    count();
  };
  const finish = (): void => { phase = 'wait'; e.sum = m.T.sum.slice(); e.kept = m.T.kept.slice(); ctx.audio.loop('market', { volume: 0 }); ctx.goto('done', e); };

  // ── the notebook of one neighbour
  const openBook = (start: number): void => {
    let who = start, parts: Actor[] = [], menu: Menu | null = null; finger.visible = false; hint = null; const put = (a: Actor): void => { parts.push(a); }, was = phase, dim = boxOf(ctx, 0, 0, 3400, 2400, 100, NIGHT); dim.alpha = 0.7; hear(ctx, 'paper', 0.5); const shut = (): void => { menu?.remove(); parts.forEach((a) => a.kill()); dim.kill(); sheet = null; clock = 0; light(); };
    const show = (index = -1): void => {
      menu?.remove(); parts.forEach((a) => a.kill()); parts = []; const f = e.folk[who], fi = typeof f === 'number' ? -1 : FOLK.indexOf(f), T = m.T, canGuess = was === 'real' && solo && e.mode === 'night' && fi >= 0, Y = 40; put(pic(ctx, 'panel', 0, Y, 101, { width: 690, height: 900 })); put(pic(ctx, 'h_' + people[who].f, -232, Y + 326, 102, { width: 140, height: 140 })); const nm = called(ctx, e, who); put(text(ctx, 60, Y + 366, nm, fit(nm, 380, 46, 28), 102, { font: big, color: RED })); put(text(ctx, 60, Y + 312, T.t ? v(UI.kept, T.kept[who]).replace('{m}', String(T.t)) : v(UI.nothing), 27, 102, { width: 420 }));
      const full = e.mode === 'night' && fi >= 0 && (ears(who) ? s.moved[fi] >= 5 : s.guessed[fi] >= 10); if (full) { const t = v(HABIT[fi]); put(text(ctx, 0, Y + 222, t, fit(t, 1100, 28, 23), 102, { width: 590, color: '#1d5a8f' })); } else if (fi >= 0 && e.mode === 'night') put(text(ctx, 0, Y + 222, ears(who) ? v(UI.pmove, s.moved[fi]) : v(UI.pguess, s.guessed[fi]), 27, 102, { color: DIM }));
      // Said and done, side by side.
      const lv = solo ? s.kit.book : 1, from = lv ? 0 : Math.max(0, T.t - 2), cell = (x: number, y: number, k: number): void => { put(pic(ctx, 'l_' + T.said[k][who], x, y, 103, { width: 60, height: 78 })); const lied = T.said[k][who] !== T.went[k][who]; put(pic(ctx, 'l_' + T.went[k][who], x, y - 76, 103, { width: 60, height: 78 })); if (!lied) put(pic(ctx, 'flower', x + 18, y - 98, 104, { width: 26, height: 26 })); put(text(ctx, x, y + 46, String(k + 1), 24, 103, { color: DIM })); };
      if (lv < 2 || T.t < 3) { put(text(ctx, -282, Y + 112, v(UI.saidit), fit(v(UI.saidit), 74, 27, 20), 102, { color: RED })); put(text(ctx, -282, Y + 36, v(UI.went), fit(v(UI.went), 74, 27, 20), 102, { color: RED })); for (let k = from; k < T.t; k++) cell(-210 + (k - from) * 68, Y + 112, k); }
      else for (const h of [0, 1]) { const y = Y + (h ? -64 : 118); put(text(ctx, -272, y - 38, v(h ? UI.evenr : UI.oddr), fit(v(h ? UI.evenr : UI.oddr), 100, 27, 20), 102, { color: RED })); for (let k = h, j = 0; k < T.t; k += 2, j++) cell(-160 + j * 100, y, k); }
      if (!lv && T.t > 2) put(text(ctx, 0, Y - 34, v(UI.buybook), fit(v(UI.buybook), 1100, 26, 23), 102, { width: 590, color: DIM }));
      const items: Item[] = [{ x: -250, y: Y - 370, w: 96, h: 84, image: 'small', label: '‹', size: 44, stay: true, pick: () => { who = who > (solo ? 1 : 0) ? who - 1 : n - 1; show(0); } }, { x: 250, y: Y - 370, w: 96, h: 84, image: 'small', label: '›', size: 44, stay: true, pick: () => { who = who < n - 1 ? who + 1 : solo ? 1 : 0; show(1); } }, button(v(UI.back), 0, Y - 370, shut, 300, { stay: true })];
      if (canGuess && !full) { put(text(ctx, 0, Y - 158, ears(who) ? v(UI.guess) : v(guess[who] === undefined && s.guessed[fi] < 2 ? UI.t_guess : UI.guess), 26, 102, { width: 600 })); STALLS.forEach((k) => { items.push({ x: (k - 2) * 112, y: Y - 252, w: 104, h: 116, image: 'small', stay: true, pick: () => { guess[who] = k; hear(ctx, 'tap'); show(3 + k); } }); put(pic(ctx, 'l_' + k, (k - 2) * 112, Y - 249, 106, { width: 70, height: 91 })); if (guess[who] === k) put(pic(ctx, 'tick', (k - 2) * 112 + 34, Y - 214, 107, { width: 48, height: 48 })); }); } menu = new Menu(ctx, items, index < 0 ? (canGuess && !full ? 3 : 2) : index, shut, 103); sheet = menu; const book = menu; sheet = { step: (dt) => { if (ctx.input.pressed('book')) shut(); else book.step(dt); } };
    }; show();
  };
  const pause = (): void => { const a = [boxOf(ctx, 0, 0, 3400, 2400, 120, NIGHT), pic(ctx, 'panel', 0, 0, 121, { width: 560, height: 520 }), text(ctx, 0, 130, v(UI.pause), fit(v(UI.pause), 460, 46, 28), 122, { font: big, color: RED })]; a[0].alpha = 0.75; const shut = (): void => { menu.remove(); a.forEach((b) => b.kill()); sheet = null; clock = 0; }, menu = new Menu(ctx, [button(v(UI.keep), 0, 10, shut, 380, { stay: true }), button(v(UI.out), 0, -110, () => { ctx.audio.loop('market', { volume: 0 }); ctx.goto(e.mode === 'friends' ? 'friends' : 'town'); }, 380)], 0, shut, 123); sheet = menu; };

  // ── who sits here tonight
  const intro = (): void => {
    const fresh = e.mode === 'night' ? e.folk.filter((f, i) => typeof f !== 'number' && !s.met[FOLK.indexOf(f)] && e.folk.indexOf(f) === i) : [], list = fresh.slice(0, 3) as Who[]; if (!solo) { startRound(); return; } const a: Actor[] = [boxOf(ctx, 0, 0, 3400, 2400, 90, NIGHT), pic(ctx, 'panel', 0, 20, 91, { width: 680, height: 820 })]; a[0].alpha = 0.62; const head = list.length ? v(UI.newface) : e.mode === 'odd' ? v(UI.oddintro) : nightLabel; a.push(text(ctx, 0, 362, head, fit(head, 490, 44, 23), 92, { font: big, color: RED }));
    if (list.length) list.forEach((w, i) => { const y = 250 - i * 168 - (list.length === 1 ? 56 : 0); a.push(pic(ctx, 'h_' + w, -230, y, 92, { width: 140, height: 140 }), text(ctx, 60, y + 38, v(NAMES[w]), 34, 92, { font: big, color: WINE }), text(ctx, 60, y - 22, v(LINES[w][0]), fit(v(LINES[w][0]), 740, 28, 23), 92, { width: 410 })); });
    if (list.length && list.length < 3) e.folk.slice(1).forEach((_f, i) => { a.push(pic(ctx, 'h_' + people[i + 1].f, (i - (n - 2) / 2) * 104, list.length === 1 ? -40 : -112, 92, { width: 98, height: 98 })); });
    if (!list.length) e.folk.slice(1).forEach((_f, i) => { const x = ((i % 3) - 1) * 190 + (n - 1 === 4 && i === 3 ? 190 : n - 1 === 5 && i > 2 ? 95 : 0), y = 230 - Math.floor(i / 3) * 210; a.push(pic(ctx, 'h_' + people[i + 1].f, x, y, 92, { width: 150, height: 150 }), text(ctx, x, y - 92, called(ctx, e, i + 1, true), 27, 92, { color: WINE })); });
    a.push(text(ctx, 0, -218, v(UI.goal, e.pass), fit(v(UI.goal, e.pass), 560, 34, 25), 92, { color: '#1d5a8f' })); list.forEach((w) => { s.met[FOLK.indexOf(w)] = 1; }); keep(ctx, s); const menu = new Menu(ctx, [button(v(UI.sit), 0, -312, () => { menu.remove(); a.forEach((b) => b.kill()); sheet = null; clock = 0; startRound(); }, 360, { stay: true, h: 104 })], 0, undefined, 93); sheet = menu;
  };

  const g = globalThis as { __pt?: object }; if (g.__pt) Object.assign(g.__pt, { raw: { m, e, s, HABITS }, now: () => ({ phase, turn, t: m.T.t, food: m.T.food, says, sum: m.T.sum, sheet: !!sheet, focus }), choose, rowY: (k: number) => rowY(k), feet, homeX, openBook });
  count(); rows.forEach((r) => r.number.setText('')); intro(); rise(ctx);
  steps(ctx, (dt) => {
    clock += dt; if (hint && finger.visible) { const u = (ctx.time.now * 1.1) % 1; finger.x = hint.x + 18; finger.y = hint.y - 40 - Math.sin(u * Math.PI) * 14; } if (sheet) { sheet.step(dt); held = 'x'; return; }
    if (shown < m.T.sum[0]) { shown = Math.min(m.T.sum[0], shown + dt * 22); sumText.setText(solo ? `${Math.round(shown)} / ${e.pass}` : ''); } bookB.on = m.T.t > 0 && canPick() && n > e.humans - 1; const hit = poke(ctx, knobs); if (hit === pauseB) { pause(); return; } if (hit === bookB) { openBook(solo ? 1 : 0); return; }
    if (phase === 'eat') { const p = ctx.input.pointer; if (clock > 0.7 && (ctx.input.pressed('ok') || (p.pressed && !overKnob(knobs, p.x, p.y)))) quick = true; if (clock > (quick ? 0.75 : 2.5)) { if (m.over) finish(); else startRound(); clock = 0; } return; }
    if (!canPick()) return; const st = ctx.input.stick('move'), dy = st.y > 0.5 ? 1 : st.y < -0.5 ? -1 : 0, dx = st.x > 0.5 ? 1 : st.x < -0.5 ? -1 : 0, now = `${dx},${dy}`; if (held !== now && held !== 'x') { if (dy) { focus = (focus - dy + 5) % 5; hear(ctx, 'tap', 0.3, 1.2); light(); } else if (dx && solo && m.T.t) openBook(dx > 0 ? 1 : n - 1); } held = now; for (const k of STALLS) if (ctx.input.pressed('s' + (k + 1))) { focus = k; hear(ctx, 'tap', 0.3, 1.2); light(); }
    if (ctx.input.pressed('ok')) { choose(focus as Stall); return; } const p = ctx.input.pointer; if (p.pressed && !overKnob(knobs, p.x, p.y)) { const k = rows.findIndex((r) => Math.abs(p.y - r.y) < 76 && Math.abs(p.x) < 352); if (k >= 0) { focus = k; choose(k as Stall); } else if (p.y < feet + 190 * Z && p.y > feet - 40) { const i = people.findIndex((w) => Math.abs(p.x - w.x) < gap / 2); if (i >= e.humans) openBook(i); } }
  });
}
