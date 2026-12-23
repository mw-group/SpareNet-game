// What stands over the race: place, round, time, the thing one holds, the map, and short words in the middle.
// With two players each half has its own, and the map stands between them.

import type { Actor, Ctx } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import { CAST, type RiderId } from './cast';
import { COLORS, METAL } from './look';
import { LEVELS, THINGS, type Race, type Thing } from './rules';
import { markAt, type Track } from './track';
import { clock, langOf, LIGHT, rect, write, type Lang } from './ui';
import { TEXT } from './words';

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** What a person holds and what sticks on their face, place, round, time. */
export class Hud {
  private lang: Lang; private place: Actor; private of: Actor; private lap: Actor; private time: Actor; private best: Actor; private slot: Actor; private icon: Actor | null = null; private shown: Thing | null = null; private spun = 0;
  private hint: Actor | null = null; private bar: Actor; private barBack: Actor; private words: { a: Actor; t: number; life: number }[] = []; private seen: Record<string, string> = {}; private level = 0; private placeWas = 0; private tick = 0; private bump = 0; private pop = 0; private note: Actor | null = null; private noteT = 0; private useHint: Actor | null = null; private ask: Actor; private dots: Actor[]; private stars = -1; private starPop = 0;
  /** `x` is the middle of this player's part of the screen, `w` its width. */
  constructor(private ctx: Ctx, private race: Race, private me: number, private x: number, private w: number, private keys: (() => string) | null, private useKey: (() => string) | null) {
    const lang = (this.lang = langOf(ctx)), l = x - w / 2 + 18, r = x + w / 2 - 18, s = skin(ctx, METAL), pause = w > 600 ? 54 : 0;
    s.panel({ x: l + 74 + pause, y: 230, width: 148, height: 62, style: 'glass', layer: 70 });
    this.place = write(ctx, l + 44 + pause, 230, '1', 46, { ...LIGHT, color: COLORS.gold, layer: 72 });
    this.of = write(ctx, l + 107 + pause, 242, '', 17, { ...LIGHT, layer: 72 });
    this.lap = write(ctx, l + 107 + pause, 218, '', 17, { ...LIGHT, layer: 72 });
    s.panel({ x: r - 65, y: 230, width: 130, height: 62, style: 'glass', layer: 70 });
    this.time = write(ctx, r - 65, 242, '0:00.00', 20, { ...LIGHT, layer: 72 });
    this.best = write(ctx, r - 65, 216, '', 14, { ...LIGHT, layer: 72, color: '#cfe6ff' });
    this.slot = s.panel({ x: x + 4, y: 222, width: 78, height: 78, style: 'slot', layer: 70 });
    this.ask = write(ctx, x + 4, 222, '?', 40, { color: '#cdb98a', layer: 72 }); this.ask.alpha = 0.55;
    s.panel({ x: l + pause + 52, y: 185, width: 104, height: 22, style: 'glass', layer: 70 });
    this.dots = [0, 1, 2, 3, 4].map((i) => ctx.world.spawn({ x: l + pause + 14 + i * 19, y: 185, layer: 72, shape: { kind: 'circle', radius: 7, color: COLORS.gold } }));
    const low = -246;
    this.barBack = rect(ctx, x, low, 170, 11, '#26304ab0', 71, 5);
    this.bar = rect(ctx, x, low, 164, 7, COLORS.gold, 72, 3);
    if (keys) this.hint = write(ctx, x, low + 42, keys(), w > 600 ? 18 : 15, { ...LIGHT, font: 'text', layer: 72, width: w - 20 });
  }
  private set(a: Actor, key: string, text: string): void { if (this.seen[key] !== text) { this.seen[key] = text; a.setText(text); } }

  /** A word in the upper middle that comes and goes calmly. */
  say(text: string, size = 30, color = COLORS.cream, life = 1.3, more = '', y = 118): void {
    this.words.forEach((w) => { w.life = Math.min(w.life, w.t + 0.12); });
    const a = write(this.ctx, this.x, y, text, size, { ...LIGHT, color, outline: { color: '#26304a', width: 6 }, layer: 95, width: this.w - 30, align: 'center' });
    a.alpha = 0; this.words.push({ a, t: 0, life });
    // A sentence under the word: what a thing is good for.
    if (more) { const b = write(this.ctx, this.x, 86, more, this.w > 600 ? 17 : 15, { ...LIGHT, font: 'text', layer: 90, width: this.w - 30, align: 'center' }); b.alpha = 0; this.words.push({ a: b, t: 0, life }); }
  }

  private picture(k: Thing | null): void {
    if (k === this.shown) return;
    this.shown = k; this.icon?.kill(); this.icon = k ? this.ctx.world.spawn({ x: this.slot.x, y: this.slot.y, layer: 73, image: `t_${k}`, size: { width: 60, height: 60 } }) : null;
  }

  update(dt: number, order: number[]): void {
    const { race, me, lang, ctx } = this, r = race.riders[me], n = order.indexOf(me) + 1;
    if (n !== this.placeWas) { if (this.placeWas) this.bump = 1; this.placeWas = n; }
    this.bump = Math.max(0, this.bump - dt * 2.6);
    this.set(this.place, 'place', String(n)); this.place.scaleX = this.place.scaleY = 1 + this.bump * this.bump * 0.25;
    this.set(this.of, 'of', `/ ${race.riders.length}`);
    this.set(this.lap, 'lap', `${TEXT.lap[lang]} ${clamp(r.lap, 1, race.track.plan.laps)}/${race.track.plan.laps}`);
    // Every new text is a picture sent to the screen: ten a second are enough for the eye.
    this.tick += dt; if (r.time || this.tick > 0.1) { this.tick = 0; this.set(this.time, 'time', clock(r.time || Math.max(0, race.time))); }
    if (r.laps.length) { const each = r.laps.map((t, i) => t - (r.laps[i - 1] ?? 0)); this.set(this.best, 'best', `${TEXT.best[lang]} ${clock(Math.min(...each))}`); }
    if (r.stars !== this.stars) { this.dots.forEach((d, i) => { d.alpha = i < r.stars ? 1 : 0.3; }); if (r.stars) this.starPop = 1; this.stars = r.stars; }
    if (this.starPop) { this.starPop = Math.max(0, this.starPop - dt * 4); const d = this.dots[r.stars - 1]; if (d) d.scaleX = d.scaleY = 1 + this.starPop * 0.8; }
    this.ask.visible = !r.thing;
    if (this.hint && this.keys) this.set(this.hint, 'hint', this.keys());
    if (this.hint && race.time > 4) { this.hint.alpha = Math.max(0, 1 - (race.time - 4) * 2.5); if (race.time > 4.5) { this.hint.kill(); this.hint = null; } }

    // The parcel opens: pictures pass by, ever more slowly, until the right one stands there.
    if (r.thing && r.roll > 0) { this.spun += dt * (4 + r.roll * 12); this.picture(THINGS[Math.floor(this.spun) % THINGS.length]); this.pop = 1; }
    else this.picture(r.thing);
    if (!r.roll) this.pop = Math.max(0, this.pop - dt * 3);
    if (this.icon) this.icon.scaleX = this.icon.scaleY = r.roll > 0 ? 0.8 : 1 + this.pop * this.pop * 0.35;
    const ready = !!r.thing && !r.roll;
    if (ready && this.useKey && !this.useHint) this.useHint = write(ctx, this.slot.x, this.slot.y - 56, this.useKey(), 16, { ...LIGHT, color: COLORS.gold, layer: 73, width: 220 });
    if (!ready && this.useHint) { this.useHint.kill(); this.useHint = null; }

    // A sticky note over part of the view; it lets go and falls.
    if (r.note > 0 && !this.note) { this.note = ctx.world.spawn({ x: this.x, y: 0, layer: 66, image: 't_note', size: { width: 250, height: 250 } }); this.noteT = 0; }
    if (this.note) {
      this.noteT += dt; const off = clamp(1 - r.note / 0.5, 0, 1), on = clamp(this.noteT / 0.12, 0, 1);
      this.note.scaleX = this.note.scaleY = 1.5 - 0.5 * on; this.note.alpha = on * 0.94; this.note.x = this.x - 40 + off * 60; this.note.y = 34 - off * off * 460; this.note.angle = -7 + off * 40;
      if (r.note <= 0) { this.note.kill(); this.note = null; }
    }

    // The bar: what a slide has gathered so far.
    const top = LEVELS[2], want = r.slide ? clamp(r.charge / top, 0, 1) : 0;
    this.level = r.slide ? want : Math.max(0, this.level - dt * 4);
    const color = ['#fff6dc', '#59c8ff', '#ffb52e', '#ff5a78'][r.level];
    if (r.slide && this.seen.color !== color) { this.seen.color = color; this.bar.kill(); this.bar = rect(ctx, this.x, -246, 164, 7, color, 72, 3); }
    this.bar.visible = this.level > 0.02; this.barBack.visible = this.bar.visible;
    this.bar.scaleX = clamp(this.level, 0.001, 1); this.bar.x = this.x - 82 * (1 - this.bar.scaleX);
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
