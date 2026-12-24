// A night on the screen: one clearing after another, the pipe, what a dart will do before it is blown, and what it did.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { Heap, L, Scene, type Run } from './common';
import { clearing, NIGHTS, type Clearing } from './nights';
import { blow, copy, lasts, meets, over, reach, sing, twice, way, type Animal, type Charm, type Dir, type Field, type Kind, type News, type State } from './rules';
import { fires, lay, moves, start, type Laid, type Move } from './solve';
import { hear } from './sounds';
import { clamp, ease, easeBack, easeOut, type Button } from './stage';
import { CHARM_WORDS, KIND_NAMES, KIND_TEXT, NIGHT_NAMES, SORRY, TALK, type Word } from './words';

/** Lower edge of the clearing, and where Moss stands. */
const FOOT = -190, MOSS = -258, CHARMS: Charm[] = ['herb', 'soft', 'long', 'strong', 'shoes', 'spare', 'song'];
const VOICE: Record<Kind, number> = { hare: 1.35, tanuki: 1.1, deer: 0.95, owl: 1.2, hog: 1.45, sheep: 1.05, bear: 0.6 };

/** One animal: its picture, and the number over it. */
class Beast {
  readonly a: Actor; private badge: Actor; private num: Actor; private pillow: Actor | null = null; private pips: Actor[] = []; n = 0; drowsy = 0; private t: number; private pose = ''; x: number; y: number; up = 0; hush = false; readonly kind: Kind; private night: Night;
  constructor(night: Night, kind: Kind, i: number, x: number, y: number) {
    const { s, k } = night, b = Math.max(52, 46 * k); this.night = night; this.kind = kind; this.t = i * 1.7; this.x = x; this.y = y;
    this.a = s.pic(s.art.get(kind), x, y, L.beast, Art.size(kind, 1.2 * k)); this.badge = s.pic(s.art.get('badge'), x, y, L.num, { width: b, height: b }); this.num = s.text(x, y, '8', b * 0.6, C.ink, L.num + 1); for (let j = 0; j < 4; j++) this.pips.push(s.pic(s.art.get('bead'), 0, 0, L.num, { width: 22 * k, height: 22 * k })); this.look();
  }
  /** Asleep, drowsy or awake, by its numbers. */
  look(pose?: string): void {
    const { s, k } = this.night, p = pose ?? (this.n > 0 ? '-sleep' : this.drowsy ? '-yawn' : '');
    if (p !== this.pose) { this.pose = p; this.a.setImage(s.art.get(this.kind + p)); const own = s.kept.under[this.kind]; this.pillow?.kill(); this.pillow = p === '-sleep' && own !== undefined ? s.pic(s.art.get('pillow-' + own), 0, 0, L.beast, { width: 88 * k, height: 43 * k }) : null; }
    const on = this.n > 0 && !this.hush; this.badge.visible = this.num.visible = on; if (on) { this.num.setText(String(this.n)); this.badge.setImage(s.art.get(this.n <= 2 ? 'badge-low' : 'badge')); } this.pips.forEach((v, j) => { v.visible = !this.n && j < this.drowsy && !this.hush; });
  }
  hide(on: boolean): void { this.hush = on; this.look(); }
  tick(dt: number): void {
    const { k } = this.night, low = this.pose === '-sleep', q = Math.sin(this.t * (low ? 1.5 : 2.1)); this.t += dt; this.a.x = this.x; this.a.y = this.y + this.up + 6 * k; this.a.scaleY = 1 + q * (low ? 0.022 : 0.012); this.a.layer = L.beast + Math.round((460 - this.y) / 40) * 0.4 + (low ? 0 : 0.2);
    this.badge.x = this.num.x = this.x + 30 * k; this.badge.y = this.num.y = this.y + this.up + 32 * k; if (this.pillow) { this.pillow.x = this.x - 24 * k; this.pillow.y = this.y - 48 * k; this.pillow.layer = this.a.layer - 0.1; } this.pips.forEach((v, j) => { v.x = this.x + (j - (this.drowsy - 1) / 2) * 20 * k; v.y = this.y + 64 * k; });
  }
  pop(): void { void this.night.s.run(0.25, (q) => { if (this.badge.alive) this.badge.scaleX = this.badge.scaleY = 1 + 0.35 * Math.sin(q * Math.PI); }); }
  kill(): void { for (const a of [this.a, this.badge, this.num, ...this.pips]) if (a.alive) a.kill(); this.pillow?.kill(); }
}

class Night {
  readonly s: Scene; readonly run: Run; private o!: Clearing; private l!: Laid; private f!: Field; private st!: State; k = 1; private cs = 98; private col = 0; private dir: Dir = 0; private beasts: Beast[] = []; private phase: 'wait' | 'fire' | 'aim' | 'busy' | 'over' = 'wait'; private at: [number, number] = [0, 0];
  private me: Actor; private field = new Heap(); private pre = new Heap(); private bar = new Heap(); private pad = new Heap(); private tip = new Heap(); private aims: Button[] = []; private held = false; private rest = 0; private pushed = false; private sheet: Heap | null = null; private lastPick = -1; private tipLeft = 0; private flame: Actor | null = null; private hand: Actor | null = null;

  constructor(s: Scene) {
    this.s = s; const { ctx, art, kept } = s; this.run = kept.run!; s.pic(art.get('wood-' + this.run.night), 0, 0, L.sky, { width: 720, height: 1280 }); this.me = ctx.world.spawn({ x: 0, y: MOSS, image: art.get('moss-0'), size: { width: 130, height: 160 }, layer: L.air, tags: ['hero'] });
    s.steer = false; s.onBack = () => this.pause(); s.onGround = (x, y) => this.press(x, y); ctx.platform.mayLeave(false); s.each((dt) => this.tick(dt)); s.warm(['walk-1', 'walk-2', 'puff', 'yawn', 'crack', 'ring', 'reed', 'sweet', ...NIGHTS[this.run.night % 8].flatMap((c) => c.who.flatMap((k) => [k, k + '-yawn', k + '-sleep'])), ...CHARMS.map((c) => 'charm-' + c)]); void this.begin();
  }
  private X(c: number): number { return (c - (this.o.w - 1) / 2) * this.cs; }
  private Y(r: number): number { return FOOT + this.cs * (r + 0.5); }
  /** The very first clearing has one thing to press. */
  private get easy(): boolean { return this.run.night === 0 && this.run.i === 0 && !this.s.kept.done[0]; }

  // ───────── a clearing begins ─────────

  private async begin(): Promise<void> {
    const { s, run } = this; while (run.gifts > 0) { await this.choose(); run.gifts--; s.save(); }
    await this.clear();
  }
  private async clear(): Promise<void> {
    const { s, run } = this, { ctx } = s; this.phase = 'wait'; this.field.clear(); for (const b of this.beasts) b.kill(); this.beasts = []; this.pre.clear(); this.flame = null; this.o = clearing(run.night, run.i); this.cs = this.o.w <= 5 ? 126 : 98; this.k = this.cs / 98;
    this.l = await this.layOut(); const { f, s: st } = start(this.o, this.l, run.charms, run.cakes); this.f = f; this.st = run.st ? copy(run.st) : st; f.fire = run.fire; if (!run.st) { run.st = copy(st); s.save(); }
    ctx.platform.event('level_start', { level: run.night + 1, part: run.i + 1 }); this.col = this.st.me; this.dir = 0; this.lastPick = -1; const { me } = this; me.setImage(s.art.get('moss-0')); me.x = this.X(this.col); me.y = MOSS; me.alpha = me.scaleX = me.scaleY = 1;
    for (let y = 0; y < this.o.h; y++) for (let x = 0; x < this.o.w; x++) { const c = this.field.add(s.pic(s.art.get('cell'), this.X(x), this.Y(y), L.low, { width: this.cs, height: this.cs })); c.alpha = (x + y) % 2 ? 0.05 : 0.11; }
    this.st.all.forEach((a, i) => { const b = new Beast(this, a.kind, i, this.X(a.x), this.Y(a.y)); b.n = a.n; b.drowsy = a.drowsy; b.look(); this.beasts.push(b); b.a.scaleX = 0.01; void s.run(0.3, (q) => { if (b.a.alive) b.a.scaleX = easeBack(q); }, i * 0.07); }); if (f.fire) this.light(f.fire);
    this.top(); await s.wait(0.35); if (run.night >= 8 && !f.fire) { this.phase = 'fire'; this.at = fires(this.o, this.st.all).sort((a, b) => a[1] - b[1])[0]; this.controls(); this.aim(); this.say('fire'); return; }
    this.phase = 'aim'; this.best(); this.controls(); this.aim(); this.greet();
  }
  /** Lays the clearing out, a little in every frame. */
  private layOut(): Promise<Laid> {
    const { run, o, s } = this; if (this.easy) return Promise.resolve({ all: [1, 3].map((y): Animal => ({ kind: 'hare', x: 2, y: y, home: y, n: 0, drowsy: 0 })), few: 2, fire: null, way: [] });
    const g = lay(o, run.seed + run.i * 977, run.night >= 8); return new Promise((done) => { let on = true; s.each(() => { const end = Date.now() + 9; while (Date.now() < end) { const v = g.next(); if (v.done) { on = false; done(v.value); return; } } }, () => on); });
  }
  private good(c: number, d: Dir): boolean { return meets(this.f, this.st, c, d).some((i) => !(this.st.all[i].kind === 'hog' && !d)); }
  /** The first aim: whoever can be reached without a walk. */
  private best(): void { const all = moves(this.f).filter(([c, d]) => Math.abs(c - this.st.me) <= reach(this.f) && this.good(c, d)), m: Move = all.find(([c, d]) => c === this.st.me && !d) ?? all.find(([, d]) => !d) ?? all[0] ?? [this.st.me, 0]; this.col = m[0]; this.dir = m[1]; }
  /** What is new here, or one of the two says something. */
  private greet(): void {
    const { s, run } = this, first = !s.kept.told.includes('first'); if (first) { this.say('first'); const h = this.hand = s.pic(s.art.get('finger'), 130, -590, L.top, { width: 80, height: 98 }); let t = 0; s.each((dt) => { t += dt; h.y = -600 + Math.abs(Math.sin(t * 2.4)) * 16; }, () => h.alive); return; }
    for (const a of this.st.all) if (a.kind !== 'hare' && s.tell('is-' + a.kind)) { this.about(a.kind); return; }
    const d = s.ctx.input.device; if (run.i > 0 && s.tell('slant')) { this.say(d === 'touch' ? 'slant' : d === 'pad' ? 'slantPad' : 'slantKeys'); return; } if (this.o.cold > 1 && s.tell('chill')) { this.say('chillIs'); return; }
    if (run.i === 0 || s.ctx.random.chance(0.35)) { const t = TALK[(run.night * 3 + run.i + (run.seed % 7)) % TALK.length]; this.talk(t[0], s.line(t[1])); }
  }

  // ───────── words, bars, buttons ─────────

  private say(w: Word): void { this.tip.clear(); for (const a of this.s.tag(0, -390, this.s.word(w), 30, L.tip, 'paper', 680)) this.tip.add(a); this.tipLeft = 5; }
  private talk(who: 'm' | 'r', text: string): void { this.tip.clear(); for (const a of this.s.speak(who, text, -390, L.tip)) this.tip.add(a); this.tipLeft = 7; }
  private about(k: Kind): void { this.talk('r', `${this.s.line(KIND_NAMES[k])}: ${this.s.line(KIND_TEXT[k])}`); }
  private explain(c: Charm): void { const v = CHARM_WORDS[c]; this.talk('r', `${this.s.line(v.name)}: ${this.s.line(v.text)}`); }
  private top(): void {
    const { s, run, bar } = this, { art } = s, y = 588; bar.clear(); bar.add(s.plate('dark', 0, y, 704, 92, L.hud)); bar.add(s.button({ x: -300, y: y, w: 80, h: 72, icon: art.get('bars'), iconSize: 42, layer: L.hud + 1, tag: 'pause', go: () => this.pause() })); bar.add(s.text(-206, y, `${run.i + 1}/${NIGHTS[run.night % 8].length}`, 32, C.dim, L.hud + 1)); if (this.o.cold) bar.add(s.text(-102, y, s.word('chill', this.o.cold), 30, '#bfe3ff', L.hud + 1));
    bar.add(s.pic(art.get('dart'), 18, y, L.hud + 1, { width: 38, height: 69 })); bar.add(s.text(66, y, String(this.st.darts), 46, this.st.darts <= 2 ? C.amber : C.cream, L.hud + 1)); for (let i = 0; i < 3; i++) bar.add(s.pic(art.get(i < this.st.cakes ? 'cake' : 'cake-0'), 168 + i * 66, y, L.hud + 1, { width: 58, height: 58 }));
    // What was chosen along the way.
    CHARMS.filter((c) => run.charms.includes(c)).forEach((c, i) => { const x = -314 + i * 84, many = run.charms.filter((v) => v === c).length, song = c === 'song' && this.st.song, b = s.button({ x: x, y: 494, w: 76, h: 76, icon: art.get('charm-' + c), iconSize: 62, kind: song ? 'main' : 'none', layer: L.hud, tag: 'charm-' + c, go: () => song ? this.lullaby() : this.explain(c) }); bar.add(b); if (c === 'song' && !song) b.all[1].alpha = 0.4; if (many > 1) bar.add(s.text(x + 22, 470, '×' + many, 26, C.cream, L.hud + 3, { line: C.night, width: 5 })); });
  }
  private controls(): void {
    const { s, pad } = this, fire = this.phase === 'fire', three = !fire && !this.easy; pad.clear(); this.aims = [];
    if (three) for (const [d, x, i] of [[-1, -282, 2], [0, -168, 0], [1, -54, 1]] as [Dir, number, number][]) this.aims.push(pad.add(s.button({ x: x, y: -530, w: 106, h: 124, icon: s.art.get('aim-' + i), iconSize: 72, kind: d === this.dir ? 'main' : 'button', layer: L.hud, tag: 'aim' + d, go: () => this.turn(d) })));
    pad.add(s.button({ x: three ? 180 : 0, y: -530, w: three ? 320 : 380, h: 132, label: s.word(fire ? 'put' : 'blow'), size: 48, kind: 'main', layer: L.hud, tag: 'blow', go: () => { void this.go(); } }));
  }
  private turn(d: Dir): void { if (this.phase !== 'aim' || this.dir === d || this.col + d < 0 || this.col + d >= this.o.w) return; this.dir = d; this.lastPick = -1; hear(this.s.ctx, 'move', { volume: 0.35 }); this.aim(); }

  // ───────── aiming ─────────

  private tick(dt: number): void {
    for (const b of this.beasts) b.tick(dt); if (this.tipLeft > 0 && !this.s.deep) { this.tipLeft -= dt; if (this.tipLeft <= 0 && this.s.kept.told.includes('first')) this.tip.clear(); }
    if (this.flame) this.flame.alpha = 0.8 + 0.15 * Math.sin(this.s.ctx.time.now * 2.2); const { input } = this.s.ctx, st = input.stick('move'), side = Math.abs(st.x) > 0.6 ? Math.sign(st.x) : 0, high = Math.abs(st.y) > 0.6 && !side ? Math.sign(st.y) : 0, on = !!(side || high);
    if (this.s.deep || this.phase !== 'aim' && this.phase !== 'fire') { this.held = false; this.pushed = on; this.rest = 0.3; return; }
    this.rest -= dt; if (on && (!this.pushed || this.rest <= 0)) { this.rest = this.pushed ? 0.13 : 0.32; if (this.phase === 'fire') this.shift(side, high); else if (side) this.walk(this.col + side); else if (high > 0) this.turn(0); } this.pushed = on;
    if (this.phase === 'aim') { if (input.pressed('left')) this.turn(-1); if (input.pressed('right')) this.turn(1); if (input.pressed('song')) this.lullaby(); if (input.pressed('next')) this.next(); }
    if (input.pressed('use')) { void this.go(); return; }
    // A finger that goes on after touching the ground leads Moss, or the aim from one animal to the next.
    if (this.held) { if (!input.pointer.down) this.held = false; else this.lead(input.pointer.x, input.pointer.y, false); }
  }
  private press(x: number, y: number): void { if (this.s.deep || this.phase !== 'aim' && this.phase !== 'fire') return; this.held = true; this.lead(x, y, true); }
  private lead(x: number, y: number, fresh: boolean): void {
    const { o, st } = this, c = Math.round(x / this.cs + (o.w - 1) / 2), r = Math.floor((y - FOOT) / this.cs);
    if (this.phase === 'fire') { if (c >= 0 && c < o.w && r >= 0 && r < o.h && !st.all.some((a) => a.x === c && a.y === r) && (c !== this.at[0] || r !== this.at[1])) { this.at = [c, r]; hear(this.s.ctx, 'move', { volume: 0.35 }); this.aim(); } return; }
    if (y < FOOT && y > -330) { this.walk(clamp(c, 0, o.w - 1)); return; } const i = st.all.findIndex((a) => a.x === c && a.y === r); if (i < 0) return; if (st.all[i].n) { if (fresh) this.about(st.all[i].kind); return; } if (fresh || i !== this.lastPick) this.pick(i);
  }
  /** Aims at an animal; again on the same one: another way to reach it. */
  private pick(i: number): void {
    const all = moves(this.f).filter(([c, d]) => meets(this.f, this.st, c, d).includes(i)).sort((a, b) => this.cost(a, i) - this.cost(b, i)); if (!all.length) { if (this.lastPick !== i) { this.lastPick = i; hear(this.s.ctx, 'nope', { volume: 0.4 }); this.say('blocked'); } return; }
    let j = 0; if (this.lastPick === i) { j = all.findIndex(([c, d]) => c === this.col && d === this.dir) + 1; if (j >= all.length) j = 0; } this.lastPick = i; [this.col, this.dir] = all[j]; hear(this.s.ctx, 'move', { volume: 0.4 }); this.aim();
  }
  private cost([c, d]: Move, i: number): number { const far = Math.abs(c - this.st.me); return (far > reach(this.f) ? 20 : 0) + far + (d ? 0.5 : 0) + (this.st.all[i].kind === 'hog' && !d ? 90 : 0); }
  private next(): void { const up = this.st.all.map((a, i) => ({ a: a, i: i })).filter((v) => !v.a.n && moves(this.f).some(([c, d]) => meets(this.f, this.st, c, d).includes(v.i))); if (!up.length) return; this.pick(up[(up.findIndex((v) => v.i === this.lastPick) + 1) % up.length].i); }
  private walk(c: number): void { if (c < 0 || c >= this.o.w || c === this.col) return; this.col = c; this.lastPick = -1; if (c + this.dir < 0 || c + this.dir >= this.o.w) this.dir = 0; hear(this.s.ctx, 'move', { volume: 0.35 }); this.aim(); }
  private shift(dx: number, dy: number): void { let [x, y] = this.at; for (;;) { x += dx; y += dy; if (x < 0 || y < 0 || x >= this.o.w || y >= this.o.h) return; if (this.st.all.some((a) => a.x === x && a.y === y)) continue; this.at = [x, y]; hear(this.s.ctx, 'move', { volume: 0.35 }); this.aim(); return; } }

  /** Everything the dart will do, shown before it is blown. */
  private aim(): void {
    const { s, pre, f, st, k } = this, { art } = s; pre.clear(); for (const b of this.beasts) if (b.hush) b.hide(false); if (this.phase === 'fire') { this.warmth(); return; }
    if (this.phase !== 'aim') return; this.aims.forEach((b, i) => { b.all[0].setImage(art.plate(i - 1 === this.dir ? 'main' : 'button', 106, 124)); }); this.me.x = this.X(this.col); this.me.setImage(art.get('moss-' + (this.dir < 0 ? 2 : this.dir)));
    const hit = meets(f, st, this.col, this.dir), ends = hit.length ? st.all[hit[hit.length - 1]].y : 99; for (const d of [-1, 0, 1] as Dir[]) if (!this.easy || !d) this.beads(d, d === this.dir ? ends : 99);
    if (Math.abs(this.col - st.me) > reach(f)) for (const a of s.tag(clamp(this.me.x, -200, 200), MOSS - 58, s.word('step'), 26, L.num, 'dark', 400)) pre.add(a);
    if (!hit.length) return; const t = copy(st); blow(f, t, this.col, this.dir);
    t.all.forEach((a, i) => {
      const was = st.all[i], b = this.beasts[i];
      if (hit.includes(i)) { const bad = was.kind === 'hog' && !this.dir || !a.n && !a.drowsy, r = pre.add(s.pic(art.get('ring'), b.x, b.y + 4, L.num - 2, { width: this.cs * 1.24, height: this.cs * 1.24 })); void s.run(0.18, (q) => { if (r.alive) r.scaleX = r.scaleY = 1.12 - 0.12 * q; }); for (const v of s.tag(clamp(b.x, -290, 290), b.y + 86 * k, bad ? '×' : a.n ? s.word('sleeps', a.n) : '1/2', 26, L.num, bad ? 'none' : 'dark', 240)) pre.add(v); return; }
      // Only what is out of the ordinary is written: more than one beat lost, some won, or about to wake.
      if (!was.n || a.n === was.n - 1 && a.n || t.done && a.n === was.n) return; b.hide(true); const x = clamp(b.x + 18 * k, -290, 290), y = b.y + 32 * k; pre.add(s.plate(a.n >= was.n ? 'button' : 'main', x, y, 116, 52, L.num)); pre.add(s.text(x - 32, y, String(was.n), 32, C.ink, L.num + 1)); const p = pre.add(s.pic(art.get('left'), x + 2, y, L.num + 1, { width: 26, height: 26 })); p.scaleX = -1; pre.add(s.text(x + 35, y, a.n ? String(a.n) : '!', 34, a.n > was.n ? '#1f7a5c' : '#c2410c', L.num + 1));
    });
  }
  private beads(d: Dir, ends: number): void {
    const { s, pre } = this, on = d === this.dir, pts: [number, number][] = [[this.X(this.col), FOOT - 4]]; for (const [x, y] of way(this.f, this.col, d)) { if (y > ends) break; pts.push([this.X(x), this.Y(y)]); }
    for (let i = 0; i + 1 < pts.length; i++) for (const q of [0.25, 0.75]) { if (on && i + 2 === pts.length && ends < 99 && q > 0.5) continue; const [a, b] = [pts[i], pts[i + 1]], v = pre.add(s.pic(s.art.get('bead'), a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, L.low + 1, on ? { width: 28, height: 28 } : { width: 20, height: 20 })); v.alpha = on ? 0.95 : 0.2; }
  }
  /** The nine cells round a fire. */
  private warmCells([cx, cy]: [number, number], alpha: number, heap: Heap): void { for (let x = cx - 1; x <= cx + 1; x++) for (let y = cy - 1; y <= cy + 1; y++) if (x >= 0 && y >= 0 && x < this.o.w && y < this.o.h) heap.add(this.s.box(this.X(x), this.Y(y), this.cs - 6, this.cs - 6, C.amber, L.low + 1, 14)).alpha = alpha; }
  /** The fire before it is set down: whom it warms, and how long everybody would sleep. */
  private warmth(): void {
    const { s, pre, at, cs } = this, f: Field = { ...this.f, fire: at }; this.warmCells(at, 0.35, pre); pre.add(s.pic(s.art.get('flame'), this.X(at[0]), this.Y(at[1]), L.low + 2, { width: cs * 2.6, height: cs * 2.6 })); pre.add(s.pic(s.art.get('fire'), this.X(at[0]), this.Y(at[1]), L.beast + 9, { width: cs, height: cs }));
    this.st.all.forEach((a, i) => { const n = lasts(f, a), warm = Math.abs(a.x - at[0]) < 2 && Math.abs(a.y - at[1]) < 2, b = this.beasts[i]; for (const v of s.tag(clamp(b.x, -290, 290), b.y + 80 * this.k, n > 0 ? s.word('sleeps', n) : '×', 26, L.num, warm ? 'main' : 'dark', 240)) pre.add(v); });
  }
  private light(at: [number, number]): void { const { s, field, cs } = this; this.warmCells(at, 0.2, field); this.flame = field.add(s.pic(s.art.get('flame'), this.X(at[0]), this.Y(at[1]), L.low + 2, { width: cs * 2.8, height: cs * 2.8 })); field.add(s.pic(s.art.get('fire'), this.X(at[0]), this.Y(at[1]), L.beast + 1, { width: cs, height: cs })); }

  // ───────── the dart ─────────

  private keep(): void { this.run.st = copy(this.st); this.s.save(); }
  private lullaby(): void { if (this.phase !== 'aim' || !this.st.song) return; if (!this.st.all.some((a) => a.n)) { this.explain('song'); return; } sing(this.st); hear(this.s.ctx, 'song', { volume: 0.5 }); this.st.all.forEach((a, i) => { const b = this.beasts[i]; if (!a.n) return; b.n = a.n; b.look(); b.pop(); this.cloud(b.x, b.y + 60 * this.k); }); this.keep(); this.top(); this.aim(); }
  private cloud(x: number, y: number): void { const { s } = this, a = s.pic(s.art.get('yawn'), x, y, L.num + 3, { width: 72 * this.k, height: 48 * this.k }); void s.run(0.9, (q) => { a.x = x + 18 * q; a.y = y + 30 * q; a.alpha = q < 0.6 ? 1 : (1 - q) / 0.4; a.scaleX = a.scaleY = 0.6 + 0.5 * easeOut(q); }).then(() => a.kill()); }
  /** Why this dart would be wasted, if it would. */
  private vain(): Word | '' { const { f, st } = this, hit = meets(f, st, this.col, this.dir).map((i) => st.all[i]); return !hit.length ? 'nobody' : hit.length === 1 && hit[0].kind === 'hog' && !this.dir ? 'spikes' : hit.every((a) => lasts(f, a) <= 0) ? 'never' : ''; }
  private async go(): Promise<void> {
    const { s, st, f, run } = this, { ctx } = s; if (s.deep) return;
    if (this.phase === 'fire') { f.fire = run.fire = [this.at[0], this.at[1]]; this.pre.clear(); this.light(f.fire); hear(ctx, 'land', { volume: 0.5 }); this.phase = 'aim'; s.save(); this.best(); this.controls(); this.aim(); this.tip.clear(); this.greet(); return; }
    if (this.phase !== 'aim') return; const no = this.vain(); if (no) { hear(ctx, 'nope', { volume: 0.45 }); this.say(no); return; }
    this.phase = 'busy'; this.pre.clear(); for (const b of this.beasts) if (b.hush) b.hide(false); this.hand?.kill(); this.hand = null; if (s.tell('first')) this.tip.clear(); const news: News[] = [], walk = Math.abs(this.col - st.me) > reach(f); blow(f, st, this.col, this.dir, news); this.keep();
    if (walk) { hear(ctx, 'step1', { volume: 0.3 }); void s.wait(0.13).then(() => hear(ctx, 'step2', { volume: 0.3 })); } for (const n of news) await this.show(n);
    st.all.forEach((a, i) => { const b = this.beasts[i]; b.n = a.n; b.drowsy = a.drowsy; b.x = this.X(a.x); b.y = this.Y(a.y); b.look(); }); this.top(); const end = over(st);
    if (end === 'won') { void this.passed(); return; } if (end) { void this.failed(); return; } this.phase = 'aim'; this.lastPick = -1; if (!this.good(this.col, this.dir)) this.best(); this.aim();
  }
  private async show(n: News): Promise<void> {
    const { s, k } = this, { ctx, art } = s, b = 'i' in n ? this.beasts[n.i] : null;
    if (n.is === 'dart') {
      const pts: [number, number][] = [[this.X(n.col), FOOT - 20]]; for (const [x, y] of way(this.f, n.col, n.dir)) { pts.push([this.X(x), this.Y(y) + (y === n.to[1] && n.hit.length ? 0 : 20 * k)]); if (y === n.to[1]) break; } hear(ctx, 'puff', { volume: 0.7, rate: 0.95 + ctx.random.next() * 0.1 }); const p = s.pic(art.get('puff'), pts[0][0] + n.dir * 34, FOOT + 6, L.air + 1, { width: 60, height: 60 }); void s.run(0.5, (q) => { p.alpha = 1 - q; p.scaleX = p.scaleY = 0.5 + q; p.y = FOOT + 6 + 16 * q; }).then(() => p.kill());
      const d = s.pic(art.get('dart'), pts[0][0], pts[0][1], L.air - 1, { width: 36 * k, height: 66 * k }), m = pts.length - 1; await s.run(0.075 * m + 0.05, (q) => { const v = Math.min(m - 0.0001, q * m), i = Math.floor(v), u = v - i, [a, z] = [pts[i], pts[i + 1]]; d.x = a[0] + (z[0] - a[0]) * u; d.y = a[1] + (z[1] - a[1]) * u; d.angle = -Math.atan2(z[0] - a[0], z[1] - a[1]) * 180 / Math.PI; }); d.kill();
    } else if (n.is === 'sleep' && b) {
      hear(ctx, 'yawn', { volume: 0.4, rate: VOICE[b.kind] }); b.drowsy = 0; b.look('-yawn'); this.cloud(b.x + 20 * k, b.y + 44 * k); await s.run(0.34, (q) => { b.up = 8 * k * Math.sin(q * Math.PI); }); b.up = 0; b.n = n.n; b.look(); b.pop(); hear(ctx, 'thud', { volume: 0.4 }); hear(ctx, 'sleep' + ctx.random.int(1, 2), { volume: 0.3, rate: VOICE[b.kind] }); if (s.tell('number')) this.say('number');
    } else if (n.is === 'drowsy' && b) { hear(ctx, 'yawn', { volume: 0.4, rate: VOICE[b.kind] }); b.drowsy = 4; b.look(); this.cloud(b.x + 20 * k, b.y + 44 * k); if (s.tell('drowsy')) this.say('drowsy'); await s.wait(0.35);
    } else if (n.is === 'noise' && b) { b.n -= n.by; b.look(); b.pop(); const c = s.pic(art.get('crack'), b.x + 30 * k, b.y + 32 * k, L.num - 1, { width: 92 * k, height: 92 * k }); void s.run(0.45, (q) => { c.scaleX = c.scaleY = 0.8 + 0.4 * q; c.alpha = 1 - q; }).then(() => c.kill()); if (s.kept.told.includes('slant') && s.tell('noise')) this.say('noise'); await s.wait(0.1);
    } else if (n.is === 'yawn' && b) { b.n += n.by; b.look(); b.pop(); this.cloud(b.x, b.y + 50 * k); await s.wait(0.12);
    } else if (n.is === 'beat') { n.n.forEach((v, i) => { const q = this.beasts[i]; if (v !== q.n && v > 0) { q.n = v; q.look(); } }); await s.wait(0.12);
    } else if (n.is === 'wake' && b) { b.n = 0; b.look(); this.wakeUp(b); const y0 = b.y, y1 = this.Y(n.to[1]); await s.run(0.32, (q) => { b.y = y0 + (y1 - y0) * ease(q); b.up = 26 * k * Math.sin(q * Math.PI); }); b.up = 0; if (s.tell('woke')) this.say('woke');
    } else if (n.is === 'cake' && b) {
      b.n = 0; b.look(); this.wakeUp(b); const x0 = b.x, y = b.y; await s.run(0.25, (q) => { b.y = y + (MOSS + 60 - y) * ease(q); }); hear(ctx, 'cake', { volume: 0.5 }); const c = s.pic(art.get('cake'), b.x, b.y, L.num + 2, { width: 58, height: 58 }), x1 = this.X(n.to[0]), y1 = this.Y(n.to[1]), y0 = b.y; await s.run(0.45, (q) => { b.x = x0 + (x1 - x0) * q; b.y = y0 + (y1 - y0) * ease(q); b.up = 26 * Math.abs(Math.sin(q * Math.PI * 3)); c.x = b.x; c.y = b.y + b.up + 10; }); b.up = 0; c.kill(); if (s.tell('cake')) this.say('cake');
    } else if (n.is === 'hoot' && b) { hear(ctx, 'hoot', { volume: 0.45 }); const r = s.pic(art.get('ring'), b.x, b.y, L.num - 2, { width: 130, height: 130 }); void s.run(0.7, (q) => { r.scaleX = r.scaleY = 0.6 + q * 3.2 * k; r.alpha = 1 - q; }).then(() => r.kill()); await s.wait(0.25);
    } else if (n.is === 'spikes' || n.is === 'never') { hear(ctx, 'never', { volume: 0.4 }); this.say(n.is); }
  }
  private wakeUp(b: Beast): void { hear(this.s.ctx, 'wake' + this.s.ctx.random.int(1, 3), { volume: 0.45, rate: VOICE[b.kind] }); }

  // ───────── how it ends ─────────

  private async passed(): Promise<void> {
    const { s, run, me } = this, { ctx, art, kept } = s, id = run.night + '/' + run.i, last = run.i === NIGHTS[run.night % 8].length - 1; this.phase = 'over'; this.pad.clear(); this.say('won'); this.tipLeft = 99; hear(ctx, 'all', { volume: 0.5 }); ctx.platform.event('level_end', { level: run.night + 1, part: run.i + 1, won: true, darts: this.st.darts });
    run.cakes = this.st.cakes; run.woke += this.st.woke; run.st = null; run.fire = null; run.i++; if (!last) run.gifts = 1;
    if (!kept.got.includes(id)) { kept.got.push(id); kept.sweets++; const c = s.pic(art.get('sweet'), 0, 60, L.num + 6, { width: 110, height: 110 }); hear(ctx, 'sweet', { volume: 0.5 }); void s.run(0.4, (q) => { c.scaleX = c.scaleY = easeBack(q); }).then(() => s.run(0.5, (q) => { c.y = 60 + 300 * q; c.alpha = 1 - q; }, 0.7)).then(() => c.kill()); }
    if (last) { kept.done[run.night] = true; kept.fails[run.night] = 0; if (!run.woke) kept.quiet[run.night] = true; kept.run = null; } s.save(); await s.wait(0.6);
    const x0 = me.x, y0 = me.y; let foot = 0; await s.run(2, (q) => { me.x = x0 * (1 - q) + Math.sin(q * 6.28) * 50; me.y = y0 + (500 - y0) * q; me.scaleX = me.scaleY = 1 - 0.3 * q; const f = 1 + Math.floor(q * 12) % 2; if (f !== foot) { foot = f; me.setImage(art.get('walk-' + f)); hear(ctx, 'step' + f, { volume: 0.12 }); } me.alpha = q > 0.85 ? (1 - q) / 0.15 : 1; });
    this.tip.clear(); if (last) this.dawn(); else await this.begin();
  }
  private panel(h: number): Heap { const { s } = this, p = new Heap(); this.sheet = p; s.deep++; p.add(s.veil()); p.add(s.plate('card', 0, 0, 640, h, L.sheet)); return p; }
  private shut(): void { this.sheet?.clear(); this.sheet = null; this.s.deep--; }
  /** Three charms, one of them comes along. */
  private choose(): Promise<void> {
    const { s, run } = this, { art, ctx } = s, h = this.panel(900), three = ctx.random.shuffle(CHARMS.filter((c) => c === 'herb' || c === 'spare' || !run.charms.includes(c))).slice(0, 3); h.add(s.sign(0, 378, s.word('pick'), 54, C.ink, L.sheet + 1)); hear(ctx, 'page', { volume: 0.4 }); s.onBack = null;
    return new Promise((done) => {
      three.forEach((c, i) => { const y = 214 - i * 232, v = CHARM_WORDS[c]; h.add(s.button({ x: 0, y: y, w: 580, h: 212, kind: 'paper', layer: L.sheet + 1, tag: 'pick' + i, go: () => { run.charms.push(c); hear(ctx, 'buy', { volume: 0.4 }); this.shut(); s.onBack = () => this.pause(); done(); } })); h.add(s.pic(art.get('charm-' + c), -204, y, L.sheet + 3, { width: 140, height: 140 })); h.add(s.text(-116, y + 50, s.line(v.name), 36, C.ink, L.sheet + 3, { align: 'left' })); h.add(s.text(-116, y - 28, s.wrapped(s.line(v.text), 27, 370), 27, '#4a5490', L.sheet + 3, { align: 'left' })); });
      s.lead('pick0');
    });
  }
  private dawn(): void {
    const { s, run } = this, { ctx, art, kept } = s, h = this.panel(760), quiet = !run.woke, n = run.night, top = L.sheet + 1; hear(ctx, quiet ? 'stamp' : 'won', { volume: 0.6 }); ctx.platform.mayLeave(true); h.add(s.text(0, 316, (n < 8 ? s.word('night', n + 1) : s.word('coldNight', n - 7)) + '  ' + s.line(NIGHT_NAMES[n % 8]), 30, '#4a5490', top)); h.add(s.sign(0, 252, s.word('dawn'), 52, C.ink, top));
    const a = h.add(s.pic(art.get(kept.quiet[n] ? 'stamp' : 'stamp-0'), 0, 116, top, { width: 170, height: 170 })); if (quiet) void s.run(0.35, (q) => { if (a.alive) { a.scaleX = a.scaleY = 1.8 - 0.8 * easeOut(q); a.alpha = q; } }); h.add(s.text(0, -14, s.wrapped(quiet ? s.word('quiet') : s.word('some', run.woke), 28, 540), 28, C.ink, top)); h.add(s.pic(art.get('sweet'), -40, -106, top, { width: 64, height: 64 })); h.add(s.text(26, -106, String(kept.sweets), 40, C.ink, top));
    const next = n + 1, home = n === 7 && !kept.ended, more = home || next < 16 && (next !== 8 || kept.ended); if (more) h.add(s.button({ x: 0, y: -210, w: 480, h: 112, label: s.word(home ? 'goOn' : 'nextNight'), size: 40, kind: 'main', layer: top, tag: 'next', go: () => { if (home) { ctx.goto('end'); return; } setOut(s, next); ctx.goto('night'); } })); h.add(s.button({ x: 0, y: -320, w: 480, h: 84, label: s.word('nights'), size: 32, layer: top, tag: 'nights', go: () => ctx.goto('nights') })); s.lead(more ? 'next' : 'nights'); s.onBack = () => ctx.goto('nights'); if (next < 16) s.warm(['wood-' + next]);
  }
  private async failed(): Promise<void> {
    const { s, run, st } = this, { ctx, kept, art } = s, top = L.sheet + 1; this.phase = 'over'; this.pad.clear(); this.pre.clear(); this.tip.clear(); await s.wait(0.5); hear(ctx, 'lost', { volume: 0.5 }); const h = this.panel(780); ctx.platform.mayLeave(true); h.add(s.sign(0, 322, s.wrapped(s.word('lost'), 38, 580), 38, C.ink, top)); h.add(s.text(0, 246, s.word(st.cakes <= 0 ? 'noCake' : 'noDart'), 30, '#4a5490', top));
    const who = st.all.filter((a) => !a.n).slice(0, 4); who.forEach((a, i) => { h.add(s.pic(art.get(a.kind), (i - (who.length - 1) / 2) * 130, 138, top, { width: 140, height: 140 })); }); const why = who.some((a) => a.kind === 'tanuki') ? 'tanuki' : st.woke && st.all.some((a) => a.kind === 'owl') ? 'owl' : st.all.some((a) => a.kind === 'bear' && a.n) ? 'bear' : '', [p, line] = SORRY[why]; h.add(s.pic(art.get(p === 'r' ? 'reed' : 'walk-1'), -236, 10, top, { width: 84, height: 98 })); h.add(s.text(40, 10, s.wrapped(s.line(line), 28, 430), 28, C.ink, top));
    if (run.flute) { h.add(s.button({ x: 0, y: -182, w: 520, h: 116, label: s.word('whistle'), icon: art.get('flute'), iconSize: 80, size: 38, kind: 'main', layer: top, tag: 'whistle', go: () => this.whistle() })); h.add(s.text(0, -90, s.wrapped(s.word('whistleIs'), 26, 560), 26, '#4a5490', top)); s.lead('whistle'); }
    else { ctx.platform.event('game_over', { level: run.night + 1, part: run.i + 1 }); h.add(s.text(0, -120, s.wrapped(s.word('more', Math.min(3, (kept.fails[run.night] ?? 0) + 1)), 30, 540), 30, C.ink, top)); s.lead('dusk'); }
    h.add(s.button({ x: 0, y: -306, w: 520, h: 96, label: s.word('dusk'), size: 34, kind: run.flute ? 'button' : 'main', layer: top, tag: 'dusk', go: () => this.dusk() })); s.onBack = null;
  }
  private whistle(): void { const { s, run } = this; if (this.sheet) this.shut(); s.onBack = () => this.pause(); s.ctx.platform.mayLeave(false); run.flute = false; run.st = null; run.fire = null; run.woke += this.st.woke; s.save(); hear(s.ctx, 'flute', { volume: 0.6 }); void this.clear(); }
  private dusk(): void { const { s, run } = this, { kept } = s; kept.fails[run.night] = (kept.fails[run.night] ?? 0) + 1; setOut(s, run.night); s.ctx.goto('night'); }
  private pause(): void {
    if (this.s.deep || this.phase !== 'aim' && this.phase !== 'fire') return; const { s, run } = this, h = this.panel(880), top = L.sheet + 1; s.ctx.platform.mayLeave(true); h.add(s.sign(0, 374, s.word('pause'), 46, C.ink, top)); const close = (): void => { this.shut(); s.onBack = () => this.pause(); s.ctx.platform.mayLeave(false); }; s.onBack = close; let y = 270; h.add(s.button({ x: 0, y: y, w: 520, h: 104, label: s.word('back'), size: 38, kind: 'main', layer: top, tag: 'back', go: close })); y -= 110;
    if (run.flute) { h.add(s.button({ x: 0, y: y, w: 520, h: 92, label: s.word('whistle'), icon: s.art.get('flute'), iconSize: 62, size: 32, layer: top, tag: 'whistle', go: () => { this.phase = 'wait'; this.pad.clear(); this.tip.clear(); this.whistle(); } })); y -= 102; } h.add(s.button({ x: 0, y: y, w: 520, h: 84, label: s.word('leave'), size: 30, layer: top, tag: 'leave', go: () => s.ctx.goto('nights') })); y -= 100;
    [...new Set(this.o.who)].forEach((k, i) => { h.add(s.pic(s.art.get(k), -262, y - i * 78, top, { width: 82, height: 82 })); h.add(s.text(-212, y - i * 78, s.wrapped(s.line(KIND_TEXT[k]), 24, 490), 24, C.ink, top, { align: 'left' })); }); s.lead('back');
  }
}

/** A fresh evening: three biscuits, the whistle, and something more after every evening that went wrong. */
export function setOut(s: Scene, n: number): void { const { kept } = s; kept.run = { night: n, i: 0, charms: [], cakes: 3, flute: true, woke: 0, gifts: Math.min(3, kept.fails[n] ?? 0), seed: s.ctx.random.int(1, 1e8), st: null, fire: null }; s.save(); }
export function night(ctx: Ctx): void { const s = new Scene(ctx, 'wood'); if (!s.kept.run) setOut(s, 0); void new Night(s); }
