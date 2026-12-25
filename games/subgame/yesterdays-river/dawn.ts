// What only the morning may see: the true water, for the walk over the map after the night is over.
import type { River } from './river';
export const trueFront = (v: River, t: number): number => v.truth(t);
/** How a village stood at hour `t` of the night. */
export function fate(v: River, i: number, t: number): '' | 'safe' | 'wet' | 'field' { const p = v.s.places[i]; if (p.end === 'safe') return t >= p.done ? 'safe' : ''; if (p.end === 'field') return t >= p.done ? 'field' : ''; return p.end === 'wet' && t >= v.s.real[i] ? 'wet' : ''; }
