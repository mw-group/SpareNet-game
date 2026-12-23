// Bramblepost, what is special about the first valley: who speaks when, whom the letters are for, where the story leads.

import type { Rules } from './things';

const LETTERS = ['tobit', 'runa', 'maren', 'ansgar'];
export const rules: Rules = {
  letters: LETTERS,
  favours: { tobit: 'heart-hill', maren: 'heart-shore', runa: 'heart-wood' },
  needs: { 'gate-north': 'chest-hall' },
  songs: [['sorting', 30, 'ruin'], ['village', 40, 'village']],
  smith: (_w, id) => id === 'hanne',
  goal(w) {
    if (!w.did('odila')) return { key: 'goal-odila', spot: 'odila' };
    if (!w.deeds.horn) return { key: 'goal-horn', spot: 'horn' };
    if (!w.did('door-hall')) return { key: 'goal-bells', spot: 'door-hall' };
    if (!w.did('chest-hall')) return { key: 'goal-hall', spot: 'chest-hall' };
    if (!w.did('gate-north')) return { key: 'goal-gate', spot: 'gate-north' };
    if (!w.deeds.bag.length && !w.did('land-2')) return { key: 'goal-north', spot: 'gate-north' };
    return null;
  },
  says(w, id) {
    if (id === 'odila') return !w.did('odila') ? 'odila-1' : !w.deeds.horn ? 'odila-2' : !w.did('chest-hall') ? 'odila-3' : !w.did('gate-north') ? 'odila-4' : !LETTERS.every((q) => w.did('letter-' + q)) ? 'odila-5' : w.did('fifth') ? 'odila-7' : 'odila-6';
    if (id === 'ansgar' && !w.deeds.bag.includes(id)) return !w.did('letter-ansgar') ? 'ansgar-early' : w.did('door-hall') ? 'ansgar-after' : 'ansgar-ask';
    return null;
  },
  /** Odila has set out as well. */
  hides: (w, s) => s.id === 'odila' && w.did('land-5'),
  told(w, id, key) {
    // Odila lets go of the fifth letter, the one for herself.
    if (key === 'odila-6') w.mark('fifth');
    if (id === 'odila' && !w.did('odila')) { w.mark('odila'); w.deeds.bag = [...LETTERS]; }
  },
};
