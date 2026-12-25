// One evening in front of a door: watching who gets in, dressing three stubborn friends, naming the rule, knocking.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, GUEST_TONES, INK, MID, picture, SPOTS, TONES } from './art';
import { easeBoth, easeOut, Sheet, Stage } from './kit';
import { apart, cards, could, dice, FEW, FRIENDS, help, lets, morning, next, NIGHTS, opening, SHOP, stays, streetOf, type Guest, type Look, type Ware } from './rules';
import { hear } from './sounds';
import { CHOICE, FRIEND, NO, PLACE, RULE, say, SMALL, STREET, W, YES } from './words';

export interface Order { kind: 'season' | 'own'; n: number; rules: number[]; friends: number[] }
/** An evening under way, so that it can be gone on with after the page was closed. */
interface Now extends Order { seed: number; seen: Guest[]; looks: Look[]; inside: boolean[]; no: number; table: number[][]; card: number; runner: boolean; glass: boolean; flip: number[] }
export interface Kept { stars: Record<number, boolean[]>; own: Ware[]; wear: boolean; book: number[]; last: string[]; mine: number[]; now: Now | null }
export const kept = (ctx: Ctx): Kept => ({ stars: {}, own: [], wear: false, book: [], last: [], mine: [], now: null, ...ctx.save.get<Partial<Kept>>('all', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
export const done = (k: Kept): boolean[] => NIGHTS.map((_n, i) => !!k.stars[i]?.[0]);
/** Buttons: three for every door that opened, one for every star, less what was bought. */
export const purse = (k: Kept): number => done(k).filter(Boolean).length * 3 + Object.values(k.stars).reduce((a, b) => a + b.filter(Boolean).length, 0) - k.own.reduce((a, id) => a + SHOP.find((g) => g.id === id)!.price, 0);
/** Friends who have been let in with the others at least once. */
export const seated = (k: Kept): number[] => FRIENDS.map((_f, i) => i).filter((f) => NIGHTS.some((n, i) => k.stars[i]?.[0] && n.friends.includes(f)));

const FRIENDLY = 100, BOY = 200;
export const headOf = (who: number): string => (who >= BOY ? 'g3' : who >= FRIENDLY ? 'h' + (who - FRIENDLY) : 'g' + who);
const toneOf = (who: number): number => (who >= BOY ? GUEST_TONES[3] : who >= FRIENDLY ? TONES[who - FRIENDLY] : GUEST_TONES[who]);

/** Somebody in six things to wear. x, y is the middle of the figure. */
export class Doll {
  private parts: { a: Actor; name: string; mid: [number, number]; h: number }[] = []; private sheet: Sheet;
  look: Look | null = null;
  constructor(readonly s: Stage, readonly who: number, public x: number, public y: number, public size: number, readonly layer: number, look: Look) { this.sheet = s.sheet; this.wear(look); }
  wear(look: Look): void {
    this.look = look.slice() as Look; const [hat, top, legs, pat, shoes, hand] = look;
    const want = ['skin' + toneOf(this.who), `l${legs}-${pat}`, 'shoe' + shoes, `t${top}-${pat}`, headOf(this.who), hat ? 'hat' + hat : '', hand ? 'hold' + hand : ''], below = this.s.sheet; this.s.sheet = this.sheet;
    want.forEach((n, i) => {
      const old = this.parts.find((p) => p.h === i); if (old?.name === n) return;
      if (old) { old.a.kill(); this.parts.splice(this.parts.indexOf(old), 1); }
      if (n) this.parts.push({ a: this.s.pic(n, 0, 0, this.layer + i * 0.1, 1), name: n, mid: MID(n), h: i });
    });
    this.s.sheet = below; this.place();
  }
  place(): void { for (const p of this.parts) { p.a.x = this.x + p.mid[0] * this.size; p.a.y = this.y - p.mid[1] * this.size; p.a.scaleX = p.a.scaleY = this.size; } }
  all(): Actor[] { return this.parts.map((p) => p.a); }
  show(on: boolean): void { for (const p of this.parts) p.a.visible = on; }
  go(x: number, y: number, size: number, span: number): Promise<void> { const a = this.x, b = this.y, c = this.size; return this.s.run(span, (q) => { if (!this.parts[0]?.a.alive) return; const e = easeBoth(q); this.x = a + (x - a) * e; this.size = c + (size - c) * e; this.y = b + (y - b) * e + Math.abs(Math.sin(q * Math.PI * Math.max(2, Math.round(span * 4)))) * 5 * (1 - Math.abs(2 * q - 1)); this.place(); }); }
  kill(): void { for (const p of this.parts) if (p.a.alive) p.a.kill(); this.parts = []; }
}

const optionPic = (s: Stage, place: number, c: number, x: number, y: number, layer: number): void => {
  if (place === 1) s.pic('col' + c, x, y, layer, 0.86); else if (place === 2) s.pic('leg' + c, x, y, layer, 0.86); else if (place === 3) s.pic('pat' + c, x, y, layer, 0.86);
  else if (place === 4) s.pic('shoe' + c, x, y, layer, [0.8, 0.72, 0.8][c]); else if (!c) s.pic('none', x, y, layer, 0.8);
  else if (place === 0) s.pic('hat' + c, x, y - 2, layer, 0.86); else s.pic('hold' + c, x - [0, 37, 40, 42, 0][c], y + [0, 0, -4, -4, 4][c], layer, [0, 0.42, 0.68, 0.72, 0.62][c]);
};

const L = { side: 4, door: 5, man: 6, walk: 10, top: 20, over: 40 };
const SIDE = { x: 252, y: 316, w: 196, h: 404 };
const DOOR = { x: 0, y: 176 };

class Evening {
  readonly s: Stage; readonly k: Kept; readonly now: Now; readonly lang: number;
  private busy = true; private walking = false; private wish: (() => void) | null = null; private who = 0; private place = 0; private past: Look[][] = []; private taught = false;
  private bar = new Sheet(); private crowd = new Sheet(); private dolls: Doll[] = []; private porter: Actor; private said = new Sheet(); private point: Actor | null = null; private door: Actor;
  private plates: { now: Actor; tick: Actor }[] = [];
  constructor(readonly ctx: Ctx, order: Order | undefined) {
    const s = this.s = new Stage(ctx); this.lang = s.lang; this.k = kept(ctx); s.menu = false; const k = this.k;
    const same = k.now && (!order || (k.now.kind === order.kind && k.now.n === order.n && k.now.rules.join() === order.rules.join()));
    if (same) this.now = k.now!;
    else { const o = order ?? { kind: 'season' as const, n: 0, ...NIGHTS[0] }, seed = Math.floor(ctx.random.next() * 1e9), r = dice(seed); this.now = { ...o, seed: seed, seen: [], looks: o.friends.map((f) => morning(f, o.rules, r)), inside: [false, false, false], no: 0, table: [], card: -1, runner: false, glass: false, flip: [] }; }
    const { n, kind } = this.now, own = kind === 'own', st = own ? 5 : streetOf(n), back = 'street' + st;
    ctx.platform.mayLeave(false); clear(ctx, back); ctx.audio.music('evening', { volume: 0.4, fade: 1 }); s.pic(back, 0, 0, 0);
    // Head: menu, name of the door, tools.
    s.button(-308, 584, 84, 84, '', 5, 'menu', () => this.pause(), { icon: 'menu', back: true });
    const tools: [string, () => void][] = [['book', () => this.book()]]; if (k.own.includes('glass')) tools.push(['glass', () => this.glass()]); if (k.own.includes('runner')) tools.push(['runner', () => this.runner()]); if (k.own.includes('folder')) tools.push(['folder', () => this.gallery(true)]);
    tools.forEach(([id, go], i) => s.button(308 - i * 94, 584, 84, 84, '', 5, id, () => { if (!this.busy) go(); }, { icon: id }));
    const free = 720 - 100 - tools.length * 94; s.print(-260 + free / 2, 584, own ? this.t('own') : `${STREET[st][s.lang]} ${n + 1}`, 38, CREAM, 5, free - 24);
    // The two sides of the door.
    s.plate('in', -SIDE.x, SIDE.y, SIDE.w, SIDE.h, L.side); s.plate('out', SIDE.x, SIDE.y, SIDE.w, SIDE.h, L.side);
    for (const [x, icon, key] of [[-SIDE.x, 'tick', 'inside'], [SIDE.x, 'cross', 'outside']] as [number, string, string][]) { s.pic(icon, x - 50, SIDE.y + 172, 5, 0.62); s.print(x + 24, SIDE.y + 172, this.t(key), 30, CREAM, 5, 110); }
    this.door = s.pic('door' + st, 0, 312, L.door, 0.86); this.porter = s.pic(this.face('porter'), 98, 232, L.man, 0.72);
    s.plate('dark', 0, 74, 704, 62, 5);
    // Three friends side by side.
    this.now.friends.forEach((f, i) => {
      const x = (i - 1) * 236, a = s.plate('card', x, -122, 226, 316, L.top), b = s.plate('now', x, -122, 226, 316, L.top + 0.05), d = new Doll(s, FRIENDLY + f, x, -104, 0.8, L.top + 1, this.now.looks[i]);
      s.print(x, -260, FRIEND[f][0][s.lang], 27, INK, L.top + 2, 206); const tick = s.pic('tick', x + 80, 4, L.top + 3, 0.85); tick.visible = false; this.dolls.push(d); this.plates.push({ now: b, tick: tick });
      s.press([a, b], 226, 316, 'friend-' + i, () => { const p = ctx.input.pointer; let best = 60; if (ctx.input.device !== 'pad') SPOTS.forEach(([u, v], q) => { const e = Math.hypot(p.x - (x + u * 0.8), p.y - (-104 - v * 0.8)); if (e < best && Math.abs(p.x - x) < 113) { best = e; this.place = q; } }); this.who = i; this.unpoint(); this.refresh(); this.stubborn(); }, { quiet: true });
    });
    s.button(-178, -566, 336, 104, this.t('more'), L.top, 'more', () => this.more(), { icon: 'watch', size: 33 });
    s.button(178, -566, 336, 104, this.t('knock'), L.top, 'knock', () => this.knock(), { icon: 'knock', size: 38, look: 'primary', first: true });
    ctx.world.spawn({ x: 0, y: 0, update: () => { if (s.depth || s.calm > 0) return; const { input } = ctx; if (input.pressed('undo')) this.undo(); else if (input.pressed('call')) this.more(); else if (input.pressed('knock')) this.knock(); } });
    ctx.platform.event('level_start', { level: n + 1, kind: kind }); this.refresh(); this.sides(); void this.begin();
  }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.lang, ...v); }
  private face(name: string): string { return this.now.kind === 'own' && this.k.wear ? 'uniform' : name; }
  private mood(name: string): void { const f = this.face(name); picture(this.ctx, f); this.porter.setImage(f); }
  private speak(text: string): void { this.said.kill(); this.said = new Sheet(); const below = this.s.sheet; this.s.sheet = this.said; const line = this.s.text(0, 74, text, 29, CREAM, L.walk + 4, { width: 680, max: 1 }); void line; this.s.plate('dark', 0, 74, 706, 50, L.walk + 3); this.s.sheet = below; }
  private save(): void { this.k.now = this.now; keep(this.ctx, this.k); }
  private count(): number { return this.now.seen.filter((g) => g.who < FRIENDLY).length; }

  /** The first three come by themselves. */
  private async begin(): Promise<void> {
    const w = this.now, first = w.kind === 'season' && w.n === 0;
    if (!w.seen.length) {
      const three = opening(w.rules, dice(w.seed + 5), first && !this.k.stars[0]); w.table = cards(w.rules, three, dice(w.seed + 9)); this.speak(this.t('who'));
      await this.s.run(0.35, () => { /* a breath */ });
      for (const g of three) { await this.arrive(g); w.seen.push(g); this.sides(); this.save(); }
    }
    this.ready();
    if (first && !w.inside.some(Boolean)) { this.who = 0; this.place = 0; this.taught = true; this.refresh(); this.teach(); } else this.speak(w.n < 2 && w.kind === 'season' ? this.t('dress') : this.t('look'));
  }
  /** Free again; what was asked for in the meantime happens now. */
  private ready(): void { this.busy = false; const w = this.wish; this.wish = null; if (w) void this.s.run(0.02, () => { /* next beat */ }).then(w); }
  private teach(): void {
    const w = this.now, i = w.looks.findIndex((o) => !o[0]); this.unpoint();
    if (i < 0) { this.speak(this.t('tryKnock')); this.aim(200, -640 + 24); this.taught = false; return; }
    if (this.who !== i || this.place) { this.who = i; this.place = 0; this.refresh(); }
    this.speak(this.t('hatNow', FRIEND[w.friends[i]][0][this.lang])); this.aim(-46, -500);
  }
  private aim(x: number, y: number): void { const a = this.s.pic('point', x, y, 30, 0.9); this.point = a; let c = 0; const up = (): void => { void this.s.run(1.5, (q) => { if (a.alive) a.y = y + Math.sin(q * Math.PI) * 14; }).then(() => { if (a.alive && c++ < 40) up(); }); }; up(); }
  private unpoint(): void { if (this.point?.alive) this.point.kill(); this.point = null; }

  /** Up the steps, a look, a verdict, and to one side. */
  private async arrive(g: Guest, from?: Doll, line?: string): Promise<Doll> {
    const s = this.s, d = from ?? new Doll(s, g.who, -20, 40, 0.62, L.walk, g.look); if (!from) { void s.fade(d.all(), 0.2); }
    hear(this.ctx, 'step', { volume: 0.35 }); await d.go(DOOR.x - 34, DOOR.y + 26, 0.62, from ? 0.6 : 0.5);
    await s.run(from ? 0.75 : 0.35, () => { /* he looks */ });
    this.mood(g.ok ? 'nod' : 'shake'); hear(this.ctx, g.ok ? 'nod' : 'shake', { volume: 0.7 });
    const list = g.ok ? YES : NO, i = (this.now.seen.length + this.now.n) % list.length; this.speak(line ?? (this.now.seen.length % 7 === 5 ? SMALL[(this.now.n + this.now.seen.length) % SMALL.length] : list[i])[this.lang]);
    const mark = s.pic(g.ok ? 'tick' : 'cross', -34, 372, L.walk + 2, 0.9); await s.run(0.22, (q) => { mark.scaleX = mark.scaleY = 0.6 + 0.35 * easeOut(q); }); await s.run(0.4, () => { /* seen */ });
    mark.kill(); this.mood('porter'); if (from && !g.ok) return d;
    await d.go((g.ok ? -1 : 1) * SIDE.x, SIDE.y - 30, 0.4, 0.42); d.kill(); return d;
  }
  /** Those who are in stand on the left, those who are not on the right; the more there are, the smaller. */
  private sides(): void {
    this.crowd.kill(); this.crowd = new Sheet(); const s = this.s, below = s.sheet; s.sheet = this.crowd;
    for (const ok of [true, false]) {
      const list = this.now.seen.map((g, i) => ({ g: g, i: i })).filter((v) => v.g.ok === ok), m = list.length <= 1 ? 1 : list.length <= 6 ? 2 : list.length <= 12 ? 3 : 4, rows = Math.max(1, Math.ceil(list.length / m)), cw = (SIDE.w - 12) / m, ch = Math.min(230, 346 / rows), size = Math.min(cw / 158, ch / 326, 0.62);
      list.forEach(({ g, i }, q) => { const x = (ok ? -1 : 1) * SIDE.x + ((q % m) - (Math.min(m, list.length) - 1) / 2) * cw, y = SIDE.y + 142 - ch * (Math.floor(q / m) + 0.5); const hit = s.box(x, y, cw - 2, ch - 2, '#ffffff', L.side + 0.5); hit.alpha = 0.02; new Doll(s, g.who, x, y, size, L.side + 1, g.look); s.press([hit], cw - 2, ch - 2, 'seen-' + i, () => { if (!this.busy) this.gallery(this.k.own.includes('folder'), i); }, { quiet: true }); });
    }
    s.sheet = below;
  }

  /** Six places and what can be put there, for the friend chosen. */
  private refresh(): void {
    const s = this.s, at = s.where(), w = this.now, f = w.friends[this.who]; this.bar.kill(); this.bar = new Sheet(); const below = s.sheet; s.sheet = this.bar;
    this.plates.forEach((p, i) => { p.now.visible = i === this.who; p.tick.visible = w.inside[i]; });
    this.chooser(-326, L.top, this.place, w.looks[this.who], w.inside[this.who] ? [0, 1, 2, 3, 4, 5] : FRIENDS[f].map((q) => q[0]), (p) => { this.place = p; this.unpoint(); this.refresh(); this.stubborn(); }, (c) => this.put(c));
    s.sheet = below; if (at) s.focus(at);
  }
  /** The row of places and the row of things; used for friends, for the errand boy and for the spyglass. */
  private chooser(y: number, layer: number, place: number, look: Look | null, fixed: number[], turn: (p: number) => void, put: (c: number) => void): void {
    const s = this.s, ink = INK;
    for (let p = 0; p < 6; p++) { const x = (p - 2.5) * 117, a = s.plate(p === place ? 'now' : 'cell', x, y, 113, 80, layer); s.pic('place' + p, x - 20, y, layer + 1, 0.86); if (fixed.includes(p)) s.pic('pin', x + 32, y, layer + 1, 0.62); else if (look) optionPic2(s, p, look[p], x + 32, y, layer + 1); s.press([a], 113, 80, 'place-' + p, () => turn(p), { quiet: true }); }
    const list = CHOICE[place], shut = fixed.includes(place), shown = shut && look ? [look[place]] : list.map((_c, i) => i), cw = shut ? 330 : 702 / shown.length;
    shown.forEach((c, i) => { const x = shut ? 0 : (i - (shown.length - 1) / 2) * cw, on = look?.[place] === c, a = s.plate(on ? 'done' : 'card', x, y - 104, cw - 6, 118, layer); optionPic(s, place, c, x, y - 88, layer + 1); s.print(x, y - 143, list[c][this.lang], 26, ink, layer + 1, cw - 12); if (shut) s.pic('pin', x + 130, y - 88, layer + 1, 0.8); s.press([a], cw - 6, 118, 'put-' + c, () => put(c), { quiet: true }); });
  }
  private stubborn(): boolean {
    const w = this.now, f = w.friends[this.who], name = FRIEND[f][0][this.lang];
    if (this.walking) return true; if (w.inside[this.who]) { this.speak(this.t('isIn', name)); return true; } if (stays(f, this.place)) { this.speak(this.t('pin', name)); return true; } return false;
  }
  private put(c: number): void {
    if (this.stubborn()) { hear(this.ctx, 'nope', { volume: 0.4 }); return; }
    const w = this.now, o = w.looks[this.who]; if (o[this.place] === c) return;
    this.past.push(w.looks.map((q) => q.slice() as Look)); o[this.place] = c; hear(this.ctx, 'cloth', { volume: 0.6 }); const d = this.dolls[this.who]; d.wear(o); void this.s.run(0.2, (q) => { d.size = 0.8 + Math.sin(q * Math.PI) * 0.025; d.place(); }); this.save(); this.refresh(); if (this.taught) this.teach();
  }
  private undo(): void { if (this.walking) return; const old = this.past.pop(); if (!old) return; const w = this.now; w.looks = w.looks.map((o, i) => (w.inside[i] ? o : old[i])); this.dolls.forEach((d, i) => { if (!w.inside[i]) d.wear(w.looks[i]); }); hear(this.ctx, 'cloth', { volume: 0.4 }); this.save(); this.refresh(); }

  private async more(want?: [number, number]): Promise<void> {
    if (this.busy) { if (!want) this.wish = () => { void this.more(); }; return; } const w = this.now; if (this.count() >= 20) { this.speak(this.t('full')); hear(this.ctx, 'nope', { volume: 0.4 }); return; }
    this.busy = true; this.unpoint(); const seen = w.seen, roll = dice(w.seed + 31 * (seen.length + 1)), o = next(w.rules, seen, roll, want), before = seen.filter((g) => g.who < 8).pop()?.who ?? 0, g: Guest = { look: o, ok: lets(w.rules, o), who: (before + 1 + Math.floor(roll() * 6)) % 8 };
    await this.arrive(g); seen.push(g); this.sides(); this.save(); this.ready(); if (this.taught) this.teach();
  }

  // ───────── Naming the rule and knocking ─────────

  private knock(): void {
    if (this.busy) { this.wish = () => this.knock(); return; } if (this.s.depth) return; this.unpoint(); this.taught = false; const w = this.now, s = this.s;
    if (w.card >= 0) { void this.walkUp(); return; }
    s.open((close) => {
      this.veil(); s.plate('card', 0, 20, 690, 820, L.over + 1); s.text(0, 372, this.t('guess'), 40, INK, L.over + 2, { width: 620, max: 2 }); s.text(0, 296, this.t('guessText'), 27, '#6b4a3a', L.over + 2, { width: 620, max: 2 });
      w.table.forEach((r, i) => { const y = 160 - i * 164, a = s.plate('cell', 0, y, 640, 148, L.over + 2), many = r.length > 1; r.forEach((q, j) => s.text(many ? 30 : 0, y + (many ? 34 - j * 68 : 0), RULE[q][this.lang], many ? 28 : 34, INK, L.over + 3, { width: many ? 560 : 590, max: many ? 1 : 2 })); if (many) s.print(-296, y, '+', 34, INK, L.over + 3, 30); s.press([a], 640, 148, 'card-' + i, () => { w.card = i; this.save(); hear(this.ctx, 'paper', { volume: 0.7 }); close(); this.speak(this.t('noted')); void this.walkUp(); }, { first: !i }); });
      s.button(0, -326, 300, 84, this.t('go'), L.over + 2, 'close', close, { back: true, icon: 'back', size: 30 });
    });
  }
  private async walkUp(): Promise<void> {
    const w = this.now, s = this.s; this.busy = this.walking = true; hear(this.ctx, 'knock', { volume: 0.8 }); await s.run(0.5, () => { /* knock */ });
    let bad = -1;
    for (let i = 0; i < 3; i++) if (!w.inside[i]) {
      const home = this.dolls[i], f = w.friends[i], o = w.looks[i], g: Guest = { look: o.slice() as Look, ok: lets(w.rules, o), who: FRIENDLY + f }; home.show(false);
      const d = new Doll(s, g.who, home.x, home.y, 0.8, L.top + 4, o); await this.arrive(g, d, FRIEND[f][g.ok ? 2 : 1][this.lang]);
      if (g.ok) { home.show(true); w.inside[i] = true; w.seen.push(g); } else { await d.go(home.x, home.y, 0.8, 0.45); d.kill(); home.show(true); w.no++; bad = i; if (!w.seen.some((q) => !apart(q.look, o).length)) w.seen.push(g); }
      this.sides(); this.refresh(); this.save();
    }
    if (bad < 0) { await this.finish(); return; }
    this.walking = false; this.wish = null; this.busy = false; this.who = bad; this.refresh();
    if (w.no >= 3) { const f = w.friends[bad], places = help(f, w.looks[bad], w.rules), lower = (p: number): string => { const x = PLACE[p][this.lang]; return this.lang ? x : x === 'In hand' ? 'hand' : x.toLowerCase(); }; this.speak(this.t('hint', FRIEND[f][0][this.lang], places.map(lower).join(this.t('and')))); this.place = places[0]; this.refresh(); }
  }
  private async finish(): Promise<void> {
    const { ctx, s, k } = this, w = this.now, own = w.kind === 'own', seen = this.count(), right = w.table[w.card]?.join() === w.rules.join(), got = [true, w.no === 0 && right, seen <= FEW], old = k.stars[w.n] ?? [], fresh = w.rules.filter((r) => !k.book.includes(r)), sat = seated(k).length;
    k.now = null; if (!own) { k.stars[w.n] = got.map((g, i) => g || !!old[i]); k.book.push(...fresh); } else { k.last = [w.rules.join(), ...k.last].slice(0, 10); }
    keep(ctx, k); const gain = own ? 0 : (old[0] ? 0 : 3) + got.filter((g, i) => g && !old[i]).length; ctx.platform.event('level_end', { level: w.n + 1, kind: w.kind, won: true, stars: got.filter(Boolean).length, guests: seen, refused: w.no });
    if (!own) ctx.platform.rank.submit(Object.values(k.stars).reduce((a, b) => a + b.filter(Boolean).length, 0));
    hear(ctx, 'door', { volume: 0.9 }); ctx.audio.music('inside', { volume: 0.5, fade: 0.6 }); picture(ctx, 'wide' + (own ? 5 : streetOf(w.n))); this.door.setImage('wide' + (own ? 5 : streetOf(w.n))); await s.run(0.9, (q) => { this.door.scaleX = this.door.scaleY = 0.86 * (1 + 0.04 * easeOut(q)); });
    ctx.platform.mayLeave(true);
    const T = L.over, last = !own && w.n === 49, dishes = Math.max(1, 8 - Math.max(0, seen - 3));
    s.open(() => {
      s.pic('party', 0, 0, T); w.friends.forEach((f, i) => { new Doll(s, FRIENDLY + f, (i - 1) * 210, 392, 0.86, T + 1, w.looks[i]); });
      s.pic('table', 0, 268, T + 3); for (let i = 0; i < dishes; i++) s.pic('dish' + i, (i - (dishes - 1) / 2) * 82, 318, T + 4 + i * 0.01, 0.86);
      s.print(0, 572, last ? this.t('end') : this.t('so'), 46, CREAM, T + 5, 680, INK);
      const two = w.rules.length > 1; s.plate('now', 0, 116, 680, 132, T + 5); w.rules.forEach((r, i) => s.text(0, two ? 146 - i * 58 : 116, RULE[r][this.lang], two ? 31 : 40, INK, T + 6, { width: 630, max: two ? 1 : 2 }));
      const all = w.table[w.card] ?? []; s.plate('dark', 0, 12, 680, 60, T + 5); s.text(0, 12, right ? this.t('right') : this.t('wrong', all.map((r) => RULE[r][this.lang]).join(this.lang ? '' : ' ')), 27, right ? '#ffd98a' : '#d9b9b0', T + 6, { width: 650, max: 1 });
      s.plate('card', 0, -164, 680, 256, T + 5);
      ['s1', 's2', 's3'].forEach((key, i) => { const y = -88 - i * 76, star = s.pic(got[i] ? 'starOn' : 'starOff', -286, y, T + 6, 0.95); s.text(-236, y, this.t(key, FEW), 29, got[i] ? INK : '#8a7467', T + 6, { width: 440, align: 'left', max: 1 }); if (!own && got[i] && !old[i]) { s.pic('button', 282, y, T + 6, 0.72); s.print(232, y, '+' + (i ? 1 : 4), 32, INK, T + 6, 60); } if (got[i]) void s.run(0.3, (q) => { star.scaleX = star.scaleY = 0.95 * (0.4 + 0.6 * easeOut(q)); }, 0.35 + i * 0.3).then(() => { /* shown */ }); });
      got.forEach((g, i) => { if (g) void s.run(0.05, () => { /* wait */ }, 0.35 + i * 0.3).then(() => hear(ctx, 'star', { volume: 0.5, rate: 1 + i * 0.12 })); });
      if (gain) void s.run(0.05, () => { /* wait */ }, 1.3).then(() => hear(ctx, 'coin', { volume: 0.5 }));
      const opened = !own && !last && [8, 16, 24, 32, 40].findIndex((b, i) => w.n < b && !old[0] && done(k).slice(b - 8, b).filter(Boolean).length === 5 && streetOf(w.n) === i); s.text(0, -326, typeof opened === 'number' && opened >= 0 ? this.t('newStreet', STREET[opened + 1][this.lang]) : seated(k).length > sat ? this.t('hallText', seated(k).length) : this.t('dishes', dishes), 28, CREAM, T + 6, { width: 660, max: 1 });
      const on = !own && !last, leave = (to: string, data?: unknown): void => { void ctx.platform.ads.break().then(() => ctx.goto(to, data)); };
      if (on) s.button(0, -424, 480, 112, this.t('next'), T + 6, 'next', () => leave('play', { kind: 'season', n: w.n + 1, ...NIGHTS[w.n + 1] }), { look: 'primary', size: 42, first: true }); else s.button(0, -424, 480, 112, this.t(own ? 'own' : 'hall'), T + 6, 'next', () => leave(own ? 'own' : 'hall'), { look: 'primary', size: 40, first: true });
      s.button(-170, -556, 320, 92, this.t('again'), T + 6, 'again', () => ctx.goto('play', { kind: w.kind, n: w.n, rules: w.rules, friends: w.friends }), { size: 31 }); s.button(170, -556, 320, 92, this.t('street'), T + 6, 'street', () => ctx.goto('street', { page: own ? 5 : streetOf(w.n) }), { size: 31, back: true });
    });
  }

  // ───────── Sheets ─────────

  private veil(): void { this.s.plate('veil', 0, 0, 980, 1700, L.over); }
  private pause(): void {
    if (this.busy) return; const { s, ctx } = this, w = this.now;
    s.open((close) => {
      this.veil(); s.plate('card', 0, 0, 600, 560, L.over + 1); s.print(0, 210, this.t('menu'), 46, INK, L.over + 2, 520);
      s.button(0, 96, 500, 104, this.t('go'), L.over + 2, 'go', close, { look: 'primary', size: 38, back: true, first: true });
      s.button(0, -34, 500, 96, this.t('street'), L.over + 2, 'street', () => { this.save(); ctx.goto(w.kind === 'own' ? 'own' : 'street', { page: streetOf(Math.min(49, w.n)) }); }, { size: 33 });
      s.button(0, -156, 500, 96, this.t('fresh'), L.over + 2, 'fresh', () => { this.k.now = null; keep(ctx, this.k); ctx.goto('play', { kind: w.kind, n: w.n, rules: w.rules, friends: w.friends }); }, { size: 33 });
    });
  }
  /** One guest large, or with the folder two beside each other, every difference framed. */
  private gallery(two: boolean, first?: number): void {
    const { s } = this, w = this.now, T = L.over; if (!w.seen.length) return;
    s.open((close) => {
      this.veil(); s.plate('card', 0, 0, 706, 1230, T + 1); s.button(300, 558, 80, 80, '', T + 4, 'close', close, { icon: 'back', back: true });
      let pair: number[] = [first ?? w.seen.length - 1], part = new Sheet(); const outer = s.sheet;
      const m = 10, marks: Actor[] = []; w.seen.forEach((g, i) => { const x = ((i % m) - 4.5) * 68, y = -190 - Math.floor(i / m) * 128, a = s.plate(g.ok ? 'in' : 'out', x, y, 64, 122, T + 2), b = s.plate('now', x, y, 64, 122, T + 2.1); marks.push(b); new Doll(s, g.who, x, y, 0.35, T + 3, g.look); s.press([a, b], 64, 122, 'thumb-' + i, () => { if (!two) pair = [i]; else if (!pair.includes(i)) pair = pair.length > 1 ? [pair[1], i] : [pair[0], i]; hear(this.ctx, 'paper', { volume: 0.4 }); show(); }, { quiet: true, first: i === (first ?? 0) }); });
      const show = (): void => {
        part.kill(); part = new Sheet(); s.sheet = part; marks.forEach((b, i) => { b.visible = pair.includes(i); });
        const g = pair.map((i) => w.seen[i]), diff = g.length > 1 ? apart(g[0].look, g[1].look) : [];
        g.forEach((v, i) => { const x = two ? (i ? 170 : -190) : 0; s.plate(v.ok ? 'in' : 'out', x, 338, 270, 440, T + 2); new Doll(s, v.who, x, 330, 1.18, T + 3, v.look); s.pic(v.ok ? 'tick' : 'cross', x - 96, 516, T + 5, 0.95); });
        for (let p = 0; p < 6; p++) { const x = (p - 2.5) * 114; s.plate(diff.includes(p) ? 'now' : 'cell', x, 28, 110, 150, T + 2); s.pic('place' + p, x, 74, T + 3, 0.7); g.forEach((v, i) => s.print(x, 30 - i * 42, CHOICE[p][v.look[p]][this.lang], 26, INK, T + 3, 100)); }
        s.text(0, -88, two ? (g.length < 2 ? this.t('compare') : diff.length === 1 ? this.t('one') : this.t('differ', diff.length)) : this.t('look'), 28, '#6b2a34', T + 3, { width: 660, max: 1 }); s.sheet = outer; outer.actors.push(...part.actors);
      };
      show();
    });
  }
  /** The errand boy: any clothes, once an evening. */
  private runner(): void {
    if (this.now.runner) { this.speak(this.t('runnerDone')); hear(this.ctx, 'nope', { volume: 0.4 }); return; }
    const s = this.s, T = L.over, o: Look = (this.now.seen[0]?.look.slice() as Look) ?? [0, 0, 0, 0, 0, 0];
    s.open((close) => {
      this.veil(); s.plate('card', 0, 0, 712, 1160, T + 1); s.text(0, 520, this.t('runnerAsk'), 34, INK, T + 2, { width: 540, max: 2 }); const d = new Doll(s, BOY, 0, 190, 1.55, T + 3, o); let place = 0, part = new Sheet(); const outer = s.sheet;
      const show = (): void => { const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part; this.chooser(-160, T + 2, place, o, [], (p) => { place = p; show(); }, (c) => { o[place] = c; d.wear(o); hear(this.ctx, 'cloth', { volume: 0.5 }); show(); }); s.sheet = outer; outer.actors.push(...part.actors); if (at) s.focus(at); };
      show(); s.button(-190, -474, 280, 100, this.t('go'), T + 2, 'close', close, { size: 30, back: true });
      s.button(150, -474, 360, 100, this.t('send'), T + 2, 'send', () => { close(); void this.send(o); }, { look: 'primary', size: 36, icon: 'runner', first: true });
    });
  }
  private async send(o: Look): Promise<void> { const w = this.now; this.busy = true; w.runner = true; const g: Guest = { look: o, ok: lets(w.rules, o), who: BOY }; await this.arrive(g); if (!w.seen.some((q) => !apart(q.look, o).length)) w.seen.push(g); this.sides(); this.save(); this.ready(); }
  /** The spyglass: one thing about the next guest, once an evening. */
  private glass(): void {
    if (this.now.glass) { this.speak(this.t('glassDone')); hear(this.ctx, 'nope', { volume: 0.4 }); return; }
    const s = this.s, T = L.over;
    s.open((close) => {
      this.veil(); s.plate('card', 0, 0, 712, 620, T + 1); s.pic('glass', -290, 246, T + 2, 1.1); s.text(20, 246, this.t('glassAsk'), 34, INK, T + 2, { width: 540, max: 2 }); let place = 0, part = new Sheet(); const outer = s.sheet;
      const show = (): void => { const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part; this.chooser(120, T + 2, place, null, [], (p) => { place = p; show(); }, (c) => { this.now.glass = true; close(); void this.more([place, c]); }); s.sheet = outer; outer.actors.push(...part.actors); if (at) s.focus(at); };
      show(); s.button(0, -220, 320, 94, this.t('go'), T + 2, 'close', close, { size: 31, back: true });
    });
  }
  private book(): void { const w = this.now; bookSheet(this.s, this.k, w.flip, (r) => { const i = w.flip.indexOf(r); if (i >= 0) w.flip.splice(i, 1); else w.flip.push(r); this.save(); }); }
}
const optionPic2 = (s: Stage, place: number, c: number, x: number, y: number, layer: number): void => { const k = 0.52; if (place === 1 || place === 2) s.pic((place === 1 ? 'col' : 'leg') + c, x, y, layer, k); else if (place === 3) s.pic('pat' + c, x, y, layer, k); else if (place === 4) s.pic('shoe' + c, x, y, layer, 0.4); else if (!c) s.pic('none', x, y, layer, 0.5); else if (place === 0) s.pic('hat' + c, x, y, layer, 0.44); else s.pic('hold' + c, x - [0, 18, 21, 22, 0][c], y, layer, [0, 0.3, 0.38, 0.38, 0.28][c]); };

/** Every rule solved so far, ten to a page; those that cannot be true tonight may be turned over. */
export function bookSheet(s: Stage, k: Kept, flip: number[], turn?: (r: number) => void): void {
  const T = L.over, t = (key: string): string => W[key][s.lang];
  s.open((close) => {
    s.plate('veil', 0, 0, 980, 1700, T); s.plate('card', 0, 0, 712, 1240, T + 1); s.print(0, 566, t('book'), 44, INK, T + 2, 420); s.button(300, 566, 80, 80, '', T + 4, 'close', close, { icon: 'back', back: true }); if (turn) s.text(0, -580, t('bookText'), 26, '#6b4a3a', T + 2, { width: 660, max: 1 });
    let page = 0, part = new Sheet(); const outer = s.sheet;
    const show = (): void => {
      const at = s.where(); part.kill(); part = new Sheet(); s.sheet = part;
      for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 168, a = s.plate(i === page ? 'now' : 'cell', x, 490, 160, 60, T + 2); s.print(x, 490, `${i * 10 + 1}–${i * 10 + 10}`, 27, INK, T + 3, 140); s.press([a], 160, 60, 'page-' + i, () => { page = i; show(); }, { quiet: true, first: i === page }); }
      for (let i = 0; i < 10; i++) { const r = page * 10 + i + 1, y = 408 - i * 102, has = k.book.includes(r), over = flip.includes(r), a = s.plate(over ? 'out' : has ? 'cell' : 'chip', 0, y, 680, 94, T + 2); s.print(-300, y, String(r), 28, over ? CREAM : '#a87a2c', T + 3, 50); s.text(-256, y, has ? RULE[r][s.lang] : t('bookEmpty'), 29, over ? '#a58a8a' : has ? INK : '#a59384', T + 3, { width: 560, align: 'left', max: 2 }); if (has && turn) s.press([a], 680, 94, 'rule-' + r, () => { turn(r); hear(s.ctx, 'paper', { volume: 0.5 }); show(); }, { quiet: true }); }
      s.sheet = outer; outer.actors.push(...part.actors); if (at) s.focus(at);
    };
    show();
  });
}
void could;
export function playScene(ctx: Ctx, data?: unknown): void { new Evening(ctx, data as Order | undefined); }
