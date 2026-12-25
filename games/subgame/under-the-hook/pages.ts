// Title, the choice of the end of the rope, the list of storeys, and the evening the lamp is lit.
import type { Actor, Ctx } from './types';
import { GIFTS, HEIGHTS, prepare, SKY } from './art';
import { pot, STOREYS } from './hook';
import { helpSheet, mini } from './sheets-ui';
import { hear } from './sounds';
import { found, keep, memory, type Role } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const LAMP = -292 + (HEIGHTS[10] + 1.4) * (520 / (HEIGHTS[12] + 2.5)), INK = '#2b2630', lay = (ctx: Ctx, bg: string): void => { ctx.platform.mayLeave(true); ctx.audio.loop('calm', { volume: 0.4 }); ctx.audio.loop('sea', { volume: 0.25 }); if (bg) { prepare(ctx, [bg]); ctx.world.spawn({ x: 0, y: 0, image: bg, size: { width: 1680, height: 960 }, layer: -20 }); } };
const share = (a: [number, number]): string => (a[0] ? `${Math.round((a[1] / a[0]) * 100)}%` : '–');
export class Title {
  private panel: Panel; private over: { update(dt: number): void } | null = null;
  constructor(private ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx), p = (this.panel = new Panel(ctx, 40, 0.2)); lay(ctx, 'poster'); p.text(-110, 236, w.title, lang === 'zh' ? 104 : lang === 'ja' ? 78 : 108, { font: 'title', color: '#fdf8ea', fit: 900, outline: { color: INK, width: 14 } } as never, 6); const l = p.text(-110, 140, w.line, 31, { fit: 840 }); p.plate(-110, 140, l.width + 52, 58, 'slip', 1);
    const go = (): void => { if (m.dark) ctx.goto('light'); else if (!m.role) this.choose(true); else if (m.tower && m.tower.work.storey === 11 && m.tower.work.full.every((f) => f)) ctx.goto('list'); else ctx.goto('site'); }; p.button(0, -290, 400, 114, 'main', go, m.tower ? w.go : w.start, 48); p.button(m.role ? 330 : 350, -290, 220, 96, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 32); if (m.role) p.button(-330, -290, 220, 96, 'side', () => this.choose(false), w.swap, 32); if (m.built) p.button(526, 300, 190, 84, 'side', () => ctx.goto('list'), w.tower, 30);
  }
  /** Up in the cab, down on the load, or one at each end. */
  private choose(go: boolean): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 80, 0.25), done = (): void => { p.close(); this.over = null; }; prepare(ctx, ['cab-lead', 'mate-stand', 'beam', 'rivet-stand']); p.veil('#26385e77'); p.plate(0, 0, 1190, 590, 'sheet'); p.text(0, 250, w.who, 46, { font: 'title', fit: 900 }); (['drive', 'rig', 'duo'] as Role[]).forEach((r, i) => { const x = (i - 1) * 382, b = p.button(x, -8, 366, 346, m.role === r ? 'on' : 'card', () => { m.role = r; keep(ctx); if (go) ctx.goto('site'); else done(); }), pic = (n: string, dx: number, dy: number, W: number, H: number): void => { b.parts.push(p.picture(x + dx, dy, n, W, H)); }; if (r !== 'rig') pic('cab-lead', r === 'duo' ? -70 : 0, 82, 140, 140); if (r !== 'drive') { pic('beam', r === 'duo' ? 80 : 0, 26, 150, 22); pic('mate-stand', r === 'duo' ? 80 : 0, 88, 88, 111); } b.parts.push(p.text(x, -34, w.roles[i][0], 36, { font: 'title', fit: 336 }), p.text(x, -110, w.roles[i][1], 27, { width: 320 })); });
    if (m.count.drive[0] + m.count.rig[0]) p.text(0, 198, w.rate(share(m.count.drive), share(m.count.rig)), 27, { fit: 900, color: '#1f6a73' }); p.button(0, -240, 260, 80, 'side', done, w.back, 32); p.back = done; p.first = Math.max(0, ['drive', 'rig', 'duo'].indexOf(m.role || 'drive')); this.over = p;
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** Every storey with its tea, the yard, and a new tower once the lamp is lit. */
export class List {
  private panel: Panel; private over: Panel | null = null;
  constructor(private ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 40, 0.2)); lay(ctx, 'poster'); prepare(ctx, ['tea', 'lock', ...GIFTS.map((g) => `g-${g}`)]); mini(ctx, 'mini', 250, 480, m.lit ? 12 : m.built, !!m.lit); p.plate(0, 0, 1236, 700, 'sheet'); p.plate(-466, 30, 270, 580, 'view', 1); p.picture(-466, 40, 'mini', 250, 480, 2); p.text(140, 304, w.list, 44, { font: 'title' }); p.text(140, 258, w.listLine, 27, { fit: 880 });
    STOREYS.forEach((_, i) => { const x = -192 + (i % 4) * 222, y = 156 - Math.floor(i / 4) * 146, on = m.best[i] >= 0, full = m.best[i] >= pot(i), b = p.button(x, y, 212, 136, on ? (full ? 'on' : 'card') : 'off', () => { if (!on) { hear(ctx, 'no'); return; } if (!m.role) m.role = 'drive'; ctx.goto('again', { n: i }); }); b.parts.push(p.text(x, y + 40, `${i + 1} ${w.names[i]}`, 27, { fit: 196, color: on ? INK : '#8d8577' })); if (full) b.parts.push(p.picture(x, y - 20, `g-${GIFTS[i]}`, 76)); else if (on) b.parts.push(p.picture(x - 34, y - 20, 'tea', 48, 45), p.text(x + 2, y - 20, `${m.best[i]}/${pot(i)}`, 32, { align: 'left' })); else b.parts.push(p.picture(x, y - 20, 'lock', 44, 47)); });
    const open = m.built >= 9 || !!m.lit, y = -292; p.button(-154, y, 290, 92, open ? 'main' : 'off', () => { if (!open) { hear(ctx, 'no'); return; } ctx.goto('yard'); }, open ? w.yard : w.locked, 34); if (m.lit) p.button(150, y, 290, 92, 'side', () => this.fresh(), w.anew, 32); p.button(m.lit ? 440 : 420, y, 260, 92, 'side', () => ctx.goto('title'), w.out, 32); p.back = (): void => ctx.goto('title'); p.first = p.buttons.length - 1;
  }
  private fresh(): void { const { ctx } = this, w = TEXT[langOf(ctx)], p = new Panel(ctx, 90, 0.25), done = (): void => { p.close(); this.over = null; }; p.veil('#26385e77'); p.plate(0, 0, 800, 360, 'sheet'); p.text(0, 70, w.sure, 32, { width: 700 }); p.button(-180, -96, 320, 96, 'side', done, w.back, 34); p.button(180, -96, 320, 96, 'main', () => { found(ctx); ctx.goto('site'); }, w.yes, 36); p.back = done; this.over = p; }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** Dark. Hold the lever down, wait, and the light goes round. */
export class Light {
  private p: Panel; private t = 0; private pull = 0; private on = 0; private beams: Actor[] = []; private lever: Actor; private far: { a: Actor; x: number }[] = []; private known = new Set<number>(); private said: Actor[] = []; private over: Panel | null = null; private done = false;
  constructor(private ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), W = ctx.world, pic = (image: string, x: number, y: number, width: number, height: number, layer: number): Actor => W.spawn({ x, y, image, size: { width, height }, layer }); ctx.platform.mayLeave(false); ctx.audio.loop('sea', { volume: 0.3 }); prepare(ctx, ['sea-night', 'cloudn', 'lever', 'socket', 'ray', 'lead-stand', 'mate-stand', 'lead-cheer', 'mate-cheer', 'rock']); W.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3400, height: 2400, color: SKY.night }, layer: -20 }); pic('sea-night', 0, -200, 1700, 620, -18); pic('cloudn', -400, 250, 210, 100, -19); pic('cloudn', 420, 290, 160, 76, -19); mini(ctx, 'mini', 300, 560, 12); mini(ctx, 'minilit', 300, 560, 12, true); pic('rock', 60, -392, 1100, 268, -6); this.p = new Panel(ctx, 40, 0.5);
    for (let i = 0; i < Math.min(6, m.lit); i++) { const x = [-520, 520, -330, 380, -600, 610][i]; this.far.push({ a: pic('mini', x, 128, 60, 112, -12), x }); } pic('mini', 0, -20, 300, 560, 0).alpha = 1; for (let i = 0; i < 2; i++) { const b = pic('ray', 0, LAMP, 900, 300, -2); b.visible = false; this.beams.push(b); } pic('lead-stand', -250, -196, 84, 107, 2); pic('mate-stand', -170, -196, 84, 107, 2); this.lever = pic('lever', 250, -208, 60, 240, 2); pic('socket', 250, -220, 100, 60, 2.1); const t = this.p.text(0, 316, w.pull, 34, { fit: 900 }); this.said = [t, this.p.plate(0, 316, t.width + 60, 68, 'note', 1)];
  }
  update(dt: number): void {
    if (this.over) { this.over.update(dt); this.turn(dt); return; } const { ctx } = this, { input } = ctx; this.t += dt; for (const f of input.pointers) { if (f.pressed) this.known.add(f.id); if (!f.down) this.known.delete(f.id); } const hold = this.t > 0.6 && (this.known.size > 0 || input.down('ok') || input.down('x')); if (!this.done) { this.pull = Math.max(0, Math.min(1, this.pull + (hold ? dt / 1.6 : -dt))); this.lever.angle = -this.pull * 50; if (this.pull >= 1) { this.done = true; this.t = 0; hear(ctx, 'lever'); for (const a of this.said) this.p.drop(a); } } else { if (this.t > 2.4 && !this.on) this.light(); this.turn(dt); if (this.on && this.t > 9) this.finish(); }
  }
  private light(): void { const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx); this.on = 0.001; hear(ctx, 'light'); m.lit++; m.dark = false; keep(ctx); ctx.platform.event('light', { towers: m.lit, tides: m.tower?.tides ?? 0 } as never); ctx.world.spawn({ x: 0, y: -20, image: 'minilit', size: { width: 300, height: 560 }, layer: 0.5 }); const t = this.p.text(0, 316, w.pulled, 36); this.said = [t, this.p.plate(0, 316, t.width + 60, 68, 'note', 1)]; }
  /** One turn takes twelve seconds; the ray grows short and long as it comes round. */
  private turn(dt: number): void { if (!this.on) return; this.on += dt; const a = this.on * 0.52, k = Math.min(1, this.on / 2); this.beams.forEach((b, i) => { const c = Math.cos(a + i * Math.PI); b.visible = Math.abs(c) > 0.04; b.scaleX = c * 1.15; b.scaleY = 0.5 + 0.5 * Math.abs(c); b.x = c * 450 * 1.15; b.alpha = 0.62 * k; b.layer = Math.sin(a + i * Math.PI) > 0 ? -2 : -3; }); for (const f of this.far) { const near = this.beams.some((b) => Math.sign(b.scaleX) === Math.sign(f.x) && Math.abs(b.scaleX) > 0.5); f.a.setImage(near ? 'minilit' : 'mini'); } }
  private finish(): void { const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 80, 0.4); ctx.platform.mayLeave(true); for (const a of this.said) this.p.drop(a); p.plate(0, -262, 1180, 176, 'sheet'); p.text(-560, -226, w.lit, 44, { font: 'title', align: 'left', fit: 560 }); p.text(-560, -290, w.litLine(m.tower?.tides ?? 0), 29, { align: 'left', width: 600 }); p.button(168, -262, 250, 100, 'side', () => ctx.goto('list'), w.tower, 34); p.button(440, -262, 250, 100, 'main', () => ctx.goto('yard'), w.yard, 36); p.first = 1; this.over = p; }
}
