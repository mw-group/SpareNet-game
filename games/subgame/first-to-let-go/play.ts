// One night in the kitchen: a chore, a jar that fills, hands on the table, and the first one to let go.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { INK, ready } from './art';
import { clamp, keep, L, load, Menu, PAPER, pic, RED, rise, text } from './kit';
import * as R from './rules';
import { hear } from './sounds';
import { BOT_NAMES, CHORE_NAMES, fill, HOUSE_NAMES, HOUSE_TIPS, SAY, TEXT, type Words } from './words';

/** `house`: alone with neighbours. `people`: that many round one device, with a list and hidden or open cards. */
export interface PlayData { house?: number; people?: number; list?: R.Chore[]; secret?: boolean; blind?: boolean; lord?: boolean }
export interface Ended extends PlayData { night: R.Night; won: boolean; spoon: boolean; pay: number; first: boolean; proud: R.Chore[] }
const KEYS = ['A', 'F', 'J', ';', '—', '↵'], COLS: Record<number, number[]> = { 1: [350], 2: [-360, 360], 3: [-510, -310, 360], 4: [-500, -280, 280, 500], 5: [-548, -388, -228, 280, 490], 6: [-548, -388, -228, 228, 388, 548] };

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { house: 0 }, lang = L(ctx), saved = load(ctx), solo = data.house !== undefined, h = data.house ?? 0, H = R.HOUSES[h], people = data.people ?? 0, list = data.list ?? (solo ? H.list : R.PARTY[people]), bots = solo ? H.folk : [], lesson = solo && h === 0 && !saved.seen.includes('lesson');
  const y = R.open(list, solo ? [null, ...bots] : Array<null>(people).fill(null), solo ? saved.gear : R.NO_GEAR, Math.floor(Math.random() * 1e9)); if (lesson) { y.cost[0].fill(4 - Math.min(3, saved.gear.apron)); y.cost[1].fill(6); } y.cardTime = lesson ? 0.8 : solo ? 1.5 : 2.8;
  const cols = COLS[solo ? bots.length : people], small = cols.length > 4 ? 0.78 : 1, name = (i: number): string => (solo ? (i ? BOT_NAMES[bots[i - 1]][lang] : '') : fill(TEXT.player, lang, i + 1)), look = (i: number): string => (solo ? (i ? bots[i - 1] : 'p0') : 'p' + i), xOf = (i: number): number => (solo ? cols[i - 1] : cols[i]);
  ctx.audio.music(null); const radio: Loop = ctx.audio.loop('radio', { volume: 0.3 }); let loud = 0.3; ctx.platform.event('level_start', { level: h + 1 }); ctx.platform.mayLeave(false); ready(ctx, ['note', 'note_now', 'sweat', 'sweat_off']); pic(ctx, 'room' + (solo ? [0, 0, 1, 2, 0, 1, 2, 0, 2, 1][h] : people % 3), 0, 0, 0);

  // ───────── The table ─────────
  interface Seat { body: Actor | null; arm: Actor; pad: Actor; note: Actor[]; face: string; tag: Actor | null; mark: Actor | null; x: number }
  const seats: Seat[] = []; for (let i = 0; i < y.n; i++) {
    if (solo && !i) { seats.push({ body: null, arm: pic(ctx, 'mine', 0, -350, 12, { width: 208, height: 256 }), pad: pic(ctx, 'pad0', 0, -292, 11, { width: 170, height: 95 }), note: [], face: '', tag: null, mark: null, x: 0 }); continue; }
    const x = xOf(i), body = pic(ctx, look(i), x, -60 + 130 * small, 3, { width: 220 * small, height: 260 * small }), pad = pic(ctx, `pad${solo ? [0, 1, 2, 3][i] : i}`, x, -194, 5), arm = pic(ctx, 'arm_' + look(i), x, -132, 6); pic(ctx, 'plate', x, -60 + 270 * small + 14, 4, { width: solo ? 176 : 118, height: 44 }).visible = !solo;
    seats.push({ body, arm, pad, note: [], face: '', tag: null, mark: solo ? null : text(ctx, x, -60 + 270 * small + 16, '0', 36, 5, { font: 'num' }), x });
  }
  const put = (i: number, f: string): void => { const s = seats[i]; if (!s.body || s.face === f) return; s.face = f; const n = look(i) + (f ? '_' + f : ''); pic(ctx, n, 0, 900, 0).kill(); s.body.setImage(n); };
  pic(ctx, 'jar_back', 0, -36, 8, { width: 290, height: 336 }); pic(ctx, 'jar', 0, -36, 10, { width: 290, height: 336 }); const cloth = data.blind ? pic(ctx, 'room1', 0, -900, 0) : null; void cloth; const count = text(ctx, 0, -40, '', 150, 11, { font: 'num', color: '#ffffff', outline: { color: INK, width: 20 } }); let sweets: Actor[] = [];
  const spotOf = (k: number): [number, number] => { const row = Math.floor(k / 4), q = k % 4; return [-93 + q * 62 + (row % 2 ? 8 : -4) + (row === 3 ? 28 : 0), -166 + row * 45]; };
  // The list of the night, pinned along the top.
  const wide = Math.min(76, (solo ? 960 : 1130) / list.length), notes = list.map((z, k) => { const x = -632 + wide * (k + 0.5); return { x, back: pic(ctx, 'note', x, 314, 20, { width: wide + 2, height: 84 }), icon: pic(ctx, 'do_' + z, x - 1, 312, 21, { width: wide * 0.72, height: wide * 0.66 }), dots: Array.from({ length: R.DREAD[z][1] }, (_, q) => pic(ctx, 'pip', x - 1 + (q - (R.DREAD[z][1] - 1) / 2) * 17, 283, 22, { width: 17, height: 19 })) }; });
  pic(ctx, 'pause', 600, 316, 30); let scoreText: Actor | null = null; if (solo) { pic(ctx, 'plate', 456, 316, 20, { width: 212, height: 64 }); text(ctx, 400, 318, TEXT.score[lang], 25, 21); scoreText = text(ctx, 497, 318, '', 34, 21, { font: 'num' }); }
  const showScore = (): void => { scoreText?.setText(`${y.score[0] + R.START}/${y.score[0] + R.START >= H.goal ? H.spoon : H.goal}`); seats.forEach((s, i) => s.mark?.setText(String(y.score[i]))); }; showScore();

  // ───────── What stands before me ─────────
  let card: Actor[] = [], mine: Actor[] = [], gainText: Actor | null = null, gainIs = '', bubble: Actor[] = [], bubbleLeft = 0, note: Actor[] = [], noteIs = '', noteLeft = 0, noteRank = 0, books: Actor[] = [];
  const widthOf = (s: string, size: number): number => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 255 ? 1 : 0.58), 0) * size;
  const say = (words: string, seconds: number, rank = 1): void => { if (words === noteIs) { noteLeft = Math.max(noteLeft, seconds); return; } if (noteIs && words && rank < noteRank) return; for (const a of note) a.kill(); note = []; noteIs = words; noteLeft = seconds; noteRank = words ? rank : 0; if (!words) return; const wd = clamp(widthOf(words, 32) + 80, 260, 1150); note = [pic(ctx, 'plate', 0, 108, 40, { width: wd, height: 66 }), text(ctx, 0, 110, words, 32, 41)]; };
  const talk = (i: number, words: string, stay = 2.4): void => { for (const a of bubble) a.kill(); const wd = clamp(widthOf(words, 27) + 60, 170, 390), x = Math.sign(seats[i].x) * clamp(Math.abs(seats[i].x), 206 + wd / 2, 632 - wd / 2); bubble = [pic(ctx, 'bubble', x, 226, 34, { width: wd, height: 92 }), text(ctx, x, 235, words, 27, 35, PAPER)]; bubbleLeft = stay; hear(ctx, 'talk', 0.6, { tim: 1.3, bro: 1.5, zhou: 0.8, min: 1.05, yue: 1.25, qiao: 1.1, sis: 1.2, stone: 0.6, lord: 0.75 }[bots[i - 1]] ?? 1); };
  const line = (i: number): void => { const l = SAY[bots[i - 1]]; if (!l) return; const last = [...y.log].reverse().find((q) => q.who === 0), k = bots[i - 1] === 'lord' && last ? 0 : Math.floor(Math.random() * l.length); if (bots[i - 1] === 'lord' && !last && k === 0) return; talk(i, fill(l[k] as Words, lang, last?.price ?? 0)); };
  const busy = (i: number): void => { const s = seats[i]; for (const a of s.note) a.kill(); s.note = []; const n = y.away[i], here = n === 0; if (s.body) s.body.visible = here; s.arm.visible = here; if (here || !s.body) return; const z = [...y.log].reverse().find((l) => l.who === i), idle = !z || z.chore + (R.DREAD[list[z.chore]][1] || 0) < y.j; if (idle) { s.note = [pic(ctx, 'mini', s.x, 0, 4, { width: 150, height: 60 }), text(ctx, s.x, 2, TEXT.rest[lang], 25, 5, { ...PAPER, width: 146 })]; return; } s.note = [pic(ctx, 'note', s.x, 40, 4, { width: 150 * small, height: 164 * small }), pic(ctx, 'do_' + list[z?.chore ?? 0], s.x, 58, 5, { width: 84 * small, height: 77 * small }), text(ctx, s.x, 40 - 40 * small, fill(TEXT.away, lang, n), 25, 5, { ...PAPER, width: 200 })]; };
  const showCard = (): void => {
    for (const a of card) a.kill(); for (const a of mine) a.kill(); for (const a of books) a.kill(); books = []; mine = []; const z = list[y.j], n = solo ? y.long[0][y.j] : R.DREAD[z][1]; card = [pic(ctx, 'card', 0, 212, 24, { width: 424, height: 132 }), pic(ctx, 'do_' + z, -140, 214, 25, { width: 108, height: 99 }), text(ctx, 58, 234, CHORE_NAMES[z][lang], widthOf(CHORE_NAMES[z][lang], 36) > 270 ? 28 : 36, 25, { ...PAPER, font: 'sign', width: 290 }), text(ctx, 58, 190, n ? fill(TEXT.rounds, lang, n) : TEXT.quick[lang], 26, 25, { ...PAPER, color: n ? RED : '#2d8648', width: 290 })]; for (const a of card) { const y0 = a.y; a.y += 90; a.alpha = 0; void a.tween({ y: y0, alpha: 1 }, 0.22, 'back'); }
    notes.forEach((q, k) => { q.back.setImage(k === y.j ? 'note_now' : 'note'); const f = k < y.j ? 0.45 : 1; q.back.alpha = q.icon.alpha = f; for (const d of q.dots) d.alpha = f; });
    if (solo && y.away[0] === 0) {
      const c0 = y.cost[0][y.j], x = -418; mine = [pic(ctx, 'card', x, -292, 26, { width: 420, height: 116 }), text(ctx, x - 108, -272, TEXT.dread[lang], 27, 27, { ...PAPER, width: 190 }), text(ctx, x + 134, -290, String(c0), 82, 27, { font: 'num', color: RED, outline: { color: INK, width: 9 } })]; for (let k = 0; k < Math.max(7, c0); k++) mine.push(pic(ctx, k < c0 ? 'sweat' : 'sweat_off', x - 178 + k * (c0 > 9 ? 17 : 24), -312, 27, { width: 21, height: 27 }));
      mine.push(pic(ctx, 'card', 418, -292, 26, { width: 420, height: 116 }), text(ctx, 340, -290, TEXT.now[lang], 30, 27, { ...PAPER, width: 200 })); gainText = text(ctx, 520, -288, String(-c0), 70, 27, { font: 'num', color: RED, outline: { color: INK, width: 9 } }); mine.push(gainText); gainIs = '';
      if (saved.gear.book) seats.forEach((s, i) => { if (!i || y.away[i]) return; const own = y.log.filter((l) => l.who === i), same = [...own].reverse().find((l) => list[l.chore] === z) ?? own[own.length - 1]; if (!same) return; const words = fill(TEXT.lastTime, lang, same.price) + (saved.gear.book > 1 && own.length > 1 ? ' · ' + fill(TEXT.mean, lang, (own.reduce((a, l) => a + l.price, 0) / own.length).toFixed(1)) : ''), wd = widthOf(words, 25) + 44; books.push(pic(ctx, 'mini', s.x, -26, 6.5, { width: wd, height: 56 }), text(ctx, s.x + 2, -23, words, 25, 6.6, { ...PAPER, width: wd })); });
    }
    if (!solo) seats.forEach((s, i) => { if (y.away[i]) return; const c0 = y.cost[i][y.j]; const back = pic(ctx, 'tag', s.x, -298, 15, { width: 128, height: 96 }), t = text(ctx, s.x, -294, data.secret ? '?' : String(c0), 58, 16, { font: 'num', color: RED, outline: { color: INK, width: 8 } }); mine.push(back, t); if (data.secret) shown[i] = { t, is: '?' }; });
  };
  const shown: { t: Actor; is: string }[] = [];

  // ───────── What happens ─────────
  let clock = 0, menu: Menu | null = null, panel: Actor[] = [], stopped = false, over = false, spoke = 0; const proud: R.Chore[] = [];
  const pop = (x: number, yy: number, words: string, color: string, size = 70): void => { const t = text(ctx, x, yy, words, size, 50, { font: 'num', color, outline: { color: INK, width: 13 } }); t.scaleX = t.scaleY = 0.4; void t.tween({ scaleX: 1, scaleY: 1, y: yy + 50 }, 0.25, 'back').then(() => t.tween({ alpha: 0, y: yy + 90 }, 0.8, 'in')).then(() => t.kill()); };
  const wipeJar = (to?: [number, number]): void => { const old = sweets; sweets = []; old.forEach((a, k) => { a.layer = 45; void a.tween(to ? { x: to[0] + (k % 5) * 14 - 28, y: to[1], scaleX: 0.5, scaleY: 0.5 } : { y: a.y + 420, alpha: 0 }, 0.35 + k * 0.02, 'in').then(() => a.kill()); }); };
  const hum = (v: number): void => { if (Math.abs(v - loud) > 0.004) { loud = v; radio.volume = v; } };
  const tell = (e: R.Event): void => {
    if (e.what === 'card') { hear(ctx, 'card', 0.7); showCard(); seats.forEach((_, i) => put(i, '')); if (solo && y.j > 0 && y.j % 3 === 1) { const l = bots.map((_, i) => i + 1).filter((i) => !y.away[i]); if (l.length) line(l[Math.floor(Math.random() * l.length)]); } if (!y.human.some((v, i) => v && !y.away[i])) say(fill(TEXT.out, lang, y.away[0]), 6, 2); }
    if (e.what === 'go') { hear(ctx, 'press', 0.8); if (noteRank < 4) say('', 0); }
    if (e.what === 'candy') { hear(ctx, 'candy', 0.9, 0.9 + e.n * 0.035); if (!data.blind) { const [x, yy] = spotOf(e.n - 1), a = pic(ctx, 'candy' + ((e.n * 3 + y.j) % 5), x, 170, 9, { width: 70, height: 47 }); a.angle = (e.n * 47) % 40 - 20; void a.tween({ y: yy }, 0.2, 'in'); sweets.push(a); count.setText(String(e.n)); count.scaleX = count.scaleY = 1.18; void count.tween({ scaleX: 1, scaleY: 1 }, 0.18); } }
    if (e.what === 'tell') { put(e.who, 'tell'); }
    if (e.what === 'gone') {
      const i = e.who, z = list[y.j], s = seats[i], me = solo && i === 0, good = e.gain >= 0; hear(ctx, 'let'); put(i, good ? 'glad' : 'sigh'); wipeJar(solo && !i ? [0, -300] : [s.x, 60]); count.setText(''); if (data.blind) pop(0, 0, String(e.price), '#ffffff', 120);
      ctx.time.after(0.3, () => { hear(ctx, me ? (good ? 'good' : 'bad') : y.human[i] ? (good ? 'good' : 'bad') : 'theirs', 0.8); if (y.human[i]) pop(s.x, s.body ? 170 : -160, (e.gain > 0 ? '+' : '') + e.gain, good ? '#ffd52e' : '#ff8fb0', 84); showScore(); });
      if (me || !solo) say(!good ? (e.price <= 4 ? TEXT.bad[lang] : `${e.gain}…`) : solo && e.second >= 0 && e.second < 0.6 ? fill(TEXT.close, lang, Math.max(0.01, e.second).toFixed(2)) : e.price >= 10 ? fill(TEXT.great, lang, e.price) : TEXT.fine[lang], 1.5, 3); else { say(fill(TEXT.theirs, lang, name(i), e.price), 1.4, 3); }
      if (solo && me && good && e.price >= R.PROUD && !load(ctx).proud.includes(z)) { proud.push(z); const q = load(ctx); q.proud.push(z); keep(ctx, q); ctx.time.after(0.9, () => { hear(ctx, 'spoon'); say(TEXT.proudNew[lang], 1.6, 5); }); }
      ctx.time.after(0.9, () => { if (y.long[i][y.log[y.log.length - 1].chore] && y.away[i]) hear(ctx, 'door', 0.5); for (let q = 0; q < y.n; q++) busy(q); });
    }
    if (e.what === 'nobody') { hear(ctx, 'nobody'); wipeJar(); count.setText(''); say(TEXT.nobody[lang], 1.6, 4); for (const i of e.folk) { put(i, 'sigh'); if (y.human[i]) pop(seats[i].x, seats[i].body ? 170 : -160, '-' + R.FINE, '#ff8fb0', 84); } showScore(); }
    if (e.what === 'skip') for (const i of e.folk) { busy(i); }
    if (e.what === 'back') { ctx.time.after(1, () => { hear(ctx, 'back', 0.5); for (let q = 0; q < y.n; q++) busy(q); }); }
    if (e.what === 'end') { over = true; ctx.time.after(0.4, leave); }
  };
  const leave = (): void => {
    const s = load(ctx), total = y.score[0] + R.START, won = !solo || total >= H.goal, spoon = solo && total >= H.spoon && !s.spoons[h], first = solo && won && s.won <= h, pay = solo ? Math.max(3, y.score[0]) + (won ? R.nightPay(h) : 0) : 0; s.candy += pay; if (spoon) s.spoons[h] = true; if (first) s.won = h + 1; if (lesson) s.seen.push('lesson'); keep(ctx, s); ctx.platform.event(won ? 'level_complete' : 'level_fail', { level: h + 1, score: total }); ctx.goto('result', { ...data, night: y, won, spoon, pay, first, proud } satisfies Ended);
  };
  const halt = (): void => {
    if (stopped || over) return; stopped = true; hear(ctx, 'tap'); ctx.platform.mayLeave(true); panel = [ctx.world.spawn({ x: 0, y: 0, layer: 55, shape: { kind: 'rect', width: 1400, height: 800, color: INK + 'b0' } }), pic(ctx, 'sheet', 0, 0, 56, { width: 520, height: 500 }), text(ctx, 0, 176, TEXT.rest[lang], 54, 57, { ...PAPER, font: 'sign' })]; const go = (): void => { stopped = false; menu?.remove(); menu = null; for (const a of panel) a.kill(); panel = []; ctx.platform.mayLeave(false); };
    menu = new Menu(ctx, [{ x: 0, y: 82, w: 380, h: 112, size: 34, image: 'btn_main', label: TEXT.on[lang], stay: true, pick: go }, { x: 0, y: -34, w: 380, h: 104, image: 'btn_side', label: TEXT.again[lang], pick: () => ctx.goto('play', { ...data }) }, { x: 0, y: -146, w: 380, h: 104, image: 'btn_side', label: TEXT.leave[lang], pick: () => ctx.goto(solo ? 'houses' : 'party', { at: h }) }], 0, go);
  };
  const press = (): boolean[] => {
    const input = ctx.input, out = Array<boolean>(y.n).fill(false); for (const f of input.pointers) { if (f.pressed && Math.hypot(f.x - 600, f.y - 316) < 62) { halt(); return out; } if (!f.down) continue; if (solo) out[0] = true; else { let k = 0; cols.forEach((x, i) => { if (Math.abs(f.x - x) < Math.abs(f.x - cols[k])) k = i; }); out[k] = true; } }
    const keys = ['ka', 'kf', 'kj', 'ks', 'space', 'ok'].map((a) => input.down(a)), pads = [input.down('a1') || input.down('lb'), input.down('a2') || input.down('rb'), input.down('a3') || input.down('l2'), input.down('a4') || input.down('r2'), input.down('l3'), input.down('r3')]; if (solo) { if ([...keys, ...pads].some(Boolean)) out[0] = true; } else for (let i = 0; i < y.n; i++) if (keys[i] || pads[i]) out[i] = true; return out;
  };
  const hand = pic(ctx, 'hand', 170, -250, 60); hand.visible = false; let was: boolean[] = y.human.map(() => false);
  if (solo) say(`${HOUSE_NAMES[h][lang]}  ${HOUSE_TIPS[h][lang]}`, 2.6, 4); else if (data.secret) say(TEXT.secretTip[lang], 4, 4); if (!solo) seats.forEach((s, i) => { const t = text(ctx, s.x, -244, ctx.input.device === 'touch' ? '' : KEYS[i] === '—' ? 'Space' : KEYS[i] === '↵' ? 'Enter' : KEYS[i], 30, 9, { font: 'num', outline: { color: INK, width: 7 } }); ctx.time.after(12, () => { if (t.alive) t.kill(); }); });

  ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => {
    menu?.step(dt); if (stopped) return; if (ctx.input.pressed('pause')) { halt(); return; } clock += dt; if (noteIs && (noteLeft -= dt) <= 0) say('', 0); if (bubble.length && (bubbleLeft -= dt) <= 0) { for (const a of bubble) a.kill(); bubble = []; } if (over) return;
    const down = press(); if (stopped) return; const free = y.human.some((v, i) => v && !y.away[i]), speed = free ? 1 : 2.6; for (let left = Math.min(dt, 0.1) * speed; left > 0; left -= 0.01) { R.step(y, Math.min(0.01, left), down); if (y.events.length) break; } for (const e of y.events.splice(0)) tell(e);
    // Hands: whoever holds on lies flat on the button.
    seats.forEach((s, i) => { if (y.away[i] > 0 && y.phase !== 'after') return; const on = y.human[i] ? down[i] : y.hand[i], big = !s.body, up = big ? -350 : -132, to = on ? up : big ? up - 46 : up + 20; s.arm.y += (to - s.arm.y) * Math.min(1, dt * 22); if (s.face === 'tell') s.arm.angle = Math.sin(clock * 5) * 1.6; else s.arm.angle = 0; if (on !== was[i]) { s.pad.setImage(`pad${solo ? i : i}${on ? '_on' : ''}`); pic(ctx, `pad${i}`, 0, 900, 0).kill(); pic(ctx, `pad${i}_on`, 0, 900, 0).kill(); s.pad.setImage(`pad${i}${on ? '_on' : ''}`); if (y.human[i] && on) hear(ctx, 'press', 0.5); was[i] = on; } });
    // The kitchen falls silent while everybody waits.
    hum(y.phase === 'count' ? (data.blind ? 0.03 : clamp(0.3 - (y.count - 3) * 0.05, 0, 0.3)) : 0.3);
    if (solo && gainText?.alive && y.away[0] === 0 && (y.phase === 'count' || y.phase === 'ready')) { const g = y.count - y.cost[0][y.j], s = data.blind ? '?' : (g > 0 ? '+' : '') + g; if (s !== gainIs) { gainIs = s; const old = gainText, t = text(ctx, old.x, old.y, s, 70, 27, { font: 'num', color: data.blind ? '#ffffff' : g > 0 ? '#4fb457' : RED, outline: { color: INK, width: 9 } }); mine[mine.indexOf(old)] = t; gainText = t; old.kill(); if (g === 1) { t.scaleX = t.scaleY = 1.4; void t.tween({ scaleX: 1, scaleY: 1 }, 0.25); } } }
    if (data.secret) shown.forEach((q, i) => { if (!q?.t.alive) return; const s = (y.phase === 'card' || y.phase === 'ready') && down[i] && y.t < 2.8 ? String(y.cost[i][y.j]) : '?'; if (s !== q.is) { q.is = s; q.t.setText(s); } });
    if (y.phase === 'ready' && free) { const lack = y.human.some((v, i) => v && !y.away[i] && !down[i]); if (lack && y.t > 0.4) { const d = ctx.input.device; say(solo ? (d === 'touch' ? TEXT.holdTouch : d === 'pad' ? TEXT.holdPad : TEXT.holdKeys)[lang] : TEXT.wait[lang], 0.4, 4); if (solo) { hand.visible = y.j < 2 || y.t > 3; hand.y = -236 + Math.abs(Math.sin(clock * 3)) * 16; } } else hand.visible = false; } else hand.visible = false;
    if (lesson && y.phase === 'count' && y.j < 2) say(y.count <= y.cost[0][y.j] ? TEXT.worth[lang] : fill(TEXT.more, lang, y.cost[0][y.j]), 0.4, 2); if (solo && y.phase === 'count' && y.count >= 11 && clock - spoke > 14) { const i = bots.indexOf('stone') + 1; if (i && !y.away[i]) { spoke = clock; talk(i, SAY.stone![1][lang]); } }
  } }); rise(ctx);
}
