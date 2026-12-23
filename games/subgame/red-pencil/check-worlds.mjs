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

const fuse = {
  vars: {
    who: ['tomi', 'genji', 'nao', 'ishimori', 'minase', 'dobashi', 'taichi'],
    when: ['three', 'falling', 'clear', 'dark'],   // when that person walked over to the storehouse
    why: ['bell', 'sale', 'thrift', 'lamps'],
    snowEnd: [450, 460],       // minute of the evening in which the last flake fell: 7:30 or 7:40
    oneWay: yes,               // footprints come out of the storehouse, none go in
    grown: yes,                // they are those of a grown person
    three: yes,                // with three small holes beside them
    taken740: yes,             // the fuse was taken out in the storehouse at 7:40
    keyOnHook: yes, keyInDoor: yes,
    dinner: yes,               // everybody was at the table from 6:30 to 7:00
    desk: yes,                 // Tomi and Ishimori sat at the desk from 7:15 to 7:38
    stove: yes,                // Genji and Nao were in the kitchen from 7:15 to 7:33
    bath: yes, inBus: yes,     // Dobashi from 7:10 to 7:40
    minaseRoom: yes,           // Minase was in her room at 7:36
    minaseSale: yes,           // Minase knew that the bell was to be sold
    minaseBell: yes,           // Minase cares for the bell
    minaseLamps: yes,          // Minase remembers a night with nine lamps
    ishiStore: yes,            // Ishimori has been in the storehouse
    helped: yes,               // somebody planned the theft of the bell with Taichi
    oilDear: yes,              // lamp oil costs more than electricity
  },
  rules: [
    [['keyOnHook', 'keyInDoor'], (a, b) => !(a && b)],
    [['bath', 'inBus'], (a, b) => !(a && b)],
    // Falling snow covers footprints, a clear sky does not.
    [['when', 'oneWay'], (t, o) => !((t === 'clear' || t === 'dark') && o)],
    // Whoever took the fuse was in the storehouse at 7:40, and from the walk there until then nowhere else.
    [['when', 'taken740'], (t, a) => !(t === 'dark' && a)],
    [['when', 'dinner'], (t, d) => !(t === 'three' && d)],
    [['who', 'when', 'desk'], (w, t, d) => !((w === 'tomi' || w === 'ishimori') && t !== 'clear' && t !== 'dark' && d)],
    [['who', 'when', 'stove'], (w, t, d) => !((w === 'genji' || w === 'nao') && t !== 'clear' && t !== 'dark' && d)],
    [['who', 'bath'], (w, b) => !(w === 'dobashi' && b)],
    [['who', 'inBus'], (w, b) => !(w === 'dobashi' && b)],
    [['who', 'minaseRoom'], (w, r) => !(w === 'minase' && r)],
    [['who', 'grown'], (w, g) => !(w === 'taichi' && g)],
    [['who', 'three'], (w, h) => !(w === 'ishimori' && h)],
    // Reasons.
    [['why', 'helped'], (y, h) => !(y === 'bell' && !h)],
    [['who', 'why', 'minaseSale'], (w, y, s) => !(w === 'minase' && y === 'sale' && !s)],
    [['why', 'oilDear'], (y, o) => !(y === 'thrift' && o)],
  ],
  claims: {
    steps: [is('oneWay', true), is('grown', true), is('three', true)],
    lock: [is('keyInDoor', true)],
    box: [is('taken740', true)],
    tag: [is('ishiStore', true)],
    log: [is('snowEnd', 450)],
    busdoor: [is('inBus', false)],
    chores: [is('minaseRoom', false)],
    oldphoto: [is('minaseLamps', true)],
    s2_desk: [is('desk', true)],
    s2_song: [is('bath', true)],
    s2_oil: [is('oilDear', true)],
    s2_genji: [is('keyOnHook', true)],
    s2_genji2: [is('keyOnHook', false)],
    s2_stove: [is('stove', true)],
    s2_dinner: [is('dinner', true)],
    s2_dobashi: [is('inBus', true)],
    s2_dobashi2: [is('bath', true)],
    s2_ishi: [is('ishiStore', false)],
    s2_ishi2: [is('ishiStore', true)],
    s2_nao: [is('minaseRoom', true)],
    s2_nao2: [is('minaseRoom', false)],
    s2_minase: [is('minaseRoom', true), is('snowEnd', 460)],
    s2_minase2: [is('minaseRoom', false), is('minaseSale', false), is('minaseBell', false)],
    s2_taichi: [is('snowEnd', 450)],
    s2_taichi2: [is('helped', false)],
  },
  plain: [],
  answer: [['who', 'minase'], ['when', 'falling'], ['why', 'lamps']],
};

const page = {
  vars: {
    who: ['tomi', 'genji', 'nao', 'ishimori', 'minase', 'dobashi', 'taichi'],
    whom: ['minase', 'dobashi', 'taichi', 'genji'],
    where: ['stove', 'basket', 'knives', 'bell', 'newbook'],
    cutAt: [1, 2, 3],          // before ten in the evening / between ten and three / after three
    torn: yes,                 // by hand, not with a blade
    fine: yes,                 // sewn up again with small neat knots
    seen: ['nobody', 'small', 'tall'],   // whom Nao saw go into the library at 3:10
    naoAwake: yes,             // Nao was up between three and half past four
    onlyOne: yes,              // nobody else went in between three and half past four
    tomiBed: yes, taichiBed: yes,        // in bed all night
    guests: [11, 12],          // on the night of the lamps
    tickets: [10, 11],         // passengers of the bus
    stranger: yes,             // somebody came who had not been on the bus
    dobashiThere: yes,         // Dobashi was on that bus
    genjiTwelfth: yes,         // Genji came that night
    genjiJanuary: yes,         // Genji has worked here since the day after
    minaseReads: yes,          // Minase wants the page to be read
    taichiKnots: yes,          // Taichi can tie neat knots
    extra: yes,                // this year's guest book has one leaf too many
  },
  rules: [
    [['guests', 'tickets', 'stranger'], (g, t, s) => g === t + (s ? 1 : 0)],
    [['genjiTwelfth', 'stranger'], (g, s) => !(g && !s)],
    // Who is small enough for the one with the sewing basket, and that one was the one, if the page went after three.
    [['seen', 'tomiBed', 'taichiBed'], (s, a, b) => !(s === 'small' && a && b)],
    [['who', 'cutAt', 'seen', 'onlyOne'], (w, t, s, o) => !(t === 3 && o && s === 'small' && w !== 'tomi' && w !== 'taichi')],
    [['who', 'tomiBed', 'cutAt'], (w, b, t) => !(w === 'tomi' && b && t > 1)],
    [['who', 'taichiBed', 'cutAt'], (w, b, t) => !(w === 'taichi' && b && t > 1)],
    [['who', 'fine', 'taichiKnots'], (w, f, k) => !(w === 'taichi' && f && !k)],
    // Whose secret the page can hold.
    [['whom', 'minaseReads'], (w, r) => !(w === 'minase' && r)],
    [['whom', 'dobashiThere'], (w, d) => !(w === 'dobashi' && d)],
    [['whom'], (w) => w !== 'taichi'],
    [['whom', 'genjiTwelfth'], (w, g) => !(w === 'genji' && !g)],
    [['where', 'extra'], (p, e) => !(p === 'newbook' && !e)],
  ],
  claims: {
    edge: [is('torn', false), is('fine', true)],
    study: [is('naoAwake', true), [['seen'], (s) => s !== 'nobody']],
    cold: [[['where'], (p) => p !== 'stove']],
    ledger: [is('guests', 12)],
    wages: [is('genjiJanuary', true)],
    crew: [is('dobashiThere', true)],
    bed: [is('tomiBed', false)],
    basket: [[['where'], (p) => p !== 'basket']],
    s3_tomi: [is('guests', 11)],
    s3_tomi2: [is('guests', 12), is('stranger', true)],
    s3_dobashi: [is('dobashiThere', false)],
    s3_dobashi2: [is('dobashiThere', true), is('tickets', 11), is('guests', 12)],
    s3_nao: [is('naoAwake', false)],
    s3_nao2: [is('naoAwake', true), is('seen', 'small'), is('onlyOne', true)],
    s3_genji: [is('who', 'genji'), is('cutAt', 2), is('torn', true), is('where', 'stove')],
    s3_genji2: [is('genjiTwelfth', true), [['who'], (w) => w !== 'genji']],
    s3_knives: [[['where'], (p) => p !== 'knives']],
    s3_ishi: [[['cutAt'], (t) => t > 1]],
    s3_bell: [[['where'], (p) => p !== 'bell']],
    s3_count: [is('extra', true)],
    s3_minase: [is('cutAt', 3), is('minaseReads', true)],
    s3_taichi: [is('tomiBed', true), is('taichiBed', true)],
    s3_taichi2: [is('tomiBed', false)],
    s3_bow: [is('taichiKnots', false)],
  },
  plain: ['newbook'],
  answer: [['who', 'tomi'], ['whom', 'genji'], ['where', 'newbook']],
};

export const WORLDS = { bell, fuse, page };
