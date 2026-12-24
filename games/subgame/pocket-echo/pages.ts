// Around the nights: the valley with its thirty lamps, the box at the pass, the songbook, own songs, the last morning.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic } from './art';
import { Echo } from './night';
import { NIGHTS, Search, none, sing, type Lines } from './rules';
import { Voices } from './sounds';
import { has, load, nameOf, purse, store } from './state';
import { Page, write } from './ui';
import { things } from './visits';
import { GUESTS, NAMES, SOUND, T, TOOLS, langOf, say } from './words';

export type Go = (what: 'map' | 'tools' | 'book' | 'own' | 'title' | 'name', data?: number) => void;
export const sky = (ctx: Ctx): Actor => ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'valley'), layer: -60 });

/** Thirty lamps along a path that winds up the valley. */
const lampAt = (i: number): [number, number] => { const r = Math.floor(i / 5), c = i % 5, x = (r % 2 ? 4 - c : c) - 2; return [x * 128 + (r % 2 ? 10 : -10), 262 - r * 112 + Math.sin(i * 1.7) * 9]; };
export function map(ctx: Ctx, go: Go, play: (no: number) => void, at: number): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 30).awake(), now = Math.min(29, k.at); let pick = at < 0 ? now : at;
  p.text(0, 590, say(T.map, lang), 46, PAL.cream, { font: 'title' }); p.image(-52, 528, pic(ctx, 'star'), 0.75); p.text(-20, 527, String(purse(k)), 32, PAL.gold, { align: 'left' });
  for (let i = 0; i < 29; i++) { const [ax, ay] = lampAt(i), [bx, by] = lampAt(i + 1), n = 4; for (let j = 1; j < n; j++) p.keep(ctx.world.spawn({ x: ax + ((bx - ax) * j) / n, y: ay + ((by - ay) * j) / n, layer: 30, shape: { kind: 'circle', radius: 3.4, color: i < k.at ? '#ffd98a' : '#4a5ba4' } })); }
  // The chosen night, large.
  const info: { kill(): void }[] = []; const card = (): void => {
    for (const a of info) a.kill(); info.length = 0; const add = <A extends { kill(): void }>(a: A): A => { info.push(a); return p.keep(a); }, y = 418, G = GUESTS[pick];
    add(p.panel(0, y, 676, 148, 'dark')); add(p.text(-312, y + 34, say(T.night, lang, pick + 1), 34, PAL.gold, { font: 'title', align: 'left' })); add(p.text(-312, y - 26, G.who.map((g) => say(g[0], lang)).join(lang === 'en' ? ' & ' : '・'), 27, PAL.cream, { align: 'left', room: 400 }));
    const s = k.stars[pick] ?? 0; for (let i = 0; i < 3; i++) add(p.image(168 + i * 56, y + 34, pic(ctx, i < s ? 'star' : 'star0'), 0.72));
    NIGHTS[pick].songs.forEach((q, r) => q.forEach((t, i) => { if (pick <= k.at) add(p.image(306 - (q.length - 1 - i) * 26, y - 14 - r * 34, pic(ctx, 'tone.' + t), 0.2)); }));
  };
  const lamps: Actor[] = []; for (let i = 0; i < 30; i++) {
    const [x, y] = lampAt(i), open = i <= k.at, lit = !!k.stars[i], a = p.image(x, y, pic(ctx, lit ? 'lamp1' : 'lamp0'), open ? 0.56 : 0.4, 3); if (!open) a.alpha = 0.45; lamps.push(a);
    if (open) { if (i === now && !lit) { const h = p.image(x, y, pic(ctx, 'halo'), 0.9, 1), beat = (): void => { if (h.alive) void h.tween({ alpha: 0.35 }, 0.9).then(() => h.tween({ alpha: 1 }, 0.9)).then(beat); }; beat(); } p.spot(x, y, 104, 98, () => { if (pick === i) { play(i); return; } pick = i; card(); }, a); }
    p.text(x + 26, y - 34, String(i + 1), 24, lit ? '#fff0c4' : '#9fb0ea', { outline: { color: '#141a48', width: 5 } });
  }
  card();
  p.button(0, -446, 380, 92, say(T.start, lang), () => play(pick), 'main', 36);
  const list: [string, string, () => void][] = [['star', say(T.tools, lang), () => go('tools')]]; if (has(k, 'tag') || k.ended) { list.push(['book', say(T.book, lang), () => go('book')]); list.push(['whisper', say(T.own, lang), () => go('own')]); }
  list.forEach(([icon, text, fn], i) => { const w = list.length > 1 ? 216 : 380, x = (i - (list.length - 1) / 2) * 228; p.button(x, -556, w, 76, '', fn, 'side'); p.image(x - w / 2 + 38, -555, pic(ctx, icon), 0.62, 5); p.text(x + 26, -554, text, 26, PAL.cream, { room: w - 86 }); });
  p.back = () => go('title'); p.first(Math.min(k.at, 29) + 1 + 0); p.first(now >= 0 ? Math.min(k.at, 29) + 1 : 0); if (ctx.input.device !== 'touch') p.point(); return p;
}

export function tools(ctx: Ctx, go: Go, focus = -1): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 40).awake(), money = purse(k); p.text(0, 590, say(T.tools, lang), 44, PAL.cream, { font: 'title' }); p.image(-52, 528, pic(ctx, 'star'), 0.75); p.text(-20, 527, String(money), 32, PAL.gold, { align: 'left' });
  // Only what is owned, and the next three, so that the box never looks like a price list.
  const rest = TOOLS.filter((t) => !has(k, t[0])), shown = [...rest.slice(0, 4), ...TOOLS.filter((t) => has(k, t[0]))], tall = Math.min(116, 1010 / shown.length);
  shown.forEach((t, i) => {
    const y = 440 - i * tall, mine = has(k, t[0]), can = money >= t[1]; p.panel(0, y, 684, tall - 10, 'dark'); p.image(-290, y, pic(ctx, t[0]), 0.95, 5); p.text(-238, y + 19, say(t[2], lang), 28, mine ? '#8ff0c0' : PAL.cream, { align: 'left', room: 300 }); p.text(-238, y - 19, say(t[3], lang), 24, '#b4c0ee', { align: 'left', room: 420 });
    if (mine) p.text(276, y, '✓', 38, '#8ff0c0'); else { p.button(262, y, 132, 70, '', () => { const q = load(ctx); if (purse(q) < t[1]) { ctx.audio.play('dull', { volume: 0.6 }); return; } q.tools.push(t[0]); q.spent += t[1]; store(ctx, q); ctx.audio.play('take'); if (t[0] === 'tag') go('name'); else go('tools', i); }, can ? 'main' : 'dull'); p.image(236, y + 1, pic(ctx, can ? 'star' : 'star0'), 0.6, 6); p.text(284, y + 2, String(t[1]), 30, can ? PAL.ink : '#8f9ad4'); }
  });
  p.button(0, -586, 300, 76, say(T.back, lang), () => go('map'), 'side', 30); p.back = () => go('map'); p.first(focus >= 0 ? focus : Math.min(rest.length, 4)); if (ctx.input.device !== 'touch') p.point(); return p;
}
export function naming(ctx: Ctx, go: Go): Page {
  const lang = langOf(ctx), p = new Page(ctx, 40).awake(); const e = p.keep(ctx.world.spawn({ x: 0, y: 230, image: pic(ctx, 'echo.4'), layer: 5 })); e.scaleX = e.scaleY = 0.9; p.text(0, -90, say(T.name, lang), 38, PAL.cream, { font: 'title', room: 640 });
  NAMES.forEach((n, i) => p.button((i % 2 ? 1 : -1) * 160, -210 - Math.floor(i / 2) * 112, 290, 90, say(n, lang), () => { const k = load(ctx); k.name = i; store(ctx, k); ctx.audio.play('right'); go('map'); }, 'main', 34)); p.first(0); if (ctx.input.device !== 'touch') p.point(); return p;
}

// ───────── Songbook: it begins, you go on ─────────

/** Page `n` always holds the same riddle. Later pages use more sounds and longer songs. */
export function riddle(n: number): { w: Lines; song: number[]; sounds: number; given: number } {
  let s = (n + 1) * 7919; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }, sounds = n < 6 ? 3 : n < 16 ? 4 : n < 28 ? 5 : 6, len = Math.min(8, 5 + Math.floor(n / 11));
  for (let q = 0; q < 4000; q++) { const w = none(), many = 4 + Math.floor(n / 7) + Math.floor(next() * 3); for (let i = 0; i < many; i++) { const a = Math.floor(next() * sounds), b = Math.floor(next() * sounds); w[a * 6 + b] = 1 + Math.floor(next() * 9); } const f = Math.floor(next() * sounds), r = sing(w, f, len); if (r.stuck || new Set(r.notes).size < Math.min(3, sounds)) continue; let turns = 0; const seen = new Map<number, number>(); for (let i = 1; i < r.notes.length; i++) { const a = r.notes[i - 1]; if (seen.has(a) && seen.get(a) !== r.notes[i]) turns++; seen.set(a, r.notes[i]); } if (turns < (n < 3 ? 0 : n < 12 ? 1 : 2) && q < 3900) continue; return { w, song: r.notes, sounds, given: 1 }; }
  return { w: none(), song: [0], sounds, given: 1 };
}
export class Book {
  private echo: Echo; private page: Page; private r; private got: number[] = []; private voices: Voices; private slots: Actor[] = []; private over = false; private text: Actor | null = null; private lang; private g: number;
  constructor(private ctx: Ctx, private go: Go, private no: number) {
    const lang = (this.lang = langOf(ctx)), k = load(ctx); this.r = riddle(no); this.voices = new Voices(ctx); this.echo = new Echo(ctx, this.r.sounds); this.echo.show(this.r.w); const p = (this.page = new Page(ctx, 30).awake());
    p.text(0, 588, say(T.named, lang, nameOf(k, lang)), 42, PAL.cream, { font: 'title', room: 620 }); p.text(0, 536, say(T.page, lang, no + 1), 26, '#aab8ea'); this.g = Math.min(118, 690 / this.r.sounds);
    p.panel(0, 440, 660, 104, 'dark'); p.panel(0, 334, 560, 60, 'talk'); this.text = p.text(0, 334, say(T.bookHow, lang), 27, PAL.ink, { room: 530 });
    for (let i = 0; i < this.r.sounds; i++) { const x = (i - (this.r.sounds - 1) / 2) * this.g, a = p.image(x, -386, pic(ctx, 'tone.' + i), Math.min(1, (this.g + 22) / 150), 5); p.spot(x, -386, this.g - 8, 120, () => this.add(i), a); p.text(x, -450, say(SOUND[i], lang), 26, PAL.cream); }
    p.button(0, -570, 300, 78, say(T.back, lang), () => go('map'), 'side', 30); p.back = () => go('map'); if (ctx.input.device !== 'touch') p.point();
    this.got = [this.r.song[0]]; this.draw(); ctx.time.after(0.6, () => { this.voices.echo(this.r.song[0]); this.echo.light(this.r.song[0]); });
  }
  private draw(): void { for (const a of this.slots) a.kill(); const L = this.r.song.length, s = 78; this.slots = this.r.song.map((_, i) => { const x = (i - (L - 1) / 2) * s, t = this.got[i]; if (t === undefined) return this.ctx.world.spawn({ x, y: 440, layer: 36, shape: { kind: 'circle', radius: 11, color: '#4a5594' } }); const a = this.ctx.world.spawn({ x, y: 440, image: pic(this.ctx, 'tone.' + t), layer: 36 }); a.scaleX = a.scaleY = 0.52; return a; }); }
  private add(i: number): void {
    if (this.over) return; const want = this.r.song[this.got.length], from = this.got[this.got.length - 1]; if (i !== want) { this.over = true; this.voices.shout(i); this.ctx.audio.play('odd', { volume: 0.5 }); this.echo.face(2); this.echo.show(this.r.w.map((v) => v), [from * 6 + want, from * 6 + i]); this.text!.setText(say(T.pageNo, this.lang, say(SOUND[want], this.lang))); this.end(false); return; }
    this.got.push(i); this.voices.shout(i); this.echo.light(i, from); this.draw(); let w = [...this.r.w]; for (let q = 1; q < this.got.length; q++) { const e = this.got[q - 1] * 6 + this.got[q]; w = w.map((v, z) => (z === e ? Math.max(0, v - 3) : v)); } this.echo.show(w, [], this.r.w);
    if (this.got.length === this.r.song.length) { this.over = true; const k = load(this.ctx); k.pages = Math.max(k.pages, this.no + 1); store(this.ctx, k); this.echo.face(4); this.ctx.audio.play('right'); this.text!.setText(say(T.pageOk, this.lang)); this.r.song.forEach((t, j) => this.ctx.time.after(0.7 + j * 0.42, () => { this.voices.echo(t); this.echo.light(t, j ? this.r.song[j - 1] : -1); })); this.end(true); }
  }
  private end(ok: boolean): void { this.page.button(-0, -286, 340, 86, say(ok ? T.next : T.again, this.lang), () => this.go('book', ok ? (this.no + 1) % 40 : this.no), 'main', 32); this.page.first(this.page.size - 1); if (this.ctx.input.device !== 'touch') this.page.point(); }
  update(dt: number): void { this.echo.update(dt); this.page.update(dt); for (let i = 0; i < this.r.sounds; i++) if (this.ctx.input.pressed('k' + (i + 1))) this.add(i); }
  kill(): void { this.page.kill(); }
}

// ───────── Own songs ─────────

export class Own {
  private page: Page; private songs: number[][] = [[], []]; private at = 0; private slots: { kill(): void }[] = []; private search: Search | null = null; private n = 1; private text: Actor; private lang; private ready = 0; private voices: Voices; private playing: Page | null = null;
  constructor(private ctx: Ctx, go: Go, private play: (songs: number[][]) => void) {
    const lang = (this.lang = langOf(ctx)), p = (this.page = new Page(ctx, 30).awake()); this.voices = new Voices(ctx); p.text(0, 588, say(T.own, lang), 44, PAL.cream, { font: 'title' }); p.panel(0, 480, 676, 100, 'dark'); p.text(0, 480, say(T.ownHow, lang), 25, '#dbe4ff', { wrap: 640 });
    this.text = p.text(0, -20, '', 32, PAL.gold); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 114, a = p.image(x, -250, pic(ctx, 'tone.' + i), 0.92, 5); p.spot(x, -250, 104, 116, () => this.add(i), a); p.text(x, -314, say(SOUND[i], lang), 26, PAL.cream); }
    p.button(-176, -430, 320, 80, say(T.undo, lang), () => { this.songs[this.at].pop(); this.draw(); }, 'side', 30); p.button(0, -580, 300, 74, say(T.back, lang), () => go('map'), 'side', 30); p.back = () => go('map'); if (ctx.input.device !== 'touch') p.point(); this.draw();
  }
  private add(i: number): void { const s = this.songs[this.at]; if (s.length >= 7) return; s.push(i); this.voices.shout(i); this.draw(); }
  private draw(): void {
    for (const a of this.slots) a.kill(); this.slots = []; const { ctx, lang } = this; const rows = this.songs.map((s, r) => { const y = 330 - r * 150, b = this.page.panel(0, y, 640, 116, r === this.at ? 'lit' : 'dark'); b.onTap(() => { this.at = r; this.draw(); }); this.slots.push(b, write(ctx, -300, y + 38, say(T.first, lang, r + 1), 24, '#aab8ea', 40, { align: 'left' })); s.forEach((t, i) => { const a = ctx.world.spawn({ x: -246 + i * 82, y: y - 8, image: pic(ctx, 'tone.' + t), layer: 41 }); a.scaleX = a.scaleY = 0.5; this.slots.push(a); }); return s; });
    this.ready = 0; this.playing?.kill(); this.playing = null; const list = rows.filter((s) => s.length > 1); this.n = 1; this.search = list.length ? new Search(none(), list, 1, 7, 6, () => ctx.random.next()) : null; this.text.setText(list.length ? say(T.think, lang) : '');
  }
  update(dt: number): void {
    this.page.update(dt); this.playing?.update(dt); for (let i = 0; i < 6; i++) if (this.ctx.input.pressed('k' + (i + 1))) this.add(i); if (this.ctx.input.stick('move').y !== 0 && this.ctx.input.pressed('hear')) { this.at = 1 - this.at; this.draw(); }
    if (!this.search) return; const list = this.songs.filter((s) => s.length > 1);
    if (this.search.go(900)) { this.ready = this.n; this.search = null; this.text.setText(say(T.ownFew, this.lang, this.ready)); const q = (this.playing = new Page(this.ctx, 30).awake()); q.button(176, -430, 320, 80, say(T.ownPlay, this.lang), () => this.play(list), 'main', 32); }
    else if (this.search.tries > 40000) { this.n++; if (this.n > 4) { this.search = null; this.text.setText(say(T.ownNone, this.lang)); } else this.search = new Search(none(), list, this.n, 7, 6, () => this.ctx.random.next()); }
  }
  kill(): void { this.page.kill(); this.playing?.kill(); }
}

// ───────── The last morning ─────────

export class Ending {
  private t = 0; private step = -1; private echo: Echo; private text: Actor | null = null; private page: Page | null = null; private dawn: Actor;
  constructor(private ctx: Ctx, private leave: () => void) { const k = load(ctx); sky(ctx); this.dawn = ctx.world.spawn({ x: 0, y: 0, layer: -50, shape: { kind: 'rect', width: 720, height: 1280, color: '#ff9f7a' } }); this.dawn.alpha = 0; things(ctx, k.at); this.echo = new Echo(ctx, 6); this.echo.show(k.habit[30] ?? none()); for (let i = 0; i < 24; i++) { const a = ctx.world.spawn({ x: -330 + ((i * 137) % 660), y: 250 + ((i * 71) % 150), image: pic(ctx, 'dot1'), layer: -30 }); a.alpha = 0; void ctx.time.wait(0.3 + i * 0.16).then(() => a.tween({ alpha: 1 }, 0.5)); } }
  update(dt: number): void {
    this.t += dt; this.echo.update(dt); this.page?.update(dt); this.dawn.alpha = Math.min(0.34, this.t * 0.014); const { ctx } = this, lang = langOf(ctx), k = load(ctx); if (this.step < 3 && this.t > 1 && (ctx.input.pointer.pressed || ctx.input.pressed('ok') || ctx.input.pressed('shout'))) this.t = Math.max(this.t, [1, 6, 11, 17][Math.min(3, this.step + 1)]);
    const n = this.t < 1 ? -1 : this.t < 6 ? 0 : this.t < 11 ? 1 : this.t < 17 ? 2 : 3; if (n <= this.step) return; this.step = n; this.text?.kill();
    const you = say(SOUND[0], lang), s = [say(T.endA, lang), say(T.endB, lang, nameOf(k, lang)), say(T.endC, lang, you), say(T.first1, lang)][n]; this.text = write(ctx, 0, -420, s, n > 1 ? 46 : 34, PAL.cream, 40, { wrap: 620, font: n > 1 ? 'title' : 'text', outline: { color: '#141a48', width: 7 } });
    if (n === 2) { ctx.audio.play('e0'); this.echo.face(1, 1.4); this.echo.light(0); } if (n === 3) { ctx.audio.play('home'); this.echo.face(4); this.page = new Page(ctx, 50); this.page.button(0, -560, 340, 86, say(T.back, lang), this.leave, 'main', 32); }
  }
}
