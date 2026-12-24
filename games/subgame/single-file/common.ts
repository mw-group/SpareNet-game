// What all scenes of Single File share: the look of the stage, what is kept, layers, and the people themselves (`Fig`).
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C, roadAt } from './art';
import { FOES, fresh, isAlly, type Id, type Kept } from './rules';
import { hear, MUSIC } from './sounds';
import { clamp, lengthOf, Stage, type Lang } from './stage';
import { say, WORDS, type Line, type Word } from './words';

export const L = { back: -40, behind: -20, foot: -10, fig: 0, badge: 22, arc: 26, mark: 30, talk: 40, hud: 60, shade: 100, sheet: 110, top: 200 };
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('kept', {}) });
export const LANDS = ['foot', 'foot', 'foot', 'mist', 'foot', 'foot', 'mist', 'mist', 'high', 'high', 'high', 'high', 'night', 'night', 'night'];

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string) {
    const art = new Art(ctx);
    super(ctx, {
      ink: C.ink, soft: '#6a5566', pale: C.cream, ring: '#ffffff', plate: (kind, w, h) => art.plate(kind, w, h),
      body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1.04] : ['body', 0.96], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1.05] : ['sign', 1],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.4 : 0.7 }),
    });
    this.art = art; this.kept = load(ctx);
    if (MUSIC[song]) ctx.audio.music(song, { volume: 0.4, fade: 1.2 });
  }
  word(w: Word, n: string | number = ''): string { return say(WORDS[w], this.lang, n); }
  line(l: Line): string { return say(l, this.lang); }
  /** Words on a plate of their own, so that they can be read on any ground. */
  tag(x: number, y: number, text: string, size: number, layer = L.hud, kind = 'note'): Actor[] { const f = this.look.body(this.lang)[1], rows = text.split('\n'), w = Math.min(1250, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 56), h = rows.length * size * 1.32 + 26; return [this.plate(kind, x, y, w, h, layer), this.text(x, y, text, size, kind === 'dark' ? C.cream : C.ink, layer + 1)]; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  /** Paints what will be needed soon, one picture at a time, while nothing else is going on. */
  warm(names: string[]): void {
    let i = 0, rest = 0.4;
    this.each((dt) => { rest -= dt; if (rest > 0) return; while (i < names.length && this.art.has(names[i])) i++; if (i < names.length) { this.art.get(names[i++]); rest = 0.1; } }, () => i < names.length);
  }
}

/** Where the one at place `i` of `n` stands, and how large everybody is. Few people stand wide apart and are larger. */
export function place(i: number, n: number): { x: number; k: number; gap: number } { const gap = Math.min(210, 1048 / Math.max(1, n - 1)); return { x: Math.min(500, (n - 1) * gap / 2 + 24) - i * gap, k: clamp(gap / 146, 0.88, 1.3), gap: gap }; }

const TOPS: Partial<Record<Id, number>> = { carrier: 142, lamp: 152, herb: 150, archer: 154, umbrella: 164, drum: 158, monkey: 140, wall: 160, stone: 94, tit: 102, vine: 142, mist: 136, mud: 122, fish: 112, shade: 138, snow: 154, snake: 140, echo: 136, gate: 150 };
/** One of the queue as he is seen. */
export class Fig {
  x = 0; k = 1; toX = 0; toK = 1; face = 1; off = 0; up = 0; dip = 0; squash = 0; lean = 0; alpha = 1; pull = 0; level = 0; hp = 0; max = 0; again = false; tired = false; still = false; badge = true;
  readonly img: Actor; readonly foot: Actor; private plate: Actor; private num: Actor; private drum: Actor; private nap: Actor; private shown = ''; private born = Math.random() * 6; dead = false;
  readonly big: boolean;
  constructor(readonly s: Scene, readonly key: number, readonly id: Id) {
    const { art } = s, ours = isAlly(id);
    this.big = !ours && !!FOES[id].big;
    this.foot = s.pic(art.get(ours ? 'ours' : 'theirs'), 0, 0, L.foot); this.img = s.pic(art.get(id), 0, 0, L.fig);
    this.plate = s.pic(art.get(ours ? 'hp' : 'hp-cool'), 0, 0, L.badge); this.num = s.sign(0, 0, '', 30, C.ink, L.badge + 1);
    this.drum = s.pic(art.get('twice'), 0, 0, L.badge); this.nap = s.pic(art.get('tired'), 0, 0, L.badge); this.drum.visible = this.nap.visible = false;
    s.each((dt) => this.draw(dt), () => !this.dead);
  }
  get size(): number { return this.k * (this.big ? 0.84 : 1); }
  get y(): number { return roadAt(this.x + this.off) + this.up + this.dip; }
  /** The top of the head. */
  get top(): number { return this.y + (this.big ? 226 : TOPS[this.id] ?? 145) * this.size; }
  jump(x: number, k: number): void { this.x = this.toX = x; this.k = this.toK = k; }
  private draw(dt: number): void {
    const t = this.s.ctx.time.now + this.born, d = this.toX - this.x, go = Math.sign(d) * Math.min(Math.abs(d), Math.max(60, Math.abs(d) * 7) * dt), walk = Math.abs(d) > 3;
    if (!this.still) this.x += go;
    this.k += (this.toK - this.k) * Math.min(1, dt * 6); this.off += (this.pull - this.off) * Math.min(1, dt * 18); this.squash *= Math.max(0, 1 - dt * 7); this.lean *= Math.max(0, 1 - dt * 6);
    const x = this.x + this.off, y = this.y, k = this.size, hop = walk && !this.still ? Math.abs(Math.sin(t * 9)) * 7 : 0, breath = Math.sin(t * 1.8) * 0.012, half = this.big ? 112 : 72, sy = k * (1 + breath - this.squash * 0.22);
    this.img.x = x; this.img.y = y + half * sy + hop; this.img.scaleX = k * this.face * (1 - breath + this.squash * 0.16); this.img.scaleY = sy; this.img.angle = this.lean; this.img.alpha = this.alpha; this.img.layer = L.fig + this.level;
    this.foot.x = x; this.foot.y = y + 1; this.foot.scaleX = this.foot.scaleY = k * (this.big ? 1.5 : 1.05); this.foot.alpha = this.alpha * 0.9;
    const on = this.badge && this.alpha > 0.9, by = y - 33;
    this.plate.visible = this.num.visible = on; this.plate.x = this.num.x = x; this.plate.y = by; this.num.y = by + 1; this.plate.scaleX = this.plate.scaleY = Math.max(1, k);
    if (this.shown !== String(this.hp)) { this.shown = String(this.hp); this.num.setText(this.shown); }
    this.drum.visible = on && this.again; this.drum.x = x + 48; this.drum.y = by; this.nap.visible = on && this.tired; this.nap.x = x - 48; this.nap.y = by;
  }
  kill(): void { if (this.dead) return; this.dead = true; for (const a of [this.img, this.foot, this.plate, this.num, this.drum, this.nap]) a.kill(); }
}
