// One night: lost people with their songs, the echo with its lines, stones to shout with, a lamp to try it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LOOKS, PAL, TONE, pic } from './art';
import { NIGHTS, Search, far, none, overnight, shout, sing, starsFor, type Lines, type Night, type Sung, type Way } from './rules';
import { Voices } from './sounds';
import { has, load, store, type Kept } from './state';
import { LEAVE, TAIL, about, kept, sizeAt, stage, type Move } from './stories';
import { Page, sk, write } from './ui';
import { things } from './visits';
import { GUESTS, SOUND, T, TOOLS, langOf, say, type Lang, type Line } from './words';

/** The echo sits on the rock. `grown` is how large it is by now; its feet stay where they are. */
let grown = 1;
const EY = 6, ES = 0.95, FOOT = EY - 240, CY = EY - 66 * ES, high = (y: number): number => FOOT + (y - FOOT) * grown;
const ANG = [90, -30, 210, 30, 150, -90];
/** Where the six sounds sit in the echo's belly. */
export const node = (i: number): [number, number] => [Math.cos((ANG[i] * Math.PI) / 180) * 138 * grown, high(CY - 8 + Math.sin((ANG[i] * Math.PI) / 180) * 106)];

/** Small moves and how long they last. */
const MOVES: Record<Move | 'shake' | 'lean', number> = { nod: 1, hop: 0.9, wag: 1.6, bow: 1.3, twirl: 0.9, dance: 2, tap: 1.3, hum: 2.4, shake: 1, lean: 1.2 };
/** The echo with its lines; also used by the songbook and the title. It grows with the nights that are behind it. */
export class Echo {
  body: Actor; private nodes: Actor[] = []; private wires = new Map<number, { rod: Actor; tip: Actor; num: Actor; v: number }>(); private spark: Actor; private age = 0; mood = 0; private hold = 0; private glow: Actor; w: Lines = none(); hidden: 'no' | 'all' | 'three' = 'no';
  private size: number; private home: number; private extra: { a: Actor; x: number; y: number; tail: boolean; sway: number }[] = []; private act: keyof typeof MOVES | null = null; private actAge = 0; private blink = 2.5; private shut = false;
  /** `without`: something it wears already, but is only just being given. */
  constructor(private ctx: Ctx, private sounds: number, private layer = 0, without = '') {
    const { at } = load(ctx), st = stage(at); grown = sizeAt(at); this.size = ES * grown; this.home = high(EY); this.body = ctx.world.spawn({ x: 0, y: this.home, image: pic(ctx, 'echo.0'), layer }); this.body.scaleX = this.body.scaleY = this.size;
    const grow = (name: string, x: number, y: number, k: number, over: boolean, sway: number): void => { const a = ctx.world.spawn({ x: x * this.size, y: this.home + y * this.size, image: pic(ctx, name), layer: layer + (over ? 0.5 : -0.5) }); a.scaleX = a.scaleY = this.size * k; this.extra.push({ a, x, y, tail: name === 'tail', sway }); };
    if (st > 1) grow('tuft', 0, 178, 0.62 + 0.13 * (st - 2), false, 5); if (at >= TAIL) grow('tail', 176, -148, 0.8 + 0.07 * (st - 2), false, 0); if (kept(at).includes('flower') && without !== 'flower') grow('keep.flower', 84, 178, 0.8, true, 0);
    for (let i = 0; i < sounds; i++) { const [x, y] = node(i), a = ctx.world.spawn({ x, y, image: pic(ctx, 'tone.' + i), layer: layer + 3 }); a.scaleX = a.scaleY = 0.42 * grown; this.nodes.push(a); }
    this.glow = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'dash'), layer: layer + 4 }); this.glow.visible = false; this.spark = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'spark'), layer: layer + 5 }); this.spark.visible = false;
  }
  /** Shows a set of lines; `strong` are drawn over the rest, all others fade. */
  show(w: Lines, strong: number[] = [], tired: Lines | null = null): void {
    this.w = w; const { ctx } = this, order = [...w].map((v, i) => [v, i]).filter((x) => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 3).map((x) => x[1]), busy = w.filter((v) => v > 0).length > 12;
    for (let i = 0; i < 36; i++) {
      const v = w[i], a = Math.floor(i / 6), b = i % 6; let q = this.wires.get(i); const seen = v > 0 && (this.hidden === 'no' || (this.hidden === 'three' && order.includes(i)));
      if (!seen) { if (q) { q.rod.kill(); q.tip.kill(); q.num.kill(); this.wires.delete(i); } continue; }
      const [ax, ay] = node(a), [bx, by] = node(b);
      if (!q) {
        if (a === b) { const m = high(CY), d = Math.hypot(ax, ay - m), ux = ax / d, uy = (ay - m) / d; const rod = ctx.world.spawn({ x: ax + ux * 33, y: ay + uy * 30, image: pic(ctx, 'ring'), layer: this.layer + 2 }); rod.angle = Math.atan2(uy, ux) * 57.3 - 90; const tip = ctx.world.spawn({ x: rod.x, y: rod.y, layer: this.layer, shape: { kind: 'circle', radius: 24, color: TONE[a] } }); tip.alpha = 0.35; q = { rod, tip, num: write(ctx, rod.x + ux * 9, rod.y + uy * 9, '', 25, '#ffffff', this.layer + 6, { outline: { color: '#1a1240', width: 6 } }), v: -1 }; }
        else {
          const dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy), nx = -dy / l, ny = dx / l, o = 10, x0 = ax + nx * o, y0 = ay + ny * o, len = l - 54 * grown;
          const rod = ctx.world.spawn({ x: x0 + dx / 2, y: y0 + dy / 2, layer: this.layer + 1, shape: { kind: 'rect', width: len, height: 10, color: TONE[a], radius: 5 } }), tip = ctx.world.spawn({ x: x0 + dx * (1 - (36 * grown) / l), y: y0 + dy * (1 - (36 * grown) / l), image: pic(ctx, 'arrow'), layer: this.layer + 2 }); rod.angle = tip.angle = Math.atan2(dy, dx) * 57.3;
          q = { rod, tip, num: write(ctx, x0 + dx * 0.36, y0 + dy * 0.36, '', 25, '#ffffff', this.layer + 6, { outline: { color: '#1a1240', width: 6 } }), v: -1 };
        }
        this.wires.set(i, q);
      }
      if (q.v !== v) { if (a === b) q.rod.scaleX = q.rod.scaleY = 0.62 + v * 0.035; else { q.rod.scaleY = (2.5 + v * 1.7) / 10; q.tip.scaleX = q.tip.scaleY = 0.62 + v * 0.06; } q.num.setText(String(v)); q.v = v; }
      const f = strong.length ? (strong.includes(i) ? 1 : 0.14) : tired && tired[i] > v ? 0.4 : busy && v < 2 ? 0.4 : 0.95; q.rod.alpha = f; q.num.alpha = f; if (a !== b) q.tip.alpha = f; else q.tip.alpha = f * 0.3;
    }
  }
  face(mood: number, seconds = 0): void { if (mood !== this.mood) { this.mood = mood; this.body.setImage(pic(this.ctx, 'echo.' + mood)); } this.hold = seconds; }
  /** The light at a sound, hopping there from the one before. */
  light(to: number, from = -1): void { const [x, y] = node(to), s = this.spark; if (from < 0) { s.x = x; s.y = y; } s.visible = true; if (from >= 0) void s.tween({ x, y }, 0.2, 'in-out'); const n = this.nodes[to]; if (!n) return; const k = 0.42 * grown, z = this.size; n.scaleX = n.scaleY = k; void n.tween({ scaleX: k * 1.38, scaleY: k * 1.38 }, 0.1, 'out').then(() => { if (n.alive) void n.tween({ scaleX: k, scaleY: k }, 0.2); }); void this.body.tween({ scaleX: z * 1.02, scaleY: z * 0.98 }, 0.08).then(() => { if (this.body.alive) void this.body.tween({ scaleX: z, scaleY: z }, 0.14); }); }
  dark(): void { this.spark.visible = false; }
  ring(i: number): void { this.glow.visible = i >= 0; if (i >= 0) { const [x, y] = node(i); this.glow.x = x; this.glow.y = y; } }
  /** Puts the lines and the sounds away, so that it can move. */
  rest(): void { this.show(none()); this.dark(); this.ring(-1); for (const n of this.nodes) n.visible = false; }
  move(what: keyof typeof MOVES): void { this.act = what; this.actAge = 0; }
  /** The tip of its left (-1) or right (1) ear. */
  ear(side: number): [number, number] { return [84 * side * this.size, this.home + 178 * this.size]; }
  /** Breathing, blinking, the small moves, and what grows on it follows. */
  private stir(dt: number): void {
    const { act, body, size } = this; let up = 0, turn = 0, sx = 1, sy = 1, wag = Math.sin(this.age * 1.7) * 7;
    if (act) {
      const t = (this.actAge += dt), u = t / MOVES[act], q = Math.sin(Math.PI * Math.min(1, u)), beats = Math.abs(Math.sin(u * Math.PI * 2));
      if (act === 'nod') up = -13 * beats;
      else if (act === 'hop') { up = 34 * beats; sy = 0.95 + 0.07 * beats; sx = 1.04 - 0.05 * beats; }
      else if (act === 'bow') { up = -26 * q; sy = 1 - 0.12 * q; sx = 1 + 0.04 * q; }
      else if (act === 'twirl') { up = 18 * q; sx = Math.cos(u * Math.PI * 2); if (Math.abs(sx) < 0.06) sx = 0.06; }
      else if (act === 'dance') { turn = 7 * Math.sin(t * 9.4) * Math.min(1, q * 2); up = 15 * Math.abs(Math.sin(t * 9.4)); }
      else if (act === 'tap') up = 12 * Math.max(0, Math.sin(u * Math.PI * 6)); else if (act === 'hum') turn = 4 * Math.sin(t * 2.6) * Math.min(1, q * 2); else if (act === 'shake') turn = 5 * Math.sin(t * 14) * q; else if (act === 'lean') turn = -9 * q;
      if (act === 'wag' || act === 'dance') wag = 24 * Math.sin(t * 16) * Math.min(1, q * 2); if (u >= 1) { this.act = null; up = turn = 0; sx = sy = 1; } body.scaleX = size * sx; body.scaleY = size * sy;
    }
    body.y = this.home + Math.sin(this.age * 1.5) * 1.6 + up; body.angle = turn; const r = (turn * Math.PI) / 180, cos = Math.cos(r), sin = Math.sin(r);
    for (const { a, x, y, tail, sway } of this.extra) { const ex = x * body.scaleX, ey = y * body.scaleY; a.x = ex * cos - ey * sin; a.y = body.y + ex * sin + ey * cos; a.angle = turn + (tail ? wag : Math.sin(this.age * 2.1) * sway); }
    if (this.mood) { this.blink = 1.5; this.shut = false; return; } this.blink -= dt; if (this.blink > 0) return; this.shut = !this.shut; this.blink = this.shut ? 0.13 : 2 + this.ctx.random.next() * 4; body.setImage(pic(this.ctx, this.shut ? 'echo.5' : 'echo.0'));
  }
  update(dt: number): void { this.age += dt; this.stir(dt); if (this.glow.visible) this.glow.angle += dt * 30; if (this.hold > 0) { this.hold -= dt; if (this.hold <= 0) this.face(0); } }
  /** The line nearest to a place on the screen. */
  near(x: number, y: number): number { let best = -1, d = 46; for (const [i, q] of this.wires) { const e = Math.min(Math.hypot(x - q.num.x, y - q.num.y), Math.hypot(x - q.rod.x, y - q.rod.y) + 8); if (e < d) { d = e; best = i; } } return best; }
  list(): number[] { return [...this.wires.keys()]; }
}

interface Mark { w: Lines; used: number; last: number[]; slept: boolean; keep: number; pebble: boolean; twice: boolean; far: number; /** Tools and ways of shouting used so far. */ ways: string[] }
interface Play { songs: number[]; k: number; step: number; t: number; s: Sung; w: Lines; final: boolean; wait: number }

export class NightPlay {
  readonly night: Night; private lang: Lang; private k: Kept; private echo: Echo; private start: Lines; private m: Mark; private past: Mark[] = []; private line: number[] = []; private slots: Actor[] = []; private way: Way = 'shout'; private play: Play | null = null;
  private stones: Actor[] = []; private cards: { x: number; y: number; w: number; notes: Actor[]; tick: Actor; name: Actor | null; who: Actor; bg: Actor; far: Actor | null }[] = []; private lamp: Actor; private page!: Page; private hint: { kill(): void }[] = []; private voices: Voices; private search: Search | null; private want: number; par = 0; private count: Actor; private goal: Actor;
  private fails = 0; private wind = false; private picking: 'pebble' | 'clap' | 'far' | null = null; private pickAt = 0; private pickPage: Page | null = null; private stick = true; private at = 0; private row = 0; private mark: Actor | null = null; private hand: Actor | null = null; private age = 0; private over = false; private ghost = false; private glowing: Actor; private asked = 0; private undone = 0; private turned: [number, number] | null = null;
  constructor(private ctx: Ctx, readonly no: number, own: number[][] | null, private done: (stars: number, habit: Lines) => void) {
    const k = (this.k = load(ctx)); this.lang = langOf(ctx); this.voices = new Voices(ctx);
    this.night = own ? { songs: own, lung: 7, sounds: 6, par: 1 } : NIGHTS[no]; const n = this.night; this.start = own ? [...(k.habit[30] ?? none())] : [...(k.habit[no] ?? none())];
    this.m = { w: this.start, used: 0, last: [], slept: false, keep: -1, pebble: false, twice: false, far: -1, ways: [] };
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'valley'), layer: -60 }); this.glowing = ctx.world.spawn({ x: 0, y: 320, image: pic(ctx, 'halo'), layer: -9 }); this.glowing.scaleX = this.glowing.scaleY = 5; this.glowing.alpha = 0;
    this.lamp = ctx.world.spawn({ x: 0, y: 320, image: pic(ctx, 'lamp0'), layer: -8 }); this.lamp.scaleX = this.lamp.scaleY = 0.95;
    n.songs.forEach((s, i) => this.guest(s, i, own));
    if (n.fog) { const f = ctx.world.spawn({ x: 0, y: 40, image: pic(ctx, 'fog'), layer: 8 }); f.alpha = 0.5; f.scaleX = 1.15; let side = 34; const drift = (): void => { if (!f.alive) return; side = -side; void f.tween({ x: side }, 9, 'in-out').then(drift); }; drift(); }
    things(ctx, k.at); this.echo = new Echo(ctx, n.sounds); this.echo.hidden = n.fog ? (has(k, 'night') ? 'three' : 'all') : 'no'; this.echo.show(this.m.w);
    write(ctx, -330, 600, own ? say(T.own, this.lang) : say(T.night, this.lang, no + 1), 38, PAL.cream, 20, { font: 'title', align: 'left' });
    this.count = write(ctx, 74, 612, say(T.used, this.lang, 0), 26, PAL.cream, 20); this.goal = write(ctx, 74, 580, say(T.think, this.lang), 24, '#aab8ea', 20, { room: 240 });
    this.want = n.par; this.search = new Search(this.start, n.songs, this.want, n.lung, n.sounds, () => ctx.random.next());
    // Stones, the line to shout, the mouth of the mountain.
    sk.panel({ x: -104, y: -286, width: 484, height: 76, style: 'well', layer: 9 });
    const g = Math.min(118, 690 / n.sounds); for (let i = 0; i < n.sounds; i++) { const x = (i - (n.sounds - 1) / 2) * g, a = ctx.world.spawn({ x, y: -398, image: pic(ctx, 'tone.' + i), layer: 12 }); a.scaleX = a.scaleY = Math.min(1, (g + 22) / 150); this.stones.push(a); write(ctx, x, -458, say(SOUND[i], this.lang), 26, PAL.cream, 13, { outline: { color: '#10153a', width: 5 } }); }
    this.tools(); this.redraw(); this.greet(own);
  }

  // ───────── What stands around ─────────
  private guest(song: number[], i: number, own: number[][] | null): void {
    const { ctx, lang } = this, two = this.night.songs.length > 1, x = two ? (i ? 186 : -186) : -200, G = own ? null : GUESTS[this.no].who[i], id = own ? 'own' + i : `${this.no}.${i}`; LOOKS[id] = G ? G[1] : i ? ['#ff9fb0', '#5fd0c0', 'cone small'] : ['#5fb0c0', '#ffd24a', 'round'];
    const who = ctx.world.spawn({ x: x * 1.2, y: 300, image: pic(ctx, 'p.' + id), layer: -10 }); who.scaleX = (i ? -1 : 1) * 0.74; who.scaleY = 0.74; const tx = who.x; who.x = tx + (i ? 90 : -90); who.alpha = 0; void who.tween({ x: tx, alpha: 1 }, 0.7, 'out');
    const step = Math.min(50, 316 / song.length), w = Math.max(150, song.length * step + 24), cx = two ? x * 0.95 : 0, bg = sk.panel({ x: cx, y: 506, width: w, height: 64, style: 'dark', layer: 14 });
    const notes = song.map((t, j) => { const a = ctx.world.spawn({ x: cx + (j - (song.length - 1) / 2) * step, y: 506, image: pic(ctx, 'tone.' + t), layer: 15 }); a.scaleX = a.scaleY = (step - 4) / 120; return a; });
    const name = G && write(ctx, two ? cx : tx + 118, two ? 214 : 350, say(G[0], lang), 24, PAL.cream, 13, { outline: { color: '#1a2152', width: 5 }, room: 200 });
    const tick = write(ctx, cx + w / 2 - 4, 534, '✓', 34, '#7dffae', 17, { outline: { color: '#10352a', width: 6 } }); tick.visible = false; this.cards.push({ x: cx, y: 506, w, notes, tick, name, who, bg, far: null });
  }
  private tools(): void {
    const { ctx, lang, k } = this; this.page?.kill(); const p = (this.page = new Page(ctx, 30).awake()), own = TOOLS.filter((t) => has(k, t[0]) && !['draft', 'tea', 'night', 'tag'].includes(t[0]) && !(t[0] === 'far' && this.night.songs.length < 2)).map((t) => t[0]);
    p.button(-248, -520, 196, 72, say(T.undo, lang), () => this.back(), this.past.length ? 'side' : 'dull', 28); if (this.m.used > 0) p.button(-52, -520, 172, 72, say(T.sleep, lang), () => this.sleep(), this.m.slept ? 'dull' : 'side', 28);
    p.button(196, -520, 296, 84, say(T.light, lang), () => this.light(), 'main', 34);
    if (this.fails >= 4 && !own.length) p.button(0, -604, 420, 58, say(T.ask, lang), () => this.askWind(), 'side', 25);
    const all = this.fails >= 4 && own.length ? [...own, 'wind'] : own;
    all.forEach((t, i) => { const on = (t === 'whisper' && this.way === 'whisper') || (t === 'mirror' && this.way === 'both') || (t === 'twice' && this.ghost), gone = (t === 'pebble' && this.m.pebble) || (t === 'twice' && this.m.twice) || (t === 'far' && this.m.far >= 0), x = (i - (all.length - 1) / 2) * 100; p.button(x, -604, 88, 64, '', () => this.tool(t), on ? 'on' : gone ? 'dull' : 'side'); const a = p.image(x, -603, pic(ctx, t === 'wind' ? 'ear' : t), 0.8, 5); if (gone) a.alpha = 0.4; });
  }
  private tool(t: string): void {
    const { lang } = this; if (this.play || this.over) return;
    const say2 = (id: string): void => this.tell(say(T.toolNew, lang, say(TOOLS.find((q) => q[0] === id)![2], lang), say(TOOLS.find((q) => q[0] === id)![3], lang)).replace(/^.*?[：:]\s*/, lang === 'en' ? '' : ''));
    if (t === 'whisper') { this.way = this.way === 'whisper' ? 'shout' : 'whisper'; if (this.way === 'whisper') say2(t); } else if (t === 'mirror') { this.way = this.way === 'both' ? 'shout' : 'both'; if (this.way === 'both') say2(t); }
    else if (t === 'twice') { if (!this.m.twice) { this.ghost = !this.ghost; if (this.ghost) say2(t); } } else if (t === 'wind') { this.askWind(); return; }
    else if (t === 'far') { if (this.m.far < 0) this.pick('far'); } else if (t === 'pebble') { if (!this.m.pebble) this.pick('pebble'); } else if (t === 'clap') this.pick('clap');
    this.tools(); this.redraw();
  }
  private tell(text: string, seconds = 0, tones: number[] = []): void {
    for (const a of this.hint) a.kill(); const { ctx } = this; let t = write(ctx, 0, 0, text, 28, PAL.ink, 41); if (t.width > 620) { const w = t.width; t.kill(); t = w < 720 ? write(ctx, 0, 0, text, 24, PAL.ink, 41) : write(ctx, 0, 0, text, 27, PAL.ink, 41, { wrap: 610 });  } const extra = tones.length ? 56 : 0, h = t.height + 26 + extra, y = 466 - h / 2; const top = this.over ? 430 : y; t.y = top + extra / 2;
    const bg = sk.panel({ x: 0, y: top, width: Math.max(t.width + 50, tones.length * 54 + 50), height: h, style: 'talk', layer: 40 }), list: { kill(): void }[] = [bg, t]; tones.forEach((q, i) => { const a = ctx.world.spawn({ x: (i - (tones.length - 1) / 2) * 52, y: top - h / 2 + 36, image: pic(ctx, 'tone.' + q), layer: 42 }); a.scaleX = a.scaleY = 0.38; list.push(a); }); this.hint = list;
    if (seconds) ctx.time.after(seconds, () => { if (this.hint === list) { for (const a of list) a.kill(); this.hint = []; } });
  }
  private greet(own: number[][] | null): void {
    const { lang, no } = this, n = this.night; if (own) { this.tell(say(T.tTwo, lang), 4); return; }
    const old = no ? NIGHTS[no - 1] : null, tip: Line | null = no === 0 ? T.tTap : no === 1 ? T.tLine : no === 2 ? T.tTired : no === 4 ? T.tFade : no === 5 ? T.tKept : no === 7 ? T.tHear : null;
    const talk = GUESTS[no].line; if (no > 0) this.tell(say(talk, lang), 4.2); const next = !old ? '' : n.sounds > old.sounds ? say(T.tNew, lang, say(SOUND[n.sounds - 1], lang)) : n.lung > old.lung ? say(T.tLung, lang, n.lung) : '';
    const two = no === 6 ? say(T.tTwo, lang) : n.fog && no === 24 ? say(T.tFog, lang) : tip ? say(tip, lang) : ''; const text = [next, two].filter(Boolean).join(lang === 'en' ? '. ' : lang === 'ja' ? '。' : '。');
    if (no === 0) { this.tell(say(T.tTap, lang)); this.hand = this.ctx.world.spawn({ x: 0, y: -440, image: pic(this.ctx, 'hand'), layer: 50 }); } else if (text) this.ctx.time.after(4.4, () => { if (!this.play && !this.over) this.tell(text, 7); });
  }

  // ───────── Lines ─────────
  /** What the lines would be after the shout that lies ready. */
  private after(): Lines { let w = shout(this.m.w, this.line, this.way, this.m.keep); if (this.ghost) w = shout(w, this.line, this.way, this.m.keep); return w; }
  private redraw(): void {
    const { ctx } = this; for (const a of this.slots) a.kill(); this.slots = []; const L = this.night.lung, step = Math.min(66, 460 / L);
    for (let i = 0; i < L; i++) { const x = -104 + (i - (L - 1) / 2) * step, t = this.line[i]; if (t === undefined) { const d = ctx.world.spawn({ x, y: -286, layer: 10, shape: { kind: 'circle', radius: 9, color: '#4a5594' } }); this.slots.push(d); } else { const a = ctx.world.spawn({ x, y: -286, image: pic(ctx, 'tone.' + t), layer: 10 }); a.scaleX = a.scaleY = (step - 2) / 128; this.slots.push(a); } }
    const ready = this.line.length > 1, b = ctx.world.spawn({ x: 246, y: -284, image: pic(ctx, 'mouth'), layer: 10 }); b.scaleX = b.scaleY = ready ? 0.96 : 0.84; b.alpha = ready ? 1 : 0.5; this.slots.push(b, write(ctx, 246, -334, say(T.shout, this.lang), 27, PAL.cream, 13, { outline: { color: '#10153a', width: 6 } }));
    const w = this.m.w; if (ready && has(this.k, 'draft')) { const q = this.after(); this.echo.show(q, [], w); } else this.echo.show(w);
    this.count.setText(say(T.used, this.lang, this.m.used)); for (const [i, c] of this.cards.entries()) { c.tick.visible = false; if (this.m.far === i && !c.far) { c.far = ctx.world.spawn({ x: c.x - c.w / 2 + 2, y: 536, image: pic(ctx, 'far'), layer: 17 }); c.far.scaleX = c.far.scaleY = 0.7; } else if (this.m.far !== i && c.far) { c.far.kill(); c.far = null; } }
  }
  add(i: number): void { if (this.play || this.over || this.line.length >= this.night.lung) { if (!this.play && !this.over) this.ctx.audio.play('dull', { volume: 0.5 }); return; } this.line.push(i); this.voices.shout(i); this.bump(i); this.redraw(); if (this.no === 0 && this.line.length === 3 && this.hand) this.tell(say(T.tShout, this.lang)); }
  private bump(i: number): void { const a = this.stones[i], s = Math.min(1, (Math.min(118, 690 / this.night.sounds) + 22) / 150); a.scaleX = a.scaleY = s; void a.tween({ scaleX: s * 0.88, scaleY: s * 0.88 }, 0.07).then(() => { if (a.alive) void a.tween({ scaleX: s, scaleY: s }, 0.16, 'back'); }); }
  private save(): void { this.past.push({ ...this.m, w: [...this.m.w] }); }
  private shoutNow(): void {
    if (this.play || this.over) return; if (this.line.length < 2) { this.ctx.audio.play('dull', { volume: 0.5 }); return; }
    this.save(); const { ctx } = this, w = this.after(), s = this.line; this.m = { ...this.m, w, used: this.m.used + 1, last: s, twice: this.m.twice || this.ghost, ways: [...this.m.ways, this.way, ...(this.ghost ? ['twice'] : [])] }; this.ghost = false; this.way = 'shout'; this.line = [];
    // The shout runs from the stones into the echo.
    s.forEach((t, i) => ctx.time.after(i * 0.13, () => { this.voices.shout(t, this.way === 'whisper' ? 0.35 : 0.8); const [x, y] = node(t), a = ctx.world.spawn({ x: 246, y: -270, image: pic(ctx, 'tone.' + t), layer: 30 }); a.scaleX = a.scaleY = 0.4; void a.tween({ x, y }, 0.26, 'in').then(() => { a.kill(); this.echo.light(t); }); }));
    this.echo.face(1, 1.2); this.asked = 0; this.redraw(); this.echo.show(this.past[this.past.length - 1].w); ctx.time.after(s.length * 0.13 + 0.3, () => { if (!this.play) { this.echo.dark(); this.redraw(); } }); this.tools();
    if (this.no === 0 && this.hand) this.tell(say(T.tLight, this.lang)); else if (this.no === 1 || this.no === 2) this.tell(say(this.no === 1 ? T.tFade : T.tTired, this.lang), 5);
  }
  private back(): void { if (this.play || this.over) return; const q = this.past.pop(); this.line = []; if (!q) { this.ctx.audio.play('dull', { volume: 0.5 }); this.redraw(); return; } this.m = q; this.undone++; this.ctx.audio.play('undo', { volume: 0.6 }); this.redraw(); this.tools(); }
  private sleep(): void { if (this.play || this.over || this.m.slept) return; this.save(); this.m = { ...this.m, w: none(), used: 0, last: [], slept: true, keep: -1, ways: [] }; this.line = []; this.echo.face(3, 2.4); this.ctx.audio.play('sleep'); this.redraw(); this.tools(); }
  private linesFor(i: number): Lines { return this.m.far === i ? far(this.m.last) : this.m.w; }

  // ───────── Singing ─────────
  private sing(songs: number[], final: boolean): void { if (this.play || this.over) return; for (const a of this.hint) a.kill(); this.hint = []; this.line = []; this.redraw(); this.unpick(); this.play = { songs, k: -1, step: 0, t: 0, s: { notes: [], stuck: null }, w: [], final, wait: 0.25 }; this.hand?.kill(); this.hand = null; }
  private light(): void { this.sing(this.night.songs.map((_, i) => i), true); }
  hear(i: number): void { this.sing([i], false); }
  private step(dt: number): void {
    const p = this.play!, { ctx, lang } = this; p.t += dt; if (p.t < p.wait) return; p.t = 0;
    if (p.k < 0 || p.step >= this.night.songs[p.songs[p.k]].length) {
      if (p.k >= 0) { const c = this.cards[p.songs[p.k]]; c.tick.visible = true; ctx.audio.play('right', { volume: 0.7 }); if (p.step && p.k === p.songs.length - 1) { this.play = null; this.echo.dark(); this.echo.face(4, 2); this.redraw(); c.tick.visible = true; if (p.final) this.win(); else this.tell(say(T.ok, lang), 2.4); return; } }
      p.k++; p.step = 0; const i = p.songs[p.k], song = this.night.songs[i]; p.w = [...this.linesFor(i)]; p.s = sing(p.w, song[0], song.length); this.echo.show(p.w); p.wait = 0.45; return;
    }
    const i = p.songs[p.k], song = this.night.songs[i], c = this.cards[i], a = p.step ? song[p.step - 1] : -1, got = p.s.notes[p.step];
    if (got === undefined || got !== song[p.step]) {
      // Here it went wrong: show the lines that decided it.
      const want = a * 6 + song[p.step], took = got === undefined ? (p.s.stuck ?? []).map((q) => a * 6 + q) : [a * 6 + got]; if (got !== undefined) { this.voices.echo(got, i === this.m.far); this.echo.light(got, a); }
      this.echo.face(2, 3.2); ctx.audio.play('odd', { volume: 0.6 }); this.echo.show(p.w.map((v, q) => (q === want ? Math.max(v, 0.01) && v : v)), [want, ...took]); this.fails++; this.turned = [a, song[p.step]]; const n = c.notes[p.step], y = n.y; void n.tween({ y: y - 9 }, 0.12).then(() => { if (n.alive) void n.tween({ y }, 0.2, 'back'); });
      const s = (q: number): string => say(SOUND[q], lang); this.tell(got === undefined ? say(took.length > 1 ? T.tie : T.end0, lang) : say(T.wrong, lang, s(a), s(got), s(song[p.step]))); this.play = null; ctx.time.after(3.4, () => { if (!this.play && !this.over) { this.echo.dark(); this.redraw(); if (this.fails === 3) this.ringHint(); } }); if (this.fails >= 4) this.tools(); return;
    }
    if (a >= 0) { const q = a * 6 + got; p.w[q] = Math.max(0, p.w[q] - 3); this.echo.show(p.w, [], this.linesFor(i)); }
    this.voices.echo(got, i === this.m.far); this.echo.light(got, a); this.echo.face(1, 0.3); const n = c.notes[p.step], y = 506; void n.tween({ y: y + 12 }, 0.1, 'out').then(() => { if (n.alive) void n.tween({ y }, 0.18); }); p.step++; p.wait = 0.44;
  }
  /** Which sound do both songs leave from, to different places? */
  private ringHint(): void { const s = this.night.songs, outs = (q: number[]): Map<number, Set<number>> => { const m = new Map<number, Set<number>>(); for (let i = 1; i < q.length; i++) { const e = m.get(q[i - 1]) ?? new Set(); e.add(q[i]); m.set(q[i - 1], e); } return m; }; const A = outs(s[0]), B = outs(s[1] ?? s[0]); for (const [a, x] of A) { const y = B.get(a); if (y && new Set([...x, ...y]).size > 1) { this.echo.ring(a); this.tell(s.length > 1 ? say(T.hintRing, this.lang, say(SOUND[a], this.lang)) : say(T.tTired, this.lang), 6); return; } } }
  private askWind(): void { if (this.play || this.over) return; const n = this.night; for (let q = 1; q < 5; q++) { const s = new Search(this.m.w, n.songs, q, n.lung, n.sounds, () => this.ctx.random.next()); if (s.go(q < 3 ? 12000 : 40000)) { this.wind = true; this.ctx.audio.play('sleep', { volume: 0.6 }); this.tell(say(T.hintGive, this.lang, ''), 0, s.found![0]); this.asked++; return; } } this.sleep(); }

  // ───────── Choosing a line or a guest ─────────
  private pick(what: 'pebble' | 'clap' | 'far'): void { const l = this.echo.list(); if (what !== 'far' && !l.length) { this.tell(say(T.noLine, this.lang), 2); return; } this.picking = what; this.pickAt = 0; this.tell(say(what === 'far' ? T.farPick : what === 'clap' ? T.clapPick : T.pebPick, this.lang)); if (what !== 'far') this.echo.show(this.m.w, [l[0]]); }
  private unpick(): void { if (!this.picking) return; this.picking = null; for (const a of this.hint) a.kill(); this.hint = []; this.redraw(); }
  private chosen(i: number): void { const what = this.picking!; this.save(); if (what === 'far') this.m = { ...this.m, far: i, ways: [...this.m.ways, 'far'] }; else if (what === 'clap') { const w = [...this.m.w]; w[i] = 0; this.m = { ...this.m, w, used: this.m.used + 1, ways: [...this.m.ways, 'clap'] }; this.ctx.audio.play('clap'); } else { this.m = { ...this.m, keep: i, pebble: true, ways: [...this.m.ways, 'pebble'] }; this.ctx.audio.play('dull'); } this.unpick(); this.redraw(); this.tools(); }

  // ───────── The end of a night ─────────
  private win(): void {
    this.over = true; const { ctx, lang, k } = this, habit = this.m.w; if (this.search) { this.par = this.want; this.search = null; } const stars = this.wind ? 1 : starsFor(this.m.used, this.par || this.want, this.m.slept);
    this.page.kill(); this.lamp.setImage(pic(ctx, 'lamp1')); void this.glowing.tween({ alpha: 0.8 }, 0.8); ctx.audio.play('home'); for (const [i, c] of this.cards.entries()) { c.name?.kill(); c.name = null; void c.who.tween({ x: i ? 460 : -460 }, 2.6, 'in'); }
    // What this night was like, in the words of the guests and of the valley.
    const own = this.no < 0, fresh = !own && !k.stars[this.no];
    const old = this.m.slept ? null : this.night.songs.flatMap((q) => q.slice(1).map((t, i): [number, number] => [q[i], t])).find(([x, y]) => this.start[x * 6 + y] > 2) ?? null;
    const word = about(ctx, k, this.no, fresh, { used: this.m.used, stars, fails: this.fails, undone: this.undone, slept: this.m.slept, wind: this.wind, fog: !!this.night.fog, ways: this.m.ways, turn: this.turned, old, lines: habit, lamps: Object.keys(k.stars).length + (fresh ? 1 : 0), songs: this.night.songs.length, notes: this.night.songs.flat().length }, lang); store(ctx, k);
    if (!own) this.tell(say(LEAVE[this.no], lang)); this.echo.rest(); this.echo.face(4); const { move } = word;
    if (move) ctx.time.after(0.35, () => {
      this.echo.move(move); if (move === 'tap') for (const t of [0.1, 0.53, 0.96]) ctx.time.after(t, () => ctx.audio.play('dull', { volume: 0.8 }));
      if (move === 'hum') this.night.songs[0].forEach((t, i) => ctx.time.after(1 + i * 0.36, () => this.voices.echo(t, true)));
    });
    ctx.time.after(1.2, () => {
      const p = new Page(ctx, 60); this.pickPage = p; p.panel(0, -404, 670, 430, 'card'); p.text(0, -232, word.head, 34, PAL.ink, { font: 'title', room: 610 });
      for (let i = 0; i < 3; i++) { const a = p.image((i - 1) * 116, -322, pic(ctx, i < stars ? 'star' : 'star0'), 0.2, 5), s = i < stars ? 1.45 : 1.2; ctx.time.after(0.25 + i * 0.28, () => { if (i < stars) ctx.audio.play('star' + (i + 1)); void a.tween({ scaleX: s, scaleY: s }, 0.25, 'back'); }); }
      p.text(0, -396, stars < 3 && !this.m.slept && !this.wind ? say(T.better, lang, this.par || this.want) : word.more, 26, '#5a5f94', { room: 610 }); const tea = has(k, 'tea') && this.no >= 0 && this.no < 29;
      const go = (keep: boolean): void => { p.kill(); this.done(stars, keep ? habit : overnight(habit)); };
      if (tea) { p.text(0, -444, say(T.teaAsk, lang), 25, PAL.ink, { room: 620 }); p.button(-160, -536, 290, 84, say(T.yes, lang), () => go(true), 'side', 28); p.button(160, -536, 290, 84, say(T.no, lang), () => go(false), 'main', 28); } else p.button(0, -520, 330, 92, say(T.next, lang), () => go(false), 'main', 36);
      if (ctx.input.device !== 'touch') p.point();
    });
  }

  // ───────── Every frame ─────────
  get busy(): boolean { return this.over; }
  private pointer(): void {
    const q = this.ctx.input.pointer; if (!q.pressed) return;
    if (this.picking) { if (this.picking === 'far') { const i = this.cards.findIndex((c) => Math.abs(q.x - c.x) < 170 && q.y > 215 && q.y < 545); if (i >= 0) this.chosen(i); else this.unpick(); } else { const i = this.echo.near(q.x, q.y); if (i >= 0) this.chosen(i); else this.unpick(); } return; }
    if (this.play) return; const n = this.night.sounds, g = Math.min(118, 690 / n);
    if (q.y < -330 && q.y > -476) { const i = Math.round(q.x / g + (n - 1) / 2); if (i >= 0 && i < n && !(q.x > 170 && q.y > -345)) { this.add(i); return; } }
    if (Math.abs(q.x - 246) < 92 && q.y > -350 && q.y < -222) { this.shoutNow(); return; } if (Math.abs(q.x + 104) < 246 && Math.abs(q.y + 286) < 42) { this.off(); return; }
    if (q.y > 215 && q.y < 545) { const i = this.cards.findIndex((c) => Math.abs(q.x - c.x) < 178); if (i >= 0) this.hear(i); }
  }
  private off(): void { if (this.play || !this.line.length) return; this.line.pop(); this.ctx.audio.play('undo', { volume: 0.4 }); this.redraw(); }
  private keys(): void {
    const { input } = this.ctx, v = input.stick('move'); let sx = 0, sy = 0; if (Math.hypot(v.x, v.y) < 0.4) this.stick = false; else if (!this.stick) { this.stick = true; if (Math.abs(v.x) >= Math.abs(v.y)) sx = Math.sign(v.x); else sy = Math.sign(v.y); }
    if (this.picking) { const l = this.picking === 'far' ? [0, 1] : this.echo.list(); if (sx || sy) { this.pickAt = (this.pickAt + (sx || -sy) + l.length) % l.length; if (this.picking !== 'far') this.echo.show(this.m.w, [l[this.pickAt]]); else this.cards.forEach((c, i) => { c.bg.scaleX = c.bg.scaleY = i === this.pickAt ? 1.08 : 1; }); } if (input.pressed('ok')) this.chosen(l[this.pickAt]); else if (input.pressed('del')) this.unpick(); return; }
    for (let i = 0; i < this.night.sounds; i++) if (input.pressed('k' + (i + 1))) this.add(i);
    if (input.pressed('del')) this.off(); if (input.pressed('undo')) this.back(); if (input.pressed('shout')) { if (this.row && input.device === 'keys') { this.row = 0; } this.shoutNow(); return; } if (input.pressed('hear')) { const i = this.cards.findIndex((c) => !c.tick.visible); this.hear(i < 0 ? 0 : i); return; } if (input.pressed('lamp')) { this.light(); return; }
    // Stick: stones on the upper row, buttons below.
    if (sy && this.row === 0 && sy < 0) { this.row = 1; this.page.first(this.page.size - 1); this.page.point(); this.mark?.kill(); this.mark = null; return; }
    if (this.row === 0) { if (sx) { this.at = (this.at + sx + this.night.sounds) % this.night.sounds; this.spot(); } if (input.pressed('ok')) { if (!this.mark) this.spot(); else this.add(this.at); } }
  }
  private spot(): void { this.mark?.kill(); const s = this.stones[this.at]; this.mark = sk.panel({ x: s.x, y: s.y, width: 112, height: 122, style: 'pick', layer: 11 }); }
  update(dt: number): void {
    this.age += dt; this.echo.update(dt); if (this.search) { if (this.search.go(700)) { this.par = this.want; this.search = null; } else if (this.search.tries > 45000) { this.want++; if (this.want > 4) { this.par = 4; this.search = null; } else this.search = new Search(this.start, this.night.songs, this.want, this.night.lung, this.night.sounds, () => this.ctx.random.next()); } if (!this.search) this.goal.setText(say(T.par, this.lang, this.par)); }
    if (this.over) { this.pickPage?.update(dt); return; } if (this.play) { this.step(dt); return; }
    this.pointer(); if (this.over || this.play) return; if (this.row === 1) { const v = this.ctx.input.stick('move'); if (v.y > 0.5 && !this.stick && this.page.top) { this.row = 0; this.stick = true; this.page.unpoint(); this.spot(); } else { if (Math.hypot(v.x, v.y) < 0.4) this.stick = false; this.page.update(dt); if (!this.play && !this.over && ['k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'del', 'hear', 'lamp'].some((q) => this.ctx.input.pressed(q))) this.keys(); } } else this.keys();
    if (this.ctx.input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    const h = this.hand; if (h) { const i = this.line.length, song = this.night.songs[0]; let x: number, y: number; if (this.m.used) { x = 196; y = -520; } else if (i < song.length) { x = this.stones[song[i]].x; y = -398; if (this.line.some((t, j) => t !== song[j])) { x = -104; y = -286; } } else { x = 246; y = -286; } h.x += (x + 26 - h.x) * Math.min(1, dt * 9); h.y += (y - 58 - h.y) * Math.min(1, dt * 9); h.scaleX = h.scaleY = 1 - 0.08 * Math.max(0, Math.sin(this.age * 5)); }
  }
  dispose(): void { this.page.kill(); this.pickPage?.kill(); }
}


