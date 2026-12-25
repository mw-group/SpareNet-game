// One trip: filling the case, seven mornings, seven photographs, the washing line, and the page of postcards at the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CORAL, CREAM, INK, MID, MUSTARD, ORDER, picture, SIZES, SW, TEAL } from './art';
import { easeBoth, easeOut, Sheet, Stage } from './kit';
import { ANYWHERE, begin, canWash, complete, dice, dirty, feels, finesse, FIRST, keepsDry, leaves, LENT, letter, live, look, looks, medal, NAKED, need, night, PIECES, PLACES, RANGE, roll, room, stamps, suits, total, used, warmth, wet, type Day, type Trip, type Wear } from './rules';
import { hear } from './sounds';
import { ASK, BARSO, COLUMN, EVENT, GRANNY, KIND, MEDAL, MILO, ODETTE, PIECE, PLACE, PLAN, say, W } from './words';

export interface Order { place: number; small: boolean }
interface Now extends Order { list: number[]; trip: Trip | null; told: number[]; read: number }
export interface Kept { best: number[]; tight: number[]; own: number[]; now: Now | null; seed: number; far: number; packed: Record<string, number[]> }
export const kept = (ctx: Ctx): Kept => ({ best: [], tight: [], own: FIRST.slice(), now: null, seed: 0, far: 0, packed: {}, ...ctx.save.get<Partial<Kept>>('all', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
/** Coins: one for every stamp of the best walk of each trip, less what was bought. */
export const purse = (k: Kept): number => [...k.best, ...k.tight].reduce((a, b) => a + (b ?? 0), 0) + k.far - k.own.reduce((a, i) => a + PIECES[i].price, 0);
export const home = (k: Kept, i: number): boolean => i < 0 || (k.best[i] ?? 0) > 0;
/** The letter of this week for "anywhere". */
export const week = (ctx: Ctx, k: Kept): number => { if (!k.seed) { k.seed = 1 + Math.floor(ctx.random.next() * 1e8); keep(ctx, k); } return k.seed; };

/** The traveller. x, y is the middle of the drawing. */
export class Figure {
  private body: Actor[] = []; private worn: { a: Actor; name: string; k: number }[] = []; private mood: Actor; private sheet: Sheet; now: Wear = NAKED.slice();
  constructor(readonly s: Stage, public x: number, public y: number, public size: number, readonly layer: number, w: Wear, face = 'f-ok') {
    this.sheet = s.sheet; this.body.push(s.pic('body', 0, 0, layer, 1)); this.mood = s.pic(face, 0, 0, layer + 0.35, 1); this.wear(w);
  }
  wear(w: Wear): void {
    this.now = w.slice(); const below = this.s.sheet; this.s.sheet = this.sheet;
    ORDER.forEach((k, z) => { const n = w[k] >= 0 ? 'g' + w[k] : '', old = this.worn.find((q) => q.k === k); if (old?.name === n) return; if (old) { old.a.kill(); this.worn.splice(this.worn.indexOf(old), 1); } if (n) this.worn.push({ a: this.s.pic(n, 0, 0, this.layer + (w[k] === 25 ? 0.8 : 0.4 + z * 0.05), 1), name: n, k: k }); });
    this.s.sheet = below; this.place();
  }
  face(n: string): void { picture(this.s.ctx, n); this.mood.setImage(n); }
  place(): void { const put = (a: Actor, m: [number, number]): void => { a.x = this.x + m[0] * this.size; a.y = this.y - m[1] * this.size; a.scaleX = a.scaleY = this.size; }; put(this.body[0], [0, 0]); put(this.mood, MID('f-ok')); for (const q of this.worn) put(q.a, MID(q.name)); }
  /** Which piece a finger touches. */
  at(x: number, y: number): number { const u = Math.abs(x - this.x) / this.size, v = -(y - this.y) / this.size, w = this.now; if (u > 90 || v < -180 || v > 185) return -1; if (v > 128) return w[4]; if (v > 40 && w[3] < 0) return w[2]; if (v < -58 && v > -96 && w[5] >= 0) return w[5]; return w[3] >= 0 ? w[3] : v > 40 ? w[2] : w[0] >= 0 ? w[0] : w[1]; }
}

/** A piece of clothing on a card. */
export function tile(s: Stage, i: number, x: number, y: number, w: number, h: number, layer: number, style: string, o: { left?: number; cells?: boolean; faint?: boolean } = {}): Actor {
  const f = s.plate(style, x, y, w - 6, h - 6, layer), high = SIZES['g' + i][1], foot = o.left !== undefined || o.cells ? 22 : 0, a = s.pic('g' + i, x, y + foot / 2, layer + 0.1, Math.min((w - 8) / 146, (h - 20 - foot) / high, 1.15)); if (o.faint) a.alpha = 0.3;
  if (o.left !== undefined && PIECES[i].wears < 99) for (let q = 0; q < PIECES[i].wears; q++) s.box(x + (q - (PIECES[i].wears - 1) / 2) * 13, y - h / 2 + 15, 9, 9, q < o.left ? TEAL : '#cbbd9c', layer + 0.2, 5);
  if (o.cells) { const n = PIECES[i].cells, m = Math.ceil(n); for (let q = 0; q < m; q++) s.box(x + (q - (m - 1) / 2) * 16 - (n - q < 1 ? 3 : 0), y - h / 2 + 15, n - q < 1 ? 6 : 12, 12, CORAL, layer + 0.2, 2); }
  return f;
}
const SORT = [0, 2, 3, 4, 1, 5], sorted = (l: number[]): number[] => l.slice().sort((a, b) => SORT.indexOf(PIECES[a].kind) - SORT.indexOf(PIECES[b].kind) || a - b);
const DOTS = ['#c8402c', '#1f6f9c', '#7c3a5c', '#2f7a4a'];

/** Seven days in a row: four that are sure, three with two chances until their morning comes. */
function calendar(s: Stage, place: number, y: number, layer: number, trip?: Trip): void {
  const P = PLACES[place];
  for (let i = 0; i < 7; i++) {
    const x = (i - 3) * 101, now = trip?.day === i, past = !!trip && i < trip.day, sure = i < 4 || (!!trip && i <= trip.day), list: Day[] = sure ? [trip ? trip.days[i] : P.sure[i]] : P.maybe[i - 4]; s.plate(now ? 'now' : past ? 'off' : 'card', x, y, 96, 112, layer);
    s.print(x, y + 34, list.map((q) => q.t).filter((t, j, l) => l.indexOf(t) === j).join('/') + '°', 27, INK, layer + 1, 88);
    if (past) { for (let q = 0; q < 4; q++) s.box(x + (q - 1.5) * 19, y + 2, 14, 14, trip!.got[i][q] ? DOTS[q] : '#a89c82', layer + 1, 7); } else list.forEach((q, j) => s.pic(q.rain ? 'rain' : 'sunny', x + (list.length > 1 ? (j - 0.5) * 38 : 0), y + 2, layer + 1, list.length > 1 ? 0.5 : 0.56));
    s.pic('plan' + list[0].plan, x, y - 34, layer + 1, 0.56);
  }
}

// ───────── Packing ─────────

export function packScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), L = s.lang, k = kept(ctx), { place, small } = (data as Order | undefined) ?? { place: 1, small: false }, t = (key: string, ...v: (string | number)[]): string => say(W[key], L, ...v);
  if (place === ANYWHERE) letter(week(ctx, k)); ctx.platform.mayLeave(false); clear(ctx, 'floor'); ctx.audio.music('quiet', { volume: 0.45, fade: 1 });
  const id = place + (small ? 's' : ''), size = room(place, small), coatOf = (l: number[]): number => l.filter((i) => PIECES[i].kind === 3).sort((a, b) => PIECES[b].cells - PIECES[a].cells)[0] ?? -1;
  let list = (k.now?.place === place && k.now.small === small && !k.now.trip ? k.now.list : k.packed[id] ?? []).filter((i) => k.own.includes(i)); let part = new Sheet(), info = '';
  s.box(0, 0, 980, 1700, '#1f3a4d', 0); s.pic('floor', 0, 200, 0.1).scaleY = 1.6;
  s.button(-308, 584, 84, 84, '', 5, 'back', () => ctx.goto('map', { small: small }), { icon: 'back', back: true }); s.print(20, 584, PLACE[place][0][L], 42, CREAM, 5, 520);
  s.plate('card', 0, 494, 706, 82, 5); s.pic('odette', -302, 500, 6, 0.82); s.text(30, 494, PLACE[place][1][L], 27, INK, 6, { width: 560, max: 2 }); calendar(s, place, 388, 5); s.pic('case', 0, 176, 4);
  const carry = dragging(s, (i) => toggle(i), (_x, y, from) => (from ? y < 20 : y > 20));
  const toggle = (i: number): void => { const at = list.indexOf(i); if (at >= 0) list.splice(at, 1); else list.push(i); hear(ctx, at >= 0 ? 'off' : 'cloth', { volume: 0.55 }); const q = PIECES[i]; info = `${PIECE[i][0][L]}   ${t('warm')} ${q.warm}   ${q.kind === 1 || q.kind === 5 ? (i === 24 ? t('smart') + ' +0.5' : '') : t('smart') + ' ' + q.fine}${q.dry && q.kind === 3 ? '   ' + t('rainy') : ''}`; k.packed[id] = list.slice(); k.now = { place: place, small: small, list: list.slice(), trip: null, told: [], read: -1 }; keep(ctx, k); show(); };
  const show = (): void => {
    const at = s.where(); part.kill(); part = new Sheet(); const below = s.sheet; s.sheet = part; const coat = coatOf(list), full = used(list, coat), inside = sorted(list), cols = Math.max(6, Math.ceil(inside.length / 2)), cw = 678 / cols;
    inside.forEach((i, q) => { const x = ((q % cols) - (cols - 1) / 2) * cw, y = 240 - Math.floor(q / cols) * 130, f = tile(s, i, x, y, cw, 128, 6, i === coat ? 'on' : 'tile', { cells: true }); if (i === coat) { s.plate('chip', x, y + 52, Math.min(cw - 4, 104), 32, 7); s.print(x, y + 52, t('onYou'), 25, TEAL, 8, cw - 14); } s.press([f], cw - 6, 122, 'in-' + i, () => carry(i, true, () => toggle(i)), { quiet: true }); });
    for (let q = 0; q < Math.max(size, Math.ceil(full)); q++) { s.box(-330 + q * 25, 12, 21, 25, '#14293a', 6, 4); const f = Math.max(0, Math.min(1, full - q)); if (f) s.box(-330 + q * 25 - (1 - f) * 9, 12, 21 * f - 3, 21, q >= size ? '#ff6a4a' : MUSTARD, 6.1, 3); }
    s.text(344 - 170, 12, `${t('room', full, size)}   ${t('looks', looks(list))}`, 26, full > size ? '#ff9a80' : CREAM, 6, { width: 340, max: 1 });
    s.plate('dark', 0, -36, 706, 54, 5); s.text(0, -36, full > size ? t('over') : info || t('packHint'), 26, CREAM, 6, { width: 680, max: 1 });
    const own = sorted(k.own), rows = own.length > 21 ? 4 : 3, m = own.length <= 18 ? 6 : 7, w = 706 / m, h = Math.min(150, 440 / rows);
    own.forEach((i, q) => { const x = ((q % m) - (m - 1) / 2) * w, y = -72 - h * (Math.floor(q / m) + 0.5), inn = list.includes(i), f = tile(s, i, x, y, w, h, 6, inn ? 'off' : 'tile', { cells: true, faint: inn }); s.press([f], w - 6, h - 6, 'own-' + i, () => carry(i, inn, () => toggle(i)), { quiet: true, first: !q }); });
    const ready = complete(list) && full <= size; s.button(0, -568, 480, 100, t('close'), 6, 'close', () => {
      if (full > size) { hear(ctx, 'nope', { volume: 0.5 }); info = ''; show(); return; } const miss = [0, 2, 4].filter((q) => !list.some((i) => PIECES[i].kind === q)); if (miss.length) { hear(ctx, 'nope', { volume: 0.5 }); info = t('needs', miss.map((q) => KIND[q][L]).join(L ? '、' : ', ')); show(); return; }
      hear(ctx, 'lid', { volume: 0.8 }); const r = roll(PLACES[place], dice(Math.floor(ctx.random.next() * 1e9))); k.now = { place: place, small: small, list: list.slice(), trip: begin(place, small, list, coat, r.days, r.asked), told: [], read: -1 }; keep(ctx, k); ctx.platform.event('level_start', { level: place + 1, small: small }); void ctx.goto('day');
    }, { look: ready ? 'primary' : 'dull', size: 40, icon: undefined }); s.sheet = below; if (at) s.focus(at);
  };
  show();
}

/** A press on a tile works at once; if the finger stays down, the piece follows it, and laid down in the wrong place it goes back. */
type Carry = (i: number, from: boolean, go: () => void) => void;
function dragging(s: Stage, back: (i: number) => void, lands: (x: number, y: number, from: boolean) => boolean): Carry {
  let hold: { i: number; from: boolean } | null = null, ghost: Actor | null = null, x0 = 0, y0 = 0; const ctx = s.ctx, drop = (): void => { ghost?.kill(); ghost = null; hold = null; };
  ctx.world.spawn({ x: 0, y: 0, update: () => {
    const p = ctx.input.pointer; if (p.pressed) { x0 = p.x; y0 = p.y; } if (!hold) return; if (s.depth) { drop(); return; }
    if (p.down) { if (!ghost && Math.hypot(p.x - x0, p.y - y0) > 22) { ghost = s.pic('g' + hold.i, p.x, p.y, 60, 0.9); ghost.alpha = 0.92; } if (ghost) { ghost.x = p.x; ghost.y = p.y + 30; } return; }
    const { i, from } = hold, wrong = !!ghost && !lands(p.x, p.y, from); drop(); if (wrong) back(i);
  } });
  return (i, from, go) => { go(); if (ctx.input.pointer.down) hold = { i: i, from: from }; };
}

// ───────── A day ─────────

class Morning {
  readonly s: Stage; readonly k: Kept; readonly now: Now; readonly trip: Trip; private wear: Wear = NAKED.slice(); private man: Figure; private part = new Sheet(); private said = new Sheet(); private tiles: { i: number; x: number; y: number }[] = []; private carry: Carry; private point: Actor | null = null; private L: number;
  constructor(readonly ctx: Ctx) {
    const s = this.s = new Stage(ctx), k = this.k = kept(ctx); this.L = s.lang; s.menu = false;
    if (!k.now?.trip) { const r = roll(PLACES[0], dice(Math.floor(ctx.random.next() * 1e9))); k.now = { place: 0, small: false, list: FIRST.slice(), trip: begin(0, false, FIRST, 14, r.days, r.asked), told: [], read: -1 }; ctx.platform.event('level_start', { level: 1, small: false }); keep(ctx, k); }
    this.now = k.now; const T = this.trip = k.now.trip!; if (T.place === ANYWHERE) letter(week(ctx, k)); const place = T.place, day = T.days[T.day];
    ctx.platform.mayLeave(false); clear(ctx, 's' + place, 'floor', 'night'); ctx.audio.music(day.rain ? 'rainy' : 'walk', { volume: 0.4, fade: 1 });
    s.pic('s' + place, 0, 390, 0); s.pic('floor', 0, -460, 0.2);
    if (day.rain) for (let i = 0; i < 26; i++) { const x = ((i * 137) % 720) - 360, a = s.box(x, 0, 2.4, 30, '#e8f4fa', 1.5); a.alpha = 0.45; a.angle = 12; const sp = 520 + (i % 5) * 60; let y = 760 - ((i * 211) % 740); ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { y -= sp * dt; if (y < 40) y += 720; if (a.alive) { a.y = y; a.x = x - (760 - y) * 0.2 + 70; } } }); }
    s.button(-308, 584, 84, 84, '', 5, 'menu', () => this.pause(), { icon: 'menu', back: true }); s.plate('dark', 44, 584, 600, 70, 4); s.print(44, 584, say(W.day, this.L, PLACE[place][0][this.L], T.day + 1), 34, CREAM, 5, 570); calendar(s, place, 478, 5, T);
    this.man = new Figure(s, -160, 236, 0.9, 3, this.wear); s.plate('dark', 0, 22, 706, 58, 5); this.carry = dragging(s, (i) => { if (!wet(this.trip, i)) this.toggle(i); }, (_x, y, from) => (from ? y < 0 || _x > 60 : y > 0));
    const body = s.box(-160, 236, 190, 350, '#ffffff', 2.9); body.alpha = 0.01; s.press([body], 190, 350, 'body', () => { const p = ctx.input.pointer, i = this.man.at(p.x, p.y); if (i >= 0) this.carry(i, true, () => this.toggle(i)); }, { quiet: true });
    ctx.world.spawn({ x: 0, y: 0, update: () => { if (s.depth || s.calm > 0) return; const { input } = ctx; if (input.pressed('go')) this.go(); else if (input.pressed('undo')) this.strip(); } });
    this.show(); this.hello();
  }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  private speak(text: string): void { this.said.kill(); this.said = new Sheet(); const b = this.s.sheet; this.s.sheet = this.said; this.s.text(0, 22, text, 27, CREAM, 6, { width: 684, max: 1 }); this.s.sheet = b; }
  private save(): void { this.k.now = this.now; keep(this.ctx, this.k); }
  private hello(): void {
    const T = this.trip, s = this.s, day = T.days[T.day], L = this.L;
    if (T.place === 0 && T.day === 0 && !home(this.k, 0)) { this.speak(this.t('first')); this.aim(); } else if (T.day === 0) this.speak(this.t('tapWear')); else if (T.day === 2 || T.day === 3) this.speak(MILO[(T.place + T.day) % 3][L]); else if (T.place === 11) this.speak(GRANNY[T.day % 2][L]); else this.speak(this.t('today', day.t, (day.rain ? this.t('wetDay') : '') + PLAN[day.plan][L]));
    if (T.day < 4 || this.now.read === T.day) return;
    // From the fifth day on the morning opens an envelope: which of the two it is, and perhaps an invitation.
    const asked = T.asked === T.day; hear(this.ctx, 'paper', { volume: 0.7 });
    s.open((close) => { s.plate('veil', 0, 0, 980, 1700, 40); s.plate('card', 0, asked ? 40 : 60, 620, asked ? 700 : 460, 41); const y = asked ? 250 : 150; s.pic(day.rain ? 'rain' : 'sunny', -130, y, 42, 2); s.print(110, y, day.t + '°', 100, INK, 42, 240); s.text(0, y - 100, this.t('turned', day.t), 30, '#6b5a48', 42, { width: 540, max: 1 });
      if (asked) { hear(this.ctx, 'door', { volume: 0.6 }); s.pic('mail', 0, 50, 42, 1.3); s.text(0, -10, this.t('invited'), 28, CORAL, 42, { width: 540, max: 1 }); s.text(0, -82, ASK[T.place][L], 34, INK, 42, { width: 540, max: 2 }); } s.pic('plan' + day.plan, -110, asked ? -170 : -30, 42, 0.9); s.text(30, asked ? -170 : -30, PLAN[day.plan][L], 32, INK, 42, { width: 220, max: 1 });
      s.button(0, asked ? -256 : -112, 300, 88, this.t('fine'), 42, 'fine', () => { this.now.read = T.day; this.save(); close(); }, { look: 'primary', first: true, back: true }); });
  }
  private aim(): void { const at = this.tiles.find((q) => q.i === 1); if (!at) return; const a = this.s.pic('point', at.x + 14, at.y - 40, 30, 0.9); this.point = a; let c = 0; const y = at.y - 40, up = (): void => { void this.s.run(1.5, (q) => { if (a.alive) a.y = y + Math.sin(q * Math.PI) * 14; }).then(() => { if (a.alive && c++ < 40) up(); }); }; up(); }

  /** The clothes of the case, and what they come to today. */
  private show(): void {
    const s = this.s, T = this.trip, at = s.where(), day = T.days[T.day]; this.part.kill(); this.part = new Sheet(); const below = s.sheet; s.sheet = this.part; this.tiles = []; this.man.wear(this.wear);
    const all = [...sorted(T.case), ...(T.lent < 0 || T.lent === T.day ? [LENT] : [])], cols = all.length > 15 ? 7 : all.length > 10 ? 6 : all.length > 8 ? 5 : 4, rows = Math.ceil(all.length / cols), w = 706 / cols, h = Math.min(236, 488 / Math.max(2, rows));
    all.forEach((i, q) => { const x = ((q % cols) - (cols - 1) / 2) * w, y = -16 - h * (Math.floor(q / cols) + 0.5), on = this.wear.includes(i), damp = wet(T, i), f = tile(s, i, x, y, w, h, 6, on ? 'on' : damp ? 'shut' : 'tile', { left: i === LENT ? undefined : T.left[i], faint: damp }); if (damp) { s.pic('drop', x, y + 8, 7, 0.9); } else if (dirty(T, i)) s.pic('mud', x + w / 2 - 28, y + h / 2 - 28, 7, 0.68); if (i === LENT) s.pic('barso', x + w / 2 - 30, y + h / 2 - 32, 7, 0.52); s.press([f], w - 6, h - 6, 'wear-' + i, () => { if (damp) this.toggle(i); else this.carry(i, on, () => this.toggle(i)); }, { quiet: true, first: !q }); this.tiles.push({ i: i, x: x, y: y }); });
    // Two gauges and two plain questions, each beside its stamp.
    s.plate('card', 198, 236, 306, 356, 5); s.print(108, 376, day.t + '°', 54, INK, 6, 110); s.pic(day.rain ? 'rain' : 'sunny', 198, 376, 6, 0.8); s.pic('plan' + day.plan, 288, 388, 6, 0.72); s.print(288, 346, PLAN[day.plan][this.L], 25, INK, 6, 110);
    const dressed = this.dressed(), ok = stamps(this.wear, day, T.worn.map(look), this.wear.some((i) => i >= 0 && dirty(T, i))), n = need(day.t), [a, b] = RANGE[day.plan], bar = (y: number, lo: number, hi: number, v: number, max: number): void => { const X = (q: number): number => 122 + Math.max(0, Math.min(1, q / max)) * 204; s.box(224, y, 212, 20, '#d8cba9', 6, 10); s.box((X(lo) + X(hi)) / 2, y, Math.max(16, X(hi) - X(lo)), 20, '#8fc8b7', 6.1, 8); if (this.wear.some((i) => i >= 0)) { s.box(X(v), y, 10, 42, INK, 6.2, 4); } };
    ok.forEach((g, q) => s.pic((dressed && g ? 'st' : 'no') + q, q < 2 ? 82 : 82, [304, 230, 156, 86][q], 6, 0.72)); bar(304, n - 1.4, n + 1.4, warmth(this.wear), 13); bar(156, a - 0.35, Math.min(3.5, b + 0.6), finesse(this.wear), 3.5);
    const r = keepsDry(this.wear, day.rain); if (day.rain) { s.pic(dressed && !(r & 1) ? 'tick' : 'none1', 170, 230, 6, 0.72); s.pic(dressed && !(r & 2) ? 'tick' : 'none2', 250, 230, 6, 0.72); } else s.pic('sunny', 200, 230, 6, 0.7);
    for (let q = 0; q < Math.min(6, T.worn.length); q++) { const same = dressed && look(T.worn[q]) === look(this.wear); s.box(134 + q * 32, 86, 24, 34, same ? CORAL : '#cbbd9c', 6, 5); s.print(134 + q * 32, 86, String(q + 1), 24, same ? CREAM : INK, 7, 24); } if (!T.worn.length) s.box(200, 86, 120, 4, '#cbbd9c', 6, 2);
    s.button(0, -568, 480, 100, this.t('go'), 6, 'go', () => this.go(), { look: dressed ? 'primary' : 'dull', size: 42 }); s.sheet = below; if (at) s.focus(at);
  }
  private dressed(): boolean { return [0, 2, 4].every((k) => this.wear[k] >= 0); }
  private toggle(i: number): void {
    const T = this.trip, kind = PIECES[i].kind, name = PIECE[i][0][this.L]; if (this.point?.alive) this.point.kill();
    if (wet(T, i)) { hear(this.ctx, 'nope', { volume: 0.4 }); this.speak(this.t('wetNow', name)); return; }
    const on = this.wear[kind] === i; this.wear[kind] = on ? -1 : i; hear(this.ctx, on ? 'off' : 'cloth', { volume: 0.55 }); this.show(); void this.s.run(0.18, (q) => { this.man.size = 0.9 + Math.sin(q * Math.PI) * 0.02; this.man.place(); });
    const q = PIECES[i]; this.speak(on ? name : i === LENT ? this.t('lend') : dirty(T, i) ? this.t('dirtyNow', name) : this.dressed() && T.place === 0 && T.day === 0 ? this.t('nowGo') : `${name}   ${this.t('warm')} ${q.warm}   ${kind === 1 || i === 25 ? '' : this.t('smart') + (i === 24 ? ' +0.5' : ' ' + q.fine)}${q.dry && kind === 3 ? '   ' + this.t('rainy') : ''}`);
  }
  private strip(): void { const k = [5, 3, 1, 0, 2, 4].find((q) => this.wear[q] >= 0); if (k !== undefined) this.toggle(this.wear[k]); }

  private go(): void {
    const T = this.trip, s = this.s, miss = [0, 2, 4].filter((k) => this.wear[k] < 0); if (s.depth) return;
    if (miss.length) { hear(this.ctx, 'nope', { volume: 0.4 }); this.speak(this.t('needs', miss.map((q) => KIND[q][this.L]).join(this.L ? '、' : ', '))); return; }
    const w = this.wear.slice(), day = T.days[T.day], bad = w.some((i) => i >= 0 && dirty(T, i)); if (w[3] === LENT) T.lent = T.day; const why = [feels(w, day.t), keepsDry(w, day.rain), suits(w, day.plan, bad)], got = live(T, w), n = got.filter(Boolean).length; this.save(); hear(this.ctx, 'door', { volume: 0.7 });
    const story = EVENT[T.place].find(([i], q) => w.includes(i) && !this.now.told.includes(q)); if (story) this.now.told.push(EVENT[T.place].indexOf(story));
    const lines: string[] = []; if (story) lines.push(story[1][this.L]); if (w[4] === 23 && day.plan === 3) lines.push(ODETTE[3][this.L]); got.forEach((g, q) => { if (!g && lines.length < 2) lines.push(COLUMN[q][q < 3 ? Math.max(0, why[q] - 1) : 0][this.L]); }); if (!lines.length) lines.push(ODETTE[0][this.L]); else if (lines.length < 2 && n > 1) lines.push(ODETTE[n > 3 ? 0 : 4 - n][this.L]);
    const mood = !got[0] ? (why[0] === 2 ? 'f-hot' : 'f-cold') : !got[2] ? 'f-shy' : n === 4 ? 'f-glad' : 'f-ok', size = 640 / SW;
    s.open(() => {
      const L = 40; s.plate('veil', 0, 0, 980, 1700, L); s.plate('photo', 0, 150, 692, 830, L + 1); s.pic('s' + T.place, 0, 270, L + 2, size); const man = new Figure(s, 0, 214, 0.98, L + 3, w, mood); if (n === 4) for (const [x, y, a] of [[-330, 545, 0], [330, 545, 90], [330, -245, 180], [-330, -245, 270]]) { const c = s.pic('corner', x, y, L + 6, 1); c.angle = -a; }
      s.text(0, -60, lines[0], 30, INK, L + 4, { width: 620, max: 2 }); if (lines[1]) s.text(0, -118, lines[1], 26, '#7a6a55', L + 4, { width: 630, max: 1 });
      for (let q = 0; q < 4; q++) { s.pic('no' + q, (q - 1.5) * 128, -204, L + 4, 0.9); if (!got[q]) continue; const a = s.pic('st' + q, (q - 1.5) * 128, -204, L + 5, 1.15); a.angle = [-9, 6, -4, 10][q]; a.alpha = 0; void s.run(0.22, (z) => { a.alpha = Math.min(1, z * 2); a.scaleX = a.scaleY = 1.15 * (1.7 - 0.7 * easeOut(z)); if (z === 1) hear(this.ctx, 'stamp', { volume: 0.7, rate: 0.95 + q * 0.05 }); }, 0.7 + q * 0.38); }
      if (n === 4) s.print(0, -330, this.t('lace'), 40, MUSTARD, L + 5, 640); else s.text(0, -330, `${n} / 4`, 44, CREAM, L + 5, { width: 300 });
      const y = man.y; void s.run(0.5, (z) => { man.y = y + (1 - easeBoth(z)) * 24; man.place(); }); hear(this.ctx, 'click', { volume: 0.6 }); const last = T.day === 6;
      s.button(0, -500, 480, 108, last ? this.t('fine') : this.t('evening'), L + 5, 'evening', () => { if (last) this.finish(); else this.evening(); }, { look: 'primary', size: 42, first: true });
    });
  }
  /** Two pegs on Barso's line. */
  private evening(): void {
    const T = this.trip, s = this.s, ctx = this.ctx, tomorrow = T.days[T.day + 1].rain && T.day < 3, can = sorted(T.case.filter((i) => canWash(T, i) && !wet(T, i))), wash: number[] = [], next = (): void => { night(T, wash); this.save(); ctx.goto('day'); };
    if (!can.length || T.day > 4) { next(); return; }
    const known = T.day < 3, back = T.day + 2 + (tomorrow ? 1 : 0); s.menu = true;
    s.open(() => {
      const L = 60; s.pic('night', 0, 0, L); s.print(0, 566, this.t('wash'), 44, CREAM, L + 3, 640); s.pic('line', 0, 420, L + 1, 1.08); s.plate('card', 0, 196, 690, 96, L + 2); s.pic('barso', -294, 204, L + 3, 0.9); s.text(40, 196, BARSO[tomorrow ? 0 : known && !T.days[T.day + 1].rain ? 2 : 1][this.L], 28, INK, L + 3, { width: 540, max: 2 });
      let part = new Sheet(), note = ''; const outer = s.sheet;
      const show = (): void => {
        const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part; wash.forEach((i, q) => { const x = (q - 0.5) * 250; s.pic('g' + i, x, 330, L + 2, 0.86); s.pic('peg', x - 34, 408, L + 3, 0.7); s.pic('peg', x + 34, 408, L + 3, 0.7); });
        const cols = can.length > 15 ? 7 : can.length > 10 ? 6 : can.length > 8 ? 5 : 4, w = 700 / cols, rows = Math.ceil(can.length / cols), h = Math.min(230, 500 / rows); s.text(0, 112, note || (wash.length ? (back > 6 ? this.t('late') : this.t('back', back + 1)) : ''), 28, '#ffd978', L + 3, { width: 660, max: 1 });
        can.forEach((i, q) => { const x = ((q % cols) - (cols - 1) / 2) * w, y = 70 - h * (Math.floor(q / cols) + 0.5), on = wash.includes(i), f = tile(s, i, x, y, w, h, L + 2, on ? 'on' : 'tile', { left: T.left[i] }); if (dirty(T, i)) s.pic('mud', x + w / 2 - 28, y + h / 2 - 28, L + 4, 0.68); s.press([f], w - 6, h - 6, 'wash-' + i, () => { note = ''; if (on) wash.splice(wash.indexOf(i), 1); else if (wash.length > 1) { note = BARSO[1][this.L]; hear(ctx, 'nope', { volume: 0.4 }); } else if (!leaves(T, [...wash, i])) { note = this.t('keep'); hear(ctx, 'nope', { volume: 0.4 }); } else { wash.push(i); hear(ctx, 'water', { volume: 0.5 }); } show(); }, { quiet: true, first: !q }); });
        s.sheet = outer; outer.actors.push(...part.actors); if (at) s.focus(at);
      };
      show(); s.button(0, -548, 440, 104, this.t('sleep'), L + 3, 'sleep', next, { look: 'primary', size: 42 });
    });
  }

  // ───────── The end ─────────

  private finish(): void {
    const { s, ctx, k, trip: T } = this, sum = total(T.got), far = T.place === ANYWHERE, book = T.small ? k.tight : k.best, old = far ? 0 : book[T.place] ?? 0, gain = far ? Math.floor(sum / 2) : Math.max(0, sum - old), won = medal(sum), first = !home(k, T.place) && !far, L = 70;
    if (far) { k.far += gain; k.seed = 1 + Math.floor(ctx.random.next() * 1e8); } else book[T.place] = Math.max(old, sum); k.now = null; keep(ctx, k); ctx.platform.mayLeave(true); ctx.platform.event('level_end', { level: T.place + 1, small: T.small, stamps: sum, won: won > 0 }); ctx.platform.rank.submit([...k.best, ...k.tight].reduce((a, b) => a + (b ?? 0), 0));
    ctx.audio.music('quiet', { volume: 0.45, fade: 1 }); s.menu = true;
    s.open(() => {
      s.box(0, 0, 980, 1700, '#1f3a4d', L); s.pic('floor', 0, 420, L + 0.1); s.print(0, 578, PLACE[T.place][0][this.L], 54, CREAM, L + 2, 660);
      T.worn.forEach((w, i) => { const row = i < 4 ? 0 : 1, m = row ? 3 : 4, x = ((row ? i - 4 : i) - (m - 1) / 2) * 176, y = 420 - row * 226; s.plate('photo', x, y, 168, 212, L + 2); s.pic('p' + T.place, x, y + 32, L + 3, 156 / SW); new Figure(s, x, y + 28, 0.3, L + 4, w, T.got[i].every(Boolean) ? 'f-glad' : 'f-ok'); for (let q = 0; q < 4; q++) s.box(x + (q - 1.5) * 32, y - 70, 23, 23, T.got[i][q] ? DOTS[q] : '#d8cfbb', L + 4, 12); s.print(x - 66, y + 82, String(i + 1), 26, INK, L + 5, 30); });
      s.plate('card', 0, -30, 690, 190, L + 2); if (won) { const a = s.pic('medal' + won, -248, -30, L + 4, 1.2); a.alpha = 0; void s.run(0.3, (z) => { a.alpha = Math.min(1, z * 2); a.scaleX = a.scaleY = 1.2 * (1.6 - 0.6 * easeOut(z)); if (z === 1) hear(ctx, 'stamp', { volume: 0.9, rate: 0.8 }); }, 0.7); } else s.pic('odette', -248, -30, L + 4, 1.2);
      s.text(80, 30, this.t('total', sum), 38, INK, L + 3, { width: 460, max: 1 }); s.text(80, -26, MEDAL[won][this.L], 30, CORAL, L + 3, { width: 460, max: 1 }); s.pic('coin', 26, -84, L + 3, 0.8); s.print(106, -84, '+' + gain, 38, INK, L + 3, 100); if (gain) void s.run(0.05, () => { /* wait */ }, 1.2).then(() => hear(ctx, 'coin', { volume: 0.6 }));
      s.text(0, -162, T.place === 11 && first ? this.t('grannyBook') : T.place === 11 ? this.t('end') : won === 3 ? ODETTE[0][this.L] : this.t('end'), 28, CREAM, L + 3, { width: 660, max: 2 });
      const on = !far && T.place < 11, leave = (to: string, data?: unknown): void => { void ctx.platform.ads.break().then(() => ctx.goto(to, data)); };
      s.button(0, -270, 500, 108, on ? this.t('next') : this.t('map'), L + 3, 'next', () => (on ? leave('pack', { place: T.place + 1, small: T.small }) : leave('map', { small: T.small })), { look: 'primary', size: 42, first: true });
      s.button(-178, -394, 340, 96, this.t('shop'), L + 3, 'shop', () => ctx.goto('shop', { small: T.small }), { look: 'gold', icon: 'robe', size: 32 }); s.button(178, -394, 340, 96, this.t('map'), L + 3, 'map', () => ctx.goto('map', { small: T.small }), { size: 32, icon: 'mail', back: true });
      if (!far) s.button(0, -510, 440, 88, this.t('again'), L + 3, 'again', () => ctx.goto('pack', { place: T.place, small: T.small }), { size: 30 });
    });
  }
  private pause(): void {
    const { s, ctx } = this; if (s.depth) return;
    s.open((close) => { const L = 40; s.plate('veil', 0, 0, 980, 1700, L); s.plate('card', 0, 0, 600, 600, L + 1); s.print(0, 230, this.t('menu'), 48, INK, L + 2, 520); s.text(0, 158, this.t('safe'), 26, '#6b5a48', L + 2, { width: 520, max: 2 }); s.button(0, 60, 500, 104, this.t('on'), L + 2, 'on', close, { look: 'primary', size: 38, back: true, first: true }); s.button(0, -66, 500, 96, this.t('map'), L + 2, 'map', () => ctx.goto('map', { small: this.trip.small }), { size: 33 }); s.button(0, -186, 500, 96, this.t('fresh'), L + 2, 'fresh', () => { this.k.now = null; keep(ctx, this.k); ctx.goto('pack', { place: this.trip.place, small: this.trip.small }); }, { size: 33 }); });
  }
}
export function dayScene(ctx: Ctx): void { new Morning(ctx); }
