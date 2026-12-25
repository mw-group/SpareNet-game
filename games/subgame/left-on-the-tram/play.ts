// A day in the town: the map, the people on their rounds, the strip of sky, and the two or three things an umbrella can do.
// What is seen is a function of one number, `look`: the half hour being looked at. Sliding along the sky only moves that number.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, placeOf, roads, spotOf } from './art';
import { Heap, L, Scene, type Run } from './common';
import { at, BACK, CHAPTERS, choices, clock, LESSON, step, willing, type Act, type Chapter, type Choice, type State, type Tool } from './rules';
import { hear } from './sounds';
import { clamp, ease, lengthOf, Stage, type Spot } from './stage';
import { FOLK, HINTS, PLACES, RAINED, say, TEMPER, THOUGHTS, type Hint, type Line } from './words';

export const chapterOf = (n: number, back: boolean): Chapter => n < 0 ? LESSON : (back ? BACK : CHAPTERS)[n];
export const fresh = (n: number, back = false): Run => ({ n: n, back: back, acts: [] });
/** All states of a day, from ten in the morning to now. */
export function replay(r: Run): State[] { const c = chapterOf(r.n, r.back), all: State[] = [{ t: 0, stop: c.start, hand: -1 }]; for (const a of r.acts) all.push(step(c, all[all.length - 1], a.act)); return all; }
/** Half hours of rain spent in the hand of the one who would like to be remembered. */
export const together = (r: Run): number => { const c = chapterOf(r.n, r.back); return replay(r).filter((s) => s.t > 0 && s.hand >= 0 && s.hand === c.favour && c.sky[s.t - 1] === 'r').length; };
/** Stops no way home gets round. */
const MUST: Record<number, string> = { 8: 'DH', 11: 'E' };
const STRIP = { y: 520, h: 60, w: 692 }, SIZE = 0.88, FOOT = 46;
type Pt = [number, number];

export function day(ctx: Ctx): void { const s = new Scene(ctx, 'walk'); if (!s.kept.run) { s.kept.run = fresh(0); s.save(); } new Day(s, s.kept.run!); }

class Day {
  private c: Chapter; private all: State[]; private look = 0; private aim = 0; private fast = false; private peeking = 0; private sliding = false; private busy = false;
  private folk: { a: Actor; face: string; spot: Spot }[] = []; private umb: Actor; private dome: Actor; private cells: Actor[] = []; private now: Actor; private time: Actor; private wet: Actor; private drops: { a: Actor; v: number }[] = [];
  private ways: Map<string, Pt[]>; private ui = new Heap(); private route = new Heap(); private card = new Heap(); private note = new Heap(); private sheet = new Heap(); private heads = new Heap(); private sel: { who: number } | { stop: string } | null = null; private t = 0; private rain: { stop(): void; volume: number } | null = null; private patch: string; private over = false; private lit: string = '';
  constructor(private s: Scene, private r: Run) {
    const { art, ctx, kept } = s; this.c = chapterOf(r.n, r.back); this.all = replay(r); this.look = this.aim = this.state.t; this.ways = roads(this.c); this.patch = kept.patch < 0 ? '' : String(kept.patch); Stage.back2 = 'pause';
    ctx.platform.mayLeave(false); s.onBack = () => this.pause(); s.pic(art.get(r.n < 0 ? 'town-lane' : 'town-' + r.n), 0, 0, L.sky);
    for (const k in this.c.stops) { const [x, y] = this.spot(k); s.pic(art.get(placeOf(r.n, k)), x, y, L.ground, { width: 172, height: 172 }); s.spot({ x: x, y: y + 8, w: 156, h: 150, layer: L.ground, tag: 'at-' + k, alive: () => true, go: () => this.choose({ stop: k }) }); if (!r.back && MUST[r.n]?.includes(k)) s.pic(art.get('mark'), x, y - 36, L.ground + 1, { width: 176, height: 84 }); }
    { const [x, y] = this.spot(this.c.goal); s.tag(x, y + 66, s.word('goalTag'), 25, L.ground + 3, 'main', 200); }
    this.wet = s.box(0, 104, 720, 800, C.slate, L.wet); this.wet.alpha = 0; for (let i = 0; i < 46; i++) { const a = s.pic(art.get('drop'), -350 + ctx.random.next() * 700, -280 + ctx.random.next() * 760, L.wet + 1, { width: 16, height: 60 }); a.visible = false; this.drops.push({ a: a, v: 620 + ctx.random.next() * 260 }); }
    this.c.walkers.forEach((p, i) => { const a = s.pic(art.get(p.who + '-0'), 0, 0, L.folk, { width: 104 * SIZE, height: 128 * SIZE }); this.folk.push({ a: a, face: '', spot: s.spot({ x: 0, y: 0, w: 58, h: 112, layer: L.ground + 6 + i * 0.1, tag: 'who-' + i, alive: () => true, go: () => this.choose({ who: i }) }) }); });
    this.umb = s.pic(art.get('umb' + this.patch), 0, 0, L.folk, { width: 60 * 0.95, height: 128 * 0.95 }); this.dome = s.pic(art.get('open' + this.patch), 0, 0, L.folk, { width: 120, height: 90 });
    // The sky of the day, a cell for each half hour.
    const n = this.c.sky.length, w = STRIP.w / n; s.box(0, STRIP.y, STRIP.w + 10, STRIP.h + 10, C.ink, L.hud); this.now = s.box(0, STRIP.y, w + 10, STRIP.h + 16, C.red, L.hud + 1, 4); this.c.sky.forEach((v, i) => { const x = this.cellAt(i); this.cells.push(s.box(x, STRIP.y, w - 2, STRIP.h, { s: '#ecd9a6', c: '#cfd3cc', r: '#7d8fa0' }[v], L.hud + 2)); this.cells.push(s.pic(art.get('sky-' + v), x, STRIP.y, L.hud + 3, { width: Math.min(42, w + 2), height: Math.min(42, w + 2) })); if (i % 4 === 0 && !(this.c.favour >= 0 && x > 318 - 60 * kept.tools.length - 130)) s.text(x, STRIP.y + 51, String(10 + i / 2), 24, C.ink, L.hud + 1); });
    s.button({ x: -314, y: 611, w: 76, h: 56, icon: art.get('bars'), iconSize: 36, layer: L.hud, tag: 'pause', go: () => this.pause() }); this.time = s.text(-262, 611, '00:00  XXXXXX', 38, C.ink, L.hud, { align: 'left' });
    let x = 318; for (const t of kept.tools) { const a = s.pic(art.get(t), x, 604, L.hud, { width: 58, height: 58 }); s.each(() => { a.alpha = this.r.acts.some((v) => v.tool === t) ? 0.3 : 1; }, () => a.alive); x -= 60; }
    if (this.c.favour >= 0) { const b = s.button({ x: x - 42, y: 604, w: 144, h: 66, label: '0/2', icon: art.get('heart'), iconSize: 40, size: 28, layer: L.hud, tag: 'favour', go: () => this.favour() }); s.each(() => b.all[2].setText(`${Math.min(2, together(this.r))}/2`), () => true); }
    s.each((dt) => this.tick(dt)); this.settle(); if (!r.acts.length) ctx.platform.event('level_start', { level: r.n + 1, back: r.back });
    if (!r.acts.length) { const h = new Heap(), stops = Object.keys(this.c.stops).map((k) => this.spot(k)[1]), away = (v: number): number => Math.min(...stops.map((q) => Math.abs(q - v))), y = r.n < 0 ? 386 : [386, 240, 90, -60, -200].sort((a, b) => away(b) - away(a))[0]; h.add(s.text(0, y + 38, r.n < 0 ? s.word('lane') : s.word('day', r.n + 1), 30, C.ink, L.tip + 5)); if (r.n >= 0) h.add(s.sign(0, y - 20, s.line(PLACES[r.n]), 70, C.ink, L.tip + 5)); const b = h.add(s.plate('paper', 0, r.n < 0 ? y + 38 : y, 560, r.n < 0 ? 70 : 150, L.tip + 4)); void b; void s.wait(1).then(() => h.clear()); }
    if (!r.acts.length && this.c.favour >= 0 && !kept.fav[r.n]) this.favour();
  }
  private get state(): State { return this.all[this.all.length - 1]; }
  private get open(): boolean { return !this.busy && !this.over && this.look === this.aim && this.aim === this.state.t; }
  private spot(k: string): Pt { return spotOf(this.c, k); }
  private cellAt(i: number): number { const w = STRIP.w / this.c.sky.length; return -STRIP.w / 2 + w * (i + 0.5); }
  private weather(t = Math.round(this.look)): 's' | 'c' | 'r' { return this.c.sky[Math.min(this.c.sky.length - 1, t)]; }

  // ───────── who stands where ─────────

  /** Feet of a walker, or of the umbrella (−1), standing at a stop at a whole half hour. */
  private slot(i: number, t: number): Pt {
    const s = t < this.all.length ? this.all[t] : this.state, k = i < 0 ? s.stop : at(this.c.walkers[i], t), here = this.c.walkers.map((_p, j) => j).filter((j) => at(this.c.walkers[j], t) === k), all = s.hand < 0 && s.stop === k ? [-1, ...here] : here, j = all.indexOf(i), [x, y] = this.spot(k), gap = all.length > 3 ? 42 : 52;
    return [x + (j - (all.length - 1) / 2) * gap, y - FOOT - (all.length > 1 && j % 2 ? 12 : 0)];
  }
  private feet(i: number, look: number): [Pt, number] {
    const t = Math.floor(look), f = look - t, a = this.slot(i, t); if (!f) return [a, 0]; const b = this.slot(i, t + 1), from = at(this.c.walkers[i], t), to = at(this.c.walkers[i], t + 1), way = this.ways.get([from, to].sort().join(''))!, p = from < to ? way : [...way].reverse(), n = p.length - 1, q = f * n, m = Math.min(n - 1, Math.floor(q)), z = q - m, on: Pt = [p[m][0] + (p[m + 1][0] - p[m][0]) * z, p[m][1] + (p[m + 1][1] - p[m][1]) * z - 12];
    const near = f < 0.25 ? 1 - f / 0.25 : f > 0.75 ? (f - 0.75) / 0.25 : 0, e = f < 0.5 ? a : b, k = ease(near); return [[on[0] + (e[0] - on[0]) * k, on[1] + (e[1] - on[1]) * k], b[0] < a[0] - 4 ? -1 : 1];
  }
  private paint(): void {
    const t = Math.floor(this.look), f = this.look - t, moving = f > 0, tick = Math.floor(this.t * 5) % 2, past = t < this.all.length - 1, act = past ? this.all[t + 1] : this.state, holder = moving ? act.hand : (t < this.all.length ? this.all[t] : this.state).hand;
    const feet = this.folk.map((v, i) => { const [p, d] = this.feet(i, this.look), who = this.c.walkers[i].who, face = `${who}-${moving ? tick : 0}`; if (v.face !== face) { v.face = face; v.a.setImage(this.s.art.get(face)); } v.a.x = p[0]; v.a.y = p[1] + 56 * SIZE; v.a.scaleX = d < 0 ? -1 : 1; v.a.layer = L.folk - p[1] / 20; v.spot.x = p[0]; v.spot.y = p[1] + 50; return p; });
    const { umb, dome } = this, wet = this.weather() === 'r';
    if (holder >= 0) { const p = feet[holder]; umb.visible = !wet; dome.visible = wet; umb.x = p[0] + 25; umb.y = p[1] + 72; umb.layer = this.folk[holder].a.layer + 0.5; dome.x = p[0] + 6; dome.y = p[1] + 126 * SIZE * (['boots', 'granny', 'greens'].includes(this.c.walkers[holder].who) ? 0.86 : 1); dome.layer = umb.layer; }
    else { const p = this.slot(-1, past && moving ? t + 1 : Math.min(t, this.all.length - 1)); umb.visible = true; dome.visible = false; umb.x = p[0]; umb.y = p[1] + 60; umb.layer = L.folk - p[1] / 20 + 0.2; }
    this.now.x = this.cellAt(Math.min(this.c.sky.length - 1, this.look)); this.cells.forEach((a, i) => { a.alpha = Math.floor(i / 2) < this.state.t ? 0.5 : 1; });
  }
  private told = -1;
  private tick(dt: number): void {
    const { s } = this, p = s.ctx.input.pointer, keys = s.ctx.input; this.t += dt; if (s.deep || this.over) { this.weatherly(dt); return; }
    // The strip: a finger slides along it, or two keys do.
    if (p.pressed && Math.abs(p.y - STRIP.y) < 46 && this.look === this.aim && !this.busy) { this.sliding = true; this.heads.clear(); }
    if (this.sliding) { this.aim = clamp(Math.floor((p.x + STRIP.w / 2) / (STRIP.w / this.c.sky.length)), 0, this.c.sky.length - 1); if (!p.down) { this.sliding = false; this.tell('strip', true); if (this.aim < this.state.t) this.rewind(this.aim); else this.aim = this.state.t; } }
    else if (keys.pressed('early') || keys.pressed('late')) { if (!this.busy) { this.aim = clamp(this.aim + (keys.pressed('late') ? 1 : -1), 0, this.c.sky.length - 1); this.peeking = 1.6; this.heads.clear(); } }
    else if (this.peeking > 0) { this.peeking -= dt; if (keys.pressed('use') && this.aim < this.state.t) { this.peeking = 0; this.rewind(this.aim); } else if (this.peeking <= 0) this.aim = this.state.t; }
    else if (keys.pressed('undo')) this.undo(); else if (keys.pressed('wait')) this.wait();
    if (this.look !== this.aim) { const v = this.sliding || this.peeking > 0 || this.aim < this.look ? Math.max(3, Math.abs(this.aim - this.look) * 7) : this.fast ? 3.4 : 1.9, was = Math.floor(this.look), d = this.aim - this.look; this.look = Math.abs(d) <= v * dt ? this.aim : this.look + Math.sign(d) * v * dt; if (!this.sliding && this.busy && Math.floor(this.look) !== was) hear(s.ctx, 'step', { volume: 0.18, rate: 0.95 + (was % 3) * 0.05 }); if (this.look === this.aim && this.aim === this.state.t && !this.sliding) this.settle(); }
    const shown = Math.round(this.look); if (shown !== this.told) { this.told = shown; const v = this.weather(shown); this.time.setText(shown >= this.c.sky.length ? s.word('lastTram', clock(shown)) : `${clock(shown)}  ${s.word(v === 's' ? 'sun' : v === 'c' ? 'cloud' : 'rain')}`); }
    this.paint(); this.weatherly(dt);
  }
  private weatherly(dt: number): void {
    const v = this.weather(), to = v === 'r' ? 0.26 : v === 'c' ? 0.1 : 0; this.wet.alpha += clamp(to - this.wet.alpha, -dt * 0.5, dt * 0.5); for (const d of this.drops) { d.a.visible = this.wet.alpha > 0.18; d.a.y -= d.v * dt; d.a.x -= d.v * dt * 0.16; if (d.a.y < -270) { d.a.y = 470; d.a.x = -330 + this.s.ctx.random.next() * 760; } }
    if (v === 'r' && !this.rain) this.rain = this.s.ctx.audio.loop('rain'); if (this.rain) this.rain.volume = clamp((this.wet.alpha - 0.1) * 2, 0, 0.3); 
  }

  // ───────── doing something ─────────

  private do(all: Choice[], fast = false): void { this.fast = fast; for (const a of all) { this.r.acts.push(a); this.all.push(step(this.c, this.state, a.act)); } this.s.save(); this.busy = true; this.sel = null; for (const h of [this.ui, this.card, this.route, this.note, this.heads]) h.clear(); this.lit = ''; this.aim = this.state.t; }
  private act(a: Choice): void {
    if (!this.open) return; const { s } = this, k = a.act.kind; if (a.tool) hear(s.ctx, a.tool === 'bell' ? 'bell' : 'cord', { volume: 0.5 }); hear(s.ctx, k === 'take' ? 'pick' : k === 'slip' ? 'slip' : 'tap', { volume: 0.55 });
    const p = a.act.kind === 'take' ? this.c.walkers[a.act.who] : null, x = this.umb.x, y = this.umb.y; this.do([a]);
    if (p) this.speak(FOLK[p.who][1], x, y + 90); else if (k === 'slip') this.speak(THOUGHTS[(this.r.acts.length * 3 + Math.max(0, this.r.n)) % THOUGHTS.length], x, y + 90);
  }
  private speak(l: Line, x: number, y: number): void { const { s } = this, h = new Heap(), t = s.line(l); for (const a of s.tag(clamp(x, -160, 160), Math.min(410, y + 20), t, 28, L.tip, 'main', 400)) h.add(a); void s.wait(1.5 + t.length * (s.lang === 'en' ? 0.03 : 0.07)).then(() => h.clear()); }
  /** Lets time go by until something can be decided. */
  private wait(): void {
    if (!this.open) return; const all: Choice[] = []; let q = this.state; const ways = (v: State): Choice[] => choices(this.c, v), held = q.hand >= 0;
    if (!ways(q)[0] || ways(q)[0].tool) { this.say(this.s.word('grabbed')); return; }
    do { const a = ways(q)[0]; all.push(a); q = step(this.c, q, a.act); const w = ways(q); if (!w.length || w[0].tool || (held ? !w[1].tool && (w[1].act.kind === 'slip') : w.some((v) => v.act.kind === 'take' && !v.tool)) || this.c.sky[q.t] !== this.c.sky[q.t - 1]) break; } while (q.t < this.c.sky.length); hear(this.s.ctx, 'tap', { volume: 0.5 }); this.do(all, true);
  }
  private undo(): void { if (!this.open) return; if (!this.state.t) { this.say(this.s.word('first')); return; } this.rewind(this.state.t - 1); }
  private rewind(t: number): void { hear(this.s.ctx, 'undo', { volume: 0.4 }); this.r.acts.length = t; this.all.length = t + 1; this.s.save(); this.sel = null; for (const h of [this.ui, this.card, this.route, this.note, this.heads]) h.clear(); this.busy = true; this.aim = t; if (this.look === t) this.settle(); }

  // ───────── what can be decided now ─────────

  private settle(): void {
    const { s, c } = this, q = this.state; this.busy = false; if (q.hand < 0 && q.stop === c.goal) { this.over = true; hear(s.ctx, 'hook', { volume: 0.6 }); this.paint(); void s.wait(0.9).then(() => s.ctx.goto('arrive')); return; } if (q.t >= c.sky.length) { this.over = true; this.paint(); void s.wait(0.8).then(() => s.ctx.goto('lost')); return; }
    const all = choices(c, q), take = all.find((a) => a.act.kind === 'take' && !a.tool); this.sel = q.hand >= 0 ? { who: q.hand } : take && take.act.kind === 'take' ? { who: take.act.who } : null; this.paint(); this.draw(); this.hints(); if (c.sky[q.t] === 'r' && q.t && c.sky[q.t - 1] !== 'r' && s.tell('rained')) this.speak(RAINED, this.umb.x, this.umb.y + 80);
  }
  private choose(v: { who: number } | { stop: string }): void {
    if (!this.open) return; const q = this.state; if ('who' in v) { const a = choices(this.c, q).find((k) => k.act.kind === 'take' && k.act.who === v.who); if (a && !a.tool && this.sel && 'who' in this.sel && this.sel.who === v.who && this.picked) { this.act(a); return; } this.picked = true; this.s.tell('tap'); } else this.picked = false; this.note.clear();
    hear(this.s.ctx, 'move', { volume: 0.5 }); this.sel = v; const keep = this.s.at?.tag; this.draw(); if (keep) this.s.focusOn(keep);
  }
  /** Somebody has been tapped by hand: the second tap leans closer. */
  private picked = false;
  private draw(): void {
    const { s, c, ui } = this, { art, kept } = s, q = this.state, all = choices(c, q), now = c.sky[q.t], sel = this.sel, has = (t: Tool | ''): boolean => !!t && kept.tools.includes(t) && !this.r.acts.some((a) => a.tool === t); ui.clear(); this.show();
    const wide = 338, make = (x: number, tag: string, a: Choice, label: string, icon: string, main: boolean, no: () => string): void => { const free = !a.tool, tool = has(a.tool); ui.add(s.button({ x: x, y: -512, w: wide, h: 96, kind: free && main ? 'main' : free || tool ? 'button' : 'soft', label: free ? label : tool ? s.word(a.tool === 'bell' ? 'tBell' : a.tool === 'cord' ? 'tCord' : 'tWax') : label, icon: tool ? art.get(a.tool) : icon ? art.get(icon) : undefined, size: 34, color: free || tool ? C.ink : '#6a5f4c', layer: L.hud, tag: tag, go: () => { if (free || tool) this.act(a); else { hear(s.ctx, 'nope', { volume: 0.4 }); this.say(no()); } } })); };
    let lead = 'one', waits = false;
    if (q.hand >= 0) { make(-175, 'one', all[0], s.word('stay'), '', !!all[1].tool, () => ''); const here = at(c.walkers[q.hand], q.t); make(175, 'two', all[1], s.word('slip'), 'hook', !all[1].tool, () => s.word(c.walkers[q.hand].drops.includes(here) ? 'wetHook' : 'notHook')); if (here === c.goal && !all[1].tool) lead = 'two'; }
    else {
      const here = all.slice(1), mine = here.find((a) => a.act.kind === 'take' && sel && 'who' in sel && a.act.who === sel.who) ?? here[0]; make(-175, 'one', all[0], s.word('hide'), '', !here.some((a) => !a.tool), () => s.word('grabbed'));
      if (mine && mine.act.kind === 'take') { const who = c.walkers[mine.act.who]; make(175, 'two', mine, s.word('lean'), '', !mine.tool, () => s.line(TEMPER[who.temper][1])); if (!mine.tool && now === 'r') lead = 'two'; } else { waits = true; ui.add(s.button({ x: 175, y: -512, w: wide, h: 96, kind: 'main', label: s.word('wait'), icon: art.get('wait'), size: 30, layer: L.hud, tag: 'wait', go: () => this.wait() })); lead = 'wait'; }
      for (const a of here) if (a.act.kind === 'take') { const f = this.folk[a.act.who]; for (const b of s.tag(f.a.x, f.a.y + 72, s.word(a.tool ? 'leaves' : 'takes'), 25, L.tip - 4, a.tool ? 'soft' : 'main', 200)) this.heads.add(b); }
    }
    ui.add(s.button({ x: waits ? 0 : -175, y: -598, w: waits ? 420 : wide, h: 72, label: s.word('undo'), icon: art.get('back'), iconSize: 42, size: 28, layer: L.hud, tag: 'undo', off: !q.t, go: () => this.undo() })); if (!waits) ui.add(s.button({ x: 175, y: -598, w: wide, h: 72, label: s.word('wait'), icon: art.get('wait'), iconSize: 38, size: 28, layer: L.hud, tag: 'wait', go: () => this.wait() }));
    s.lead(lead); this.lit = lead;
  }
  /** The paper at the bottom and the road on the map: whoever or whatever is chosen. */
  private show(): void {
    const { s, c, card, route } = this, { art } = s, q = this.state, sel = this.sel, y = -374; card.clear(); route.clear(); this.heads.clear(); card.add(s.plate('paper', 0, y, 688, 166, L.hud));
    const words = (x: number, name: string, text: string, wide: number): void => { card.add(s.text(x, y + 52, name, 32, C.ink, L.hud + 2, { align: 'left' })); const t = s.wrapped(text, 27, wide), n = t.split('\n').length; card.add(s.text(x, y - 20 - (n > 2 ? 4 : 0), t, n > 2 ? 24 : 27, '#4b4d56', L.hud + 2, { align: 'left' })); };
    if (sel && 'who' in sel) {
      const p = c.walkers[sel.who], [is, no] = TEMPER[p.temper], now = c.sky[q.t]; card.add(s.pic(art.get('big-' + p.who), -262, y, L.hud + 1, { width: 148, height: 148 })); words(-172, s.line(FOLK[p.who][0]), s.line(is) + (willing(p, now) || q.hand === sel.who || !s.line(no) || p.temper === 'rush' ? '' : (s.lang === 'en' ? ' ' : '') + s.line(no)), 500); this.road(sel.who); return;
    }
    if (sel) {
      const k = sel.stop, v = c.stops[k], next = c.walkers.map((p, i) => { for (let t = q.t; t < c.sky.length; t++) if (at(p, t) === k) return { i: i, t: t, d: p.drops.includes(k) }; return null; }).filter((n): n is { i: number; t: number; d: boolean } => !!n).sort((a, b) => a.t - b.t); const [x, yy] = this.spot(k); route.add(s.pic(art.get('ring'), x, yy - 34, L.ground + 2, { width: 170, height: 84 }));
      card.add(s.text(-326, y + 62, (k === c.goal ? s.word('stopGoal') + (s.lang === 'en' ? ' ' : '') : '') + s.word(v.roof ? 'stopRoof' : 'stopOpen'), 26, C.ink, L.hud + 2, { align: 'left' })); if (!next.length) { card.add(s.text(0, y - 10, s.word('nobody'), 27, '#4b4d56', L.hud + 2)); return; }
      const gap = Math.min(110, 670 / next.length); next.forEach((n, j) => { const px = (j - (next.length - 1) / 2) * gap; card.add(s.pic(art.get(c.walkers[n.i].who + '-0'), px, y + 4, L.hud + 1, { width: 76, height: 94 })); if (n.d) card.add(s.pic(art.get('hook'), px + 34, y + 22, L.hud + 3, { width: 38, height: 38 })); card.add(s.text(px, y - 60, clock(n.t), 26, C.ink, L.hud + 2)); }); return;
    }
    card.add(s.pic(art.get('big-umb' + this.patch), -270, y, L.hud + 1, { width: 62, height: 156 })); const first = q.t ? THOUGHTS[(q.t + Math.max(0, this.r.n)) % THOUGHTS.length] : null; words(-206, `${clock(q.t)}  ${s.word(c.stops[q.stop].roof ? 'stopRoof' : 'stopOpen')}`, first ? s.line(first) : s.word('tapPeople'), 530);
  }
  private road(i: number): void {
    const { s, c, route } = this, { art } = s, p = c.walkers[i], q = this.state;
    for (let j = 1; j < p.road.length; j++) { const w = this.ways.get([p.road[j - 1], p.road[j]].sort().join(''))!; let rest = 20; for (let m = 1; m < w.length; m++) { const dx = w[m][0] - w[m - 1][0], dy = w[m][1] - w[m - 1][1], d = Math.hypot(dx, dy); while (rest < d) { const a = s.pic(art.get('dash'), w[m - 1][0] + dx * rest / d, w[m - 1][1] + dy * rest / d, L.ground + 2, { width: 30, height: 12 }); a.angle = Math.atan2(dy, dx) * 180 / Math.PI; route.add(a); rest += 27; } rest -= d; } }
    for (const k of p.road) { const [x, y] = this.spot(k); let t = q.t + 1; while (t < c.sky.length && at(p, t) !== k) t++; if (p.drops.includes(k)) route.add(s.pic(art.get('hook'), x + 60, y - 50, L.tip - 6, { width: 56, height: 56 })); if (t < c.sky.length) for (const a of s.tag(x + (p.drops.includes(k) ? 6 : 14), y - 92, clock(t), 25, L.tip - 6, 'paper', 160)) route.add(a); }
  }

  // ───────── hints ─────────

  private say(t: string): void { this.note.clear(); for (const a of this.slip(t)) this.note.add(a); const me = ++this.said; void this.s.wait(2.4 + t.length * 0.04).then(() => { if (this.said === me) this.note.clear(); }); }
  private said = 0;
  /** A note lies on the card, never on the map. */
  private slip(t: string): Actor[] { const { s } = this, w = s.wrapped(t, 30, 630); return [s.plate('main', 0, -374, 700, 172, L.tip), s.text(0, -374, w, w.split('\n').length > 3 ? 27 : 30, C.ink, L.tip + 1)]; }
  private tell(h: Hint, quiet = false, at?: Pt): boolean {
    const { s } = this; if (s.kept.told.includes(h)) return false; s.tell(h); if (quiet) return true; this.note.clear(); this.said++; for (const a of this.slip(say(HINTS[h], s.lang))) this.note.add(a);
    if (at) { const f = this.note.add(s.pic(s.art.get('finger'), at[0], at[1], L.tip + 3, { width: 76, height: 93 })); let t = 0; s.each((dt) => { t += dt; f.x = at[0]; f.y = at[1] - 46 + 9 * Math.sin(t * 2.6); }, () => f.alive); } return true;
  }
  private hints(): void {
    const { c, r } = this, q = this.state, now = c.sky[q.t], n = r.n, right: Pt = [230, -540]; if (r.back) return; const here = c.walkers.filter((p) => at(p, q.t) === q.stop), hook = q.hand >= 0 && !choices(c, q)[1].tool;
    if (n === 0) { if (q.hand >= 0) { if (hook && at(c.walkers[q.hand], q.t) === c.goal) this.tell('hook', false, right); else if (!hook) this.tell('ride', false, [-120, -540]); return; } if (here.length && now !== 'r') { this.tell('rush'); return; } if (here.length) { this.tell('take', false, right); return; } this.tell('wait', false, right); return; }
    if (n < 0) { if (q.hand >= 0 && at(c.walkers[q.hand], q.t) === c.goal && !hook) this.tell('past'); return; }
    if (n === 1 && q.t === 0) { this.tell('tap', false, [this.folk[0].a.x, this.folk[0].a.y - 30]); return; } if (n === 1 && q.t > 1 && this.tell('strip', false, [this.cellAt(Math.min(c.sky.length - 2, q.t + 4)), STRIP.y])) return; if (n === 2 && q.t === 0) { this.tell('goal'); return; } if (n > 1 && q.hand < 0 && now === 'r' && !here.length && c.stops[q.stop].roof) { this.tell('roof'); return; } if (n === 3 && q.t === 0) { this.tell('sun'); return; } if (n === 5 && q.t === 0) { this.tell('away'); return; } if (MUST[n] && q.t === 0) this.tell('must');
  }
  private favour(): void { const { s, c } = this, w = c.walkers[c.favour]; this.say(together(this.r) > 1 ? s.word('favourGot') : s.word('favour', s.line(FOLK[w.who][0]))); }

  private pause(): void {
    const { s, sheet } = this; if (s.deep || this.over) return; s.deep = 1; s.ctx.platform.mayLeave(true); const top = L.sheet; sheet.add(s.veil(0.55)); sheet.add(s.plate('paper', 0, 10, 580, 640, top)); sheet.add(s.sign(0, 252, s.word('pause'), 58, C.ink, top + 1)); sheet.add(s.text(0, -250, s.wrapped(s.word('keep'), 27, 500), 27, '#4b4d56', top + 1)); const close = (): void => { sheet.clear(); s.deep = 0; s.ctx.platform.mayLeave(false); s.onBack = () => this.pause(); s.focusOn(this.lit); }; s.onBack = close;
    const b = (y: number, w: 'resume' | 'morning' | 'diary' | 'home', go: () => void, main = false): void => { sheet.add(s.button({ x: 0, y: y, w: 460, h: 92, kind: main ? 'main' : 'button', label: s.word(w), size: 34, layer: top + 1, tag: w, go: go })); }; b(156, 'resume', close, true); b(48, 'morning', () => { s.kept.run = fresh(this.r.n, this.r.back); s.save(); s.ctx.goto('day'); }); b(-60, 'diary', () => s.ctx.goto('diary')); b(-168, 'home', () => s.ctx.goto('title')); s.lead('resume');
  }
}
void lengthOf;
