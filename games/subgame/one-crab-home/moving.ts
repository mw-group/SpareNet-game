// Between two homes: what comes along, the bare run over the beach, and who moves in behind him.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, pic, room, sizeOf } from './art';
import { Board, type Loose } from './board';
import { INK, TINT } from './look';
import { SHELLS, bedPlace, thing, total, type Put } from './rules';
import { keep, move, open, type Kept, type Tenant } from './state';
import { Page, langOf, say, sk, write, type Lang } from './ui';
import { GOODS, HOMES, KINDS, MANNERS, T, TENANTS } from './words';

export const manner = (i: number, t: Tenant, n: number, lang: Lang): string => { const best = [...t.left].sort((a, b) => (thing(b).pts[t.m] ?? 0) - (thing(a).pts[t.m] ?? 0))[0]; const name = best ? say(GOODS[best][0], lang) : ''; return say(MANNERS[t.m][(n + i) % 3], lang, lang === 0 && name ? name[0].toUpperCase() + name.slice(1) : name); };

export class Pack {
  private k: Kept; private lang: Lang; private board: Board; private old: Loose[] = []; private all: Put[]; private head: { kill(): void }[] = []; private note: Actor | null = null; private sheet: Page | null = null; private past: Put[][] = [];
  constructor(private ctx: Ctx, private done: () => void) {
    const k = (this.k = open(ctx)), i = k.home, s = SHELLS[i], n = SHELLS[i + 1], lang = (this.lang = langOf(ctx)), cols = n.grid[0].length, c = Math.min(92, Math.floor(560 / cols), Math.floor(390 / n.grid.length)), c2 = Math.min(74, Math.floor(480 / s.grid[0].length), Math.floor(300 / s.grid.length));
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'beach'), layer: -50 }); ctx.world.spawn({ x: 0, y: 235, image: room(ctx, i + 1, k.painted[i + 1], c), layer: 0 }); const o = ctx.world.spawn({ x: 0, y: -262, image: room(ctx, i, k.painted[i], c2, 'old'), layer: 0 }); o.alpha = 0.92;
    const at = (x: number, y: number): [number, number] => [(x - s.grid[0].length / 2 + 0.5) * c2, -262 - (y - s.grid.length / 2 + 0.5) * c2];
    for (const p of k.all) { if (p.id === 'bed') continue; const [w, h] = sizeOf(p.id), a = p.turn % 2 ? h : w, b = p.turn % 2 ? w : h, [x0, y0] = at(p.x, p.y), [x1, y1] = at(p.x + a - 1, p.y + b - 1); this.old.push({ id: p.id, x: (x0 + x1) / 2, y: (y0 + y1) / 2, scale: c2 / CELL, turn: p.turn, tag: 'old' }); }
    k.mouth.forEach((id, j) => { const [w, h] = sizeOf(id); this.old.push({ id, x: (j - (k.mouth.length - 1) / 2) * 150, y: -486, scale: Math.min(c2 / CELL, 60 / (h * CELL), 140 / (w * CELL)), turn: 0, tag: 'old' }); });
    const bed = bedPlace(n); this.all = [bed];
    this.board = new Board(ctx, n, 0, 235, c, { place: (id, p) => { this.snap(); this.all = [...this.all.filter((q) => q.id !== id), p]; this.show(id); if (thing(id).pts[n.need[0]]) ctx.audio.play('claw', { volume: 0.4 }); }, away: (id, _x, _y, from) => { if (from === 'in' && id !== 'bed') { this.snap(); this.all = this.all.filter((q) => q.id !== id); ctx.audio.play('undo', { volume: 0.5 }); } this.show(); }, tap: (id) => { const p = this.board.any(id); if (p) { this.snap(); this.all.push(p); ctx.audio.play('put' + thing(id).size); this.show(id); } else this.tell(say(T.full, lang)); }, tell: (w) => this.tell(say(w === 'full' ? T.full : T.stuckTurn, lang)) }); this.board.kind = n.need[0]; this.show(); this.tell(say(T.pack, lang)); ctx.audio.play('page', { volume: 0.5 });
  }
  private snap(): void { this.past.push(this.all.map((p) => ({ ...p }))); }
  private tell(text: string): void { this.note?.kill(); this.note = write(this.ctx, 0, -40, text, 29, '#6a4030', 22, { room: 660 }); }
  private back(): void { const q = this.past.pop(); if (!q) { this.ctx.audio.play('no', { volume: 0.4 }); return; } this.all = q; this.ctx.audio.play('undo', { volume: 0.5 }); this.show(); }
  private show(pop = ''): void {
    const { ctx, k, lang } = this, n = SHELLS[k.home + 1], h: { kill(): void }[] = []; for (const a of this.head) a.kill(); this.head = h; this.board.puts = this.all; this.board.loose = this.old.filter((l) => !this.all.some((p) => p.id === l.id)); this.board.draw(pop);
    h.push(sk.panel({ x: 0, y: 566, width: 680, height: 116, style: 'card', layer: 20 }), write(ctx, -316, 590, say(T.newHome, lang, say(HOMES[n.id][0], lang)), 34, INK, 22, { font: 'title', align: 'left', room: 560 })); const m = ctx.world.spawn({ x: -302, y: 540, image: pic(ctx, 'mark' + n.need[0]), layer: 22 }); h.push(m, write(ctx, -276, 541, say(T.need, lang, say(KINDS[n.need[0]], lang), n.need[1]) + (n.empty ? (lang === 0 ? ' ' : lang === 1 ? '' : '，') + say(T.roomLeft, lang, n.empty) : ''), 27, INK, 22, { align: 'left', room: 400 }), write(ctx, 316, 541, `${total(n, this.all, n.need[0])} / ${n.need[1]}`, 36, TINT[n.need[0]], 22, { align: 'right' }), sk.panel({ x: 0, y: -40, width: 690, height: 50, style: 'talk', layer: 21 }));
    this.board.buttonsAre([{ x: 60, y: -572, w: 400, h: 100, label: say(T.off, lang), style: 'main', size: 40, fn: () => this.ask() }, ...(this.past.length ? [{ x: -250, y: -572, w: 160, h: 80, label: say(T.undo, lang), style: 'side', size: 28, fn: () => this.back() }] : [])]); this.board.aim(60, -572);
  }
  private ask(): void {
    const { ctx, lang } = this, left = this.board.loose.map((l) => l.id), p = (this.sheet = new Page(ctx, 100)), rows = Math.ceil(left.length / 5), hgt = 300 + rows * 110; this.board.busy = true; p.shade(0.5); p.panel(0, 0, 650, hgt); p.text(0, hgt / 2 - 70, say(left.length ? T.ask : T.askAll, lang), 34, INK, { font: 'title', wrap: 590 });
    left.forEach((id, j) => { const r = Math.floor(j / 5), n = Math.min(5, left.length - r * 5), [w, h] = sizeOf(id); p.image(((j % 5) - (n - 1) / 2) * 116, hgt / 2 - 170 - r * 110, pic(ctx, id), Math.min(1, 100 / (w * CELL), 92 / (h * CELL))); });
    const no = (): void => { p.kill(); this.sheet = null; ctx.time.after(0.12, () => { this.board.busy = false; }); }; p.button(-150, -hgt / 2 + 78, 250, 90, say(T.no, lang), no, 'side', 30); p.button(140, -hgt / 2 + 78, 310, 96, say(T.yes, lang), () => { move(this.k, this.all); keep(ctx, this.k); this.done(); }, 'main', 34); p.back = no; p.first(1).point();
  }
  update(dt: number): void { if (this.sheet) { this.sheet.update(dt); return; } if (this.ctx.input.pressed('undo') && !this.board.holding) this.back(); this.board.update(dt); }
}

/** Ten seconds without a shell. Then the old one has somebody new in it. */
export class Run {
  private t = 0; private crab: Actor; private step = 0; private things: { a: Actor; v: number; wave: number }[] = []; private foot: Actor | null = null; private gull: Actor | null = null; private part = 0; private page: Page | null = null; private goal: Actor | null = null; private k: Kept; private drum: { stop(): void } | null; private shut: Page; private speed = 1; private stood = false; private stones: Actor[] = []; private print = 0;
  constructor(private ctx: Ctx, private done: () => void) {
    const k = (this.k = open(ctx)), i = k.home - 1, lang = langOf(ctx); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'beach'), layer: -50 }); this.drum = ctx.audio.loop('drum', { volume: 0.6 }) as unknown as { stop(): void }; ctx.audio.play('plop', { volume: 0.6 });
    const old = ctx.world.spawn({ x: -120, y: -40, image: pic(ctx, `out.${i}.${k.painted[i]}`), layer: 9 }); old.scaleX = old.scaleY = 1.7; this.things.push({ a: old, v: 1, wave: 0 }); this.crab = ctx.world.spawn({ x: -120, y: -40, image: pic(ctx, 'run'), layer: 12 }); this.crab.scaleX = this.crab.scaleY = 0.82 + i * 0.045; ctx.world.spawn({ x: 0, y: -960, image: pic(ctx, 'wave'), layer: 18 });
    for (let n = 0; n < 26; n++) { const a = ctx.world.spawn({ x: -360 + ((n * 137) % 760), y: 600 - ((n * 211) % 1100), layer: 1, shape: { kind: 'circle', radius: 8 + (n % 4) * 4, color: n % 3 ? '#b89a78' : '#8d7a74' } }); a.scaleY = 0.6; this.stones.push(a); }
    for (let n = 0; n < 16; n++) { const j = (n * 7 + i) % 12, a = ctx.world.spawn({ x: 330 + n * 190 + (n % 3) * 60, y: [210, -250, 400, -390][n % 4] - (n % 2) * 24, image: pic(ctx, n % 4 === 3 ? 't4' : n % 4 === 1 ? ['bead', 'cork', 'thimble', 'yarn', 'stamp'][(n + i) % 5] : `out.${j}.-1`), layer: n % 4 === 0 || n % 4 === 2 ? 6 : 14 }); a.scaleX = a.scaleY = n % 4 === 2 ? 0.8 : n % 4 === 0 ? 1.05 : 1.15; this.things.push({ a, v: n % 4 === 3 ? 1.35 : 1, wave: n % 4 === 3 || (n % 4 === 0 && (n + i) % 3 === 0) ? 1 : 0 }); }
    if (i % 3 !== 1) { this.gull = ctx.world.spawn({ x: -700, y: 260, image: pic(ctx, 'gull'), layer: 16 }); this.gull.alpha = 0.35; this.gull.scaleX = this.gull.scaleY = 1.3 + i * 0.05; } if (i % 3 !== 0) this.foot = ctx.world.spawn({ x: 480, y: 1300, image: pic(ctx, 'foot'), layer: 20 }); if (this.foot) this.foot.scaleX = this.foot.scaleY = 2.3;
    this.shut = new Page(ctx, 90).awake(); this.shut.button(0, -580, 300, 66, say(T.skip, lang), () => this.arrive(), 'side', 26);
  }
  update(dt: number): void {
    const { ctx } = this; this.t += dt; if (this.page) { this.page.update(dt); return; } if (this.part === 0) this.shut.update(dt); this.step += dt * 9 * this.speed; const v = 330 * this.speed;
    if (this.part < 2) for (const q of this.things) { if (this.t > 0.7 || q.a !== this.things[0].a) q.a.x -= v * q.v * dt; if (q.wave) q.a.y += Math.sin(this.step * 1.3) * 1.4; }
    if (this.part < 2) { for (const a of this.stones) { a.x -= v * dt; if (a.x < -400) a.x += 800; } if ((this.print += dt * this.speed) > 0.11) { this.print = 0; const a = this.ctx.world.spawn({ x: this.crab.x + 20, y: -40 - 78 * this.crab.scaleY - (Math.floor(this.step) % 2) * 16, layer: 2, shape: { kind: 'circle', radius: 8, color: '#a8875a' } }); a.scaleY = 0.6; a.alpha = 0.6; this.things.push({ a, v: 1, wave: 0 }); } }
    if (this.part < 2) { const f = Math.floor(this.step) % 2; this.crab.setImage(pic(ctx, f ? 'run' : 'run2')); this.crab.y = -40 + Math.abs(Math.sin(this.step * Math.PI)) * 16; this.crab.angle = f ? 4 : -4; this.crab.x += (-60 - this.crab.x) * dt; }
    if (this.gull) { this.gull.x += 260 * dt; this.gull.y -= 40 * dt; if (this.gull.x > -640 && this.gull.x < -632) ctx.audio.play('gull', { volume: 0.4 }); }
    if (this.foot && this.t > 3.6 && this.t < 7.4) { const u = this.t - 3.6; if (u < 0.35) this.foot.y = 1300 - 860 * (u / 0.35) ** 2; else if (!this.stood) { this.stood = true; this.foot.y = 440; ctx.audio.play('step', { volume: 0.7 }); } if (u > 0.4 && u < 1.5) this.speed = u < 1 ? 0.05 : 1.5; if (u >= 1.5 && this.stood) this.speed = 1.25; if (u > 0.35) this.foot.x -= v * dt * (u < 1.5 ? 1 : 1.5); }
    if (this.part === 0 && this.t > 8) this.arrive(); if (this.part === 1 && this.goal) { this.goal.x -= v * dt; if (this.goal.x < 70) this.enter(); }
  }
  private arrive(): void { if (this.part) return; this.part = 1; this.shut.kill(); this.speed = 1.1; const i = this.k.home, g = (this.goal = this.ctx.world.spawn({ x: 560, y: -20, image: pic(this.ctx, `out.${i}.-1`), layer: 13 })); g.scaleX = g.scaleY = 2.1; }
  private enter(): void {
    const { ctx } = this, g = this.goal!, c = this.crab; this.part = 2; this.drum?.stop(); void c.tween({ x: g.x, y: 130 }, 0.28, 'out').then(() => c.tween({ y: -20, scaleX: 0.2, scaleY: 0.2 }, 0.22, 'in')).then(() => { if (!g.alive) return; c.visible = false; ctx.audio.play('plop'); void g.tween({ scaleX: 2.35, scaleY: 1.8 }, 0.1).then(() => g.tween({ scaleX: 2.1, scaleY: 2.1 }, 0.35, 'back')); }); ctx.time.after(1.25, () => this.tenant());
  }
  private tenant(): void {
    const { ctx, k } = this, i = k.home - 1, t = k.tenants[i]!, lang = langOf(ctx), p = (this.page = new Page(ctx, 100)); for (const q of this.things) q.a.kill(); p.shade(0.55); p.panel(0, 10, 640, 800); p.text(0, 350, say(T.moved, lang, say(TENANTS[i][0], lang)), 38, INK, { font: 'title', wrap: 560 }); const s = p.image(-90, 170, pic(ctx, `out.${i}.${k.painted[i]}`), 1.9), a = p.image(420, 130, pic(ctx, 't' + t.m), 1.35 + i * 0.03); void a.tween({ x: 130 }, 0.9, 'out'); void s.tween({ angle: 3 }, 0.4).then(() => { if (s.alive) void s.tween({ angle: 0 }, 0.4, 'back'); });
    p.text(0, -20, say(TENANTS[i][1], lang), 30, INK, { wrap: 550 }); p.text(0, -122, manner(i, t, i, lang), 30, '#a8482c', { wrap: 550 }); if (t.left.length) { p.image(-70, -192, pic(ctx, 'sand'), 1.2); p.text(-30, -192, `+${t.left.length * 3}`, 34, INK, { align: 'left' }); }
    p.button(0, -300, 380, 98, say(HOMES[SHELLS[k.home].id][0], lang), () => this.done(), 'main', 36); p.point(); ctx.audio.play('page', { volume: 0.5 });
  }
  kill(): void { this.page?.kill(); this.drum?.stop(); }
}
