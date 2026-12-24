// What the scenes of the Toll Stair share: the look of the stage, what is kept, and the row of things you know (`Row`).
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { fresh, gives, skill, type Card, type Kept, type SkillId } from './rules';
import { hear, MUSIC } from './sounds';
import { clamp, easeOut, Heap, lengthOf, Stage, type Lang } from './stage';
import { NAMES, say, WORDS, type Line, type Word } from './words';

export const L = { back: -40, door: -20, foe: -10, mark: 10, card: 20, drag: 40, hud: 60, talk: 70, shade: 100, sheet: 110, top: 200 };
/** The middle of the landing where the foes stand, and the field of the cards. */
export const GROUND = 118, FIELD = { x: 0, y: -372, w: 676, h: 476 };
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('kept', {}) });
export const num = (v: number): string => String(v >= 9.95 || Math.abs(v - Math.round(v)) < 0.05 ? Math.round(v) : Math.round(v * 10) / 10);

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, {
      ink: C.ink, soft: C.dim, pale: C.paper, ring: C.red, plate: (kind, w, h) => art.plate(kind, w, h),
      body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : ['body', 0.94], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1] : ['sign', 0.94],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.35 : 0.6 }),
    });
    this.art = art; this.kept = load(ctx);
    if (MUSIC[song]) ctx.audio.music(song, { volume: 0.38, fade: 2 });
  }
  /** The Chinese text font is thin: a line of the same colour gives it the weight of cut lino. */
  override text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return super.text(x, y, text, size, color, layer, this.lang === 'zh' && !o.line ? { ...o, line: color, width: size / 17 } : o); }
  word(w: Word, n: string | number = ''): string { return say(WORDS[w], this.lang, n); }
  line(l: Line): string { return say(l, this.lang); }
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'note', wide = 660): Actor[] {
    const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 50), h = rows.length * size * 1.34 + 26;
    return [this.plate(kind, x, y, w, h, layer), this.text(x, y, t, size, kind === 'dark' || kind === 'main' ? C.paper : C.ink, layer + 1)];
  }
  save(): void { this.ctx.save.set('kept', this.kept); }
  warm(names: string[]): void { let i = 0, rest = 0.3; this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.1; } }, () => i < names.length); }
}

interface Box { x: number; y: number; w: number; h: number }
/** Heavier things take more room. Up to four stand in one or two lines, more in two. */
export function boxes(cards: { w: number }[], f = FIELD): Box[] {
  const n = cards.length, rows: number[][] = [];
  if (n <= 3 && n !== 2) rows.push(cards.map((_, i) => i)); else if (n === 2) rows.push([0, 1]); else { const top = Math.ceil(n / 2); rows.push(cards.slice(0, top).map((_, i) => i), cards.slice(top).map((_, i) => i + top)); }
  const out: Box[] = [], h = f.h / rows.length, least = 104;
  rows.forEach((r, k) => {
    let free = f.w; const all = r.reduce((s, i) => s + Math.sqrt(cards[i].w), 0), ws = r.map((i) => Math.max(least, f.w * Math.sqrt(cards[i].w) / all)), sum = ws.reduce((a, b) => a + b, 0), room = sum - least * r.length || 1; free -= least * r.length;
    let x = f.x - f.w / 2; r.forEach((i, j) => { const w = Math.round((least + (ws[j] - least) * free / room) / 4) * 4; out[i] = { x: x + w / 2, y: f.y + f.h / 2 - h * (k + 0.5), w: w - 8, h: Math.round(h - 10) }; x += w; });
  });
  return out;
}
/** What is written on a card: up to two numbers with their signs. */
export function signs(id: SkillId, g: ReturnType<typeof gives>): [string, string][] {
  const s = skill(id), out: [string, string][] = [];
  if (g.hit) out.push(['g-hit', num(g.hit)]); if (g.all) out.push(['g-all', num(g.all)]); if (g.block) out.push(['g-block', num(g.block)]); if (g.heal) out.push(['g-heal', num(g.heal)]); if (g.less) out.push(['g-less', num(g.less)]); if (g.burn) out.push(['g-burn', num(g.burn)]); if (s.horn) out.push(['g-horn', '1.6']); if (g.thorns) out.push(['g-hit', num(g.thorns)]);
  return out.slice(0, 2);
}

/** One card as it is seen. It is drawn anew when its size, side or numbers change, and moved otherwise. */
export class Leaf {
  box: Box = { x: 0, y: 0, w: 10, h: 10 }; dx = 0; dy = 0; tilt = 0; lift = 0; hidden = false; dim = false; private heap: { a: Actor; x: number; y: number }[] = []; private sig = ''; private flip = 1; dead = false; private x = 0; private y = 0; private fresh = true;
  constructor(readonly s: Scene, readonly id: SkillId) { s.each((dt) => this.draw(dt), () => !this.dead); }
  set(box: Box, card: Card, st: { hp: number; max: number; last: number; horn: boolean }, kind = 'card'): void {
    this.box = box; if (this.fresh) { this.x = box.x; this.y = box.y; this.fresh = false; }
    const all = signs(this.id, gives(st, card)), sig = [box.w, box.h, card.down, kind, card.w, ...all.flat()].join();
    if (sig === this.sig) return;
    const turned = this.sig !== '' && this.sig.split(',')[2] !== String(card.down);
    this.sig = sig; for (const h of this.heap) h.a.kill(); this.heap = [];
    const { s } = this, { w, h } = box, put = (a: Actor, x: number, y: number): Actor => { this.heap.push({ a: a, x: x, y: y }); return a; }, name = s.line(NAMES[this.id]);
    put(s.plate(card.down ? 'back' : kind, 0, 0, w, h, L.card), 0, 0);
    const small = h < 300, f = s.look.sign(s.lang)[1], long = lengthOf(name, f), size = Math.min(small ? 30 : 46, (w - 34) / long);
    put(s.sign(0, 0, name, Math.max(20, size), card.down ? '#a3a5b8' : C.ink, L.card + 2), 0, h / 2 - (small ? 32 : 46));
    if (card.down) { if (turned) this.flip = -1; return; }
    const pic = Math.min(w * 0.72, h * (small ? 0.42 : 0.46), 260); put(s.pic(s.art.get(this.id), 0, 0, L.card + 1, { width: pic, height: pic }), 0, small ? h * 0.07 : h * 0.08);
    const two = all.length === 2, side = two && w > 220, big = Math.min(small ? 34 : 56, (w - 34) / (1 + Math.max(0, ...all.map(([, v]) => lengthOf(v, 1.15)))) / (side ? 1.7 : 1));
    all.forEach(([g, v], i) => { const y = -h / 2 + (small ? 28 : 46) + (two && !side ? (1 - i) * big * 1.05 : 0), x = side ? (i ? w * 0.22 : -w * 0.22) : 0, wide = lengthOf(v, big); put(s.pic(s.art.get(g), 0, 0, L.card + 2, { width: big, height: big }), x - wide / 2 - 4, y); put(s.sign(0, 0, v, big, C.ink, L.card + 2), x + big / 2 + 2, y); });
    if (two && !side) for (const o of this.heap.slice(2, 3)) o.y += h * 0.035;
    if (turned) this.flip = -1;
  }
  get at(): { x: number; y: number } { return { x: this.x + this.dx, y: this.y + this.dy }; }
  private draw(dt: number): void {
    const go = Math.min(1, dt * 12); this.x += (this.box.x - this.x) * go; this.y += (this.box.y - this.y) * go; this.flip = Math.min(1, this.flip + dt * 6);
    const x = this.x + this.dx, y = this.y + this.dy + this.lift, k = Math.max(0.04, Math.abs(easeOut((this.flip + 1) / 2) * 2 - 1)), up = this.dx || this.dy || this.lift ? L.drag - L.card : 0, r = this.tilt * Math.PI / 180, c = Math.cos(r), d = Math.sin(r);
    this.heap.forEach((h, i) => { h.a.x = x + (h.x * c - h.y * d) * k; h.a.y = y + h.x * d + h.y * c; h.a.scaleX = k; h.a.angle = this.tilt; h.a.layer = L.card + up + Math.min(2, i); h.a.visible = !this.hidden; h.a.alpha = this.dim ? 0.22 : 1; });
  }
  kill(): void { this.dead = true; for (const h of this.heap) h.a.kill(); this.heap = []; }
}
export { clamp, Heap };
