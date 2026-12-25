// On the road: the helper walks with the pot, the lid is set, the weather comes. Then the village at dusk, where the embers go into cold stoves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, GOLD, INK, PANE, picture, POT } from './art';
import { clamp, Sheet, Stage } from './kit';
import { FUEL, HOUSES, STOVE, STRETCHES, WET, windows, type Mile } from './rules';
import { hear, strum } from './sounds';
import { advice, BAG, begin, count, enough, feed, gifts, keep, kept, litIn, load, mileAt, morning, onIce, roadOf, step, still, take, type Kept, type Walk } from './store';
import { HOUSE, LAMP, NIGHT, ROADS, say, SIGHT, VILLAGE, W } from './words';

/** What each road looks like: 0 slope, 1 forest, 2 stone, 3 water and meadow, 4 snow. */
export const GROUND: number[][] = [[0], [0, 3], [2, 1], [3, 2], [0, 3], [3, 0], [2, 1], [2, 0], [4, 2], [2, 1], [4, 4], [4, 4]];
/** Width of a mile on the screen, and how many units are walked in a second. */
const MILE = 4000, PACE = 165, BRISK = 2;
const FOOT = -205, WX = -230, WS = 0.86;
const dice = (a: number, b: number): number => { let h = Math.imul(a + 7, 374761393) + Math.imul(b + 3, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

/** The helper with pot, lid, fire and light, moved as one. */
export class Helper {
  readonly parts: Actor[]; private step = 0; private last = 4; private thick: number; readonly me: Actor; readonly lid: Actor; readonly fire: Actor; readonly lit: Actor; readonly glow: Actor; x: number; y: number; private s: Stage; readonly size: number; facing = 1;
  constructor(s: Stage, k: Kept, x: number, foot: number, size: number, layer: number) {
    this.s = s; this.size = size; this.x = x; this.y = foot + 156 * size; this.thick = k.cloth ? 1 : 0; for (let i = 0; i < 5; i++) picture(s.ctx, `me${this.thick}-${i}`); this.glow = s.pic('glow', x, this.y, layer - 0.5, size); this.me = s.pic(`me${this.thick}-4`, x, this.y, layer, size);
    this.parts = [this.glow, this.me, s.pic(`pot${k.glaze}${k.cord}`, x, this.y, layer + 0.1, size), (this.fire = s.pic('fire', x, this.y, layer + 0.2, size)), (this.lid = s.pic('lid', x, this.y, layer + 0.3, size)), s.pic('arms', x, this.y, layer + 0.4, size), (this.lit = s.pic('lit', x, this.y, layer + 0.5, size))]; for (const a of this.parts) a.state.sx = a.scaleX; this.set(0, 0.7);
  }
  /** How the pot looks: lid at 0, 1, 2 and fire from 0 to 1. */
  set(lid: number, fire: number): void {
    const z = this.size, f = this.facing, at = (a: Actor, x: number, y: number): void => { a.x = this.x + x * z * f; a.y = this.y - y * z; }; at(this.me, 0, 0); at(this.parts[2], POT[0], POT[1] - 6); at(this.fire, POT[0], POT[1] - 34); at(this.parts[5], 0, 0); at(this.lit, 0, 0); at(this.glow, POT[0], POT[1] - 20);
    if (lid === 0) { at(this.lid, POT[0], POT[1] - 40); this.lid.angle = 0; } else if (lid === 1) { at(this.lid, POT[0] - 8, POT[1] - 48); this.lid.angle = 22 * f; } else { at(this.lid, POT[0] + 42, POT[1] - 16); this.lid.angle = -74 * f; }
    for (const a of this.parts) a.scaleX = (a.state.sx as number) * f; const shine = [0.24, 0.62, 1][lid] * (0.25 + 0.75 * fire) * (fire > 0 ? 1 : 0); this.fire.alpha = lid ? clamp(fire * 1.6, 0, 1) : clamp(fire, 0, 0.35); this.lit.alpha = shine; this.glow.alpha = shine * 0.85; this.glow.scaleX = this.glow.scaleY = (this.glow.state.sx as number) * (0.7 + shine * 0.55);
  }
  walk(d: number): boolean { this.step += d; const n = Math.floor(this.step / (34 * this.size)) % 4; if (n !== this.last) { this.last = n; this.me.setImage(`me${this.thick}-${n}`); return n === 0 || n === 2; } return false; }
  stand(): void { if (this.last !== 4) { this.last = 4; this.me.setImage(`me${this.thick}-4`); } }
}

/** One layer of the land, laid beside its mirror image without end. */
class Band {
  private list: Actor[]; private names: string[]; private s: Stage; constructor(s: Stage, name: string, y: number, layer: number, private slow: number, private at?: (x: number) => string) { this.s = s; this.list = [0, 1, 2].map(() => s.pic(name, 0, y, layer)); this.names = this.list.map(() => name); }
  move(way: number): void { const off = way * this.slow, first = Math.floor((off - 850) / 1698 + 0.5); this.list.forEach((a, i) => { const n = first + i; a.x = n * 1698 - off; a.scaleX = Math.abs(a.scaleX) * (n % 2 ? -1 : 1); if (this.at) { const name = this.at((n * 1698) / this.slow); if (name !== this.names[i]) { this.names[i] = name; picture(this.s.ctx, name); a.setImage(name); } } }); }
}

export function roadScene(ctx: Ctx): void { const k = kept(ctx); if (!k.walk) { ctx.goto('map'); return; } if (k.walk.at === 'village') { ctx.goto('village'); return; } new Road(ctx, k, k.walk); }

class Road {
  readonly s: Stage; private L: number; private road: Mile[]; private ground: number; private bands: Band[] = []; private me: Helper; private going = false; private brisk = false; private down = 0; private away = false; private over = false; private late = 0; private snow: boolean;
  private near = new Map<string, { a: Actor[]; x: number; slow: number }>(); private rain: Actor[]; private dusk: Actor; private night: Actor; private frost: Actor; private gusts: Actor[]; private wet = 0; private windy = 0; private shine = 0.4; private puffs: Actor[]; private puff = 0; private crackle = 0; private oldman: Actor | null = null;
  private hud = new Sheet(); private coals: Actor[] = []; private bar!: Actor; private hand!: Actor; private marker!: Actor; private notch: Actor[] = []; private nums: Actor[] = []; private tip: Sheet | null = null; private tipLeft = 0; private point: Actor | null = null; private sig = ''; private loops: { r: { volume: number }; w: { volume: number } }; private told = new Set<string>(); private stepSound: string; private clock = 0;
  constructor(readonly ctx: Ctx, readonly k: Kept, readonly w: Walk) {
    const s = this.s = new Stage(ctx), g = this.ground = GROUND[w.st][w.way]; this.L = s.lang; this.road = roadOf(w); this.snow = g === 4; s.steer = true; s.menu = false; ctx.platform.mayLeave(true); clear(ctx, 'sky' + g, 'far' + g, 'near' + g, 'path' + g, 'rain', 'snow', 'night', 'dusk', 'frost'); ctx.audio.music(null, { fade: 1 });
    s.pic('sky' + g, 0, 0, 0); const lake = w.st === 10 && w.way === 0; this.bands = [new Band(s, 'far' + g, 70, 1, 0.05), new Band(s, 'near' + g, -20, 2, 0.24), new Band(s, 'path' + g, FOOT - 117, 4, 1, lake ? (x) => (x < 4 * MILE - 500 ? 'ice' : 'path' + g) : undefined)]; this.stepSound = g === 4 ? 'snow' : g === 3 ? 'plank' : g === 2 ? 'stone' : 'mud';
    for (let i = 0; i < 4; i++) { const m = s.pic('mist', -700 + i * 460, -70 + (i % 2) * 90, i % 2 ? 1.5 : 3.6, 1.1 + 0.2 * i); m.state.v = 7 + i * 3; m.alpha = 0.75; }
    this.mist = s.sheet.actors.slice(-4); this.me = new Helper(s, k, WX, FOOT, WS, 6); if (w.with) { this.oldman = s.pic('lampman', WX - 150, FOOT + 156 * WS, 5.8, WS); }
    this.rain = [0, 1].map((i) => s.pic(this.snow ? 'snow' : 'rain', 0, i * 980, 8)); this.gusts = [0, 1, 2, 3, 4].map((i) => s.pic('gust', -800 + i * 400, -120 + ((i * 137) % 330), 8.1)); this.puffs = [0, 1, 2].map(() => { const p = s.pic('puff', 0, 0, 6.8, 0.5); p.alpha = 0; return p; });
    this.dusk = s.pic('dusk', 0, 0, 8.4); this.night = s.pic('night', 0, 0, 8.6); const full = ctx.screen.full; this.frost = s.pic('frost', 0, 0, 12); this.frost.scaleX *= full.width / 1280; this.frost.scaleY *= full.height / 720; const r = ctx.audio.loop('rain', { volume: 0 }), v = ctx.audio.loop('wind', { volume: 0 }); this.loops = { r: r, w: v };
    this.draw(); ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.1)) }); ctx.platform.event('level_start', { stretch: w.st + 1, road: w.way });
    if (w.with && w.pos === 0) this.hint('with', 5); else if (!k.shown.includes('walk')) { this.hint('walk', 99); this.point = s.pic('point', 40, FOOT - 20, 40); }
  }
  private mist: Actor[] = [];
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  private hint(key: string, secs = 4.5): void { if (this.told.has(key)) return; this.told.add(key); this.line(this.t(key), secs); }
  /** One line on its own plate above the road. */
  private line(text: string, secs: number): void { const s = this.s, keepIt = s.sheet; this.tip?.kill(); s.sheet = this.tip = new Sheet(); const p = s.plate('chip', -20, 206, 860, 66, 24), x = s.text(-20, 206, text, 28, CREAM, 25, { width: 820, max: 2 }); if (x.height > 44) { p.kill(); s.plate('chip', -20, 206, 860, 92, 24); } void s.fade(this.tip.actors.slice(), 0.25); s.sheet = keepIt; this.tipLeft = secs; }
  private learned(key: string): void { if (!this.k.shown.includes(key)) { this.k.shown.push(key); this.save(); } }
  private save(): void { keep(this.ctx, this.k); }

  // ───────── What stands on the screen's edge ─────────

  private draw(): void {
    const { s, w, k } = this, before = s.sheet; this.hud.kill(); this.nums = []; s.sheet = this.hud = new Sheet(); const n = this.road.length, cw = Math.min(92, 860 / n), x0 = -40 - (n * cw) / 2;
    s.plate('strip', -40, 306, n * cw + 86, 88, 20); this.road.forEach((_q, i) => { const m = mileAt(w, i), x = x0 + (i + 0.5) * cw; const h = 8 + (m.cold - 4) * 4.4; s.box(x - cw * 0.3, 274 + h / 2, 11, h, m.cold > 11 ? '#d8f0fa' : m.cold > 7 ? '#a9d3e6' : '#7fa9be', 21, 3); if (m.rain) s.pic('i-rain', x + 8, 310, 21, 0.82); if (m.wind) s.pic('i-wind', x + 8, 310, 21, 0.82); s.box(x + cw / 2, 272, 4, 12, '#8fa3ae', 21, 2); }); s.pic('i-house', x0 + n * cw + 18, 306, 21, 0.62); this.marker = s.box(x0, 270, 16, 16, '#ff9a3f', 22, 8); this.marker.state.x0 = x0; this.marker.state.cw = cw;
    s.button(577, 306, 92, 78, '', 20, 'menu', () => this.pause(), { icon: 'i-menu', back: true });
    // Warmth: a hand and how much is left in it.
    s.plate('strip', -580, 30, 92, 340, 20); s.pic('i-hand', -580, 164, 21, 0.95); s.plate('hole', -580, 0, 34, 236, 21); this.bar = s.box(-580, 0, 22, 224, '#ffb25e', 22, 8);
    // The lid with its three notches.
    s.plate('strip', 577, 30, 118, 390, 20); this.notch = [0, 1, 2].map((i) => { const y = -92 + i * 122, p = s.plate(i === w.lid ? 'lit' : 'hole', 577, y, 104, 114, 21); s.pic('i-lid' + i, 577, y + 12, 22, 1.05); s.print(577, y - 40, W[['shut', 'half', 'open'][i]][this.L], 24, CREAM, 22, 96); this.ctx.world.spawn({ x: 577, y: y, tags: ['button', 'lid' + i] }); return p; });
    // Fire: one ember is one window.
    s.plate('strip', 236, -306, 420, 88, 20); this.coals = []; for (let i = 0; i < HOUSES; i++) { s.pic('i-ash', 62 + i * 70, -306, 21, 0.92); this.coals.push(s.pic('i-coal', 62 + i * 70, -306, 22, 1.05)); } if (k.numbers) { this.nums = [s.print(-580, -160, '', 28, CREAM, 23, 90, INK), s.print(236, -250, '', 28, CREAM, 23, 160, INK)]; }
    s.button(520, -306, 120, 88, '', 20, 'walk', () => this.set(!this.going), { icon: this.going ? 'i-stand' : 'i-go' });
    this.bag(); s.sheet = before;
  }
  private lidLook(): void { const { s, w } = this, before = s.sheet; s.sheet = this.hud; this.notch.forEach((p, i) => { p.kill(); this.notch[i] = s.plate(i === w.lid ? 'lit' : 'hole', 577, -92 + i * 122, 104, 114, 21); }); s.sheet = before; }
  private slots = new Sheet();
  private bag(): void {
    const { s, w } = this, before = s.sheet; this.slots.kill(); s.sheet = this.slots = new Sheet(); const have = [0, 1, 2, 3].filter((f) => count(w, f)); s.plate('strip', -300, -306, 620, 88, 20); s.print(-566, -292, this.t('pack'), 24, CREAM, 21, 84); s.print(-566, -322, `${load(w)}/${BAG}`, 24, load(w) >= BAG ? GOLD : '#a9bac2', 21, 80);
    have.forEach((f, i) => { const x = -456 + i * 122, c = s.plate('card', x, -306, 114, 80, 21), wet = w.bag.find((b) => b.f === WET); const all = [c, s.pic('fuel' + f, x - 8, -300, 22, 0.86)]; if (count(w, f) > 1) all.push(s.print(x + 32, -282, '×' + count(w, f), 24, INK, 23, 44)); if (f === WET && wet) for (let q = 0; q < 3; q++) s.box(x - 20 + q * 20, -338, 14, 7, wet.dry >= q + 0.97 ? '#ef7d33' : '#a9bac2', 23, 3); s.press(all, 114, 80, 'fuel' + f, () => this.burn(f), { quiet: true }); }); s.sheet = before;
  }

  // ───────── What the player does ─────────

  private set(on: boolean): void { if (this.over || this.going === on) return; this.going = on; if (on) { this.learned('walk'); if (this.point) { this.point.kill(); this.point = null; } if (this.told.has('walk')) this.tipLeft = Math.min(this.tipLeft, 0.4); } const { s } = this, before = s.sheet; s.sheet = this.hud; const old = this.hud.actors.filter((a) => a.alive && a.x === 520 && a.y < -290); old.forEach((a) => a.kill()); s.button(520, -306, 120, 88, '', 20, 'walk', () => this.set(!this.going), { icon: on ? 'i-stand' : 'i-go' }); s.sheet = before; }
  private lid(n: number): void { n = clamp(n, 0, 2); if (this.over || n === this.w.lid) return; this.w.lid = n; hear(this.ctx, 'lid', { volume: 0.45, rate: 0.9 + n * 0.12 }); this.lidLook(); if (n) { this.learned('lid'); if (this.point && this.k.shown.includes('walk')) { this.point.kill(); this.point = null; this.tipLeft = Math.min(this.tipLeft, 2.5); } } }
  private burn(f: number): void { if (this.over) return; const r = feed(this.w, f); if (r === 'none') return; if (r === 'full') { hear(this.ctx, 'nope', { volume: 0.4 }); this.line(this.t('brim'), 2.5); return; } hear(this.ctx, 'feed', { volume: 0.7 }); this.learned('feed'); const { s, me } = this; for (let i = 0; i < 6; i++) { const p = s.pic('spark', me.fire.x, me.fire.y, 9, 0.8), a = (i - 2.5) * 22; void s.run(0.9, (q) => { p.x = me.fire.x + a * q; p.y = me.fire.y + 130 * q - 40 * q * q; p.alpha = 1 - q; if (q >= 1) p.kill(); }); } this.bag(); this.save(); }
  private pick(mile: number): void {
    if (this.over || this.w.taken.includes(mile)) return; const f = this.road[mile].find; if (!take(this.w, mile)) { hear(this.ctx, 'nope', { volume: 0.4 }); this.line(this.t('full'), 3); return; } hear(this.ctx, 'pick', { volume: 0.7 }); const o = this.near.get('find' + mile), { s } = this; this.near.delete('find' + mile);
    if (o) { const [a, ...rest] = o.a; rest.forEach((q) => q.kill()); const x = a.x, y = a.y; void s.run(0.4, (q) => { a.x = x + (-456 - x) * q; a.y = y + (-300 - y) * q + Math.sin(q * 3.14) * 60; if (q >= 1) { a.kill(); this.bag(); } }); } else this.bag();
    this.tipLeft = Math.min(this.tipLeft, 0.3); if (f === WET) this.hint('wet', 5); else if (!this.k.shown.includes('feed')) this.hint('feed', 6); this.save();
  }
  private pause(): void {
    const { s, k, ctx } = this; if (this.over || s.depth) return; this.set(false); s.open((close) => {
      s.box(0, 0, 1720, 1000, '#1d2a36', 50).alpha = 0.6; s.plate('card', 0, 0, 620, 560, 51); s.print(0, 212, this.t('pause'), 46, INK, 52, 560); s.text(0, 152, this.t('kept'), 26, '#4f626e', 52, { width: 540, max: 2 }); s.button(0, 62, 440, 92, this.t('resume'), 52, 'resume', close, { look: 'primary', first: true, back: true });
      s.button(0, -40, 440, 84, `${this.t('numbers')}  ${this.t(k.numbers ? 'yes' : 'no')}`, 52, 'numbers', () => { k.numbers = !k.numbers; this.save(); close(); this.draw(); }, { size: 28 }); s.button(0, -136, 440, 84, this.t('restart'), 52, 'restart', () => { k.walk = null; this.save(); ctx.goto('map'); }, { size: 28 }); s.button(0, -228, 440, 76, this.t('home'), 52, 'home', () => { this.save(); ctx.goto('title'); }, { size: 28 });
    });
  }
  /** Bending over the pot: the road waits meanwhile. */
  private look(): void {
    const { s, w } = this; if (this.over || s.depth) return; this.set(false); s.open((close) => {
      const v = s.box(0, 0, 1720, 1000, '#16202a', 50); v.alpha = 0.82; s.press([v], 1720, 1000, 'close', close, { first: true, back: true, quiet: true }); s.pic('deeppot', 0, 40, 51, 1.15); const n = Math.round((w.fire / 98) * 30); for (let i = 0; i < n; i++) { const a = i * 2.4, r = 30 * Math.sqrt(i) + 6; s.pic('i-coal', Math.cos(a) * r, 40 + Math.sin(a) * r, 52, 1.1); } s.plate('chip', 0, -296, 560, 64, 53); for (let i = 0; i < 6; i++) { const q = s.pic('i-house', -150 + i * 60, -296, 54, 0.8); q.alpha = i < windows(w.fire) ? 1 : 0.22; }
    });
  }
  private input(dt: number): void {
    const { input } = this.ctx, p = input.pointer, { w, s } = this; if (s.depth) { this.down = 0; this.brisk = false; return; }
    if (p.pressed) { this.away = Math.abs(p.x) > 500 || p.y > 250 || p.y < -255; this.down = 0; if (!this.away) { let hit = false; this.near.forEach((o, key) => { if (key.startsWith('find') && Math.hypot(o.a[0].x - p.x, o.a[0].y - p.y) < 80) { hit = true; this.pick(+key.slice(4)); } }); if (hit) this.away = true; else this.set(p.x > WX - 60); } }
    if (p.down || p.pressed) { this.down += dt; if (Math.abs(p.x - 577) < 72 && p.y > -156 && p.y < 214) this.lid(p.y > 91 ? 2 : p.y > -31 ? 1 : 0); } else this.down = 0;
    const st = input.stick('walk').x; if (st > 0.5) this.set(true); else if (st < -0.5) this.set(false); this.held = st > 0.5 ? this.held + 1 : 0; this.brisk = (p.down && !this.away && this.down > 0.35) || this.held > 26 || input.down('hurry');
    if (input.pressed('open')) this.lid(w.lid + 1); if (input.pressed('shut')) this.lid(w.lid - 1); [0, 1, 2, 3].forEach((f) => { if (input.pressed('f' + (f + 1))) this.burn(f); }); if (input.pressed('feed')) { const f = [2, 1, 0, 3].find((q) => count(w, q) && w.fire + FUEL[q].fire <= 98); if (f !== undefined) this.burn(f); else if (w.bag.length) this.burn(w.bag[0].f); } if (input.pressed('back')) this.pause();
    const use = input.pressed('use'); if (use || input.pressed('pick')) { const f = [...this.near.keys()].find((key) => key.startsWith('find')); if (f) this.pick(+f.slice(4)); else if (use) this.look(); }
  }
  private held = 0;

  // ───────── Every moment ─────────

  private tick(dt: number): void {
    const { w, ctx, s, me } = this; this.clock += dt; if (!this.over) this.input(dt); const paused = s.depth > 0; let d = 0;
    if (!this.over && !paused) {
      if (this.going) {
        d = PACE * (this.brisk ? BRISK : 1) * dt; let left = d / MILE; while (left > 1e-9 && !this.over) { const to = Math.floor(w.pos + 1e-9) + 1, piece = Math.min(left, to - w.pos); const got = step(this.k, w, piece); left -= piece; if (to - w.pos < 1e-7) { w.pos = to; this.save(); } if (got === 'dry') { this.line(this.t('dry'), 3); hear(ctx, 'crackle', { volume: 0.7 }); this.bag(); } else if (got) { this.fail(got); break; } if (w.pos >= this.road.length) { this.arrive(); break; } }
        if (me.walk(d)) hear(ctx, w.st === 10 && w.way === 0 && w.pos < 4 ? 'stone' : this.stepSound, { volume: 0.22, rate: 0.92 + ctx.random.next() * 0.16 });
      } else { me.stand(); if (still(w, dt)) this.fail('froze'); }
      if ((this.late += dt) > 4) { this.late = 0; this.save(); }
    } else if (paused) me.stand();
    this.scenery(dt); this.show(dt); if (!this.over && !paused) this.advise();
  }
  private scenery(dt: number): void {
    const { w, s } = this, way = w.pos * MILE; this.bands.forEach((b) => b.move(way)); for (const m of this.mist) { m.x -= (m.state.v as number) * dt + (this.going ? 0.3 : 0); if (m.x < -1350) m.x += 2700; }
    const g = this.ground, tree = [['bare', 'bare2', 'rock', 'pine2'], ['pine', 'pine2', 'pine', 'bare2'], ['rock', 'rock', 'bare2', 'pine2'], ['reed', 'reed', 'bare2', 'rock'], ['snowrock', 'pine2', 'snowrock', 'bare2']][g], want = new Set<string>(), end = this.road.length * MILE;
    // Trees behind the path, grass before it, a cairn at every mile, something to see and something to find in between.
    const put = (key: string, x: number, slow: number, make: () => Actor[]): void => { const at = (x - way) * slow; if (Math.abs(at + (slow === 1 ? WX : 0)) > 1100) return; want.add(key); if (!this.near.has(key)) this.near.set(key, { a: make(), x: x, slow: slow }); };
    for (let i = Math.floor((way - 2000) / 420); i < (way + 2000) / 420; i++) { const r = dice(i, w.st * 7 + w.way); if (r > 0.16) put('tree' + i, i * 420 + r * 260, 0.62, () => { const q = tree[Math.floor(dice(i, 91) * 4)], z = (q.endsWith('rock') ? 0.5 : 0.8) + dice(i, 5) * 0.5, [, h] = picture(this.ctx, q); return [s.pic(q, 0, FOOT + 78 + (h / 2 - 14) * z, 3 + dice(i, 8) * 0.4, z)]; }); }
    for (let i = Math.floor((way - 1100) / 520); i < (way + 1100) / 520; i++) { const r = dice(i, 40 + w.st); put('front' + i, i * 520 + r * 300, 1.35, () => [s.pic('front' + (g === 4 ? 3 : Math.floor(r * 2.9)), 0, -262 - r * 40, 7, 1.1 + r * 0.6)]); }
    for (let i = 1; i <= this.road.length; i++) put('cairn' + i, i * MILE, 1, () => (i === this.road.length ? [s.pic('house1', 0, FOOT + 190, 4.5, 1.1), s.pic('house0', 0, FOOT + 170, 4.4, 1)] : [s.pic('cairn', 0, FOOT + 88, 4.6, 1)]));
    this.road.forEach((m, i) => { if (m.find >= 0 && !w.taken.includes(i)) put('find' + i, (i + 0.62) * MILE, 1, () => { const y = FOOT - 2, a = s.pic('fuel' + m.find, 0, y, 6.9, 1.05), c = s.pic('ring', 0, y, 6.85, 1); c.scaleX *= 1.16; c.scaleY *= 0.88; c.alpha = 0.85; this.ctx.world.spawn({ x: 0, y: 0 }).kill(); return [a, c]; }); const sight = this.sight(i); if (sight) put('sight' + i, (i + 0.27) * MILE, 1, () => { const name = 's-' + sight[1], [, h] = picture(this.ctx, name); return [s.pic(name, 0, FOOT + 62 + h * 0.56, 4.5, 1.15)]; }); });
    this.near.forEach((o, key) => { if (!want.has(key)) { o.a.forEach((a) => a.kill()); this.near.delete(key); return; } const x = (o.x - way) * o.slow + (o.slow === 1 ? WX : 0); o.a.forEach((a, i) => { a.x = x + (key.startsWith('cairn') && o.a.length > 1 ? i * 250 : 0); }); if (key.startsWith('sight') && x < 120 && x > -400) { const i = +key.slice(5); if (!w.seen.includes(i)) { w.seen.push(i); const q = this.sight(i); if (q && this.tipLeft < 1) this.line(q[2][this.L], 4.2); } } }); void end;
  }
  /** About two sights on every three miles, none twice on one road. */
  private sight(i: number): (typeof SIGHT)[number] | null { const all = SIGHT.filter((v) => v[0] === 0 || v[0] === this.ground), n = (this.w.st * 5 + this.w.way * 3 + i * (this.ground ? 5 : 3)) % all.length; return i % 3 === 2 && this.road.length > 6 ? null : all[n]; }
  private show(dt: number): void {
    const { w, s, me, ctx } = this, n = this.road.length, m = mileAt(w, Math.floor(w.pos)), soft = Math.min(1, dt * 1.6), day = w.pos / n; this.wet += ((m.rain ? 1 : 0) - this.wet) * soft; const ahead = w.pos % 1 > 0.6 && mileAt(w, Math.min(n - 1, Math.floor(w.pos) + 1)).wind ? 0.3 : 0; this.windy += ((m.wind ? 1 : 0) - this.windy) * soft;
    for (const r of this.rain) { r.y -= (this.snow ? 90 : 760) * dt; r.x = this.snow ? Math.sin(this.clock * 0.5) * 14 - this.windy * 20 : 0; if (r.y < -980) r.y += 1960; r.alpha = this.snow ? 0.75 : this.wet; } this.gusts.forEach((q, i) => { q.x -= (560 + i * 70) * dt; if (q.x < -1150) { q.x = 1150; q.y = -130 + ctx.random.next() * 340; } q.alpha = this.windy * 0.85; });
    const want = [0.28, 0.62, 1][w.lid] * (0.35 + 0.65 * (w.fire / 98)); this.shine += (want - this.shine) * Math.min(1, dt * 3); const dark = this.over ? 1 : clamp((day - 0.35) / 0.6, 0, 1); this.dusk.alpha = 0.32 * clamp((day - 0.15) / 0.5, 0, 1); this.night.x = me.glow.x; this.night.y = me.glow.y; this.night.alpha = dark * (this.over ? 0.98 : 0.9); const z = (1 + this.shine * 0.85) * 1; this.night.scaleX = this.night.scaleY = (this.night.state.z ??= this.night.scaleX) as number * z; me.set(w.lid, w.fire / 98); me.glow.alpha *= 0.6 + 0.4 * dark; me.parts.forEach((a) => { if (a !== me.lid) a.angle = -5 * this.windy; }); this.frost.alpha = 0.9 * clamp((78 - w.heat) / 66, 0, 1);
    this.coals.forEach((c, i) => { c.alpha = clamp((w.fire - i * STOVE) / STOVE, 0, 1) ** 1.5; }); const h = 224 * (w.heat / 100); if (this.bar.alive) { this.bar.scaleY = Math.max(0.01, h / 224); this.bar.y = -112 + h / 2; } if (this.marker.alive) this.marker.x = (this.marker.state.x0 as number) + w.pos * (this.marker.state.cw as number); if (this.nums.length) { this.nums[0].setText(String(Math.ceil(w.heat))); this.nums[1].setText(String(Math.floor(w.fire))); }
    if (!this.over && w.bag.some((b) => b.f === WET)) { const sig = w.bag.filter((b) => b.f === WET).map((b) => Math.floor(b.dry + 0.03)).join(); if (sig !== this.sig) { this.sig = sig; this.bag(); } }
    // Breath shows while the lid is shut.
    this.puff += dt; if (this.puff > 2.6 && w.lid < 2 && !this.over) { this.puff = 0; const p = this.puffs[0]; this.puffs.push(this.puffs.shift()!); void s.run(1.8, (q) => { p.x = me.x + 52 * WS + 70 * q; p.y = me.y + 76 * WS + 22 * q; p.alpha = (w.lid ? 0.3 : 0.75) * Math.sin(q * Math.PI); p.scaleX = p.scaleY = 0.3 + 0.5 * q; }); }
    // Embers are heard: quick and dry while strong, long pauses when weak.
    this.crackle -= dt; if (this.crackle < 0 && w.fire > 0) { this.crackle = (0.16 + 1.9 * (1 - w.fire / 98) ** 1.6) * (0.5 + ctx.random.next()); hear(ctx, 'crackle', { volume: (0.1 + 0.16 * (w.fire / 98)) * [0.7, 1, 1.3][w.lid], rate: 1.1 + ctx.random.next() * 0.9 }); }
    this.loops.r.volume = this.snow ? 0 : 0.34 * this.wet; this.loops.w.volume = 0.05 + 0.4 * this.windy + ahead * 0.6; if (this.oldman) { this.oldman.x += ((w.pos < 3 ? WX - 150 : -1200) - this.oldman.x) * Math.min(1, dt * 0.8); this.oldman.y = FOOT + 156 * WS; }
    if (this.tip) { this.tipLeft -= dt; if (this.tipLeft <= 0) { const t = this.tip; this.tip = null; const keepIt = s.sheet; s.sheet = t; void s.run(0.3, (q) => t.actors.forEach((a) => { if (a.alive) a.alpha = Math.min(a.alpha, 1 - q); })).then(() => t.kill()); s.sheet = keepIt; } }
    if (this.point) { const q = (this.clock % 2) / 2; if (!this.k.shown.includes('walk')) { this.point.x = 40 + 20 * Math.sin(q * 6.28); } else { this.point.x = 500; this.point.y = -100 + 122 * Math.min(1, q * 1.6); } this.point.alpha = q > 0.85 ? (1 - q) / 0.15 : 1; if (this.k.shown.includes('walk') && this.w.pos > 1) { this.point.kill(); this.point = null; this.tipLeft = Math.min(this.tipLeft, 0.5); } }
  }
  /** Words for something met the first time, and warnings. */
  private advise(): void {
    const { w, k } = this, i = Math.floor(w.pos), next = this.road[i + 1] ? mileAt(w, i + 1) : null, part = w.pos - i; if (w.st === 0 && w.pos > 0.18 && w.pos < 0.9 && !k.shown.includes('lid') && !this.point) { this.hint('first', 99); this.point = this.s.pic('point', 500, -80, 40); }
    if (next && part > 0.55 && w.st < 5) { if (next.rain && !mileAt(w, i).rain && w.lid > 0) this.hint('rain'); if (next.wind && !mileAt(w, i).wind) this.hint('wind', 5); } if (w.heat < 26) this.hint('cold', 3); if (w.fire < 15) this.hint('low', 3); if (onIce(w)) this.hint('ice', 4); if (!k.shown.includes('find') && [...this.near.entries()].some(([key, o]) => key.startsWith('find') && o.a[0].x < 150)) { this.set(false); this.hint('find', 99); this.learned('find'); }
  }

  // ───────── The end of the road ─────────

  private arrive(): void { this.over = true; this.going = false; this.me.stand(); const { ctx, k, w, s } = this; if (enough(k, w)) { w.at = 'village'; this.save(); const v = s.box(0, 0, 1720, 1000, '#16202a', 70); v.alpha = 0; void s.run(1.1, (q) => { v.alpha = q; }, 0.4).then(() => ctx.goto('village')); } else this.fail('short'); }
  private fail(why: 'out' | 'froze' | 'short'): void {
    if (this.over && why !== 'short') return; this.over = true; this.going = false; const { ctx, k, w, s, me } = this; me.stand(); hear(ctx, 'dark', { volume: 0.7 }); k.fails[w.st]++; const f = k.fails[w.st], a = advice(w); k.walk = null; this.save(); ctx.platform.event('level_end', { stretch: w.st + 1, result: why }); this.tip?.kill(); this.tip = null; this.hud.kill(); this.slots.kill(); this.point?.kill(); this.point = null; this.coals = []; this.nums = []; this.draw = () => undefined; this.bag = () => undefined; this.lidLook = () => undefined; this.line(this.t(why), 99);
    const o = s.pic('lampman', -1000, FOOT + 156 * WS, 9.4, WS), g = s.pic('glow', -1000, FOOT + 120, 9.3, 0.8); g.alpha = 0.7; void s.run(3, (q) => { o.x = -1000 + 620 * q; g.x = o.x + 60; }, 0.6).then(() => s.open(() => {
      this.tipLeft = 0; s.box(0, 0, 1720, 1000, '#16202a', 50).alpha = 0.55; s.plate('card', 0, -20, 880, 430, 51); s.pic('oldman', -310, 0, 52, 1.05); const text = f >= 2 ? LAMP.third : LAMP[a.key]; s.text(120, 90, say(text, this.L, a.mile), 34, INK, 52, { width: 520, max: 4 }); if (f === 1) s.text(120, -26, LAMP.second[this.L], 26, '#5d7482', 52, { width: 520, max: 2 });
      const two = STRETCHES[w.st].roads.length > 1; s.button(two ? -10 : 110, -146, two ? 270 : 360, 92, this.t('again'), 52, 'again', () => { begin(k, w.st, w.way); keep(ctx, k); ctx.goto('road'); }, { look: 'primary', first: true }); if (two) s.button(280, -146, 270, 92, ROADS[w.st][1 - w.way][this.L], 52, 'other', () => { begin(k, w.st, 1 - w.way); keep(ctx, k); ctx.goto('road'); }, { size: 28 });
    }));
  }
}

// ───────── The village at dusk ─────────

const HX = [-505, -305, -100, 105, 305, 505], HF = [-88, -52, -96, -50, -92, -56], HZ = 0.98, HH = [190, 210, 180];
/** Six houses in a row; returns what lights each window. */
export function village(s: Stage, st: number, lit: boolean[], layer: number): { shine: (i: number, wait?: number) => void; at: (i: number) => { x: number; y: number } } {
  const snow = st >= 8, kind = (i: number): number => (i * 2 + st) % 3, at = (i: number): { x: number; y: number } => { const h = kind(i), [a, b] = PANE[h]; return { x: HX[i] + a * HZ, y: HF[i] + (HH[h] / 2 - 12 - b) * HZ }; };
  const shine = (i: number, wait = 0): void => { const p = at(i), all = [s.pic('window', p.x, p.y, layer + 0.3, HZ), s.pic('floorlight', HX[i] + 6, HF[i] - 16, layer + 0.05, 1), s.pic('smoke', HX[i] + 14, HF[i] + HH[kind(i)] * HZ + 42, layer - 0.1, 1)]; if (wait >= 0) void s.fade(all, 1, wait); };
  for (let i = 0; i < 6; i++) { const h = kind(i), y = HF[i] + (HH[h] / 2 - 12) * HZ; s.pic('house' + h, HX[i], y, layer, HZ); if (snow) s.pic('snowroof' + h, HX[i], y, layer + 0.1, HZ); if (lit[i]) shine(i, -1); } if (lit.every(Boolean)) s.pic('rooflamp', HX[2] + 100, 96, layer + 0.4, 1.2); return { shine: shine, at: at };
}
export function dusk(s: Stage, st: number, alpha: number): void { const g = st >= 8 ? 4 : GROUND[st][0]; clear(s.ctx, 'sky' + g, 'far' + g, 'path' + g, 'dusk'); s.pic('sky' + g, 0, 0, 0); s.pic('far' + g, 0, 90, 1); s.pic('dusk', 0, 0, 1.5).alpha = alpha; s.pic('path' + g, 0, -300, 2); s.pic('dusk', 0, 0, 2.5).alpha = alpha * 0.8; }

export function villageScene(ctx: Ctx): void {
  const k = kept(ctx), w = k.walk; if (!w || w.at !== 'village') { ctx.goto('map'); return; }
  const s = new Stage(ctx), L = s.lang, t = (key: string, ...v: (string | number)[]): string => say(W[key], L, ...v); ctx.platform.mayLeave(true); ctx.audio.music(null); dusk(s, w.st, 0.62); const st = w.st, v = village(s, st, k.lit[st], 3), me = new Helper(s, k, -590, -236, 0.66, 6); let busy = false, part = new Sheet(), over = false; const outer = s.sheet;
  for (let i = 0; i < 6; i++) if (!k.lit[st][i]) { const f = s.pic('stand' + ((i + st) % 4), HX[i] - 58 + (i % 3) * 52, HF[i] + 22, 3.2, 0.85); f.state.home = i; }
  ctx.world.spawn({ x: 0, y: 0, update: () => me.set(busy ? 2 : 1, w.fire / 98) });
  const words = (face: string | null, text: string): void => { part.kill(); s.sheet = part = new Sheet(); const wide = ends() ? 760 : 1040, x = ends() ? -210 : -20; s.plate('card', x, -302, wide, 104, 20); if (face) s.pic(face, x - wide / 2 + 66, -290, 21, 0.62); s.text(x + (face ? 56 : 0), -302, text, 28, INK, 21, { width: wide - (face ? 190 : 60), max: 3 }); if (ends()) s.button(440, -302, 360, 100, t('night'), 20, 'night', night, { look: 'primary', size: 34, first: true }); coals(); s.sheet = outer; };
  const ends = (): boolean => windows(w.fire) < 1 || k.lit[st].every(Boolean); const coals = (): void => { s.plate('strip', 0, 306, 420, 84, 20); for (let i = 0; i < 6; i++) { s.pic('i-ash', -174 + i * 70, 306, 21, 0.9); const a = clamp((w.fire - i * 15) / 15, 0, 1); if (a > 0) s.pic('i-coal', -174 + i * 70, 306, 22, 1.05).alpha = a >= 1 ? 1 : a * 0.5; } };
  s.plate('chip', -470, 306, 300, 72, 20); s.print(-470, 306, VILLAGE[st][L], 38, CREAM, 21, 280);
  const pour = (i: number): void => {
    if (busy || over) return; if (k.lit[st][i]) { words(`folk${(st * 5 + i) % 12}`, HOUSE[st][i][L]); return; } if (windows(w.fire) < 1) { hear(ctx, 'nope', { volume: 0.4 }); words(null, t('few')); return; }
    busy = true; const from = me.x, to = HX[i] - 40, span = Math.min(1.1, 0.25 + Math.abs(to - from) / 700); me.facing = to < from ? -1 : 1; let last = 0;
    void s.run(span, (q) => { me.x = from + (to - from) * q; me.walk(Math.abs(to - from) * (q - last)); last = q; }).then(() => { me.stand(); me.facing = 1; w.fire -= STOVE; k.lit[st][i] = true; w.order.push(i); keep(ctx, k); hear(ctx, 'feed', { volume: 0.7 }); const p = v.at(i), sx = me.x + 30, sy = me.y + 20;
      for (let q = 0; q < 9; q++) { const c = s.pic('spark', sx, sy, 7, 1.3); c.alpha = 0; void s.run(0.7, (z) => { c.alpha = z > 0 && z < 1 ? 1 : 0; c.x = sx + (p.x - sx) * z; c.y = sy + (p.y - sy) * z + Math.sin(z * Math.PI) * 60; if (z >= 1) c.kill(); }, q * 0.06); }
      return s.run(1.05, () => undefined); }).then(() => { v.shine(i, 0); strum(ctx, w.order.length - 1); for (const a of outer.actors) if (a.alive && a.state.home === i) { void s.run(0.7, (q) => { a.alpha = 1 - q; }); } busy = false; words(`folk${(st * 5 + i) % 12}`, HOUSE[st][i][L]); const dark = [0, 1, 2, 3, 4, 5].filter((q) => !k.lit[st][q]).sort((a, b) => Math.abs(a - i) - Math.abs(b - i)); s.focus(ends() ? { x: 440, y: -302 } : { x: HX[dark[0]], y: HF[dark[0]] + 90 }); if (k.lit[st].every(Boolean)) { const lamp = s.pic('rooflamp', HX[2] + 100, 96, 3.4, 1.2); void s.fade([lamp], 1.2, 0.5); } });
  };
  for (let i = 0; i < 6; i++) { const hit = s.box(HX[i], HF[i] + 90, 190, 210, '#ffffff', 2.9); hit.alpha = 0.01; s.press([hit], 180, 200, 'house' + i, () => pour(i), { quiet: true, first: i === 2 }); }
  const night = (): void => {
    if (over) return; over = true; const all = k.lit[st].every(Boolean), host = w.order[0] ?? k.lit[st].findIndex(Boolean); hear(ctx, 'morning', { volume: 0.6 }); ctx.platform.event('level_end', { stretch: st + 1, windows: w.order.length }); const near = w.way === 0 && STRETCHES[st].roads.length > 1, before = k.far; morning(k, w); keep(ctx, k);
    s.open(() => { s.box(0, 0, 1720, 1000, '#16202a', 50).alpha = 0.66; s.plate('card', 0, 20, 960, 560, 51); s.pic(`folk${(st * 5 + Math.max(0, host)) % 12}`, -350, 130, 52, 1.15); s.text(100, 160, NIGHT[st][L], 32, INK, 52, { width: 640, max: 5 }); for (let i = 0; i < 6; i++) { const q = s.pic('i-house', -110 + i * 76, 30, 52, 1); q.alpha = k.lit[st][i] ? 1 : 0.22; }
      s.text(0, -50, t(all ? 'all' : 'rest'), 28, '#4f626e', 52, { width: 860, max: 2 }); s.pic('i-gift', -190, -98, 52, 0.8); s.print(-20, -98, t('thanks', gifts(k)), 30, INK, 52, 280); if (near) s.text(0, -140, t('early'), 25, '#4f626e', 52, { width: 880, max: 1 }); s.button(0, -210, 440, 80, t('leave'), 52, 'leave', () => ctx.goto(before < 12 && k.far >= 12 ? 'down' : 'map'), { look: 'primary', first: true }); });
  };
  words(null, (litIn(k, st) ? '' : t('arrive') + (L === 0 ? ' ' : '')) + t('pour'));
}
