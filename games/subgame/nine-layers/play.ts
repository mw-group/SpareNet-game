// One play: rehearsal (dressing from the last role to the first) and the performance (peeling in front of the house).
import type { Actor, Ctx } from '../../../engine/api/core';
import { BODY, clear, CREAM, FULLH, FULLW, INK, ORDER, PART, picture, RED, SIZES } from './art';
import { clamp, easeBoth, easeOut, Stage } from './kit';
import { evening, holds, hope, is, loose, PIECES, PLAYS, SHOP, shown, stars, tour, type Play, type Tool } from './rules';
import { hear } from './sounds';
import { APPLAUSE, OLGA, PIECE, PIP, PLAY, ROLE, say, SEASON, W } from './words';

export interface Order { kind: 'season' | 'tour' | 'own'; n: number; play?: Play }
export interface Kept { stars: Record<number, boolean[]>; own: Tool[]; gown: number; stage: number; streak: number; best: number; mine: number[]; now: (Order & { worn: number[] }) | null }
export const kept = (ctx: Ctx): Kept => ({ stars: {}, own: [], gown: -1, stage: 0, streak: 0, best: 0, mine: [], now: null, ...ctx.save.get<Partial<Kept>>('all', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
export const done = (k: Kept): boolean[] => PLAYS.map((_p, i) => !!k.stars[i]?.[0]);
export const earned = (k: Kept): number => Object.values(k.stars).reduce((a, b) => a + b.filter(Boolean).length, 0);
export const purse = (k: Kept): number => earned(k) - k.own.reduce((a, id) => a + SHOP.find((x) => x.id === id)!.price, 0);

/** The actor in whatever he wears. x, y is the drawing's own zero, in the lower trunk. */
export class Figure {
  private base: Actor; private zone: Actor[] = []; private mood: Actor; private gown: Actor | null = null;
  x = 0; y = 0; lift = 0; tilt = 0; wide = 1; gone = false;
  constructor(readonly s: Stage, readonly size: number, layer: number, gown = -1) {
    this.base = s.pic('pip', 0, 0, layer, size);
    for (let z = 0; z < 6; z++) { const a = s.pic(['p0-0', 'p1-1', 'p2-2', 'p3-3', 'p8-4', 'p4-5'][z], 0, 0, layer + 0.1 + ORDER.indexOf(z) * 0.1, size); a.visible = false; this.zone.push(a); }
    this.mood = s.pic('f-calm', 0, 0, layer + 0.65, size);
    if (gown >= 0) this.gown = s.pic('gown' + gown, 0, 0, layer + 0.3, size);
  }
  dress(worn: number[]): void {
    const v = shown(worn);
    v.forEach((p, z) => { const a = this.zone[z]; a.visible = p >= 0; if (p >= 0) { picture(this.s.ctx, `p${p}-${z}`); a.setImage(`p${p}-${z}`); } });
    this.zone[0].layer = this.base.layer + (v[0] === 23 ? 0.6 : 0.7);
    this.wide = 1 + Math.min(20, worn.length) * 0.008; this.place();
  }
  face(name: string): void { picture(this.s.ctx, name); this.mood.setImage(name); }
  mid(z: number): { x: number; y: number } { const [a, b, c, d] = PART[z]; return { x: this.x + ((z === 3 ? -230 : a + c) / 2) * this.size, y: this.y - ((b + d) / 2) * this.size + this.lift }; }
  place(): void {
    if (this.gone) return;
    const c = Math.cos(this.tilt), n = Math.sin(this.tilt), put = (a: Actor, my: number, wide: number): void => { const h = (242 - my) * this.size; a.x = this.x + n * h; a.y = this.y - 242 * this.size + c * h + this.lift; a.angle = -(this.tilt * 180) / Math.PI; a.scaleX = wide; };
    put(this.base, (BODY.top + BODY.bottom) / 2, 1); if (this.gown) put(this.gown, (BODY.top + BODY.bottom) / 2, 1); put(this.mood, -180, 1);
    this.zone.forEach((a, z) => put(a, (PART[z][1] + PART[z][3]) / 2, z === 0 || z === 5 ? 1 : this.wide));
  }
  /** Which piece a finger touches, by the part of the body. */
  at(x: number, y: number, worn: number[]): number {
    const v = shown(worn), u = (x - this.x) / this.size, w = -(y - this.y) / this.size;
    for (const z of [0, 1, 4, 5, 2, 3]) { const [a, b, c, d] = PART[z], in2 = z === 4 ? w < 184 : z === 2 ? Math.abs(u) < 66 : z === 3 ? Math.abs(u) >= 60 : true; if (v[z] >= 0 && in2 && u > a && u < c && w > b && w < d) return v[z]; }
    return -1;
  }
  touches(x: number, y: number): boolean { const u = Math.abs(x - this.x) / this.size, w = -(y - this.y) / this.size; return u < 200 && w > BODY.top - 20 && w < BODY.bottom + 40; }
  all(): Actor[] { return [this.base, this.mood, ...this.zone, ...(this.gown ? [this.gown] : [])]; }
  bow(): Promise<void> { return this.s.run(1.1, (k) => { this.tilt = Math.sin(k * Math.PI) * 0.22; this.place(); }); }
  kill(): void { this.gone = true; for (const a of this.all()) if (a.alive) a.kill(); }
}

/** The stage: curtain behind, boards from the given height down, a cone of light. */
export function scenery(s: Stage, floor: number): void { s.pic('hall', 0, 0, 0); s.pic('boards', 0, floor - 446, 0.2); s.pic('light', 0, floor + 290, 0.4); }

const L = { card: 5, man: 10, rack: 14, top: 20, hold: 24, half: 30, over: 40 };

class Evening {
  readonly s: Stage; readonly k: Kept; readonly play: Play;
  private worn: number[] = []; private past: number[][] = [];
  private man: Figure; private rack: number[]; private cells: { x: number; y: number; art: Actor; back: Actor; note: Actor[]; piece: number }[] = [];
  private cards: { face: Actor; now: Actor; tick: Actor; x: number; y: number }[] = []; private hands: [Actor, Actor][] = [];
  private mode: 'dress' | 'show' | 'busy' = 'busy'; private at = 0; private left = 0; private spare = 0; private fails = 0; private first = true;
  private line: Actor[] = []; private lineY = 0; private finger: Actor; private spots: Actor[] = [];
  private mirrors = 2; private asked = false; private noting = -1; private note = new Map<number, number>();
  private tools: Actor[] = []; private rackActors: Actor[] = []; private showActors: Actor[] = []; private drum: Actor | null = null; private beat = 0; private onBeat = 0;
  private grab: { piece: number; from: 'rack' | 'man'; x: number; y: number; art: Actor | null } | null = null;
  private cw: number; private ch: number; private floor: number; private start: number[] = []; private clock = 0; private wearing = 0;

  constructor(readonly ctx: Ctx, readonly order: Order) {
    const s = this.s = new Stage(ctx), k = this.k = kept(ctx); s.menu = false;
    this.play = order.play ?? PLAYS[order.n];
    this.rack = [...this.play.way.flat(), ...this.play.more].sort((a, b) => a - b);
    clear(ctx, 'hall', 'boards'); ctx.audio.music('quiet', { volume: 0.4, fade: 1 });
    const n = this.play.roles.length, cardRows = n > 5 ? 2 : 1, count = this.rack.length, rows = count <= 7 ? 1 : count <= 16 ? 2 : 3, cols = Math.ceil(count / rows);
    this.cw = Math.min(138, 704 / cols); this.ch = rows === 3 ? 88 : 124;
    const rackTop = -546 + rows * this.ch; this.lineY = rackTop + 40;
    const cardLow = 540 - cardRows * 156, low = rackTop + 78; this.floor = low + 34;
    scenery(s, this.floor);
    const size = Math.min(1.16, (cardLow - 6 - low) / 566);
    this.man = new Figure(s, size, L.man); this.man.x = 0; this.man.y = low + 242 * size; this.man.dress([]);
    this.header(); this.programme(cardRows); this.hangers(rows, cols, rackTop);
    this.finger = s.pic('point', 0, 0, L.top + 3, 0.95); this.finger.visible = false;
    if (k.now && k.now.kind === order.kind && k.now.n === order.n) { this.worn = k.now.worn.filter((p) => this.rack.includes(p)); }
    this.refresh(); this.mode = 'dress'; this.hint(true);
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(dt) });
    ctx.platform.event('start', { kind: order.kind, n: order.n });
  }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.s.lang, ...v); }
  private role(i: number): string { return ROLE[this.play.roles[i]][this.s.lang]; }
  private title(): string { const L2 = this.s.lang; return this.order.kind === 'season' ? PLAY[this.order.n][0][L2] : this.order.kind === 'tour' ? this.t('tourOn', this.k.stage + 1) : this.t('own'); }

  // ───────── What stands on the screen ─────────

  private header(): void {
    const { s, k } = this, y = 592; let x = 314;
    s.button(-314, y, 78, 78, '', L.top, 'menu', () => this.pause(), { icon: 'menu', back: true });
    const tool = (icon: string, tag: string, go: () => void): void => { this.tools.push(...s.button(x, y, 78, 78, '', L.top, tag, go, { icon: icon })); x -= 88; };
    if (k.own.includes('prompt')) tool('prompt', 'prompter', () => this.ask());
    if (k.own.includes('notes')) tool('notes', 'notes', () => this.noteMode());
    if (k.own.includes('mirror')) tool('mirror', 'mirror', () => this.mirror());
    const a = -262, b = x + 40; s.print((a + b) / 2, y, this.title(), 40, CREAM, L.top, b - a);
  }
  private programme(rows: number): void {
    const { s } = this, n = this.play.roles.length, top = Math.ceil(n / rows);
    this.play.roles.forEach((r, i) => {
      const row = i < top ? 0 : 1, m = row ? n - top : top, c = row ? i - top : i, x = (c - (m - 1) / 2) * 140, y = 462 - row * 156, w = 132, h = 148;
      const face = s.plate('card', x, y, w, h, L.card), now = s.plate('now', x, y, w, h, L.card + 0.1); now.visible = false;
      s.pic('role' + r, x - 22, y + 18, L.card + 0.2, 0.74); s.pic('prop' + r, x + 38, y + 34, L.card + 0.2, 0.62);
      s.print(x, y - 54, ROLE[r][s.lang], 25, INK, L.card + 0.2, w - 12); s.print(x + 48, y - 14, String(i + 1), 24, '#8d8272', L.card + 0.2, 40);
      const tick = s.pic('tick', x + 48, y + 58, L.card + 0.4, 0.6); tick.visible = false;
      this.cards.push({ face: face, now: now, tick: tick, x: x, y: y }); s.press([face, now], w, h, 'card-' + i, () => this.card(i));
    });
  }
  private hangers(rows: number, cols: number, top: number): void {
    const { s } = this, add = (a: Actor[]): void => { this.rackActors.push(...a); };
    add([s.plate('rack', 0, top - (rows * this.ch) / 2 + 2, 716, rows * this.ch + 12, L.rack)]);
    this.rack.forEach((p, i) => {
      const r = Math.floor(i / cols), m = Math.min(cols, this.rack.length - r * cols), x = ((i % cols) - (m - 1) / 2) * this.cw, y = top - (r + 0.5) * this.ch;
      const back = s.plate('cell', x, y, this.cw - 6, this.ch - 6, L.rack + 0.1), [w, h] = SIZES['i' + p], art = s.pic('i' + p, x, y, L.rack + 0.3, Math.min((this.cw - 14) / w, (this.ch - 16) / h, 0.7));
      const spot = s.box(x, y, 10, 10, '#00000000', L.rack + 0.05); s.press([spot], this.cw - 6, this.ch - 6, 'cell-' + p, () => this.press(p), { keys: true, first: !i });
      s.sheet.add(this.ctx.world.spawn({ x: x, y: y, tags: ['button', 'rack-' + p] }));
      add([back, art]); this.cells.push({ x: x, y: y, art: art, back: back, note: [], piece: p });
    });
    add(s.button(0, -594, 330, 84, this.t('curtain'), L.rack, 'curtain', () => this.raise(), { look: 'primary', size: 40 }));
    add(s.button(-226, -594, 92, 84, '', L.rack, 'undo', () => this.undo(), { icon: 'undo' }));
    // How many may come off at once; filled ones are the pieces put on since the last finished scene.
    const g = this.play.hands; for (let i = 0; i < g; i++) { const x = 256 + (i - (g - 1) / 2) * 56, on = s.pic('hand', x, -594, L.top, 0.84), off = s.pic('handOff', x, -594, L.top, 0.84); this.hands.push([on, off]); }
  }
  private speak(text: string, loud = false): void {
    for (const a of this.line) if (a.alive) a.kill();
    const { s } = this; let size = 29; while (size > 24 && text.length * size > 640 * (s.lang ? 1 : 1.9)) size--;
    const t = s.text(0, this.lineY, text, size, loud ? '#ffe596' : CREAM, L.top + 1, { width: 660, max: 2 });
    this.line = [s.plate('dark', 0, this.lineY, 700, Math.max(54, t.height + 14), L.top), t.actor];
  }
  /** Which role is to be dressed next, last one first; -1 when all are on. */
  private target(): { next: number; since: number } {
    let next = this.play.roles.length - 1, since = 0; const v: number[] = [];
    for (const p of this.worn) { v.push(p); since++; const seen = shown(v); let hit = false; while (next >= 0 && is(this.play.roles[next], seen)) { next--; hit = true; } if (hit) since = 0; }
    return { next: next, since: since };
  }
  private refresh(): void {
    const { next, since } = this.target(), show = this.mode === 'show';
    this.man.dress(this.worn);
    for (const c of show ? [] : this.cells) { const on = this.worn.includes(c.piece); c.art.visible = !on; c.back.alpha = on ? 0.35 : 1; for (const a of c.note) a.visible = !on; }
    this.cards.forEach((c, i) => { c.tick.visible = show ? i <= this.at : i > next; c.now.visible = show ? i === this.at + 1 : i === next; });
    this.hands.forEach(([on, off], i) => { on.visible = show ? i < this.left : i >= since; off.visible = !on.visible; });
    for (const a of this.spots) if (a.alive) a.kill(); this.spots = [];
    const v = shown(this.worn), had = new Set<number>();
    ORDER.slice().reverse().forEach((z) => { const p = v[z]; if (p < 0 || had.has(p)) return; had.add(p); const m = this.man.mid(z), a = this.s.box(m.x, m.y, 10, 10, '#00000000', L.man - 0.1); this.spots.push(a, this.s.sheet.add(this.ctx.world.spawn({ x: m.x, y: m.y, tags: ['button', 'man-' + p] }))); this.s.press([a], 96, 70, 'man-' + p, () => this.pull(p), { keys: true }); });
    if (this.mode !== 'show') { this.k.now = { ...this.order, play: this.order.play, worn: this.worn.slice() }; keep(this.ctx, this.k); }
  }
  /** The hand shows each step once, in the very first play. */
  private hint(fresh = false): void {
    const { next, since } = this.target(), { n, kind } = this.order; void since;
    if (this.mode === 'dress') {
      const lesson = kind !== 'season' ? '' : n === 0 ? 'last' : n === 1 ? 'blank' : n === 2 ? 'both' : n === 3 ? 'hands3' : n === 8 ? 'hands2' : '';
      if (fresh) this.speak(lesson ? this.t(lesson) : this.t('now', this.role(next < 0 ? 0 : next))); else if (next < 0) this.speak(this.t('ready')); else this.speak(this.t('now', this.role(next)));
      if (kind === 'season' && n === 0) { const extra = this.worn.find((p) => !this.play.way.flat().includes(p)); if (extra !== undefined) { this.speak(this.t('extra', PIECE[extra][this.s.lang])); this.pointAt(PIECES[extra].at[0]); return; } const w = this.play.way.flat().find((p) => !this.worn.includes(p)), c = this.cells.find((q) => q.piece === w); if (next < 0 || !c) this.point(60, -640); else this.point(c.x + 16, c.y - 50); }
    }
  }
  private point(x: number, y: number): void { this.finger.visible = true; this.finger.x = x; this.finger.y = y; this.clock = 0; }

  // ───────── Rehearsal ─────────

  private press(p: number): void { if (this.mode !== 'dress') return; if (this.noting >= 0) { this.pin(p); return; } if (this.worn.includes(p)) this.pull(p); else void this.put(p); }
  private put(p: number, from?: { x: number; y: number }): void {
    if (this.mode !== 'dress' || this.worn.includes(p)) return;
    const c = this.cells.find((q) => q.piece === p)!, { s } = this, a = s.pic('i' + p, 0, 0, L.hold, 1), sx = from?.x ?? c.x, sy = from?.y ?? c.y, small = from ? this.man.size : Math.min((this.cw - 14) / SIZES['i' + p][0], (this.ch - 16) / SIZES['i' + p][1], 0.7), ends = this.man.size, ty = this.man.y - this.middle(p) * ends;
    const before = this.target().next; this.past.push(this.worn.slice()); this.worn.push(p); this.wearing++; c.art.visible = false; this.man.face('f-busy');
    hear(this.ctx, PIECES[p].at.length > 2 ? 'heavy' : 'on', { volume: 0.7 });
    void s.run(0.2, (k) => { const e = easeOut(k); a.x = sx + (this.man.x - sx) * e; a.y = sy + (ty - sy) * e; a.scaleX = a.scaleY = small + (ends - small) * e; }).then(() => {
      if (a.alive) a.kill(); this.wearing--; this.man.face('f-calm'); this.refresh(); const now = this.target().next;
      if (now < before) { hear(this.ctx, 'star', { volume: 0.4 }); this.man.face('f-glad'); for (let i = now + 1; i <= before; i++) this.pop(this.cards[i].tick); }
      this.hint();
    });
  }
  private pop(a: Actor): void { const { s } = this, w = (a.state.own ??= a.scaleX) as number; void s.run(0.3, (k) => { if (a.alive) a.scaleX = a.scaleY = w * (1 + 0.5 * Math.sin(k * Math.PI)); }); }
  private middle(p: number): number { const z = PIECES[p].at; return (Math.min(...z.map((q) => PART[q][1])) + Math.max(...z.map((q) => PART[q][3]))) / 2; }
  /** Takes a piece off, in rehearsal and in the performance. */
  private pull(p: number, drop?: { x: number; y: number }): void {
    if (this.mode === 'busy' || this.wearing) return;
    if (this.noting >= 0) this.noteMode();
    const over = holds(this.worn, p);
    if (over >= 0) { hear(this.ctx, 'nope', { volume: 0.5 }); this.speak(this.t('under', PIECE[over][this.s.lang])); this.wave(over); return; }
    if (this.mode === 'show' && this.left <= 0) return;
    this.past.push(this.worn.slice()); this.worn = this.worn.filter((x) => x !== p); hear(this.ctx, 'off', { volume: PIECES[p].at.length > 2 ? 0.9 : 0.6, rate: PIECES[p].at.length > 2 ? 0.85 : 1 });
    const { s } = this, c = this.cells.find((q) => q.piece === p)!, a = s.pic('i' + p, 0, 0, L.hold, this.man.size), fx = drop?.x ?? this.man.x, fy = drop?.y ?? this.man.y - this.middle(p) * this.man.size, side = this.worn.length % 2 ? 1 : -1, show = this.mode === 'show', to = show ? { x: side * 420, y: fy + 30, s: 0.7 } : { x: c.x, y: c.y, s: 0.3 };
    void s.run(0.3, (k) => { const e = easeBoth(k); a.x = fx + (to.x - fx) * e; a.y = fy + (to.y - fy) * e + Math.sin(k * Math.PI) * 40; a.scaleX = a.scaleY = 1 + (to.s - 1) * e; if (show) a.alpha = 1 - k * k; }).then(() => { if (a.alive) a.kill(); });
    // Hands not used in the change before may still take off what the role on stage does not need.
    if (show) { if (this.spare > 0 && is(this.play.roles[this.at], shown(this.worn))) this.spare--; else this.left--; }
    this.refresh();
    if (show) this.judge(); else this.hint();
  }
  private wave(p: number): void { const z = PIECES[p].at[0], m = this.man.mid(z), a = this.s.pic('i' + p, this.man.x, this.man.y - this.middle(p) * this.man.size, L.hold, this.man.size); void m; void this.s.run(0.35, (k) => { a.scaleX = a.scaleY = 1 + Math.sin(k * Math.PI) * 0.06; a.alpha = Math.sin(k * Math.PI); }).then(() => a.kill()); }
  private undo(): void { if (this.mode !== 'dress' || this.wearing) return; const w = this.past.pop(); if (!w) { hear(this.ctx, 'nope', { volume: 0.4 }); return; } this.worn = w; hear(this.ctx, 'off', { volume: 0.5 }); this.refresh(); this.hint(); }

  /** A card seen closely: the role, and the colours it insists on, in words. */
  private card(i: number): void {
    if (this.mode !== 'dress') return;
    if (this.noting >= 0) { this.noting = i; this.speak(this.t('noteOn', i + 1), true); return; }
    const { s } = this, r = this.play.roles[i];
    s.open((close) => {
      const veil = s.plate('veil', 0, 0, FULLW, FULLH, L.over); veil.onTap(close);
      s.plate('card', 0, 30, 560, 640, L.over + 1); s.print(0, 290, `${i + 1}  ${ROLE[r][s.lang]}`, 60, INK, L.over + 2, 500); s.pic('role' + r, -110, 30, L.over + 2, 2.6); s.pic('prop' + r, 160, 120, L.over + 2, 1.9);
      s.text(150, -90, this.wants(r), 32, INK, L.over + 2, { width: 220 });
      s.text(0, -220, this.t('blank'), 28, '#7c6f5c', L.over + 2, { width: 500, max: 2 });
      s.button(0, -400, 300, 96, this.t('go'), L.over + 2, 'close', close, { look: 'primary', size: 38, first: true, back: true });
    });
  }
  private wants(r: number): string { const l = this.s.lang; return [...ROLES_OF(r)].map(([z, c]) => (l === 0 ? `${COLOR(c)[0]} ${PARTNAME(z)[0]}` : l === 1 ? `${PARTNAME(z)[1]}：${COLOR(c)[1]}` : `${PARTNAME(z)[2]}${COLOR(c)[2]}`)).join('\n'); }

  // ───────── The three helpers ─────────

  private mirror(): void {
    if (this.mode !== 'dress') return;
    if (!this.mirrors) { this.speak(this.t('mirrorOff')); return; }
    const { s } = this, roles = this.play.roles;
    s.open((close) => {
      s.plate('veil', 0, 0, FULLW, FULLH, L.over); s.text(0, 420, this.t('mirrorAsk'), 38, CREAM, L.over + 1, { width: 640, max: 2 });
      roles.forEach((r, i) => { const x = ((i % 3) - 1) * 210, y = 250 - Math.floor(i / 3) * 200, f = s.plate('card', x, y, 190, 180, L.over + 1); s.pic('role' + r, x - 30, y + 20, L.over + 2, 0.86); s.pic('prop' + r, x + 52, y + 30, L.over + 2, 0.8); s.print(x, y - 66, `${i + 1} ${ROLE[r][s.lang]}`, 27, INK, L.over + 2, 176); s.press([f], 190, 180, 'look-' + i, () => { close(); this.look(i); }, { first: !i }); });
      s.button(0, -450, 260, 90, '', L.over + 2, 'close', close, { icon: 'back', back: true });
    });
  }
  private look(i: number): void {
    this.mirrors--; const { s } = this, e = evening(this.worn, this.play.roles, this.play.hands), good = e.length > i;
    let w = good ? e[i] : e.length ? e[e.length - 1] : this.worn.slice();
    if (!good) for (let q = Math.max(1, e.length); q <= i; q++) for (let h = 0; h < this.play.hands; h++) { const o = loose(w); w = w.filter((p) => p !== o[o.length - 1]); }
    s.open((close) => {
      const veil = s.plate('veil', 0, 0, FULLW, FULLH, L.over); veil.onTap(close); s.plate('now', 0, 40, 470, 780, L.over + 1); s.plate('dark', 0, 40, 430, 740, L.over + 2);
      s.print(0, 500, this.t('mirrorSee', i + 1, this.role(i)), 42, CREAM, L.over + 2, 660);
      const f = new Figure(s, 1.12, L.over + 3); f.x = 0; f.y = -16; f.dress(w); f.face(good ? 'f-glad' : 'f-oops');
      s.text(0, -420, good ? this.t('mirrorGood') : this.t('mirrorBad', this.role(i)), 34, good ? '#ffe596' : CREAM, L.over + 2, { width: 640 });
      s.button(0, -530, 260, 90, '', L.over + 2, 'close', close, { icon: 'back', back: true, first: true });
    });
    hear(this.ctx, good ? 'star' : 'paper', { volume: 0.5 });
  }
  private noteMode(): void { if (this.mode !== 'dress') return; this.noting = this.noting >= 0 ? -1 : Math.max(0, this.target().next); if (this.noting >= 0) this.speak(this.t('noteOn', this.noting + 1), true); else this.hint(); }
  private pin(p: number): void {
    const c = this.cells.find((q) => q.piece === p)!; for (const a of c.note) a.kill(); c.note = []; hear(this.ctx, 'paper', { volume: 0.5 });
    if (this.note.get(p) === this.noting) { this.note.delete(p); return; }
    this.note.set(p, this.noting); const x = c.x + this.cw / 2 - 20, y = c.y - this.ch / 2 + 22, a = this.s.plate('now', x, y, 36, 36, L.rack + 0.5), b = this.s.print(x, y, String(this.noting + 1), 26, RED, L.rack + 0.6, 34); c.note = [a, b]; this.rackActors.push(a, b);
  }
  private ask(): void {
    if (this.mode !== 'dress') return;
    if (this.asked) { this.speak(this.t('olgaOff')); return; }
    // Something that belongs to a scene played earlier than the one being dressed: too early now.
    const next = this.target().next, n = this.play.roles.length, soon = new Set(this.play.way.slice(0, n - Math.max(0, next)).flat()), far = this.play.way.flat().filter((p) => !soon.has(p) && !this.worn.includes(p));
    if (next <= 0 || !far.length) { this.speak('“' + OLGA[2][this.s.lang] + '”'); return; }
    this.asked = true; const p = far[far.length - 1], c = this.cells.find((q) => q.piece === p)!; this.speak('“' + OLGA[0][this.s.lang] + '”', true); this.point(c.x + 16, c.y - 50);
    void this.s.run(3, () => undefined).then(() => { this.finger.visible = false; });
  }

  // ───────── The performance ─────────

  private async curtain(between: () => void): Promise<void> {
    const { s } = this, a = s.pic('half', -745, 0, L.half), b = s.pic('half', 745, 0, L.half); b.scaleX = -1; hear(this.ctx, 'curtain', { volume: 0.6 });
    await s.run(0.45, (k) => { const e = easeBoth(k); a.x = -745 + 495 * e; b.x = 745 - 495 * e; }); between();
    await s.run(0.6, (k) => { const e = easeBoth(k); a.x = -250 - 495 * e; b.x = 250 + 495 * e; }, 0.25); a.kill(); b.kill();
  }
  /** Says what the first role still lacks and points at that part of the body. */
  private wrong(): void {
    if (!this.worn.length) { this.speak(this.t('empty')); return; }
    const v = shown(this.worn), miss = ROLES_OF(this.play.roles[0]).find(([z, c]) => v[z] < 0 || PIECES[v[z]].color !== c); if (!miss) { this.speak(this.t('first', this.role(0))); return; }
    const [z, c] = miss, l = this.s.lang, what = l === 0 ? `${COLOR(c)[0]} ${PARTNAME(z)[0]}` : l === 1 ? `${PARTNAME(z)[1]}に${COLOR(c)[1]}` : `${PARTNAME(z)[2]}上要${COLOR(c)[2]}色`;
    this.speak(this.t('lacks', this.role(0), what)); this.pointAt(z); const lesson = this.order.kind === 'season' && this.order.n === 0; if (!lesson) void this.s.run(3, () => undefined).then(() => { if (this.mode === 'dress') this.finger.visible = false; });
  }
  private raise(): void {
    if (this.mode !== 'dress' || this.wearing) return;
    if (!is(this.play.roles[0], shown(this.worn))) { hear(this.ctx, 'nope', { volume: 0.5 }); this.wrong(); this.pop(this.cards[0].face); return; }
    this.mode = 'busy'; this.finger.visible = false; this.noting = -1; this.start = this.worn.slice(); this.at = 0; this.spare = 0; this.left = this.play.hands; this.onBeat = 0;
    void this.curtain(() => {
      this.mode = 'show'; for (const a of [...this.rackActors, ...this.tools]) if (a.alive) a.visible = false;
      const { s } = this; this.ctx.audio.music('show', { volume: 0.4, fade: 0.8 });
      const crowd = s.pic('crowd', 0, -660, L.rack + 0.2); this.drum = s.pic('drum', -262, -470, L.rack + 0.4, 1.7); this.showActors = [crowd, this.drum, ...s.button(120, -600, 420, 72, this.t('back'), L.rack + 1, 'rehearse', () => this.retreat(), { size: 28 })];
      this.hands.forEach(([a, b], i) => { a.x = b.x = 200 + i * 60; a.y = b.y = -500; });
      this.refresh(); this.mode = 'busy';
    }).then(() => { this.appear(); });
  }
  /** The role is right: its thing in hand, a word from the house, and on to the next. */
  private appear(): void {
    const { s } = this, r = this.play.roles[this.at], x = this.man.x + 168 * this.man.size, y = this.man.y + 40 * this.man.size, a = s.pic('prop' + r, x, y, L.hold, 1.25 * this.man.size), end = this.at === this.play.roles.length - 1;
    this.mode = 'busy'; this.man.face('f-glad'); hear(this.ctx, 'clap', { volume: Math.min(1, 0.35 + this.at * 0.08) }); this.speak(ROLE[r][s.lang] + (s.lang ? '。' : '. ') + APPLAUSE[(this.at + this.order.n) % 4][s.lang], true); this.pop(this.cards[this.at].tick);
    const w = this.man;
    void s.run(0.75, (k) => { a.scaleX = a.scaleY = Math.min(1, k * 5); a.y = y + Math.sin(k * Math.PI) * 26; w.lift = Math.abs(Math.sin(k * Math.PI * (r % 2 ? 1 : 2))) * 12; w.tilt = r % 3 === 0 ? Math.sin(k * Math.PI * 2) * 0.05 : 0; w.place(); }).then(() => {
      if (w.gone) return; w.lift = 0; w.tilt = 0; w.place(); void s.run(0.2, (k) => { if (a.alive) a.alpha = 1 - k; }).then(() => a.kill());
      if (end) { void this.finish(); return; }
      this.mode = 'show'; this.left = this.play.hands; w.face('f-calm'); this.refresh(); this.speak(this.t('peel', this.role(this.at + 1)) + (this.order.kind === 'season' && this.order.n === 1 && !this.at ? ' ' + this.t('beat') : ''));
      if (this.first && this.order.kind === 'season' && this.order.n === 0) this.pointPeel();
      if (this.fine()) { this.spare = this.left; this.at++; void s.run(0.3, () => undefined).then(() => this.appear()); this.mode = 'busy'; }
    });
  }
  private pointPeel(): void { const p = loose(this.worn).pop(); if (p === undefined) return; this.pointAt(PIECES[p].at[0]); }
  /** The hand beside a part of the body; it never lies on the face. */
  private pointAt(z: number): void { const m = this.man.mid(z); if (z < 2) this.point(m.x + (z ? 74 : 104) * this.man.size, m.y - (z ? 50 : 20)); else this.point(m.x + 20, m.y - 55); }
  /** The next role shows, and either everything after it still works or stopping here is as good as anything. */
  private fine(): boolean {
    const { roles, hands } = this.play, rest = roles.slice(this.at + 1);
    return is(rest[0], shown(this.worn)) && (evening(this.worn, rest, hands).length === rest.length || !hope(this.worn, roles, this.at + 1, hands, this.left));
  }
  private judge(): void {
    const on = Math.abs(this.beat - Math.round(this.beat)) < 0.19; if (on) { this.onBeat++; hear(this.ctx, 'clap', { volume: 0.35 }); this.claps(); }
    if (this.finger.visible) { this.finger.visible = false; if (this.order.n === 0) this.pointPeel(); }
    if (this.fine()) { this.finger.visible = false; this.spare = this.left; this.at++; this.appear(); return; }
    if (this.left <= 0) void this.fail();
  }
  private claps(): void { const { s } = this; for (let i = 0; i < 3; i++) { const x = -150 + i * 130 + (this.onBeat % 2) * 50, a = s.pic('clap', x, -500, L.rack + 0.1, 0.9); void s.run(0.6, (k) => { a.y = -500 + 70 * easeOut(k); a.alpha = 1 - k; }, i * 0.05).then(() => a.kill()); } }
  private async fail(): Promise<void> {
    this.mode = 'busy'; this.fails++; this.first = false; this.man.face('f-oops'); hear(this.ctx, 'cough', { volume: 0.7 }); this.speak(this.t('who'), true); this.ctx.platform.event('fail', { n: this.order.n, at: this.at + 1 });
    await this.s.run(1.5, (k) => { this.man.tilt = Math.sin(k * Math.PI) * 0.06; this.man.place(); }); this.man.tilt = 0; await this.rehearse(); this.speak(this.t('keep'));
  }
  private retreat(): void { if (this.mode !== 'show') return; this.mode = 'busy'; this.fails++; void this.rehearse(); }
  private rehearse(): Promise<void> {
    this.finger.visible = false; if (this.order.kind === 'tour' && this.k.streak) { this.k.streak = 0; keep(this.ctx, this.k); }
    return this.curtain(() => {
      for (const a of this.showActors) if (a.alive) a.kill(); this.showActors = []; this.drum = null; for (const a of [...this.rackActors, ...this.tools]) if (a.alive) a.visible = true;
      const g = this.hands.length; this.hands.forEach(([a, b], i) => { a.x = b.x = 256 + (i - (g - 1) / 2) * 56; a.y = b.y = -594; });
      this.worn = this.start.slice(); this.past = []; this.mode = 'dress'; this.ctx.audio.music('quiet', { volume: 0.4, fade: 0.8 }); this.man.face('f-calm'); this.refresh(); this.hint();
    });
  }
  private async finish(): Promise<void> {
    const { s, k, order } = this, used = this.start.length, got = stars(used, this.play.least, !this.fails), was = done(k), seasonBefore = [0, 1, 2, 3].map((q) => was.slice(q * 9, q * 9 + 9).filter(Boolean).length);
    this.mode = 'busy'; hear(this.ctx, 'cheer', { volume: 0.8 }); this.confetti();
    let news = '';
    if (order.kind === 'season') { const old = k.stars[order.n] ?? [false, false, false]; k.stars[order.n] = old.map((v, i) => v || got[i]); const now = done(k), q = Math.floor(order.n / 9), c = now.slice(q * 9, q * 9 + 9).filter(Boolean).length; if (seasonBefore[q] === 5 && c === 6) news = q < 3 ? this.t('newSeason', SEASON[q + 1][s.lang]) : this.t('tourOpen'); if (order.n === 35 && !was[35]) news = this.t('end'); }
    if (order.kind === 'tour') { k.stage++; k.streak = this.fails ? 0 : k.streak + 1; k.best = Math.max(k.best, k.streak); }
    k.now = null; keep(this.ctx, k); this.ctx.platform.event('finish', { kind: order.kind, n: order.n, used: used, stars: got.filter(Boolean).length });
    await s.run(1.2, () => undefined); this.result(got, used, news);
  }
  private confetti(): void { const { s } = this, n = 46; for (let i = 0; i < n; i++) { const a = s.pic('bit' + (i % 5), (i * 67) % 720 - 360, 700, L.hold + 1, 0.9), x = a.x, w = (i * 29) % 40; void s.run(2.6 + (i % 7) * 0.2, (k) => { a.y = 700 - 1250 * k; a.x = x + Math.sin(k * 7 + i) * w; a.angle = k * 200 + i * 40; a.alpha = k > 0.85 ? (1 - k) / 0.15 : 1; }, (i % 12) * 0.09).then(() => a.kill()); } }
  private result(got: boolean[], used: number, news: string): void {
    const { s, k, order } = this, n = this.play.roles.length, l = s.lang, season = order.kind === 'season';
    this.man.kill(); this.speak(''); for (const a of this.line) a.kill(); this.line = [];
    s.open(() => {
      s.pic('title', 0, 0, L.over); const f = new Figure(s, 0.84, L.over + 1, k.gown); f.x = 0; f.y = 222; f.dress([]); f.face('f-glad'); void s.run(0.5, () => undefined).then(() => f.bow());
      s.print(0, 566, this.t('bow', l === 2 && n === 2 ? '两' : n), 50, CREAM, L.over + 3, 680);
      s.plate('card', 0, -220, 676, 460, L.over + 3);
      const names = [this.t('s1'), this.t('s2', this.play.least + 1), this.t('s3')];
      got.forEach((v, i) => { const x = (i - 1) * 214, a = s.pic(v ? 'starOn' : 'starOff', x, -56, L.over + 4, 1.25); s.text(x, -118, names[i], 25, v ? INK : '#8d8272', L.over + 4, { width: 206, max: 2 }); if (v) { a.scaleX = a.scaleY = 0; void s.run(0.35, (q) => { a.scaleX = a.scaleY = easeOut(q) * (1 + 0.3 * Math.sin(q * Math.PI)); }, 0.3 + i * 0.25).then(() => undefined); void s.run(0.01, () => undefined, 0.35 + i * 0.25).then(() => hear(this.ctx, 'star', { volume: 0.6, rate: 1 + i * 0.12 })); } });
      s.text(0, -182, this.t('used', used, this.play.least), 27, '#7c6f5c', L.over + 4, { width: 620 });
      s.text(0, -262, season ? PLAY[order.n][1][l] : PIP[(k.stage + used) % PIP.length][l], 33, INK, L.over + 4, { width: 620, max: 2 });
      s.plate('done', 0, -366, 640, 100, L.over + 4); s.text(0, -366, news || (season && order.n % 3 === 0 ? PIP[(order.n / 3) % PIP.length][l] : order.kind === 'tour' ? this.t('tourText', k.streak, k.best) : this.t('bow', n)), 27, INK, L.over + 5, { width: 610, max: 2 });
      const free = season ? PLAYS.findIndex((_p, i) => i > order.n && i < 36 && !k.stars[i]?.[0] && okay(k, i)) : -1, go = season ? (free >= 0 ? (): void => this.ctx.goto('play', { kind: 'season', n: free }) : null) : order.kind === 'tour' ? (): void => this.ctx.goto('tour') : (): void => this.ctx.goto('own');
      if (go) s.button(0, -508, 420, 96, this.t(season ? 'next' : 'go'), L.over + 4, 'next', go, { look: 'primary', size: 40, first: true });
      s.button(-172, -604, 320, 76, this.t('again'), L.over + 4, 'again', () => this.ctx.goto('play', order), { size: 30 }); s.button(172, -604, 320, 76, this.t('list'), L.over + 4, 'list', () => this.ctx.goto('bill', { page: season ? Math.floor(order.n / 9) : 3 }), { size: 30, first: !go, back: true });
    });
  }

  private pause(): void {
    if (this.mode === 'busy') return;
    const { s } = this;
    s.open((close) => {
      s.plate('veil', 0, 0, FULLW, FULLH, L.over); s.plate('card', 0, 0, 520, 560, L.over + 1); s.print(0, 210, this.t('menu'), 52, INK, L.over + 2, 460);
      s.button(0, 90, 420, 100, this.t('go'), L.over + 2, 'go', close, { look: 'primary', size: 38, first: true, back: true });
      if (this.mode === 'dress') s.button(0, -40, 420, 100, this.t('clear'), L.over + 2, 'clear', () => { close(); this.past.push(this.worn.slice()); this.worn = []; this.refresh(); this.hint(); }, { size: 32 });
      s.button(0, -170, 420, 100, this.t('leave'), L.over + 2, 'leave', () => this.ctx.goto('bill', { page: this.order.kind === 'season' ? Math.floor(this.order.n / 9) : 3 }), { size: 34 });
    });
  }

  // ───────── Finger, keys, clock ─────────

  private tick(dt: number): void {
    const { s, ctx } = this, p = ctx.input.pointer; this.clock += dt;
    if (this.finger.visible) { this.finger.scaleY = this.finger.scaleX = 0.95; this.finger.alpha = clamp(this.clock * 4, 0, 1); this.finger.y += Math.cos(this.clock * 3) * 0.4; }
    if (this.mode === 'show' && this.drum && s.depth === 0) { const old = Math.floor(this.beat); this.beat += dt / 0.95; if (Math.floor(this.beat) > old) hear(ctx, 'beat', { volume: 0.4 }); const f = this.beat % 1; this.drum.scaleX = this.drum.scaleY = 1 + 0.1 * Math.max(0, 1 - f * 4); }
    if (s.depth > 0) { this.letGo(); return; }
    if (this.mode === 'dress') { if (ctx.input.pressed('up')) { this.raise(); return; } if (ctx.input.pressed('undo')) this.undo(); }
    if (ctx.input.pressed('see') && this.mode === 'dress') { const t = this.target().next; this.card(t < 0 ? 0 : t); }
    if (p.pressed && s.calm <= 0 && this.mode !== 'busy') {
      const c = this.mode === 'dress' ? this.cells.find((q) => Math.abs(p.x - q.x) < this.cw / 2 && Math.abs(p.y - q.y) < this.ch / 2) : undefined;
      if (c) this.grab = { piece: c.piece, from: 'rack', x: p.x, y: p.y, art: null };
      else if (p.y > this.lineY + 30 && p.y < 380) { const m = this.man.at(p.x, p.y, this.worn); if (m >= 0) this.grab = { piece: m, from: 'man', x: p.x, y: p.y, art: null }; }
      return;
    }
    const g = this.grab; if (!g) return;
    const moved = Math.hypot(p.x - g.x, p.y - g.y) > 26;
    if (p.down) {
      if (moved && !g.art && this.noting < 0 && (g.from === 'rack' ? !this.worn.includes(g.piece) : holds(this.worn, g.piece) < 0)) { g.art = s.pic('i' + g.piece, p.x, p.y, L.hold, g.from === 'rack' ? 0.7 : this.man.size); if (g.from === 'rack') this.cells.find((q) => q.piece === g.piece)!.art.visible = false; }
      if (g.art) { g.art.x = p.x; g.art.y = p.y + 30; }
      return;
    }
    const over = this.man.touches(p.x, p.y), drop = { x: p.x, y: p.y + 30 }, held = !!g.art; this.letGo();
    if (g.from === 'rack') { if (!held && !moved) this.press(g.piece); else if (held && over) this.put(g.piece, drop); }
    else if (!held && !moved) this.pull(g.piece); else if (held && Math.hypot(p.x - g.x, p.y - g.y) > 70) this.pull(g.piece, drop); else if (!held) this.pull(g.piece);
  }
  private letGo(): void { const g = this.grab; if (!g) return; if (g.art) { g.art.kill(); if (g.from === 'rack') { const c = this.cells.find((q) => q.piece === g.piece)!; c.art.visible = !this.worn.includes(g.piece); } } this.grab = null; }
}

import { opened, ROLES } from './rules';
import { COLORS, PARTS } from './words';
const ROLES_OF = (r: number): [number, string][] => [...ROLES[r]].map((c, z) => [z, c] as [number, string]).filter((v) => v[1] !== '.');
const COLOR = (c: string): [string, string, string] => COLORS[c];
const PARTNAME = (z: number): [string, string, string] => PARTS[z];
export const okay = (k: Kept, n: number): boolean => opened(done(k), n);
export { tour };

export function playScene(ctx: Ctx, data?: unknown): void { new Evening(ctx, (data as Order | undefined) ?? { kind: 'season', n: 0 }); }
