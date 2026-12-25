// Between two nights: the boiler and its lamps, what coal buys, the morning, and the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { KINDS, behind, pic } from './art';
import { INK, PAL } from './look';
import { EMPTY, LOST, NIGHTS, Night, PRICES, SPARE, WEEKKIT, complete, pay, weekly, type Kit } from './rules';
import { Page, langOf, load, say, store, write, type Line } from './ui';
import { WEEKS } from './weeks';
import { END, MANUAL, NIGHT, T } from './words';

/** mode: the ten nights, the house of the week, the ten nights without a stove. */
export interface Going { mode: 'night' | 'week' | 'dark'; no: number }
export interface Save { night: number; coal: number; kit: Kit; best: number[]; dark: number[]; seen: string[]; way: boolean; open: (Going & { kit: Kit; acts: string[] }) | null; ended: boolean; begun: boolean; week: number; weekBest: number; runs: number }
export const open = (ctx: Ctx): Save => load<Save>(ctx, { night: 0, coal: 0, kit: { ...EMPTY }, best: Array(10).fill(0), dark: Array(10).fill(0), seen: [], way: true, open: null, ended: false, begun: false, week: 0, weekBest: 0, runs: 0 });
export const thisWeek = (): number => Math.floor((Date.now() / 86400000 + 3) / 7);
export const nightOf = (g: Going, kit: Kit): Night => (g.mode === 'week' ? new Night(weekly(WEEKS[thisWeek() % WEEKS.length]), WEEKKIT) : new Night(NIGHTS[g.no], kit, g.mode === 'dark'));
export const nameOf = (g: Going): Line => (g.mode === 'week' ? T.week : NIGHT[g.no].name);
const COUNT = NIGHTS.map((n) => new Night(n, EMPTY).total), sum = (n: number): number => COUNT.slice(0, n).reduce((a, b) => a + b, 0), ALL = sum(10);
/** How many parts were found before this night; decides which picture comes next. */
export const partsAt = (g: Going): number => (g.mode === 'week' ? thisWeek() % KINDS : sum(g.no));

/** The brush letters are only for lines that stay readable in them. */
export const head = (lang: number): { font?: string } => (lang === 2 ? {} : { font: 'title' });

export class Cellar {
  page: Page; private age = 0; private at = 0; private mode: Going['mode'] = 'night'; private lamps: Actor[] = [];
  constructor(private ctx: Ctx, private go: (g: Going | 'title' | 'resume') => void) {
    behind(ctx, 'cellar'); const k = open(ctx), lit = sum(Math.min(10, k.night)); this.at = Math.min(9, k.night); const b = ctx.world.spawn({ x: -390, y: 84, image: pic(ctx, k.ended ? 'boiler.1' : 'boiler.0'), layer: 2 }); b.scaleX = b.scaleY = 0.9; if (k.ended) { const g = ctx.world.spawn({ x: -390, y: 0, image: pic(ctx, 'glow'), layer: 3 }); g.scaleX = g.scaleY = 1.7; const f = ctx.world.spawn({ x: -178, y: -56, image: pic(ctx, 'frost.3'), layer: 4 }); f.scaleX = -1; }
    for (let i = 0; i < ALL; i++) { const a = ctx.world.spawn({ x: -532 + (i % 8) * 40.5, y: 200 - Math.floor(i / 8) * 34, image: pic(ctx, i < lit ? 'lamp.1' : 'lamp.0'), layer: 5 }); a.scaleX = a.scaleY = 0.72; this.lamps.push(a); }
    write(ctx, -390, 240, say(T.lamps, langOf(ctx), lit, ALL), 25, PAL.warm, 6, { outline: { color: '#0a0f18', width: 6 } }); this.page = this.draw(k.open ? 0 : 0); this.page.point();
  }
  private draw(at: number): Page {
    const { ctx } = this, k = open(ctx), lang = langOf(ctx), p = new Page(ctx, 20).awake(); p.back = () => this.go('title'); const g: Going = { mode: this.mode, no: this.at }, week = this.mode === 'week', free = week || (this.mode === 'dark' ? this.at === 0 || k.dark[this.at - 1] > 0 : this.at <= k.night);
    p.panel(228, 90, 760, 396, 'card'); p.image(-36, 178, pic(ctx, `maid.${week ? 0 : NIGHT[this.at].f}`), 0.95, 3); const cont = k.open && !week && k.open.mode === this.mode && k.open.no === this.at;
    p.text(82, 256, week ? '' : say(T.night, lang, this.at + 1), 27, PAL.warm, { align: 'left', room: 230 }); p.text(82, 212, say(nameOf(g), lang), 42, free ? INK : PAL.low, { ...head(lang), align: 'left', room: 500 }); p.text(340, 128, say(week ? T.weekSay : this.mode === 'dark' ? T.darkSay : NIGHT[this.at].say, lang), 26, PAL.pale, { wrap: 500 });
    const n = nightOf(g, k.kit), best = week ? (k.week === thisWeek() ? k.weekBest : 0) : this.mode === 'dark' ? k.dark[this.at] : k.best[this.at]; [['searchIcon', n.total], ['candle', n.candles], ['log', n.wood], ['wait', n.plan.steps]].forEach(([im, v], i) => { p.image(-104 + i * 138, 38, pic(ctx, im as string), 0.72); p.text(-74 + i * 138, 38, String(v), 28, INK, { align: 'left' }); }); if (best) p.text(596, 38, say(T.best, lang, best), 25, PAL.warm, { align: 'right', room: 150 });
    p.button(294, -54, 380, 88, say(cont ? T.resume : T.enter, lang), () => (cont ? this.go('resume') : free ? this.go(g) : this.no(T.locked)), free ? 'main' : 'dull', 36); if (!week) { p.button(30, -54, 96, 88, '◀', () => this.turn(-1), this.at ? 'side' : 'dull', 34); p.button(552, -54, 88, 88, '▶', () => this.turn(1), this.at < 9 ? 'side' : 'dull', 34); }
    if (k.ended) { ([['night', T.boiler], ['dark', T.dark], ['week', T.week]] as [Going['mode'], Line][]).forEach(([m, l], i) => p.button(-484 + i * 256, 324, 244, 58, say(l, lang), () => { this.mode = m; this.again(p.place); }, this.mode === m ? 'on' : 'side', 25)); }
    p.button(556, 324, 150, 58, say(T.back, lang), () => this.go('title'), 'side', 25);
    // What coal buys.
    p.panel(0, -238, 1240, 226, 'card'); p.image(-566, -160, pic(ctx, 'coal'), 0.9); p.text(-528, -160, String(k.coal), 36, INK, { align: 'left' }); if (!k.ended) p.text(596, -158, say(MANUAL[Math.min(9, k.night)], lang), 24, PAL.low, { align: 'right', room: 1000 });
    ([['coat', T.coat, T.coatSay, `man.${Math.min(3, k.kit.coat + 1)}.0`, 0.62], ['candle', T.candles, T.candlesSay, 'candle', 0.95], ['sleeve', T.sleeve, T.sleeveSay, 'sleeve', 0.9], ['wood', T.wood, T.woodSay, 'log', 0.95], ['spare', T.spare, T.spareSay, 'candle', 0.95]] as [keyof typeof PRICES | 'spare', Line, Line, string, number][]).forEach(([id, l, d, im, z], i) => {
      const x = -488 + i * 244, y = -266, spare = id === 'spare', full = spare ? k.kit.spareCandle > 0 : k.kit[id] >= PRICES[id].length, price = spare ? SPARE : PRICES[id][k.kit[id]], shut = spare && !complete(k.kit), can = !full && !shut && k.coal >= price; p.button(x, y, 234, 138, '', () => (shut ? this.no(T.locked) : full ? this.no(T.owned) : can ? this.buy(id, price) : this.no(T.poor)), can ? 'on' : full || shut ? 'dull' : 'side'); const a = p.image(x - 84, y + 14, pic(ctx, shut ? 'lock' : im), z, 5); if (full || shut) a.alpha = 0.6; p.text(x + 26, y + 40, say(l, lang), 26, full || shut ? PAL.low : INK, { room: 150 }); p.text(x + 26, y + 6, full ? say(T.owned, lang) : `${price}`, 28, can ? PAL.warm : PAL.low, { room: 150 }); if (!spare) for (let q = 0; q < PRICES[id].length; q++) { const o = p.image(x - 6 + q * 30, y - 24, pic(ctx, 'dot'), 1.1, 5); o.alpha = q < k.kit[id] ? 1 : 0.25; } p.text(x, y - 48, say(d, lang), 24, PAL.low, { room: 218 });
    }); p.first(at); return p;
  }
  private again(at: number): void { const on = this.page.shown; this.page.kill(); this.page = this.draw(at); if (on) this.page.point(); }
  private turn(d: number): void { const to = this.at + d; if (to < 0 || to > 9) { this.no(T.far); return; } this.at = to; this.again(this.page.place); }
  private buy(id: keyof typeof PRICES | 'spare', price: number): void { const k = open(this.ctx); k.coal -= price; if (id === 'spare') k.kit.spareCandle = 1; else k.kit[id]++; store(this.ctx, k); this.ctx.audio.play('buy', { volume: 0.7 }); this.again(this.page.place); }
  private no(l: Line): void { const c = this.ctx; c.audio.play('no', { volume: 0.5 }); const a = write(c, 228, -108, say(l, langOf(c)), 28, PAL.bad, 60, { outline: { color: '#0a0f18', width: 8 }, room: 700 }); void a.tween({ y: -96 }, 1.6).then(() => a.alive && a.kill()); }
  update(dt: number): void { this.age += dt; this.page.update(dt); }
  kill(): void { this.page.kill(); }
}

/** The morning after: writes down what happened and shows it. */
export function morning(ctx: Ctx, g: Going, n: Night, go: (w: 'again' | 'cellar' | 'end') => void): Page {
  const k = open(ctx), lang = langOf(ctx), won = n.over > 0, warm = Math.round(n.body), fresh = won && g.mode === 'night' && g.no === k.night, got = g.mode === 'week' ? (won ? 20 : LOST) : won ? pay(g.no, n.candles, n.wood) : LOST; k.open = null; k.runs++; k.coal += got; k.kit.spareCandle = 0; let better = false; if (won) { if (g.mode === 'week') { if (k.week !== thisWeek()) { k.week = thisWeek(); k.weekBest = 0; } better = warm > k.weekBest; k.weekBest = Math.max(k.weekBest, warm); } else { const l = g.mode === 'dark' ? k.dark : k.best; better = warm > l[g.no]; l[g.no] = Math.max(l[g.no], warm); } } if (fresh) k.night++; store(ctx, k);
  ctx.platform.event('level_end', { night: g.no + 1, mode: g.mode, won: won ? 1 : 0, steps: n.step, warm }); const last = fresh && k.night === 10 && !k.ended, p = new Page(ctx, 140); p.shade(0.55); p.panel(0, 0, 1000, 560); p.text(0, 216, say(won ? T.won : n.why === 'dawn' ? T.dawn : T.cold, lang), 42, won ? PAL.warm : PAL.cold, { ...head(lang), room: 920 });
  p.image(-380, 44, pic(ctx, won ? `man.${n.kit.coat}.0` : `man.${n.kit.coat}.5`), 1.7); if (!won) p.image(-300, 40, pic(ctx, 'frost.3'), 1.6, 2).scaleX = -1.6; ([[T.left, String(warm), better ? say(T.best, lang, warm) : ''], [T.used, `${n.step}`, `／${n.plan.steps}`], [T.hugs, String(n.touched), '']] as [Line, string, string][]).forEach(([l, v, s], i) => { const x = -120 + i * 230; p.panel(x, 84, 218, 144, 'note', 1); p.text(x, 128, say(l, lang), 24, PAL.low, { room: 200 }); p.text(x, 84, v, 46, i ? INK : PAL.warm); if (s) p.text(x, 38, s, 24, i ? PAL.low : PAL.warm, { room: 200 }); });
  p.image(-200, -52, pic(ctx, 'coal'), 1); p.text(-160, -52, `+${got}`, 40, INK, { align: 'left' }); if (won && g.mode !== 'week') p.text(-40, -52, `14 + 2 × ${g.no} + 3 × ${n.candles} + 2 × ${n.wood}`, 24, PAL.low, { align: 'left', room: 420 }); p.panel(0, -122, 920, 58, 'note', 1); p.text(0, -122, say(won ? MANUAL[Math.min(9, g.no)] : NIGHT[g.no].say, lang), 24, PAL.pale, { room: 890 });
  if (last) p.button(0, -212, 420, 88, say(T.more, lang), () => go('end'), 'main', 36); else { p.button(won ? 210 : -240, -212, 420, 88, say(T.cellar, lang), () => go('cellar'), won ? 'main' : 'side', 32); p.button(won ? -240 : 210, -212, 420, 88, say(T.again, lang), () => go('again'), won ? 'side' : 'main', 32); } if (!last) p.first(won ? 0 : 1); p.point(); return p;
}

export class Ending {
  private at = -1; private page: Page; private things: Actor[] = []; private glow: Actor; private boiler: Actor; private frost: Actor; private age = 0; private walk: [number, number] | null = null; private seat = false; private maid: Actor | null = null; private chair: Actor | null = null;
  constructor(private ctx: Ctx, private done: () => void) { behind(ctx, 'cellar'); this.boiler = ctx.world.spawn({ x: 150, y: 60, image: pic(ctx, 'boiler.1'), layer: 2 }); this.glow = ctx.world.spawn({ x: 150, y: 20, image: pic(ctx, 'glow'), layer: 3 }); this.glow.alpha = 0; this.glow.scaleX = this.glow.scaleY = 2.6; this.frost = ctx.world.spawn({ x: -760, y: -120, image: pic(ctx, 'frost.0'), layer: 6 }); this.frost.scaleX = this.frost.scaleY = 1.5; const m = ctx.world.spawn({ x: 470, y: -128, image: pic(ctx, 'man.3.0'), layer: 6 }); m.scaleX = -1.5; m.scaleY = 1.5; this.things.push(m); this.page = new Page(ctx, 100); void this.boiler; this.next(); }
  private next(): void {
    const { ctx } = this, lang = langOf(ctx); this.at++; this.page.kill(); this.maid?.kill(); this.maid = null; if (this.at >= END.length) { const k = open(ctx); k.ended = true; store(ctx, k); this.done(); return; } const [w, l, f] = END[this.at];
    if (this.at === 0) { ctx.audio.play('light', { volume: 0.8 }); void this.glow.tween({ alpha: 1 }, 2.5); } if (this.at === 1) { this.walk = [-180, -120]; ctx.audio.play('frost', { volume: 0.5 }); } if (this.at === 2) { this.walk = [-120, -120]; this.seat = true; ctx.audio.play('creak', { volume: 0.5 }); } if (w === 'maid') { this.maid = ctx.world.spawn({ x: -470, y: 120, image: pic(ctx, `maid.${f}`), layer: 40 }); this.maid.scaleX = this.maid.scaleY = 1.3; } if (this.at === 5) { for (const a of [...this.things, this.frost]) void a.tween({ alpha: 0 }, 1.2); this.chair = ctx.world.spawn({ x: -190, y: -110, image: pic(ctx, 'chair'), layer: 6 }); this.chair.alpha = 0; this.chair.scaleX = this.chair.scaleY = 1.25; void this.chair.tween({ alpha: 1 }, 1.6); ctx.audio.play('end', { volume: 0.7 }); }
    const p = (this.page = new Page(ctx, 100)), big = this.at === 5; p.panel(0, -288, 1200, 124, 'card'); p.text(-90, -286, say(l, lang), big ? 44 : 29, big ? PAL.warm : INK, big ? { ...head(lang), room: 940 } : { wrap: 930 }); p.button(490, -288, 180, 82, say(T.more, lang), () => this.next(), 'main', 30); p.point();
  }
  update(dt: number): void { this.age += dt; this.page.update(dt); const f = this.frost; let q = 0; if (this.walk) { const dx = this.walk[0] - f.x; if (Math.abs(dx) > 4) { f.x += Math.sign(dx) * dt * 170; q = 1 + (Math.floor(this.age * 5) % 2); } else q = this.seat ? 3 : 0; } if (f.state.q !== q) { f.state.q = q; f.setImage(pic(this.ctx, `frost.${q}`)); } if (this.at > 0) this.glow.alpha = 0.92 + Math.sin(this.age * 2) * 0.05; }
  kill(): void { this.page.kill(); }
}
