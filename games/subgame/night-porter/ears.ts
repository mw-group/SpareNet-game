// Seven Keys Till Dawn, what is heard: which sound belongs to what happens, and what goes on by itself. The sounds are
// listed in sounds.ts. Everything uncanny is quiet and begins softly; the volumes were set so that nothing jumps out.

import type { Ctx, Loop } from '../../../engine/api/core';
import { ROOMS } from './plan';
import type { Event, World } from './rules';
import { SPOTS, type Spot } from './spots';

/** Sounds that exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'step-carpet': 5, 'step-wood': 5, 'step-tile': 4, 'door-open': 2, 'door-shut': 2, wood: 2, knock: 2, creak: 4, piano: 2 };

/** Which sound the hand makes. */
const HAND: Record<string, string> = { nightlamp: 'switch', lamp: 'switch', sconce: 'switch', radio: 'switch', bed: 'cloth', hat: 'cloth', wardrobe: 'wood', mirror: 'wood', window: 'wood', seat: 'wood', chair: 'wood', art: 'wood', trunk: 'wood', piano: 'wood', bolt: 'bolt', clock: 'clock' };
const ANSWER: Record<string, string> = { knock: 'knock', shoes: 'cloth', phone: 'line', ball: 'ball', blank: 'wood', laid: 'wood', name: 'page', guest: 'guest' };
/** What goes on in a place while something is in a certain state. */
type Going = { name: string; spot: Spot; when: string; volume: number; far: number };
function goingOn(): Going[] {
  const list: Going[] = [];
  for (const s of SPOTS) {
    if (s.kind === 'fire') list.push({ name: 'hearth', spot: s, when: 'on', volume: 0.34, far: 8 });
    if (s.kind === 'clock') list.push({ name: 'ticks', spot: s, when: 'runs', volume: 0.26, far: 9 });
    if (s.kind === 'radio') list.push({ name: 'radio', spot: s, when: 'on', volume: 0.4, far: 16 });
    if (s.kind === 'window') list.push({ name: 'wind', spot: s, when: 'open', volume: 0.42, far: 11 });
  }
  return list;
}

export class Ears {
  private ctx: Ctx;
  private world: World;
  private last: Record<string, number> = {};
  private loops = new Map<string, Loop>();
  private walked = 0;
  private creak = 14;
  private calls = 3;
  private piano = 20;
  private music = '';
  private going = goingOn();

  constructor(ctx: Ctx, world: World) { this.ctx = ctx; this.world = world; }

  /** Plays a sound; one with variants is never the same twice in a row. */
  play(name: string, volume: number, vary = 0.03): void {
    const n = SEVERAL[name], rnd = this.ctx.random;
    if (n) {
      const step = n > 2 ? 1 + Math.floor(rnd.range(0, n - 1.001)) : 1;
      this.last[name] = ((this.last[name] ?? 0) + step) % n;
      name += this.last[name] + 1;
    }
    this.ctx.audio.play(name, { volume: Math.min(1, volume), rate: rnd.range(1 - vary, 1 + vary) });
  }
  /** How loud something is from where the porter stands: quieter far away, and more so behind walls and doors. */
  private loud(x: number, z: number, far: number): number {
    const { s } = this.world, d = Math.hypot(x - s.x, z - s.z), k = Math.max(0, 1 - d / far);
    return k * k * (d < 2 || this.world.sees(s.x, s.z, x, z) ? 1 : 0.4);
  }
  private at(name: string, s: { x: number; z: number }, volume: number, far = 16): void { const v = volume * this.loud(s.x, s.z, far); if (v > 0.012) this.play(name, v); }

  hear(e: Event): void {
    switch (e.t) {
      case 'do': {
        const k = e.spot.kind;
        this.play(k === 'fire' ? (e.to === 'on' ? 'fire' : 'blow') : k === 'candle' ? (e.to === 'on' ? 'switch' : 'blow') : HAND[k] ?? 'wood', 0.5);
        break;
      }
      case 'right': this.play('right', 0.3, 0); break;
      case 'door': { const d = SPOTS.find((s) => s.id === e.id)!; this.at(e.open ? 'door-open' : 'door-shut', d, 0.55, 14); break; }
      case 'answer': if (e.good) this.play(ANSWER[e.spot.kind], 0.5, 0); else this.play('wrong', 0.5, 0); break;
      case 'nothome': this.play('wood', 0.3); break;
      case 'found': this.play('find', 0.5, 0); break;
      case 'home': this.play('home', 0.55, 0); break;
      case 'ride': this.play('gate', 0.4); this.ctx.time.after(0.6, () => this.play('lift', 0.45, 0)); break;
      case 'arrive': this.play('gate', 0.4); break;
      case 'hour': this.play('chime', 0.5, 0); break;
    }
  }

  /** What is heard in a place, steps, and the house itself. */
  update(dt: number, walking: number, run: boolean): void {
    const w = this.world, { s } = w, rnd = this.ctx.random;
    this.walked += walking > 0.2 ? dt * (run ? 2.7 : 1.75) : 0;
    if (this.walked >= 1) {
      this.walked -= 1;
      const floor = ROOMS[w.room]?.floor;
      this.play(floor === 't-tile' ? 'step-tile' : floor === 't-carpet' || floor === 't-red' ? 'step-carpet' : 'step-wood', run ? 0.34 : 0.24, 0.05);
    }
    // The loudest of each kind goes on as long as one is near enough.
    const best: Record<string, number> = {};
    for (const g of this.going) if (w.state(g.spot) === g.when) best[g.name] = Math.max(best[g.name] ?? 0, g.volume * this.loud(g.spot.x, g.spot.z, g.far));
    for (const name of ['hearth', 'ticks', 'radio', 'wind']) {
      const v = best[name] ?? 0, now = this.loops.get(name);
      if (v > 0.012 && !now) this.loops.set(name, this.ctx.audio.loop(name, { volume: 0.01 }));
      else if (now) { now.volume += (v - now.volume) * Math.min(1, dt * 3); if (v <= 0.012 && now.volume < 0.02) { now.stop(0.4); this.loops.delete(name); } }
    }
    this.creak -= dt;
    if (this.creak < 0) { this.creak = rnd.range(26, 60) * (s.unrest > 3 ? 0.6 : 1); this.play('creak', 0.2); }
    // Somebody knocks, the telephone rings, again and again until one comes.
    this.calls -= dt;
    if (this.calls < 0) {
      this.calls = 6.5;
      for (const sp of w.left) if (sp.kind === 'knock') this.at('knock', sp, 0.7, 15); else if (sp.kind === 'phone' && w.storey === 0) this.at('phone', sp, 0.6, 22);
    }
    this.piano -= dt;
    if (this.piano < 0) { this.piano = rnd.range(16, 30); const p = SPOTS.find((q) => q.kind === 'piano')!; if (w.state(p) === 'open' && w.storey === 0 && w.room !== 'D') this.at('piano', p, 0.8, 26); }
    const near = w.left.some((q) => q.kind === 'guest' && q.room === w.room) || (!!w.walker && w.walker.spot.room === w.room);
    this.tune(near ? 'near' : 'house');
  }
  tune(name: string): void { if (this.music === name) return; this.music = name; this.ctx.audio.music(name, { volume: name === 'house' ? 0.3 : 0.38, fade: 2.5 }); }
}
