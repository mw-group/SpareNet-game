// The pans, one day after another: morning word, sun or rain at noon, gates, white salt, evening.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { clear, CREAM, FULLH, GATE, H, INK, PLACE, pour, ROSE, SALT, waterName } from './art';
import { clamp, easeBoth, Sheet, Stage } from './kit';
import { awayPage, cartPage, endPage, menuPage, seasonPage, shopPage, yearPage } from './pages';
import { clean, CROP, DAYS, dump, GOOD, grade, HIGH, LOW, PANS, SHORT, TILE, TOFUPAY, YEAR, type Told } from './rules';
import { hear } from './sounds';
import { away, dayOf, gather, keep, kept, night, noon, roofs, seasonOf, yearOf, type Kept } from './store';
import { DRY, GRANNY, RAINY, say, SEASONS, TOFU, W } from './words';

/** Seconds of a day that is watched, and of a day that is hurried through. */
const SLOW = 14, QUICK = 1.3, NOON = 0.46, SALTY = PLACE[6], BASKET = { x: 545, y: -168 };

export class Pans {
  s!: Stage; L = 0; k: Kept; t = 0; quick = false;
  /** Time stands while something is shown for the first time. */
  hold = ''; private raking = 0; private pulling = false; private auto = false; private lastY = 0; private chosen = -1; private told: Told | null = null; private lastMark = false; private signature = '';
  private water: [Actor, Actor][] = []; private side: number[] = []; private gates: [Actor, Actor][] = []; private roof: Actor[] = []; private shut = 0; private hud = new Sheet(); private tune = new Sheet(); private hintSheet = new Sheet(); private hint = ''; private hintFor = 0;
  private heaps: Actor[] = []; private dusk!: Actor; private rainy = 0; private drops: Actor[] = []; private clouds: Actor[] = []; private rakePic!: Actor; private groove!: Actor; private lamp: Actor[] = []; private barn: Actor | null = null; private shrimps: Actor[] = []; private egret!: Actor; private finger!: Actor; private busy = false; private ptr = -1; private loops: Record<string, Loop> = {}; private queue: number[] = []; private grew = 0; private drag: { i: number; y: number; from: number; moved: boolean } | null = null;

  constructor(readonly ctx: Ctx) { this.k = kept(ctx); }
  text(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  save(): void { keep(this.ctx, this.k); }
  private once(key: string): boolean { if (this.k.shown.includes(key)) return false; this.k.shown.push(key); return true; }
  private has(key: string): boolean { return this.k.shown.includes(key); }

  start(): void {
    const { ctx, k } = this, s = this.s = new Stage(ctx); this.L = s.lang; s.menu = false; ctx.platform.mayLeave(true); clear(ctx, 'land', 'dusk'); ctx.audio.music(null, { fade: 1 });
    const gone = away(k, Date.now()); this.t = k.noon ? 0.6 : 0.04; s.pic('land', 0, 0, 0);
    PLACE.forEach((r, i) => { pour(ctx, i, 0, this.look(i)); pour(ctx, i, 1, this.look(i)); const a = [0, 1].map((q) => s.sheet.add(ctx.world.spawn({ x: r.x, y: r.y, image: waterName(i, q), size: { width: r.w, height: r.h }, layer: 2 + q * 0.1 }))) as [Actor, Actor]; a[1].alpha = 0; this.water.push(a); this.side.push(0); });
    GATE.forEach((g) => { const a: [Actor, Actor] = [s.pic('gate0', g.x, g.y, 3), s.pic('gate1', g.x, g.y, 3)]; a[1].visible = false; this.gates.push(a); });
    for (let i = 0; i < 4; i++) { const a = s.pic('shrimp', PLACE[5].x + (i % 2 ? 26 : -30), PLACE[5].y + 70 - i * 48, 2.4); a.alpha = 0.8; a.angle = i * 70; this.shrimps.push(a); }
    PLACE.forEach((r, i) => { const a = s.pic('roof' + i, r.x, r.y, 5); a.visible = false; this.roof.push(a); });
    s.pic('hut', -560, -186, 3, 0.86); this.things(); this.egret = s.pic('egret', -196, -192, 3, 0.8); s.pic('basket', BASKET.x, BASKET.y - 14, 3, 0.9);
    for (let i = 0; i < 3; i++) { const a = s.pic('heap' + i, BASKET.x + (i - 1) * 40, BASKET.y + 14, 3.2 + i * 0.01, 0.5); a.visible = false; this.heaps.push(a); }
    this.groove = s.pic('groove', SALTY.x, SALTY.y, 2.6); this.groove.scaleX *= 0.96; this.groove.scaleY *= 1.08; this.groove.alpha = 0; this.rakePic = s.pic('rake', 410, -182, 6, 0.42); this.rakeTo(false);
    for (let i = 0; i < 3; i++) { const a = s.pic('cloud', 0, 0, 4); a.alpha = 0.3; this.clouds.push(a); } this.dusk = s.pic('dusk', 0, 0, 8); this.dusk.alpha = 0; const full = ctx.screen.full; this.dusk.scaleX *= Math.max(1, full.width / 1700); this.dusk.scaleY *= Math.max(1, full.height / FULLH);
    for (let i = 0; i < 70; i++) { const a = s.box(((i * 197) % 1700) - 850, ((i * 89) % 960) - 480, 3, 28 + (i % 4) * 5, '#eef5f5', 7); a.angle = 14; a.alpha = 0; this.drops.push(a); }
    this.finger = s.pic('point', 0, 0, 30, 0.9); this.finger.visible = false;
    this.loops = { sea: ctx.audio.loop('sea', { volume: 0.16 }), wind: ctx.audio.loop('wind', { volume: 0.05 }), rain: ctx.audio.loop('rain', { volume: 0 }) };
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.1)) }); this.piles(); if (k.cover) this.shut = 1; this.save(); ctx.platform.event('level_start', { day: k.day });
    if (gone) { this.busy = true; awayPage(this, gone.days, gone.kg, () => { this.busy = false; this.morning(); }); } else this.morning(); this.draw(true);
  }
  private look(i: number, bare = false): Parameters<typeof pour>[3] { const { f, day } = this.k, p = f.pans[i]; return { w: p.w, d: p.d, salt: i === 6 && !bare ? f.salt : 0, black: i >= PANS - f.black, seed: i + (day % 11) * 0.09 }; }
  /** What was bought stands along the path. */
  things(): void {
    const { s, k } = this, had = this.lamp; for (const a of had) a.kill(); this.lamp = []; this.barn?.kill(); this.barn = null; if (k.tofu) this.lamp.push(s.pic('tofu', -345, -186, 3, 0.86)); if (k.store) this.barn = s.pic('barn' + (k.kg < 8 ? 1 : k.kg < 24 ? 2 : 3), 30, -190, 3, 0.72);
    if (k.lamp) { const g = s.pic('lampglow', 226, -110, 8.2), on = s.pic('lamp1', 226, -166, 8.3, 0.8); g.alpha = on.alpha = 0; this.lamp.push(s.pic('lamp0', 226, -166, 3, 0.8), g, on); }
  }
  private piles(): void { this.heaps.forEach((a, i) => { const kg = this.k.basket[i], z = 0.32 + Math.min(1, kg / 1.4) * 0.42; a.visible = kg > 0.01; a.scaleX = a.scaleY = z / 0.5; }); }

  // ───────── The day ─────────

  /** What the morning brings: pages first, then the word of the knee, then what is new. */
  morning(): void {
    const { k } = this; if (this.busy) return; if (k.todo.length) { this.quick = false; this.page(); return; } if (k.noon) { this.teach(); this.draw(true); return; }
    const d = dayOf(k); if (k.granny && d.says) k.cover = true; if (this.quick && d.says && !k.granny && k.day >= 3) this.quick = false; this.teach(); this.draw(true);
  }
  private page(): void {
    const { k, ctx } = this, p = k.todo[0]; this.busy = true; this.choose(-1); const done = (): void => { k.todo.shift(); this.save(); this.busy = false; ctx.audio.music(null, { fade: 1.5 }); if (p === 'year' || p === 'end') { for (let i = 0; i < PANS; i++) this.queue.push(i); this.things(); } this.piles(); this.morning(); };
    this.draw(true); if (p === 'cart') cartPage(this, done); else if (p === 'season') { ctx.platform.event('level_end', { day: k.day }); seasonPage(this, done); } else if (p === 'year') yearPage(this, done); else endPage(this, done);
  }
  /** One new thing at a time, when it is needed for the first time. */
  private teach(): void {
    const { k } = this, y = yearOf(k), rainToday = dayOf(k).says && !k.noon; this.hold = '';
    if (!this.has('rake')) { this.hold = 'rake'; this.tell('h_rake', 999); return; }
    if (k.day >= 7 && !this.has('gate')) { this.hold = 'gate'; this.tell('h_gate', 999); return; }
    if (k.day >= 3 && rainToday && !this.has('roof') && !k.cover) { this.hold = 'roof'; this.tell('h_roof', 999); return; }
    if (k.f.bitter >= 1.5 && k.day > 9 && !this.has('dump')) { this.hold = 'dump'; this.tell('h_bitter', 999); return; }
    if (k.money >= TILE && this.once('shop')) { this.tell('h_shop', 9); return; }
    if (y >= 1 && this.once('all')) { k.granny = true; this.tell('h_all', 8); return; } if (y >= 1 && this.has('all') && this.once('granny')) { this.tell('h_granny', 8); return; }
    if (k.ended && this.once('stay')) this.tell('stay', 8);
  }
  private sun(): void {
    const { k, ctx } = this, d = dayOf(k), covered = k.cover, before = k.f.bitter, told = this.told = noon(k); this.grew = told.grown; this.gates.forEach((g, i) => { const on = told.through[i] > 0; g[0].visible = !on; g[1].visible = on; }); if (told.through.some((v) => v > 0)) hear(ctx, 'gate', { volume: this.quick ? 0.12 : 0.3 });
    for (let i = 0; i < PANS; i++) this.queue.push(i); if (told.grown > 0.01) hear(ctx, 'crackle', { volume: this.quick ? 0.08 : 0.2 });
    if (told.lost > 0.02) this.tell('n_lost', 5, told.lost.toFixed(2)); else if (covered && !k.granny) this.words(GRANNY[d.rain ? 'caught' : 'nothing'][this.L], 5); else if (d.rain && !covered && this.has('roof') && !k.granny) this.words(GRANNY.open[this.L], 5);
    if (this.quick && ((k.f.salt >= CROP && k.f.salt - told.grown < CROP) || (before < 1.4 && k.f.bitter >= 1.4))) this.quick = false; this.save(); this.teachLater(); this.draw(true);
  }
  private teachLater(): void { if (this.k.f.bitter >= 1.5 && !this.has('dump') && this.k.day > 9 && !this.hold) { this.quick = false; this.hold = 'dump'; this.tell('h_bitter', 999); } }
  private evening(): void { const { k } = this; night(k); this.t = 0; this.save(); for (const g of this.gates) { g[0].visible = true; g[1].visible = false; } this.morning(); }

  // ───────── What the hand does ─────────

  private rakeTo(over: boolean, x = 0, y = 0): void { const a = this.rakePic, z = over ? 1 / 0.42 : 1; a.scaleX = a.scaleY = z; a.x = over ? x : 412; a.y = over ? y : -186; a.layer = over ? 6 : 3.1; }
  /** Begins to rake; a tap finishes by itself, a drag follows the finger. */
  pull(auto: boolean): void {
    const { k, ctx } = this; if (this.busy || this.pulling) return; if (k.f.salt < 0.1) { hear(ctx, 'nope', { volume: 0.3 }); this.tell('n_little', 3, k.f.salt.toFixed(2)); return; }
    this.choose(-1); this.pulling = true; this.auto = auto; if (this.queue.includes(6)) this.queue = this.queue.filter((i) => i !== 6); if (this.raking === 0) this.repaint(6, true, 0); hear(ctx, 'rake', { volume: 0.5 });
  }
  private raked(): void {
    const { k, ctx } = this, c = gather(k); this.pulling = false; this.raking = 0; this.rakeTo(false); if (!c) return; hear(ctx, 'heap', { volume: 0.5 }); this.once('rake'); void this.s.run(1.6, (q) => { this.groove.alpha = 0.8 * (1 - q); }); this.piles(); const a = this.s.pic('heap' + c.grade, SALTY.x, SALTY.y - 60, 9, 0.6), x = a.x, y = a.y; void this.s.run(0.7, (q) => { const e = easeBoth(q); a.x = x + (BASKET.x - x) * e; a.y = y + (BASKET.y - y) * e + 50 * Math.sin(q * Math.PI); }).then(() => a.kill());
    if (this.hold === 'rake') { this.hold = ''; this.tell('h_law', 8); } else this.tell('n_raked', 4, c.kg.toFixed(2), this.text('g' + c.grade)); this.save(); this.draw(true);
  }
  cover(): void {
    const { k, ctx } = this; if (this.busy || !this.has('roof') && this.hold !== 'roof') return; if (k.noon) { this.tell('n_late', 3); return; } k.cover = !k.cover; hear(ctx, 'roof', { volume: 0.5 }); if (this.hold === 'roof') { this.once('roof'); this.hold = ''; this.quiet(); } this.save(); this.draw(true);
  }
  pourOut(): void {
    const { k, ctx, s } = this; if (this.busy || !this.has('dump') && this.hold !== 'dump') return; if (k.f.bitter < 0.6) { hear(ctx, 'nope', { volume: 0.3 }); this.tell('n_nodump', 3); return; }
    if (k.f.salt >= 0.02) { this.pull(true); this.after = () => this.pourOut(); return; }
    this.busy = true; hear(ctx, 'drain', { volume: 0.6 }); this.once('dump'); this.hold = ''; dump(k.f); k.dumps++; const plug = s.pic('plug', SALTY.x + 48, SALTY.y - 84, 2.8); void s.run(0.8, (q) => { plug.y = SALTY.y - 84 + 26 * easeBoth(q); plug.alpha = 1 - q * 0.6; }).then(() => { plug.kill(); this.busy = false; });
    this.repaint(6, true, 1.4); if (k.tofu) { if (!k.ended) k.money += TOFUPAY; k.season.money += TOFUPAY; k.year.money += TOFUPAY; hear(ctx, 'coins', { volume: 0.4 }); this.words(this.text('n_tofu', TOFUPAY) + ' ' + TOFU[k.dumps % 3][this.L], 6); } else this.tell('n_dumped', 5); this.save(); this.draw(true);
  }
  private after: (() => void) | null = null;
  /** Which tags may be moved: the sixth in the first year, all of them later. */
  open(i: number): boolean { return this.has('rake') && (i === 5 || yearOf(this.k) >= 1); }
  turn(i: number, by: number): void {
    const { k, ctx } = this, f = k.f, v = clamp(Math.round((f.gates[i] + by) * 2) / 2, LOW[i], HIGH[i]); if (v === f.gates[i]) { hear(ctx, 'nope', { volume: 0.3 }); this.tell('n_end', 3); return; } f.gates[i] = v; hear(ctx, 'tick', { volume: 0.4 });
    if (this.hold === 'gate' && f.gates[5] >= 21.5) { this.hold = ''; this.once('gate'); this.tell('h_wait', 8); } this.save(); this.draw(true);
  }
  choose(i: number): void {
    const { s } = this, outer = s.sheet; this.tune.kill(); this.tune = new Sheet(); this.chosen = i; s.steer = i >= 0; if (i < 0) { this.draw(true); return; } if (!this.open(i)) { this.chosen = -1; s.steer = false; hear(this.ctx, 'nope', { volume: 0.3 }); this.tell('n_locked', 4); return; }
    hear(this.ctx, 'tick', { volume: 0.4 }); s.sheet = this.tune; const x = clamp(GATE[i].x, -470, 470), y = -108; const face = s.plate('card', x, y, 330, 104, 12); face.onTap(() => undefined); s.button(x - 116, y, 84, 84, '', 13, 'down', () => this.turn(i, -0.5), { icon: 'i-down', quiet: true }); s.button(x + 116, y, 84, 84, '', 13, 'up', () => this.turn(i, 0.5), { icon: 'i-up', quiet: true }); s.sheet = outer; this.draw(true);
  }
  hurry(): void { if (this.busy) return; if (this.hold === 'rake') { this.tell('h_rake', 999); return; } if (this.hold) { this.once(this.hold); this.hold = ''; this.quiet(); } this.quick = !this.quick; this.choose(-1); this.draw(true); }
  shop(): void { if (this.busy) return; this.quick = false; this.busy = true; this.choose(-1); const black = this.k.f.black; shopPage(this, () => { this.busy = false; this.k.f.roof = roofs(this.k); this.things(); if (this.k.f.black !== black) { for (let i = 0; i < PANS; i++) this.queue.push(i); if (this.once('black')) this.tell('h_black', 8); } this.save(); this.draw(true); }); }

  // ───────── Lines ─────────

  tell(key: string, secs: number, ...v: (string | number)[]): void { this.words(this.text(key, ...v), secs); }
  private quiet(): void { this.hintSheet.kill(); this.hint = ''; }
  words(line: string, secs: number): void { const { s } = this, outer = s.sheet; this.hintFor = secs; if (line === this.hint) return; this.hintSheet.kill(); this.hint = line; s.sheet = this.hintSheet = new Sheet(); s.plate('chip', 0, 246, 1080, 58, 21); s.text(0, 246, line, 29, CREAM, 22, { width: 1040, max: 1 }); s.sheet = outer; }

  // ───────── Drawing ─────────

  private repaint(i: number, bare: boolean, span: number): void {
    const w = this.water[i], to = 1 - this.side[i]; pour(this.ctx, i, to, this.look(i, bare)); this.side[i] = to; const top = w[1]; if (to === 1) { top.alpha = 0; if (span) void this.s.run(span, (q) => { if (this.side[i] === 1) top.alpha = easeBoth(q); }); } else { w[0].alpha = 1; if (span) void this.s.run(span, (q) => { if (this.side[i] === 0) top.alpha = 1 - easeBoth(q); }); }
  }
  /** Date, money, the word of the morning, tags and buttons; drawn anew only when something changed. */
  draw(force = false): void {
    const { k, s, L } = this, d = dayOf(k), f = k.f, y = yearOf(k), sign = [k.day, k.money, k.cover, k.noon, this.quick, this.hold, f.gates.join(), f.salt.toFixed(2), f.bitter.toFixed(1), this.chosen, k.granny, this.busy].join('|'); if (!force || sign === this.signature) return; this.signature = sign; const at = s.where(), outer = s.sheet; this.hud.kill(); s.sheet = this.hud = new Sheet();
    s.plate('chip', -470, 316, 330, 62, 20); s.print(-470, 316, this.text(k.ended ? 'after' : 'date', y + 1, SEASONS[seasonOf(k)][L], (k.day % DAYS) + 1), 28, CREAM, 21, 310); if (this.has('shop') || k.money) { s.plate('chip', -234, 316, 122, 62, 20); s.pic('i-coin', -270, 316, 21, 0.62); s.print(-214, 316, String(k.money), 30, CREAM, 21, 70); }
    if (this.has('rake')) { const line = (d.says ? RAINY : DRY)[seasonOf(k)][(k.day * 5 + y) % 6][L]; s.plate('card', 181, 316, 690, 72, 20); s.pic(d.says ? 'i-rain' : 'i-sun', -128, 316, 21, 0.8); s.text(210, 316, line, 27, INK, 21, { width: 590, max: 2 }); }
    s.button(584, 316, 78, 72, '', 20, 'menu', () => this.pause(), { icon: 'i-menu' });
    PLACE.forEach((r, i) => { const x = r.x, ty = r.y + r.h / 2 - 30; s.plate('chip', x, ty, 104, 46, 6); s.print(x, ty + 1, (f.pans[i].d > 26.5 ? '26+' : f.pans[i].d.toFixed(i < 6 && f.pans[i].d < 10 ? 1 : 0)) + '°', 30, CREAM, 6.2, 96); if (i === 6 && this.has('rake')) { s.plate('chip', x, r.y - r.h / 2 + 28, 144, 44, 6); s.print(x, r.y - r.h / 2 + 29, this.text('kg', f.salt.toFixed(2)), 27, SALT, 6.2, 130); } });
    GATE.forEach((g, i) => { const on = this.open(i), here = this.chosen === i, x = here ? clamp(g.x, -470, 470) : g.x, ty = here ? -108 : -100, plate = s.plate(here || (this.hold === 'gate' && i === 5) ? 'tagon' : 'tag', x, ty, here ? 136 : 92, here ? 76 : 58, here ? 14 : 7), word = s.print(x, ty + 1, f.gates[i].toFixed(1) + '°', here ? 40 : 30, on ? INK : '#7d6a50', here ? 14.2 : 7.2, here ? 126 : 86); if (!here && this.has('rake')) { s.press([plate, word], 92, 58, 'tag' + (i + 1), () => { if (!this.drag?.moved) this.choose(i); }, { quiet: true }); } });
    if (this.has('dump') || this.hold === 'dump') { const b = f.bitter, w = b >= 1.6 ? 'bitter' : b >= 1.2 ? 'edge' : 'sweet'; s.plate('chip', 573, -82, 132, 44, 6); s.print(573, -81, this.text(w), 27, b >= 1.6 ? '#ffb7a2' : b >= 1.2 ? '#ffe0a0' : CREAM, 6.2, 124); }
    const by = -312, bh = 84; if (this.has('shop')) s.button(-540, by, 184, bh, this.text('shop'), 20, 'shop', () => this.shop(), { icon: 'i-shop', size: 30 }); if (k.granny || this.has('granny')) s.button(-342, by, 196, bh, this.text('granny'), 20, 'granny', () => { k.granny = !k.granny; if (k.granny && d.says && !k.noon) k.cover = true; this.save(); this.draw(true); }, { icon: 'i-granny', size: 28, look: k.granny ? 'on' : 'dull' });
    if (this.has('dump') || this.hold === 'dump') s.button(-96, by, 210, bh, this.text('dump'), 20, 'dump', () => this.pourOut(), { icon: 'i-pour', size: 29, look: this.hold === 'dump' || f.bitter >= 1.4 ? 'primary' : undefined }); if (this.has('roof') || this.hold === 'roof') s.button(126, by, 214, bh, this.text(k.cover ? 'unroof' : 'roof'), 20, 'roof', () => this.cover(), { icon: 'i-roof', size: 29, look: k.cover ? 'on' : this.hold === 'roof' || (d.says && !k.noon) ? 'primary' : undefined });
    const g = grade(clean(f)); if (f.salt >= 0.1) { const b = s.button(346, by, 206, bh, '', 20, 'rake', () => this.pull(true), { look: f.salt >= CROP || this.hold === 'rake' ? 'primary' : undefined }); b.push(s.pic('heap' + g, 284, by + 4, 21, 0.52), s.print(378, by + 3, this.text('rake'), 29, INK, 21, 132)); } if (this.has('rake')) s.button(550, by, 176, bh, this.text(this.quick ? 'slow' : 'fast'), 20, 'fast', () => this.hurry(), { icon: this.quick ? 'i-play' : 'i-fast', size: 29, look: this.quick ? 'on' : undefined, first: true });
    s.sheet = outer; if (at) s.focus(at); this.point();
  }
  private point(): void { const at: Record<string, [number, number]> = { gate: [GATE[5].x + 16, -150], roof: [150, -262], dump: [-70, -262] }, p = at[this.hold]; this.finger.visible = !this.busy && (!!p || this.hold === 'rake') && this.chosen < 0; if (p) { this.finger.x = p[0]; this.finger.y = p[1]; this.finger.angle = this.hold === 'gate' ? 0 : 180; } }
  pause(): void { if (this.busy) return; this.busy = true; menuPage(this, () => { this.busy = false; this.draw(true); }); }

  private tick(dt: number): void {
    const { ctx, k, s } = this, inp = ctx.input, p = inp.pointer, d = dayOf(k), live = !this.busy && s.depth === 0;
    if (this.hintFor > 0) { this.hintFor -= dt; if (this.hintFor <= 0) this.quiet(); }
    // Keys and pad.
    if (live) {
      const marked = this.lastMark; if (this.chosen >= 0) { const st = inp.stick('walk'), way = Math.abs(st.y) > 0.6 ? Math.sign(st.y) : 0, side = Math.abs(st.x) > 0.6 ? Math.sign(st.x) : 0, code = way * 3 + side; if (code !== this.ptr && this.ptr !== -1) { if (way) this.turn(this.chosen, way * 0.5); else if (side) { let i = this.chosen + side; while (i >= 0 && i < 6 && !this.open(i)) i += side; if (i >= 0 && i < 6) this.choose(i); } } this.ptr = code; if (inp.pressed('use') || inp.pressed('try') || inp.pressed('back')) this.choose(-1); }
      else { this.ptr = -2; if (inp.pressed('back')) this.pause(); else if (inp.pressed('use') && !marked) this.hurry(); }
      for (let i = 0; i < 6; i++) if (inp.pressed('p' + (i + 1)) && this.has('rake')) this.choose(this.chosen === i ? -1 : i); if (inp.pressed('p7')) this.tell('grew', 4, k.f.salt.toFixed(2)); if (inp.pressed('roof')) this.cover(); if (inp.pressed('rake')) this.pull(true); if (inp.pressed('dump')) this.pourOut(); if (inp.pressed('next') || inp.pressed('wheel')) this.hurry(); if (inp.pressed('shop') && this.has('shop')) this.shop();
    }
    this.lastMark = !!s.marked;
    // A tag can be dragged up and down as well.
    if (live && p.pressed) { const i = GATE.findIndex((g) => Math.abs(p.x - g.x) < 50 && Math.abs(p.y + 100) < 36); if (i >= 0 && this.open(i) && this.chosen < 0) this.drag = { i: i, y: p.y, from: k.f.gates[i], moved: false }; else if (Math.abs(p.x - SALTY.x) < SALTY.w / 2 && Math.abs(p.y - SALTY.y) < SALTY.h / 2) { if (k.f.salt >= 0.1 && !this.pulling) { this.pull(false); this.lastY = p.y; } else if (!this.pulling) this.tell('n_little', 3, k.f.salt.toFixed(2)); } else if (this.chosen >= 0 && (Math.abs(p.y + 108) > 60 || Math.abs(p.x - clamp(GATE[this.chosen].x, -470, 470)) > 180)) this.choose(-1); }
    if (this.drag) { const g = this.drag, by = Math.round((p.y - g.y) / 16) * 0.5; if (Math.abs(p.y - g.y) > 14) g.moved = true; const v = clamp(g.from + by, LOW[g.i], HIGH[g.i]); if (g.moved && v !== k.f.gates[g.i]) this.turn(g.i, v - k.f.gates[g.i]); if (!p.down) { const m = g.moved; this.drag = null; if (m) s.calm = 0.12; } }
    if (this.pulling) {
      const before = this.raking; if (this.auto) this.raking = Math.min(1, this.raking + dt / 1.3); else if (p.down) { const dy = p.y - this.lastY; this.lastY = p.y; this.raking = Math.min(1, this.raking + Math.abs(dy) / 330); } else { if (this.raking < 0.1) this.auto = true; else { this.pulling = false; this.rakeTo(false); } }
      const q = this.raking; if (this.pulling) { if (this.auto) this.rakeTo(true, SALTY.x, SALTY.y + 150 - 170 * ((q * 1) % 1.001)); else this.rakeTo(true, clamp(p.x, SALTY.x - 10, SALTY.x + 10), clamp(p.y + 60, SALTY.y - 40, SALTY.y + 170)); } if (q !== before) { const top = this.water[6][1]; if (this.side[6] === 1) top.alpha = q; else top.alpha = 1 - q; this.groove.alpha = Math.min(0.8, q); }
      if (q >= 1) { this.raked(); const f = this.after; this.after = null; f?.(); }
    } else if (!this.busy && this.queue.length) { const i = this.queue.shift()!; if (i !== 6 || this.raking === 0) this.repaint(i, false, this.quick ? 0.6 : 2.6); }
    // Time.
    if (live && !this.hold && !this.pulling && this.chosen < 0) { const t0 = this.t; this.t += dt / (this.quick ? QUICK : SLOW); if (t0 < NOON && this.t >= NOON && !k.noon) this.sun(); if (this.t >= 1) this.evening(); }
    // Weather and light.
    const wetNow = d.rain > 0 && this.t > NOON - 0.12 && this.t < 0.72 ? 1 : 0, soft = this.quick ? 5 : 1.2; this.rainy += clamp(wetNow - this.rainy, -dt * soft, dt * soft); this.drops.forEach((a, i) => { a.alpha = this.rainy * 0.7; if (this.rainy > 0.01) { a.y -= dt * (520 + (i % 5) * 60); a.x -= dt * 130; if (a.y < -490) { a.y = 490; a.x = ((i * 197 + Math.floor(ctx.time.now * 7) * 31) % 1800) - 820; } } });
    this.clouds.forEach((a, i) => { a.x = -900 + ((this.t * (this.quick ? 0 : 420) + k.day * 137 + i * 640) % 1900); a.y = [150, -40, 60][i]; a.alpha = (d.sun < 0.9 || d.says ? 0.5 : 0.22) + this.rainy * 0.4; if (this.quick) a.alpha *= 0.4; });
    const late = this.quick ? 0 : clamp((this.t - 0.76) / 0.16, 0, 1) * clamp((1 - this.t) / 0.03, 0, 1), now = this.dusk.alpha; this.dusk.alpha = now + clamp(late * 0.75 - now, -dt * 0.8, dt * 0.8); if (k.lamp) { const n = this.lamp.length; this.lamp[n - 1].alpha = this.lamp[n - 2].alpha = this.dusk.alpha * 1.25; }
    this.shrimps.forEach((a, i) => { a.visible = k.f.pans[5].d > 16 && !k.cover; a.angle += dt * (i % 2 ? 9 : -7); a.x += Math.cos(ctx.time.now * 0.3 + i * 2) * dt * 5; }); this.egret.alpha = clamp(1 - this.rainy, 0, 1);
    this.shut += clamp((k.cover ? 1 : 0) - this.shut, -dt * 1.6, dt * 1.6); this.roof.forEach((a, i) => { const on = i >= PANS - k.f.roof && this.shut > 0.01; a.visible = on; if (on) { const r = PLACE[i], z = easeBoth(this.shut); a.scaleY = z * ((r.h + 34) / (r.h + 34)); a.y = r.y + ((1 - z) * (r.h + 20)) / 2; } });
    if (this.hold === 'rake' && !this.busy) { const q = (ctx.time.now * 0.45) % 1, e = easeBoth(Math.min(1, q * 1.4)); this.finger.x = SALTY.x + 14; this.finger.y = SALTY.y + 70 - 130 * e; this.finger.angle = 0; this.finger.visible = !this.pulling; }
    this.loops.rain.volume = this.rainy * 0.24; this.loops.wind.volume = 0.04 + d.sun * 0.03; this.loops.sea.volume = 0.13 + 0.03 * Math.sin(ctx.time.now * 0.4);
  }
}
export function pansScene(ctx: Ctx): void { new Pans(ctx).start(); }
void H; void ROSE; void GOOD; void SHORT; void YEAR; void seasonOf;
