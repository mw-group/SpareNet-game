// The village on the screen: hangs things where village.ts says, lets hands move them, and lets a day go by.
import type { Actor, Ctx } from '../../../engine/api/core';
import { DROP, HOOK, PAL, nine, plate } from './art';
import { Desk, type Hot, type Sheet } from './desk';
import { OTHERS } from './others';
import { hear, tune } from './sounds';
import { fresh2, load as open, store, type Kept } from './store';
import { BEAM_PRICE, FINE, FOLKS, HOUSE, NAIL, NAIL_PRICE, OVER, STEPS, STONES, beamAt, copy, earns, empty, find, hung, income, isCharm, isStone, kindOf, lean, load, pack, room, slipping, stoneWeight, take, unpack, weather, weight, whereabouts, wish, worst, type Day, type Folk, type Lean, type Town } from './village';
import { FOLKN, HELP, LINES, NAME, NOTE, W, WISH, say, type T3 } from './words';

export interface How { mode: 'story' | 'second' | 'other' | 'visit'; n?: number; code?: string }
export const theme = () => ({ font: 'text', ink: PAL.ink, plate, nine, hear });
const TOP = 392, TRAY = -470, picOf = (id: string): string => (isStone(id) ? 'stone' + stoneWeight(id) : id);
interface Thing { body: Actor; extra: Actor | null; glow: Actor | null; ox: number; oy: number; x: number; y: number; fall: number }
interface Wood { body: Actor; knot: Actor; rope: Actor; tags: { back: Actor; text: Actor; hot: boolean }[]; tilt: number; v: number; len: number; x: number; y: number }
interface Man { body: Actor; at: string; x: number; y: number; fx: number; fy: number; t: number }
interface Slot { beam: number; hook: number; at: number; swap?: string; x: number; y: number }
interface Grab { id?: string; beam?: number; ghost: Actor | null; sx: number; sy: number; base: Town; from: { town: Town; basket: string[] }; moved: boolean; keys: boolean; slot: Slot | null; tray: boolean; to: number | null }

export class Play {
  readonly keep: Kept; town: Town; basket: string[]; day: Day = {}; p = 0; private desk: Desk; private base: Sheet; private ui: Hot[] = [];
  private things = new Map<string, Thing>(); private woods: Wood[] = []; private men = new Map<string, Man>(); private skies: Actor[] = []; private nail: Actor; private z = 1; private zoomed = false; private px = 0; private py = 0; private lenGoal: number[] = [];
  private shown!: Lean; private dots: { back: Actor; icon: Actor; text: Actor }[] = []; private dotHots: Hot[] = []; private coinText!: Actor; private nailText: Actor | null = null; private dayText!: Actor; private skyIcon: Actor | null = null; private trayPics: { id: string; a: Actor; x: number }[] = []; private trayAt = 0; private watch!: Hot; private shop: Hot | null = null; private bellHot: Hot | null = null; private heart: Hot | null = null; private marks: Actor[] = [];
  private grab: Grab | null = null; private spot: Actor; private ghosts: Actor[] = []; private pan: { x: number; y: number; px: number; py: number } | null = null; private pinch = 0; private hintBack: Actor | null = null; private hintText: Actor | null = null; private hintKey = ''; private flash = 0; private hand: Actor; private falls: Actor[] = []; private time = 0;
  private run: { p: number; t: number; fast: boolean; lost: string[]; at: Town; worst: number; checked: boolean } | null = null; private pausing = false; private guest: Actor | null = null; private hotsAt = 0;

  constructor(private ctx: Ctx, readonly how: How) {
    const { world } = ctx, keep = (this.keep = open(ctx)), S = keep.story, pic = (image: string, w: number, h: number, layer: number): Actor => world.spawn({ x: 0, y: 0, image, size: { width: w, height: h }, layer });
    if (how.mode === 'story') { this.town = S.town; this.basket = S.basket; } else if (how.mode === 'second') { this.town = keep.second.town; this.basket = keep.second.basket; }
    else { const t = unpack(how.mode === 'visit' ? how.code ?? '' : OTHERS[how.n ?? 0].answer) ?? empty(1); if (how.mode === 'visit') { this.town = t; this.basket = []; } else { this.basket = hung(t).sort((a, b) => a.localeCompare(b)); this.town = empty(t.cols.length); this.town.home = { ...t.home }; } }
    for (let i = 0; i < 4; i++) { const a = pic('sky' + i, 760, 1500, -20 + i); a.alpha = i ? 0 : 1; this.skies.push(a); }
    const b = pic('bridge', 1500, 412, -5); b.y = 440; this.nail = pic('nail', 90, 150, 9); const net = pic('net', 720, 74, 30); net.y = -350; this.spot = pic('spot', 112, 104, 40); this.spot.visible = false; this.hand = pic('hand', 84, 84, 190); this.hand.visible = false;
    this.desk = new Desk(ctx, theme()); this.base = this.desk.sheet(100); this.hud(); this.sky(); this.changed(true);
    ctx.platform.event('level_start', { mode: how.mode, level: how.mode === 'story' ? S.step + 1 : (how.n ?? 0) + 1 });
  }
  private get story(): boolean { return this.how.mode === 'story'; }
  private get S() { return this.keep.story; }
  private get cap(): number { return this.story ? NAIL[this.S.nail] : this.how.mode === 'second' ? 240 : 999; }
  private sky(): void { const S = this.S; this.day = this.story ? { ...weather(S.day, S.step, S.showFrom), ...(S.guest ? { guest: S.guest } : {}) } : {}; }

  // ───────── What stands still on the glass ─────────
  private hud(): void {
    const { base: s, ctx } = this, story = this.story;
    s.button(312, 592, 84, 80, 'side', '', () => this.pause(), { icon: 'pause' });
    if (story) { s.plate('dusk', -264, 592, 172, 66); s.pic('coin', -318, 593, 48, 48, 3); this.coinText = s.text(-284, 592, '88', 32, { at: 'left', font: 'number', color: '#fff4e0' }); } else { s.plate('dusk', -190, 592, 316, 66); this.coinText = s.text(-190, 592, say(ctx, this.how.mode === 'other' ? W.goal3 : this.how.mode === 'second' ? W.second : W.visit), 27, { color: '#fff4e0' }); }
    if (story || this.how.mode === 'second') { s.plate('dusk', story ? -76 : 92, 592, 190, 66); s.pic('nailicon', story ? -148 : 20, 593, 46, 46, 3); this.nailText = s.text(story ? -112 : 56, 592, '88 / 88', 27, { at: 'left', font: 'number', color: '#fff4e0' }); }
    if (story) { s.plate('dusk', 144, 592, 232, 66); this.dayText = s.text(118, 592, '', 25, { color: '#fff4e0', width: 160 }); this.skyIcon = s.pic('sun', 226, 592, 50, 50, 3); this.skyIcon.visible = false; } else this.dayText = s.text(0, 900, '', 20);
    for (let i = 0; i < 4; i++) { const x = [-270, -100, 100, 270][i], back = s.plate('green', x, 502, 156, 78, 1), icon = s.pic('t' + i, x - 44, 503, 50, 50, 3), text = s.text(x + 26, 502, '', 32, { font: 'number' }); this.dots.push({ back, icon, text }); this.dotHots[i] = s.hot(x, 502, 156, 78, [back, icon, text], () => { if (this.run) return; this.see(i); if (this.hintKey === 'dots') this.learn('dots'); }); }
    s.plate('tray', 0, TRAY, 704, 170, 0); const wide = story ? 1 : 0;
    this.watch = s.button(story ? -196 : -120, -596, story ? 300 : 420, 88, 'main', say(ctx, W.watch), () => this.go(), { size: 31, font: 'title', color: '#fff4e0', icon: 'go' });
    if (wide) { this.shop = s.button(46, -596, 160, 88, 'side', say(ctx, W.bridge), () => this.market(), { size: 25, icon: 'bag' }); this.heart = s.button(186, -596, 104, 88, 'side', '', () => this.hopes(), { icon: 'heart' }); }
    s.button(story ? 298 : 270, -596, story ? 104 : 110, 88, 'side', '', () => { this.zoomed = !this.zoomed; this.px = this.py = 0; }, { icon: 'lens' }); if (!story) s.button(150, -596, 122, 88, 'side', say(ctx, W.photo), () => void ctx.platform.photo({ name: 'one-nail', rect: { x: -360, y: -390, width: 720, height: 860 } }), { size: 25 });
    this.bellHot = s.button(0, -300, 240, 84, 'main', say(ctx, W.ring), () => this.ring(), { size: 29, color: '#fff4e0' }); s.show(this.bellHot, false); this.ui = [...s.hots]; s.first = this.ui.indexOf(this.watch);
  }

  // ───────── Where everything is: units of the village, the nail's ring is (0, 0), y grows upward ─────────
  private plan(): void {
    const t = this.town, n = t.cols.length, low = new Map<number, number>(), len = new Array(n).fill(0); for (let c = -4; c <= 4; c++) low.set(c, 0);
    for (let h = -2; h <= 2; h++) low.set(h, 36 + 30 + t.cols[0][h + 2].length * DROP + (t.cols[0][h + 2].length ? 26 : 0));
    const order = [-2, 2, -1, 1, 0].map((w) => beamAt(t, w)).filter((k) => k > 0);
    for (const k of order) { const w = t.where[k]; let y = 0; for (let c = w - 2; c <= w + 2; c++) y = Math.max(y, low.get(c)!); y += 46; len[k] = y; for (let h = -2; h <= 2; h++) { const c = t.cols[k][h + 2].length; low.set(w + h, y + 30 + c * DROP + (c ? 26 : 0)); } }
    this.lenGoal = len; const left = Math.min(...[...low].filter(([c]) => order.some((k) => Math.abs(c - t.where[k]) <= 2) || Math.abs(c) <= 2).map(([c]) => c)), right = Math.max(...[...low].filter(([c]) => order.some((k) => Math.abs(c - t.where[k]) <= 2) || Math.abs(c) <= 2).map(([c]) => c)); this.size = { w: Math.max(-left, right) * 2 * HOOK + 150, h: Math.max(...low.values()) + 40 };
  }
  private size = { w: 1, h: 1 };
  private get fit(): number { return Math.min(1.22, 712 / this.size.w, 700 / Math.max(260, this.size.h)); }
  private hook(k: number, h: number): { x: number; y: number } { const w = this.woods[k], a = (w.tilt * Math.PI) / 180; return { x: w.x + h * HOOK * Math.cos(a) - 13 * Math.sin(a), y: w.y - h * HOOK * Math.sin(a) - 13 * Math.cos(a) }; }
  private sx(x: number): number { return this.px + x * this.z; } private sy(y: number): number { return TOP + this.py + y * this.z; }
  private place(a: Actor, x: number, y: number, k = 1): void { a.x = this.sx(x); a.y = this.sy(y); a.scaleX = a.scaleY = this.z * k; }

  /** Something hangs elsewhere now: makes and removes pictures, counts again. */
  private changed(first = false): void {
    const { ctx, town } = this, { world } = ctx, now = new Set([...hung(town), ...Object.values(town.charm)]);
    if (this.story && !this.run) this.arrive();
    this.plan(); while (this.woods.length < town.cols.length) { const k = this.woods.length, body = world.spawn({ x: 0, y: 0, image: 'beam' + k, size: { width: HOOK * 4 + 74, height: 46 }, layer: 12 }), rope = world.spawn({ x: 0, y: 0, image: 'rope', size: { width: 10, height: 120 }, layer: 6 }), knot = world.spawn({ x: 0, y: 0, image: 'knot', size: { width: 60, height: 60 }, layer: 13 }), tag = () => ({ back: world.spawn({ x: 0, y: 0, image: plate(ctx, 'tag', 80, 48), size: { width: 80, height: 48 }, layer: 22 }), text: world.spawn({ x: 0, y: 0, text: { text: '0', size: 27, font: 'number', color: PAL.ink }, layer: 23 }), hot: false }); knot.visible = k > 0; this.woods.push({ body, rope, knot, tags: [tag(), tag()], tilt: 0, v: 0, len: this.lenGoal[k], x: 0, y: -36 }); }
    for (const [id, a] of this.things) if (!now.has(id)) { for (const q of [a.body, a.extra, a.glow]) q?.kill(); this.things.delete(id); }
    for (const id of now) if (!this.things.has(id)) { const c = isCharm(id), size = c ? { width: 48, height: 52 } : { width: 116, height: 112 }; this.things.set(id, { body: world.spawn({ x: 0, y: 0, image: picOf(id), size, layer: c ? 17 : 14 }), extra: id === 'mill' ? world.spawn({ x: 0, y: 0, image: 'sails', size: { width: 92, height: 92 }, layer: 15 }) : null, glow: c || isStone(id) ? null : world.spawn({ x: 0, y: 0, image: 'glow', size: { width: 170, height: 160 }, layer: 11 }), ox: 0, oy: 0, x: 0, y: 0, fall: 0 }); }
    this.count(); this.tray(); this.people(first); if (first) { this.woods.forEach((w, k) => { w.tilt = this.shown.tilt[k]; w.len = this.lenGoal[k]; }); this.z = this.fit; } this.hotsAt = 0; if (!this.run) this.save(); this.teach();
  }
  private save(): void { if (this.story) { this.S.town = this.town; this.S.basket = this.basket; } else if (this.how.mode === 'second') this.keep.second = { town: this.town, basket: this.basket }; else return; store(this.ctx, this.keep); }
  /** The numbers on the plates; `town` may be one that is only being thought of. */
  private count(town = this.town): void {
    const l = lean(town, this.p, this.day); if (town === this.town) this.shown = l; if (this.day.rung === undefined || !this.run) this.dots.forEach((d, i) => { const w = worst(lean(town, i, this.day)), kind = w <= (this.how.mode === 'other' ? 3 : FINE) ? 'green' : w <= OVER ? 'orange' : 'main'; d.back.setImage(plate(this.ctx, kind, 156, 78)); d.text.setText(w.toFixed(w < 9.95 ? 1 : 0) + '°'); }); this.look();
    this.woods.forEach((w, k) => w.tags.forEach((g, i) => { const v = Math.round(i ? l.right[k] : l.left[k]), o = Math.round(i ? l.left[k] : l.right[k]), hot = v > o && Math.abs(l.tilt[k]) > FINE; g.text.setText(String(v)); if (hot !== g.hot) { g.hot = hot; g.back.setImage(plate(this.ctx, hot ? 'hot' : 'tag', 80, 48)); } }));
    if (this.nailText) { const w = load(town); this.nailText.setText(`${Math.round(w)} / ${this.cap}`); }
    if (this.story) { this.coinText.setText(String(this.S.coins)); this.dayText.setText(say(this.ctx, W.day, this.S.day + 1)); const i = this.skyIcon!, name = this.day.guest ? 'guest' : this.day.show ? 'show' : this.day.rain ? 'rain' : this.day.wind ? 'wind' : this.day.snow ? 'snow' : ''; i.visible = true; i.setImage(name || 'sun'); }
  }
  private see(p: number): void { this.p = p; this.count(); this.people(); hear(this.ctx, 'step'); }
  private people(first = false): void {
    for (const f of FOLKS) {
      const at = this.town.home[f] === undefined ? null : whereabouts(this.town, f, this.p, this.day), m = this.men.get(f); if (!at || !find(this.town, at)) { m?.body.kill(); this.men.delete(f); continue; }
      if (!m) this.men.set(f, { body: this.ctx.world.spawn({ x: 0, y: 0, image: 'p-' + f, size: { width: 46, height: 52 }, layer: 18 }), at, x: 0, y: 0, fx: 0, fy: 0, t: first ? 1 : 0.98 }); else if (m.at !== at) { m.at = at; m.fx = m.x; m.fy = m.y; m.t = -0.05 * (FOLKS.indexOf(f) % 6); }
    }
  }
  private tray(): void {
    for (const q of this.trayPics) q.a.kill(); const list = this.basket.filter((id) => this.grab?.id !== id || !this.grab.moved), n = list.length, gap = Math.max(92, Math.min(128, 640 / Math.max(1, n))); const wide = (n - 1) * gap; this.trayAt = Math.max(-Math.max(0, wide / 2 - 290), Math.min(Math.max(0, wide / 2 - 290), this.trayAt));
    this.trayPics = list.map((id, i) => { const c = isCharm(id), x = (i - (n - 1) / 2) * gap; return { id, x, a: this.ctx.world.spawn({ x: x + this.trayAt, y: TRAY + 2, image: picOf(id), size: c ? { width: 68, height: 74 } : { width: 118, height: 114 }, layer: 105 }) }; });
  }
  /** New people come as soon as their houses hang. */
  private arrive(): void {
    const st = STEPS[Math.min(this.S.step, 13)], t = this.town; if (this.S.step > 13 || !st.houses.every((h) => find(t, h))) return;
    for (const f of st.folk) if (t.home[f] === undefined) { const huts = [7, 6, 5, 4, 3, 2, 1].filter((h) => find(t, 'hut' + h) && FOLKS.filter((q) => t.home[q] === h).length < 3); if (!huts.length) continue; t.home[f] = huts[0]; this.tell(say(this.ctx, W.moved, say(this.ctx, FOLKN[f])), 3); hear(this.ctx, 'hello'); }
  }

  // ───────── Every moment ─────────
  /** On the first day only the plate of the hour one is in, in the middle and large; from the second day on all four. */
  private look(): void {
    const one = this.story && this.S.day === 0, p = this.run?.p ?? this.p;
    this.dots.forEach((d, i) => { const k = one ? 1.4 : this.run && i === p ? 1.08 : 1, x = one ? 0 : [-270, -100, 100, 270][i], on = !one || i === p; d.back.visible = d.icon.visible = d.text.visible = on; d.back.x = x; d.icon.x = x - 44 * k; d.text.x = x + 26 * k; for (const a of [d.back, d.icon, d.text]) a.scaleX = a.scaleY = k; this.dotHots[i].x = one ? (on ? 0 : 2000) : x; });
  }
  update(dt: number): void {
    const { input } = this.ctx; this.time += dt; if (this.desk.stack.length > 1) { if (this.pausing && input.pressed('pause')) { this.desk.top!.back!(); return; } this.desk.update(dt); this.draw(dt); return; }
    if (input.pressed('pause') && !this.grab) { this.pause(); return; }
    if (this.run) { this.pass(dt); if (this.desk.stack.length === 1) { if (this.run && input.pressed('go')) this.go(); else this.desk.update(dt); } this.draw(dt); return; }
    if (!this.grab && input.pressed('go')) { this.go(); if (this.run) return; } if (input.pressed('lens')) { this.zoomed = !this.zoomed; this.px = this.py = 0; } for (let i = 0; i < 4; i++) if (input.pressed('t' + i)) this.see(i);
    if (input.pressed('in') || input.pressed('out')) { this.zoomed = input.pressed('in'); if (!this.zoomed) this.px = this.py = 0; }
    this.hands(dt); this.draw(dt);
  }
  private slots(base: Town): Slot[] {
    const out: Slot[] = [], g = this.grab!; base.cols.forEach((b, k) => b.forEach((c, i) => { const h = i - 2, o = this.hook(k, h); if (room(base, k, h)) for (let j = 0; j <= c.length; j++) out.push({ beam: k, hook: h, at: j, x: o.x, y: o.y - 50 - Math.max(0, j - (c.length ? 0.35 : 0)) * DROP }); else c.forEach((id, j) => out.push({ beam: k, hook: h, at: j, swap: id, x: o.x, y: o.y - 50 - j * DROP })); }));
    if (g.id && isCharm(g.id)) return base.cols.flatMap((b, k) => b.map((_, i) => { const o = this.hook(k, i - 2); return { beam: k, hook: i - 2, at: 0, x: o.x + 26, y: o.y - 8 }; })); return out;
  }
  private put(s: Slot): Town | null {
    const g = this.grab!, id = g.id!, q = copy(g.base); if (isCharm(id)) { q.charm[`${s.beam}:${s.hook}`] = id; return q; } const c = q.cols[s.beam][s.hook + 2];
    if (s.swap) { const i = c.indexOf(s.swap), was = find(g.from.town, id); c[i] = id; if (was) { const d = q.cols[was.beam][was.hook + 2]; d.splice(Math.min(was.at, d.length), 0, s.swap); if (was.beam === s.beam && was.hook === s.hook) return null; } } else c.splice(s.at, 0, id); return q;
  }
  private lift(id: string | undefined, beam: number | undefined, x: number, y: number, keys: boolean): void { const base = copy(this.town); if (id) take(base, id); this.grab = { id, beam, ghost: null, sx: x, sy: y, base, from: { town: copy(this.town), basket: [...this.basket] }, moved: false, keys, slot: null, tray: false, to: null }; if (keys) this.begin(); }
  private begin(): void {
    const g = this.grab!; g.moved = true; hear(this.ctx, 'pick'); if (!g.id) return; const c = isCharm(g.id); this.basket = this.basket.filter((q) => q !== g.id); const from = g.from.town; this.town = g.base; this.changedSoft(); void from;
    g.ghost = this.ctx.world.spawn({ x: g.sx, y: g.sy, image: picOf(g.id), size: c ? { width: 60, height: 66 } : { width: 116, height: 112 }, layer: 160 }); this.tray();
  }
  private changedSoft(): void { const run = this.run; this.run = run ?? ({} as never); this.changed(); this.run = run; }
  private hands(dt: number): void {
    const { input } = this.ctx, { pointer: f, pointers } = input, g = this.grab;
    if (pointers.length >= 2 && pointers[0].down && pointers[1].down && !g?.moved) { const d = Math.hypot(pointers[0].x - pointers[1].x, pointers[0].y - pointers[1].y); this.grab = null; this.pan = null; if (this.pinch) { if (d > this.pinch * 1.12) this.zoomed = true; else if (d < this.pinch * 0.88) { this.zoomed = false; this.px = this.py = 0; } } else this.pinch = d; return; } this.pinch = 0;
    if (g && !g.keys) {
      if (!f.down) { if (g.moved) this.drop(); else { this.grab = null; if (g.id && Math.hypot(f.x - g.sx, f.y - g.sy) < 16) this.card(g.id); } return; }
      if (!g.moved && Math.hypot(f.x - g.sx, f.y - g.sy) > 12) this.begin(); if (g.moved) this.aim(f.x, f.y + (input.device === 'touch' ? 46 : 0)); return;
    }
    if (this.pan) { if (!f.down) { this.pan = null; return; } if (this.pan.y < TRAY + 90) { const far = Math.max(0, ((this.trayPics.length - 1) * Math.max(92, Math.min(128, 640 / Math.max(1, this.trayPics.length)))) / 2 - 290); this.trayAt = Math.max(-far, Math.min(far, this.pan.px + f.x - this.pan.x)); for (const q of this.trayPics) q.a.x = q.x + this.trayAt; } else if (this.zoomed) { this.px = this.pan.px + f.x - this.pan.x; this.py = this.pan.py + f.y - this.pan.y; } return; }
    if (f.pressed && !g) {
      Desk.keyed = false; if (f.y < TRAY + 82 && f.y > TRAY - 78) { const q = this.trayPics.find((t) => Math.abs(t.x + this.trayAt - f.x) < 50); if (q) this.lift(q.id, undefined, f.x, f.y, false); else this.pan = { x: f.x, y: f.y, px: this.trayAt, py: 0 }; return; }
      if (f.y < 458 && f.y > TRAY + 90) {
        const near = Math.max(26, 34 * this.z); for (const [id, a] of this.things) if (isCharm(id) && Math.hypot(a.body.x - f.x, a.body.y - f.y) < near) { this.lift(id, undefined, f.x, f.y, false); return; }
        for (const [id, a] of this.things) if (!isCharm(id) && Math.abs(a.body.x - f.x) < Math.max(30, 56 * this.z) && Math.abs(a.body.y - f.y) < 54 * this.z) { this.lift(id, undefined, f.x, f.y, false); return; }
        for (let k = 1; k < this.woods.length; k++) { const w = this.woods[k]; if (Math.hypot(w.knot.x - f.x, w.knot.y - f.y) < Math.max(34, 44 * this.z) || (Math.abs(w.body.y - f.y) < 22 && Math.abs(w.body.x - f.x) < HOOK * 2 * this.z)) { this.lift(undefined, k, f.x, f.y, false); return; } }
        this.pan = { x: f.x, y: f.y, px: this.px, py: this.py }; return;
      }
    }
    // Keys: the frame walks over things and hooks; Space takes and hangs.
    if ((this.hotsAt -= dt) <= 0 || (Desk.keyed && this.base.hots === this.ui)) { this.hotsAt = 0.25; this.places(); }
    if (g?.keys && (input.pressed('back') || input.pressed('pause'))) { this.cancel(); return; }
    this.desk.update(dt); if (this.grab?.keys) { const h = this.base.hots[this.desk.spot] as (Hot & { slot?: Slot; hook?: number; bag?: boolean }) | undefined; if (h) this.aim(h.x, h.y, h); }
  }
  /** Where the frame of the keys can stand. */
  private places(): void {
    if (!Desk.keyed && !this.grab?.keys) { this.base.hots = this.ui; return; } const at = this.base.hots[this.desk.spot], x = at?.x ?? 0, y = at?.y ?? -596, g = this.grab, list: Hot[] = [], add = (px: number, py: number, fn: () => void, more: object = {}): void => { list.push(Object.assign({ x: px, y: py, w: Math.max(56, 100 * this.z), h: Math.max(56, 96 * this.z), parts: [], fn, home: [], quiet: true }, more)); };
    if (g?.keys) { if (g.id) for (const s of this.slots(g.base)) add(this.sx(s.x), this.sy(s.y), () => this.drop(), { slot: s }); else for (let h = -2; h <= 2; h++) { const o = this.hook(0, h); add(this.sx(o.x), this.sy(o.y), () => this.drop(), { hook: h }); } if (g.id) add(0, TRAY, () => this.drop(), { bag: true, w: 600 }); }
    else { for (const [id, a] of this.things) add(a.body.x, a.body.y, () => { this.lift(id, undefined, a.body.x, a.body.y, true); this.places(); }); for (let k = 1; k < this.woods.length; k++) { const w = this.woods[k]; add(w.knot.x, w.knot.y, () => { this.lift(undefined, k, w.knot.x, w.knot.y, true); this.places(); }); } for (const q of this.trayPics) add(q.a.x, q.a.y, () => { this.lift(q.id, undefined, q.a.x, q.a.y, true); this.places(); }); }
    this.base.hots = g?.keys ? list : [...this.ui, ...list]; if (Desk.keyed) { let best = 0, far = 1e9; this.base.hots.forEach((h, i) => { const d = Math.hypot(h.x - x, h.y - y); if (!h.off && d < far) { far = d; best = i; } }); this.desk.spot = -1; this.desk.stand(this.base.hots[best]); } }
  private aim(x: number, y: number, h?: Hot & { slot?: Slot; hook?: number; bag?: boolean }): void {
    const g = this.grab!; if (g.ghost) { g.ghost.x += (x - g.ghost.x) * 0.5; g.ghost.y += (y - g.ghost.y) * 0.5; const c = isCharm(g.id!) ? 1 : Math.max(0.62, this.z); g.ghost.scaleX = g.ghost.scaleY = c; }
    if (this.zoomed && !g.keys) { if (y < -300 && y > TRAY + 100) this.py += 5; if (y > 380) this.py -= 5; if (x < -310) this.px += 5; if (x > 310) this.px -= 5; }
    if (g.beam !== undefined) { let to = h?.hook ?? 0, far = 1e9; if (h?.hook === undefined) for (let q = -2; q <= 2; q++) { const d = Math.abs(this.sx(this.hook(0, q).x) - x); if (d < far) { far = d; to = q; } } if (to !== g.to) { g.to = to; const q = copy(g.base), o = beamAt(q, to); if (o > 0 && o !== g.beam) q.where[o] = q.where[g.beam]; q.where[g.beam] = to; this.think(q); const s = this.hook(0, to); this.spot.visible = true; this.place(this.spot, s.x, s.y - 30, 0.5); } return; }
    g.tray = h ? !!h.bag : y < TRAY + 90; let best: Slot | null = null, far = 120; if (h) best = h.slot ?? null; else if (!g.tray) for (const s of this.slots(g.base)) { const d = Math.hypot(this.sx(s.x) - x, (this.sy(s.y) - y) * 0.9); if (d < far) { far = d; best = s; } }
    const same = best && g.slot && best.beam === g.slot.beam && best.hook === g.slot.hook && best.at === g.slot.at; if (!same) { g.slot = best; const q = best ? this.put(best) : null; this.think(q ?? g.base); if (best) hear(this.ctx, 'move'); } this.spot.visible = !!best; if (best) this.place(this.spot, best.x, best.y - 6, isCharm(g.id!) ? 0.42 : 1);
  }
  /** Dashed lines: how the beams would hang. */
  private think(q: Town): void { for (const a of this.ghosts) a.kill(); this.ghosts = []; this.count(q); const l = lean(q, this.p, this.day), now = this.shown; this.woods.forEach((w, k) => { if (Math.abs(l.tilt[k] - now.tilt[k]) < 0.4 && Math.abs(l.tilt[k] - w.tilt) < 0.6) return; const a = this.ctx.world.spawn({ x: 0, y: 0, image: 'ghost', size: { width: HOOK * 4 + 74, height: 26 }, layer: 41 }); a.state = { k }; a.angle = -Math.max(-24, Math.min(24, l.tilt[k])); this.ghosts.push(a); }); }
  private cancel(): void { const g = this.grab!; this.end(); this.town = g.from.town; this.basket = g.from.basket; hear(this.ctx, 'back'); this.changed(); }
  private end(): void { const g = this.grab; g?.ghost?.kill(); for (const a of this.ghosts) a.kill(); this.ghosts = []; this.spot.visible = false; this.grab = null; this.hotsAt = 0; }
  private drop(): void {
    const g = this.grab!, { ctx } = this; if (g.beam !== undefined) { const to = g.to; this.end(); if (to === null) return; const q = this.town, o = beamAt(q, to); if (o > 0 && o !== g.beam) q.where[o] = q.where[g.beam]; q.where[g.beam] = to; hear(ctx, 'hang2'); this.learn('knot'); this.changed(); return; }
    const id = g.id!, x = g.ghost?.x ?? 0, y = g.ghost?.y ?? 0; if (g.tray) { this.end(); this.town = g.base; this.basket = [...g.from.basket.filter((q) => q !== id), id]; hear(ctx, 'back'); this.changed(); return; }
    const q = g.slot ? this.put(g.slot) : null, swap = g.slot?.swap; if (!q) { this.cancel(); return; }
    if (this.need(q) > this.cap && this.need(q) > this.need(g.from.town)) { this.cancel(); this.tell(say(ctx, W.heavy), 2.6); hear(ctx, 'no'); return; }
    const was = Object.entries(g.base.charm).find(([k]) => g.slot && k === `${g.slot.beam}:${g.slot.hook}` && isCharm(id)); this.end(); this.town = q; this.basket = g.from.basket.filter((b) => b !== id); if (swap && !find(g.from.town, id)) this.basket.push(swap); if (was) this.basket.push(was[1]);
    hear(ctx, isCharm(id) ? 'charm' : weight(id, 0, {}) >= 8 ? 'hang3' : weight(id, 0, {}) >= 5 ? 'hang2' : 'hang1'); this.changed(); const a = this.things.get(id); if (a) { this.where(id, a); a.ox = (x - this.sx(a.x)) / this.z; a.oy = (y - this.sy(a.y)) / this.z; } this.after();
  }
  /** What the nail would have to carry, with the people who will come. */
  private need(t: Town): number { if (!this.story || this.S.step > 13) return load(t); const q = copy(t); for (const f of STEPS[this.S.step].folk) if (q.home[f] === undefined) q.home[f] = [1, 2, 3, 4, 5, 6, 7].find((h) => find(q, 'hut' + h)) ?? 1; return load(q); }

  private where(id: string, a: Thing): void { const c = Object.entries(this.town.charm).find(([, v]) => v === id); if (c) { const [k, h] = c[0].split(':').map(Number), o = this.hook(k, h); a.x = o.x + 26; a.y = o.y - 12; return; } const s = find(this.town, id); if (s) { const o = this.hook(s.beam, s.hook); a.x = o.x; a.y = o.y - 52 - s.at * DROP; } }
  private draw(dt: number): void {
    const k0 = 1 - Math.exp(-dt * 5), goal = this.zoomed ? Math.max(1, this.fit) : this.fit, e = 1 - Math.exp(-dt * 4), wind = this.day.wind ? Math.sin(this.time * 1.1) * 0.9 : 0; this.z += (goal - this.z) * e;
    if (this.zoomed) { const hx = Math.max(0, (this.size.w * goal - 700) / 2), hy = Math.max(0, this.size.h * goal - 680); this.px = Math.max(-hx, Math.min(hx, this.px)); this.py = Math.max(0, Math.min(hy, this.py)); } else if (!this.pan) { this.px *= 1 - e; this.py *= 1 - e; }
    this.skies.forEach((a, i) => { if (i) a.alpha += ((i <= this.p ? (i === this.p ? 1 : a.alpha) : 0) - a.alpha) * k0; }); if (this.p === 0) for (const a of this.skies.slice(1)) a.alpha *= 1 - k0;
    this.place(this.nail, 0, 58); let creak = 0;
    this.woods.forEach((w, k) => {
      const want = Math.max(-26, Math.min(26, this.shown.tilt[k])) + wind * (k ? 1 : 0.6), acc = (want - w.tilt) * 15 - w.v * 6.6; w.v += acc * dt; w.tilt += w.v * dt; creak = Math.max(creak, Math.abs(w.v)); w.len += (this.lenGoal[k] - w.len) * e;
      if (k === 0) { w.x = 0; w.y = -36; w.rope.visible = true; this.place(w.rope, 0, -14); w.rope.scaleY = (this.z * 44) / 120; } else { const o = this.hook(0, this.town.where[k]); w.x = o.x; w.y = -w.len + (o.y + 49) * 0.7; const l = o.y - w.y; this.place(w.rope, o.x, o.y - l / 2); w.rope.scaleY = (this.z * l) / 120; this.place(w.knot, w.x, w.y + 15); }
      this.place(w.body, w.x, w.y); w.body.angle = -w.tilt; const a = (w.tilt * Math.PI) / 180, L = HOOK * 2 + 6; w.tags.forEach((g, i) => { const s = i ? 1 : -1, x = this.sx(w.x + s * L * Math.cos(a)), y = this.sy(w.y - s * L * Math.sin(a)) + 34; g.back.x = g.text.x = Math.max(-322, Math.min(322, x)); g.back.y = y; g.text.y = y + 1; const c = Math.max(0.78, Math.min(1, this.z * 1.25)); g.back.scaleX = g.back.scaleY = g.text.scaleX = g.text.scaleY = c; });
    });
    for (const a of this.ghosts) { const w = this.woods[(a.state as { k: number }).k]; this.place(a, w.x, w.y); }
    const night = this.p === 3 ? 0.85 : this.p === 2 ? 0.45 : 0;
    for (const [id, a] of this.things) { if (this.run?.lost.includes(id)) { a.fall += dt; a.y -= dt * 520 * Math.min(1, a.fall * 2); const f = (-338 - TOP - this.py) / this.z; if (a.y < f) a.y = f + Math.abs(Math.sin(a.fall * 5)) * 14 * Math.max(0, 2 - a.fall); a.x *= 1 - dt * 0.3; } else { a.fall = 0; this.where(id, a); a.ox *= 1 - k0; a.oy *= 1 - k0; }
      const w = isCharm(id) ? null : find(this.town, id), swing = w ? this.woods[w.beam].v * 0.25 + wind * 1.4 : Math.sin(this.time * 1.7 + a.x) * 3; this.place(a.body, a.x + a.ox, a.y + a.oy); a.body.angle = Math.max(-9, Math.min(9, swing)) + (a.fall > 0 ? Math.sin(a.fall * 4) * 12 : 0); if (a.extra) { this.place(a.extra, a.x + a.ox, a.y + a.oy + 22, 1); a.extra.angle -= dt * (this.day.wind ? 130 : 26); } if (a.glow) { this.place(a.glow, a.x + a.ox, a.y + a.oy - 6); a.glow.alpha += (night - a.glow.alpha) * k0; } }
    const crowd = new Map<string, number>(), seat = new Map<string, number>(); for (const m of this.men.values()) crowd.set(m.at, (crowd.get(m.at) ?? 0) + 1);
    for (const m of this.men.values()) { const h = this.things.get(m.at); if (!h) continue; const n = crowd.get(m.at)!, i = seat.get(m.at) ?? 0; seat.set(m.at, i + 1); const per = n > 5 ? Math.ceil(n / 2) : n, row = Math.floor(i / per), x = h.x + h.ox + ((i % per) - (Math.min(per, n - row * per) - 1) / 2) * Math.min(27, 96 / per), y = h.y + h.oy - 36 + row * 22; m.t = Math.min(1, m.t + dt * 1.1); const u = Math.max(0, m.t), s = u * u * (3 - 2 * u); m.x = m.fx + (x - m.fx) * s; m.y = m.fy + (y - m.fy) * s + Math.sin(s * Math.PI) * 60; this.place(m.body, m.x, m.y + (m.t < 1 && m.t > 0 ? Math.abs(Math.sin(this.time * 14)) * 5 : 0), 0.8); m.body.layer = 18 + (row ? 0 : 0.5); }
    if (this.day.guest) { this.guest ??= this.ctx.world.spawn({ x: 0, y: 0, image: 'guest', size: { width: 116, height: 112 }, layer: 19 }); const o = this.hook(0, 2); this.guest.visible = this.p < 2; this.place(this.guest, o.x + 34, o.y - 40, 0.95); } else if (this.guest) { this.guest.kill(); this.guest = null; }
    this.air(dt); this.note(dt); if (creak > 3 && Math.random() < dt * 1.5) hear(this.ctx, 'creak');
    this.marks.forEach((a) => { a.scaleX = a.scaleY = 1 + Math.sin(this.time * 5) * 0.12; });
  }
  private air(dt: number): void { const kind = this.day.rain ? 'drop' : this.day.snow && (this.p === 3 || this.p === 0) ? 'flake' : ''; if (!kind) { for (const a of this.falls) a.kill(); this.falls = []; return; } while (this.falls.length < 34) { const a = this.ctx.world.spawn({ x: Math.random() * 720 - 360, y: Math.random() * 1100 - 380, image: kind, size: kind === 'drop' ? { width: 12, height: 34 } : { width: 14, height: 14 }, layer: 25 }); a.alpha = 0.7; this.falls.push(a); } for (const a of this.falls) { a.y -= dt * (kind === 'drop' ? 620 : 90); if (kind === 'flake') a.x += Math.sin(this.time + a.y * 0.02) * 0.6; if (a.y < -380) { a.y = 620; a.x = Math.random() * 720 - 360; } } }

  // ───────── A day goes by ─────────
  private go(): void {
    if (this.run) { this.run.fast = !this.run.fast; return; } if (this.grab) return; if (this.how.mode === 'other' && this.basket.length) { this.tell(say(this.ctx, W.hangAll), 2); hear(this.ctx, 'no'); return; } if (!hung(this.town).length) { this.tell(say(this.ctx, W.hangOne), 2.6); hear(this.ctx, 'no'); return; } if (load(this.town) > this.cap) { this.tell(say(this.ctx, W.heavy), 2.6); hear(this.ctx, 'no'); return; }
    this.learn('watch'); this.zoomed = false; this.run = { p: -1, t: 99, fast: false, lost: [], at: copy(this.town), worst: 0, checked: true }; (this.watch.parts[1] as Actor).setText(say(this.ctx, W.faster)); this.watch.parts[2].setImage('fast'); this.desk.spot = -1; this.base.hots = this.ui; this.clearHint();
  }
  private pass(dt: number): void {
    const r = this.run!, S = this.S; r.t += dt * (r.fast ? 3 : 1);
    if (r.t > 2.7) { r.t = 0; r.p++; if (r.p > 3) { this.finish(); return; } r.checked = false; this.p = r.p; this.count(); this.people(); hear(this.ctx, 'time' + r.p); this.look(); const can = this.story && !!find(this.town, 'bell') && this.day.rung === undefined && r.p < 3; this.base.show(this.bellHot!, can); }
    if (!r.checked && r.t > 1.3) { r.checked = true; const w = worst(lean(this.town, this.p, this.day)); r.worst = Math.max(r.worst, w); const id = slipping(this.town, this.p, this.day); if (id) { r.lost.push(id); const q = copy(this.town); take(q, id); this.things.get(id)!.fall = 0.01; this.town = q; this.shown = lean(q, this.p, this.day); this.people(); hear(this.ctx, 'net'); this.tell(say(this.ctx, W.net), 2.6); } else if (w > OVER) { this.tell(say(this.ctx, W.slide), 2.2); hear(this.ctx, 'cups'); } else if (w <= FINE) hear(this.ctx, 'calm'); }
    void S;
  }
  private ring(): void { const r = this.run; if (!r || this.day.rung !== undefined) return; this.day.rung = r.p; this.base.show(this.bellHot!, false); hear(this.ctx, 'bell'); this.learn('bell'); this.S.rang = true; }
  private finish(): void {
    const r = this.run!, { ctx, S } = this, lines: [string, string?][] = [], day = this.day, w = Math.max(r.worst, 0), gain = this.story ? income(r.at, { ...day }, r.lost) : 0, icons: string[] = []; this.run = null; this.town = r.at; this.p = 0; this.base.show(this.bellHot!, false); (this.watch.parts[1] as Actor).setText(say(ctx, W.watch)); this.watch.parts[2].setImage('go'); this.look();
    lines.push([say(ctx, w <= FINE ? W.green : w <= OVER ? W.some : W.half)], [say(ctx, W.worst, w.toFixed(1)), w <= FINE ? PAL.good : PAL.warn]); let done = false;
    if (this.story) {
      S.coins += gain; lines.push([say(ctx, W.earned, gain), '#a8701c']); S.quiet = S.rang ? 0 : S.quiet + 1; S.rang = false;
      if (!day.guest) for (const f of FOLKS) if (this.town.home[f] !== undefined && !S.wishes.includes(f) && wish(this.town, f, { quiet: S.quiet })) { S.wishes.push(f); const c = 'c' + String(S.wishes.length).padStart(2, '0'); this.basket.push(c); icons.push('p-' + f, c); lines.push([say(ctx, W.wishDone, say(ctx, FOLKN[f])), '#b2457a']); break; }
      if (S.step > 13 && !S.all && FOLKS.every((f) => wish(this.town, f, { quiet: S.quiet }))) { S.all = true; lines.push([say(ctx, W.wishAll), '#b2457a']); }
      if (day.guest) { const ok = w <= OVER; lines.push([say(ctx, ok ? W.guestOk : W.guestNo)]); if (ok) { const c = 'c' + (19 + S.guests); S.guests++; this.basket.push(c); icons.push(c); } S.guest = 0; S.step++; } else if (S.step <= 13 && w <= OVER && STEPS[S.step].houses.every((h) => find(this.town, h))) { const g = STEPS[S.step].guest; if (g) S.guest = g; else S.step++; if (S.step > 13) done = true; }
      if (S.showFrom < 0 && find(this.town, 'stage')) S.showFrom = S.day; S.day++; ctx.platform.event('level_end', { level: S.step, day: S.day, worst: Math.round(w) });
    } else if (this.how.mode === 'other') { if (w <= 3) { const n = this.how.n!; if (!this.keep.solved.includes(n)) this.keep.solved.push(n); lines[0] = [say(ctx, W.solved)]; store(ctx, this.keep); done = true; } else lines[0] = [say(ctx, W.goal3)]; ctx.platform.event('level_end', { level: (this.how.n ?? 0) + 1, worst: Math.round(w) }); }
    this.sky(); if (this.story) { const d = this.day, t = d.guest ? say(ctx, W.guest, d.guest) : d.show ? say(ctx, W.show) : d.rain ? say(ctx, W.rain) : d.wind ? say(ctx, W.wind) : d.snow ? say(ctx, W.snow) : ''; if (t) lines.push([say(ctx, W.soon) + t, '#4a5f94']); }
    this.changed(); hear(ctx, w <= FINE ? 'good' : 'coins'); this.sum(lines, icons, done);
  }
  private sum(lines: [string, string?][], icons: string[], done: boolean): void {
    const { ctx } = this, s = this.desk.sheet(200), ts = lines.map(([t, c], i) => s.text(0, 0, t, i ? 27 : 31, { width: 590, ...(c ? { color: c } : {}), ...(i ? {} : { font: 'title' }) })), body = ts.reduce((a, t) => a + t.height + 16, 0), h = Math.round((body + 170 + (icons.length ? 84 : 0)) / 10) * 10, cy = -640 + h / 2 + 8; s.plate('paper', 0, cy, 712, h, -1); let y = cy + h / 2 - 42; for (const t of ts) { t.y = y - t.height / 2; y -= t.height + 16; } icons.forEach((n, i) => s.pic(n, (i - (icons.length - 1) / 2) * 90, y - 36, n[0] === 'p' ? 64 : 66, 72, 3));
    const other = this.how.mode === 'other', go = (): void => { if (done && this.story) ctx.goto('end'); else if (done && other) { const n = [...Array(12).keys()].find((i) => !this.keep.solved.includes(i)); if (n === undefined) ctx.goto('others'); else ctx.goto('play', { mode: 'other', n }); } else { s.close(); this.teach(); } }; s.back = go; s.button(0, cy - h / 2 + 62, 280, 84, 'main', say(ctx, done && other ? W.next : W.ok), go, { size: 31, color: '#fff4e0' });
  }

  // ───────── Sheets ─────────
  private offers(): { id: string; price: number; name: string; icon: string; note: string }[] {
    const { S, ctx } = this, out: ReturnType<Play['offers']> = [], n = Math.min(S.step, 13), upto = STEPS.slice(0, n + 1), all = new Set([...hung(this.town), ...this.basket]); if (S.guest) return [];
    if (S.nail < upto.filter((s) => s.nail).length) out.push({ id: 'nail', price: NAIL_PRICE[S.nail + 1], name: say(ctx, W.nail, NAIL[S.nail + 1]), icon: 'nailicon', note: '' }); if (this.town.cols.length < 1 + upto.filter((s) => s.beam).length) out.push({ id: 'beam', price: BEAM_PRICE[this.town.cols.length], name: say(ctx, W.beam), icon: 'beamicon', note: say(ctx, W.jin, 2) });
    for (const st of upto) for (const id of st.houses) if (!all.has(id)) { const k = kindOf(id); out.push({ id, price: HOUSE[k].price, name: say(ctx, NAME[k]), icon: id, note: say(ctx, W.jin, HOUSE[k].w) + (HOUSE[k].earn ? '   ' + say(ctx, W.brings, HOUSE[k].earn) : '') }); }
    if (S.step >= 4) for (const w of [1, 2, 3]) if ([...all].filter(isStone).length < 8) out.push({ id: 's' + w, price: STONES[w], name: say(ctx, W.stone, w), icon: 'stone' + w, note: '' });
    const stones = out.filter((o) => /^s\d$/.test(o.id)); return [...out.filter((o) => !stones.includes(o)).slice(0, 8 - stones.length), ...stones];
  }
  private market(): void {
    if (this.run) return; const { ctx, S } = this, s = this.desk.over('#2a1c38', 0.5), list = this.offers(), h = 300 + Math.max(1, list.length) * 116, top = h / 2; s.back = () => { s.close(); this.teach(); }; s.plate('paper', 0, 0, 690, h, 0); s.text(-296, top - 62, say(ctx, W.bridge), 38, { at: 'left', font: 'title' }); s.pic('coin', 180, top - 60, 50, 50, 3); s.text(214, top - 61, String(S.coins), 34, { at: 'left', font: 'number' });
    if (!list.length) s.text(0, 20, say(ctx, W.nothing), 28, { width: 560 }); list.forEach((o, i) => { const y = top - 168 - i * 116, can = o.price <= S.coins; s.plate(can ? 'lit' : 'slot', 0, y, 640, 106, 1); s.pic(o.icon, -262, y, 88, 88 * (o.icon.endsWith('icon') ? 1 : 0.97), 3); s.text(-204, y + (o.note ? 18 : 0), o.name, 28, { at: 'left', align: 'left', width: 340 }); if (o.note) s.text(-204, y - 24, o.note, 24, { at: 'left', color: '#8a6a5a' }); s.pic('coin', 176, y, 42, 42, 3); s.text(204, y, String(o.price), 32, { at: 'left', font: 'number', color: can ? PAL.ink : '#a89a94' }); s.hot(0, y, 640, 106, [], () => { if (o.price > S.coins) { hear(ctx, 'no'); this.tell(say(ctx, W.tMore), 2.4); s.close(); return; } this.buy(o.id, o.price); s.close(); if (this.offers().some((q) => !/^s\d$/.test(q.id) && q.price <= S.coins)) this.market(); }); });
    s.button(0, -top + 62, 240, 80, 'side', say(ctx, W.back), () => { s.close(); this.teach(); }, { size: 28 });
  }
  private buy(id: string, price: number): void {
    const { S, ctx } = this; S.coins -= price; hear(ctx, 'coins'); if (id === 'nail') { S.nail++; hear(ctx, 'nail'); } else if (id === 'beam') { const w = [-2, 2, -1, 1, 0].filter((h) => !this.town.where.slice(1).includes(h)).sort((a, b) => this.town.cols[0][a + 2].length - this.town.cols[0][b + 2].length)[0]; this.town.cols.push([[], [], [], [], []]); this.town.where.push(w); hear(ctx, 'hang3'); this.once('beam', W.tBeam); } else if (/^s\d$/.test(id)) { let n = 1; const all = [...hung(this.town), ...this.basket]; while (all.includes(`${id}-${n}`)) n++; this.basket.push(`${id}-${n}`); this.once('stone', W.tStone); } else { this.basket.push(id); this.once('basket', W.tBasket); }
    this.changed();
  }
  /** One house: its weight now, who is here, who sleeps here. */
  private card(id: string): void {
    const { ctx, town } = this, s = this.desk.sheet(140), shut = (): void => { s.close(); }; s.back = shut; hear(ctx, 'tap'); s.plate('paper', 0, -462, 712, 356, -1); s.pic(picOf(id), -272, -390, isCharm(id) ? 88 : 126, isCharm(id) ? 96 : 122, 3); s.button(306, -330, 72, 68, 'side', '', shut, { icon: 'tick' });
    if (isStone(id) || isCharm(id)) { s.text(-190, -384, isStone(id) ? say(ctx, W.stone, stoneWeight(id)) : say(ctx, W.jin, weight(id, 0, {})), 30, { at: 'left' }); if (isStone(id) && find(town, id)) s.button(160, -580, 260, 78, 'side', say(ctx, W.toBag), () => { take(town, id); this.basket.push(id); s.close(); this.changed(); }, { size: 27 }); return; }
    const k = kindOf(id), at = find(town, id), now = at ? this.shown.at[id] : HOUSE[k].w; s.text(-194, -346, say(ctx, NAME[k]), 33, { at: 'left', font: 'title' }); s.text(-194, -388, say(ctx, W.jin, now) + (HOUSE[k].earn ? '    ' + say(ctx, W.brings, at ? earns(town, id, this.day) : HOUSE[k].earn) : ''), 26, { at: 'left', color: '#a8701c' }); s.text(-194, -432, say(ctx, NOTE[k]), 25, { at: 'left', align: 'left', width: 520 });
    const live = k === 'hut' ? FOLKS.filter((f) => town.home[f] === Number(id.slice(3))) : at ? FOLKS.filter((f) => town.home[f] !== undefined && whereabouts(town, f, this.p, this.day) === id).slice(0, 9) : [], line = s.text(0, -590, live.length ? say(ctx, k === 'hut' ? W.who : LINES[live[0]][Math.floor(this.time) % LINES[live[0]].length]) : '', 25, { width: 640, color: '#6a4a72' });
    const gap = Math.min(68, 650 / Math.max(1, live.length)); let rows: Hot[] = []; live.forEach((f, i) => { const x = -306 + i * gap, back = s.plate('slot', x, -512, 66, 88, 1), p = s.pic('p-' + f, x, -510, 58, 66, 3); s.hot(x, -512, 66, 88, [back, p], () => { line.setText(say(ctx, FOLKN[f]) + ' : ' + say(ctx, LINES[f][Math.floor(this.time) % LINES[f].length])); for (const h of rows) { h.off = true; for (const a of h.parts) a.kill(); } s.hots = s.hots.filter((h) => !h.off); rows = []; if (k !== 'hut' || this.run) return; const huts = [1, 2, 3, 4, 5, 6, 7].filter((n) => 'hut' + n !== id && find(town, 'hut' + n)); huts.forEach((n, j) => { const full = FOLKS.filter((q) => town.home[q] === n).length >= 3, hx = -306 + live.length * 68 + 22 + j * 70, b = s.plate(full ? 'grey' : 'lit', hx, -512, 68, 88, 1), a = s.pic('hut' + n, hx, -510, 62, 60, 3); rows.push(s.hot(hx, -512, 68, 88, [b, a], () => { if (full) { line.setText(say(ctx, W.bed)); hear(ctx, 'no'); return; } town.home[f] = n; hear(ctx, 'hello'); s.close(); this.changed(); this.see(3); })); }); }); });
  }
  private hopes(): void {
    if (this.run) return; const { ctx, S } = this, s = this.desk.over('#2a1c38', 0.5), here = FOLKS.filter((f) => this.town.home[f] !== undefined); s.back = () => s.close(); s.plate('paper', 0, 0, 700, 900, 0); s.text(0, 384, `${say(ctx, W.wishes)}  ${S.wishes.length} / 18`, 38, { font: 'title' }); const who = s.text(0, -152, '', 30, { font: 'title', color: '#b2457a' }), what = s.text(0, -230, '', 27, { width: 600 }), line = s.text(0, -318, '', 25, { width: 600, color: '#6a4a72' });
    const show = (f: Folk): void => { who.setText(say(ctx, FOLKN[f])); what.setText(say(ctx, WISH[f])); line.setText(say(ctx, LINES[f][S.day % LINES[f].length])); }; here.forEach((f, i) => { const x = -270 + (i % 6) * 108, y = 270 - Math.floor(i / 6) * 128, ok = S.wishes.includes(f), b = s.plate(ok ? 'lit' : 'slot', x, y, 102, 120, 1), p = s.pic('p-' + f, x, y + 2, 82, 92, 3); if (ok) s.pic('tick', x + 32, y - 38, 38, 38, 5); s.hot(x, y, 102, 120, [b, p], () => show(f)); }); const f = here.find((q) => !S.wishes.includes(q)) ?? here[0]; if (f) show(f); else what.setText(say(ctx, W.wishHow)); s.button(0, -390, 240, 80, 'main', say(ctx, W.ok), () => s.close(), { size: 29, color: '#fff4e0' });
  }
  private pause(): void {
    const { ctx, keep } = this; if (this.pausing) return; this.pausing = true; const s = this.desk.over('#2a1c38', 0.55), shut = (): void => { this.pausing = false; ctx.platform.mayLeave(false); s.close(); }; ctx.platform.mayLeave(true); s.back = shut; const free = this.how.mode === 'second', y0 = free ? 60 : 0; s.plate('paper', 0, 0, 540, 600 + y0 * 3, 0); s.text(0, 232 + y0 * 1.5, say(ctx, W.rest), 38, { font: 'title' });
    s.button(0, 138 + y0 * 1.5, 400, 88, 'main', say(ctx, W.back), shut, { size: 31, color: '#fff4e0' }); const b = s.button(0, 38 + y0 * 1.5, 400, 82, 'side', ' ', () => { keep.sound = !keep.sound; store(ctx, keep); tune(ctx, keep.sound); t.setText(label()); }, { size: 28 }), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`, t = b.parts[1]; t.setText(label()); s.button(0, -58 + y0 * 1.5, 400, 82, 'side', say(ctx, W.help), () => helpSheet(this.desk, ctx), { size: 28 }); let y = -154 + y0 * 1.5;
    if (free) { s.button(0, y, 400, 82, 'side', say(ctx, W.letters), () => { const q = this.desk.over(); q.plate('paper', 0, 60, 660, 340, 0); q.text(0, 170, say(ctx, W.copyThis), 28, { width: 580 }); const f = ctx.ui.input({ anchor: 'center', dy: 56, width: 560, onEnter: () => undefined } as never); f.value = pack(this.town); const end = (): void => { (f as unknown as { remove?(): void; kill?(): void }).remove?.(); (f as unknown as { kill?(): void }).kill?.(); q.close(); }; q.back = end; q.button(0, -50, 240, 80, 'main', say(ctx, W.ok), end, { size: 28, color: '#fff4e0' }); }, { size: 28 }); y -= 96; }
    s.button(0, y, 400, 82, 'side', say(ctx, W.leave), () => { this.save(); ctx.goto('title'); }, { size: 28 });
  }

  // ───────── Teaching ─────────
  private learn(k: string): void { if (!this.keep.tips.includes(k)) { this.keep.tips.push(k); store(this.ctx, this.keep); } if (this.hintKey === k) { this.clearHint(); this.teach(); } }
  private once(k: string, t: T3): void { if (!this.keep.tips.includes(k)) { this.keep.tips.push(k); this.tell(say(this.ctx, t), 7); } }
  private after(): void { if (this.town.cols.length > 1 && this.town.cols.slice(1).some((b) => b.flat().length)) this.once('knot', W.tKnot); }
  private clearHint(): void { this.hintBack?.kill(); this.hintText?.kill(); this.hintBack = this.hintText = null; this.hintKey = ''; this.hand.visible = false; for (const a of this.marks) a.kill(); this.marks = []; }
  private line(t: string): void { this.hintBack?.kill(); this.hintText?.kill(); const text = this.ctx.world.spawn({ x: 0, y: 0, text: { text: t, size: 28, font: 'text', color: PAL.ink, width: 600 }, layer: 126 }), h = Math.max(76, Math.round((text.height + 42) / 10) * 10), y = -372 + h / 2; text.y = y + 1; this.hintText = text; this.hintBack = this.ctx.world.spawn({ x: 0, y, image: plate(this.ctx, 'paper', 690, h), size: { width: 690, height: h }, layer: 125 }); }
  private tell(t: string, sec: number): void { this.clearHint(); this.line(t); this.hintKey = '!'; this.flash = sec; }
  private note(dt: number): void { if (this.hintKey === '!' && (this.flash -= dt) <= 0) { this.clearHint(); if (!this.run) this.teach(); } if (this.hand.visible) { const u = (this.time * 0.55) % 1.35, q = Math.min(1, u), s = q * q * (3 - 2 * q), a = this.trayPics[0]?.a, o = this.woods[0] && this.hook(0, this.hintKey === 'bread' ? 1 : -1); if (!a || !o || this.grab) { this.hand.alpha = 0; return; } this.hand.alpha = u < 1.2 ? 1 : 0; this.hand.x = a.x + (this.sx(o.x) - a.x) * s + 20; this.hand.y = a.y + (this.sy(o.y - 40) - a.y) * s - 30; } }
  /** The one thing to do next, as long as somebody needs telling. */
  private teach(): void {
    if (this.hintKey === '!' || this.run || this.desk?.stack.length > 1 || this.grab) return; const { S, keep, ctx } = this, known = (k: string): boolean => keep.tips.includes(k), set = (k: string, t: T3, hand = false, mark?: Hot | null): void => { if (this.hintKey === k) return; this.clearHint(); this.hintKey = k; this.line(say(ctx, t)); this.hand.visible = hand; if (hand) this.hand.alpha = 0; if (mark) this.marks.push(ctx.world.spawn({ x: mark.x + mark.w / 2 - 14, y: mark.y + mark.h / 2 - 10, shape: { kind: 'circle', radius: 14, color: '#ffd24a' }, layer: 130 })); };
    if (!this.story) { this.clearHint(); return; } if (S.step === 0 && !find(this.town, 'hut1')) return set('hut', W.tHut, true); if (S.step === 0 && !find(this.town, 'bread')) return set('bread', W.tBread, true);
    if (S.step === 0 && worst(this.shown) > FINE) return set('in', W.tIn); if (!known('dots') && S.day === 1) return set('dots', W.tDots); if (!hung(this.town).length) return set('one', W.hangOne); if (!known('watch')) return set('watch', W.tWatch, false, this.watch); if (this.hintKey) this.clearHint();
    const buy = this.offers().filter((o) => !/^s\d$/.test(o.id)); if (buy.length && this.shop) { if (buy.some((o) => o.price <= S.coins)) { if (!known('shop2')) { set('shop', W.tShop, false, this.shop); } else this.marks.push(ctx.world.spawn({ x: this.shop.x + 62, y: this.shop.y + 34, shape: { kind: 'circle', radius: 14, color: '#ffd24a' }, layer: 130 })); if (S.step > 1 && !known('shop2')) keep.tips.push('shop2'); } else if (S.step < 3) set('more', W.tMore, false, this.watch); }
  }
}
export function helpSheet(desk: Desk, ctx: Ctx): void {
  const s = desk.over('#2a1c38', 0.5), ts = HELP.map((l) => s.text(-286, 0, say(ctx, l), 25, { width: 572, at: 'left', align: 'left' })), total = ts.reduce((a, t) => a + t.height + 18, 0), h = Math.min(1250, Math.round(total + 230)); let y = h / 2 - 116; s.back = () => s.close(); s.plate('paper', 0, 0, 690, h, 0); s.text(0, h / 2 - 62, say(ctx, W.help), 36, { font: 'title' }); for (const t of ts) { t.y = y - t.height / 2; y -= t.height + 18; } s.button(0, -h / 2 + 62, 250, 80, 'main', say(ctx, W.ok), () => s.close(), { size: 29, color: '#fff4e0' });
}
export { fresh2 };
