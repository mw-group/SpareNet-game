// The law of the yard, without pictures: a sun that walks, boxes that throw shadows, neighbours who want things back.
// Lengths are steps; x is 0 in the middle, y is 0 on the ground. The sun starts on the left.

export type Kind = 'stool' | 'crate' | 'tub' | 'plank' | 'broom' | 'mat';
/** Width and height. `light` things are pushed by the wind, nothing may stand on a `thin` one. */
export const THINGS: Record<Kind, { w: number; h: number; light?: boolean; thin?: boolean }> = {
  stool: { w: 1, h: 0.8 }, crate: { w: 1.2, h: 1.2 }, tub: { w: 1.6, h: 0.5 }, plank: { w: 3, h: 0.2, light: true }, broom: { w: 0.3, h: 2.2, light: true, thin: true }, mat: { w: 1.8, h: 0.9, light: true },
};
export type Name = 'sesame' | 'persimmon' | 'tofu';
/** How many seconds of sun each cat sleeps through. */
export const SLEEPER: Record<Name, number> = { sesame: 2, persimmon: 3, tofu: 5 };
export const HALF = 6.5, POINTS = [-0.5, 0, 0.5], CLEAR = 0.85, WARN = 3, LAID = 0.3;

export interface Thing { id: number; kind: Kind; x: number; y: number; w: number; h: number; until: number; fallen?: boolean }
/** What stands there anyway: washing on a line, a parasol. */
export interface Fixed { kind: 'sheet' | 'parasol'; x: number; y: number; w: number; h: number }
export interface Cat { name: Name; x: number; hot: number; cool: number; awake: boolean; /** Head, belly, tail: which of them lie in shade. */ shade: boolean[]; slept: number; /** Seconds of unbroken sleep. */ run: number }
export interface Special { fixed?: Fixed[]; /** Somebody walks through at these seconds. */ walkers?: number[]; /** Gusts at these seconds. */ gusts?: number[]; /** From, to: a cloud before the sun. */ cloud?: [number, number][]; /** Which cat turns over, when, and how far. */ turn?: { cat: number; at: number; by: number } }
export interface Kit { borrow: number; rope: number }
export type News = { what: 'gone' | 'warn' | 'slip' | 'gust' | 'along' | 'land'; id: number } | { what: 'wake' | 'sleep' | 'twitch' | 'turn'; cat: number };
export interface Spot { x: number; y: number; ok: boolean; /** Slides off to this place. */ slip: boolean; w: number; h: number }

/** The sun's height in degrees: 20 in the morning on the left, 160 in the evening on the right. */
export const sunAt = (t: number, len: number): number => 20 + (140 * Math.min(1, Math.max(0, t / len)));
/** Where on the ground the shadow of a box begins and ends. */
export function shadow(o: { x: number; y: number; w: number; h: number }, deg: number): [number, number] {
  const k = 1 / Math.tan((deg * Math.PI) / 180), low = o.y * k, top = (o.y + o.h) * k;
  return [o.x - o.w / 2 + Math.min(low, top), o.x + o.w / 2 + Math.max(low, top)];
}
export const WALKER = { w: 1, h: 2.1, speed: 1.1 };
/** Where the walker of second `at` stands at second t, or null. */
export function walkerAt(at: number, t: number, len: number): number | null { const x = -HALF - 1 + (t - at) * WALKER.speed; void len; return t >= at && x < HALF + 1 ? x : null; }

type Box = { x: number; y: number; w: number; h: number };
/** Where a thing comes to rest if it is let go above x. */
export function rest(kind: Kind, x: number, things: Thing[], cats: { x: number }[], rope = 0, self = -1): Spot {
  const { w, h } = THINGS[kind], half = w / 2; x = Math.max(-HALF + half, Math.min(HALF - half, x));
  const under = things.filter((o) => o.id !== self && Math.abs(o.x - x) < (o.w + w) / 2 - 0.02), top = under.reduce((m, o) => Math.max(m, o.y + o.h), 0), spot: Spot = { x, y: top, ok: true, slip: false, w, h };
  if (!top) { if (cats.some((c) => Math.abs(c.x - x) < CLEAR + half - 0.001)) spot.ok = false; return spot; }
  const on = under.filter((o) => Math.abs(o.y + o.h - top) < 0.03), l = Math.min(...on.map((o) => o.x - o.w / 2)), r = Math.max(...on.map((o) => o.x + o.w / 2)), more = rope * w * 0.1;
  if (on.some((o) => THINGS[o.kind].thin)) { spot.ok = false; return spot; }
  if (x >= l - more && x <= r + more) return spot;
  // Slides off, away from the middle of what it stood on, and lies there flat. Never onto a cat.
  const width = Math.max(w, h), sides = x < l ? [-1, 1] : [1, -1];
  for (const s of sides) { const at = s < 0 ? l - width / 2 - 0.05 : r + width / 2 + 0.05; if (Math.abs(at) + width / 2 <= HALF && !cats.some((c) => Math.abs(c.x - at) < CLEAR + width / 2) && !things.some((o) => o.y < LAID && Math.abs(o.x - at) < (o.w + width) / 2)) return { x: at, y: 0, ok: true, slip: true, w: width, h: LAID }; }
  spot.ok = false; return spot;
}
/** After something is taken away: all above it come down calmly, and what would come down on a cat is taken along. */
export function settle(things: Thing[], cats: { x: number }[]): { kept: Thing[]; along: Thing[]; moved: Thing[] } {
  const list = things.map((o) => ({ ...o })).sort((a, b) => a.y - b.y), kept: Thing[] = [], along: Thing[] = [], moved: Thing[] = [];
  for (const o of list) {
    const y = kept.filter((q) => Math.abs(q.x - o.x) < (q.w + o.w) / 2 - 0.02 && q.y + q.h <= o.y + 0.03).reduce((m, q) => Math.max(m, q.y + q.h), 0);
    if (y < o.y - 0.01) { if (y < 0.05 && cats.some((c) => Math.abs(c.x - o.x) < 0.62 + o.w / 2)) { along.push(o); continue; } o.y = y; moved.push(o); }
    kept.push(o);
  }
  return { kept, along, moved };
}
export interface Stretch { from: number; to: number; things: Thing[] }

export class Yard {
  t = 0;
  things: Thing[] = [];
  readonly cats: Cat[];
  readonly news: News[] = [];
  /** Longest time in which all cats lay in shade at once. */
  best = 0;
  used = 0;
  private together = 0;
  private id = 1;
  private warned = new Set<number>();
  readonly len: number;
  readonly special: Special;
  readonly kit: Kit;
  constructor(len: number, cats: { name: Name; x: number }[], special: Special, kit: Kit) { this.len = len; this.special = special; this.kit = kit; this.cats = cats.map((c) => ({ ...c, hot: 0, cool: 0, awake: false, shade: [true, true, true], slept: 0, run: 0 })); for (const c of this.cats) c.shade = POINTS.map((p) => this.dark(c.x + p, 0, [])); }
  get slept(): number { return this.cats.reduce((s, c) => s + c.slept, 0); }
  spot(kind: Kind, x: number): Spot { return rest(kind, x, this.things, this.cats, this.kit.rope); }
  /** Puts a thing down; false if it cannot stand there. */
  put(kind: Kind, x: number): Thing | null {
    const s = this.spot(kind, x); if (!s.ok) return null;
    const o: Thing = { id: this.id++, kind, x: s.x, y: s.y, w: s.w, h: s.h, until: this.t + this.kit.borrow, fallen: s.slip };
    this.things.push(o); this.used++; if (s.slip) this.news.push({ what: 'slip', id: o.id }); return o;
  }
  /** What will stand there from now on, one stretch after another. `more`: a thing that is only being thought of. */
  ahead(more?: { kind: Kind; spot: Spot }): Stretch[] {
    let list = [...this.things], from = this.t; const out: Stretch[] = [], at = this.cats;
    if (more) list.push({ id: -1, kind: more.kind, x: more.spot.x, y: more.spot.y, w: more.spot.w, h: more.spot.h, until: this.t + this.kit.borrow });
    for (;;) {
      const next = list.reduce((m, o) => Math.min(m, o.until), Infinity), to = Math.min(next, this.len); if (to > from) out.push({ from, to, things: list });
      if (next >= this.len) return out;
      list = settle(list.filter((o) => o.until > next + 1e-6), at).kept; from = to;
    }
  }
  /** Where cat i lies at second t. */
  catX(i: number, t: number): number { const { turn } = this.special, c = this.cats[i]; return turn && turn.cat === i && t >= turn.at && this.t < turn.at ? c.x + turn.by : c.x; }
  /** Whether the point x of the ground is in shade at second t, with these things about. */
  dark(x: number, t: number, things: Box[], walkers = true): boolean {
    const s = this.special; if (s.cloud?.some(([a, b]) => t >= a && t < b)) return true;
    const deg = sunAt(t, this.len), hit = (o: Box): boolean => { const [l, r] = shadow(o, deg); return x >= l && x <= r; };
    return things.some(hit) || !!s.fixed?.some(hit) || (walkers && !!s.walkers?.some((at) => { const wx = walkerAt(at, t, this.len); return wx !== null && hit({ x: wx, y: 0, w: WALKER.w, h: WALKER.h }); }));
  }
  /** Whether cat i lies cool at second t: two of its three points. */
  cool(i: number, t: number, things: Box[]): boolean { const x = this.catX(i, t); let n = 0; for (const p of POINTS) if (this.dark(x + p, t, things, false)) n++; return n >= 2; }
  step(dt: number): void {
    if (this.t >= this.len) return;
    const { news, special, len } = this, was = this.t; this.t = Math.min(len, was + dt); const t = this.t, passed = (at: number): boolean => was < at && t >= at;
    for (const o of this.things) if (t > o.until - WARN && !this.warned.has(o.id)) { this.warned.add(o.id); news.push({ what: 'warn', id: o.id }); }
    const over = this.things.filter((o) => o.until <= t); if (over.length) { for (const o of over) news.push({ what: 'gone', id: o.id }); this.fall(this.things.filter((o) => o.until > t)); }
    for (const at of special.gusts ?? []) if (passed(at)) {
      news.push({ what: 'gust', id: 0 });
      // Light things with nothing on them go half a step to the right, unless somebody lies there.
      for (const o of this.things) if (THINGS[o.kind].light && !o.fallen && !this.things.some((q) => q !== o && Math.abs(q.y - o.y - o.h) < 0.03 && Math.abs(q.x - o.x) < (q.w + o.w) / 2)) {
        const x = Math.min(HALF - o.w / 2, o.x + 0.5), base = this.things.filter((q) => q !== o && Math.abs(q.y + q.h - o.y) < 0.03 && Math.abs(q.x - o.x) < (q.w + o.w) / 2);
        if (this.things.some((q) => q !== o && q.y < o.y + o.h - 0.02 && q.y + q.h > o.y + 0.02 && Math.abs(q.x - x) < (q.w + o.w) / 2)) continue;
        if (!o.y ? this.cats.some((c) => Math.abs(c.x - x) < 0.62 + o.w / 2) : x > Math.max(...base.map((q) => q.x + q.w / 2)) + 0.25) continue;
        o.x = x;
      }
    }
    const { turn } = special; if (turn) { if (passed(turn.at - 5)) news.push({ what: 'twitch', cat: turn.cat }); if (passed(turn.at)) { this.cats[turn.cat].x += turn.by; news.push({ what: 'turn', cat: turn.cat }); } }
    let all = true; this.cats.forEach((c, i) => {
      c.shade = POINTS.map((p) => this.dark(c.x + p, t, this.things)); const cool = c.shade.filter(Boolean).length >= 2;
      if (cool) { c.hot = Math.max(0, c.hot - dt * 2); if (c.awake && (c.cool += dt) >= 2) { c.awake = false; c.hot = 0; news.push({ what: 'sleep', cat: i }); } }
      else { all = false; c.cool = 0; if (!c.awake && (c.hot += dt) >= SLEEPER[c.name]) { c.awake = true; c.run = 0; news.push({ what: 'wake', cat: i }); } }
      if (!c.awake) { c.slept += dt; c.run += dt; }
    });
    this.together = all ? this.together + dt : 0; this.best = Math.max(this.best, this.together);
  }
  private fall(list: Thing[]): void { const s = settle(list, this.cats); this.things = s.kept; for (const o of s.along) this.news.push({ what: 'along', id: o.id }); for (const o of s.moved) this.news.push({ what: 'land', id: o.id }); }
}
