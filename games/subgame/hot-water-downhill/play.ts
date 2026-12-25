// One day in the town: choose buckets, choose a door, see somebody get warm, and do it again with what is left of the heat.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { clear, picture, CREAM, FULLH, FULLW, H, INK, W as WIDE } from './art';
import { clamp, easeBoth, easeOut, Sheet, Stage } from './kit';
import { DAYS, fits, seer, together, USES, type Move } from './rules';
import { hear } from './sounds';
import { after, close, has, keep, kept, purse, weather, worth, type Kept } from './store';
import { MORNING, say, THANKS, USE, W, WEATHER, WHO } from './words';

/** Where the ten houses stand beside the street, and the row of buckets on the square. */
export const HOUSE: [number, number][] = [[-182, 432], [184, 392], [-184, 296], [182, 254], [-182, 160], [184, 116], [-184, 24], [182, -22], [-182, -112], [184, -158]];
const ROW = -388, UP = 40, LINE = -486, FOOT = -574;
/** A bucket with its water and its three breaths of steam. */
interface Pail { base: Actor; pool: Actor; steam: Actor[]; x: number; y: number; hx: number; t: number; up: number }

export class Town {
  s!: Stage; L = 0; k: Kept; day: number; moves: Move[]; back: number; t: number[] = []; left: number[] = []; pay = 0; private pails: Pail[] = []; private sel: number[] = []; private slips: Sheet = new Sheet(); private hud = new Sheet(); private note = new Sheet(); private chip = new Sheet(); private houses: { dark: Actor; lit: Actor }[] = [];
  private busy = false; private grab: { i: number; x: number; y: number; dx: number; dy: number; far: boolean } | null = null; private finger!: Actor; private step = 0; private look: ReturnType<typeof seer>; private flakes: Actor[] = []; private puffs: { a: Actor; t: number; span: number; x: number; y: number; z: number }[] = []; private bubble!: Loop; private warned = false; private carp: Actor[] = []; private over = false; private z = 1; private dusk!: Actor; private lineFor = 0; private quiet: [string, string | null] | null = null; private windows: number[] = [];

  constructor(readonly ctx: Ctx, day: number) { this.k = kept(ctx); this.day = day; const n = this.k.now; this.moves = n && n.day === day ? n.moves.slice() : []; this.back = n && n.day === day ? n.back : 0; this.look = seer(DAYS[day].loss); }
  text(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  private once(key: string): boolean { if (this.k.shown.includes(key)) return false; this.k.shown.push(key); return true; }
  private save(): void { this.k.now = { day: this.day, moves: this.moves, back: this.back }; keep(this.ctx, this.k); }
  private get rule(): boolean { return has(this.k, 'ruler') || this.day >= 3; }

  start(): void {
    const { ctx, k, day } = this, s = this.s = new Stage(ctx), m = weather(day), snow = m >= 2 && m < 5, d = DAYS[day]; this.L = s.lang; s.menu = false; ctx.platform.mayLeave(true); clear(ctx, 'town' + m); ctx.audio.music('town', { volume: 0.22, fade: 1.5 }); ctx.audio.loop('wind', { volume: snow ? 0.1 : 0.05 }); this.bubble = ctx.audio.loop('bubbles', { volume: 0 });
    s.pic('town' + m, 0, 0, 0); for (let i = 0; i < 10; i++) { const open = USES[i].from <= day + 1, [x, y] = HOUSE[i], dark = s.pic(`h${i}-0`, x, y, 1 + i * 0.05), lit = s.pic(`h${i}-1`, x, y, 1.01 + i * 0.05); lit.alpha = 0; if (!open) dark.alpha = 0.42; if (snow) { const r = s.pic(i === 7 ? 'roofsnow7' : 'roofsnow', x, y + 52, 1.02 + i * 0.05); if (!open) r.alpha = 0.5; } this.houses.push({ dark: dark, lit: lit }); }
    for (let i = 0; i < 3; i++) { const c = s.pic('carp', -260 + i * 250, -640 - i * 22, 0.4, 0.8); c.alpha = 0.7; this.carp.push(c); }
    const n = d.buckets, gap = Math.min(150, 676 / n), z = this.z = Math.min(1.12, gap / 112); for (let i = 0; i < n; i++) { const hx = (i - (n - 1) / 2) * gap, shade = s.pic('shade', hx, ROW - 50, 3.9, z); void shade; const base = s.pic(d.loss && has(k, 'straw') && day >= 25 ? 'bucketS' : 'bucket', hx, ROW, 4, z), pool = s.pic('pool95', hx, ROW + 22 * z, 4.01, z), steam = [0, 1, 2].map((q) => { const a = s.pic('steam' + ((i + q) % 4), hx, ROW + 100, 4.1 + q * 0.01, 0.7); a.alpha = 0; return a; }); this.pails.push({ base: base, pool: pool, steam: steam, x: hx, y: ROW, hx: hx, t: 95, up: 0 }); s.sheet.add(ctx.world.spawn({ x: hx, y: ROW, tags: ['button', 'pail' + (i + 1)] })); s.press([base], 104 * z, 112, 'pail', () => this.toggle(i), { keys: true, first: i === 0 }); }
    for (let i = 0; i < (m < 2 ? 9 : m === 4 ? 60 : 26); i++) { const a = s.pic(m < 2 ? 'leaf' : m === 5 ? 'petal' : 'flake', ((i * 223) % FULLW) - FULLW / 2, ((i * 331) % FULLH) - FULLH / 2, 7, 0.5 + (i % 4) * 0.2); a.alpha = m < 2 ? 0.9 : 0.8; a.angle = i * 47; this.flakes.push(a); }
    this.dusk = s.box(0, 0, FULLW + 700, FULLH + 700, '#141f3a', 8); this.dusk.alpha = 0; this.finger = s.pic('point', 0, 0, 30, 0.95); this.finger.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.1)) }); this.renew(); this.windows.forEach((w, i) => { this.houses[i].lit.alpha = w; }); this.pails.forEach((p, i) => this.warm(p, this.t[i])); this.save(); ctx.platform.event('level_start', { day: day + 1 }); hear(ctx, 'morning', { volume: 0.35 });
    if (day % 5 === 0 && !this.moves.length && day > 0) this.line('well', WEATHER[m][this.L], 9); else if (!this.moves.length && day > 0) { const q = (day * 3) % MORNING.length; this.line('well', MORNING[q === 7 && !snow ? 1 : q][this.L], 7); } const fresh = d.slips.find((u) => USES[u].from === day + 1 && day > 0); if (fresh !== undefined && day === k.day && this.once('use' + fresh)) this.open(fresh); else if (this.day === 0) this.teach(); else if (day === 3 && this.once('ruler')) this.line('well', this.text('h_ruler'), 9);
  }
  /** The first day is told while it is played: two buckets, a door, what is left of the heat, three buckets. */
  private teach(): void { if (this.day !== 0 || this.k.day > 0) return; const n = this.moves.length; this.step = n; const at = n < 2 ? 2 : 3; if (n === 0) this.line('well', this.text(this.sel.length < 2 ? 'h1' : 'h2'), 999); else if (n === 1) this.line('egg', this.text('h3'), 999); else if (n === 2) this.line('dye', this.text(this.sel.length < at ? 'h4' : 'h5'), 999); }

  // ───────── The day so far ─────────

  private renew(): void { const a = after(this.day, this.moves); this.t = a.t; this.left = a.left; this.pay = a.pay; const all = DAYS[this.day].slips; this.windows = USES.map((_u, i) => (all.includes(i) && !this.left.includes(i) ? 1 : 0)); this.paper(); this.draw(); }
  private warm(p: Pail, t: number): void { if (p.t !== t) { picture(this.ctx, 'pool' + t); p.pool.setImage('pool' + t); } p.t = t; }
  /** The slips on the roofs; while buckets are chosen each says whether they would do. */
  private paper(): void {
    const { s } = this, outer = s.sheet, all = DAYS[this.day].slips, at = s.where(); this.slips.kill(); s.sheet = this.slips = new Sheet(); const mix = this.sel.length ? together(this.sel.map((i) => this.t[i]), DAYS[this.day].loss) : 0;
    for (const u of new Set(all)) {
      const [x, y0] = HOUSE[u], y = y0 + 30, rule = USES[u], wait = this.left.filter((v) => v === u).length, ready = wait > 0 && this.sel.length === rule.need, f = ready ? fits(rule, mix) : 0, style = !wait ? 'done' : !ready ? 'slip' : f < 0 ? 'cold' : f > 0 ? 'hot' : 'right', w = 188, h = 58;
      if (wait > 1) s.plate('slip', x + 8, y - 8, w, h, 2); const face = s.plate(style, x, y, w, h, 2.1), l: Actor[] = [face]; if (!wait) l.push(s.pic('i-tick', x, y, 2.2, 0.8)); else { l.push(s.print(x - 36, y + 1, rule.hi > 900 ? rule.lo + '°+' : `${rule.lo}–${rule.hi}`, 30, INK, 2.2, 110)); if (ready) l.push(f ? s.print(x + 56, y + 1, this.text(f < 0 ? 'w_cold' : 'w_hot'), 27, INK, 2.2, 66) : s.pic('i-tick', x + 56, y, 2.2, 0.76)); else l.push(s.pic('i-pail', x + 42, y + 2, 2.2, 0.62), s.print(x + 74, y + 1, String(rule.need), 32, INK, 2.2, 40)); }
      const [hx, hy] = HOUSE[u]; s.press(l, 236, 132, 'door' + u, () => this.door(u), { quiet: true }); void hx; void hy;
    }
    // The whole house can be touched, not only its paper.
    for (let i = 0; i < 10; i++) { if (USES[i].from > this.day + 1) continue; const a = s.box(HOUSE[i][0], HOUSE[i][1], 236, 132, '#000000', 1.9); a.alpha = 0.001; a.onTap(() => { if (s.depth === 0 && s.calm <= 0) this.door(i); }); }
    s.sheet = outer; if (at) s.focus(at);
  }
  private draw(): void {
    const { s, k } = this, outer = s.sheet, at = s.where(); this.hud.kill(); s.sheet = this.hud = new Sheet(); s.plate('chip', -206, 600, 284, 62, 20); s.print(-206, 601, this.text('date', this.day + 1), 32, CREAM, 21, 260); s.plate('chip', 52, 600, 200, 62, 20); s.pic('i-coin', -16, 600, 21, 0.66); s.print(78, 601, `${this.pay}/${worth(this.day)}`, 30, CREAM, 21, 130); s.plate('chip', 208, 600, 84, 62, 20); s.print(208, 601, '−' + DAYS[this.day].loss + '°', 32, '#ffd9a0', 21, 76); s.button(308, 600, 84, 76, '', 20, 'menu', () => this.pause(), { icon: 'i-menu' });
    const slate = k.day >= 6 || this.day >= 6, n = slate ? 4 : 3, w = slate ? 166 : 218, x = (i: number): number => (i - (n - 1) / 2) * (w + 10), done = this.moves.length > 0; if (this.over) { s.sheet = outer; return; }
    if (done) { s.button(x(0), FOOT, w, 108, this.text('undo'), 20, 'undo', () => this.undo(), { icon: 'i-undo', stack: true, size: 28 }); s.button(x(1), FOOT, w, 108, this.text('redo'), 20, 'redo', () => this.redo(), { icon: 'i-again', stack: true, size: 28 }); if (slate) s.button(x(2), FOOT, w, 108, this.text('board'), 20, 'board', () => this.slate(), { icon: 'i-board', stack: true, size: 28 }); const dead = !this.look(this.t, this.left).most; s.button(x(n - 1), FOOT, w, 108, this.text('night'), 20, 'night', () => this.night(), { icon: 'i-night', stack: true, size: 28, look: dead ? 'primary' : undefined }); } s.sheet = outer; if (at) s.focus(at);
  }

  // ───────── Choosing ─────────

  toggle(i: number): void { if (this.busy || this.over) return; const q = this.sel.indexOf(i); if (q >= 0) this.sel.splice(q, 1); else if (this.sel.length < 4) this.sel.push(i); else { this.sel.shift(); this.sel.push(i); } hear(this.ctx, 'pail', { volume: 0.4, rate: 0.9 + this.t[i] / 400 }); this.chosen(); }
  /** The chosen buckets move up together; above them hangs what they would be. */
  private chosen(): void {
    const { s } = this, l = this.sel.slice().sort((a, b) => a - b), outer = s.sheet; this.sel = l; this.chip.kill(); s.sheet = this.chip = new Sheet(); if (l.length) { const x = clamp(l.reduce((a, i) => a + this.pails[i].hx, 0) / l.length, -220, 220), mix = together(l.map((i) => this.t[i]), DAYS[this.day].loss), y = -262; s.plate('card', x, y, this.rule ? 232 : 170, 62, 9); const a = s.pic('pool' + mix, this.rule ? x - 56 : x, y, 9.1, this.rule ? 1 : 1.3); void a; if (this.rule) s.print(x + 48, y + 1, mix + '°', 33, INK, 9.1, 110); }
    // Every chosen bucket shows its own degrees.
    l.forEach((i) => { const p = this.pails[i]; s.plate('chip', p.hx, ROW - 32, 74, 42, 9); s.print(p.hx, ROW - 31, this.t[i] + '°', 28, CREAM, 9.1, 68); }); s.sheet = outer; this.paper(); this.teach();
  }
  private info(u: number): string { const r = USES[u]; return this.text('need', USE[u][this.L], r.need, r.hi > 900 ? this.text('more', r.lo) : this.text('range', r.lo, r.hi)); }
  /** Pours the chosen buckets in at that door, or says what is missing. */
  door(u: number): void {
    if (this.busy || this.over) return; const { ctx } = this, all = DAYS[this.day].slips, no = (l: string): void => { hear(ctx, 'nope', { volume: 0.35 }); this.line(null, l, 5); }; if (!all.includes(u)) { no(this.text('none')); return; } if (!this.left.includes(u)) { no(this.text('served')); return; } const r = USES[u], n = this.sel.length; if (!n) { hear(ctx, 'paper', { volume: 0.4 }); this.line(null, this.info(u), 6); return; } if (n !== r.need) { no(this.text('need2', USE[u][this.L], r.need)); return; }
    const mix = together(this.sel.map((i) => this.t[i]), DAYS[this.day].loss), f = fits(r, mix); if (f) { no(this.text((f < 0 ? 'cold' : 'hot') + (this.rule ? '' : '0'), mix)); return; } void this.deliver(u, mix);
  }
  private async deliver(u: number, mix: number): Promise<void> {
    const { s, ctx, k } = this, pick = this.sel.slice(), [hx, hy] = HOUSE[u], ps = pick.map((i) => this.pails[i]), from = ps.map((p) => ({ x: p.x, y: p.y })), side = hx < 0 ? 1 : -1; this.busy = true; this.grab = null; this.sel = []; this.chip.kill(); this.quietLine(); hear(ctx, 'carry', { volume: 0.4 });
    await s.run(0.62, (q) => { const e = easeBoth(q); ps.forEach((p, i) => { const tx = hx + side * 74 + (i - (ps.length - 1) / 2) * 34, ty = hy - 34; p.x = from[i].x + (tx - from[i].x) * e; p.y = from[i].y + (ty - from[i].y) * e + Math.sin(q * Math.PI) * 26; this.scale(p, 1 - 0.42 * e); }); });
    // Boiling water is bright and splashes, lukewarm water sounds round and dull.
    hear(ctx, 'pour', { volume: 0.7, rate: 0.62 + mix / 160 }); const now = mix - USES[u].after; this.moves.push({ slip: u, pick: pick }); const gain = USES[u].pay; for (let i = 0; i < 7; i++) this.puff(hx + (i - 3) * 26, hy + 26 + (i % 3) * 16, 0.62 + (i % 3) * 0.16, i * 0.09); ctx.time.after(0.35, () => hear(ctx, 'use' + u, { volume: 0.55 })); const h = this.houses[u]; void s.run(0.5, (q) => { const g = 1 + 0.045 * Math.sin(q * Math.PI); for (const a of [h.dark, h.lit]) { a.scaleX = g; a.scaleY = g; } }); ctx.platform.event('level_step', { door: u });
    const coin = s.pic('i-coin', hx, hy + 60, 12, 0.7), word = s.print(hx + 48, hy + 60, '+' + gain, 38, CREAM, 12, 90, INK); void s.run(1.3, (q) => { coin.y = word.y = hy + 60 + 46 * easeOut(q); coin.alpha = word.alpha = q < 0.7 ? 1 : (1 - q) / 0.3; }).then(() => { coin.kill(); word.kill(); });
    await s.run(0.35, () => undefined); ps.forEach((p) => this.warm(p, now)); this.renew(); const [who, words] = THANKS[u][k.thanks[u] % 4]; k.thanks[u]++; this.save(); if (this.day > 0 || this.k.day > 0 || this.moves.length === 3) this.line(who, words[this.L], 7);
    const mid = ps.map((p) => ({ x: p.x, y: p.y })); await s.run(0.55, (q) => { const e = easeBoth(q); ps.forEach((p, i) => { p.x = mid[i].x + (p.hx - mid[i].x) * e; p.y = mid[i].y + (ROW - mid[i].y) * e; this.scale(p, 0.58 + 0.42 * e); }); }); this.busy = false; this.look(this.t, this.left); this.teach();
    if (!this.left.length) { this.busy = true; ctx.time.after(1.5, () => { this.busy = false; this.night(); }); return; } const most = this.look(this.t, this.left).most; if (most === this.left.length) this.warned = false; else if (!most) this.quiet = [this.text('stuck'), null]; else if (!this.warned) { this.warned = true; this.quiet = [this.text('dead', this.left.length - most, DAYS[this.day].slips.length), 'well']; } if (this.quiet) { const [l, w] = this.quiet; ctx.time.after(1.6, () => { if (!this.over && !this.busy) this.line(w, l, 9); this.quiet = null; }); }
  }
  private scale(p: Pail, q: number): void { p.base.scaleX = p.base.scaleY = p.pool.scaleX = p.pool.scaleY = q * 1; p.up = q; }

  undo(): void {
    if (this.busy || this.over || !this.moves.length) return; this.moves.pop(); this.back++; hear(this.ctx, 'paper', { volume: 0.5 }); this.rest(); if (this.back % 6 === 0) this.ask(this.back >= 12); else { const [l] = [this.info(this.left[this.left.length - 1])]; void l; this.quietLine(); this.teach(); }
  }
  private rest(): void { this.sel = []; this.warned = false; this.renew(); this.chosen(); this.pails.forEach((p, i) => { this.warm(p, this.t[i]); }); this.save(); }
  redo(): void { if (this.busy || this.over) return; this.moves = []; this.back++; hear(this.ctx, 'paper', { volume: 0.5 }); this.rest(); if (this.back % 6 === 0) this.ask(this.back >= 12); else { this.quietLine(); this.teach(); } }
  /** The old man points at a door; the second time at the buckets too. */
  private ask(more: boolean): void { const r = this.look(this.t, this.left); if (r.most < this.left.length || !r.move) { this.line('well', this.text('ask0'), 8); return; } this.line('well', this.text('ask1', USE[r.move.slip][this.L]) + (more ? ' ' + this.text('ask2') : ''), 12); if (more) { this.sel = r.move.pick.slice(); this.chosen(); } }

  // ───────── Night ─────────

  night(): void {
    if (this.busy || this.over || !this.moves.length) return; this.over = true; this.sel = []; this.chip.kill(); this.quietLine(); const { s, ctx, k } = this; this.draw(); this.save(); const r = close(k); keep(ctx, k); ctx.platform.event('level_end', { day: this.day + 1, coins: r.pay, all: !r.left.length }); hear(ctx, r.left.length ? 'night' : 'granted', { volume: 0.5 }); void s.run(1.3, (q) => { this.dusk.alpha = 0.5 * q; });
    for (const p of this.pails) { const y = p.y, x = p.x; void s.run(1.4, (q) => { const e = easeBoth(q); p.x = x * (1 - 0.3 * e); p.y = y - 330 * e; }, 0.2); } this.carp.forEach((c, i) => { const x = c.x, y = c.y; void s.run(1.6, (q) => { const e = easeBoth(q); c.x = x + (-90 + i * 90 - x) * e; c.y = y + (-560 - i * 8 - y) * e; c.alpha = 0.7 + 0.3 * e; }, 0.4); });
    ctx.time.after(1.9, () => this.result(r));
  }
  private result(r: ReturnType<typeof close>): void {
    const { s, ctx, L } = this, all = !r.left.length, names = r.left.slice(0, 3); s.open((shut) => {
      const h = all ? 600 : 470 + names.length * 44; s.plate('card', 0, 60, 640, h, 50); const top = 60 + h / 2; s.print(0, top - 60, this.text('date', this.day + 1), 44, INK, 51, 560); if (all) { const c = s.pic('chime', 0, top - 180, 51, 1.15); void s.run(3, (q) => { if (c.alive) c.angle = 9 * Math.sin(q * 9) * (1 - q); }); hear(ctx, 'chime', { volume: 0.5, rate: 1 }); s.text(0, top - 286, this.text('full'), 34, INK, 51, { width: 560, max: 2 }); if (r.first) s.text(0, top - 340, this.text('chimed'), 27, '#5f6a7c', 51, { width: 560, max: 1 }); }
      else { names.forEach((u, i) => s.text(0, top - 130 - i * 48, this.text('miss', WHO[u][L]), 30, INK, 51, { width: 580, max: 1 })); s.text(0, top - 150 - names.length * 48, this.text('pond'), 27, '#5f6a7c', 51, { width: 560, max: 2 }); } const y = 60 - h / 2 + 170; s.pic('i-coin', -170, y, 51, 0.8); s.print(36, y, this.text('earned', r.pay, worth(this.day)), 34, INK, 51, 340);
      const on = (): void => { shut(); if (r.bought) this.buy(r.bought, () => this.leave()); else if (r.newest) this.leave(); else ctx.goto('days'); }; if (all) s.button(0, 60 - h / 2 + 76, 340, 96, r.newest ? this.text('next') : this.text('toDays'), 51, 'next', on, { look: 'primary', first: true, size: 36 }); else { s.button(150, 60 - h / 2 + 76, 270, 96, r.newest ? this.text('next') : this.text('toDays'), 51, 'next', on, { look: 'primary', first: true, size: 32 }); s.button(-150, 60 - h / 2 + 76, 270, 96, this.text('once'), 51, 'once', () => { if (r.newest) { this.k.day--; } keep(ctx, this.k); ctx.goto('town', this.day); }, { size: 27 }); }
    });
  }
  private leave(): void { const { ctx, k } = this; if (k.day >= DAYS.length) ctx.goto(k.ended ? 'days' : 'end'); else ctx.goto('town', k.day); }
  /** What the town paid for together. */
  private buy(id: string, then: () => void): void { const { s, k, ctx } = this, short = -purse(k); hear(ctx, 'build', { volume: 0.5 }); s.open((shut) => { s.plate('card', 0, 60, 640, 640, 50); s.text(0, 330, this.text('bought'), 29, '#5f6a7c', 51, { width: 560, max: 2 }); s.pic(id.startsWith('bucket') ? 'bucket' : id, 0, 190, 51, id === 'bridge' ? 1.5 : 1.4); s.print(0, 40, this.text('b_' + id), 42, INK, 51, 580); s.text(0, -50, this.text('b_' + id + '2'), 30, INK, 51, { width: 560, max: 3 }); if (short > 0) s.text(0, -122, this.text('lent', short), 26, '#5f6a7c', 51, { width: 560, max: 1 }); s.button(0, -194, 340, 96, this.text('ok'), 51, 'ok', () => { shut(); then(); }, { look: 'primary', first: true, size: 36 }); }); }
  /** A door opens for the first time. */
  private open(u: number): void { const { s } = this, r = USES[u]; s.open((shut) => { s.plate('card', 0, 40, 640, 640, 50); s.text(0, 326, this.text('new'), 29, '#5f6a7c', 51, { width: 560 }); s.pic(`h${u}-1`, 0, 184, 51, 1.3); s.print(0, 62, USE[u][this.L], 46, INK, 51, 580); s.pic('i-pail', -150, -10, 51, 0.9); s.print(-104, -9, String(r.need), 42, INK, 51, 50); s.print(70, -9, r.hi > 900 ? r.lo + '°+' : `${r.lo}–${r.hi}°`, 46, INK, 51, 260); s.text(0, -88, this.text(r.hi > 900 || u < 5 ? 'after' : 'narrow', r.after), 28, INK, 51, { width: 570, max: 2 }); s.button(0, -198, 340, 96, this.text('ok'), 51, 'ok', shut, { look: 'primary', first: true, back: true, size: 36 }); }); }
  private slate(): void {
    if (this.busy) return; const { s, L } = this; hear(this.ctx, 'paper', { volume: 0.5 }); s.open((shut) => { const veil = s.box(0, 0, 2200, 2400, '#2a4038', 49); veil.alpha = 0.97; s.print(0, 560, this.text('slate'), 48, CREAM, 50, 620); let t = Array<number>(DAYS[this.day].buckets).fill(95); this.moves.forEach((m, i) => { const y = 462 - i * 88, from = m.pick.map((q) => t[q]), mix = together(from, DAYS[this.day].loss), now = mix - USES[m.slip].after; t = t.map((v, q) => (m.pick.includes(q) ? now : v)); s.button(0, y, 668, 78, '', 50, 'line' + i, () => { shut(); this.moves = this.moves.slice(0, i); this.rest(); }, { quiet: true }).push(s.text(-316, y + 3, USE[m.slip][L], 28, INK, 51, { width: 190, align: 'left', max: 1 }).actor, s.print(0, y + 3, from.join('+'), 28, INK, 51, 210), s.print(166, y + 3, '→ ' + mix + '°', 28, INK, 51, 110), s.print(268, y + 3, '→ ' + now + '°', 28, '#8a4a22', 51, 100)); }); if (!this.moves.length) s.text(0, 440, this.text('empty'), 30, CREAM, 50);
      const y = 440 - this.moves.length * 88; if (this.left.length) { s.text(0, y, this.text('left'), 28, '#cfe0c8', 50); this.left.forEach((u, i) => { const x = i % 2 ? 172 : -172, yy = y - 58 - Math.floor(i / 2) * 58; s.plate('slip', x, yy, 330, 52, 50); s.print(x - 74, yy, USE[u][L], 27, INK, 51, 164); s.print(x + 62, yy, USES[u].hi > 900 ? USES[u].lo + '°+' : `${USES[u].lo}–${USES[u].hi}`, 27, INK, 51, 96); s.print(x + 128, yy, '×' + USES[u].need, 27, INK, 51, 44); }); } s.button(0, -574, 340, 92, this.text('close'), 51, 'close', shut, { look: 'primary', first: true, back: true, size: 34 }); });
  }
  pause(): void { if (this.busy || this.over) return; const { s, ctx } = this; s.open((shut) => { const v = s.box(0, 0, 2200, 2400, '#141f3a', 49); v.alpha = 0.6; s.plate('card', 0, 40, 580, 560, 50); s.print(0, 252, this.text('menu'), 44, INK, 51, 520); s.button(0, 130, 440, 102, this.text('back'), 51, 'close', shut, { look: 'primary', first: true, back: true, size: 36 }); s.button(0, 8, 440, 92, this.text('days'), 51, 'days', () => ctx.goto('days'), { icon: 'i-days', size: 32 }); s.button(0, -104, 440, 92, this.text('leave'), 51, 'leave', () => ctx.goto('title'), { size: 32 }); }); }

  // ───────── Lines ─────────

  private quietLine(): void { this.note.kill(); this.lineFor = 0; }
  private line(who: string | null, text: string, secs: number): void { const { s } = this, outer = s.sheet; this.note.kill(); s.sheet = this.note = new Sheet(); this.lineFor = secs; s.plate('chip', 0, LINE, 706, 74, 15); if (who) { s.plate('card', -302, LINE + 8, 92, 92, 15.1); s.pic('p-' + who, -302, LINE + 10, 15.2, 0.44); } s.text(who ? 50 : 0, LINE, text, 28, CREAM, 16, { width: who ? 580 : 670, max: 2 }); s.sheet = outer; }

  // ───────── Every frame ─────────

  private puff(x: number, y: number, z: number, wait = 0): void { const a = this.s.pic('steam' + (this.puffs.length % 4), x, y, 6, z); a.alpha = 0; this.puffs.push({ a: a, t: -wait, span: 2.6, x: x, y: y, z: z }); }
  private tick(dt: number): void {
    const { ctx, s } = this, inp = ctx.input, p = inp.pointer, time = ctx.time.now, live = !this.busy && !this.over && s.depth === 0 && s.calm <= 0; if (this.lineFor > 0 && this.lineFor < 900) { this.lineFor -= dt; if (this.lineFor <= 0) this.quietLine(); }
    if (live) { for (let i = 0; i < this.pails.length; i++) if (inp.pressed('b' + (i + 1))) this.toggle(i); if (inp.pressed('undo')) this.undo(); else if (inp.pressed('back')) this.pause(); else if (inp.pressed('board') && (this.k.day >= 6 || this.day >= 6)) this.slate(); else if (inp.pressed('night') && this.moves.length) this.night(); }
    // Finger or mouse: a tap chooses, a drag carries all that is chosen.
    if (live && p.pressed && s.calm <= 0) { const i = this.pails.findIndex((q) => Math.abs(p.x - q.x) < 56 * this.z + 2 && Math.abs(p.y - q.y - 6) < 74); if (i >= 0) this.grab = { i: i, x: p.x, y: p.y, dx: 0, dy: 0, far: false }; }
    const g = this.grab; if (g && live) { g.dx = p.x - g.x; g.dy = p.y - g.y; if (!g.far && Math.hypot(g.dx, g.dy) > 22) { g.far = true; if (!this.sel.includes(g.i)) this.toggle(g.i); } if (!p.down) { this.grab = null; if (!g.far) this.toggle(g.i); else { const u = HOUSE.findIndex(([x, y], n) => USES[n].from <= this.day + 1 && Math.abs(p.x - x) < 130 && Math.abs(p.y - y) < 68); if (u >= 0) this.door(u); } } }
    this.pails.forEach((q, i) => { const on = this.sel.includes(i); if (!this.busy && !this.over) { const drag = g && g.far && on, tx = q.hx + (drag ? g.dx : 0), ty = ROW + (on ? UP : 0) + (drag ? g.dy : 0), f = drag ? 1 : Math.min(1, dt * 12); q.x += (tx - q.x) * f; q.y += (ty - q.y) * f; q.up = 1; } const z = q.up; q.base.x = q.x; q.base.y = q.y; q.base.scaleX = q.base.scaleY = z; q.pool.x = q.x; q.pool.y = q.y + 22 * this.z * z; q.pool.scaleX = q.pool.scaleY = z;
      // Steam: three breaths, one after another, higher and thicker the hotter the water is.
      const w = clamp((q.t - 24) / 71, 0, 1); q.steam.forEach((a, n) => { const ph = (time * (0.16 + 0.05 * w) + n / 3 + i * 0.17) % 1, r = Math.sin(ph * Math.PI); a.x = q.x + Math.sin(time * 0.5 + n * 2 + i) * 8 * z + (n - 1) * 13 * z; a.y = q.y + (34 + (26 + 78 * w) * ph + 46 * w) * z; a.alpha = r * (0.1 + 0.85 * w); a.scaleX = (0.5 + 0.5 * w + 0.22 * ph) * z; a.scaleY = (0.3 + 0.75 * w + 0.2 * ph) * z; }); });
    this.puffs = this.puffs.filter((q) => { q.t += dt; if (q.t < 0) return true; const e = q.t / q.span; if (e >= 1 || !q.a.alive) { if (q.a.alive) q.a.kill(); return false; } q.a.alpha = Math.sin(e * Math.PI) * 0.95; q.a.y = q.y + 90 * easeOut(e); q.a.x = q.x + Math.sin(time + q.x) * 6; return true; });
    // Whoever has been served keeps a warm house.
    this.houses.forEach((h, i) => { const to = this.windows[i] ?? 0; h.lit.alpha += clamp(to - h.lit.alpha, -dt * 2, dt * 1.1); }); if (Math.floor(time * 0.9) !== Math.floor((time - dt) * 0.9)) { const l = this.windows.map((w, i) => (w ? i : -1)).filter((i) => i >= 0); if (l.length) { const i = l[Math.floor(time * 0.9) % l.length]; this.puff(HOUSE[i][0] + (i % 2 ? 40 : -40), HOUSE[i][1] + 72, 0.4); } }
    this.flakes.forEach((a, i) => { const m = weather(this.day); a.y -= dt * (m < 2 ? 34 : m === 5 ? 26 : 46 + (i % 5) * 9); a.x += Math.sin(time * 0.5 + i) * dt * 16 - dt * (m === 4 ? 20 : 5); if (m < 2 || m === 5) a.angle += dt * 22; if (a.y < -FULLH / 2) a.y += FULLH; if (a.x < -FULLW / 2) a.x += FULLW; });
    if (!this.over) this.carp.forEach((c, i) => { c.x += dt * (9 + i * 4) * 1; if (c.x > 420) c.x = -420; }); const hot = Math.max(0, ...this.pails.map((q) => q.t)); this.bubble.volume = this.over ? 0 : clamp((hot - 60) / 35, 0, 1) * 0.1;
    // The pointing hand on the very first day.
    let at: [number, number] | null = null; if (live && this.day === 0 && this.k.day === 0) { const need = [2, 2, 3][this.step] ?? 0, u = [0, 1, 2][this.step]; if (need && this.sel.length < need) { const want = this.step === 2 ? this.pails.findIndex((_q, i) => !this.sel.includes(i)) : this.pails.findIndex((q, i) => !this.sel.includes(i) && (this.step === 1 ? q.t < 90 : q.t > 90)); if (want >= 0) at = [this.pails[want].hx + 16, ROW - 66]; } else if (need && this.sel.length === need) at = [HOUSE[u][0] + 40, HOUSE[u][1] - 20]; } this.finger.visible = !!at; if (at) { this.finger.x = at[0]; this.finger.y = at[1] - 8 * (0.5 + 0.5 * Math.sin(time * 2.2)); }
  }
}
export function townScene(ctx: Ctx, data?: unknown): void { const k = kept(ctx), day = typeof data === 'number' ? data : k.now ? k.now.day : Math.min(29, k.day); new Town(ctx, clamp(day, 0, 29)).start(); }
void H; void WIDE;
