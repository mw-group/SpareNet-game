// Puts the parts together: the ground of 06, the fight of 01, the foes of 02, the gear of 05, handed to the world.
// The game and the checks both use it, so that a check plays the very same rules.

import { Above } from './fight/above';
import * as fight from './fight/index';
import { Pack } from './foes/pack';
import type { Sort } from './foes/types';
import * as gear from './gear/gear';
import { Land } from './map/ground';
import type { Deeds, Field } from './types';
import type { Parts } from './world';

/** What the platform hands over: content/gear.ts, blows.ts and foes.ts. */
export interface Tables { foes: Record<string, Sort>; gear: gear.GearTables; blows: gear.BlowTables }

export function parts(t: Tables): Parts {
  gear.learn(t.gear, t.blows); fight.prepare(t.blows.common);
  // The foes draw from the same row of numbers as the world.
  let field: Field | null = null;
  const pack = new Pack(t.foes, () => field?.rnd() ?? 0.5);
  const above = new Above();
  /** What he holds is still hot from the lamp. */
  const hot = (f: Field, d: Deeds): boolean => { const w = t.gear.weapons[d.worn.right ?? '']; return !!w?.hot && f.rested !== undefined && f.now - f.rested < w.hot.stays; };
  const grade = { light: 0, even: 1, heavy: 2, pressed: 3 } as const;
  /** The beam star hangs on him: what he lays down is heard, and they come to look. */
  let star = false; const starred = (d: Deeds): void => { star = Object.values(d.worn).includes('beam-star'); };
  return {
    ground: (areas) => new Land(areas),
    hot, keeps: gear.keeps, flask: { of: gear.flask, given: gear.givenFlask, better: gear.better, holds: (d) => gear.build(d).drinks },
    hero: (d) => { starred(d); return fight.heroBody(gear.build(d)); },
    refit: (f, d, full) => { starred(d); fight.refit(f.hero, gear.build(d, hot(f, d))); if (!full) return; const back = fight.refund(f.hero); fight.refresh(f.hero); if (back) f.weight += back; },
    foe: (sort) => fight.foeBody(sort, t.foes[sort]),
    moves: (sort) => Object.keys(t.foes[sort].moves),
    worth: (sort) => t.foes[sort].weight,
    think: (f, dt) => { field = f; return pack.step(dt, f.hero, f.foes, f); },
    forget: (ids) => (ids ? pack.forget(ids) : pack.reset()),
    awake: (b) => pack.awake(b.id), rouse: (b) => pack.wake(b.id), phase: (b) => pack.phase(b.id), shed: (b) => pack.shed(b.id),
    heroStep: fight.heroStep, foeStep: fight.foeStep, heroFalls: fight.heroFalls, land: fight.land, yields: (f) => { if (star && f.heap) pack.hear(f.heap, null, true); fight.yields(f); }, dries: fight.dries, blowsOf: fight.blowsOf, lain: fight.lain, muffled: fight.muffled, ears: fight.ears, lumps: fight.lumps, post: fight.post, rope: fight.rope, ties: () => (field ? fight.ties(field) : []), large: fight.large, sunk: fight.sunk, gathers: (b) => !!t.foes[b.sort]?.bears, fallen: fight.fallen, turnBy: fight.turnBy,
    fly: (f, dt) => { for (const d of fight.fly(f, dt)) { if (fight.soft(d.what)) continue; pack.hear(d.at, d.who); f.tell({ t: 'lead-fell', at: d.at }); } }, flying: () => (field ? fight.flying(field.hero) : []), pads: () => (field ? fight.pads(field.hero) : []), pools: (h) => fight.pools(h), nails: (h) => fight.nails(h), stuckIn: fight.stuckIn, repay: fight.repay, owed: fight.owed, ladleful: fight.ladleful, printed: fight.printed,
    above: (f, falls, dt) => above.step(f, falls, dt).map((at) => { pack.hear(at, null); return { at, r: falls.find((q) => q.at[0] === at.x && q.at[2] === at.z)!.r }; }),
    soon: (now) => above.soon(now), clear: () => above.forget(),
    leave: gear.leave, loud: gear.loudness,
    grade: (d, more) => grade[gear.tierAt((gear.wornWeight(d) + d.weight + more) / gear.bears(d)).id],
  };
}
