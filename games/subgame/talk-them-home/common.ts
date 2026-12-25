// What the scenes share: the look of the stage, what is kept, and how a sailor's answer becomes words.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C } from './art';
import { begin, invent, NIGHTS, type Night, type Plan, type Quirk, type Said, type Ship, type Tool } from './rules';
import { hear, MUSIC } from './sounds';
import { Heap, lengthOf, Stage, type Lang } from './stage';
import { DONE, GUESTS, SAY, say, THING, WHO, WORDS, type Line, type Word } from './words';

export const L = { back: -60, far: -50, air: -20, folk: 10, hud: 60, tip: 120, fly: 200, veil: 300, sheet: 310 };
/** The ordinary foggy nights have this number. */
export const FOG = 14;
export interface Run { n: number; night: Night; /** Nights already spent out there. */ tries: number }
export class Kept { thanks = 0; best: number[] = []; bells: boolean[] = []; tools: Tool[] = []; pieces: number[] = []; faces: number[] = []; fog = 0; plan: { plan: Plan; names: number[]; quirks: Quirk[][] } | null = null; late = 0; lates = 0; at = 0; run: Run | null = null; ended = false; told: string[] = [] }
/** A new evening: the same chart as last time if somebody is still out there. */
export function nightOf(s: Scene, n: number): Run {
  const { kept, ctx } = s, tries = kept.at === n ? kept.late : 0, own = { tools: kept.tools, late: tries }, seed = Math.floor(ctx.random.next() * 1e9); if (n < FOG) return { n: n, night: begin(n, NIGHTS[n], tries, own, seed), tries: tries };
  kept.plan ??= invent(kept.fog, () => ctx.random.next()); return { n: n, night: begin(n, kept.plan.plan, tries, own, seed, kept.plan.names, kept.plan.quirks), tries: tries };
}
export const crewName = (v: Ship, s: Scene): string => s.line(v.who === 'guest' ? GUESTS[v.name] : WHO[v.who][0]);
export const voice = (v: Ship): number => v.who === 'guest' ? 0.75 + (v.name * 5 % 12) * 0.06 : WHO[v.who][1];
/** What comes out of the loudspeaker. */
export function spoken(s: Scene, v: Ship, said: Said, n: number): string {
  const out: string[] = [], up = (t: string): string => t[0].toUpperCase() + t.slice(1); if (said.see) for (const e of said.see) out.push(up(say(SAY.see, s.lang, s.word(e.dir), e.what ? say(SAY.off, s.lang, s.line(THING[e.what]), e.far) : s.line(SAY.none)))); if (said.depth) out.push(s.line(SAY[said.depth])); if (said.bell !== undefined) out.push(s.line(said.bell ? SAY.bell : SAY.noBell)); if (said.go) out.push(s.line(said.go === 'ok' ? DONE[v.who][n % DONE[v.who].length] : SAY[said.go])); if (said.light) out.push(s.line(SAY.light));
  return out.length > 1 && !said.light ? out.join('\n') : out.join(' ');
}

export class Scene extends Stage {
  readonly art: Art; readonly kept: Kept;
  constructor(ctx: Ctx, song: string, back: string = C.back) {
    const art = new Art(ctx);
    super(ctx, { ink: C.cream, soft: C.pale, pale: C.cream, ring: C.amber, plate: (kind, w, h) => art.plate(kind, w, h), body: (lang) => (lang as Lang) === 'zh' ? ['body-zh', 1] : (lang as Lang) === 'ja' ? ['body-ja', 1] : ['body', 0.98], sign: (lang) => (lang as Lang) === 'zh' ? ['sign-zh', 1] : (lang as Lang) === 'ja' ? ['sign-ja', 0.96] : ['sign', 0.96],
      hear: (name) => hear(ctx, name, { volume: name === 'move' ? 0.25 : 0.4 }) });
    Stage.back2 = 'back'; this.art = art; this.box(0, 0, 4000, 4000, back, L.back - 1); this.kept = Object.assign(new Kept(), ctx.save.get<Partial<Kept>>('kept', {})); if (song) this.ctx.audio.music(MUSIC[song], { volume: 0.3, fade: 2 });
  }
  word(w: Word, n: string | number = '', m: string | number = ''): string { return say(WORDS[w], this.lang, n, m); }
  line(l: Line): string { return say(l, this.lang); }
  tag(x: number, y: number, text: string, size: number, layer = L.tip, kind = 'board', wide = 900): Actor[] { const t = this.wrapped(text, size, wide - 50), rows = t.split('\n'), f = this.look.body(this.lang)[1], w = Math.min(wide, Math.max(...rows.map((r) => lengthOf(r, size * f))) + 54), h = rows.length * size * 1.34 + 22; return [this.plate(kind, x, y, w, h, layer), this.text(x, y + 1, t, size, kind === 'tip' || kind === 'main' ? C.ink : C.cream, layer + 1)]; }
  veil(alpha = 0.6): Actor { const v = this.box(0, 0, 2600, 1600, '#030a07', L.veil); v.alpha = alpha; return v; }
  save(): void { this.ctx.save.set('kept', this.kept); }
  tell(id: string): boolean { if (this.kept.told.includes(id)) return false; this.kept.told.push(id); this.save(); return true; }
  warm(names: () => string[]): void { this.each(() => { const n = names().find((v) => !this.art.has(v)); if (n) this.art.part(n, 5); }); }
  /** Time to read; a press goes on at once. */
  read(span: number): Promise<void> { return new Promise((ok) => { let t = 0, on = true; const { input } = this.ctx, end = (): void => { if (on) { on = false; ok(); } }; this.each((dt) => { t += dt; if (t > span || t > 0.4 && (input.pointer.pressed || input.pressed('use'))) end(); }, () => on); }); }
  rest(rows: [Word, string, () => void][]): void {
    if (this.deep) return; this.deep = 1; const h = new Heap(), was = this.onBack, from = this.first, tall = 210 + rows.length * 100; this.ctx.platform.mayLeave(true); h.add(this.veil()); h.add(this.plate('sheet', 0, 0, 640, tall, L.sheet)); h.add(this.sign(0, tall / 2 - 66, this.word('pause'), 44, C.amber, L.sheet + 1)); h.add(this.text(0, 44 - tall / 2, this.word('keep'), 25, C.pale, L.sheet + 1)); const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; this.ctx.platform.mayLeave(false); this.lead(from); }; this.onBack = close;
    rows.forEach(([w, tag, go], i) => { h.add(this.button({ x: 0, y: tall / 2 - 160 - i * 100, w: 470, h: 86, label: this.word(w), size: 32, kind: i ? 'button' : 'main', color: i ? C.cream : C.ink, layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
}
export { Heap };
