// The Lost-Property Tower: one floor on the screen, with everything that stands on it.

import type { Actor } from '../../../engine/api/core';
import * as FX from './effects';
import type { Stage } from './kit';
import { BLUE, cellX, cellY, CELL, CREAM, GOLD, GREEN, HIGH, L, RED, SIZES } from './look';
import { type Beast } from './beasts';
import { CELLS, COLS, fight, type Game, TOWER, type What } from './rules';

const KEYS = ['brass', 'green', 'violet'];
/** The picture of a thing; null for bare floor. */
export function pictureOf(w: What, zone = 0): string | null {
  switch (w.kind) {
    case 'floor': return null;
    case 'wall': case 'crack': return 'wall' + (zone + 1);
    case 'key': return 'key-' + KEYS[w.color];
    case 'door': return 'door-' + KEYS[w.color];
    case 'gem': return w.good === 'atk' ? 'gem-red' : 'gem-blue';
    case 'bottle': return w.large ? 'potion-b' : 'potion-s';
    case 'beast': return w.beast.id === 'gloam' ? 'gloam-b' : w.beast.id;
    case 'folk': return w.who === 'linnet' ? 'princess' : w.who;
    case 'sword': return 'sword2'; case 'shield': return 'shield2'; case 'button': return 'button1'; case 'letter': return 'note';
    default: return w.kind;
  }
}
export const flat = (w: What): boolean => /^(wall|crack|door|gate|up|down)$/.test(w.kind);

/** Monsters are taller than their cell and stand with their feet in it. */
const raised = (w: What): number => (w.kind !== 'beast' ? 0 : w.beast.lord ? 36 : 6);

interface Thing { what: What; a: Actor; more: Actor[]; num?: Actor; phase: number; size: number }

export class Board {
  private things = new Map<number, Thing>();
  private ground: Actor[] = [];
  private s: Stage;
  private g: Game;
  private said = new Map<number, string>();
  /** Things in the middle of an own movement are left alone by the breathing. */
  readonly busy = new Set<number>();

  constructor(s: Stage, g: Game) {
    this.s = s; this.g = g;
    // The carved frame is drawn thin, so that the board keeps the whole width of the screen.
    const thin = 2.5, frame = s.skin('frame', 0, 30, 730 * thin, 880 * thin, L.frame);
    frame.scaleX = frame.scaleY = 1 / thin;
    s.fx.emitter(FX.motes, { x: 0, y: 30, rate: 2.2, layer: L.effect });
    s.each(() => this.breathe());
  }

  /** Another state of the climb is shown from now on. */
  swap(g: Game): void { this.g = g; }

  /** Builds the floor the hero is on. */
  show(): void {
    for (const t of this.things.values()) this.drop(t);
    for (const a of this.ground) a.kill();
    this.things.clear(); this.ground = []; this.said.clear(); this.busy.clear();
    const { s, g } = this;
    this.ground.push(s.pic('floor' + (g.zone + 1), 0, 30, L.floor));
    for (let c = 0; c < CELLS; c++) {
      const w = g.here(c);
      // A wall throws a soft shadow on the floor under it.
      if (w.kind !== 'wall' && c >= COLS && /^(wall|crack)$/.test(g.here(c - COLS).kind)) this.ground.push(this.shadow(c));
      this.put(c, w);
    }
    this.numbers();
  }
  private shadow(c: number): Actor { const a = this.s.box(cellX(c), cellY(c) + CELL / 2 - 9, CELL, 18, '#14100e', L.floor + 1); a.alpha = 0.32; return a; }

  private put(c: number, w: What): void {
    const name = pictureOf(w, this.g.zone);
    if (!name) return;
    const { s } = this, x = cellX(c), y = cellY(c), more: Actor[] = [];
    let size = 1;
    if (w.kind === 'beast') size = w.beast.lord ? 1 : 1.13;
    else if (w.kind === 'folk' || w.kind === 'moth' || w.kind === 'lantern') size = 0.98;
    else if (!flat(w)) size = 0.92;
    if (!flat(w)) { const sh = s.dot(x, y - 26, 24, '#120d0b', L.wall + 1); sh.scaleY = 0.34; sh.alpha = 0.34; more.push(sh); }
    // The lord is as wide as two cells and stands a little over its own.
    const a = s.pic(name, x, y + raised(w), flat(w) ? L.wall : w.kind === 'beast' && w.beast.lord ? L.thing + 2 : L.thing, size);
    if (w.kind === 'crack') more.push(s.pic('crack', x, y, L.wall + 1, 0.94));
    this.things.set(c, { what: w, a: a, more: more, phase: c * 1.7, size: 1 });
  }
  private drop(t: Thing): void { t.a.kill(); t.num?.kill(); for (const m of t.more) m.kill(); }

  thing(c: number): Actor | null { return this.things.get(c)?.a ?? null; }

  /** Takes a thing off the board; its actor may go on moving in the hands of the caller. */
  lift(c: number): Actor | null {
    const t = this.things.get(c);
    if (!t) return null;
    this.things.delete(c); this.said.delete(c);
    t.num?.kill(); for (const m of t.more) m.kill();
    if (t.what.kind === 'crack' && c + COLS < CELLS) this.ground.push(this.shadow(c));
    return t.a;
  }

  /** What each monster would cost now, under its feet. */
  numbers(): void {
    const { s, g } = this;
    for (const [c, t] of this.things) {
      if (t.what.kind !== 'beast') continue;
      const [text, color] = cost(g, t.what.beast);
      if (this.said.get(c) === text + color) continue;
      this.said.set(c, text + color);
      t.num?.kill();
      t.num = s.sign(cellX(c), cellY(c) - 27, text, text === '×' ? 38 : text.length > 4 ? 19 : 22, color, L.number);
    }
  }

  private breathe(): void {
    const now = this.s.ctx.time.now;
    for (const [c, t] of this.things) {
      if (flat(t.what) || this.busy.has(c)) continue;
      const w = t.what, lives = w.kind === 'beast' || w.kind === 'folk' || w.kind === 'moth' || w.kind === 'lantern';
      const k = Math.sin(now * (lives ? 1.7 : 1.2) + t.phase), y = cellY(c) + raised(w);
      if (lives) { t.a.scaleY = 1 + 0.032 * k; t.a.scaleX = 1 - 0.018 * k; t.a.y = y + (SIZES[pictureOf(w)!][1] / 2) * 0.032 * k + (w.kind === 'beast' && /^(brolly|kite|flap|quill|mask)$/.test(w.beast.id) ? 3 * k : 0); }
      else t.a.y = y + 2.4 * k + 2;
    }
  }
}

/** The number under a monster and its colour. */
export function cost(g: Game, b: Beast): [string, string] {
  const f = fight(g.s, b, g.s.level);
  if (f.loss === Infinity) return ['×', RED];
  if (f.loss >= g.s.hp) return [String(f.loss), RED];
  return [String(f.loss), f.loss === 0 ? GREEN : f.loss > g.s.hp * 0.4 ? HIGH : f.loss > g.s.hp * 0.15 ? GOLD : CREAM];
}
export const TINTS: Record<string, string> = { 'gem-red': '#ff6a5a', 'gem-blue': BLUE, 'potion-s': '#ff8a7a', 'potion-b': '#7ad0ff', key: GOLD };
export const zoneName = (floor: number): string => 'zone' + TOWER[floor].zone;
