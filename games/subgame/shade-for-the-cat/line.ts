// The washing line: twelve pieces of washing are the twelve days. Below it the neighbours who like dried fish, and the doors
// to the album, the riddles and the endless nap. The page of the riddles is here as well.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { DAYS, PRICES, type Gift } from './days';
import { FIVE } from './five';
import { albumSheet, noteSheet } from './sheets-ui';
import { hear } from './sounds';
import { fiveOpen, isOpen, keep, memory, napOpen, nextDay, price, solved } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

const GIFTS: Gift[] = ['borrow', 'quick', 'rope'];
export class Line {
  private ctx: Ctx;
  private panel!: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  constructor(ctx: Ctx) {
    this.ctx = ctx; prepare(ctx, ['leaves', 'paw', 'paw-light', 'paw-dark', 'paw-off', 'fish', 'neighbour0', 'neighbour1', 'neighbour2']); ctx.world.spawn({ x: 0, y: 0, image: 'leaves', layer: -9 }); for (const y of [236, 66]) ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: 1300, height: 5, color: PAL.ink }, layer: 0 }); ctx.platform.mayLeave(true); this.build(); this.tell();
  }
  private build(first = -1): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), next = nextDay(mem), old = this.panel?.mark ?? -1; this.panel?.close(); const p = (this.panel = new Panel(ctx, 10, first < 0 ? 0.25 : 0));
    p.button(-590, 306, 72, 62, 'side', () => ctx.goto('title'), '←', 34); p.text(0, 308, w.days, 46, { color: PAL.ink, font: 'title', fit: 700 }); p.plate(540, 306, 170, 60, 'strip'); p.picture(500, 306, 'fish', 60, 36); p.text(570, 306, String(mem.fish), 32, { color: '#ffffff' });
    DAYS.forEach((_, i) => {
      const x = -530 + (i % 6) * 212, y = i < 6 ? 178 : 8, open = isOpen(mem, i), name = `wash${i}${open ? '' : '-shut'}`; prepare(ctx, [name]); const parts: Actor[] = [p.picture(x, y, name, 170, 124, 1)]; if (i === next) { p.first = p.buttons.length; const a = parts[0]; a.scaleX = a.scaleY = 1.12; a.y -= 7; }
      const white = open && ![3, 4].includes([0, 1, 2, 3, 4, 5][(i * 5 + (i >> 2)) % 6]); parts.push(p.text(x, y + (open ? 8 : -2), String(i + 1), 40, { color: open ? (white ? '#ffffff' : PAL.ink) : '#7f8fa0', font: 'title' })); if (open) for (let q = 0; q < 3; q++) parts.push(p.picture(x - 32 + q * 32, y - 30, (mem.paws[i] ?? 0) & (1 << q) ? (white ? 'paw-light' : 'paw-dark') : 'paw-off', 26));
      p.spot(x, y, 200, 150, () => (open ? ctx.goto('play', { day: i }) : this.say(w.shut)), parts); p.text(x, y - 76, w.names[i], 23, { color: PAL.ink, fit: 200 });
    });
    GIFTS.forEach((g, i) => {
      const x = -462 + i * 262, cost = price(mem, g), [name, does] = w.gift[g], can = cost !== null && cost <= mem.fish, parts = [p.plate(x, -214, 250, 232, can ? 'chosen' : 'card', 1), p.picture(x - 74, -160, `neighbour${i}`, 86), p.text(x + 42, -142, name, 24, { color: PAL.red, fit: 146 }), p.text(x, -230, does, 22, { color: PAL.ink, width: 226 })];
      for (let q = 0; q < PRICES[g].length; q++) parts.push(p.keep(ctx.world.spawn({ x: x - 16 + q * 24, y: -178, shape: { kind: 'circle', radius: 8, color: q < mem.gifts[g] ? PAL.leaf : '#d9dbe6' }, layer: 15 }))); if (cost === null) parts.push(p.text(x, -300, w.full, 25, { color: PAL.leaf, fit: 220 })); else { parts.push(p.picture(x - 26, -300, 'fish', 50, 30)); parts.push(p.text(x + 26, -300, String(cost), 32, { color: can ? PAL.ink : '#9a9fb5' })); }
      p.spot(x, -214, 250, 232, () => { if (cost === null) return this.say(w.full); if (!can) { hear(ctx, 'tap', { rate: 0.6 }); return this.say(w.poor); } mem.fish -= cost; mem.gifts[g]++; keep(ctx); hear(ctx, 'coin'); this.say(w.gave); this.build(1); }, parts);
    });
    const doors: [string, string, () => void][] = [[w.album, 'calm', () => { this.over = albumSheet(ctx, () => { this.over = null; }); }]]; if (fiveOpen(mem)) doors.push([`${w.five}  ${solved(mem)}/${FIVE.length}`, 'calm', () => ctx.goto('five')]); if (napOpen(mem)) doors.push([mem.nap ? `${w.nap}  ${mem.nap}` : w.nap, 'main', () => ctx.goto('play', { kind: 'nap' })]);
    doors.forEach(([t, k, fn], i) => p.button(464, -138 - i * 86, 320, 72, k, fn, t, 28)); if (doors.length < 3) p.text(464, -138 - doors.length * 86, doors.length < 2 ? w.fiveShut.replace(/^/, `${w.five}: `) : `${w.nap}: ${w.napShut}`, 23, { color: PAL.ink, width: 320 });
    p.back = () => ctx.goto('title'); if (first >= 0) p.mark = old;
  }
  private tell(): void {
    const { ctx } = this, mem = memory(ctx), w = TEXT[langOf(ctx)], show = (key: string, title: string, line: string): void => { mem.told.push(key); keep(ctx); ctx.time.after(0.5, () => { hear(ctx, 'done', { volume: 0.7 }); this.over = noteSheet(ctx, title, line, () => { this.over = null; this.tell(); }); }); };
    if (fiveOpen(mem) && !mem.told.includes('five')) show('five', w.five, w.fiveOpen); else if (napOpen(mem) && !mem.told.includes('end')) show('end', w.endTitle, w.endLine);
  }
  private say(text: string): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 50, 0)), t = p.text(0, -70, text, 30, { color: '#ffffff', fit: 700 }); p.plate(0, -70, t.width + 60, 64, 'strip'); this.ctx.time.after(1.8, () => { if (this.note === p) { p.close(); this.note = null; } }); }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
/** Twenty riddles on paper tags. */
export class FivePage {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.panel = new Panel(ctx, 10, 0.25)); prepare(ctx, ['leaves-pink', 'paw-dark', ...FIVE.flatMap((f) => f.cats.map((c) => `face-${c.name}`))]); ctx.world.spawn({ x: 0, y: 0, image: 'leaves-pink', layer: -9 }); ctx.platform.mayLeave(true);
    p.button(-590, 306, 72, 62, 'side', () => ctx.goto('days'), '←', 34); p.text(0, 300, w.five, 50, { color: PAL.ink, font: 'title', fit: 800 }); p.text(0, 236, solved(mem) === FIVE.length ? w.solvedAll : w.fiveLine, 27, { color: PAL.ink, fit: 1100 }); const next = FIVE.findIndex((_, i) => !mem.five[i]);
    FIVE.forEach((f, i) => { const x = -464 + (i % 5) * 232, y = 136 - Math.floor(i / 5) * 132, done = !!mem.five[i], parts = [p.plate(x, y, 214, 112, i === next ? 'main' : 'tag', 1), p.text(x - 66, y, String(i + 1), 42, { color: i === next ? '#ffffff' : done ? PAL.leaf : PAL.ink, font: 'title' })]; if (i === next) p.first = p.buttons.length; f.cats.forEach((c, k) => parts.push(p.picture(x + (f.cats.length > 1 ? 10 + k * 56 : 38), y + 4, `face-${c.name}`, 56))); if (done) parts.push(p.picture(x + 84, y + 34, 'paw-dark', 30)); p.spot(x, y, 214, 120, () => ctx.goto('play', { five: i }), parts); });
    p.back = () => ctx.goto('days');
  }
  update(dt: number): void { this.panel.update(dt); }
}
