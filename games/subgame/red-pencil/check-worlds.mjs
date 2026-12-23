// What every card of every case claims, in plain logic, for check-cases.mjs.
//
// vars    everything that could have been one way or another, with all its possible values
// rules   what is true anyway: how the house, the bell, the snow work. Told in the texts or known to everybody.
// claims  per card: [names, test]. Only what the words really say, not what one may guess from them.
// plain   cards that claim nothing that could be tested against others
// answer  the names behind the gaps of the last sentence, and their right values

const yes = [false, true];
const is = (name, value) => [[name], (v) => v === value];

const bell = {
  vars: {
    who: ['tomi', 'genji', 'nao', 'ishimori', 'minase', 'dobashi', 'taichi'],
    how: ['towel', 'snow', 'clapper', 'wax'],
    where: ['chest', 'trunk', 'cupboard', 'rabbit'],
    /** Minute after 19:40 in which the bell left its hook. */
    when: [2, 4, 5, 7, 9, 11, 13],
    stool: yes,          // the taker stood on a stool
    puddle: yes,         // clear cold water under the hook
    riveted: yes,        // the clapper cannot be taken out
    outside: yes,        // Taichi was out in the snow today
    dobashiSat: yes,     // Dobashi stayed by the hearth all the time
    dobashiKitchen: yes, // Dobashi was in the kitchen from 7:44 on
    genjiStirred: yes,   // Genji stood at the pot all the time
    genjiYard: yes,      // Genji was with the cat all the time
    patting: yes,        // somebody else worked in the snow of the yard in the dark
    touched: yes,        // Ishimori has had his hands on the bell
    naoWith: yes,        // Nao sat with Ishimori from 7:47 on
    tomiCupboard: yes,   // Tomi stood in front of the lamp cupboard all the time
    knee: yes,           // Tomi cannot climb a stool
    naoTall: yes,        // Nao reaches the hook without a stool
    dobashiTall: yes,
    minaseRoom: yes,     // Minase was in her room from 7:44 on
    rabbitAt715: yes,
    rabbitNow: yes,
    rice: yes,           // the rice was dug up today
    trunkEmpty: yes,
  },
  rules: [
    // Nobody is in two places. The bell was hung up at 7:40 and gone at 7:55.
    [['dobashiSat', 'dobashiKitchen'], (a, b) => !(a && b)],
    [['genjiStirred', 'genjiYard'], (a, b) => !(a && b)],
    // Whoever took the bell was in the hall at that minute, and then where it was hidden.
    [['who', 'dobashiSat'], (w, a) => !(w === 'dobashi' && a)],
    [['who', 'dobashiKitchen', 'when'], (w, a, t) => !(w === 'dobashi' && a && t >= 4)],
    [['who', 'genjiStirred'], (w, a) => !(w === 'genji' && a)],
    [['who', 'genjiYard', 'when'], (w, a, t) => !(w === 'genji' && a && t >= 2)],
    [['who', 'naoWith', 'when'], (w, a, t) => !((w === 'nao' || w === 'ishimori') && a && t >= 7)],
    [['who', 'tomiCupboard', 'when'], (w, a, t) => !(w === 'tomi' && a && t >= 1)],
    [['who', 'minaseRoom', 'when'], (w, a, t) => !(w === 'minase' && a && t >= 4)],
    // Who needs a stool, and who can use one.
    [['who', 'stool'], (w, s) => !(w === 'taichi' && !s)],
    [['who', 'knee', 'stool'], (w, k, s) => !(w === 'tomi' && k && s)],
    [['who', 'naoTall', 'stool'], (w, a, s) => !(w === 'nao' && a && s)],
    [['who', 'dobashiTall', 'stool'], (w, a, s) => !(w === 'dobashi' && a && s)],
    // Only snow leaves a puddle of clear cold water; a riveted clapper stays in.
    [['how', 'puddle'], (h, p) => (h === 'snow') === p],
    [['how', 'riveted'], (h, r) => !(h === 'clapper' && r)],
    // Hiding places.
    [['where', 'rice'], (p, r) => !(p === 'chest' && !r)],
    [['where', 'trunkEmpty'], (p, e) => !(p === 'trunk' && e)],
    [['where', 'tomiCupboard'], (p, a) => !(p === 'cupboard' && a)],
    [['where', 'rabbitNow'], (p, r) => !(p === 'rabbit' && !r)],
    // A child is the only one here who has to be out in the snow for its own rabbit.
    [['who', 'where', 'outside'], (w, p, o) => !(w === 'taichi' && p === 'rabbit' && !o)],
  ],
  claims: {
    stand: [is('puddle', true)],
    pot: [is('genjiStirred', false)],
    pudding: [is('dobashiSat', false)],
    chest: [is('rice', false)],
    mittens: [is('outside', true)],
    rubbing: [is('touched', true)],
    stool: [is('stool', true)],
    rabbit: [is('rabbitNow', true)],
    photo: [is('rabbitAt715', false)],
    s_tomi: [[['when'], (t) => t >= 0]],
    s_knee: [is('knee', true), is('naoTall', true)],
    s_cupboard: [is('tomiCupboard', true)],
    s_dobashi: [is('dobashiSat', true)],
    s_dobashi2: [is('dobashiKitchen', true), is('genjiStirred', false)],
    s_genji: [is('genjiStirred', true)],
    s_genji2: [is('genjiYard', true), is('patting', true)],
    s_nao: [[['when'], (t) => t < 6]],
    s_nao2: [[['when'], (t) => t > 6], is('naoWith', true), is('stool', true)],
    s_note: [[['when'], (t) => t > 6]],
    s_ishi: [is('touched', false)],
    s_ishi2: [is('touched', true), is('riveted', true), is('trunkEmpty', true)],
    s_minase: [is('minaseRoom', true)],
    s_taichi: [is('outside', false)],
    s_taichi2: [is('outside', true)],
  },
  plain: ['contract', 'hollow'],
  answer: [['who', 'taichi'], ['how', 'snow'], ['where', 'rabbit']],
};

export const WORLDS = { bell };
