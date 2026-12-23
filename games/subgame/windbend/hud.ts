// What stands over the race: place, round, time, speed, the map, and short words in the middle.
// With two players each half has its own, and the map stands between them.

import type { Actor, Ctx } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import { CAST, type RiderId } from './cast';
import { COLORS, METAL } from './look';
import type { Race } from './rules';
import { markAt, type Track } from './track';
import { clock, langOf, LIGHT, rect, write, type Lang } from './ui';
import { TEXT } from './words';

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Hud {
  private lang: Lang; private place: Actor; private of: Actor; private lap: Actor; private time: Actor; private best: Actor; private kmh: Actor; private unit: Actor;
  private hint: Actor | null = null; private bar: Actor; private barBack: Actor; private words: { a: Actor; t: number; life: number }[] = []; private seen: Record<string, string> = {}; private shown = 0; private level = 0; private placeWas = 0; private tick = 0; private told = 0; private bump = 0;
  /** `x` is the middle of this player's part of the screen, `w` its width. */
  constructor(private ctx: Ctx, private race: Race, private me: number, private x: number, private w: number, private keys: (() => string) | null) {
    const lang = (this.lang = langOf(ctx)), l = x - w / 2 + 18, r = x + w / 2 - 18, s = skin(ctx, METAL);
    const pause = w > 600 ? 54 : 0;
    s.panel({ x: l + 78 + pause, y: 230, width: 156, height: 62, style: 'glass', layer: 70 });
    this.place = write(ctx, l + 46 + pause, 230, '1', 46, { ...LIGHT, color: COLORS.gold, layer: 72 });
    this.of = write(ctx, l + 112 + pause, 242, '', 17, { ...LIGHT, layer: 72 });
    this.lap = write(ctx, l + 112 + pause, 218, '', 17, { ...LIGHT, layer: 72 });
    s.panel({ x: r - 70, y: 230, width: 140, height: 62, style: 'glass', layer: 70 });
    this.time = write(ctx, r - 70, 242, '0:00.00', 21, { ...LIGHT, layer: 72 });
    this.best = write(ctx, r - 70, 216, '', 14, { ...LIGHT, layer: 72, color: '#bfe3e0' });
    const low = -222;
    this.kmh = write(ctx, x - 12, low, '0', 46, { ...LIGHT, layer: 72 });
    this.unit = write(ctx, x + 58, low - 10, 'km/h', 15, { ...LIGHT, layer: 72 });
    this.barBack = rect(ctx, x, low - 32, 190, 9, '#0f2a33b0', 71, 4);
    this.bar = rect(ctx, x, low - 32, 184, 5, COLORS.gold, 72, 2);
    if (keys) this.hint = write(ctx, x, low + 58, keys(), w > 600 ? 19 : 16, { ...LIGHT, font: 'text', layer: 72, align: 'center', width: ctx.input.device === 'touch' ? 330 : w - 20 }); // On a phone the buttons lie at both sides.
  }
  private set(a: Actor, key: string, text: string): void { if (this.seen[key] !== text) { this.seen[key] = text; a.setText(text); } }

  /** A word in the upper middle that comes and goes calmly. */
  say(text: string, size = 30, color = COLORS.cream, life = 1.3): void {
    this.words.forEach((w) => { w.life = Math.min(w.life, w.t + 0.12); });
    const a = write(this.ctx, this.x, 118, text, size, { ...LIGHT, color, outline: { color: '#12333c', width: 6 }, layer: 90, width: this.w - 30, align: 'center' });
    a.alpha = 0; this.words.push({ a, t: 0, life });
  }

  update(dt: number, order: number[]): void {
    const { race, me, lang } = this, r = race.riders[me], n = order.indexOf(me) + 1;
    if (n !== this.placeWas) { if (this.placeWas) this.bump = 1; this.placeWas = n; }
    this.bump = Math.max(0, this.bump - dt * 2.6);
    this.set(this.place, 'place', String(n)); this.place.scaleX = this.place.scaleY = 1 + this.bump * this.bump * 0.25;
    this.set(this.of, 'of', `/ ${race.riders.length}`);
    this.set(this.lap, 'lap', `${TEXT.lap[lang]} ${clamp(r.lap, 1, race.track.plan.laps)}/${race.track.plan.laps}`);
    // Every new text is a picture sent to the screen: ten a second are enough for the eye, and time and speed take turns.
    this.tick += dt * 20; const turn = Math.floor(this.tick);
    if (r.time || (turn !== this.told && turn & 1)) this.set(this.time, 'time', clock(r.time || Math.max(0, race.time)));
    if (r.laps.length) { const each = r.laps.map((t, i) => t - (r.laps[i - 1] ?? 0)); this.set(this.best, 'best', `${TEXT.best[lang]} ${clock(Math.min(...each))}`); }
    if (this.hint && this.keys) this.set(this.hint, 'hint', this.keys());
    if (this.hint && race.time > 3) { this.hint.alpha = Math.max(0, 1 - (race.time - 3) * 2.5); if (race.time > 3.6) { this.hint.kill(); this.hint = null; } }
    this.shown += (r.v * 3.6 - this.shown) * (1 - Math.exp(-12 * dt));
    if (turn !== this.told && !(turn & 1)) this.set(this.kmh, 'kmh', String(Math.round(this.shown)));
    this.told = turn;
    // The bar: what a slide has built up; else the pull of the calm air behind another bike.
    const want = r.slide ? r.charge : r.burst > 0 ? clamp(r.burst / 1.4, 0, 1) : r.draft;
    this.level += (want - this.level) * (1 - Math.exp(-14 * dt));
    this.bar.visible = this.level > 0.02; this.barBack.visible = this.bar.visible;
    this.bar.scaleX = clamp(this.level, 0.001, 1); this.bar.x = this.x - 92 * (1 - this.bar.scaleX);
    this.words = this.words.filter((w) => { w.t += dt; w.a.alpha = clamp(Math.min(w.t / 0.14, (w.life - w.t) / 0.25), 0, 1); w.a.scaleX = w.a.scaleY = 1 + Math.max(0, 0.14 - w.t) * 1.2; if (w.t < w.life) return true; w.a.kill(); return false; });
  }
}

/** The way seen from above with a dot for everybody. */
export class Chart {
  private dots: Actor[]; private cx: number; private cz: number; private k: number;
  constructor(ctx: Ctx, private race: Race, track: Track, cast: RiderId[], mine: number[], private x: number, private y: number, size: number) {
    const m = track.marks, xs = m.map((q) => q.x), zs = m.map((q) => q.z), a = Math.min(...xs), b = Math.max(...xs), c = Math.min(...zs), d = Math.max(...zs);
    // The same square as in make-maps.py.
    this.cx = (a + b) / 2; this.cz = (c + d) / 2; this.k = (size * 0.86) / Math.max(b - a, d - c);
    ctx.world.spawn({ x, y, image: `map-${track.plan.id}`, size: { width: size, height: size }, layer: 70 }).alpha = 0.85;
    this.dots = cast.map((id, i) => { const own = mine.includes(i), r = own ? 7 : 5; return ctx.world.spawn({ x, y, layer: own ? 74 : 73, shape: { kind: 'circle', radius: r, color: CAST.find((q) => q.id === id)!.color } }); });
    mine.forEach((i) => { const ring = ctx.world.spawn({ x, y, layer: 72, shape: { kind: 'circle', radius: 10, color: '#fffaf0' } }); this.rings.push([i, ring]); });
  }
  private rings: [number, Actor][] = [];
  update(): void {
    this.race.riders.forEach((r, i) => { const m = markAt(this.race.track, r.s); this.dots[i].x = this.x + (m.x - this.cx) * this.k; this.dots[i].y = this.y + (m.z - this.cz) * this.k; });
    for (const [i, a] of this.rings) { a.x = this.dots[i].x; a.y = this.dots[i].y; }
  }
}

/** Three lights that go out one after the other, then green. */
export class Lights {
  private lamps: Actor[]; private plate: Actor; private seen = -1; private gone = 0;
  constructor(ctx: Ctx, private x: number) {
    this.plate = skin(ctx, METAL).panel({ x, y: 128, width: 196, height: 66, style: 'glass', layer: 92 });
    this.lamps = [-1, 0, 1].map((k) => ctx.world.spawn({ x: x + k * 58, y: 128, layer: 94, shape: { kind: 'circle', radius: 21, color: '#ffffff' } }));
    this.lamps.forEach((a) => { a.alpha = 0.14; });
  }
  /** Returns how many lights have just begun to burn (1 to 3), 4 for green, 0 for nothing new. */
  update(time: number, dt: number, ctx: Ctx): number {
    const n = time >= 0 ? 4 : time > -3 ? Math.min(3, Math.floor(time + 3) + 1) : 0;
    let news = 0;
    if (n !== this.seen && n > 0) {
      this.seen = n; news = n;
      const color = n === 4 ? '#5fd17a' : '#ff8a4c';
      this.lamps.forEach((a, i) => { if (n === 4 || i === n - 1) { const { x, y } = a; a.kill(); this.lamps[i] = ctx.world.spawn({ x, y, layer: 94, shape: { kind: 'circle', radius: 21, color } }); } });
    }
    if (n === 4) { this.gone += dt; const a = clamp(1.2 - this.gone, 0, 1); this.plate.alpha = a; this.lamps.forEach((q) => { q.alpha = a; }); }
    return news;
  }
}
