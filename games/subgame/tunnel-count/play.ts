// One ride: the carriage, the song that goes out, the taps, the two lines of light.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic, wearNo } from './art';
import { Rails } from './clock';
import { BAR, Dark, MOST_OIL, LEAD_IN, lastTunnel, paceAt, ranFrom, starsOf, wayOf, type Item, type Mouth, type Noise, type Stretch, type Verdict, type Way } from './rules';
import { ROUND, songOf } from './sounds';
import { H, Page, W, fill, sk, write } from './ui';
import { LINES, STOPS_, T, langOf, say, type Lang, type Line } from './words';

export interface Job { /** Number of the stretch; -1 is the last train. */ no: number; stretch: Stretch; oil: number; worn: Item[]; shut: boolean; teach: boolean; shift: number }
export interface Fallen { tunnel: number; ran: { beat: number; early: boolean } | null }
interface Lit { a: Actor; to: number; slow: number }
const Y = { cabin: 290, window: 386, plate: -330, hint: -566 }, clamp = (v: number, a = 0, b = 1): number => Math.max(a, Math.min(b, v)), ease = (t: number): number => { const k = clamp(t); return k * k * (3 - 2 * k); };

export class Ride {
  rails: Rails; way: Way; sleep = 100; oil: number; ended: 'there' | 'woke' | null = null; verdicts: Verdict[] = []; fallen: Fallen | null = null; taps = 0; halves = 0; /** Unevenness of every gap, in parts of a beat. */ wobble: number[] = [];
  /** Beats got through, for the last train. */ far = 0;
  private lang: Lang; private at = 0; private dark: Dark | null = null; private judged = true; private all: Actor[] = []; private page: Page;
  private held = -1; private heldUsed = false; private open: [number, number] | null = null; private hearing: number[] = []; private lastTap = -9; private gaveHalf = false; private time = 0; private night = 0; private hole = 1; private slide = 0; private shiftX = 0; private early = 0; private warm = 0;
  private lands: Actor[] = []; private rocks: Actor[] = []; private veil!: Actor; private who!: Actor; private body!: Actor; private cover!: Actor; private lampA!: Actor; private drops: Actor[] = []; private beatA!: Actor; private glowA!: Actor; private mood = -1; private strip!: { train: Actor; x: number; w: number }; private bar!: Actor; private barW = 380;
  private hint: { p: Actor; t: Actor | null; key: string; until: number; icon: Actor | null } | null = null; private lines: Actor[] = []; private linesTo = 0; private finger: Actor | null = null; private hand: Actor | null = null; private brew: Actor | null = null; private tail: Actor | null = null; private pops: Lit[] = [];
  private loops: Record<string, { volume: number; stop(f?: number): void }> = {}; private rolls: { volume: number; stop(f?: number): void }; private echoes: number[] = []; private frogAt = 3; private bottleGlow: Actor | null = null; private lost = false; private frozen = false; private told = new Set<string>(); private count: Actor | null = null;

  constructor(private ctx: Ctx, readonly job: Job) {
    this.lang = langOf(ctx); const s = job.stretch; this.oil = job.oil; this.way = job.no < 0 ? { mouths: [{ n: lastTunnel(0), start: LEAD_IN - 1 }], paces: wayOf(s).paces.slice(0, 1), end: 1e9 } : wayOf(s); this.page = new Page(ctx, 60); this.build();
    this.rails = new Rails(ctx, this.way.paces, ROUND[s.line], (bpm) => songOf(s.line, bpm)); this.rolls = ctx.audio.loop('roll', { volume: 0.12 }); for (const n of s.noise) if (n !== 'echo' && n !== 'frogs') this.loops[n] = ctx.audio.loop(n, { volume: 0 });
  }
  private put(x: number, y: number, image: string, layer: number, scale = 1): Actor { const a = this.ctx.world.spawn({ x, y, image: pic(this.ctx, image), layer }); a.scaleX = a.scaleY = scale; this.all.push(a); return a; }
  private build(): void {
    const { ctx, job } = this, l = job.stretch.line, no = job.no < 0 ? 29 : job.no;
    this.put(0, Y.window, 'sky.' + l, 0); for (let i = 0; i < 3; i++) { this.lands.push(this.put(i * 900, Y.window - 4, 'land.' + l, 1)); this.rocks.push(this.put(i * 900 + 1400, Y.window, 'rock', 2)); } this.put(0, Y.cabin, 'cabin', 5); this.put(0, -324, 'desk', 6);
    this.body = this.put(96, 116, 'body.' + wearNo(no), 8); this.who = this.put(-196, 138, `who.${no}.0`, 9, 0.98); this.cover = this.put(112, 104, 'blanket.' + l, 10);
    this.glowA = this.put(0, 420, 'light', 12); this.glowA.alpha = 0.2; this.veil = this.put(0, Y.plate, 'dark', 40); this.veil.alpha = 0;
    this.put(0, Y.plate, 'plate', 20); this.beatA = this.put(0, Y.plate, 'beat', 22); this.beatA.alpha = 0;
    this.lampA = this.put(-262, -196, 'lamp', 45, 0.95); this.put(262, -206, 'bottle.' + job.oil, 45); for (let i = 0; i < job.oil; i++) { const d = this.put(262 + (i % 2 ? 24 : -24), -308 + Math.floor(i / 2) * (job.oil < 5 ? 52 : 45) + (job.oil < 5 ? 5 : 0), 'dropoff', 46, job.oil < 5 ? 1.05 : 0.88); this.drops.push(d); } this.showOil(-1);
    if (job.worn.includes('watch')) { this.put(-262, -392, 'dial', 45); this.hand = this.put(-262, -392, 'pivot', 46); } if (job.worn.includes('tea')) { this.put(262, -412, 'cup', 45); this.brew = this.put(260, -388, 'brew', 46); }
    if (job.worn.includes('cat')) { this.put(236, 236, 'cat0', 41, 0.95); this.tail = this.put(318, 238, 'tail', 40.5, 0.9); }
    const p = this.page, name = job.no < 0 ? say(T.last, this.lang) : `${say(LINES[l], this.lang)}  ${say(STOPS_[job.no][0], this.lang)}`; p.panel(-40, 588, 560, 88, 'bar'); this.count = p.text(-40, 606, name, 30, PAL.cream, { room: 520 });
    const w = 500, x0 = -40 - w / 2, add = (a: number, b: number, c: string, h: number): Actor => p.keep(ctx.world.spawn({ x: x0 + ((a + b) / 2) * w, y: 568, layer: 64, shape: { kind: 'rect', width: Math.max(3, (b - a) * w), height: h, color: c, radius: h / 2 } }));
    add(0, 1, PAL.honey, 6); if (job.no >= 0) for (const m of this.way.mouths) add(m.start / this.way.end, (m.start + m.n) / this.way.end, '#0a0d22', 16); this.strip = { train: p.keep(ctx.world.spawn({ x: x0, y: 568, layer: 66, shape: { kind: 'circle', radius: 11, color: '#fff3c4' } })), x: x0, w };
    // How deep the sleep is, with the two marks for three and two stars.
    p.panel(0, 20, 470, 46, 'dark'); p.image(-208, 20, pic(ctx, 'moon'), 0.62); const back = p.keep(ctx.world.spawn({ x: 14, y: 20, layer: 62, shape: { kind: 'rect', width: this.barW + 6, height: 20, color: '#0c0a14', radius: 10 } })); void back; this.bar = p.keep(ctx.world.spawn({ x: 14, y: 20, layer: 63, shape: { kind: 'rect', width: this.barW, height: 14, color: '#8fb4ff', radius: 7 } })); for (const [v, n] of [[90, 3], [65, 2]]) { const x = 14 - this.barW / 2 + (this.barW * v) / 100; p.keep(ctx.world.spawn({ x, y: 20, layer: 64, shape: { kind: 'rect', width: 3, height: 22, color: PAL.honey } })); for (let i = 0; i < n; i++) p.image(x + (i - (n - 1) / 2) * 17 - 2, 43, pic(ctx, 'star'), 0.34, 4); }
    if (job.shut) { this.lost = false; const a = ctx.world.spawn({ x: 0, y: 0, layer: 80, shape: { kind: 'rect', width: W * 2, height: H * 2, color: '#0b0a14' } }); a.alpha = 0; void a.tween({ alpha: 0.985 }, 2.4); this.all.push(a); this.tell(T.shutHint, 'shut', 5); }
    this.face();
  }
  private showOil(spent: number): void { this.drops.forEach((d, i) => d.setImage(pic(this.ctx, i < this.oil ? 'dropon' : 'dropoff'))); if (spent >= 0) this.flare(this.drops[spent].x, this.drops[spent].y, 0.5, 0.8); }
  private flare(x: number, y: number, scale: number, seconds: number, layer = 47): void { const a = this.put(x, y, 'halo', layer, scale * 0.5); a.alpha = 0.9; void a.tween({ scaleX: scale, scaleY: scale, alpha: 0 }, seconds, 'out').then(() => { if (a.alive) a.kill(); }); }
  private face(): void { const m = this.ended === 'woke' ? 2 : this.sleep < 62 ? 1 : 0; if (m !== this.mood) { this.mood = m; this.who.setImage(pic(this.ctx, `who.${this.job.no < 0 ? 29 : this.job.no}.${m}`)); } }
  /** A sentence on its plate at the bottom. */
  private tell(l: Line, key: string, seconds: number, icon = '', ...more: (string | number)[]): void {
    if (this.hint?.key === key) { this.hint.until = this.time + seconds; return; } this.hush(); const x = icon ? 44 : 0, f = fill(say(l, this.lang, ...more), 34, icon ? 520 : 600, 88), top = this.job.shut ? 82 : 50, p = sk.panel({ x: 0, y: Y.hint, width: 680, height: 106, style: 'hint', layer: top }), t = write(this.ctx, x, Y.hint, f.text, f.size, PAL.cream, top + 2, { room: icon ? 540 : 630 }), i = icon ? this.ctx.world.spawn({ x: -276, y: Y.hint, image: pic(this.ctx, icon), layer: top + 2 }) : null; this.hint = { p, t, key, until: this.time + seconds, icon: i }; this.told.add(key);
  }
  private hush(): void { if (!this.hint) return; this.hint.p.kill(); this.hint.t?.kill(); this.hint.icon?.kill(); this.hint = null; }

  private get mouth(): Mouth | undefined { return this.way.mouths[this.at]; }
  /** Beat of the hand, on this device. */
  private hit(age: number): number { return this.rails.beat - ((Math.min(age, 0.25) + this.job.shift / 1000) * paceAt(this.way.paces, this.rails.beat)) / 60; }
  private knock(x: number): void {
    const { ctx } = this, m = this.mouth, step = this.dark?.step ?? 1; let n = 2;
    if (this.job.worn.includes('cane')) { const off = (x - this.lastTap) / step - 1; if (Math.abs(off) < 0.45) n = off < -0.085 ? 4 : off < -0.035 ? 3 : off > 0.085 ? 0 : off > 0.035 ? 1 : 2; }
    ctx.audio.play('knock' + n, { volume: 0.75 }); if (this.job.stretch.noise.includes('echo')) this.echoes.push(x + 0.5); const near = Math.abs(x - Math.round(x)) * 60000 / this.rails.speed, good = !this.dark && near <= 45, a = this.put(0, Y.plate, good ? 'beatg' : 'knock', 23, 0.42); a.alpha = 0.95; void a.tween({ scaleX: good ? 1.25 : 1.1, scaleY: good ? 1.25 : 1.1, alpha: 0 }, 0.4, 'out').then(() => { if (a.alive) a.kill(); }); this.taps++; if (!this.dark && near < 130) this.warm++; void m;
  }
  private tap(age: number): void {
    const x = this.hit(age), m = this.mouth; this.held = 0; this.heldUsed = false;
    if (this.dark && m) {
      const before = this.dark.err, had = this.dark.idx !== null, r = this.dark.tap(x - m.start); if (r === 'ok') { if (had) this.wobble.push(((this.dark.err - before) / this.dark.beatMs) / this.dark.step); if (this.brew) { const e = this.dark.err; void this.brew.tween({ angle: Math.abs(e) > 70 ? clamp(-e / 9, -24, 24) : 0 }, 0.18); } }
    }
    this.knock(x); this.lastTap = x;
  }
  private listen(): void {
    const m = this.mouth; if (!m || !this.dark || this.open || this.ended) return; if (this.oil < 1) { if (!this.told.has('dry')) { this.told.add('dry'); for (const d of this.drops) void d.tween({ alpha: 0.35 }, 0.2).then(() => d.tween({ alpha: 1 }, 0.4)); } return; }
    const k = Math.ceil(this.rails.beat - m.start + 0.12), many = this.job.worn.includes('scope') ? 3 : 1, last = Math.min(k + many - 1, m.n); if (k > m.n || k < 1) return; this.oil--; this.showOil(this.oil); this.ctx.audio.play('drop', { volume: 0.5 }); this.open = [m.start + k, m.start + last]; for (let i = k; i <= last; i++) this.hearing.push(i); if (this.hint?.key === 'hold') this.hint.until = this.time + 0.6; this.bottleGlow?.kill(); this.bottleGlow = null;
  }
  private enter(m: Mouth): void {
    this.dark = new Dark(m.n, 60000 / paceAt(this.way.paces, m.start + 1), m.lamps); this.judged = false; this.ctx.audio.play('in', { volume: 0.55 }); if (this.job.teach && this.at === 0) this.tell(T.keep, 'keep', 4); if (this.job.stretch.noise.includes('rain')) this.loops.rain.volume = 0.85;
  }
  private leave(): void { this.rails.volume = 1; this.ctx.audio.play('out', { volume: 0.4 }); if (this.loops.rain) this.loops.rain.volume = 0.12; }
  private judge(m: Mouth): void {
    const d = this.dark!, v = d.end(), { ctx, lang } = this; this.dark = null; this.judged = true; this.open = null; this.hearing = []; let cost = v.cost; if (cost && !this.gaveHalf && this.job.worn.includes('shoes')) { cost = Math.ceil(cost / 2); this.gaveHalf = true; } v.cost = cost; this.verdicts.push(v); this.sleep = Math.max(0, this.sleep - cost); this.far += m.n; if (v.half && m.lamps === 'may' && !v.fault && Math.abs(v.ms) <= 85) this.halves++;
    const ran = ranFrom(d.trail); if (this.sleep <= 0 || (cost >= 20 && (!this.fallen || cost >= (this.verdicts[this.fallen.tunnel]?.cost ?? 0)))) this.fallen = { tunnel: this.at, ran };
    ctx.platform.event('tunnel', { stretch: this.job.no + 1, tunnel: this.at + 1, beats: m.n, ms: v.ms, fault: v.fault ?? '', oil: this.oil });
    // The two lines: where the song is, and where the hand was.
    for (const a of this.lines) a.kill(); this.lines = []; const top = this.job.shut ? 84 : 48, far = v.fault ? (v.fault === 'over' ? -205 : 205) : clamp(v.ms * 1.05, -205, 205), exact = !v.fault && Math.abs(v.ms) <= 45, bad = cost >= 20, gx = 0;
    const lineAt = (x: number, c: string, w: number): Actor => { const a = ctx.world.spawn({ x, y: Y.window, layer: top, shape: { kind: 'rect', width: w, height: 226, color: c, radius: w / 2 } }), g = ctx.world.spawn({ x, y: Y.window, image: pic(ctx, 'white'), layer: top - 0.5 }); g.angle = 90; a.alpha = g.alpha = 0; void a.tween({ alpha: 1 }, 0.12); void g.tween({ alpha: 0.75 }, 0.12); this.lines.push(a, g); return a; };
    lineAt(gx, PAL.honey, 9); lineAt(exact ? v.ms * 0.35 : far, '#ffffff', 7); const text = say(v.fault ? T[v.fault] : exact ? T.exact : v.ms < 0 ? T.early : T.late, lang, Math.abs(v.ms)) + (v.extra ? '  ' + say(T.extra, lang, v.extra) : ''), p = sk.panel({ x: 0, y: 236, width: 500, height: 72, style: 'hint', layer: top + 2 }), t = write(ctx, cost ? -50 : 0, 237, text, 36, exact ? '#ffe08a' : PAL.cream, top + 4, { room: cost ? 350 : 460 }); this.lines.push(p, t); if (cost) this.lines.push(write(ctx, 188, 237, '−' + cost, 38, '#ff9a78', top + 4, { font: 'title' })); this.linesTo = this.time + (this.job.stretch.light < 8 ? 1.9 : 2.7);
    if (exact) { ctx.audio.play(this.at % 2 ? 'hums' : 'hum', { volume: 0.8 }); this.flare(0, Y.window, 1.4, 1.1, 29); } else if (this.sleep <= 0) { ctx.audio.play('huh'); ctx.audio.play('yawn', { volume: 0.8 }); } else ctx.audio.play(bad ? 'huh' : 'stir', { volume: bad ? 0.8 : 0.7 });
    if (cost) { void this.who.tween({ angle: v.ms < 0 ? 5 : -5 }, 0.25).then(() => { if (this.who.alive) void this.who.tween({ angle: 0 }, 0.7); }); } if (this.job.no < 0) { if (exact && this.oil < MOST_OIL) { this.oil++; this.showOil(-1); this.flare(262, -230, 0.8, 1); } this.way.mouths.push({ n: lastTunnel(this.at + 1), start: m.start + m.n + 8 }); }
    if (this.sleep <= 0) { this.ended = 'woke'; this.rails.stop(0.9); this.stopNoise(); } this.face(); this.at++;
  }
  private stopNoise(): void { for (const l of Object.values(this.loops)) l.stop(0.8); this.loops = {}; this.rolls.stop(1.2); }

  /** `live`: false while a sheet lies over the game. */
  update(dt: number, live: boolean): void {
    if (this.frozen) return; const { rails } = this, { input } = this.ctx; this.time += dt; if (!this.ended) rails.update(!!this.dark && !this.open); const b = rails.beat;
    // Under wireless headphones the first bars are too short for anybody who has not begun yet: the first tunnel waits.
    if (this.job.teach && this.at === 0 && !this.dark && this.mouth && b > this.mouth.start - 2.5 && this.warm < 5 && this.mouth.start < 44) { for (const m of this.way.mouths) m.start += 4; this.way.end += 4; }
    const press = live && !this.ended && b > -0.6 && (input.pressed('a') || input.pressed('ok') || (input.pointer.pressed && input.pointer.y < 540)); if (press) this.tap(input.pressed('a') ? input.age('a') : input.pressed('ok') ? input.age('ok') : input.age());
    if (this.held >= 0) { if (input.down('a') || input.down('ok') || input.pointer.down) { this.held += dt; if (this.held > 0.35 && !this.heldUsed && live) { this.heldUsed = true; this.listen(); } } else this.held = -1; }
    const m = this.mouth, ah = rails.ahead;
    if (!this.ended && m) {
      if (!this.dark && this.judged && b >= m.start + 0.5) this.enter(m); const back = m.start + m.n + 1;
      if (this.dark) { const inside = b + ah, op = this.open, loud = inside >= back - 0.1 || (op !== null && inside >= op[0] - 0.14 && inside < op[1] + 0.62); rails.volume = loud ? 1 : 0; if (loud && op && b < back - 0.5) { this.night = Math.max(0.0, this.night); } while (this.hearing.length && b >= m.start + this.hearing[0]) { const k = this.hearing.shift()!; this.dark.hear(k); this.flare(262, -290, 0.7, 0.7); this.lastTap = m.start + k; } if (op && b > op[1] + 0.7) this.open = null; if (b >= back - 0.08 && !this.lost) { this.lost = true; this.leave(); } if (b >= back + 0.3 * (rails.speed / 60)) { this.lost = false; this.judge(m); } }
    }
    if (!this.ended && this.job.no >= 0 && b >= this.way.end) { this.ended = 'there'; rails.stop(1.2); this.stopNoise(); this.ctx.audio.play('arrive', { volume: 0.8 }); }
    if (!this.ended && this.job.stretch.hush && this.at === 3) rails.volume = b > this.way.end - 6 ? 0 : 1;
    while (this.echoes.length && b + ah >= this.echoes[0]) { this.echoes.shift(); if (!this.ended) this.ctx.audio.play('echo', { volume: 0.4 }); }
    this.look(dt, b); this.speak(b);
  }
  private look(dt: number, b: number): void {
    const m = this.mouth, inTunnel = !!this.dark, mm = inTunnel ? m! : null, prev = this.way.mouths[this.at - 1], after = prev ? prev.start + prev.n + 1 : -99, spd = this.ended ? 0 : 1; let night = 0; if (m && b > m.start) night = ease(b - m.start); if (mm) night = b > mm.start + mm.n + 1 ? 1 - ease(b - mm.start - mm.n - 1) : night; else if (b < after + 1.05 && prev) night = Math.max(m && b > m.start ? night : 0, 1 - ease(b - after)); if (this.ended === 'woke') night = Math.min(0.72, this.night + dt * 0.6); if (this.ended === 'there') night = 0; this.night = night;
    // The dark, its hole round the plate, and what is outside. In here nothing moves with the beat.
    const third = mm && this.at === 2 ? clamp((b - mm.start) / mm.n - 0.4, 0, 0.6) / 0.6 : 0, bare = this.job.stretch.dark && this.at === 2 && inTunnel; this.hole += ((bare ? 0.79 : 1 - third * 0.2) - this.hole) * Math.min(1, dt * 1.5); this.veil.alpha = night; this.veil.scaleX = this.veil.scaleY = Math.max(0.79, this.hole); this.lampA.alpha += ((bare ? 0 : 1) - this.lampA.alpha) * Math.min(1, dt * 3); this.lampA.scaleX = this.lampA.scaleY = 0.95 - third * 0.14;
    this.early += ((this.ended ? 0 : 1) - this.early) * Math.min(1, dt * 1.4); this.slide = (this.slide + dt * 44 * this.early) % 900; this.lands.forEach((a, i) => { a.x = i * 900 - this.slide - 200; }); this.shiftX = night > 0.02 ? (this.shiftX + dt * 300 * this.early) % 900 : this.shiftX; const come = night > 0.02 ? 0 : 1; this.rocks.forEach((a, i) => { a.visible = !come; a.alpha = clamp(night * 1.6); a.x = i * 900 - this.shiftX - 200; });
    const phase = b - Math.floor(b), soft = inTunnel || this.ended ? 0 : 1, bar = BAR[this.job.stretch.line], heavy = ((Math.floor(b) % bar) + bar) % bar === 0; this.glowA.alpha += (0.16 + soft * (heavy ? 0.36 : 0.22) * Math.exp(-phase * 3.2) - this.glowA.alpha) * Math.min(1, dt * 14);
    const show = soft && b > -1 && !(m && b > m.start + 0.02); this.beatA.alpha = show ? 0.15 + phase * 0.75 : Math.max(0, this.beatA.alpha - dt * 5); this.beatA.scaleX = this.beatA.scaleY = 1.75 - phase * 0.8;
    if (this.finger) { const down = show ? Math.exp(-Math.min(phase, 1 - phase) * 9) : 0; this.finger.x = 74 - down * 20; this.finger.y = Y.plate - 74 + down * 22; this.finger.scaleX = this.finger.scaleY = 1.05 - down * 0.12; this.finger.alpha = this.job.teach && b < (this.way.mouths[0].start + 0.3) && this.at === 0 ? 1 : 0; } else if (this.job.teach) this.finger = this.put(74, Y.plate - 74, 'finger', 48);
    const away = 100 - this.sleep; this.cover.x += (112 + away * 2.4 - this.cover.x) * Math.min(1, dt * 3); this.cover.y += (104 - away * 0.34 - this.cover.y) * Math.min(1, dt * 3); const w = this.barW * (this.sleep / 100); this.bar.scaleX += (w / this.barW - this.bar.scaleX) * Math.min(1, dt * 4); this.bar.visible = this.bar.scaleX > 0.02; this.bar.x = 14 - this.barW / 2 + (this.barW * this.bar.scaleX) / 2; const breath = Math.sin(this.time * 1.13); this.cover.scaleY = 1 + breath * 0.012; this.body.scaleY = 1 + breath * 0.01;
    this.strip.train.x = this.strip.x + this.strip.w * clamp(this.job.no < 0 ? (m ? clamp((b - (m.start - 8)) / (m.n + 8)) : 0) : b / this.way.end);
    if (this.hand) { const t = mm ? b - mm.start : 0; this.hand.angle = mm && t > 0.5 && t < 4.5 ? Math.cos(Math.PI * t) * 42 : 0; } if (this.tail) { const t = mm ? b - mm.start : 0, q = t % 8, on = mm && t > 7 && t < mm.n + 0.5 && (q > 7.5 || q < 0.5); this.tail.angle = on ? Math.sin((((q + 0.5) % 8) / 1) * Math.PI) * -46 : 0; }
    for (const [n, l] of Object.entries(this.loops)) if (n !== 'rain') { const v = ({ wheels: 0.5, mill: 0.42, clocks: 0.4, wind: 0.5 } as Record<string, number>)[n] * (inTunnel ? 1 : 0.4); if (Math.abs(l.volume - v) > 0.01) l.volume = v; } else if (this.dark && m && b > m.start + 4.3 && l.volume > 0.3) l.volume = 0.22; else if (!this.dark && l.volume === 0) l.volume = 0.12;
    if (!this.ended && this.job.stretch.noise.includes('frogs') && (this.frogAt -= dt) < 0) { const r = this.ctx.random; this.frogAt = 0.25 + r.next() * 1.5; this.ctx.audio.play('frog' + Math.floor(r.next() * 3), { volume: (inTunnel ? 0.5 : 0.22) * (0.5 + r.next() * 0.5) }); } const rv = this.ended ? 0 : 0.1 + night * 0.24; if (!this.ended && Math.abs(this.rolls.volume - rv) > 0.02) this.rolls.volume = rv;
    if (this.lines.length && this.time > this.linesTo) { const l = this.lines; this.lines = []; for (const a of l) void a.tween({ alpha: 0 }, 0.35).then(() => { if (a.alive) a.kill(); }); } if (this.hint && this.time > this.hint.until) this.hush();
  }
  private speak(b: number): void {
    const m = this.mouth; if (this.ended) { this.hush(); return; }
    if (this.job.teach) { if (this.at === 0 && !this.dark && b < (m?.start ?? 0)) this.tell(T.tapNow, 'tap', 1); if (this.at === 2 && this.dark && m && b > m.start + 2.2 && this.oil === this.job.oil && !this.told.has('hold')) { this.tell(T.hold, 'hold', 8, 'dropon'); this.bottleGlow = this.put(262, -270, 'halo', 44.5, 0.8); } if (this.bottleGlow) this.bottleGlow.alpha = 0.55 + 0.35 * Math.sin(this.time * 2.3); }
    if (!m || this.dark) return; const pace = this.way.paces.filter((p) => p.beat > m.start - 5 && p.beat < m.start && p.beat > 0), feint = pace.length > 1; if (m.lamps && b > m.start - 7 && !(pace.length && b > pace[0].beat - 0.3)) this.tell(m.lamps === 'must' ? T.every2 : T.may2, 'lamps' + this.at, 1.5, 'lamps'); if (pace.length && b > pace[0].beat - 0.3) this.tell(feint ? T.feint : T.pace, 'pace' + this.at, 1.5, 'mouth'); else if (this.job.no < 0 && b > m.start - 6) this.tell(T.tunnelNo, 'no' + this.at, 1.5, 'mouth', `${this.at + 1} · ${m.n}`);
  }
  get stars(): number { return this.ended === 'there' ? starsOf(this.sleep) : 0; }
  /** How uneven the hand was, in parts of a beat. */
  get uneven(): number { const w = this.wobble; return w.length < 5 ? 0 : Math.sqrt(w.reduce((a, v) => a + v * v, 0) / w.length); }
  /** Everything stands still and is silent; only the picture stays. */
  halt(): void { this.frozen = true; this.rails.stop(0.15); this.stopNoise(); }
  dispose(): void { this.rails.stop(0.1); this.stopNoise(); this.hush(); this.page.kill(); for (const a of [...this.all, ...this.lines]) if (a.alive) a.kill(); }
}
export type { Noise };
