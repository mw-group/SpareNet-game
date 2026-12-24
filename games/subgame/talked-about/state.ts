// What is remembered: the walk one is on, the doors ever opened, tickets, things from the stall. And the parts every screen draws alike: pillars, wishes of doors.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK } from './art';
import { easeBoth, Sheet, type Stage } from './kit';
import { after, loudest, opens, TOWNS, worth, type Door, type Name } from './rules';
import { hear } from './sounds';
import { FAMES, RUMOURS, say, W } from './words';

/** One walk: what was chosen in each town so far. Names follow from that. */
export interface Walk { picks: { deed: number; teller: number }[]; done: boolean; back: boolean }
export const walkOf = (ctx: Ctx): Walk | null => ctx.save.get<Walk | null>('walk', null);
export const keepWalk = (ctx: Ctx, w: Walk): void => ctx.save.set('walk', w);
export const newWalk = (): Walk => ({ picks: [], done: false, back: false });
/** The name one had on arriving in each town, the first town included. */
export function namesOf(w: Walk): Name[] { const all: Name[] = [[0, 0, 0]]; w.picks.forEach((p, i) => all.push(after(i, all[i], p.deed, p.teller))); return all; }
export const sumOf = (w: Walk): number => namesOf(w).reduce((s, n, i) => s + worth(TOWNS[i], n), 0);

export const doorId = (town: number, d: number): number => (town - 1) * 3 + d;
export const doorsSeen = (ctx: Ctx): number[] => ctx.save.get<number[]>('doors', []);
export const have = (ctx: Ctx): string[] => ctx.save.get<string[]>('have', []);
export const tickets = (ctx: Ctx): number => doorsSeen(ctx).reduce((s, id) => s + (id % 3) + 1, 0) - ctx.save.get<number>('spent', 0);
export const hatOf = (ctx: Ctx): number => ctx.save.get<number>('hat', -1);
export const heroPic = (ctx: Ctx): string => (hatOf(ctx) < 0 ? 'hero' : 'hero' + hatOf(ctx));
/** Whether the player may see the doors of a town in a plan: walked there once, or looks through the telescope. */
export const knows = (ctx: Ctx, town: number): boolean => town <= ctx.save.get<number>('reached', 0) || have(ctx).includes('scope');

export function rumour(n: Name, lang: number): string { const k = loudest(n); return k < 0 ? say(W.nobody, lang) : say(RUMOURS[k][n[k] > 0 ? 0 : 1][Math.abs(n[k]) - 1], lang); }
export function wishText(d: Door, lang: number): string { return d.need.map((v, i) => (v ? say(v > 0 ? W.least : W.most, lang, say(FAMES[i], lang), String(v).replace('-', '\u2212')) : '')).filter(Boolean).join(say(W.and, lang)); }
export function nameText(n: Name, lang: number): string { return n.map((v, i) => say(FAMES[i], lang) + (lang ? '' : ' ') + String(v).replace('-', '\u2212')).join(lang ? '\u3001' : ', '); }
export const into = (s: Stage, sheet: Sheet, fn: () => void): Sheet => { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; };

/** The same, but it goes away with its owner too. */
export const part = (s: Stage, owner: Sheet, fn: () => void): Sheet => { const q = into(s, new Sheet(), fn); owner.actors.push(...q.actors); return q; };

/** A plate with the three pillars. A disc is one step; below the ground the discs are dark. */
export class Pillars {
  private discs: Actor[][] = [[], [], []];
  private ring: Actor | null = null;
  private head: Actor | null = null;
  value: Name;
  constructor(private s: Stage, title: string, n: Name, private x: number, private y: number, private z: number, private k = 1, style = 'card', mark = false) {
    s.plate(style, x, y, 204 * k, 292 * k, z);
    this.rename(title);
    if (mark && loudest(n) >= 0) this.ring = s.plate('pick', x + (loudest(n) - 1) * 62 * k, y - 16 * k, 62 * k, 246 * k, z + 1);
    s.box(x, y - 16 * k, 188 * k, 5, '#8a5a45', z + 1, 2);
    [0, 1, 2].forEach((i) => s.pic('fame' + i, x + (i - 1) * 62 * k, y - 16 * k, z + 4, 0.56 * k));
    this.value = n; n.forEach((v, i) => { for (let j = 0; j < Math.abs(v); j++) this.put(i, j, v > 0); });
  }
  /** What the plate is about. */
  rename(title: string): void { if (this.head?.alive) this.head.kill(); this.head = this.s.text(this.x, this.y + 121 * this.k, title, 24, INK, this.z + 3, { width: 190 * this.k, max: 1 }).actor; }
  private put(i: number, j: number, up: boolean): Actor { const a = this.s.pic((up ? 'disc' : 'sunk') + i, this.x + (i - 1) * 62 * this.k, this.y + (-16 + (up ? 1 : -1) * (35 + j * 27)) * this.k, this.z + 2 + (up ? j : -j) * 0.1, 0.86 * this.k); this.discs[i].push(a); return a; }
  /** Discs are taken off and put on one after the other, so that one can follow what became of the name. */
  async turn(to: Name): Promise<void> {
    if (this.ring?.alive) this.ring.visible = false;
    for (let i = 0; i < 3; i++) {
      let v = this.value[i];
      while (v !== to[i]) {
        const step = Math.sign(to[i] - v), off = Math.abs(v + step) < Math.abs(v);
        if (off) { const a = this.discs[i].pop()!, y = a.y; hear(this.s.ctx, 'disc', { volume: 0.4, rate: 0.8 }); await this.s.run(0.16, (k) => { if (a.alive) { a.y = y + 26 * k; a.alpha = 1 - k; } }); if (a.alive) a.kill(); }
        else { const a = this.put(i, Math.abs(v), v + step > 0), y = a.y, dir = v + step > 0 ? 1 : -1; hear(this.s.ctx, 'disc', { volume: 0.55, rate: 0.95 + Math.abs(v) * 0.12 }); await this.s.run(0.2, (k) => { if (a.alive) { a.y = y + dir * 40 * (1 - easeBoth(k)); a.alpha = k; } }); }
        v += step;
      }
    }
    this.value = to;
  }
}
/** What a door asks for, as little signs: the part and how much. */
export function wishes(s: Stage, d: Door, x: number, y: number, z: number, k = 1): void {
  const list = d.need.map((v, i) => [v, i]).filter(([v]) => v), step = 84 * k;
  list.forEach(([v, i], q) => { const cx = x + (q - (list.length - 1) / 2) * step; s.pic('fame' + i, cx - 20 * k, y, z, 0.54 * k); s.text(cx + 20 * k, y, (v > 0 ? '\u2265' : '\u2264\u2212') + Math.abs(v), 26 * k, INK, z, { width: 80, max: 1 }); });
}
/** A door as a card: the thing behind it, its wish, what it is worth. */
export function doorCard(s: Stage, town: number, d: number, x: number, y: number, z: number, fits: boolean, seen: boolean, w = 220, h = 112): Actor {
  const door = TOWNS[town].doors[d], face = s.plate(fits ? 'fits' : 'card', x, y, w, h, z);
  s.pic('thing' + doorId(town, d), x - w / 2 + 52, y + 21, z + 1, 0.62);
  for (let i = 0; i < door.tickets; i++) s.pic(seen ? 'noTicket' : 'ticket', x + w / 2 - 26 - i * 34, y + 26, z + 1, 0.55);
  if (seen) s.pic('tick', x + w / 2 - 28 - door.tickets * 34, y + 26, z + 1, 0.46);
  wishes(s, door, x, y - 32, z + 1);
  return face;
}
