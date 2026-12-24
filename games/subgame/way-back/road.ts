// One road, day by day: walking, putting down and taking up, crows and wind, the door, the end.
import type { Actor } from '../../../engine/api/core';
import { C, FLOOR, lookOf, terrace } from './art';
import { copper, Heap, L, LATER, roadOf, X, Y, type Scene, type Walk } from './common';
import { copy, Rules, WEEK, type Good, type Trip } from './rules';
import { hear } from './sounds';
import { ease } from './stage';
import { ASKS, CLOSING, LEFT, MULE, PLACES } from './words';

export function begin(road: number, good: Good | null, r: Rules): Walk { const t = r.begin(); if (road === 0) r.load(t, true); return { road: road, good: good, box: r.box, t: t, past: [], steps: [], round: null, out: null, moved: 0 }; }

export class Road {
  private readonly s: Scene; private readonly w: Walk; private r: Rules; private readonly o: ReturnType<typeof roadOf>; private readonly way: string; private readonly n: number;
  private body!: Actor; private load!: Actor; private shade!: Actor; private skies: Actor[] = []; private hour = -1;
  private things = new Heap(); private bar = new Heap(); private top = new Heap(); private tip = new Heap(); private tipText = ''; private finger: Actor | null = null; private point: [number, number] | null = null;
  private busy = false; private halt = false; private sure = -1; private lit: (0 | 1 | 2)[] = []; private sheet: Heap | null = null; private held = { x: 0, y: 0 }; private over = false;

  constructor(s: Scene) {
    const { kept, art, ctx } = s; this.s = s; this.w = kept.walk!; this.n = this.w.road; this.o = roadOf(kept, this.n); this.way = this.o.way; this.r = new Rules(this.o, this.w.good, this.w.box); s.steer = false;
    for (let i = 0; i < 4; i++) { const a = s.pic(art.get('sky-' + i), 0, 0, L.sky + i); a.alpha = 0; this.skies.push(a); }
    const look = this.n < LATER ? this.n : lookOf(10 + kept.later!.n); s.pic(art.road(this.way, look), 0, 0, L.ground); this.shade = s.box(0, -40, 1290, 800, '#1d1450', L.house + 4); this.shade.alpha = 0;
    const a = this.spot(0), e = this.spot(this.r.last), last = Math.min(e.x, 640 - 104); s.pic(art.get('camp'), Math.max(a.x, -640 + 100), a.y + 62, L.house); s.pic(art.get(this.n < LATER ? 'house-' + this.n : 'house-' + (kept.later!.n * 3 + 1) % 10), last, e.y + 76, L.house);
    for (let i = 0; i < this.way.length; i++) { const p = this.spot(i); if (this.r.crows(i)) s.pic(art.get('nest'), p.x + 40, p.y - 88, L.sack - 1); }
    this.load = s.pic(art.load(0, false), 0, 0, L.walker); this.body = s.pic(art.get('walker-0'), 0, 0, L.walker + 1); this.stand();
    s.plate('panel', 0, -294, 1284, 136, L.hud - 2);
    this.button(-560, 'put', 'i-put', () => this.shift(1)); this.button(-406, 'take', 'i-take', () => this.shift(-1)); this.button(406, 'rest', 'i-rest', () => void this.rest()); this.button(560, 'undo', 'i-undo', () => this.undo());
    s.button({ x: 592, y: 310, w: 84, h: 76, icon: art.get('bars'), iconSize: 44, layer: L.hud, tag: 'pause', go: () => this.pause() }); s.onBack = () => this.pause();
    for (let i = 0; i < this.way.length; i++) { const p = this.spot(i), h = 250; s.spot({ x: p.x, y: p.y + 10, w: p.w * 4 - 4, h: h, layer: L.ground, tag: 'at' + i, alive: () => true, go: () => this.tap(i) }); }
    s.spot({ x: 0, y: -294, w: 640, h: 120, layer: L.ground + 1, tag: 'bag', alive: () => true, go: () => this.shift(1) });
    s.each(() => this.keys()); s.each(() => { if (!this.finger || !this.point) return; const k = ctx.time.now % 1.6 / 1.6, up = 26 * (1 - ease(Math.min(1, k * 2))); this.finger.x = this.point[0] + 10; this.finger.y = this.point[1] - 40 - up; });
    ctx.platform.event('level_start', { level: this.n + 1 }); this.sky(true); this.show(); s.warm(['walker-1', 'walker-2', 'crow', 'crow-fly', 'paper', 'host-' + Math.min(9, this.n), 'gust', 'walker-sit']);
    if (this.n >= LATER && !this.w.past.length) void this.note(this.askNote()); else if (!this.w.past.length) this.starting();
  }

  // ───────── places ─────────

  private spot(i: number): { x: number; y: number; w: number } { const t = terrace(this.way, i); return { x: X(t.x), y: Y(t.y), w: t.w }; }
  private button(x: number, tag: 'put' | 'take' | 'rest' | 'undo', icon: string, go: () => void): void {
    const { s } = this, { art } = s, word = s.word(tag); s.button({ x: x, y: -294, w: 146, h: 114, layer: L.hud, tag: tag, kind: tag === 'put' ? 'main' : tag === 'take' ? 'gold' : 'button', go: go });
    s.pic(art.get(icon), x, -272, L.hud + 1); s.text(x, -322, word, Math.min(25, 134 / Math.max(1, word.length * (s.lang === 'en' ? 0.56 : 1))), C.ink, L.hud + 1); 
  }
  private stand(at = this.w.t.at): void { const p = this.spot(at); this.pose(p.x, p.y, 1); }
  private pose(x: number, y: number, way: number, frame = 0): void { const { art } = this.s, up = frame ? 4 : 0; this.body.x = x; this.body.y = y + 46; this.body.scaleX = way; this.body.setImage(art.get('walker-' + frame)); this.load.x = x - 34 * way; this.load.y = y + 82 + up; this.load.scaleX = way; }

  // ───────── what is to be seen ─────────

  private sky(at = false): void { const to = Math.floor(this.w.t.day / 3) % 4; if (to === this.hour) return; const from = this.hour < 0 ? to : this.hour; this.hour = to; const dark = [0.05, 0, 0.14, 0.4]; if (at) { this.skies.forEach((a, i) => { a.alpha = i === to ? 1 : 0; }); this.shade.alpha = dark[to]; return; }
    // The new sky comes up over the old one, slowly.
    void this.s.run(2.4, (k) => { if (this.hour !== to) return; this.skies.forEach((a, i) => { a.layer = L.sky + (i === to ? 5 : i === from ? 4 : 0); a.alpha = i === to ? k : i === from ? 1 : 0; }); this.shade.alpha = dark[from] + (dark[to] - dark[from]) * k; }); }
  private show(): void {
    const { s, w, r } = this, { art } = s, t = w.t; this.things.clear(); this.bar.clear(); this.top.clear(); this.lit = r.light(t);
    this.lit.forEach((v, i) => { const p = this.spot(i), wide = p.w * 4 - 12; this.things.add(s.box(p.x, p.y - 2, wide, 16, C.ink, L.light)); this.things.add(s.box(p.x, p.y - 2, wide - 8, 8, v === 2 ? '#7ee081' : v ? '#ffd35c' : '#6a5f94', L.light + 1)); });
    for (let i = 1; i < r.last; i++) {
      const room = r.room(i), p = this.spot(i), n = t.lies[i], need = r.need(i, t.day) + t.owed[i]; if (!room) continue;
      if (r.box === i) this.things.add(s.pic(art.get('chest'), p.x, p.y - 66, L.sack - 1)); else if (room < 8) this.things.add(s.pic(art.get('sheet'), p.x, p.y - 66, L.sack - 1));
      for (let k = 0; k < n; k++) this.things.add(s.pic(art.get('sack'), p.x - 48 + (k % 4) * 32, p.y - (FLOOR - 5) * 4 + 6 + (k >> 2) * 38, L.sack));
      const y = p.y - 126; if (n || t.at === i) this.things.add(s.sign(p.x - (need ? 34 : 0), y, String(n), 38, n ? C.cream : C.dim, L.sign, { line: C.ink, width: 7 }));
      if (need) { this.things.add(s.pic(art.get('stone'), p.x + 30, y, L.sign)); this.things.add(s.text(p.x + 30, y - 4, String(need), 30, n >= need ? '#2f7a48' : '#c8322a', L.sign + 1)); }
    }
    // Who comes when, under the place where he comes.
    const seen: number[] = []; for (const [d, at, n] of this.o.comes ?? []) { if (d <= t.day + 1) continue; const p = this.spot(at), k = seen.filter((v) => v === at).length; if (k > 1) continue; seen.push(at); this.things.add(s.text(p.x, p.y + 128 - k * 32, `${this.dayWord(d)} ${n > 0 ? '+' : '−'}${Math.abs(n)}`, 27, n > 0 ? '#b9cdf5' : '#ffc79a', L.air, { line: C.ink, width: 6 })); }
    // The bag.
    const size = r.size, x0 = -(size - 1) * 28, item = t.item === 1 ? this.o.size : 0; for (let i = 0; i < size; i++) this.bar.add(s.pic(art.get('slot'), x0 + i * 56, -290, L.hud, { width: 52, height: 66 }));
    if (item) this.bar.add(s.pic(art.get('thing-' + this.thing()), x0 + (item - 1) * 28, -290, L.hud + 1, { width: 72, height: 68 })); for (let i = 0; i < t.pack; i++) this.bar.add(s.pic(art.get('sack'), x0 + (item + i) * 56, -290, L.hud + 1, { width: 48, height: 60 }));
    this.load.setImage(art.load(t.pack, t.item === 1)); this.load.visible = t.pack > 0 || t.item === 1;
    // The calendar: today on the left.
    this.top.add(s.plate('gold', -560, 310, 160, 88, L.hud)); { const word = this.dayWord(t.day + 1); this.top.add(s.text(-560, 312, word, Math.min(36, 140 / Math.max(1, word.length * (s.lang === 'en' ? 0.56 : 0.78))), C.ink, L.hud + 1)); }
    for (let i = 0; i < 12; i++) {
      const d = t.day + 1 + i, x = -436 + i * 84, wind = r.windy(d), crow = d % WEEK === 0 && this.way.includes('l') && [...this.way].some((_, k) => r.crows(k)), com = (this.o.comes ?? []).filter((v) => v[0] === d); this.top.add(s.plate(i ? 'dark' : 'sheet', x, 310, 78, 88, L.hud)); this.top.add(s.text(x, 334, String(d), 26, wind ? '#cfe9ff' : i ? '#d8cdf0' : C.cream, L.hud + 1));
      if (wind) this.top.add(s.pic(art.get('wind'), x - (crow ? 14 : 0), 294, L.hud + 1, { width: 56, height: 42 })); if (crow) this.top.add(s.pic(art.get('crow-day'), x + (wind ? 16 : 0), 294, L.hud + 2, { width: 56, height: 44 })); if (com.length) this.top.add(s.pic(art.get(com[0][2] > 0 ? 'in' : 'out'), x, 294, L.hud + 3, { width: 44, height: 40 }));
    }
    // Only in the camp: take the thing along, walk the same round again.
    if (t.at === 0) {
      if (t.item !== 2) this.top.add(s.button({ x: -500, y: 212, w: 262, h: 76, icon: art.get('thing-' + this.thing()), iconSize: 60, label: s.word(t.item ? 'unload' : 'load'), size: 27, kind: t.item ? 'button' : 'main', layer: L.hud, tag: 'load', go: () => this.pack() }));
      if (w.round && this.again(copy(t))) this.top.add(s.button({ x: -226, y: 212, w: 262, h: 76, icon: art.get('i-again'), iconSize: 54, label: s.word('again'), size: 27, layer: L.hud, tag: 'again', go: () => void this.repeat() }));
    }
    this.teach();
  }
  private dayWord(n: number): string { return this.s.word('day', n); }
  private thing(): number { return this.n < LATER ? this.n : (this.s.kept.later!.n * 3 + 1) % 10; }
  private hint(text: string): void { if (text === this.tipText) return; this.tipText = text; this.tip.clear(); if (text) for (const a of this.s.tag(-40, 140, text, 30, L.tip, 'paper', 800)) this.tip.add(a); }
  private show2(x: number, y: number): void { const { s } = this; this.point = [x, y]; if (!this.finger) this.finger = s.pic(s.art.get('finger'), x, y, L.tip + 2, { width: 84, height: 90 }); }
  private hide2(): void { this.finger?.kill(); this.finger = null; this.point = null; }
  /** The first road says what to do; later ones say one new thing each. */
  private teach(): void {
    const { s, w } = this, t = w.t, first = this.n === 0 && !s.kept.done[0]; this.hide2(); if (!first) return; const at = (i: number): void => { const p = this.spot(i); this.show2(p.x, p.y + (i === 1 && t.at === 0 ? -40 : 70)); };
    if (t.item === 2) { this.hint(t.at === this.r.last ? s.word('green') : ''); if (t.at) at(0); return; }
    if (t.at === 0) { if (this.lit[this.r.last] === 2) { this.hint(s.word('letter')); at(this.r.last); } else { this.hint(s.word('walk')); at(1); } return; }
    if (t.at === 1 && t.lies[1] < 3 && this.lit[this.r.last] !== 2) { if (t.pack > 1) { this.hint(s.word('far')); this.show2(-560, -270); } else { this.hint(s.word('back')); at(0); } } else if (t.at === 1 && t.day < 4) { this.hint(s.word('back')); at(0); } else this.hint('');
  }
  private tell(key: string, text: string): boolean { const { kept } = this.s; if (kept.told.includes(key)) return false; kept.told.push(key); this.s.save(); this.hint(text); return true; }
  private starting(): void { const { s } = this; if (this.way.includes('l') && this.tell('crow', s.word('crow'))) return; if (this.o.wind.length && this.tell('wind', s.word('wind', this.o.wind[0]))) return; }

  // ───────── doing ─────────

  private no(text: string): void { hear(this.s.ctx, 'nope', { volume: 0.5 }); this.hint(text); }
  private get free(): boolean { return !this.busy && !this.sheet && !this.over && !this.s.deep; }
  private shift(n: 1 | -1): void {
    if (!this.free) return; const { s, r, w } = this, t = w.t; if (t.at > 0 && !r.room(t.at)) { this.no(s.word('noroom')); return; } const d = r.put(t, n);
    if (!d) { this.no(s.word(n > 0 ? t.pack ? 'full2' : 'hungry' : t.at && !t.lies[t.at] ? 'nothing' : 'full')); return; }
    w.moved += d; this.sure = -1; hear(s.ctx, n > 0 ? 'put' : 'take', { volume: 0.7 }); if (this.tipText && !(this.n === 0 && !s.kept.done[0])) this.hint(''); s.save(); this.show();
    // The sack that went flies the short way.
    const p = this.spot(t.at), a = s.pic(s.art.get('sack'), p.x, p.y + 90, L.air); void s.run(0.22, (k) => { a.y = p.y + (n > 0 ? 90 - 150 * k : -60 + 150 * k); }).then(() => a.kill());
  }
  private pack(): void { if (!this.free) return; const { s, r, w } = this; r.load(w.t); r.put(w.t, -99); hear(s.ctx, 'take', { volume: 0.7, rate: 0.8 }); s.save(); this.show(); }
  private snapshot(): void { const { w } = this; w.past.push({ t: copy(w.t), steps: w.steps.slice(), out: w.out, round: w.round, moved: w.moved }); if (w.past.length > 400) w.past.shift(); }
  /** One day, with everything that happens in it. False when it cannot be. */
  private async day(by: -1 | 0 | 1, span = 0.6): Promise<boolean> {
    const { s, r, w } = this, t = w.t, why = r.why(t, by); if (why) { this.no(s.word(why === 'wind' ? 'windy' : why === 'hungry' ? t.lies[t.at] ? 'take1' : 'hungry' : 'noroom')); return false; }
    this.snapshot(); if (t.at === 0 && !w.steps.length) w.out = { pack: t.pack, item: t.item }; if (t.at > 0 || by) w.steps.push({ put: t.at ? w.moved : 0, by: by }); const a = this.spot(t.at), was = t.lies.slice(), item = t.item, crow = (t.day + 1) % WEEK === 0; r.go(t, by); w.moved = 0; const b = this.spot(t.at), windy = this.o.wind.includes(t.day);
    if (t.at === 0) { if (w.out && w.steps.some((v) => v.by)) w.round = { ...w.out, steps: w.steps }; w.steps = []; w.out = null; r.put(t, -99); }
    s.save(); this.sky(); if (windy) this.gust();
    if (by) { let foot = -1; await s.run(span, (k) => { const f = Math.floor(k * 3.99); if (f !== foot) { foot = f; if (f % 2 === 0) hear(s.ctx, 'step' + (1 + (t.day + f / 2) % 4), { volume: 0.4 }); } this.pose(a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, by, k < 1 ? 1 + f % 2 : 0); }); }
    else { this.body.setImage(s.art.get('walker-sit')); await s.run(span + 0.15, () => undefined); this.stand(); }
    if (crow) for (let i = 1; i < r.last; i++) if (r.crows(i) && was[i] > 0) void this.crow(i); this.show(); for (const [d, at, n] of this.o.comes ?? []) if (d === t.day + 1) { hear(s.ctx, n > 0 ? 'put' : 'take', { volume: 0.8 }); this.hint(s.word(n > 0 ? 'came' : t.owed[at] ? 'missed' : 'took', n > 0 ? n : t.owed[at] || -n)); }
    if (item === 1 && t.item === 2) { this.halt = true; await this.door(); } else if (t.at > 0 && this.way[t.at] !== 'r' && this.n < LATER && !s.kept.told.includes('note' + this.n) && this.way.search(/[hl]/) === t.at) { this.halt = true; s.kept.told.push('note' + this.n); s.save(); await this.note(s.line(PLACES[this.n].note)); }
    if (r.done(t)) { this.halt = true; void this.finish(); } else if (t.at === 0 && t.item === 2) this.hint(s.word('owes')); else if (r.stuck(t)) { this.halt = true; await this.fetch(); } else if (t.at === 0 && w.round && this.n > 0) this.tell('again', s.word('againHint'));
    return true;
  }
  private async walk(to: number): Promise<void> {
    if (!this.free) return; const { s, r, w } = this, t = w.t; this.busy = true; this.halt = false; this.sure = -1; if (this.tipText) this.hint(''); const far = Math.abs(to - t.at) > 1, plan = to > t.at ? r.outward(t, to)?.puts ?? [] : null; let i = 0;
    while (t.at !== to && !this.halt) {
      const by = to > t.at ? 1 : -1, n = plan ? plan[i++] ?? 0 : t.at > 0 && (i++ || t.pack === 0 || far) ? -r.pick(t) : 0; if (n) { const d = r.put(t, n); w.moved += d; if (d) { hear(s.ctx, d > 0 ? 'put' : 'take', { volume: 0.6 }); this.show(); await s.wait(0.18); } }
      let ok = true; while (ok && r.windy(t.day + 1) && !this.halt) ok = await this.day(0); if (!ok || this.halt || !await this.day(by, far ? 0.42 : 0.6)) break;
    }
    this.busy = false; s.save();
  }
  private tap(i: number): void {
    if (this.sheet || this.over || this.s.deep) return; if (this.busy) { this.halt = true; return; } const { s, w } = this, t = w.t; if (i === t.at) { if (this.r.room(i) && s.ctx.input.pointer.y < this.spot(i).y - 6) this.shift(-1); return; }
    if (i > t.at && !this.lit[i]) { this.no(s.word('dark')); return; } if (i > t.at && this.lit[i] === 1 && this.lit[t.at] === 2 && this.sure !== i && !(this.n === 0 && !s.kept.done[0] && i === 1)) { this.sure = i; hear(s.ctx, 'nope', { volume: 0.4 }); this.hint(s.word('yellow')); return; }
    if (i === this.r.last && t.at === 0 && t.item === 0 && this.sure !== i) { this.sure = i; hear(s.ctx, 'nope', { volume: 0.4 }); this.hint(s.word('without')); return; }
    void this.walk(i);
  }
  private async rest(): Promise<void> { if (!this.free) return; this.busy = true; if (this.tipText) this.hint(''); await this.day(0); this.busy = false; }
  private undo(): void { if (!this.free) return; const { s, w } = this, b = w.past.pop(); if (!b) { hear(s.ctx, 'nope', { volume: 0.5 }); return; } w.t = b.t; w.steps = b.steps; w.out = b.out; w.round = b.round; w.moved = b.moved; this.sure = -1; this.hint(''); hear(s.ctx, 'undo', { volume: 0.6 }); s.save(); this.sky(); this.stand(); this.show(); }
  /** The last round once more, on a copy or, with `live`, for the eyes. Whether it goes to the end. */
  private again(q: Trip): boolean {
    const { r, w } = this, o = w.round!; if (o.item === 1 && q.item === 2) return false; if (o.item < 2 && q.item !== 2) r.load(q, o.item === 1); r.put(q, q.pack - o.pack); if (q.pack !== o.pack) return false;
    for (const v of o.steps) { if (v.put && r.put(q, v.put) !== v.put) return false; if (!v.by) continue; while (r.windy(q.day + 1)) if (!r.go(q, 0)) return false; if (!r.go(q, v.by)) return false; } return q.at === 0;
  }
  private async repeat(): Promise<void> {
    if (!this.free) return; const { r, w } = this, t = w.t, o = w.round!; this.busy = true; this.halt = false; this.hint(''); if (t.item !== 2) r.load(t, o.item === 1); r.put(t, t.pack - o.pack); this.show();
    for (const v of o.steps) { if (this.halt) break; if (v.put) { w.moved += r.put(t, v.put); hear(this.s.ctx, v.put > 0 ? 'put' : 'take', { volume: 0.6 }); this.show(); await this.s.wait(0.18); } if (!v.by) continue; let ok = true; while (ok && r.windy(t.day + 1)) ok = await this.day(0, 0.35); if (!ok || !await this.day(v.by, 0.36)) break; }
    this.busy = false;
  }
  private keys(): void {
    const { input } = this.s.ctx, st = input.stick('move'), was = this.held; this.held = { x: Math.abs(st.x) > 0.6 ? Math.sign(st.x) : 0, y: Math.abs(st.y) > 0.6 ? Math.sign(st.y) : 0 }; if (this.sheet || this.over || this.s.deep) return; const { x, y } = this.held;
    if (this.busy) { if (x && !was.x) this.halt = true; return; } if (input.pressed('take')) this.shift(-1); else if (input.pressed('put')) this.shift(1); else if (input.pressed('undo')) this.undo(); else if (input.pressed('load') && this.w.t.at === 0) { if (this.w.t.item !== 2) this.pack(); } else if (input.pressed('again')) { if (this.w.t.at === 0 && this.w.round && this.again(copy(this.w.t))) void this.repeat(); else hear(this.s.ctx, 'nope', { volume: 0.4 }); }
    else if (y < 0 && !was.y) void this.rest(); else if (y > 0 && !was.y && input.device === 'keys') this.shift(1);
    else if (x && !was.x) { const t = this.w.t; let to = t.at + x; if (input.down('jump')) while (to > 0 && to < this.r.last && !this.r.room(to)) to += x; if (to < 0 || to > this.r.last) return; if (x > 0) this.tap(to); else void this.walk(to); }
  }

  // ───────── what happens ─────────

  private gust(): void { const { s } = this; hear(s.ctx, 'wind', { volume: 0.5 }); for (let i = 0; i < 5; i++) { const a = s.pic(s.art.get('gust'), -760, 150 - i * 62, L.air); a.alpha = 0; void s.run(1.1, (k) => { a.x = -700 + i * 90 + 900 * k; a.alpha = 0.85 * Math.sin(k * Math.PI); }, i * 0.08).then(() => a.kill()); } }
  private async crow(i: number): Promise<void> { const { s } = this, p = this.spot(i), a = s.pic(s.art.get('crow-fly'), p.x + 300, p.y + 260, L.air); hear(s.ctx, 'crow', { volume: 0.25 }); await s.run(0.7, (k) => { a.x = p.x + 300 * (1 - ease(k)); a.y = p.y - 60 + 320 * (1 - ease(k)); }); if (!a.alive) return; const b = s.pic(s.art.get('sack'), a.x, a.y - 30, L.air); a.scaleX = -1; await s.run(0.9, (k) => { a.x = p.x - 420 * k * k; a.y = p.y - 60 + 420 * k; b.x = a.x; b.y = a.y - 34; }); a.kill(); b.kill(); }
  /** Waits for a press anywhere. */
  private press(tag = 'talk'): Promise<void> { const { s } = this; s.deep++; let on = true; return new Promise((done) => { s.spot({ x: 0, y: 0, w: 1700, h: 1300, layer: L.top, tag: tag, alive: () => on, go: () => { on = false; s.deep--; hear(s.ctx, 'tap', { volume: 0.4 }); done(); } }); s.lead(tag); }); }
  private async speak(lines: string[], face: string, wide: number, name = ''): Promise<void> {
    const { s } = this; this.hint(''); this.hide2(); for (const text of lines) { const h = new Heap(); h.add(s.plate('paper', 0, 150, 960, 170, L.sheet)); h.add(s.pic(s.art.get(face), -380, 150, L.sheet + 1, { width: wide * 5.4, height: face === 'sack' ? 60 : 130 })); const x = -380 + wide * 2.7 + 24, room = 456 - x; h.add(s.text(x, name ? 130 : 150, s.wrapped(text, 32, room), 32, C.ink, L.sheet + 1, { align: 'left' })); if (name) h.add(s.text(x, 204, name, 24, '#a0623a', L.sheet + 1, { align: 'left' })); hear(s.ctx, 'page', { volume: 0.4 }); await this.press(); h.clear(); }
  }
  private askNote(): string { const { s } = this, { kept } = s, k = kept.later!.n % 3; return (kept.said >= 0 ? s.line(LEFT[kept.said].answer) + '\n' : '') + s.line(ASKS[k].note); }
  private async note(text: string): Promise<void> { const { s } = this, h = new Heap(); this.hint(''); this.hide2(); hear(s.ctx, 'page', { volume: 0.6 }); const t = s.wrapped(text, 34, 640), rows = t.split('\n').length, high = 130 + rows * 50; h.add(s.plate('paper', 0, 60, 760, high, L.sheet)); h.add(s.text(0, 60 + high / 2 - 38, s.word('note'), 24, '#a0623a', L.sheet + 1)); h.add(s.text(0, 44, t, 34, C.ink, L.sheet + 1)); await this.press(); h.clear(); this.teach(); }
  private async door(): Promise<void> {
    const { s } = this, { art } = s; hear(s.ctx, 'door', { volume: 0.7 }); this.stand(); if (this.n >= LATER) { await s.wait(0.3); return; } const e = this.spot(this.r.last), pic = art.get('host-' + this.n), wide = [0, 4, 7].includes(this.n) ? 34 : 20, a = s.pic(pic, e.x - 74, e.y + 46, L.walker); a.alpha = 0; await s.run(0.4, (k) => { a.alpha = k; }); await this.speak(PLACES[this.n].door.map((l) => s.line(l)), 'host-' + this.n, wide, s.line(PLACES[this.n].who)); this.teach(); s.each(() => { if (a.alive && this.w.t.at < this.r.last - 1) a.kill(); }, () => a.alive);
  }
  private async fetch(): Promise<void> {
    const { s, r, w } = this, t = w.t, from = t.at; await s.wait(0.3); this.body.setImage(s.art.get('walker-sit')); this.snapshot(); hear(s.ctx, 'mule', { volume: 0.6 });
    const m = s.pic(s.art.get('mule'), 0, 0, L.walker + 2), man = s.pic(s.art.get('mule-man'), 0, 0, L.walker + 3), y = (x: number): number => { const g = (x - this.spot(0).x) / (this.spot(1).x - this.spot(0).x), i = Math.max(0, Math.min(r.last - 1, Math.floor(g))); return this.spot(i).y + (this.spot(i + 1).y - this.spot(i).y) * Math.max(0, Math.min(1, g - i)); }, set = (x: number, way: number): void => { m.x = x; m.y = y(x) + 50; m.scaleX = way; man.x = x + 74 * way; man.y = y(x + 74 * way) + 46; man.scaleX = way; };
    const x0 = this.spot(0).x - 60, x1 = this.spot(from).x - 160; await s.run(0.8 + from * 0.2, (k) => set(x0 + (x1 - x0) * ease(k), 1)); const line = s.kept.told.filter((v) => v === 'mule').length; s.kept.told.push('mule'); await this.speak([s.line(MULE[line % MULE.length]), ...(line === 0 && !r.good ? [s.word('fetched')] : [])], 'mule-man', 20);
    const days = r.fetch(t); w.steps = []; w.out = null; w.moved = 0; r.put(t, -99); s.kept.walk = w; s.save(); await s.run(1 + from * 0.22, (k) => { const x = this.spot(from).x + (x0 + 60 - this.spot(from).x) * ease(k); set(x - 90, -1); this.pose(x + 20, y(x + 20), -1, 1 + Math.floor(k * 9) % 2); }); m.kill(); man.kill(); this.stand(); this.sky(); this.show(); s.ctx.platform.event('fetched', { days: days });
  }

  // ───────── the end, and the rest ─────────

  private async finish(): Promise<void> {
    const { s, w, o } = this, { kept, art, ctx } = s, t = w.t, d = t.day, late = this.n >= LATER; this.over = true; this.hint(''); this.hide2(); await s.wait(0.4); hear(ctx, 'home', { volume: 0.8 }); const got = { days: d, copper: d <= copper(o), gold: !w.good && !t.fetched && d <= o.few, silver: !!w.good && d <= o.best }, was = kept.done[this.n], pay = late ? 2 : (was ? 0 : 3) + (got.copper && !was?.copper ? 1 : 0);
    kept.thanks += pay; if (!late) kept.done[this.n] = { days: Math.min(d, was?.days ?? 999), copper: got.copper || !!was?.copper, silver: got.silver || !!was?.silver, gold: got.gold || !!was?.gold }; const nights = [...w.past.map((p) => p.t.at), 0], moves = nights.filter((v, i) => i && v !== nights[i - 1]).length; kept.walk = null; s.save(); ctx.platform.event('level_end', { level: this.n + 1, won: true, days: d }); ctx.platform.event('game_over', { score: Math.max(0, 200 - d) });
    if (this.n === 9 && !kept.told.includes('end')) { kept.told.push('end'); s.save(); await this.speak([s.line(CLOSING)], 'sack', 9); }
    const v = s.box(0, 0, 1700, 1300, '#140f30', L.shade); v.alpha = 0; void s.run(0.4, (k) => { v.alpha = 0.55 * k; }); s.plate('sheet', 0, 0, 1000, 640, L.sheet); s.sign(0, 268, s.nameOf(this.n), 50, C.gold, L.sheet + 1, { line: C.ink, width: 6 }); s.text(0, 210, s.word('home', d, Math.max(0, moves - this.r.last)), 30, C.cream, L.sheet + 1);
    // All the days in one picture: how far away every night was.
    const wide = 860 / Math.max(24, nights.length - 1), high = 132 / this.r.last; s.plate('dark', 0, 104, 920, 164, L.sheet + 1); const X0 = -wide * (nights.length - 1) / 2, Y0 = 38; nights.forEach((a, i) => { void s.wait(0.3 + i * 0.03).then(() => { const x = X0 + i * wide, y = Y0 + a * high; if (i) { const p = nights[i - 1], steps = Math.max(1, Math.abs(a - p) * Math.round(high / 6)); for (let k = 1; k <= steps; k++) s.box(x - wide * (1 - k / steps), Y0 + (p + (a - p) * k / steps) * high, 6, 6, C.orange, L.sheet + 2); } s.box(x, y, 10, 10, a === this.r.last ? C.gold : a === 0 ? C.green : C.cream, L.sheet + 3); }); });
    const rows: [string, string, boolean][] = late ? [['pin-gold', s.word('days', o.few), d <= o.few]] : [['pin-copper', s.word('pinCopper', copper(o)), got.copper || !!was?.copper], ['pin-gold', s.word('pinGold', o.few), got.gold || !!was?.gold], ['pin-silver', s.word('pinSilver', o.best), got.silver || !!was?.silver]];
    rows.forEach(([pic, text, on], i) => { const y = -22 - i * 62; s.pic(art.get(on ? pic : 'pin-none'), -400, y, L.sheet + 1, { width: 56, height: 56 }); s.text(-356, y, text, 28, on ? C.cream : C.dim, L.sheet + 1, { align: 'left' }); }); if (rows.some((v) => v[2])) void s.wait(0.8).then(() => hear(ctx, 'pin', { volume: 0.7 }));
    if (pay) { for (let i = 0; i < pay; i++) s.pic(art.get('thanks'), 250 + i * 62, -60, L.sheet + 1, { width: 64, height: 56 }); s.text(340, -112, s.word('thanks'), 26, C.cream, L.sheet + 1); void s.wait(1.3).then(() => hear(ctx, 'thanks', { volume: 0.6 })); }
    const out = (): void => { ctx.goto(late ? 'later' : 'roads'); }; if (late) { s.deep++; s.text(0, -106, s.word('said'), 28, C.gold, L.sheet + 1); const three = [0, 1, 2].map((i) => (kept.later!.n * 2 + i) % LEFT.length); three.forEach((q, i) => s.button({ x: 0, y: -160 - i * 62, w: 760, h: 56, label: s.line(LEFT[q].said), size: 27, layer: L.sheet + 1, tag: 'say' + i, go: () => { kept.said = q; kept.walked++; kept.later = null; s.save(); out(); } })); s.lead('say0'); return; }
    s.deep++; s.button({ x: 0, y: -254, w: 380, h: 88, label: s.word('next'), size: 36, kind: 'main', layer: L.sheet + 1, tag: 'next', go: out }); s.lead('next');
  }
  private pause(): void {
    if (this.sheet) return; if (this.busy) { this.halt = true; return; } if (this.over || this.s.deep) return; const { s } = this, h = new Heap(); this.sheet = h; s.deep++; s.ctx.platform.mayLeave(true); const v = h.add(s.box(0, 0, 1700, 1300, '#140f30', L.shade)); v.alpha = 0.6; h.add(s.plate('sheet', 0, 0, 640, 500, L.sheet)); h.add(s.sign(0, 186, s.word('pause'), 46, C.gold, L.sheet + 1, { line: C.ink, width: 6 }));
    const close = (): void => { h.clear(); this.sheet = null; s.deep--; s.ctx.platform.mayLeave(false); s.onBack = () => this.pause(); }; const go = (y: number, label: string, tag: string, f: () => void, kind = 'button'): void => { h.add(s.button({ x: 0, y: y, w: 480, h: 92, label: label, size: 32, kind: kind, layer: L.sheet + 1, tag: tag, go: f })); };
    go(90, s.word('goOn'), 'close', close, 'main'); go(-20, s.word('over'), 'over', () => { close(); s.kept.walk = begin(this.n, this.w.good, this.r); s.save(); s.ctx.goto('road'); }); go(-130, s.word('leave'), 'leave', () => { close(); s.ctx.goto(this.n >= LATER ? 'later' : 'roads'); }); s.onBack = close; s.lead('close');
  }
}
