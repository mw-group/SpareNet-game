// Bramblepost, what is special about Slatemoor: a flame carried from lamp to lamp drives the fog off, three sluices empty the
// quarry. Also the example of how a land brings rules of its own: see `Rules` in things.ts. Its pictures are in look2.ts.

import { soft } from './land';
import { solidsOf, SPOTS, type Rules, type Spot } from './things';
import type { World } from './world';

export const BOG = { x: 66, z: -12, r: 60 };
/** How thick the fog of the bog would lie here if no lamp burned, 0 to 1. */
const bogAt = (x: number, z: number): number => soft(BOG.r + 14, BOG.r - 12, Math.hypot(x - BOG.x, z - BOG.z));
/** The lamps that have to burn, how long a carried flame lives, and the order of the sluices. */
export const LAMPS = ['lamp-1', 'lamp-2', 'lamp-3', 'lamp-4', 'lamp-5'], FLAME = 22, SLUICES = ['sluice-west', 'sluice-east', 'sluice-mid'];
/** Height of the water once the pump has run. */
const DRY = -8;

/** What changes here from moment to moment: seconds the flame in the hand still lives, the sluices opened so far. */
export interface Moor { flame: number; sluices: string[]; lights: Spot[] | null }
export const moor = (w: World): Moor => w.own as Moor;

/** What the hand would do at a lamp: a key of words.ts. */
const lampOf = (w: World, s: Spot): string => (s.id === 'lamp-0' || w.did(s.id) ? 'lampTake' : moor(w).flame > 0 ? 'lampLight' : 'lampCold');
function lamp(w: World, s: Spot): void {
  const how = lampOf(w, s), o = moor(w);
  if (how === 'lampTake') o.flame = FLAME;
  if (how === 'lampLight') { w.mark(s.id); o.lights = null; o.flame = FLAME; }
  const left = LAMPS.filter((l) => !w.did(l)).length; w.say({ t: 'own', name: how, spot: s, n: left });
  if (!left && !w.did('fog')) { w.mark('fog'); o.flame = 0; w.say({ t: 'opened', id: 'fog' }); }
}
function sluice(w: World, s: Spot): void {
  const o = moor(w); if (s.id !== SLUICES[o.sluices.length]) { o.sluices = []; w.say({ t: 'own', name: 'sluiceWrong' }); return; }
  o.sluices.push(s.id); w.say({ t: 'own', name: 'sluice', spot: s, n: o.sluices.length });
  if (o.sluices.length === 3) { w.mark('drained'); w.appear('drained'); w.say({ t: 'opened', id: 'drained' }); }
}

export const rules: Rules = {
  letters: ['berthe', 'ebba', 'nils', 'orlo'],
  favours: { ebba: 'heart-bog', nils: 'heart-quarry', berthe: 'heart-slates' },
  needs: { 'gate-gorge': 'chest-mine' },
  songs: [['pump', 30, 'ruin'], ['moor', 40, 'village']],
  smith: (w, id) => id === 'berthe' && w.did('drained'),
  goal(w) {
    if (!w.did('met-berthe')) return { key: 'goal-berthe', spot: 'berthe' };
    if (!w.did('met-orlo')) return { key: 'goal-orlo', spot: 'orlo' };
    if (!w.did('fog')) {
      const h = w.hero, far = (id: string): number => { const s = SPOTS.find((q) => q.id === id)!; return Math.hypot(s.x - h.x, s.z - h.z); }, dark = LAMPS.filter((l) => !w.did(l)), lit = ['lamp-0', ...LAMPS.filter((l) => w.did(l))];
      return { key: 'goal-lamps', spot: (moor(w).flame > 0 ? dark : lit).sort((a, b) => far(a) - far(b))[0] };
    }
    if (!w.did('chest-winder')) return { key: 'goal-winder', spot: 'chest-winder' };
    if (!w.did('drained')) return w.deeds.bag.includes('berthe') ? { key: 'goal-letter-berthe', spot: 'berthe' } : { key: 'goal-sluices', spot: SLUICES[moor(w).sluices.length] ?? 'sluice-west' };
    if (!w.did('chest-mine')) return { key: 'goal-mine', spot: 'chest-mine' };
    if (!w.did('gate-gorge')) return { key: 'goal-gorge', spot: 'gate-gorge' };
    return null;
  },
  says(w, id) {
    if (id === 'berthe' && !w.did('met-berthe')) return 'berthe-1';
    if (id === 'orlo' && !w.did('met-orlo')) return 'orlo-1';
    if (w.deeds.bag.includes(id)) return null;
    if (id === 'berthe' && !w.did('letter-berthe')) return 'berthe-2';
    if (id === 'berthe' && !w.did('drained')) return 'berthe-pump';
    if (id === 'orlo') return !w.did('fog') ? 'orlo-2' : w.did('letter-orlo') ? 'orlo-after' : 'orlo-3';
    return null;
  },
  begin(w) {
    w.own = { flame: 0, sluices: [], lights: null } satisfies Moor;
    if (w.did('drained')) w.place.sea = DRY;
    for (const s of SPOTS) if (s.kind === 'lamp' || s.kind === 'sluice') w.place.solids.add(solidsOf('m2-' + s.kind, s.x, w.yOf(s), s.z, s.ry ?? 0));
  },
  step(w, dt) {
    const o = moor(w);
    // The flame dies with time and in the water.
    if (o.flame > 0) { o.flame -= dt; if (w.hero.state === 'swim') o.flame = 0; if (o.flame <= 0) { o.flame = 0; w.say({ t: 'own', name: 'flameOut' }); } }
    if (w.did('drained') && w.place.sea > DRY) w.place.sea = Math.max(DRY, w.place.sea - dt * 1.3);
  },
  struck(w) { const o = moor(w); if (o.flame > 0) o.flame = Math.max(0.01, o.flame - 5); },
  bar: (w) => moor(w).flame / FLAME,
  // The fog is thin round every lamp that burns.
  fog(w, x, z) {
    if (w.did('fog')) return 0;
    let v = bogAt(x, z); if (v <= 0) return 0;
    for (const s of (moor(w).lights ??= SPOTS.filter((q) => q.kind === 'lamp' && (q.id === 'lamp-0' || w.did(q.id))))) v *= 1 - 0.85 * soft(30, 13, Math.hypot(s.x - x, s.z - z));
    return v;
  },
  reach: (w, s) => w.hero.state === 'walk' && (s.kind === 'lamp' || (s.kind === 'sluice' && !w.did('drained') && !moor(w).sluices.includes(s.id) && 3.2)),
  hand: (w, s) => (s.kind === 'lamp' ? lampOf(w, s) : null),
  use(w, s) { if (s.kind === 'lamp') lamp(w, s); else if (s.kind === 'sluice') sluice(w, s); else return false; return true; },
};
