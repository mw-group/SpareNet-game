// One morning on the screen: jars on table, sill and oven side, spoons to drag, the oven, the order at the top.
import type { Actor, Ctx } from '../../../engine/api/core';
import { JH, PAL, dough, husk, live, pic } from './art';
import { CARDS, CHAPTER, DOES, JAR, BREAD, KIND, T, TALK, WANT, langOf, say, type Lang } from './words';
import { CHAPTERS, KINDS, Morning, OPEN, breadOf, count, halfOf, is, peakOf, type Jar, type Kind, type Loaf, type Place, type Want } from './rules';
import { jarsOf, load, scentOf, store, type Kept, type Shown } from './state';
import { H, Page, W, sk, write } from './ui';

const TABLE = -190, SILL = 92, SIDE = -470, SPEED = 2;
/** Everything that stands for one jar. */
interface Pot { jar: Jar | null; no: number; x: number; y: number; s: number; tx: number; ty: number; ts: number; parts: { a: Actor; dx: number; dy: number }[]; bits: Actor[]; body: Actor; mark: Actor; steam: Actor; tag: Actor; line: Actor | null; drawn: string; held: boolean; wob: number }
type Grab = { what: 'bag'; kind: Kind; x: number; y: number; moved: boolean } | { what: 'jar'; pot: Pot; x: number; y: number; moved: boolean } | { what: 'clock' };

export class Kitchen {
  readonly m: Morning; private readonly k: Kept; private readonly lang: Lang; private pots: Pot[] = [];
  private clockText: Actor; private needle: Actor; private dusk: Actor; private dawn: Actor; private dim: Actor; private hint: { bg: Actor; text: Actor } | null = null; private hintFor = '';
  private bags: { kind: Kind; x: number; a: Actor }[] = []; private spoon: Actor; private heap: Actor; private held: Kind | null = null; private grab: Grab | null = null; private zones: Actor[] = [];
  private sel = 0; private stickHeld = true; private tray = -1; private trayMark: Actor | null = null; private shelf: Actor[] = []; private flames: Actor[] = []; private glow: Actor; private inside: Actor | null = null;
  private strip: { bar: Actor; a: Actor[] } | null = null; private stripAge = 0; private totalText: Actor; private fill: Actor; private sky: Actor[] = []; private page: Page | null = null; private guest: { a: Actor; bg?: Actor; t?: Actor } | null = null; private nextGuest = 4;
  private fresh: number[] = []; private done = false; private age = 0; private hand: Actor | null = null; private handAt = 0; private demo: [number, number] | null = null; private fast = false; private warn: { bg: Actor; text: Actor; till: number } | null = null; private stamp = false; private whiteText: Actor | null = null;
  constructor(private ctx: Ctx, private finish: (s: Shown) => void) {
    const k = (this.k = load(ctx)), lang = (this.lang = langOf(ctx)), first = k.day === 1 && k.chapter === 0;
    const m = (this.m = new Morning({ chapter: k.chapter, weather: k.weather, brick: k.brick, jars: jarsOf(k), woken: k.woken, first }));
    const s = (name: string, x: number, y: number, layer: number): Actor => ctx.world.spawn({ x, y, image: pic(ctx, name), layer });
    s('sky', 0, 218, -60); this.dusk = ctx.world.spawn({ x: 0, y: 218, layer: -58, shape: { kind: 'rect', width: 640, height: 250, color: '#2f3d66' } }); this.dawn = ctx.world.spawn({ x: 0, y: 218, layer: -57, shape: { kind: 'rect', width: 640, height: 250, color: '#f0a070' } });
    this.dusk.alpha = 0.62; this.dawn.alpha = 0; s('room', 0, 0, -40);
    // The oven and what stands beside it.
    const o = s('oven', -162, -388, -20); o.scaleX = o.scaleY = 0.88; this.glow = s('glow', -162, -430, -18); this.glow.scaleX = 2.6; this.glow.scaleY = 1.9;
    for (let i = 0; i < 3; i++) { const f = s('fire', -162 + (i - 1) * 34, -444, -17 + i * 0.1); f.scaleX = 0.52; f.scaleY = 0.7; this.flames.push(f); }
    this.dim = ctx.world.spawn({ x: 0, y: 0, layer: -10, shape: { kind: 'rect', width: W, height: H, color: '#4a3c5a' } }); this.dim.alpha = 0.16;
    KINDS.forEach((kind, i) => {
      const x = -292 + i * 132, a = s('bag.' + kind, x, -528, 12); a.scaleX = a.scaleY = 0.8; this.bags.push({ kind, x, a });
      write(ctx, x, -589, say(KIND[kind], lang), 26, PAL.ink, 13, { room: 122, outline: { color: '#f8ebcf', width: 4 } }); write(ctx, x, -616, say(DOES[kind], lang), 24, '#8a5a2c', 13, { room: 122, outline: { color: '#f8ebcf', width: 4 } });
    });
    if (m.chapter.white) this.whiteText = write(ctx, this.bags[0].x + 36, -474, '×' + m.white, 30, PAL.brick, 14, { outline: { color: '#fdf6e6', width: 4 } });
    s('clock', 276, -560, 12); this.needle = s('needle', 276, -560, 13); write(ctx, 276, -628, '×3', 26, PAL.ink, 14, { outline: { color: '#f8ebcf', width: 3 } });
    this.spoon = s('spoon', 0, 0, 60); this.heap = s('heap.w', 0, 0, 61); this.spoon.visible = this.heap.visible = false;
    // The order.
    sk.panel({ x: -28, y: 494, width: 640, height: 238, style: 'card', layer: 20 });
    this.clockText = write(ctx, -330, 584, '5:00', 40, PAL.brick, 22, { font: 'title', align: 'left' });
    write(ctx, 20, 584, say(CHAPTER[k.chapter], lang), 31, PAL.ink, 22, { font: 'title', room: 330 });
    const w = s(m.weather, 252, 582, 22); w.scaleX = w.scaleY = 0.62;
    sk.panel({ x: -28, y: 468, width: 604, height: 88, style: 'hole', layer: 21 });
    const goal = m.chapter.need; sk.panel({ x: -98, y: 540, width: 444, height: 26, style: 'hole', layer: 21 });
    this.fill = ctx.world.spawn({ x: -98, y: 540, layer: 21.5, shape: { kind: 'rect', width: 436, height: 18, color: '#e3ad52', radius: 8 } }); this.fill.scaleX = 0.001;
    this.totalText = write(ctx, 206, 540, goal ? `0 / ${goal}` : '0', 28, PAL.ink, 22, { room: 160 });
    this.wishes(); this.jars(true); this.order(); this.weather();
    if (!first) {
      const p = (this.page = new Page(ctx, 40).awake()); p.button(0, -264, 330, 66, say(T.start, lang), () => this.start(), 'main', 32);
      const sc = scentOf(k); this.say(sc ? say(T.scent, lang, sc) : say(k.chapter >= 3 && k.day % 2 ? T.tPlace : T.tPrep, lang), 'prep');
    } else { m.open = true; this.say(say(T.tWait, lang), 'wait'); }
    if (k.chapter >= 3) this.strip = { bar: sk.panel({ x: 0, y: -243, width: 700, height: 40, style: 'slip', layer: 8 }), a: [] };
    if (this.strip && !m.open) this.strip.bar.visible = false;
  }
  private start(): void { this.page?.kill(); this.page = null; this.m.open = true; if (this.strip) this.strip.bar.visible = true; this.ctx.audio.play('door', { volume: 0.7 }); this.unsay('prep'); this.ctx.platform.event('level_start', { chapter: this.k.chapter + 1, day: this.k.day }); if (this.pots.length > 1 && this.k.chapter === 1) this.say(say(T.tOne, this.lang), 'one', 6); }

  // ───────── Order ─────────
  private marks: { w: Want | 'early'; n: number; t: Actor }[] = [];
  private wishes(): void {
    const { ctx, m, lang } = this, list: [Want | 'early', number][] = Object.entries(m.chapter.wants ?? {}) as [Want, number][]; if (m.chapter.early) list.push(['early', m.chapter.early]);
    let x = -330;
    if (!list.length) { const c = this.k.ended && this.k.stamps.length < 20 ? CARDS[this.k.card % 20] : null; if (c) { const e = ctx.world.spawn({ x: -308, y: 400, image: pic(ctx, 'stamp'), layer: 22 }); e.scaleX = e.scaleY = 0.42; write(ctx, -278, 400, say(c[1], lang), 24, PAL.ink, 22, { align: 'left', room: 560 }); } else write(ctx, -28, 401, say(T.best, lang, m.chapter.best), 25, '#8a6440', 22); return; }
    for (const [w, n] of list) { const i = ctx.world.spawn({ x: x + 18, y: 400, image: pic(ctx, w), layer: 22 }); i.scaleX = i.scaleY = 0.78; const a = write(ctx, x + 40, 400, `${say(WANT[w], lang)} 0/${n}`, 25, PAL.ink, 22, { align: 'left', room: 175 }); this.marks.push({ w, n, t: a }); x += list.length > 2 ? 204 : 260; }
  }
  private order(): void {
    const { ctx, m, lang } = this; for (const a of this.shelf) a.kill(); this.shelf = [];
    const best = m.best(), n = m.chapter.best, step = Math.min(84, 590 / n);
    for (let i = 0; i < n; i++) {
      const x = -28 + (i - (n - 1) / 2) * step, l = best[i];
      if (!l) { this.shelf.push(ctx.world.spawn({ x, y: 440, layer: 22, shape: { kind: 'rect', width: step - 16, height: 5, color: '#c9a870', radius: 2 } })); continue; }
      const a = ctx.world.spawn({ x, y: 484, image: pic(ctx, 'loaf.' + face(l)), layer: 22 }); a.scaleX = a.scaleY = Math.min(0.6, step / 120); this.shelf.push(a, write(ctx, x, 442, String(l.score), 24, PAL.ink, 23, { room: step - 4 }));
    }
    const t = m.total(), need = m.chapter.need; this.totalText.setText(need ? `${t} / ${need}` : String(t)); const f = need ? Math.min(1, t / need) : Math.min(1, t / Math.max(1, this.k.record)); this.fill.scaleX = Math.max(0.001, f); this.fill.x = -98 - 218 * (1 - f);
    for (const q of this.marks) { const h = q.w === 'early' ? m.early() : m.have(q.w); q.t.setText(`${say(WANT[q.w], lang)} ${Math.min(h, q.n)}/${q.n}${h >= q.n ? ' ✓' : ''}`); }
  }

  // ───────── Jars ─────────
  private home(p: { jar: Jar | null; no: number }): [number, number, number] {
    const { m } = this, all = m.jars.filter((j) => j.no !== 6);
    if (p.no === 6) return [272, SILL, 0.94];
    const place = p.jar!.place, same = all.filter((j) => j.place === place), i = same.indexOf(p.jar!);
    if (place === 'sill') return [same.length > 1 ? -262 + i * 176 : -262, SILL, 0.94];
    if (place === 'stove') return [m.room('stove') > 1 ? 122 + i * 150 : 190, SIDE, 0.98];
    const n = Math.max(same.length, Math.min(4, all.length)), s = n <= 1 ? 1.7 : n === 2 ? 1.5 : n === 3 ? 1.3 : 1.12, g = n >= 4 ? 172 : n === 3 ? 222 : 290;
    return [(i - (Math.max(1, same.length) - 1) / 2) * g, TABLE, all.length > 3 || this.k.chapter < 3 ? s : Math.min(s, 1.3)];
  }
  private jars(quick = false): void {
    const { m, k } = this, want: { jar: Jar | null; no: number }[] = m.jars.map((j) => ({ jar: j, no: j.no })); if (k.woken && !m.jars.some((j) => j.no === 6)) want.push({ jar: null, no: 6 });
    for (const w of want) { let p = this.pots.find((q) => q.no === w.no); if (!p) { p = this.pot(w.no); this.pots.push(p); quick = true; } p.jar = w.jar; const [x, y, s] = this.home(p); p.tx = x; p.ty = y; p.ts = s; if (quick) { p.x = x; p.y = y; p.s = s; } }
    this.pots.sort((a, b) => a.no - b.no);
  }
  private pot(no: number): Pot {
    const { ctx } = this, parts: Pot['parts'] = [], add = (image: string, dx: number, dy: number, layer: number): Actor => { const a = ctx.world.spawn({ x: 0, y: 0, image, layer }); parts.push({ a, dx, dy }); return a; }, base = 0.1 * no;
    const mark = add(pic(ctx, 'mark'), 0, 4, base); mark.visible = false; add(pic(ctx, 'jar.back'), 0, JH / 2 - 8, 1 + base);
    const body = add(live(ctx, 'dough.' + no, no === 6 && !this.m.jars.some((j) => j.no === 6) ? husk(this.k.woken?.length ?? 0) : dough([], -1, no)), 0, JH / 2 - 7, 1.02 + base);
    add(pic(ctx, 'jar.' + no), 0, JH / 2 - 8, 1.04 + base); const steam = add(pic(ctx, 'steam'), 0, JH + 26, 1.05 + base); steam.alpha = 0;
    const tag = add(pic(ctx, 'bit.0'), -44, 32, 1.06 + base); tag.visible = false; const bits: Actor[] = [];
    for (let i = 0; i < 8; i++) { const b = add(pic(ctx, 'bit.0'), -51 + i * 14.6, -17, 2 + base); b.scaleX = b.scaleY = 0.5; bits.push(b); }
    const num = write(ctx, 0, 0, String(no + 1), 24, '#fdf6e6', 1.07 + base, { outline: { color: '#4d6f70', width: 5 } }); parts.push({ a: num, dx: -36, dy: 24 });
    return { jar: null, no, x: 0, y: 0, s: 1, tx: 0, ty: 0, ts: 1, parts, bits, body, mark, steam, tag, line: null, drawn: '', held: false, wob: 0 };
  }
  private bitsOf(p: Pot): void { const mem = p.jar ? p.jar.mem : this.m.woken ?? []; p.bits.forEach((b, i) => { const k = mem[i - (8 - mem.length)]; b.setImage(pic(this.ctx, k ? 'bit.' + k : 'bit.0')); b.alpha = k ? (i === 0 ? 0.55 : 1) : 0.6; }); }
  private draw(dt: number): void {
    const { ctx, m } = this; let painted = false;
    for (const p of this.pots) {
      const q = Math.min(1, dt * 12); p.wob = Math.max(0, p.wob - dt * 2.4);
      if (!p.held) { p.x += (p.tx - p.x) * q; p.y += (p.ty - p.y) * q; } p.s += ((p.held ? p.ts * 1.06 : p.ts) - p.s) * q;
      const g = p.jar ? m.grown(p.jar) : 0, sq = 1 + Math.sin(p.wob * 14) * p.wob * 0.05;
      for (const o of p.parts) { o.a.x = p.x + o.dx * p.s * (2 - sq); o.a.y = p.y + o.dy * p.s * sq; const f = p.bits.includes(o.a) ? 0.5 : 1; o.a.scaleX = p.s * f * (2 - sq); o.a.scaleY = p.s * f * sq; }
      const flat = !!p.jar && m.open && p.jar.own !== null && g === 1; p.mark.visible = flat || (ctx.input.device !== 'touch' && this.pots.indexOf(p) === this.sel && !this.page); p.mark.alpha = flat ? 1 : 0.75; p.mark.scaleX = p.s * (flat ? 1 : 0.9);
      p.steam.alpha = flat ? 0.55 + 0.35 * Math.sin(this.age * 2.2 + p.no) : Math.max(0, p.steam.alpha - dt * 2); p.steam.y += 4 * Math.sin(this.age * 1.4 + p.no);
      const mem = p.jar ? p.jar.mem : [], step = !p.jar ? 'h' + (m.woken?.length ?? 0) : p.jar.own === null ? 'e' + mem.join('') : `${g < 1 ? Math.floor(g * 48) : g === 1 ? 48 : 49 + Math.floor((g - 1) * 14)}${mem.join('')}`;
      if (p.drawn !== step && !painted) {
        painted = true; p.drawn = step;
        const flour = p.jar && p.jar.own !== null ? (g < 1 ? Math.floor(g * 48) / 48 : g) : 0; live(ctx, 'dough.' + p.no, p.jar ? (p.jar.own === null ? low(p.jar.mem, p.no) : dough(p.jar.mem, flour, p.no * 3 + 1)) : husk(m.woken?.length ?? 0)); this.bitsOf(p);
      }
      if (this.m.next === p.jar && p.jar) { p.line ??= write(ctx, 0, 0, say(T.tLine, this.lang), 24, '#fff4dc', 9, { outline: { color: PAL.brick, width: 6 } }); p.line.x = p.x; p.line.y = p.y + JH * 0.5 * p.s; } else if (p.line) { p.line.kill(); p.line = null; }
    }
  }

  // ───────── Doing things ─────────
  private feed(p: Pot, k: Kind): void {
    const { m, ctx, lang } = this;
    if (!p.jar) {
      if (m.spoon < 1) { this.no(say(T.tSpoon, lang)); return; }
      const ok = m.wake(k); ctx.audio.play(ok ? 'crack' : 'pour', { volume: 0.8 }); this.dust(p, k); p.wob = 1; this.jars();
      if (m.jars.some((j) => j.no === 6)) { ctx.audio.play('woke'); this.say(say(T.tWoke, lang), 'woke', 6); this.ctx.time.scale = 0.35; ctx.time.after(0.7, () => { ctx.time.scale = 1; }); this.k.woken = m.woken; } else this.no(say(ok ? T.tCrack : T.tDust, lang), 4);
      return;
    }
    const why = m.refuse(p.jar, k); if (why) { this.no(say(why === 'white' ? T.tWhite : T.tRise, lang)); p.wob = 0.5; return; }
    if (!m.feed(p.jar, k)) return;
    p.wob = 1; this.dust(p, k); ctx.audio.play(k === 'c' ? 'water' : 'pour', { volume: 0.7 }); this.whiteText?.setText('×' + m.white); if (!m.open) this.info(p); if (this.hintFor === 'feed') this.unsay('feed'); this.point(null);
  }
  private dust(p: Pot, k: Kind): void { for (let i = 0; i < 9; i++) { const a = this.ctx.world.spawn({ x: p.x + (this.ctx.random.next() - 0.5) * 50 * p.s, y: p.y + JH * p.s + 8, image: pic(this.ctx, k === 'c' ? 'drop' : 'puff'), layer: 8 }); a.scaleX = a.scaleY = 0.3 + this.ctx.random.next() * 0.4; void a.tween({ y: p.y + 40 * p.s, alpha: 0 }, 0.5 + this.ctx.random.next() * 0.4, 'in').then(() => a.kill()); } }
  private info(p: Pot): void { const { m, lang } = this; if (!p.jar) { this.say(say(T.tSpoon, lang), 'prep'); return; } const j = p.jar, b = breadOf(j.mem); this.say(say(T.info, lang, say(JAR[j.no], lang), Math.round(peakOf(j) * m.slow(j) - halfOf(j)), 2 * halfOf(j), say(BREAD[b < 0 ? 16 : b], lang)), 'prep'); }
  private bake(p: Pot): void {
    const { m, ctx, lang } = this;
    if (!m.open) { this.info(p); ctx.audio.play('tap', { volume: 0.5 }); p.wob = 0.4; return; }
    if (!p.jar || p.jar.own === null) { this.no(say(p.jar ? T.tEmpty : T.tSpoon, lang)); p.wob = 0.4; return; }
    const r = m.put(p.jar); if (!r) { this.no(say(T.tEnd, lang)); return; }
    if (r === 'in') this.entered(p); else ctx.audio.play('tap', { volume: 0.6 });
    p.wob = 0.7;
  }
  private entered(p: Pot): void {
    const { ctx, m } = this, l = m.oven!.loaf; ctx.audio.play('oven', { volume: 0.8 }); this.point(null); if (this.hintFor === 'flat' || this.hintFor === 'wait') this.unsay(this.hintFor);
    const a = ctx.world.spawn({ x: p.x, y: p.y + 60 * p.s, image: pic(ctx, 'loaf.16'), layer: 40 }); a.scaleX = a.scaleY = 0.5; void a.tween({ x: -162, y: -452, scaleX: 0.62, scaleY: 0.5 }, 0.42, 'in-out').then(() => { a.kill(); this.inside?.kill(); this.inside = ctx.world.spawn({ x: -162, y: -456, image: pic(ctx, 'loaf.' + face(l)), layer: -16 }); this.inside.scaleX = 0.6; this.inside.scaleY = 0.35; });
  }
  private out(l: Loaf): void {
    const { ctx, lang, k } = this, id = face(l), good = l.miss === 0; this.inside?.kill(); this.inside = null;
    ctx.audio.play(l.fire < 40 ? 'dry' : l.fire >= 90 ? 'crust3' : l.fire >= 70 ? 'crust2' : 'crust1');
    const a = ctx.world.spawn({ x: -162, y: -440, image: pic(ctx, 'loaf.' + id), layer: 50 }), g = ctx.world.spawn({ x: -162, y: -300, image: pic(ctx, 'glow'), layer: 49 }); a.scaleX = a.scaleY = 0.5; g.alpha = 0; g.scaleX = g.scaleY = 1.7;
    const word = good ? say(T.just, lang) : l.fire < 40 ? say(T.dry, lang) : say(l.miss < 0 ? T.early : T.late, lang, Math.abs(l.miss)) + (l.fire < 76 ? (lang === 'en' ? ', ' : lang === 'ja' ? '、' : '，') + say(l.miss < 0 ? T.small : T.flatb, lang) : '');
    const t = write(ctx, -162, -232, word, 34, '#fff4dc', 52, { font: 'title', room: 380, outline: { color: good ? '#a8502e' : '#5a4636', width: 8 } }), n = write(ctx, -162, -372, String(l.score), 42, '#fff4dc', 52, { font: 'title', outline: { color: '#a8502e', width: 8 } }); t.alpha = n.alpha = 0;
    if (good) { void g.tween({ alpha: 0.9 }, 0.3); for (let i = 0; i < 10; i++) { const c = ctx.world.spawn({ x: -162, y: -300, image: pic(ctx, 'flake'), layer: 51 }), q = i * 0.628; c.scaleX = c.scaleY = 0.7; void c.tween({ x: -162 + Math.cos(q) * 150, y: -300 + Math.sin(q) * 100, alpha: 0 }, 0.9, 'out').then(() => c.kill()); } }
    void t.tween({ alpha: 1 }, 0.2); void n.tween({ alpha: 1 }, 0.2);
    void a.tween({ y: -300, scaleX: good ? 1.6 : 1.3, scaleY: good ? 1.6 : 1.3 }, 0.35, 'back').then(() => ctx.time.wait(1.1)).then(() => { t.kill(); n.kill(); void g.tween({ alpha: 0 }, 0.2).then(() => g.kill()); return a.tween({ x: -28, y: 470, scaleX: 0.4, scaleY: 0.4 }, 0.45, 'in-out'); }).then(() => { a.kill(); this.order(); });
    if (l.bread >= 0) { const old = k.book[l.bread]; if (old === undefined) { this.fresh.push(l.bread); this.no(say(T.newBread, lang, say(BREAD[l.bread], lang)), 4); ctx.audio.play('page', { volume: 0.7 }); } if (old === undefined || old < l.score) k.book[l.bread] = l.score; }
    if (k.ended && l.fire >= 60 && k.stamps.length < 20 && !this.stamp) { const c = count(l.mem), w = CARDS[k.card % 20][0]; if (KINDS.every((q) => c[q] === w[q])) { this.stamp = true; k.stamps.push(k.card % 20); do k.card++; while (k.stamps.includes(k.card % 20) && k.stamps.length < 20); this.no(say(T.cardDone, lang), 5); ctx.audio.play('woke'); } }
    this.visit(l);
  }
  private move(p: Pot, to: Place): void { if (!p.jar || p.no === 6 || p.jar.place === to) return; if (this.k.chapter < 3) return; if (!this.m.move(p.jar, to)) { this.no(say(T.tFull, this.lang)); return; } this.ctx.audio.play('set', { volume: 0.7 }); this.jars(); if (!this.m.open) this.info(p); }

  // ───────── People at the window ─────────
  private visit(l: Loaf | null): void {
    const { ctx, lang, k } = this; if (this.guest && l === null) return; const tags = l ? [l.fire >= 90 ? 'good' : l.miss < 0 ? 'early' : 'late', ...(['sour', 'scent', 'soft'] as Want[]).filter((w) => is(l, w))] : [];
    const who = ['bero', 'sara', 'bean', 'ollo', 'mia', 'grim', 'tata'].slice(0, Math.min(7, 2 + k.chapter)); if (!l && ctx.random.next() > 0.5) { this.pass(who); return; }
    const fits = TALK.filter((t) => who.includes(t[0]) && (t[1] === 'any' ? !l : tags.includes(t[1]))), old = fits.filter((t) => !k.told.includes(t[2][0])), list = old.length ? old : fits; if (!list.length) return;
    const t = ctx.random.pick(list); k.told = [...k.told.filter((x) => x !== t[2][0]), t[2][0]].slice(-14); this.dismiss();
    const sill = this.m.jars.some((j) => j.place === 'sill'), x = sill ? 60 : -170, a = ctx.world.spawn({ x: x - 60, y: 160, image: pic(ctx, 'p.' + t[0]), layer: -50 }); a.alpha = 0; void a.tween({ x, alpha: 1 }, 0.35, 'out'); const g: NonNullable<Kitchen['guest']> = { a }; this.guest = g;
    ctx.time.after(0.3, () => { if (this.guest !== g) return; const wide = 300, q = write(ctx, 0, 0, say(t[2], lang), 26, PAL.ink, 18, { wrap: wide - 34, align: 'left' }), bx = sill ? -170 : 130; g.bg = sk.panel({ x: bx, y: 262, width: wide, height: q.height + 30, style: 'slip', layer: 17 }); q.x = bx; q.y = 262; g.t = q; });
    ctx.time.after(5.5, () => { if (this.guest === g) this.dismiss(); });
  }
  private dismiss(): void { const g = this.guest; if (!g) return; this.guest = null; g.bg?.kill(); g.t?.kill(); void g.a.tween({ alpha: 0, x: g.a.x + 60 }, 0.35).then(() => g.a.kill()); }
  private pass(who: string[]): void { const { ctx } = this, right = ctx.random.next() > 0.5, a = ctx.world.spawn({ x: right ? -400 : 400, y: 150, image: pic(ctx, 'p.' + ctx.random.pick(who)), layer: -52 }); a.scaleX = a.scaleY = 0.86; void a.tween({ x: right ? 400 : -400 }, 9).then(() => a.kill()); }
  private weather(): void {
    const { ctx, m } = this, w = m.weather; if (w !== 'rain' && w !== 'snow') return;
    for (let i = 0; i < (w === 'rain' ? 46 : 40); i++) { const a = ctx.world.spawn({ x: (ctx.random.next() - 0.5) * 640, y: 93 + ctx.random.next() * 250, image: pic(ctx, w === 'rain' ? 'drop' : 'flake'), layer: -48 }); if (w === 'snow') a.scaleX = a.scaleY = 0.4 + ctx.random.next() * 0.6; a.state.v = w === 'rain' ? 420 + ctx.random.next() * 160 : 30 + ctx.random.next() * 30; this.sky.push(a); }
    if (w === 'rain') ctx.audio.loop('rain', { volume: 0.22 });
  }

  // ───────── Hints ─────────
  private say(text: string, key: string, seconds = 0): void { this.unsay(); this.hintFor = key; const { ctx } = this, t = write(ctx, 0, 0, text, 27, PAL.ink, 31, { wrap: 640 }); this.hint = { text: t, bg: sk.panel({ x: 0, y: 344, width: Math.min(692, t.width + 44), height: t.height + 24, style: 'slip', layer: 30 }) }; t.y = 344; if (seconds) ctx.time.after(seconds, () => { if (this.hintFor === key && this.hint?.text === t) this.unsay(); }); }
  private unsay(key?: string): void { if (key && this.hintFor !== key) return; this.hint?.bg.kill(); this.hint?.text.kill(); this.hint = null; this.hintFor = ''; }
  private no(text: string, seconds = 2.4): void { this.warn?.bg.kill(); this.warn?.text.kill(); const t = write(this.ctx, 0, 0, text, 27, '#fff4dc', 71, { wrap: 620 }); t.y = 32; this.warn = { text: t, bg: sk.panel({ x: 0, y: 32, width: t.width + 48, height: t.height + 26, style: 'main', layer: 70 }), till: this.age + seconds }; }
  private point(at: [number, number] | null): void { if (!at) { this.hand?.kill(); this.hand = null; return; } if (!this.hand) { this.hand = this.ctx.world.spawn({ x: at[0], y: at[1], image: pic(this.ctx, 'hand'), layer: 65 }); this.handAt = 0; } }

  // ───────── Every frame ─────────
  private at(x: number, y: number): Pot | null { let best: Pot | null = null, d = 1e9; for (const p of this.pots) { const w = Math.max(58, 62 * p.s), h = JH * p.s; if (Math.abs(x - p.x) < w && y > p.y - 34 && y < p.y + h + 14) { const e = Math.abs(x - p.x); if (e < d) { d = e; best = p; } } } return best; }
  private pointer(): void {
    const { ctx } = this, q = ctx.input.pointer;
    if (q.pressed) {
      const b = this.bags.find((o) => Math.abs(q.x - o.x) < 64 && q.y < -452 && q.y > -640), p = this.at(q.x, q.y);
      if (Math.hypot(q.x - 276, q.y + 560) < 74) this.grab = { what: 'clock' };
      else if (b) this.grab = { what: 'bag', kind: b.kind, x: q.x, y: q.y, moved: false };
      else if (p) this.grab = { what: 'jar', pot: p, x: q.x, y: q.y, moved: false }; else this.held = null;
    }
    const g = this.grab; if (!g) return;
    if (g.what === 'clock') { if (!q.down) this.grab = null; return; }
    if (!g.moved && Math.hypot(q.x - g.x, q.y - g.y) > 16) { g.moved = true; if (g.what === 'jar') { if (this.k.chapter >= 3 && g.pot.jar && g.pot.no !== 6) { g.pot.held = true; this.showZones(); } } }
    if (g.what === 'jar' && g.pot.held) { g.pot.x = q.x; g.pot.y = q.y - (JH / 2) * g.pot.s; }
    if (q.down) return;
    this.grab = null;
    if (g.what === 'bag') { if (g.moved) { const p = this.at(q.x, q.y) ?? this.at(q.x, q.y + 50); if (p) this.feed(p, g.kind); this.held = null; } else { this.held = this.held === g.kind ? null : g.kind; ctx.audio.play('tap', { volume: 0.5 }); } return; }
    if (g.pot.held) { g.pot.held = false; for (const z of this.zones) z.kill(); this.zones = []; const to: Place = q.y > 70 ? 'sill' : q.y < -236 && q.x > 30 ? 'stove' : 'table'; this.move(g.pot, to); return; }
    this.sel = this.pots.indexOf(g.pot);
    if (this.held) { this.feed(g.pot, this.held); this.held = null; } else this.bake(g.pot);
  }
  private showZones(): void { this.zones = [sk.panel({ x: -174, y: 184, width: 350, height: 210, style: 'zone', layer: -5 }), sk.panel({ x: 0, y: -92, width: 700, height: 216, style: 'zone', layer: -5 }), sk.panel({ x: 196, y: -376, width: 316, height: 232, style: 'zone', layer: -5 })]; }
  private keys(): void {
    const { input } = this.ctx, v = input.stick('move'); let sx = 0, sy = 0;
    if (Math.hypot(v.x, v.y) < 0.4) this.stickHeld = false; else if (!this.stickHeld) { this.stickHeld = true; if (Math.abs(v.x) >= Math.abs(v.y)) sx = Math.sign(v.x); else sy = Math.sign(v.y); }
    if (this.tray >= 0) {
      if (sx) { this.tray = (this.tray + sx + 4) % 4; this.ctx.audio.play('tap', { volume: 0.4 }); }
      if (input.pressed('bake') || input.pressed('go')) { const p = this.pots[this.sel]; if (p) this.feed(p, KINDS[this.tray]); this.tray = -1; } else if (input.pressed('back') || input.pressed('tray')) this.tray = -1;
      this.trayMark?.kill(); this.trayMark = this.tray >= 0 ? sk.panel({ x: this.bags[this.tray].x, y: -548, width: 128, height: 166, style: 'pick', layer: 11 }) : null; return;
    }
    const row = [...this.pots].sort((a, b) => rank(a) - rank(b) || a.tx - b.tx), i = Math.max(0, row.indexOf(this.pots[this.sel]));
    if (sx) { this.sel = this.pots.indexOf(row[(i + sx + row.length) % row.length]); this.ctx.audio.play('tap', { volume: 0.4 }); if (!this.m.open) this.info(this.pots[this.sel]); }
    const p = this.pots[Math.min(this.sel, this.pots.length - 1)]; if (!p) return;
    if (sy && p.jar) { const o: Place[] = ['stove', 'table', 'sill'], n = o.indexOf(p.jar.place) + sy; if (o[n]) this.move(p, o[n]); }
    if (input.pressed('go') && this.page) { this.start(); return; }
    if (input.pressed('bake')) this.bake(p); if (input.pressed('tray')) { this.tray = 0; this.ctx.audio.play('tap', { volume: 0.4 }); }
    KINDS.forEach((k, n) => { if (input.pressed('k' + (n + 1))) this.feed(p, k); });
  }
  update(dt: number): void {
    const { ctx, m, lang } = this, { input } = ctx; this.age += dt;
    if (this.done) { this.draw(dt); return; }
    this.pointer(); this.keys();
    // Time: three times as fast while the clock is held, but never past a jar that is about to be ready.
    const near = m.jars.some((j) => { const l = m.left(j); return l !== null && l < m.half(j) + 15 && l > -m.half(j) - 2; }); this.fast = (this.grab?.what === 'clock' || input.down('fast')) && !near && m.open;
    const news = m.tick(Math.min(dt, 0.1) * SPEED * (this.fast ? 3 : 1));
    for (const n of news) {
      const p = this.pots.find((q) => q.no === n.no);
      if (n.what === 'flat') { ctx.audio.play('puff' + ((n.no ?? 0) + 1), { volume: 0.9 }); if (p) p.wob = 0.5; }
      if (n.what === 'in' && p) this.entered(p); if (n.what === 'out' && n.loaf) this.out(n.loaf);
      if (n.what === 'bell') { ctx.audio.play('bell', { volume: 0.7 }); if (this.pots.some((q) => !q.jar)) this.say(say(T.tSpoon, lang), 'spoon', 5); }
      if (n.what === 'last') { ctx.audio.play('bell', { volume: 0.7 }); this.say(say(T.tLast, lang), 'last', 5); }
      if (n.what === 'close') { this.close(); return; }
    }
    if (m.open && this.k.day === 1 && this.k.chapter === 0) this.teach();
    this.nextGuest -= dt; if (m.open && this.nextGuest < 0) { this.nextGuest = 11 + ctx.random.next() * 9; this.visit(null); }
    this.draw(dt); this.scene(dt);
    if (this.warn && this.age > this.warn.till) { this.warn.bg.kill(); this.warn.text.kill(); this.warn = null; }
    // The spoon follows the finger, a little above it.
    const g = this.grab, bag = g?.what === 'bag' ? g.kind : this.held; const demo = this.demo; this.demo = null; this.spoon.visible = this.heap.visible = !!bag || !!demo; if (!bag && demo) { [this.spoon.x, this.spoon.y] = demo; this.heap.x = demo[0] - 30; this.heap.y = demo[1] - 6; this.heap.setImage(pic(ctx, 'heap.w')); }
    if (bag) { const drag = g?.what === 'bag' && g.moved, b = this.bags.find((o) => o.kind === bag)!, x = drag ? input.pointer.x + 24 : b.x + 24, y = drag ? input.pointer.y + 58 : -442 + Math.sin(this.age * 4) * 5; this.spoon.x = x; this.spoon.y = y; this.heap.x = x - 30; this.heap.y = y - 6; this.heap.setImage(pic(ctx, 'heap.' + bag)); }
    for (const b of this.bags) { const s = this.held === b.kind ? 0.9 : 0.82; b.a.scaleX += (s - b.a.scaleX) * 0.3; b.a.scaleY = b.a.scaleX; }
  }
  private teach(): void {
    const { ctx, m, lang } = this, p = this.pots[0], j = p.jar!, l = m.left(j), d = ctx.input.device;
    if (l !== null && l <= m.half(j) + 1 && m.loaves.length === 0 && !m.oven) { if (this.hintFor !== 'flat') this.say(say(T.tFlat, lang), 'flat'); this.point([p.x + 60, p.y + 110]); }
    if (j.own === null && m.time < 520) { if (this.hintFor !== 'feed') { this.say(say(d === 'touch' ? T.tFeed : d === 'pad' ? T.tFeedP : T.tFeedK, lang), 'feed'); this.point([this.bags[0].x, -540]); } }
    const g = m.grown(j); if (j.own !== null && m.loaves.length + (m.oven ? 1 : 0) === 1 && g > 0.08 && g < 0.5 && !this.warn && this.hintFor === '') this.say(say(d === 'touch' ? T.tFast : d === 'pad' ? T.tFastP : T.tFastK, lang), 'fast', 7);
    const h = this.hand; if (h) { this.handAt += 1 / 60; if (this.hintFor === 'feed') { /* rests on the bag, then carries a full scoop up to the jar */ const q = (this.handAt * 0.5) % 1.5, v = Math.max(0, Math.min(1, (q - 0.45) / 0.55)), e = v * v * (3 - 2 * v); h.x = this.bags[0].x + 34 + (p.x - this.bags[0].x) * e; h.y = -570 + (p.y + 570 + 90) * e + (q < 0.45 ? Math.sin(q * 14) * 6 : 0); h.alpha = q > 1.2 ? 1 - (q - 1.2) / 0.3 : 1; if (q > 0.3 && q < 1.2) this.demo = [h.x - 6, h.y + 76]; } else { h.x = p.x + 62; h.y = p.y + 96 + Math.abs(Math.sin(this.handAt * 3.4)) * 16; h.alpha = 1; } }
  }
  private scene(dt: number): void {
    const { m } = this, t = m.time, day = Math.min(1, (t - OPEN) / 170); this.dusk.alpha = 0.6 * (1 - day); this.dawn.alpha = 0.34 * Math.sin(Math.min(1, (t - OPEN) / 210) * Math.PI); this.dim.alpha = 0.16 * (1 - day);
    const h = Math.floor(t / 60), mi = Math.floor(t % 60); this.clockText.setText(`${h}:${String(mi).padStart(2, '0')}`); this.needle.angle = -((t % 60) / 60) * 360; this.clockText.x = -330 + this.clockText.width / 2;
    this.flames.forEach((f, i) => { const s = m.oven ? 0.8 : 0.5; f.scaleY += (s * (0.86 + 0.16 * Math.sin(this.age * (2.3 + i * 0.7) + i * 2)) - f.scaleY) * Math.min(1, dt * 6); f.y = -484 + 65 * f.scaleY; f.scaleX = 0.52 + 0.05 * Math.sin(this.age * 1.7 + i); }); this.glow.alpha = (m.oven ? 0.75 : 0.45) + 0.06 * Math.sin(this.age * 1.9);
    if (this.inside && m.oven) { const q = (t - m.oven.from) / (m.oven.till - m.oven.from); this.inside.scaleX = 0.6 + 0.35 * q; this.inside.scaleY = 0.35 + 0.55 * q; this.inside.y = -462 + 22 * q; }
    for (const a of this.sky) { a.y -= (a.state.v as number) * dt; if (this.m.weather === 'snow') a.x += Math.sin(this.age + (a.state.v as number)) * 0.4; if (a.y < 96) { a.y = 340; a.x = (this.ctx.random.next() - 0.5) * 640; } }
    this.stripAge -= dt; if (this.strip && m.open && this.stripAge < 0) { this.stripAge = 0.25; this.bands(); }
  }
  /** Who will want the oven when: the next two and a half hours. */
  private bands(): void {
    const { ctx, m } = this, s = this.strip!, y = s.bar.y, len = 150, x = (t: number): number => -340 + (Math.max(0, Math.min(len, t)) / len) * 680; for (const a of s.a) a.kill(); s.a = [];
    const box = (a: number, b: number, color: string, h: number, dy: number, layer: number): void => { const p = x(a), q = x(b); if (q - p < 4) return; s.a.push(ctx.world.spawn({ x: (p + q) / 2, y: y + dy, layer, shape: { kind: 'rect', width: q - p, height: h, color, radius: 6 } })); };
    if (m.oven) box(0, m.oven.till - m.time, '#c8674a', 28, 0, 8.1);
    for (const j of m.jars) { const l = m.left(j); if (l === null) continue; const h = m.half(j); if (l + h < 0 || l - h > len) continue; box(l - h, l + h, COLOR[j.no] + 'd0', 28, 0, 8.2 + j.no * 0.01); if (l < len - 6) s.a.push(write(ctx, x(Math.max(5, l)), y + 1, String(j.no + 1), 25, '#fff8e8', 8.4, { outline: { color: '#5a3a26', width: 5 } })); }
    const end = m.lastEntry() - m.time; if (end < len) box(Math.max(0, end), len, '#5a463680', 34, 0, 8.3);
  }
  private close(): void {
    const { m, k, ctx } = this; this.done = true; this.point(null); this.dismiss(); this.unsay();
    const done = m.done() && k.chapter < 12, total = m.total(), gift = done ? m.chapter.gift : 0, earned = m.earned(), worst = [...m.loaves].sort((a, b) => Math.abs(b.miss) - Math.abs(a.miss))[0];
    const missing = done ? null : total < m.chapter.need ? 'points' : k.chapter === 11 && !m.loaves.some((l) => l.no === 6 && l.fire >= 40) ? 'seven' : 'taste';
    k.jars = m.jars.map((j) => ({ no: j.no, mem: [...j.mem], place: j.place })); k.woken = m.woken; k.coins = Math.max(0, k.coins + earned - m.spent + gift); k.record = Math.max(k.record, total); k.note = !done && worst && worst.miss !== 0 ? { no: worst.no, miss: Math.abs(worst.miss) } : null;
    ctx.platform.event('level_end', { chapter: k.chapter + 1, day: k.day, points: total, won: done }); if (k.chapter === 12) ctx.platform.rank.submit(total);
    const shown: Shown = { loaves: m.loaves, best: m.best(), total, chapter: k.chapter, done, earned, spent: m.spent, gift, fresh: this.fresh, missing: k.chapter === 12 ? null : missing, stamp: this.stamp };
    if (done) { k.chapter++; k.fails = 0; if (k.chapter === 10 && !k.woken) k.woken = []; } else k.fails++;
    k.day++; const bag = CHAPTERS[k.chapter]?.weather; k.weather = bag ?? ctx.random.pick(k.chapter >= 9 ? (['sun', 'sun', 'sun', 'rain', 'south', 'snow'] as const) : k.chapter >= 7 ? (['sun', 'sun', 'sun', 'rain', 'south'] as const) : k.chapter >= 5 ? (['sun', 'sun', 'sun', 'rain'] as const) : (['sun'] as const)); store(ctx, k);
    ctx.time.after(1.2, () => this.finish(shown));
  }
}
const COLOR = ['#b98a5a', '#cf5a44', '#7f8f4c', '#6f93b4', '#c08050', '#4f72a4', '#94677c'];
const rank = (p: Pot): number => (p.no === 6 ? 1 : p.jar!.place === 'sill' ? 0 : p.jar!.place === 'table' ? 2 : 3);
export const face = (l: Loaf): number => (l.fire < 40 ? 17 : l.bread < 0 ? 16 : l.bread);
/** A jar that waits for its spoon: a finger of dough at the bottom, sunken. */
const low = (mem: Kind[], no: number): ReturnType<typeof dough> => dough(mem, -1, no * 3 + 1);
